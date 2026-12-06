#!/usr/bin/env python3
"""Design C of docs/study_protocol.md: a small transformer trained from
scratch with direct quantile outputs, the control that shows whether a gain
of B comes from WindFM's pretraining or simply from using a transformer.

Fixed in this file before any configuration was validated:

  history  the 240 h of SCADA before the origin and nothing else (guard 3;
           src/study/features.py), per hour: power / rated; wind speed; sine
           and cosine of the direction as recorded; density, temperature and
           pressure (the six channels B reads); sine and cosine of the hour of
           day. 40 patches of 6 consecutive hours, one encoder token each.
  queries  one per forecast hour (lead 1..168, the query's learned position),
           from the window's weather of that hour only, never of an hour
           before the origin: the forecast through the fitted curve / rated;
           hub-height wind; sine and cosine of the direction; shear exponent;
           air density (A's weather inputs); sine and cosine of the hour of
           day and of the time of year. The queries attend to each other, so
           the neighbouring hours A reads as curve -3 h .. +3 h are there.
  scaling  history wind speed, density, temperature and pressure, and query
           wind speed, shear and density: minus their mean, divided by their
           standard deviation over all hours of the model's own training
           windows; power and curve stay shares of rated, angles sine and
           cosine; every input clipped to +/- 5, a missing one set to 0
  identity none: no turbine or farm input, as in B, so that C differs from B
           in WindFM's pretraining and tokens rather than in its inputs
           (SCADA pressure is a per-farm constant at Hill of Towie and nearly
           so elsewhere, so the history does reveal the farm, as recorded)
  target   (measured power - forecast through the fitted curve) / rated, per
           forecast hour: C forecasts the correction of that baseline; loss
           the pinball loss averaged over the 19 levels 0.05..0.95
  model    src/study/transformer_c.py: patch and query embeddings with learned
           positions, a pre-norm transformer encoder over the history and
           decoder over the queries (no causal mask), a zero-initialised
           linear head to 19 quantiles; ARCH and CONFIGS (three sizes, so
           the choice spans the named risk, overfitting). Parameters:
           C1 52,275, C2 186,451, C3 1,031,827
  training TRAIN for every configuration: AdamW (weight decay 0.01), 64
           windows per step, the learning rate warmed up linearly over 200
           steps to 1e-3, then decayed to 0 on a cosine, gradient norm
           clipped at 1, dropout 0.1, 10 epochs (1,017 steps each) of the
           65,036 training windows (2017-2022, analysis weather) in a new
           random order each epoch; torch seeded with 0 (initialisation,
           order, dropout); CPU, 8 threads, denormal floats flushed to zero
           (for speed). No early stopping: 2023 is not read in training. The
           state after each epoch is kept for the overfitting check below
           and for nothing else. About 2 h for the three configurations.
  output   baseline + residual quantiles; crossing quantiles sorted, then
           clipped to [0, rated] (as A)
  configs  CONFIGS, chosen by the farm-averaged 24 h MAE on the 2023
           validation windows (analysis weather, so optimistic)

After the choice (--validate), reported and not used to choose anything:
  C_shuffled_history   the chosen model with every validation window's
                       measured history swapped for that of another window
                       of the same farm (a permutation, seed 0), its own
                       forecast and clock kept: what the history adds
  C_shuffled_forecast  the same with the weather swapped (and with it the
                       curve the correction is added to), its own history
                       kept: what the forecast adds
  loss by epoch        each configuration's state after every epoch: its
                       training loss in eval mode on the validation windows
                       and on as many training windows drawn with seed 0
  scores               the scorer's (scripts/study_score.py, called in
                       process, its files untouched): C1-C3 and the checks
                       against the fitted curve and A's chosen configuration
                       with block-bootstrap intervals, calibration, band
                       width by lead day, Hill of Towie by quarter
--app: C_app, the app-eligible variant (protocol, Changes, 4): the chosen
configuration with no turbine identity (C reads none) and no SCADA input.
Its history is the weather of the 240 h before the origin as B_app builds it
(scripts/study_design_b.py app_weather: the hub-height wind, direction,
density, temperature and pressure of those hours, and power = that wind
through the library curve; the analysis in training and validation, in 2024
each hour from the newest 12 UTC run initialised at or before it and at least
7 h before the origin). The library curve replaces the fitted one in the
queries and as the baseline. One model per farm, trained on the other two
farms' training windows with its own scaling; measured power stays the
target. In 2024 it predicts the test and dense windows from B's
APP_FIRST_ORIGIN on (the held runs start on 14 March 2024), not 2025.

--freeze writes outputs/study/frozen/C.json; --predict <split> predicts the
scored windows of a 2024 or 2025 split with the frozen models and stores
them without reading any measured power after an origin.

Writes models to models/study/C/ (git-ignored), predictions to the store
(methods C1-C3, C_shuffled_history, C_shuffled_forecast, C_app; C and C_app
for 2024 and 2025) and outputs/study/design_c.json.

Usage (from the repository root):
    python scripts/study_design_c.py --train
    python scripts/study_design_c.py --validate
    python scripts/study_design_c.py --app
    python scripts/study_design_c.py --freeze
    python scripts/study_design_c.py --predict test
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_design_a as design_a  # noqa: E402
import study_design_b as design_b  # noqa: E402
import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import baselines, features, predictions  # noqa: E402
from src.study import transformer_c as tc  # noqa: E402
from src.study import windfm_b as wb  # noqa: E402

SEED = 0
THREADS = 8
C, H = study.LOOKBACK_HOURS, study.HORIZON_HOURS
HISTORY = ["power", "wind_speed", "dir_sin", "dir_cos", "density", "temperature", "pressure", "hour_sin", "hour_cos"]
QUERY = ["curve", "wind_speed", "dir_sin", "dir_cos", "shear", "density", "hour_sin", "hour_cos", "year_sin",
         "year_cos"]
SCALED = {"history": ["wind_speed", "density", "temperature", "pressure"], "query": ["wind_speed", "shear", "density"]}
ARCH = {"patch_hours": 6, "dropout": 0.1}
TRAIN = {"batch_windows": 64, "epochs": 10, "learning_rate": 1e-3, "warmup_steps": 200, "weight_decay": 0.01,
         "grad_clip_norm": 1.0}
CONFIGS = {
    "C1": {"d_model": 32, "n_heads": 4, "encoder_layers": 2, "decoder_layers": 2, "ff_dim": 64},
    "C2": {"d_model": 64, "n_heads": 4, "encoder_layers": 2, "decoder_layers": 2, "ff_dim": 128},
    "C3": {"d_model": 128, "n_heads": 8, "encoder_layers": 3, "decoder_layers": 3, "ff_dim": 256},
}
TEST_METHODS = {"C": "full", "C_app": "app"}
APP_FIRST_ORIGIN, APP_SPLITS = design_b.APP_FIRST_ORIGIN, design_b.APP_SPLITS
MODEL_DIR = PROJECT_ROOT / "models" / "study" / "C"
REPORT = study.OUTPUT_DIR / "design_c.json"
HOURS_PER_YEAR = 24 * 365.2425


def setting(name: str) -> dict:
    """Everything tc.build and tc.fit need for configuration *name*."""
    return {**ARCH, **TRAIN, **CONFIGS[name]}


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------

def _rated(windows: pd.DataFrame) -> np.ndarray:
    return windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy(dtype=np.float64)


def _clock(hours: np.ndarray, year: bool) -> dict:
    """Sine and cosine of the hour of day (and of the time of year) of hour numbers."""
    day = 2 * np.pi * (hours % 24) / 24
    out = {"hour_sin": np.sin(day), "hour_cos": np.cos(day)}
    if year:
        phase = 2 * np.pi * hours / HOURS_PER_YEAR
        out.update(year_sin=np.sin(phase), year_cos=np.cos(phase))
    return out


def within_farm(windows: pd.DataFrame, seed: int) -> np.ndarray:
    """A permutation of the rows that maps every window to one of its farm (seed *seed*)."""
    rng = np.random.default_rng(seed)
    order = np.arange(len(windows))
    for farm in windows["farm"].unique():
        rows = np.flatnonzero((windows["farm"] == farm).to_numpy())
        order[rows] = rng.permutation(rows)
    return order


def history_inputs(windows: pd.DataFrame, variant: str, shuffle_seed: int | None = None) -> np.ndarray:
    """HISTORY of the 240 h before each origin, unscaled, (n, 240, 9) float32:
    measured SCADA, or (app variant) the weather of those hours as B_app
    reads it. With shuffle_seed, the measured channels come from another
    window of the same farm; the clock stays the window's own."""
    raw = design_b.history(windows, variant)  # (n, 240, 6) in WindFM's channel order
    if shuffle_seed is not None:
        raw = raw[within_farm(windows, shuffle_seed)]
    ch = {c: raw[:, :, i] for i, c in enumerate(wb.FEATURES)}
    hours = features.hour_numbers(windows["origin"])[:, None] + np.arange(-C, 0)[None, :]
    direction = np.radians(ch["wind_direction"])
    cols = {"power": ch["power"] / _rated(windows)[:, None], "wind_speed": ch["wind_speed"],
            "dir_sin": np.sin(direction), "dir_cos": np.cos(direction), "density": ch["density"],
            "temperature": ch["temperature"], "pressure": ch["pressure"], **_clock(hours, year=False)}
    return np.stack([cols[c].astype(np.float32) for c in HISTORY], axis=2)


