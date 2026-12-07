#!/usr/bin/env python3
"""Post hoc, added after the one scoring: the start hour of a window as a stand-in for its
turbine.

Not part of the protocol's plan of the one scoring. Reads the window index, the hourly SCADA,
the 2023 analysis weather, the stored predictions (through the scorer's loader: the frozen
methods with their freeze guard, the supplementary S_srv_ models after the record check of
scripts/supplementary_score.py) and the frozen models C1 and A2, on the CPU with 2 threads.
Nothing is trained, stored or scored again, and no 2024 or 2025 window is predicted.

study.grid_origins staggers the turbines of a farm over the day: in training every window of a
turbine starts at the same hour (UTC), a different one for each turbine of the farm. A model
that reads the clock (C reads the hour of day in its history and its queries; A reads the hour
of each forecast hour) can tell the turbines of a farm apart from it in training. The 2024 and
2025 grids give most turbines other hours.

1. Start hours. For every split of the window index (all windows), each turbine's start hours;
   for the turbines of the validation, test and confirmation splits the training hour, whether
   it is kept, and the turbine that had the split's hour in training (the hour's owner), if any.
2. Corrections in the stored forecasts. Per turbine, the mean over windows and hours 1-24 of
   the median forecast minus the forecast through the fitted curve (points of rated power): of
   A2, B2 and C1 on the 2023 validation windows; of A, B, C, A without turbine
   (S_srv_A2_no_turbine_seed0-2) and C retrained (S_srv_C1_seed0-2) on the 2024 and 2025
   windows. Per farm and set: the spread (standard deviation over turbines) of the corrections,
   and their correlation over turbines with the validation correction of the turbine itself and
   with that of the owner of the turbine's start hour (references: A2 for A and A without
   turbine, B2 for B, C1 for C and its seeds).
3. Direct run on 2023 windows with the analysis weather: frozen C1, the median model of frozen
   A2 (its quantile model 0.5, clipped to [0, rated]) and the forecast through the fitted curve,
   hours 1-24, on (i) the stored validation windows; (ii) the same turbines with every start at
   00 UTC; (iii) each turbine at its start hour of the primary 2024 grid; (iv) at Kelmarsh,
   every turbine at each of the six training start hours. Windows of (ii)-(iv): one per day of
   2023 at the given hour, from 240 h after the start of the split to 168 h before its end, kept
   if all 408 hours are in the hourly table (the rules of study.grid_origins and
   scripts/build_windows.py; on the validation start hours they give the stored validation
   windows, which is checked). On (i) the run must reproduce the stored predictions: C1's 19
   quantiles on every window; A2's 19 quantile models, sorted and clipped as stored, on a
   sample of REPRODUCTION_SAMPLE windows per farm (seed 0; all 19 models on every window of
   every case would take about half an hour on two threads, which is why the cases use the
   median model alone); and how far the median model alone lies from the stored point forecast
   of A2 (the median of the sorted quantiles). Day-ahead MAE per farm and farm average, and C's
   skill against A's median model (on (i) also against the stored A2) with the study's intervals
   (14-day blocks from 1 January 2023, drawn per farm, 2,000 resamples, seed 0).
4. Validation skill of C1 against A2 by farm, as stored in outputs/study/scores_validation.json.
5. By turbine on the primary 2024 test windows: start hours, owner, windows, day-ahead MAE of A,
   B, C and the fitted curve, and the corrections of A, B and C beside the validation
   corrections of the turbine and of the hour's owner.
6. How much of C's test gap to A (day-ahead MAE of C minus that of A, farm average), and of its
   growth from validation, the change of start hour reproduces on 2023 (the hour effect: the
   change of the gap of C to A's median model between the stored and the changed start hours),
   with the arithmetic.

Writes outputs/study/posthoc/start_hour.json.

Usage (from the repository root):
    python scripts/posthoc_start_hour.py
"""

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT, PROJECT_ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import build_windows as bw  # noqa: E402
import study_design_a as A  # noqa: E402
import study_design_c as C  # noqa: E402
import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "start_hour.json"
THREADS = 2
DAY = 24  # hours 1-24, the day-ahead horizon
CHOSEN = {"A": "A2", "B": "B2", "C": "C1"}
SEEDS = (0, 1, 2)
# Stored methods on the 2024 and 2025 windows, with the validation method whose correction is their reference
STORED = {"A": ("A", "A2"), "B": ("B", "B2"), "C": ("C", "C1"),
          **{f"A_no_turbine_seed{k}": (f"S_srv_A2_no_turbine_seed{k}", "A2") for k in SEEDS},
          **{f"C_seed{k}": (f"S_srv_C1_seed{k}", "C1") for k in SEEDS}}
