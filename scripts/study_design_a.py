#!/usr/bin/env python3
"""Design A of docs/study_protocol.md: gradient boosting with quantile loss,
scikit-learn's HistGradientBoostingRegressor, one model per quantile level.

Fixed in this file before any configuration was validated:

  inputs   for each window and forecast hour t = origin + lead - 1
             wind_speed, dir_sin, dir_cos, shear, density
                          the forecast at t (src/study/features.py: the app's
                          hub-height wind and direction, shear exponent, air density)
             curve_-3h .. curve_+3h
                          the forecast through the fitted curve at t-3 .. t+3,
                          as a share of rated power (NaN outside the window's
                          weather hours)
             lead, hour, month
                          forecast hour 1..168, hour of day (UTC) and month of t
             last_power, mean_power_24h
                          measured power of the hour before the origin, and its
                          mean over the 24 h before, as a share of rated power
             forecast_bias
                          mean of measured power minus the forecast through the
                          fitted curve over the hours from the weather start to
                          the origin (7-18 h), as a share of rated power
             turbine      categorical, the 41 turbines of the three farms
  target   power / rated power; pinball loss at the 19 levels 0.05..0.95
  output   19 quantiles per hour: crossing quantiles are sorted (rearranged),
           then clipped to [0, 1] and multiplied by rated power
  training the 2017-2022 training windows; TRAIN_ROWS (window, hour) rows drawn
           uniformly with seed 0 (training windows overlap, so the rows repeat
           hours many times); random_state 0, no early stopping
  configs  CONFIGS, chosen by the farm-averaged 24 h MAE on the 2023 validation
           windows (analysis weather, so optimistic)

Trained with the chosen configuration after the choice:
  A_no_history   without last_power, mean_power_24h and forecast_bias: what
                 the measured history adds beyond the forecast
  A_app          the app-eligible variant (protocol, Changes, 4): the library
                 curve instead of the fitted one, no history, no turbine; one
                 model per farm, trained on the other two farms' training
                 windows (leave one farm out)

Writes the models to models/study/A/ (git-ignored) with provenance.json, the
validation predictions of A1-A3, A_no_history and A_app to the prediction
store, and outputs/study/design_a.json (the choice, crossing and clipping,
band width by lead day, the Hill of Towie curtailment check, model and input
checksums, run times).

--freeze writes outputs/study/frozen/A.json, the frozen configuration: the
chosen configuration, the inputs and model files of the three methods scored
on 2024 and 2025 (A, the chosen configuration; A_no_history; A_app), the
training command and commit, and the MD5 of the models and training inputs.
--predict <split> predicts the scored windows of a split with the saved
models; for 2024 and 2025 the prediction store accepts them only if they are
the frozen models (src/study/predictions.py).

Usage (from the repository root; training takes about an hour on 18 CPU cores):
    python scripts/study_design_a.py
    python scripts/study_design_a.py --freeze
    python scripts/study_design_a.py --predict test
"""

import argparse
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn import __version__ as sklearn_version
from sklearn.ensemble import HistGradientBoostingRegressor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import baselines, features, predictions  # noqa: E402

SEED = 0
TRAIN_ROWS = 4_000_000
CONFIGS = {
    "A1": {"max_iter": 300, "learning_rate": 0.1, "max_leaf_nodes": 31, "min_samples_leaf": 200,
           "l2_regularization": 0.0},
    "A2": {"max_iter": 600, "learning_rate": 0.05, "max_leaf_nodes": 63, "min_samples_leaf": 500,
           "l2_regularization": 1.0},
    "A3": {"max_iter": 300, "learning_rate": 0.1, "max_leaf_nodes": 15, "min_samples_leaf": 2000,
           "l2_regularization": 1.0},
}
CURVE_OFFSETS = range(-3, 4)
WEATHER = ["wind_speed", "dir_sin", "dir_cos", "shear", "density"]
CURVE = [f"curve_{j:+d}h" for j in CURVE_OFFSETS]
CALENDAR = ["lead", "hour", "month"]
HISTORY = ["last_power", "mean_power_24h", "forecast_bias"]
VARIANTS = {"full": [*WEATHER, *CURVE, *CALENDAR, *HISTORY, "turbine"],
            "no_history": [*WEATHER, *CURVE, *CALENDAR, "turbine"],
            "app": [*WEATHER, *CURVE, *CALENDAR]}