def query_inputs(windows: pd.DataFrame, variant: str, shuffle_seed: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """QUERY of the 168 forecast hours, unscaled, (n, 168, 10) float32, and
    the baseline (n, 168): the forecast through the curve (fitted; library
    for the app variant) / rated. Only the forecast hours of the window's
    weather are read. With shuffle_seed, the weather comes from another
    window of the same farm; the clock stays the window's own."""
    w = {k: v[:, features.PRE_HOURS:] for k, v in features.window_weather(windows).items()}
    if shuffle_seed is not None:
        order = within_farm(windows, shuffle_seed)
        w = {k: v[order] for k, v in w.items()}
    curve_fn = features.library_curve if variant == "app" else features.fitted_curve
    curve = np.empty_like(w["wind_speed"])
    for farm in windows["farm"].unique():
        rows = (windows["farm"] == farm).to_numpy()
        curve[rows] = curve_fn(farm)(w["wind_speed"][rows]) / study.FARMS[farm]["rated_mw"]
    if not np.isfinite(curve).all():
        raise ValueError("a forecast hour has no forecast wind")
    hours = features.hour_numbers(windows["origin"])[:, None] + np.arange(H)[None, :]
    direction = np.radians(w["wind_direction"])
    cols = {"curve": curve, "wind_speed": w["wind_speed"], "dir_sin": np.sin(direction), "dir_cos": np.cos(direction),
            "shear": w["shear"], "density": w["density"], **_clock(hours, year=True)}
    return np.stack([cols[c].astype(np.float32) for c in QUERY], axis=2), curve


def residual_target(windows: pd.DataFrame, baseline: np.ndarray) -> np.ndarray:
    """(measured power / rated - baseline) of the 168 forecast hours; training
    and validation windows only."""
    if not windows["split"].map(features.uses_analysis).all():
        raise ValueError("measured power after the origin is read for training and validation windows only")
    power = features.window_scada(windows, "target")["power"] / _rated(windows)[:, None]
    return (power - baseline).astype(np.float32)


def fit_scaler(history: np.ndarray, query: np.ndarray) -> dict:
    """Mean and standard deviation of each input channel over all hours of
    the training windows for the SCALED channels (std 1 if constant), 0 and
    1 for the others."""
    out = {}
    for part, x, names in (("history", history, HISTORY), ("query", query, QUERY)):
        mean, std = np.zeros(len(names)), np.ones(len(names))
        for j, c in enumerate(names):
            if c in SCALED[part]:
                v = x[:, :, j].astype(np.float64)
                mean[j], std[j] = v.mean(), v.std() or 1.0
        out[part] = {"mean": mean.tolist(), "std": std.tolist()}
    return out


def scale(x: np.ndarray, part: dict) -> np.ndarray:
    """(x - mean) / std per channel, clipped to +/- tc.CLIP, missing values 0; float32."""
    out = (x - np.asarray(part["mean"], dtype=np.float32)) / np.asarray(part["std"], dtype=np.float32)
    out = np.clip(out, -tc.CLIP, tc.CLIP)
    out[~np.isfinite(out)] = 0.0
    return out.astype(np.float32)


def model_inputs(windows: pd.DataFrame, variant: str, scaler: dict, history_seed: int | None = None,
                 forecast_seed: int | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Scaled history and queries of *windows*, and their baseline."""
    query, baseline = query_inputs(windows, variant, forecast_seed)
    history = history_inputs(windows, variant, history_seed)
    return scale(history, scaler["history"]), scale(query, scaler["query"]), baseline


def training_data(windows: pd.DataFrame, variant: str) -> tuple[dict, dict]:
    """Scaled inputs and residual target of the training *windows*, and the scaler fitted on them."""
    started = time.time()
    query, baseline = query_inputs(windows, variant)
    history = history_inputs(windows, variant)
    scaler = fit_scaler(history, query)
    data = {"history": scale(history, scaler["history"]), "query": scale(query, scaler["query"]),
            "target": residual_target(windows, baseline)}
    print(f"  inputs of {len(windows)} windows ({time.time() - started:.0f} s)", flush=True)
    return data, scaler


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

def save(state: dict, scaler: dict, name: str, config: dict, variant: str) -> Path:
    path = MODEL_DIR / f"{name}.pt"
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"config": config, "variant": variant, "history": HISTORY, "query": QUERY, "scaler": scaler,
                "state_dict": {k: v.detach().cpu() for k, v in state.items()}}, path)
    return path


def load(path: Path) -> tuple[tc.TransformerC, dict, str]:
    """(model in eval mode, scaler, variant) of a saved file."""
    saved = torch.load(path, map_location="cpu", weights_only=True)
    if saved["history"] != HISTORY or saved["query"] != QUERY:
        raise ValueError(f"{path} was trained on other inputs")
    model = tc.build(len(HISTORY), len(QUERY), saved["config"])
    model.load_state_dict(saved["state_dict"])
    return model.eval(), saved["scaler"], saved["variant"]


def predict(path: Path, windows: pd.DataFrame, history_seed: int | None = None,
            forecast_seed: int | None = None) -> tuple[np.ndarray, dict]:
    """Quantiles (n, 168, 19) in MW of *windows* from the model in *path*, and run facts."""
    started = time.time()
    model, scaler, variant = load(path)
    history, query, baseline = model_inputs(windows, variant, scaler, history_seed, forecast_seed)
    values, facts = tc.to_power(tc.predict_residuals(model, history, query), baseline, _rated(windows))
    return values, {"n_windows": len(windows), "seconds": round(time.time() - started), **facts}


# ---------------------------------------------------------------------------
# Modes
# ---------------------------------------------------------------------------

def read_report() -> dict:
    return json.loads(REPORT.read_text()) if REPORT.exists() else {}


def write_report(part: str, body: dict, inputs: list[Path], outputs: list[Path], started: float) -> None:
    report = read_report()
    report[part] = {**study.provenance("scripts/study_design_c.py", inputs, outputs), "torch": torch.__version__,
                    "threads": torch.get_num_threads(), "wall_time_seconds": round(time.time() - started), **body}
    study.write_json(REPORT, report)
    print(f"saved {REPORT.relative_to(PROJECT_ROOT)} ({part})")


def training_inputs() -> list[Path]:
    return [study.WINDOWS_PATH, *(study.hourly_path(f) for f in study.FARMS),
            *(study.analysis_path(f, y) for f in study.FARMS for y in study.FARMS[f]["years"]
              if y < study.ANALYSIS_INPUT_END.year), study.DATA_DIR / "turbine_specs.json"]


def md5s(paths: list[Path]) -> dict:
    return {str(p.relative_to(PROJECT_ROOT)): study.md5(p) for p in paths}


def store(name: str, values: np.ndarray, windows: pd.DataFrame, paths: list[Path], extra: dict,
          split: str = "validation") -> None:
    predictions.write(name, split, windows[predictions.KEYS], values,
                      {"design": "C", "model_files_md5": md5s(paths), **extra})


def train_windows(index: pd.DataFrame) -> pd.DataFrame:
    return index[index["split"] == "train"].sort_values(predictions.KEYS).reset_index(drop=True)


def epoch_name(name: str, epoch: int) -> str:
    """The saved state of configuration *name* after *epoch* (models/study/C/<this>.pt)."""
    return f"epochs/{name}_epoch{epoch:02d}"


def train_mode() -> None:
    started = time.time()
    train = train_windows(study.read_windows())
    data, scaler = training_data(train, "full")
    fits, paths, epochs = {}, [], []
    for name in CONFIGS:
        print(f"{name}: training {CONFIGS[name]}", flush=True)
        model, fits[name], snapshots = tc.fit(data["history"], data["query"], data["target"], setting(name), SEED)
        paths.append(save(model.state_dict(), scaler, name, setting(name), "full"))
        for e, state in enumerate(snapshots, 1):
            epochs.append(save(state, scaler, epoch_name(name, e), setting(name), "full"))
    write_report("train", {"configs": CONFIGS, "arch": ARCH, "train": TRAIN, "history_inputs": HISTORY,
                           "query_inputs": QUERY, "scaled": SCALED, "scaler": scaler, "seed": SEED, "fits": fits},
                 training_inputs(), [*paths, *epochs], started)


def loss_by_epoch(name: str, valid: pd.DataFrame, train_sample: pd.DataFrame) -> dict:
    """The training loss (eval mode) of the state after each epoch on the
    validation windows and on a sample of training windows."""
    out = {"validation": [], "train_sample": []}
    sets = {}
    for e in range(1, TRAIN["epochs"] + 1):
        model, scaler, variant = load(MODEL_DIR / f"{epoch_name(name, e)}.pt")
        for part, w in (("validation", valid), ("train_sample", train_sample)):
            if part not in sets:  # the scaler is the same for every epoch
                h, q, base = model_inputs(w, variant, scaler)
                sets[part] = (h, q, residual_target(w, base))
            out[part].append(tc.mean_loss(model, *sets[part]))
    return out


def validate_mode() -> None:
    started = time.time()
    report = read_report()
    if report.get("train", {}).get("configs") != CONFIGS:
        raise ValueError("train the configurations first (--train)")
    index = study.read_windows()
    valid = predictions.scored_windows("validation", index)
    runs, values, paths = {}, {}, {}
    for name in CONFIGS:
        paths[name] = [MODEL_DIR / f"{name}.pt"]
        print(f"{name}: validation", flush=True)
        values[name], runs[name] = predict(paths[name][0], valid)
        store(name, values[name], valid, paths[name], {"config": name, "variant": "full"})

    scores = sc.score("validation", list(CONFIGS), [])["errors_pct_rated"]["mae"]["24"]
    chosen = min(CONFIGS, key=lambda c: scores[c]["farm_average"])
    choice = {"by": "farm-averaged MAE over hours 1-24 on the 2023 validation windows",
              "mae_24h_farm_average_pct_rated": {c: scores[c]["farm_average"] for c in CONFIGS}, "chosen": chosen}
    print(f"chosen: {chosen} {choice['mae_24h_farm_average_pct_rated']}", flush=True)

    for name, kw, note in (
            ("C_shuffled_history", {"history_seed": SEED},
             "each window's measured history swapped within its farm (seed 0); own forecast and clock"),
            ("C_shuffled_forecast", {"forecast_seed": SEED},
             "each window's weather and curve swapped within its farm (seed 0); own history and clock")):
        print(f"{name}: validation", flush=True)
        values[name], runs[name] = predict(paths[chosen][0], valid, **kw)
        store(name, values[name], valid, paths[chosen], {"config": chosen, "variant": "full", "note": note})

    a_chosen = json.loads(design_a.REPORT.read_text())["choice"]["chosen"]
    checks = [*CONFIGS, "C_shuffled_history", "C_shuffled_forecast"]
    pairs = [(chosen, "nwp_fitted"), (chosen, a_chosen), (chosen, "C_shuffled_history"),
             (chosen, "C_shuffled_forecast"), (chosen, "persistence")]
    result = sc.score("validation", [*checks, a_chosen, "A_no_history", "nwp_fitted", "persistence"], pairs)

    print("loss by epoch", flush=True)
    train = train_windows(index)
    sample = train.iloc[np.sort(np.random.default_rng(SEED).choice(len(train), len(valid), replace=False))]
    losses = {name: loss_by_epoch(name, valid, sample.reset_index(drop=True)) for name in CONFIGS}

    a_windows, a_values, _ = predictions.read(a_chosen, "validation")
    if not a_windows.equals(valid[predictions.KEYS]):
        raise ValueError(f"{a_chosen}'s validation windows are not the scored windows")
    base = baselines.forecasts(valid, ["persistence", "nwp_fitted"])
    body = {"choice": choice, "a_chosen": a_chosen, "runs": runs,
            "scores": {"n_windows": result["n_windows"], "n_blocks": result["n_blocks"],
                       "errors_pct_rated": result["errors_pct_rated"], "skill": result["skill"],
                       "calibration_farm_average": {m: result["calibration"][m]["farm_average"]
                                                    for m in (*checks, a_chosen)}},
            "loss_by_epoch": {"what": ("mean pinball loss of the residual / rated over the 19 levels, eval mode, "
                                       "state after each epoch; train_sample: training windows drawn with seed 0, "
                                       "as many as validation windows"), **losses},
            "band_width_5_95_pct_rated_by_lead_day": {m: design_a.band_width_by_lead_day(v, valid)
                                                      for m, v in values.items()},
            "curtailment_hill_of_towie_2023": design_a.curtailment_check(
                valid, {chosen: values[chosen], "C_shuffled_history": values["C_shuffled_history"],
                        a_chosen: a_values, **base})}
    out = [predictions.path(m, "validation") for m in values]
    write_report("validate", body, [study.WINDOWS_PATH, *(p for ps in paths.values() for p in ps)], out, started)


def app_mode() -> None:
    started = time.time()
    chosen = read_report()["validate"]["choice"]["chosen"]
    index = study.read_windows()
    train = train_windows(index)
    valid = predictions.scored_windows("validation", index)
    values = np.empty((len(valid), H, len(predictions.QUANTILES)))
    fits, runs, scalers, paths = {}, {}, {}, []
    for farm in study.FARMS:
        print(f"C_app without {farm}: training", flush=True)
        data, scalers[farm] = training_data(train[train["farm"] != farm].reset_index(drop=True), "app")
        model, fits[farm], _ = tc.fit(data["history"], data["query"], data["target"], setting(chosen), SEED)
        del data
        paths.append(save(model.state_dict(), scalers[farm], f"C_app_without_{farm}", setting(chosen), "app"))
        rows = (valid["farm"] == farm).to_numpy()
        values[rows], runs[farm] = predict(paths[-1], valid[rows].reset_index(drop=True))
    store("C_app", values, valid, paths, {"config": chosen, "variant": "app",
                                          "rule": "each farm predicted by the model trained without it"})
    result = sc.score("validation", ["C_app", "A_app", "nwp_library"], [("C_app", "nwp_library"), ("C_app", "A_app")])
    body = {"config": chosen, "fits": fits, "runs": runs, "scalers": scalers,
            "scores": {"errors_pct_rated": result["errors_pct_rated"], "skill": result["skill"],
                       "calibration_farm_average": result["calibration"]["C_app"]["farm_average"]},
            "band_width_5_95_pct_rated_by_lead_day": design_a.band_width_by_lead_day(values, valid)}
    write_report("app", body, training_inputs(), [*paths, predictions.path("C_app", "validation")], started)


def frozen_files(report: dict) -> dict[str, list[Path]]:
    return {"C": [MODEL_DIR / f"{report['validate']['choice']['chosen']}.pt"],
            "C_app": [MODEL_DIR / f"C_app_without_{f}.pt" for f in study.FARMS]}


def freeze() -> None:
    report = read_report()
    for part in ("train", "validate", "app"):
        if report[part]["git_dirty"]:
            raise ValueError(f"--{part} ran from a tree with uncommitted changes")
    files = frozen_files(report)
    md5 = md5s([p for ps in files.values() for p in ps])
    trained = {**report["train"]["outputs_md5"], **report["app"]["outputs_md5"]}
    for key, value in md5.items():
        if trained.get(key) != value:
            raise ValueError(f"{key} is not the model of {REPORT.name}")
    chosen = report["validate"]["choice"]["chosen"]
    frozen = {
        "design": "C",
        "rule": ("docs/study_protocol.md, Scoring once: from the commit of this file on, Design C does not change; "
                 "2024 and 2025 predictions of C are accepted only from these model files"),
        "chosen_configuration": chosen,
        "hyperparameters": {**report["train"]["configs"][chosen], **report["train"]["arch"],
                            **report["train"]["train"]},
        "parameters": report["train"]["fits"][chosen]["parameters"],
        "history_inputs": report["train"]["history_inputs"], "query_inputs": report["train"]["query_inputs"],
        "selection": report["validate"]["choice"],
        "methods": {m: {"variant": TEST_METHODS[m], "model_files": [str(p.relative_to(PROJECT_ROOT)) for p in ps]}
                    for m, ps in files.items()},
        "seed": SEED, "threads": report["train"]["threads"], "torch": report["train"]["torch"],
        "app_first_origin": str(APP_FIRST_ORIGIN),
        "training_commands": {p: report[p]["command"] for p in ("train", "validate", "app")},
        "trained_at_commits": {p: report[p]["git_commit"] for p in ("train", "validate", "app")},
        "predict_command": "python scripts/study_design_c.py --predict <split>",
        "model_files_md5": md5,
        "training_inputs_md5": report["train"]["inputs_md5"],
    }
    out = predictions.FROZEN_DIR / "C.json"
    study.write_json(out, frozen)
    print(f"saved {out.relative_to(PROJECT_ROOT)}; commit it to freeze Design C")


def predict_split(split: str) -> None:
    """C on the scored windows of *split*; C_app, each farm by the model
    trained without it, on those from APP_FIRST_ORIGIN on of APP_SPLITS.
    Reads no measured power after any origin."""
    report = read_report()
    windows = predictions.scored_windows(split)
    for method, files in frozen_files(report).items():
        if method == "C_app" and split not in APP_SPLITS:
            continue
        w = windows[windows["origin"] >= APP_FIRST_ORIGIN].reset_index(drop=True) if method == "C_app" else windows
        values = np.empty((len(w), H, len(predictions.QUANTILES)))
        started, facts = time.time(), {}
        for farm, path in (zip(study.FARMS, files) if method == "C_app" else [(None, files[0])]):
            rows = np.ones(len(w), dtype=bool) if farm is None else (w["farm"] == farm).to_numpy()
            if rows.any():
                values[rows], facts[farm or "all"] = predict(path, w[rows].reset_index(drop=True))
        store(method, values, w, files, {"config": report["validate"]["choice"]["chosen"],
                                         "variant": TEST_METHODS[method], "runs": facts}, split)
        print(f"{method}: {len(w)} {split} windows ({time.time() - started:.0f} s)", flush=True)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--train", action="store_true")
    mode.add_argument("--validate", action="store_true")
    mode.add_argument("--app", action="store_true")
    mode.add_argument("--freeze", action="store_true")
    mode.add_argument("--predict", choices=list(study.ISSUED_SPLITS))
    args = p.parse_args()
    torch.set_num_threads(THREADS)
    torch.set_flush_denormal(True)
    if args.train:
        train_mode()
    elif args.validate:
        validate_mode()
    elif args.app:
        app_mode()
    elif args.freeze:
        freeze()
    else:
        predict_split(args.predict)


if __name__ == "__main__":
    main()