ISSUED = ["test", "confirmation", "test_dense", "confirmation_dense"]
SPLIT_ORDER = ["train", "validation", "test", "confirmation", "test_dense", "confirmation_dense"]
MATRIX_FARM = "kelmarsh"
REPRODUCTION_SAMPLE = 100  # windows per farm on which A2's 19 quantile models are run


# --- 1. Start hours ------------------------------------------------------------------------------

def hours_by_turbine(windows: pd.DataFrame) -> dict[str, dict[str, list[int]]]:
    """farm -> turbine -> sorted start hours (UTC) of *windows*."""
    out = {}
    for (farm, turbine), g in windows.groupby(["farm", "turbine"]):
        out.setdefault(farm, {})[turbine] = sorted({int(h) for h in g["origin"].dt.hour})
    return out


def owners(train_hours: dict[str, dict[str, list[int]]]) -> dict[str, dict[int, str]]:
    """farm -> training start hour -> the turbine that has it (each training turbine has one hour)."""
    out = {}
    for farm, by_turbine in train_hours.items():
        for turbine, hours in by_turbine.items():
            if len(hours) != 1:
                raise ValueError(f"{farm} {turbine} has {len(hours)} training start hours")
            if hours[0] in out.setdefault(farm, {}):
                raise ValueError(f"{farm}: two training turbines start at {hours[0]} UTC")
            out[farm][hours[0]] = turbine
    return out


def start_hours(index: pd.DataFrame) -> tuple[dict, dict]:
    """Report section 1, and for every split farm -> turbine -> (hour, owner of the hour or None)."""
    by_split = {s: hours_by_turbine(index[index["split"] == s]) for s in SPLIT_ORDER}
    owner = owners(by_split["train"])
    train = by_split["train"]
    report, single = {"hours_by_split": by_split, "training_hour_owner": owner, "kept": {}}, {}
    for split in SPLIT_ORDER[1:]:
        single[split], kept = {}, {}
        for farm, by_turbine in by_split[split].items():
            rows = {}
            for turbine, hours in by_turbine.items():
                if len(hours) != 1:
                    raise ValueError(f"{split} {farm} {turbine}: more than one start hour")
                h = hours[0]
                rows[turbine] = {"hour": h, "training_hour": train[farm][turbine][0],
                                 "kept": train[farm][turbine][0] == h, "owner_of_hour": owner[farm].get(h)}
                single[split].setdefault(farm, {})[turbine] = (h, owner[farm].get(h))
            kept[farm] = {"turbines": len(rows), "with_training_hour": sum(r["kept"] for r in rows.values()),
                          "distinct_hours": len({r["hour"] for r in rows.values()}), "by_turbine": rows}
        report["kept"][split] = kept
    return report, single


# --- 2. Corrections in the stored forecasts --------------------------------------------------------

def correction(windows: pd.DataFrame, median: np.ndarray, curve: np.ndarray) -> np.ndarray:
    """Per window: mean over hours 1-24 of median minus curve (MW arrays (n, >=24)), points of rated power."""
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()
    return 100 * (median[:, :DAY] - curve[:, :DAY]).mean(axis=1) / rated


def by_turbine(windows: pd.DataFrame, values: np.ndarray) -> dict[str, pd.Series]:
    """farm -> mean of a per-window value by turbine."""
    s = pd.Series(values)
    return {farm: s[(windows["farm"] == farm).to_numpy()].groupby(
        windows.loc[windows["farm"] == farm, "turbine"].to_numpy()).mean() for farm in windows["farm"].unique()}


def correlation(a: pd.Series, b: pd.Series) -> float | None:
    """Pearson correlation of two series over their common index (None if fewer than 3 pairs or
    either is constant)."""
    both = pd.concat([a, b], axis=1, join="inner").dropna()
    if len(both) < 3 or (both.nunique() < 2).any():
        return None
    return float(np.corrcoef(both.iloc[:, 0], both.iloc[:, 1])[0, 1])