TEST_METHODS = {"A": "full", "A_no_history": "no_history", "A_app": "app"}  # method -> variant
TURBINES = [f"{f}/{t}" for f in study.FARMS for t in study.FARMS[f]["turbines"]["train"]]
MODEL_DIR = study.PROJECT_ROOT / "models" / "study" / "A"
REPORT = study.OUTPUT_DIR / "design_a.json"
H = study.HORIZON_HOURS


def inputs(windows: pd.DataFrame, variant: str) -> np.ndarray:
    """The variant's inputs, one row per window and forecast hour (n * 168, k), float32."""
    w = features.window_weather(windows)
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None]
    curve_fn = features.library_curve if variant == "app" else features.fitted_curve
    curve = np.empty_like(w["wind_speed"])
    for farm in windows["farm"].unique():
        rows = (windows["farm"] == farm).to_numpy()
        curve[rows] = curve_fn(farm)(w["wind_speed"][rows]) / study.FARMS[farm]["rated_mw"]
    curve[np.isnan(w["wind_speed"])] = np.nan
    pre, n = features.PRE_HOURS, len(windows)
    hours = features.hour_numbers(windows["origin"])[:, None] + np.arange(H)[None, :]
    times = pd.to_datetime(hours.ravel() * 3600, unit="s")
    cols = {
        "wind_speed": w["wind_speed"][:, pre:], "shear": w["shear"][:, pre:], "density": w["density"][:, pre:],
        "dir_sin": np.sin(np.radians(w["wind_direction"][:, pre:])),
        "dir_cos": np.cos(np.radians(w["wind_direction"][:, pre:])),
        "lead": np.broadcast_to(np.arange(1, H + 1), (n, H)),
        "hour": times.hour.to_numpy().reshape(n, H), "month": times.month.to_numpy().reshape(n, H),
    }
    padded = np.pad(curve, ((0, 0), (0, max(CURVE_OFFSETS))), constant_values=np.nan)
    for j, name in zip(CURVE_OFFSETS, CURVE):
        cols[name] = padded[:, pre + j:pre + j + H]
    if "last_power" in VARIANTS[variant]:
        past = features.window_scada(windows, "history")["power"][:, -pre:] / rated
        cols["last_power"] = np.broadcast_to(past[:, -1:], (n, H))
        cols["mean_power_24h"] = np.broadcast_to(past.mean(axis=1, keepdims=True), (n, H))
        cols["forecast_bias"] = np.broadcast_to(np.nanmean(past - curve[:, :pre], axis=1, keepdims=True), (n, H))
    if "turbine" in VARIANTS[variant]:
        codes = [TURBINES.index(f"{f}/{t}") for f, t in zip(windows["farm"], windows["turbine"])]
        cols["turbine"] = np.broadcast_to(np.array(codes)[:, None], (n, H))
    return np.stack([np.asarray(cols[c], dtype=np.float32) for c in VARIANTS[variant]], axis=2).reshape(n * H, -1)


def target(windows: pd.DataFrame) -> np.ndarray:
    """Measured power / rated power, one value per window and forecast hour."""
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None]
    return (features.window_scada(windows, "target")["power"] / rated).ravel()


def fit(windows: pd.DataFrame, variant: str, config: dict) -> tuple[list, dict]:
    """One model per quantile level on TRAIN_ROWS rows of *windows*, and run facts."""
    started = time.time()
    x, y = inputs(windows, variant), target(windows)
    rows = np.sort(np.random.default_rng(SEED).choice(len(y), min(TRAIN_ROWS, len(y)), replace=False))
    x, y = x[rows], y[rows]
    categorical = [c == "turbine" for c in VARIANTS[variant]]
    models = []
    for q in predictions.QUANTILES:
        models.append(HistGradientBoostingRegressor(
            loss="quantile", quantile=float(q), early_stopping=False, random_state=SEED,
            categorical_features=categorical if any(categorical) else None, **config).fit(x, y))
        print(f"    q{round(100 * q):02d} done ({time.time() - started:.0f} s)", flush=True)
    return models, {"train_windows": len(windows), "train_rows": len(rows), "seconds": round(time.time() - started)}


def predict(models: list, windows: pd.DataFrame, variant: str) -> tuple[np.ndarray, dict]:
    """Quantiles (n, 168, 19) in MW, and how often they crossed or left [0, rated]."""
    x = inputs(windows, variant)
    raw = np.column_stack([m.predict(x) for m in models]).reshape(len(windows), H, -1)
    crossing = (np.diff(raw, axis=2) < 0).any(axis=2)
    values = np.clip(np.sort(raw, axis=2), 0.0, 1.0)
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None, None]
    return values * rated, {"hours_with_crossing_quantiles": float(crossing.mean()),
                            "quantiles_below_0": float((raw < 0).mean()), "quantiles_above_rated": float((raw > 1).mean())}


