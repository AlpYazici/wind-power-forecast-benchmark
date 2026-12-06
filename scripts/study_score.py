#!/usr/bin/env python3
"""Score stored predictions of the forecasting study (src/study/predictions.py)
on the windows of one split, as fixed in docs/study_protocol.md (Scoring).

For every method: MAE, RMSE and the probabilistic score (twice the mean
pinball loss over the 19 quantile levels) over forecast hours 1..h, h = 24,
48, 72 and 168, in % of each farm's rated power, per farm and as the mean of
the farms (farm_average, each farm weighted equally). The point forecast is
the median. For every pair "X:Y" given, the skill of X against Y,
1 - error(X) / error(Y), per farm and as a farm average, with 95% and 97.5%
intervals from the protocol's block bootstrap (scripts/benchmark_pooled.py:
2,000 resamples of the 14-day blocks of origins, counted from the start of the
split's period, drawn separately for each farm, seed 0); "beats" or "loses"
when the whole interval lies above or below 0. And, for calibration, the share
of measured hours at or below each quantile, by lead day (hours 1-24 are day 1),
and by lead day the MAE, the mean error (measured minus median), the
probabilistic score and the mean width of the 5-95% band, in % of rated power.

Windows: predictions.scored_windows of the split (with --farms, of those farms
only; with --first_origin, of the origins at or after it, as the app test of
the protocol's Changes, amendment 4, which starts at 2024-03-24 12:00). Every
method must cover at least these windows; only these are scored. Predictions
of a trained design on 2024 or 2025 windows are scored only if the design's
frozen configuration is committed and lists the model files they came from
(predictions.require_frozen).

--recalibrate scores every forecast-driven method (a design, or the forecast
through the library or fitted curve) after the rolling recalibration of the
protocol's Changes, amendment 3 (src/study/recalibration.py): fitted on the
method's own raw forecasts on the dense windows of RECALIBRATION_POOL[split]
(for 2025 windows, the 2024 dense windows too). The other methods (persistence,
climatology, climatological distribution, blend, published WindFM) are scored
raw. The result file then holds, per method, farm and lead day, the share of
windows corrected and the mean a (% of rated power), b and s.

--check_stored instead re-derives, from baseline predictions on the Kelmarsh
and Penmanshiel 2024 test windows, numbers stored by scripts/benchmark_issued_forecast.py
in outputs/benchmark/<farm>_2024/nwp_baseline/results_nwp.json, and writes
the differences.

Usage (from the repository root):
    python scripts/study_score.py --split validation \\
        --methods persistence,climatology,blend,nwp_fitted --skill blend:persistence \\
        --out outputs/study/scores_validation.json
    python scripts/study_score.py --check_stored --out outputs/study/scorer_check.json
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import benchmark_tables as et  # noqa: E402
import benchmark_pooled as pe  # noqa: E402
from src.data import study  # noqa: E402
from src.study import baselines, features, predictions, recalibration  # noqa: E402

HORIZONS = [24, 48, 72, 168]
BLOCK_HOURS = 336
SEED = 0
METRICS = {"mae": ("abs", False), "rmse": ("sq", True), "prob": ("pin", False)}
METRIC_NAMES = {"mae": "MAE", "rmse": "RMSE", "prob": "probabilistic score"}
INTERVALS = {"ci95": (2.5, 97.5), "ci975": (1.25, 98.75)}
DAYS = study.HORIZON_HOURS // 24
# Dense splits whose raw forecasts recalibrate the windows of a split (amendment 3)
RECALIBRATION_POOL = {"test": ["test_dense"], "test_dense": ["test_dense"],
                      "confirmation": ["test_dense", "confirmation_dense"],
                      "confirmation_dense": ["test_dense", "confirmation_dense"]}


def window_sums(values: np.ndarray, target: np.ndarray, h: int) -> dict[str, np.ndarray]:
    """Per-window sums over hours 1..h (MW, MW^2): absolute and squared error
    of the median, and the probabilistic score."""
    v, y = values[:, :h], target[:, :h]
    err = y - v[:, :, 9]
    diff = y[:, :, None] - v
    pinball = np.maximum(predictions.QUANTILES * diff, (predictions.QUANTILES - 1) * diff)
    return {"abs": np.abs(err).sum(axis=1), "sq": (err ** 2).sum(axis=1), "pin": 2 * pinball.mean(axis=2).sum(axis=1)}


def blocks(windows: pd.DataFrame, split: str) -> np.ndarray:
    """The 14-day block of each window's origin, counted from the start of the split's period."""
    start = study.SPLITS[study.base_split(split)][0]
    return ((windows["origin"] - start) // pd.Timedelta(hours=BLOCK_HOURS)).to_numpy()


def read(method: str, split: str) -> tuple[pd.DataFrame, np.ndarray, dict]:
    """A stored prediction file, refused if the protocol does not allow it to be scored."""
    w, values, meta = predictions.read(method, split)
    if meta["design"] is not None and split in predictions.SCORE_ONCE_SPLITS:
        predictions.require_frozen(meta["design"], meta["model_files_md5"])
    return w, values, meta


def load(methods: list[str], split: str, windows: pd.DataFrame) -> dict[str, tuple[np.ndarray, dict]]:
    """Each method's values on *windows*, in their order (matched by farm,
    turbine and origin), refusing what the protocol does not allow."""
    out = {}
    for m in methods:
        w, values, meta = read(m, split)
        stored = pd.MultiIndex.from_frame(w[predictions.KEYS])
        pos = stored.get_indexer(pd.MultiIndex.from_frame(windows[predictions.KEYS])) if stored.is_unique else None
        if pos is None or (pos < 0).any():
            raise ValueError(f"{m}: its {split} windows are not the scored windows")
        out[m] = (values[pos], meta)
    return out


def forecast_driven(method: str, meta: dict) -> bool:
    """Whether the recalibration applies to *method*: a trained design or a forecast through a curve."""
    return meta["design"] is not None or method in baselines.FORECAST_DRIVEN


def recalibrated(method: str, split: str, windows: pd.DataFrame, values: np.ndarray) -> tuple[np.ndarray, dict]:
    """*values* of *method* on *windows* after the rolling recalibration, fitted
    on the method's raw forecasts on the dense windows of RECALIBRATION_POOL[split];
    and per farm and lead day the share of windows corrected and the mean a
    (% of rated), b and s over them."""
    parts = [read(method, s) for s in RECALIBRATION_POOL[split]]
    dense = pd.concat([w for w, _, _ in parts], ignore_index=True)
    dense_values = np.concatenate([v for _, v, _ in parts])
    dense_target = features.window_scada(dense, "target")["power"]
    out, log = recalibration.recalibrate(windows, values, dense, dense_values, dense_target)
    summary = {}
    for farm, g in log.groupby("farm", sort=False):
        rated = study.FARMS[farm]["rated_mw"]
        by_day = {}
        for day, x in g.groupby("lead_day"):
            fitted = x.dropna(subset=["a"])
            by_day[str(day)] = {"share_corrected": len(fitted) / len(x), "a_pct_rated": None, "b": None, "s": None}
            if len(fitted):
                by_day[str(day)].update(a_pct_rated=float(100 * fitted["a"].mean() / rated),
                                        b=float(fitted["b"].mean()), s=float(fitted["s"].mean()))
        summary[farm] = by_day
    return out, {"dense_splits": RECALIBRATION_POOL[split], "by_farm_and_lead_day": summary}


def by_lead_day(values: np.ndarray, target: np.ndarray, rated: float) -> dict:
    """MAE, mean error (measured - median), probabilistic score and mean 5-95%
    band width, % of rated, over the hours of each lead day."""
    out = {}
    for d in range(DAYS):
        hours = slice(24 * d, 24 * (d + 1))
        v, y = values[:, hours], target[:, hours]
        s, n = window_sums(v, y, 24), y.size
        out[str(d + 1)] = {"mae": 100 * float(s["abs"].sum()) / n / rated,
                           "mean_error": 100 * float((y - v[:, :, 9]).mean()) / rated,
                           "prob": 100 * float(s["pin"].sum()) / n / rated,
                           "band_5_95": 100 * float((v[:, :, -1] - v[:, :, 0]).mean()) / rated}
    return out


def interval(boot: np.ndarray, point: float) -> dict:
    out = {"skill": float(point)}
    for name, q in INTERVALS.items():
        lo, hi = np.percentile(boot, q)
        out[name] = [float(lo), float(hi)]
        out["verdict" if name == "ci95" else "verdict_975"] = pe.ev.verdict(lo, hi)
    return out


def skill(sums: dict, block: dict, farms: list[str], x: str, y: str, kind: str, h: int, root: bool) -> dict:
    """Skill of x against y per farm and as a farm average (columns: x, y, window count;
    sums divided by rated power, squared for squared errors)."""
    cols = {f: np.column_stack([sums[f][x][kind], sums[f][y][kind], np.ones(len(block[f]))]) for f in farms}
    out = {}
    for name, group in [*((f, [f]) for f in farms), ("farm_average", farms)]:
        point = pe.pooled_errors(np.stack([cols[f].sum(axis=0) for f in group]), h, root)
        boot = pe.pooled_errors(pe.resampled_sums({f: cols[f] for f in group}, {f: block[f] for f in group},
                                                  [[f] for f in group], SEED), h, root)
        p, b = point[1], boot[1]  # farm average (equal to the farm's own error for one farm)
        out[name] = interval(1 - b[:, 0] / b[:, 1], 1 - p[0] / p[1])
    return out


def score(split: str, methods: list[str], pairs: list[tuple[str, str]], farms: list[str] | None = None,
          first_origin: pd.Timestamp | None = None, recalibrate: bool = False) -> dict:
    """The result file's content (without provenance)."""
    windows = predictions.scored_windows(split)
    if farms:
        windows = windows[windows["farm"].isin(farms)].reset_index(drop=True)
    if first_origin is not None:
        windows = windows[windows["origin"] >= first_origin].reset_index(drop=True)
    farms = [f for f in study.FARMS if f in set(windows["farm"])]
    loaded = load(methods, split, windows)
    fits = {}
    if recalibrate:
        if split not in RECALIBRATION_POOL:
            raise ValueError(f"the recalibration applies to 2024 and 2025 windows, not to {split}")
        for m, (v, meta) in loaded.items():
            if forecast_driven(m, meta):
                v, fits[m] = recalibrated(m, split, windows, v)
                loaded[m] = (v, meta)
    target = features.window_scada(windows, "target")["power"]
    rated = {f: study.FARMS[f]["rated_mw"] for f in farms}
    rows = {f: (windows["farm"] == f).to_numpy() for f in farms}
    block = {f: blocks(windows[rows[f]], split) for f in farms}
    result = {"split": split, "farms": farms, "first_origin": None if first_origin is None else str(first_origin),
              "n_windows": {f: int(rows[f].sum()) for f in farms},
              "n_blocks": {f: int(len(np.unique(block[f]))) for f in farms},
              "methods": {m: {"design": meta["design"], "file": str(predictions.path(m, split).relative_to(PROJECT_ROOT)),
                              "md5": study.md5(predictions.path(m, split))} for m, (_, meta) in loaded.items()},
              "recalibrated": sorted(fits) if recalibrate else None,
              "errors_pct_rated": {k: {} for k in METRICS}, "skill": {}, "calibration": {}, "by_lead_day": {}}
    for h in HORIZONS:
        sums = {f: {m: {k: s / rated[f] ** (2 if k == "sq" else 1)
                        for k, s in window_sums(v[rows[f]], target[rows[f]], h).items()}
                    for m, (v, _) in loaded.items()} for f in farms}
        for metric, (kind, root) in METRICS.items():
            table = result["errors_pct_rated"][metric].setdefault(str(h), {})
            for m in methods:
                per_farm = {f: sums[f][m][kind].sum() / (rows[f].sum() * h) for f in farms}
                per_farm = {f: np.sqrt(x) if root else x for f, x in per_farm.items()}
                table[m] = {**{f: 100 * float(x) for f, x in per_farm.items()},
                            "farm_average": 100 * float(np.mean(list(per_farm.values())))}
            for x, y in pairs:
                result["skill"].setdefault(f"{x} vs {y}", {}).setdefault(metric, {})[str(h)] = skill(
                    sums, block, farms, x, y, kind, h, root)
    for m, (v, _) in loaded.items():
        by_day = {}
        for f in farms:
            below = target[rows[f]][:, :, None] <= v[rows[f]]
            by_day[f] = {str(d + 1): [float(x) for x in below[:, 24 * d:24 * (d + 1)].mean(axis=(0, 1))]
                         for d in range(study.HORIZON_HOURS // 24)}
        by_day["farm_average"] = {d: [float(np.mean([by_day[f][d][i] for f in farms])) for i in range(19)]
                                  for d in by_day[farms[0]]}
        result["calibration"][m] = by_day
        days = {f: by_lead_day(v[rows[f]], target[rows[f]], rated[f]) for f in farms}
        days["farm_average"] = {d: {k: float(np.mean([days[f][d][k] for f in farms])) for k in days[farms[0]][d]}
                                for d in days[farms[0]]}
        result["by_lead_day"][m] = days
    if recalibrate:
        result["recalibration"] = fits
    return result


# ---------------------------------------------------------------------------
# Check against stored benchmark_issued_forecast.py results
# ---------------------------------------------------------------------------

STORED_NWP = "outputs/benchmark/{farm}_2024/nwp_baseline/results_nwp.json"
CHECKED = {"persistence": "persistence", "climatology": "climatology", "blend": "blend",
           "nwp_library": "nwp_library", "climatological_distribution": "climatology_median"}


def check_stored() -> dict:
    """Differences between scores of baseline predictions on the Kelmarsh and
    Penmanshiel 2024 test windows and the numbers benchmark_issued_forecast.py stored."""
    farms = ["kelmarsh", "penmanshiel"]
    result = score("test", list(CHECKED), [("nwp_library", "persistence")], farms)
    out = {}
    for farm in farms:
        stored = json.loads((PROJECT_ROOT / STORED_NWP.format(farm=farm)).read_text())["results"]
        diffs = {}
        for h in map(str, HORIZONS):
            if stored[h]["n_windows"] != result["n_windows"][farm]:
                raise ValueError(f"{farm}: {result['n_windows'][farm]} windows, stored {stored[h]['n_windows']}")
            for mine, theirs in CHECKED.items():
                for metric in ("mae", "rmse"):
                    a = result["errors_pct_rated"][metric][h][mine][farm]
                    diffs.setdefault(f"{mine} {metric} (% of rated)", {})[h] = abs(
                        a - stored[h]["methods"][theirs][f"{metric}_pct_rated"])
            s, t = result["skill"]["nwp_library vs persistence"]["mae"][h][farm], \
                stored[h]["skill"]["nwp_library"]["persistence"]["mae"]
            diffs.setdefault("nwp_library vs persistence, MAE skill and 95% interval", {})[h] = max(
                abs(s["skill"] - t["skill"]), *(abs(a - b) for a, b in zip(s["ci95"], t["ci95"])))
        out[farm] = {"stored": STORED_NWP.format(farm=farm), "n_windows": result["n_windows"][farm],
                     "max_abs_diff": {k: max(v.values()) for k, v in diffs.items()}}
    return {"what": ("Largest absolute difference over the four horizons between this scorer's numbers on the "
                     "baseline predictions of the Kelmarsh and Penmanshiel 2024 test windows with an issued run "
                     "and those stored by benchmark_issued_forecast.py. climatological_distribution's median is "
                     "benchmark_measured_history.py's climatology_median. Climatology and blend are fitted on the "
                     "study's hourly table, whose hour of 00:00 on 1 January pools the records of two year files; "
                     "the stored ones on the 2023 file alone."),
            "farms": out}


# ---------------------------------------------------------------------------
# Tables for docs/study.md
# ---------------------------------------------------------------------------

FARM_NAMES = {"hill_of_towie": "Hill of Towie", "kelmarsh": "Kelmarsh", "penmanshiel": "Penmanshiel",
              "farm_average": "farm average"}


def error_table(result: dict, methods: list[str], names: dict) -> str:
    """MAE / probabilistic score (% of rated) per method and farm, by horizon."""
    e = result["errors_pct_rated"]
    rows = ["| Method | Farm | " + " | ".join(f"{h} h" for h in HORIZONS) + " |", "|---|---" + "|---" * len(HORIZONS) + "|"]
    for m in methods:
        for f in [*result["farms"], "farm_average"]:
            rows.append(f"| {names[m]} | {FARM_NAMES[f]} | "
                        + " | ".join(f"{e['mae'][str(h)][m][f]:.1f} / {e['prob'][str(h)][m][f]:.1f}" for h in HORIZONS)
                        + " |")
    return "\n".join(rows)


def skill_table(result: dict, pairs: list[str], names: dict, metrics=("mae", "prob")) -> str:
    """Skill with its 95% interval and verdict, per pair, metric and farm, by horizon."""
    rows = ["| Comparison | Metric | Farm | " + " | ".join(f"{h} h" for h in HORIZONS) + " |",
            "|---|---|---" + "|---" * len(HORIZONS) + "|"]
    for pair in pairs:
        x, y = pair.split(" vs ")
        for metric in metrics:
            for f in [*result["farms"], "farm_average"]:
                cells = (result["skill"][pair][metric][str(h)][f] for h in HORIZONS)
                rows.append(f"| {names[x]} vs {names[y]} | {METRIC_NAMES[metric]} | {FARM_NAMES[f]} | "
                            + " | ".join(f"{et.skill_cell(c)} {c['verdict']}" for c in cells) + " |")
    return "\n".join(rows)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--split", choices=["validation", *study.ISSUED_SPLITS])
    p.add_argument("--methods", help="comma-separated methods of the prediction store")
    p.add_argument("--skill", default="", help="comma-separated X:Y pairs")
    p.add_argument("--farms", help="comma-separated farms (default: all with windows in the split)")
    p.add_argument("--first_origin", type=lambda t: pd.Timestamp(t, tz="UTC"),
                   help="score only the windows with an origin at or after this UTC time")
    p.add_argument("--recalibrate", action="store_true",
                   help="score the forecast-driven methods after the protocol's rolling recalibration")
    p.add_argument("--check_stored", action="store_true")
    p.add_argument("--out", required=True)
    args = p.parse_args()
    if args.check_stored:
        body = check_stored()
        inputs = [predictions.path(m, "test") for m in CHECKED]
    else:
        if not (args.split and args.methods):
            p.error("--split and --methods are required unless --check_stored")
        methods = args.methods.split(",")
        pairs = [tuple(x.split(":")) for x in args.skill.split(",") if x]
        body = score(args.split, methods, pairs, args.farms.split(",") if args.farms else None, args.first_origin,
                     args.recalibrate)
        inputs = [predictions.path(m, args.split) for m in methods]
        inputs += [predictions.path(m, s) for m in body["recalibrated"] or [] for s in RECALIBRATION_POOL[args.split]]
    payload = {**study.provenance("scripts/study_score.py", [study.WINDOWS_PATH, *inputs], []), **body}
    out = PROJECT_ROOT / args.out
    study.write_json(out, payload)
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
