#!/usr/bin/env python3
"""Post hoc, added after the one scoring: errors of the farm's total power, from the turbines'
stored forecasts.

Not part of the protocol's plan of the one scoring, which scores single turbines. Reads the
window index, the hourly SCADA and the stored predictions through the scorer's loader and its
freeze guard; writes nothing but its own record.

The primary grids of 2024 and 2025 stagger the turbines of a farm over the days (one window per
start time at every farm), so their windows cannot be summed over a farm; the dense grids give
every turbine a window at 00 UTC on the same days. On the dense 2024 windows (the primary test's
period and turbines) and the dense Hill of Towie 2025 windows, for every farm and start time the
point forecasts (medians) of A, B, C, the forecast through the fitted curve and the forecast
through the library curve are summed over the turbines, and so is the measured power. A turbine
is missing at a start time when its window is not in the window index, that is when some hour
of its 240 h history or 168 h target is missing from the hourly table (scored dense windows all
have an issued run). Two rules:

  complete  only the start times at which every turbine of the farm has a window; the error is
            divided by the farm's rated power (turbines x rated power of one)
  present   every start time, summing the turbines that have a window; the error is divided by
            their rated power

MAE over hours 1..h (h = 24, 48, 72, 168) in % of that rated power, per farm and as the farm
average (farms weighted equally); the order of the methods; and the skill of A against the
fitted curve and of B and C against A with the study's block-bootstrap intervals (14-day blocks
of start times from the start of the split's period, drawn separately per farm, 2,000
resamples, seed 0). Beside it, the same at turbine level on the same windows, and as the stored
score files give it on every window.

Writes outputs/study/posthoc/farm_level.json.

Usage (from the repository root):
    python scripts/posthoc_farm_level.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT, PROJECT_ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "farm_level.json"
SETS = {"test_dense": "dense 2024 windows", "confirmation_dense": "dense Hill of Towie 2025 windows"}
PRIMARY = ["test", "confirmation"]
METHODS = ["A", "B", "C", "nwp_fitted", "nwp_library"]
PAIRS = [("A", "nwp_fitted"), ("B", "A"), ("C", "A")]
HORIZONS = [24, 48, 72, 168]
RULES = ["complete", "present"]


def farm_totals(windows: pd.DataFrame, med: dict[str, np.ndarray], target: np.ndarray, turbines: list[str],
                rated: float, rule: str) -> tuple[pd.DataFrame, dict[str, np.ndarray], np.ndarray, np.ndarray]:
    """One farm's start times under *rule*: (start times with their turbine count, summed forecasts
    per method (n, 168), summed measured power (n, 168), rated power of the summed turbines (n,))."""
    origins = np.sort(windows["origin"].unique())
    pos = pd.Index(origins).get_indexer(windows["origin"])
    count = np.bincount(pos, minlength=len(origins))
    keep = count == len(turbines) if rule == "complete" else count > 0
    if (count > len(turbines)).any():
        raise ValueError("a start time has more windows than the farm has turbines")

    def total(x: np.ndarray) -> np.ndarray:
        out = np.zeros((len(origins), x.shape[1]))
        np.add.at(out, pos, x)
        return out[keep]

    starts = pd.DataFrame({"origin": origins[keep], "turbines": count[keep]})
    return starts, {m: total(v) for m, v in med.items()}, total(target), count[keep] * rated


def scores(sums: dict, block: dict, farms: list[str], n: dict[str, int]) -> dict:
    """MAE by horizon, order of the methods and skills, from per-unit sums (sums[h][f][m]["abs"])."""
    mae = {str(h): {m: {f: 100 * float(sums[h][f][m]["abs"].sum()) / (h * n[f]) for f in farms} for m in METHODS}
           for h in HORIZONS}
    for h in mae:
        for m in METHODS:
            mae[h][m]["farm_average"] = float(np.mean([mae[h][m][f] for f in farms]))
    order = {h: sorted(METHODS, key=lambda m: mae[h][m]["farm_average"]) for h in mae}
    skill = {f"{x} vs {y}": {str(h): posthoc.skill(sums[h], block, farms, x, y, "abs", h, False) for h in HORIZONS}
             for x, y in PAIRS}
    return {"mae": mae, "order_lowest_first": order, "skill": skill}


def one_set(split: str, index: pd.DataFrame) -> tuple[dict, list[Path]]:
    windows = predictions.scored_windows(split, index)
    farms = [f for f in study.FARMS if f in set(windows["farm"])]
    med = posthoc.medians(METHODS, split, windows)
    target = features.window_scada(windows, "target")["power"]
    out = {"what": SETS[split], "rules": {}}
    for rule in RULES:
        farm_sums = {str(h): {} for h in HORIZONS}
        turbine_sums = {str(h): {} for h in HORIZONS}
        farm_block, turbine_block, n_farm, n_turbine, counts = {}, {}, {}, {}, {}
        for f in farms:
            rows = (windows["farm"] == f).to_numpy()
            w = windows[rows].reset_index(drop=True)
            turbines = study.FARMS[f]["turbines"][study.base_split(split)]
            rated = study.FARMS[f]["rated_mw"]
            starts, pred, meas, capacity = farm_totals(w, {m: v[rows] for m, v in med.items()}, target[rows],
                                                       turbines, rated, rule)
            used = w["origin"].isin(starts["origin"]).to_numpy()
            farm_block[f] = sc.blocks(starts, split)
            turbine_block[f] = sc.blocks(w[used], split)
            n_farm[f], n_turbine[f] = len(starts), int(used.sum())
            counts[f] = {"turbines": len(turbines), "start_times_in_split": int(w["origin"].nunique()),
                         "start_times_used": len(starts), "windows_used": int(used.sum()),
                         "windows_in_split": int(len(w)),
                         "turbines_per_start_time": {str(k): int(v) for k, v in
                                                     starts["turbines"].value_counts().sort_index().items()}}
            for h in HORIZONS:
                farm_sums[str(h)][f] = {m: {"abs": np.abs(meas[:, :h] - pred[m][:, :h]).sum(axis=1) / capacity}
                                        for m in METHODS}
                turbine_sums[str(h)][f] = {m: posthoc.sums(med[m][rows][used], target[rows][used], rated,
                                                           slice(0, h)) for m in METHODS}
        farm = scores({int(h): v for h, v in farm_sums.items()}, farm_block, farms, n_farm)
        turbine = scores({int(h): v for h, v in turbine_sums.items()}, turbine_block, farms, n_turbine)
        out["rules"][rule] = {"counts": counts, "farm_level": farm, "turbine_level_same_windows": turbine}
    stored = json.loads((study.OUTPUT_DIR / f"scores_{split}.json").read_text())
    out["turbine_level_all_windows_stored"] = {
        "file": f"outputs/study/scores_{split}.json",
        "mae": {str(h): {m: stored["errors_pct_rated"]["mae"][str(h)][m] for m in METHODS} for h in HORIZONS},
        "skill": {f"{x} vs {y}": {str(h): stored["skill"][f"{x} vs {y}"]["mae"][str(h)] for h in HORIZONS}
                  for x, y in PAIRS}}
    return out, [predictions.path(m, split) for m in METHODS]


def primary_grids(index: pd.DataFrame) -> dict:
    out = {}
    for split in PRIMARY:
        w = predictions.scored_windows(split, index)
        out[split] = {f: {"windows": int(len(g)), "start_times": int(g["origin"].nunique()),
                          "most_turbines_at_one_start_time": int(g.groupby("origin")["turbine"].nunique().max())}
                      for f, g in w.groupby("farm")}
    return out


def main() -> None:
    index = study.read_windows()
    sets, files = {}, []
    for split in SETS:
        sets[split], read = one_set(split, index)
        files += read
    result = {
        **study.provenance("scripts/posthoc_farm_level.py", [study.WINDOWS_PATH, *files], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "primary_grids": primary_grids(index),
        "rules": {"complete": "start times at which every turbine of the farm has a window; divided by the farm's "
                              "rated power",
                  "present": "every start time, over the turbines that have a window; divided by their rated power"},
        "sets": sets,
        "units": ("MAE in % of the summed turbines' rated power (farm level) or of one turbine's (turbine level); "
                  "skill = 1 - MAE(X) / MAE(Y), farm average of the farms' MAE"),
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    for split, r in sets.items():
        for rule, x in r["rules"].items():
            print(split, rule, {lvl: {m: round(x[lvl]["mae"]["24"][m]["farm_average"], 2) for m in METHODS}
                                for lvl in ("farm_level", "turbine_level_same_windows")},
                  {lvl: round(x[lvl]["skill"]["A vs nwp_fitted"]["24"]["farm_average"]["skill"], 3)
                   for lvl in ("farm_level", "turbine_level_same_windows")})


if __name__ == "__main__":
    main()