def save(models: list, name: str) -> Path:
    path = MODEL_DIR / f"{name}.pkl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(models, protocol=5))
    return path


def store(name: str, values: np.ndarray, windows: pd.DataFrame, model_paths: list[Path], extra: dict,
          split: str = "validation") -> None:
    md5 = {str(p.relative_to(study.PROJECT_ROOT)): study.md5(p) for p in model_paths}
    predictions.write(name, split, windows[predictions.KEYS], values, {"design": "A", "model_files_md5": md5, **extra})


def band_width_by_lead_day(values: np.ndarray, windows: pd.DataFrame) -> dict:
    """Mean width of the 5-95% band, % of rated, by lead day, farm-averaged."""
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None]
    width = 100 * (values[:, :, -1] - values[:, :, 0]) / rated
    by_farm = [width[(windows["farm"] == f).to_numpy()] for f in windows["farm"].unique()]
    return {str(d + 1): float(np.mean([b[:, 24 * d:24 * (d + 1)].mean() for b in by_farm])) for d in range(7)}


def curtailment_check(windows: pd.DataFrame, methods: dict) -> dict:
    """Hill of Towie validation windows by quarter of the origin: MAE and mean
    error (measured minus median) over hours 1-24, % of rated."""
    rows = (windows["farm"] == "hill_of_towie").to_numpy()
    y = features.window_scada(windows[rows], "target")["power"][:, :24]
    quarter = windows.loc[rows, "origin"].dt.quarter.to_numpy()
    out = {}
    for name, values in methods.items():
        err = 100 * (y - values[rows, :24, 9]) / study.FARMS["hill_of_towie"]["rated_mw"]
        out[name] = {f"Q{q}": {"n_windows": int((quarter == q).sum()), "mae": float(np.abs(err[quarter == q]).mean()),
                               "mean_error": float(err[quarter == q].mean())} for q in range(1, 5)}
    return out


def frozen_files(report: dict) -> dict[str, list[Path]]:
    """Model files of each method of TEST_METHODS; A is the chosen configuration."""
    return {"A": [MODEL_DIR / f"{report['choice']['chosen']}.pkl"], "A_no_history": [MODEL_DIR / "A_no_history.pkl"],
            "A_app": [MODEL_DIR / f"A_app_without_{f}.pkl" for f in study.FARMS]}


def predict_split(split: str) -> None:
    """Predict the scored windows of *split* with every method of TEST_METHODS;
    A_app predicts each farm with the model trained without it."""
    report = json.loads(REPORT.read_text())
    windows = predictions.scored_windows(split)
    for method, files in frozen_files(report).items():
        variant = TEST_METHODS[method]
        values = np.empty((len(windows), H, len(predictions.QUANTILES)))
        for farm, path in (zip(study.FARMS, files) if method == "A_app" else [(None, files[0])]):
            rows = np.ones(len(windows), dtype=bool) if farm is None else (windows["farm"] == farm).to_numpy()
            if rows.any():
                models = pickle.loads(path.read_bytes())
                values[rows] = predict(models, windows[rows].reset_index(drop=True), variant)[0]
        store(method, values, windows, files, {"config": report["choice"]["chosen"], "variant": variant}, split)
        print(f"{method}: {len(windows)} {split} windows", flush=True)


def freeze() -> None:
    """Write the frozen configuration after checking that the model files are those of the report."""
    report = json.loads(REPORT.read_text())
    if report["git_dirty"]:
        raise ValueError("the models were trained from a tree with uncommitted changes")
    files = frozen_files(report)
    md5 = {}
    for path in (p for ps in files.values() for p in ps):
        key = str(path.relative_to(study.PROJECT_ROOT))
        md5[key] = study.md5(path)
        if md5[key] != report["outputs_md5"][key]:
            raise ValueError(f"{key} is not the model of {REPORT.name}")
    chosen = report["choice"]["chosen"]
    frozen = {
        "design": "A",
        "rule": ("docs/study_protocol.md, Scoring once: from the commit of this file on, Design A does not change; "
                 "2024 and 2025 predictions of A are accepted only from these model files"),
        "chosen_configuration": chosen,
        "hyperparameters": report["configs"][chosen],
        "selection": report["choice"],
        "methods": {m: {"variant": TEST_METHODS[m], "inputs": report["variants"][TEST_METHODS[m]],
                        "model_files": [str(p.relative_to(study.PROJECT_ROOT)) for p in ps]}
                    for m, ps in files.items()},
        "train_rows": report["train_rows"], "seed": report["seed"], "sklearn": report["sklearn"],
        "training_command": report["command"],
        "trained_at_commit": report["git_commit"],
        "predict_command": "python scripts/study_design_a.py --predict <split>",
        "model_files_md5": md5,
        "training_inputs_md5": report["inputs_md5"],
    }
    out = predictions.FROZEN_DIR / "A.json"
    study.write_json(out, frozen)
    print(f"saved {out.relative_to(study.PROJECT_ROOT)}; commit it to freeze Design A")