def owner_reference(turbines, hours: dict[str, tuple[int, str | None]], reference: pd.Series) -> pd.Series:
    """For each turbine, the reference value of the owner of its start hour (NaN if the hour has
    no owner or the owner has no reference value)."""
    return pd.Series({t: reference.get(hours[t][1], np.nan) if hours[t][1] is not None else np.nan
                      for t in turbines}, dtype=float)


def summarise(corr: dict[str, pd.Series], reference: dict[str, pd.Series], refs: dict[str, str],
              hours: dict[str, tuple[int, str | None]]) -> dict:
    """Spread and correlations of one farm's corrections (method -> by turbine)."""
    out = {"start_hour": {t: hours[t][0] for t in sorted(hours)},
           "owner_of_hour": {t: hours[t][1] for t in sorted(hours)}, "methods": {}}
    for label, c in corr.items():
        ref = reference[refs[label]]
        out["methods"][label] = {
            "reference": refs[label],
            "by_turbine": {t: float(v) for t, v in c.items()},
            "spread_sd": float(c.std(ddof=1)), "range": [float(c.min()), float(c.max())],
            "corr_with_own_validation_correction": correlation(c, ref),
            "corr_with_hour_owner_validation_correction": correlation(c, owner_reference(c.index, hours, ref))}
    return out


def stored_corrections(index: pd.DataFrame, single: dict) -> tuple[dict, dict, list[Path]]:
    """Report section 2, the validation corrections by farm and method, and the files read."""
    files = []
    valid = predictions.scored_windows("validation", index)
    med = posthoc.medians([*CHOSEN.values(), "nwp_fitted"], "validation", valid)
    files += [predictions.path(m, "validation") for m in med]
    target = features.window_scada(valid, "target")["power"]
    val = {m: by_turbine(valid, correction(valid, med[m], med["nwp_fitted"])) for m in CHOSEN.values()}
    curve_bias = by_turbine(valid, correction(valid, target, med["nwp_fitted"]))  # measured minus curve
    report = {"validation": {}}
    for farm in study.FARMS:
        report["validation"][farm] = {
            "start_hour": {t: single["validation"][farm][t][0] for t in sorted(single["validation"][farm])},
            "by_turbine": {m: {t: float(v) for t, v in val[m][farm].items()} for m in val},
            "measured_minus_curve": {t: float(v) for t, v in curve_bias[farm].items()},
            "corr_C1_with_A2": correlation(val["C1"][farm], val["A2"][farm]),
            "corr_B2_with_A2": correlation(val["B2"][farm], val["A2"][farm]),
            "spread_sd": {m: float(val[m][farm].std(ddof=1)) for m in val}}
    for split in ISSUED:
        windows = predictions.scored_windows(split, index)
        labels = [k for k, (m, _) in STORED.items() if predictions.path(m, split).exists()]
        med = posthoc.medians([STORED[k][0] for k in labels] + ["nwp_fitted"], split, windows)
        files += [predictions.path(m, split) for m in med]
        corr = {k: by_turbine(windows, correction(windows, med[STORED[k][0]], med["nwp_fitted"])) for k in labels}
        report[split] = {}
        for farm in windows["farm"].unique():
            report[split][farm] = summarise({k: corr[k][farm] for k in labels},
                                            {m: val[m][farm] for m in val}, {k: STORED[k][1] for k in labels},
                                            single[split][farm])
    return report, val, files


# --- 3. Direct run on 2023 -----------------------------------------------------------------------

