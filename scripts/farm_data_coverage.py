#!/usr/bin/env python3
"""Coverage of the processed hourly SCADA tables and the windows benchmark_measured_history.py can use.

For each farm, year (reference and test table) and turbine: the hours present
out of the hours of the calendar year, the longest run of consecutive hours
and the mean power. The hour labelled 00:00 on 1 January of the next year,
which holds only the year's last 10-minute period, is not counted.
For the test table: the forecast windows of scripts/benchmark_measured_history.py's grid
(240 h of context, 168 h ahead, an origin every 720 h, staggered over the
turbines) that have every hour present, counted with benchmark_measured_history.py's own
turbine_windows. Hill of Towie is included as a check: it must give the 216
windows of 245 grid origins reported in docs/benchmark.md.

Usage (from the repository root):
    python scripts/farm_data_coverage.py --out outputs/benchmark/farm_data/coverage.json
"""

import argparse
import importlib.util
import json
import shlex
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("benchmark_measured_history",
                                               ROOT / "scripts" / "benchmark_measured_history.py")
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)

FARMS = ["hill_of_towie", "kelmarsh", "penmanshiel", "la_haute_borne"]
LOOKBACK, HORIZON, STRIDE = ev.LOOKBACK_HOURS, max(ev.PRED_HORIZONS), ev.ORIGIN_STRIDE_HOURS


def year_coverage(df: pd.DataFrame) -> dict:
    """Per-turbine coverage of the calendar year of *df*'s first hour."""
    year = df["time"].min().year
    start = pd.Timestamp(f"{year}-01-01", tz="UTC")
    n_hours = int((pd.Timestamp(f"{year + 1}-01-01", tz="UTC") - start) / pd.Timedelta(hours=1))
    out = {"year": year, "hours_in_year": n_hours, "turbines": {}}
    for turbine, g in df.groupby("TurbID"):
        hours = np.rint((g["time"] - start) / pd.Timedelta(hours=1)).astype(int).to_numpy()
        hours = np.sort(hours[(hours >= 0) & (hours < n_hours)])
        breaks = np.flatnonzero(np.diff(hours) != 1)
        runs = np.diff(np.concatenate([[0], breaks + 1, [len(hours)]]))
        out["turbines"][turbine] = {
            "hours_present": int(len(hours)),
            "share_present": round(len(hours) / n_hours, 4),
            "longest_run_hours": int(runs.max()) if len(hours) else 0,
            "mean_power_mw": round(float(g["power"].mean()), 4),
        }
    return out


def windows(df: pd.DataFrame) -> dict:
    """Valid windows per turbine on benchmark_measured_history.py's grid, and their origins."""
    t0 = df["time"].min()
    turbine_ids = sorted(df["TurbID"].unique())
    per_turbine, origins, n_grid_total = {}, [], 0
    for turb_id, turb_df, offset, positions, n_grid in ev.turbine_windows(
        df, turbine_ids, t0, LOOKBACK, HORIZON, STRIDE
    ):
        per_turbine[turb_id] = {"offset_hours": offset, "windows": len(positions), "grid_origins": n_grid}
        origins += [turb_df["time"].iloc[p + LOOKBACK].isoformat() for p in positions]
        n_grid_total += n_grid
    return {
        "t0": t0.isoformat(),
        "n_windows": len(origins),
        "n_grid_origins": n_grid_total,
        "per_turbine": per_turbine,
        "origins": sorted(origins),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    out = {
        "command": shlex.join(["python", "scripts/farm_data_coverage.py", *sys.argv[1:]]),
        "grid": {"lookback_hours": LOOKBACK, "horizon_hours": HORIZON, "origin_stride_hours": STRIDE},
        "farms": {},
    }
    for farm in FARMS:
        tables = {name: pd.read_parquet(ROOT / "data" / farm / "processed" / f"{name}.parquet")
                  for name in ("reference", "eval")}
        out["farms"][farm] = {
            "reference": year_coverage(tables["reference"]),
            "test": year_coverage(tables["eval"]),
            "test_windows": windows(tables["eval"]),
        }
        w = out["farms"][farm]["test_windows"]
        print(f"{farm}: {w['n_windows']} windows of {w['n_grid_origins']} grid origins")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
