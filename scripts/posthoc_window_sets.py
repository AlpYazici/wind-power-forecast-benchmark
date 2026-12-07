#!/usr/bin/env python3
"""Post hoc, added after the one scoring: how the primary windows sit inside the dense grids,
and how much the forecast through the fitted curve, which learns nothing, loses when issued
forecasts replace the analysis.

Not part of the protocol's plan of the one scoring. Reads the window index, the stored score
files and predictions, the hourly SCADA and the cached analysis weather of 2023 to 2025;
writes nothing but its own record. No design predicts anything.

1. Overlap. Per farm, the scored primary windows of 2024 (test) and 2025 (confirmation) that are
   also scored dense windows of the same year (same turbine and origin), and of those how many
   read the same issued run.
2. Analysed against issued weather. (a) From the score files: the MAE over hours 1..h (h = 24,
   48, 72, 168, farm average) of the forecasts through the fitted and the library curve and of
   A, B and C on the 2023 validation windows (analysis weather; A2, B2 and C1) and on the 2024
   primary and dense windows (issued runs), and the rise from 2023. These compare different
   years and windows. (b) On the same windows: the fitted curve fed with the analysis of the
   window's hours (Open-Meteo's analysis of 2024 and 2025, cached by scripts/fetch_weather.py to
   measure the issued forecasts' error, at the turbine's hub height as for every input) against
   the stored fitted curve fed with the issued run, on the 2024 primary and dense windows and the
   Hill of Towie 2025 primary and dense windows. The same code fed with the analysis gives the
   stored fitted curve's MAE on the 2023 validation windows (checked), and the issued-run values
   are checked against the score files.

Writes outputs/study/posthoc/window_sets.json.

Usage (from the repository root):
    python scripts/posthoc_window_sets.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import study  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "window_sets.json"
PAIRS = {"test": "test_dense", "confirmation": "confirmation_dense"}
HORIZONS = ["24", "48", "72", "168"]
METHODS = {"nwp_fitted": "nwp_fitted", "nwp_library": "nwp_library", "A": "A2", "B": "B2", "C": "C1"}
ISSUED = ["test", "test_dense", "confirmation", "confirmation_dense"]


def overlap(index: pd.DataFrame) -> dict:
    out = {}
    for primary, dense in PAIRS.items():
        p, d = predictions.scored_windows(primary, index), predictions.scored_windows(dense, index)
        merged = p.merge(d, on=["farm", "turbine", "origin"], how="left", suffixes=("", "_dense"), indicator=True)
        out[primary] = {}
        for farm, g in merged.groupby("farm"):
            inside = g["_merge"] == "both"
            out[primary][farm] = {"primary_windows": int(len(g)), "also_dense": int(inside.sum()),
                                  "also_dense_same_run": int((inside & (g["nwp_init"] == g["nwp_init_dense"])).sum()),
                                  "dense_windows": int((d["farm"] == farm).sum())}
    return out


def stored_comparison() -> dict:
    runs = {r: json.loads((study.OUTPUT_DIR / f"scores_{r}.json").read_text())["errors_pct_rated"]["mae"]
            for r in ("validation", "test", "test_dense")}
    out = {"mae": {}, "rise_from_validation": {}}
    for label, valid_name in METHODS.items():
        out["mae"][label] = {r: {h: runs[r][h][valid_name if r == "validation" else label]["farm_average"]
                                 for h in HORIZONS} for r in runs}
        out["rise_from_validation"][label] = {r: {h: out["mae"][label][r][h] - out["mae"][label]["validation"][h]
                                                  for h in HORIZONS} for r in ("test", "test_dense")}
    for r in ("test", "test_dense"):
        out.setdefault("curve_rise_as_share_of_A_rise", {})[r] = {
            h: out["rise_from_validation"]["nwp_fitted"][r][h] / out["rise_from_validation"]["A"][r][h] for h in HORIZONS}
    return out


def analysis_wind(windows: pd.DataFrame) -> np.ndarray:
    """Hub-height wind (m/s) of the analysis at each window's 168 forecast hours (NaN where the
    cache has no analysis)."""
    out = np.full((len(windows), study.HORIZON_HOURS), np.nan)
    hubs = [study.FARMS[f]["hub_heights_m"][t] for f, t in zip(windows["farm"], windows["turbine"])]
    keys = pd.DataFrame({"farm": windows["farm"].to_numpy(), "hub": hubs, "year": windows["origin"].dt.year.to_numpy()})
    for (farm, hub), g in keys.groupby(["farm", "hub"]):
        years = sorted({*g["year"], *(g["year"] + 1)})
        frames = [features.derived(study.load_cached(study.analysis_path(farm, y)), hub)["wind_speed"]
                  for y in years if study.analysis_path(farm, y).exists()]
        table = pd.concat(frames)
        table = table[~table.index.duplicated()].sort_index()
        table = table.reindex(pd.date_range(table.index.min(), table.index.max(), freq="h"))
        rows = g.index.to_numpy()
        pos = (features.hour_numbers(windows["origin"].iloc[rows])[:, None] + np.arange(study.HORIZON_HOURS)[None, :]
               - features.hour_numbers([table.index[0]])[0])
        inside = (pos >= 0) & (pos < len(table))
        block = np.full(pos.shape, np.nan)
        block[inside] = table.to_numpy()[pos[inside]]
        out[rows] = block
    return out


def analysed_curve(windows: pd.DataFrame) -> np.ndarray:
    """The fitted curve (MW) fed with the analysis at each window's forecast hours."""
    wind = analysis_wind(windows)
    if np.isnan(wind).any():
        raise ValueError("the analysis does not cover every forecast hour")
    out = np.empty_like(wind)
    for f in windows["farm"].unique():
        rows = (windows["farm"] == f).to_numpy()
        out[rows] = features.fitted_curve(f)(wind[rows])
    return out