def daily_windows(cases: list[tuple[str, str, int]]) -> pd.DataFrame:
    """2023 windows for (farm, turbine, hour) cases: one origin per day at the hour, from 240 h
    after the start of the validation split to 168 h before its end, kept if all 408 hours are in
    the farm's hourly table."""
    start, end = study.SPLITS["validation"]
    hours = {}
    rows = []
    for farm, turbine, hour in cases:
        if farm not in hours:
            hourly = study.read_hourly(farm)
            hours[farm] = {t: bw.hour_numbers(g["time"]) for t, g in hourly.groupby("TurbID")}
        first = start + pd.Timedelta(hours=study.LOOKBACK_HOURS + hour)
        origins = pd.Series(pd.date_range(first, end - pd.Timedelta(hours=study.EMBARGO_HOURS), freq="24h"))
        keep = bw.complete(hours[farm][turbine], bw.hour_numbers(origins))
        rows += [(farm, turbine, o) for o in origins[keep]]
    w = pd.DataFrame(rows, columns=["farm", "turbine", "origin"]).assign(split="validation", nwp_init=pd.NaT)
    w["nwp_init"] = pd.to_datetime(w["nwp_init"], utc=True)
    return w.sort_values(predictions.KEYS).reset_index(drop=True)[["farm", "turbine", "split", "origin", "nwp_init"]]


def a_quantiles(windows: pd.DataFrame, models: list) -> np.ndarray:
    """Hours 1-24 of A's quantile *models* in MW (n, 24, len(models)), each clipped to [0, rated]
    and, for all 19, sorted as stored (scripts/study_design_a.py predict)."""
    n = len(windows)
    x = A.inputs(windows, "full")
    x = x.reshape(n, study.HORIZON_HOURS, -1)[:, :DAY].reshape(n * DAY, -1)
    raw = np.column_stack([m.predict(x) for m in models]).reshape(n, DAY, -1)
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None, None]
    return np.clip(np.sort(raw, axis=2), 0.0, 1.0) * rated


def run_frozen(windows: pd.DataFrame, a_models: list) -> dict[str, np.ndarray]:
    """Hours 1-24 in MW: C1's quantiles (n, 24, 19), A2's median model alone (n, 24), and the
    forecast through the fitted curve (n, 24)."""
    c, _ = C.predict(C.MODEL_DIR / f"{CHOSEN['C']}.pt", windows)
    wind = features.window_weather(windows)["wind_speed"][:, features.PRE_HOURS:features.PRE_HOURS + DAY]
    curve = np.empty_like(wind)
    for farm in windows["farm"].unique():
        rows = (windows["farm"] == farm).to_numpy()
        curve[rows] = features.fitted_curve(farm)(wind[rows])
    return {"C": c[:, :DAY], "A_median_model": a_quantiles(windows, [a_models[9]])[:, :, 0], "nwp_fitted": curve}


def day_ahead(windows: pd.DataFrame, med: dict[str, np.ndarray], target: np.ndarray) -> dict:
    """MAE over hours 1-24 per farm and farm average (% of rated), and C's skill against A's
    median model (and against the stored A2 when med has "A") with the study's intervals."""
    farms = [f for f in study.FARMS if f in set(windows["farm"])]
    rows = {f: (windows["farm"] == f).to_numpy() for f in farms}
    s = {f: {m: posthoc.sums(v[rows[f]], target[rows[f]], study.FARMS[f]["rated_mw"], slice(0, DAY))
             for m, v in med.items()} for f in farms}
    block = {f: sc.blocks(windows[rows[f]], "validation") for f in farms}
    mae = {m: {f: 100 * float(s[f][m]["abs"].sum()) / (DAY * rows[f].sum()) for f in farms} for m in med}
    for m in mae:
        mae[m]["farm_average"] = float(np.mean([mae[m][f] for f in farms]))
    refs = [r for r in ("A_median_model", "A") if r in med]
    out = {"windows": {f: int(rows[f].sum()) for f in farms}, "mae24": mae}
    for ref in refs:
        out[f"gap_C_minus_{ref}_points"] = mae["C"]["farm_average"] - mae[ref]["farm_average"]
        out[f"skill_C_vs_{ref}"] = posthoc.skill(s, block, farms, "C", ref, "abs", DAY, False)
    return out


def turbine_means(windows: pd.DataFrame, med: dict[str, np.ndarray], target: np.ndarray) -> pd.DataFrame:
    """Per window: corrections (median - curve) of C and A's median model and day-ahead MAE of
    both and of the curve."""
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()
    out = windows[["farm", "turbine"]].assign(hour=windows["origin"].dt.hour.to_numpy())
    for m in ("C", "A_median_model", "nwp_fitted"):
        out[f"mae_{m}"] = 100 * np.abs(target - med[m]).mean(axis=1) / rated
        if m != "nwp_fitted":
            out[f"correction_{m}"] = correction(windows, med[m], med["nwp_fitted"])
    return out