def train() -> None:
    started = time.time()
    index = study.read_windows()
    train = index[index["split"] == "train"].sort_values(predictions.KEYS).reset_index(drop=True)
    valid = predictions.scored_windows("validation", index)
    report = {"configs": CONFIGS, "train_rows": TRAIN_ROWS, "variants": VARIANTS, "turbines": TURBINES,
              "fits": {}, "validation": {}}
    paths, values = {}, {}

    for name, config in CONFIGS.items():
        print(f"{name}: training", flush=True)
        models, report["fits"][name] = fit(train, "full", config)
        paths[name] = [save(models, name)]
        values[name], report["validation"][name] = predict(models, valid, "full")
        store(name, values[name], valid, paths[name], {"config": name, "variant": "full"})

    scores = sc.score("validation", list(CONFIGS), [])["errors_pct_rated"]["mae"]["24"]
    chosen = min(CONFIGS, key=lambda c: scores[c]["farm_average"])
    report["choice"] = {"by": "farm-averaged MAE over hours 1-24 on the 2023 validation windows",
                        "mae_24h_farm_average_pct_rated": {c: scores[c]["farm_average"] for c in CONFIGS},
                        "chosen": chosen}
    print(f"chosen: {chosen}", flush=True)

    print("A_no_history: training", flush=True)
    models, report["fits"]["A_no_history"] = fit(train, "no_history", CONFIGS[chosen])
    paths["A_no_history"] = [save(models, "A_no_history")]
    values["A_no_history"], report["validation"]["A_no_history"] = predict(models, valid, "no_history")
    store("A_no_history", values["A_no_history"], valid, paths["A_no_history"],
          {"config": chosen, "variant": "no_history"})

    app = np.empty_like(values[chosen])
    paths["A_app"], report["validation"]["A_app"] = [], {}
    for farm in study.FARMS:
        print(f"A_app without {farm}: training", flush=True)
        models, report["fits"][f"A_app_without_{farm}"] = fit(train[train["farm"] != farm], "app", CONFIGS[chosen])
        paths["A_app"].append(save(models, f"A_app_without_{farm}"))
        rows = (valid["farm"] == farm).to_numpy()
        app[rows], report["validation"]["A_app"][farm] = predict(models, valid[rows].reset_index(drop=True), "app")
    store("A_app", app, valid, paths["A_app"], {"config": chosen, "variant": "app",
                                                "rule": "each farm predicted by the model trained without it"})
    values["A_app"] = app

    report["band_width_5_95_pct_rated_by_lead_day"] = {m: band_width_by_lead_day(v, valid) for m, v in values.items()}
    base = baselines.forecasts(valid, ["persistence", "nwp_fitted"])
    report["curtailment_hill_of_towie_2023"] = curtailment_check(
        valid, {chosen: values[chosen], "A_no_history": values["A_no_history"], **base})

    model_files = [p for ps in paths.values() for p in ps]
    inputs_ = [study.WINDOWS_PATH, *(study.hourly_path(f) for f in study.FARMS),
               *(study.analysis_path(f, y) for f in study.FARMS for y in study.FARMS[f]["years"]
                 if y < study.ANALYSIS_INPUT_END.year)]
    provenance = study.provenance("scripts/study_design_a.py", inputs_, model_files)
    report = {**provenance, "sklearn": sklearn_version, "seed": SEED,
              "wall_time_seconds": round(time.time() - started), **report}
    study.write_json(REPORT, report)
    (MODEL_DIR / "provenance.json").write_text(json.dumps(provenance, indent=1) + "\n")
    print(f"saved {REPORT.relative_to(PROJECT_ROOT)} and {MODEL_DIR.relative_to(PROJECT_ROOT)}/provenance.json")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--freeze", action="store_true")
    mode.add_argument("--predict", choices=["validation", *study.ISSUED_SPLITS])
    args = p.parse_args()
    if args.freeze:
        freeze()
    elif args.predict:
        predict_split(args.predict)
    else:
        train()


if __name__ == "__main__":
    main()