def mae(values: np.ndarray, target: np.ndarray, windows: pd.DataFrame) -> dict:
    """MAE (% of rated) over hours 1..h per farm and as the farm average."""
    farms = [f for f in study.FARMS if f in set(windows["farm"])]
    err = np.abs(target - values)
    out = {}
    for h in HORIZONS:
        per = {f: 100 * float(err[(windows["farm"] == f).to_numpy(), :int(h)].mean()) / study.FARMS[f]["rated_mw"]
               for f in farms}
        out[h] = {**per, "farm_average": float(np.mean(list(per.values())))}
    return out


def check_stored(split: str, values: dict) -> None:
    stored = json.loads((study.OUTPUT_DIR / f"scores_{split}.json").read_text())["errors_pct_rated"]["mae"]
    name = "nwp_fitted"
    for h in HORIZONS:
        if abs(values[h]["farm_average"] - stored[h][name]["farm_average"]) > 1e-9:
            raise ValueError(f"{split}: the fitted curve's MAE differs from the stored score file")


def same_windows(index: pd.DataFrame) -> tuple[dict, list[Path]]:
    # The analysis read here gives, on the 2023 validation windows, the stored fitted curve's MAE.
    windows = predictions.scored_windows("validation", index)
    check_stored("validation", mae(analysed_curve(windows), features.window_scada(windows, "target")["power"], windows))
    out, files = {}, []
    for split in ISSUED:
        windows = predictions.scored_windows(split, index)
        farms = [f for f in study.FARMS if f in set(windows["farm"])]
        issued = posthoc.medians(["nwp_fitted"], split, windows)["nwp_fitted"]
        files.append(predictions.path("nwp_fitted", split))
        target = features.window_scada(windows, "target")["power"]
        entry = {"windows": {f: int((windows["farm"] == f).sum()) for f in farms},
                 "mae": {"analysis": mae(analysed_curve(windows), target, windows),
                         "issued_run": mae(issued, target, windows)}}
        check_stored(split, entry["mae"]["issued_run"])
        entry["loss_issued_minus_analysis"] = {h: entry["mae"]["issued_run"][h]["farm_average"]
                                               - entry["mae"]["analysis"][h]["farm_average"] for h in HORIZONS}
        out[split] = entry
    return out, files


def main() -> None:
    index = study.read_windows()
    same, files = same_windows(index)
    analysis_files = sorted(p for f in study.FARMS for y in (2023, 2024, 2025)
                            if (p := study.analysis_path(f, y)).exists())
    score_files = [study.OUTPUT_DIR / f"scores_{r}.json" for r in ("validation", *ISSUED)]
    result = {
        **study.provenance("scripts/posthoc_window_sets.py",
                           [study.WINDOWS_PATH, *score_files, *files, *analysis_files], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "primary_in_dense": overlap(index),
        "validation_against_test_stored": stored_comparison(),
        "fitted_curve_same_windows": same,
        "units": "MAE in % of rated power, farm average unless a farm is named; rises and losses in points",
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    print(json.dumps(result["primary_in_dense"]))
    for split, e in same.items():
        print(split, {k: round(v, 2) for k, v in e["loss_issued_minus_analysis"].items()},
              {n: round(e["mae"][n]["168"]["farm_average"], 2) for n in e["mae"]})


if __name__ == "__main__":
    main()