def effects(cells: pd.DataFrame) -> dict:
    """Two-way decomposition of a turbine x hour table of means: spread (SD) of the turbine means
    and of the hour means, and of what is left."""
    grand = cells.values.mean()
    rows, cols = cells.mean(axis=1) - grand, cells.mean(axis=0) - grand
    resid = cells.values - grand - rows.values[:, None] - cols.values[None, :]
    return {"sd_of_turbine_means": float(rows.std(ddof=1)), "sd_of_hour_means": float(cols.std(ddof=1)),
            "sd_of_residual": float(resid.std(ddof=1))}


def direct_run(index: pd.DataFrame, single: dict) -> dict:
    a_models = pickle.loads((A.MODEL_DIR / f"{CHOSEN['A']}.pkl").read_bytes())
    stored = predictions.scored_windows("validation", index)
    valid = single["validation"]
    test = single["test"]
    cases = {
        "stored_validation_windows": None,
        "all_starts_00_utc": [(f, t, 0) for f in valid for t in valid[f]],
        "primary_test_start_hour": [(f, t, test[f][t][0]) for f in valid for t in valid[f]],
    }
    out, timing = {}, {}
    own = daily_windows([(f, t, valid[f][t][0]) for f in valid for t in valid[f]])
    if list(own[predictions.KEYS].itertuples(index=False)) != list(stored[predictions.KEYS].itertuples(index=False)):
        raise ValueError("the daily rule on the validation start hours does not give the stored validation windows")
    for name, spec in cases.items():
        started = time.time()
        windows = stored[own.columns].reset_index(drop=True) if spec is None else daily_windows(spec)
        med_q = run_frozen(windows, a_models)
        target = features.window_scada(windows, "target")["power"][:, :DAY]
        med = {"C": med_q["C"][:, :, 9], "A_median_model": med_q["A_median_model"], "nwp_fitted": med_q["nwp_fitted"]}
        if spec is None:
            out["reproduction"] = reproduction(windows, med_q, a_models)
            med["A"] = stored_values("A2", windows)[:, :, 9]
        out[name] = day_ahead(windows, med, target)
        means = turbine_means(windows, med, target)
        out[name]["by_farm_spread_of_corrections_sd"] = {
            f: {m: float(g.groupby("turbine")[f"correction_{m}"].mean().std(ddof=1)) for m in ("C", "A_median_model")}
            for f, g in means.groupby("farm")}
        timing[name] = round(time.time() - started)
    started = time.time()
    train = hours_by_turbine(index[index["split"] == "train"])[MATRIX_FARM]
    turbines = sorted(valid[MATRIX_FARM])
    hours = sorted({train[t][0] for t in turbines})
    windows = daily_windows([(MATRIX_FARM, t, h) for t in turbines for h in hours])
    med_q = run_frozen(windows, a_models)
    target = features.window_scada(windows, "target")["power"][:, :DAY]
    med = {"C": med_q["C"][:, :, 9], "A_median_model": med_q["A_median_model"], "nwp_fitted": med_q["nwp_fitted"]}
    means = turbine_means(windows, med, target)
    matrix = {"farm": MATRIX_FARM, "training_hour": {t: train[t][0] for t in turbines},
              "windows": int(len(windows)), "tables": {}, "decomposition": {}}
    for col in ("correction_C", "correction_A_median_model", "mae_C", "mae_A_median_model", "mae_nwp_fitted"):
        cells = means.pivot_table(index="turbine", columns="hour", values=col, aggfunc="mean")
        matrix["tables"][col] = {t: {str(h): float(cells.loc[t, h]) for h in hours} for t in turbines}
        if col.startswith("correction"):
            matrix["decomposition"][col] = effects(cells)
    matrix["windows_by_turbine_and_hour"] = {t: {str(h): int(((means["turbine"] == t) & (means["hour"] == h)).sum())
                                                 for h in hours} for t in turbines}
    own_hour = means["hour"].to_numpy() == means["turbine"].map(matrix["training_hour"]).to_numpy()
    matrix["mae24_at_own_training_hour_and_at_others"] = {
        m: {"own": float(means.loc[own_hour, f"mae_{m}"].mean()), "others": float(means.loc[~own_hour, f"mae_{m}"].mean())}
        for m in ("C", "A_median_model", "nwp_fitted")}
    out["kelmarsh_every_training_hour"] = matrix
    timing["kelmarsh_every_training_hour"] = round(time.time() - started)
    out["seconds"] = timing
    return out


def stored_values(method: str, windows: pd.DataFrame) -> np.ndarray:
    """Hours 1-24 of the stored validation predictions of *method* on *windows* (n, 24, 19)."""
    w, values, _ = predictions.read(method, "validation")
    pos = pd.MultiIndex.from_frame(w[predictions.KEYS]).get_indexer(pd.MultiIndex.from_frame(windows[predictions.KEYS]))
    if (pos < 0).any():
        raise ValueError(f"a window has no stored {method} prediction")
    return values[pos][:, :DAY]


def reproduction(windows: pd.DataFrame, med_q: dict, a_models: list) -> dict:
    """How closely the direct run on the stored validation windows gives the stored predictions."""
    diff = np.abs(stored_values("C1", windows) - med_q["C"])
    out = {"C1": {"compared": "all 19 quantiles, hours 1-24, every window", "windows": int(len(windows)),
                  "max_abs_diff_mw": float(diff.max()), "identical": bool((diff == 0).all())}}
    rng = np.random.default_rng(0)
    rows = np.sort(np.concatenate([rng.choice(np.flatnonzero((windows["farm"] == f).to_numpy()), REPRODUCTION_SAMPLE,
                                              replace=False) for f in windows["farm"].unique()]))
    sample = windows.iloc[rows].reset_index(drop=True)
    diff = np.abs(stored_values("A2", sample) - a_quantiles(sample, a_models))
    out["A2"] = {"compared": f"all 19 quantiles, hours 1-24, {REPRODUCTION_SAMPLE} windows per farm (seed 0)",
                 "windows": int(len(sample)), "max_abs_diff_mw": float(diff.max()), "identical": bool((diff == 0).all())}
    stored_median = stored_values("A2", windows)[:, :, 9]
    diff = np.abs(stored_median - med_q["A_median_model"])
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None]
    out["A2_median_model_against_stored_A2_median"] = {
        "windows": int(len(windows)), "max_abs_diff_mw": float(diff.max()),
        "mean_abs_diff_pct_rated": float(100 * (diff / rated).mean()),
        "share_of_hours_identical": float((diff == 0).mean())}
    return out


# --- 4-6 ---------------------------------------------------------------------------------------------

def stored_validation_skill() -> dict:
    s = json.loads((study.OUTPUT_DIR / "scores_validation.json").read_text())
    return {"file": "outputs/study/scores_validation.json",
            "skill_C1_vs_A2_mae24": s["skill"]["C1 vs A2"]["mae"]["24"],
            "mae24": {m: s["errors_pct_rated"]["mae"]["24"][m] for m in ("A2", "C1", "B2", "nwp_fitted")}}


def primary_by_turbine(index: pd.DataFrame, hours: dict, single: dict, val: dict) -> list[dict]:
    windows = predictions.scored_windows("test", index)
    med = posthoc.medians(["A", "B", "C", "nwp_fitted"], "test", windows)
    target = features.window_scada(windows, "target")["power"][:, :DAY]
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()
    frame = windows[["farm", "turbine"]].copy()
    for m in med:
        frame[f"mae_{m}"] = 100 * np.abs(target - med[m][:, :DAY]).mean(axis=1) / rated
        if m != "nwp_fitted":
            frame[f"correction_{m}"] = correction(windows, med[m], med["nwp_fitted"])
    rows = []
    for (farm, turbine), g in frame.groupby(["farm", "turbine"], sort=False):
        hour, owner = single["test"][farm][turbine]
        row = {"farm": farm, "turbine": turbine, "test_start_hour": hour,
               "training_start_hour": hours["kept"]["test"][farm]["by_turbine"][turbine]["training_hour"],
               "owner_of_test_hour": owner, "windows": int(len(g)),
               **{f"mae24_{m}": float(g[f"mae_{m}"].mean()) for m in med},
               **{f"correction_{m}": float(g[f"correction_{m}"].mean()) for m in ("A", "B", "C")}}
        for m, ref in (("A", "A2"), ("B", "B2"), ("C", "C1")):
            row[f"validation_correction_{ref}_own"] = float(val[ref][farm][turbine]) if turbine in val[ref][farm] else None
            row[f"validation_correction_{ref}_owner"] = (float(val[ref][farm][owner])
                                                         if owner is not None and owner in val[ref][farm] else None)
        rows.append(row)
    return rows


def shares(direct: dict) -> dict:
    """Section 6: the hour effect on 2023 against the stored gaps of C to A, farm average, hours 1-24."""
    stored = {}
    for run, (c, a) in {"validation": ("C1", "A2"), "test": ("C", "A"), "test_dense": ("C", "A")}.items():
        e = json.loads((study.OUTPUT_DIR / f"scores_{run}.json").read_text())["errors_pct_rated"]["mae"]["24"]
        stored[run] = {"C": e[c]["farm_average"], "A": e[a]["farm_average"]}
        stored[run]["gap"] = stored[run]["C"] - stored[run]["A"]
    g0 = direct["stored_validation_windows"]["gap_C_minus_A_median_model_points"]
    out = {"what": ("stored gaps are the day-ahead MAE of C minus that of A, farm average, points of rated power; "
                    "the hour effect is the 2023 gap of C to A's median model with the changed start hours minus "
                    "the same gap with the stored ones; it is taken to apply unchanged to the 2024 windows, which "
                    "is an assumption"),
           "stored_gaps": stored, "direct_run_gap_stored_hours": g0, "cases": {}}
    for case, run in (("primary_test_start_hour", "test"), ("all_starts_00_utc", "test_dense")):
        g = direct[case]["gap_C_minus_A_median_model_points"]
        effect = g - g0
        test_gap, growth = stored[run]["gap"], stored[run]["gap"] - stored["validation"]["gap"]
        out["cases"][case] = {
            "compared_with": run, "direct_run_gap": g, "hour_effect": effect,
            "share_of_test_gap": effect / test_gap, "share_of_growth_from_validation": effect / growth,
            "arithmetic": {
                "hour_effect": f"{g:.3f} - {g0:.3f} = {effect:.3f}",
                "share_of_test_gap": f"{effect:.3f} / {test_gap:.3f} = {effect / test_gap:.3f}",
                "growth_from_validation": f"{stored[run]['gap']:.3f} - {stored['validation']['gap']:.3f} = {growth:.3f}",
                "share_of_growth_from_validation": f"{effect:.3f} / {growth:.3f} = {effect / growth:.3f}"}}
    return out


def main() -> None:
    torch.set_num_threads(THREADS)
    torch.set_flush_denormal(True)  # as C was trained and predicted (study_design_c.py main)
    index = study.read_windows()
    hours, single = start_hours(index)
    corrections, val, files = stored_corrections(index, single)
    direct = direct_run(index, single)
    result = {
        **study.provenance("scripts/posthoc_start_hour.py",
                           [study.WINDOWS_PATH, A.MODEL_DIR / f"{CHOSEN['A']}.pkl", C.MODEL_DIR / f"{CHOSEN['C']}.pt",
                            *sorted(set(files))], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "start_hours": hours,
        "stored_corrections": corrections,
        "direct_run_2023": direct,
        "validation_skill_by_farm": stored_validation_skill(),
        "primary_test_by_turbine": primary_by_turbine(index, hours, single, val),
        "share_of_gap": shares(direct),
        "not_run": "B: its sampler was not rerun (it needs the GPU sampling of 50 draws per window)",
        "units": ("corrections and MAE in points / % of rated power over hours 1-24; hours UTC; correlations over "
                  "the turbines of one farm (Pearson); spread = standard deviation over turbines"),
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    for case in ("stored_validation_windows", "all_starts_00_utc", "primary_test_start_hour"):
        d = direct[case]
        sk = d["skill_C_vs_A_median_model"]["farm_average"]
        print(case, d["windows"], {m: round(v["farm_average"], 3) for m, v in d["mae24"].items()},
              round(sk["skill"], 4), [round(x, 4) for x in sk["ci95"]], sk["verdict"])


if __name__ == "__main__":
    main()
