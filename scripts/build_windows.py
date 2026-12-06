#!/usr/bin/env python3
"""Build the study's window index: one row per training, validation, test and
confirmation example.

A window is a turbine and a forecast origin O (its first forecast hour), with
LOOKBACK_HOURS (240) of measured history before O and HORIZON_HOURS (168) of
target from O. Origins come from study.grid_origins: every 24 h per turbine
for training and validation, benchmark_measured_history.py's 720 h grid for test and
confirmation, staggered across turbines, none within 168 h of a split
boundary; and the dense grids test_dense and confirmation_dense (every 24 h at
00 UTC for all turbines, from 15 March 2024). A window is kept only if all 408 of its hours are in the farm's
hourly table (scripts/build_hourly_tables.py).

Columns
  farm, turbine, split, origin (UTC)
  nwp_init  2024 and 2025 splits only: initialisation time of the issued
            ECMWF IFS run whose forecast is the window's weather input
            (benchmark_issued_forecast.issued_forecast on the cache of
            scripts/fetch_weather.py); NaT where Open-Meteo holds no such run,
            as before 14 March 2024. Training and validation windows use the
            analysis weather (study.read_analysis).
  aeroup    Hill of Towie only: "before", "during" or "after" the turbine's
            AeroUp blade retrofit works at the origin
            (Hill_of_Towie_AeroUp_install_dates.csv; "after" from the day after
            the last day of works).

The 2024 Kelmarsh and Penmanshiel test windows and their runs are checked
against the stored results of docs/benchmark.md (benchmark_measured_history.py and
benchmark_issued_forecast.py); the script stops if they differ.

Writes data/study/processed/windows.parquet (git-ignored) and outputs/study/windows.json
(provenance and counts per farm and split).

Usage (from the repository root, after build_hourly_tables.py and fetch_weather.py):
    python scripts/build_windows.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import benchmark_issued_forecast  # noqa: E402
from src.data import study  # noqa: E402

AEROUP_FILE = "Hill_of_Towie_AeroUp_install_dates.csv"
# Stored benchmark_measured_history.py and benchmark_issued_forecast.py results whose 2024 windows the test
# grid must reproduce.
STORED_2024 = {farm: (f"outputs/benchmark/{farm}_2024/results_windfm.json",
                      f"outputs/benchmark/{farm}_2024/nwp_baseline/results_nwp.json")
               for farm in ("kelmarsh", "penmanshiel")}


def complete(hours: np.ndarray, origins: np.ndarray) -> np.ndarray:
    """Whether all LOOKBACK_HOURS + HORIZON_HOURS hours around each origin are
    in *hours* (sorted unique hour numbers); origins in the same units."""
    length = study.LOOKBACK_HOURS + study.HORIZON_HOURS
    start = origins - study.LOOKBACK_HOURS
    pos = np.searchsorted(hours, start)
    last = pos + length - 1
    ok = last < len(hours)
    # unique sorted hours: matching both ends means none is missing in between
    ok[ok] = (hours[pos[ok]] == start[ok]) & (hours[last[ok]] == start[ok] + length - 1)
    return ok


def hour_numbers(times: pd.Series) -> np.ndarray:
    """Hours since the Unix epoch."""
    return ((times - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(hours=1)).to_numpy(dtype=np.int64)


def aeroup_state(origins: pd.Series, turbines: pd.Series, dates: pd.DataFrame) -> pd.Series:
    """"before", "during" or "after" the turbine's AeroUp works at each origin."""
    first = turbines.map(pd.to_datetime(dates.set_index("Turbine")["First date of AeroUp works"], utc=True))
    after = turbines.map(pd.to_datetime(dates.set_index("Turbine")["Last date of AeroUp works"], utc=True)
                         + pd.Timedelta(days=1))
    return pd.Series(np.where(origins < first, "before", np.where(origins >= after, "after", "during")),
                     index=origins.index)


def farm_windows(farm: str) -> tuple[pd.DataFrame, dict]:
    """The complete windows of every split at *farm*, and their counts."""
    hourly = study.read_hourly(farm)
    hours = {t: hour_numbers(g["time"]) for t, g in hourly.groupby("TurbID")}
    frames, counts = [], {}
    for split in study.farm_splits(farm):
        grid = study.grid_origins(farm, split)
        keep = np.zeros(len(grid), dtype=bool)
        for turbine, idx in grid.groupby("turbine").groups.items():
            keep[grid.index.get_indexer(idx)] = complete(hours[turbine], hour_numbers(grid.loc[idx, "origin"]))
        windows = grid[keep].assign(farm=farm, split=split, nwp_init=pd.NaT)
        counts[split] = {"turbines": int(grid["turbine"].nunique()), "grid_origins": int(len(grid)),
                         "complete_windows": int(len(windows))}
        if split in study.ISSUED_SPLITS:
            windows["nwp_init"] = [issued_init(farm, t, o) for t, o in zip(windows["turbine"], windows["origin"])]
            counts[split]["with_issued_run"] = int(windows["nwp_init"].notna().sum())
        frames.append(windows)
    windows = pd.concat(frames, ignore_index=True)
    windows["nwp_init"] = pd.to_datetime(windows["nwp_init"], utc=True)
    windows["aeroup"] = None
    if farm == "hill_of_towie":
        dates = pd.read_csv(study.raw_path(farm, AEROUP_FILE))
        windows["aeroup"] = aeroup_state(windows["origin"], windows["turbine"], dates)
        for split, g in windows.groupby("split", sort=False):
            counts[split]["aeroup"] = {k: int(v) for k, v in g["aeroup"].value_counts().sort_index().items()}
    return windows[["farm", "turbine", "split", "origin", "nwp_init", "aeroup"]], counts


def issued_init(farm: str, turbine: str, origin: pd.Timestamp) -> pd.Timestamp:
    """Initialisation time of the run benchmark_issued_forecast.issued_forecast picks, from the cache only."""
    found = benchmark_issued_forecast.issued_forecast(origin, study.FARMS[farm]["hub_heights_m"][turbine],
                                         lambda init: study.read_run(farm, init))
    return found[0] if found else pd.NaT


def check_against_stored(windows: pd.DataFrame) -> dict:
    """The 2024 test windows and runs of Kelmarsh and Penmanshiel must be those
    of the stored benchmark_measured_history.py and benchmark_issued_forecast.py results."""
    out = {}
    for farm, (measured_file, nwp_file) in STORED_2024.items():
        mine = windows[(windows["farm"] == farm) & (windows["split"] == "test")]
        stored = json.loads((PROJECT_ROOT / measured_file).read_text())["windows"][farm]
        if sorted((w["turbine"], pd.Timestamp(w["origin"])) for w in stored) != sorted(
                zip(mine["turbine"], mine["origin"])):
            raise ValueError(f"{farm}: 2024 test windows differ from {measured_file}")
        stored_runs = {(w["turbine"], pd.Timestamp(w["origin"])): pd.Timestamp(w["run"])
                       for w in json.loads((PROJECT_ROOT / nwp_file).read_text())["forecast"]["windows"]}
        mine_runs = {(t, o): i for t, o, i in zip(mine["turbine"], mine["origin"], mine["nwp_init"]) if pd.notna(i)}
        if mine_runs != stored_runs:
            raise ValueError(f"{farm}: issued runs of the 2024 test windows differ from {nwp_file}")
        out[farm] = {"windows": len(stored), "with_issued_run": len(stored_runs), "files": [measured_file, nwp_file]}
    return out


def main() -> None:
    frames, counts = [], {}
    for farm in study.FARMS:
        print(f"{farm} ...", flush=True)
        windows, counts[farm] = farm_windows(farm)
        frames.append(windows)
        for split, c in counts[farm].items():
            print(f"  {split}: {c}")
    windows = pd.concat(frames, ignore_index=True)
    matches = check_against_stored(windows)

    study.WINDOWS_PATH.parent.mkdir(parents=True, exist_ok=True)
    windows.to_parquet(study.WINDOWS_PATH, index=False)
    inputs = [study.hourly_path(f) for f in study.FARMS] + [study.raw_path("hill_of_towie", AEROUP_FILE)]
    inits = windows.dropna(subset=["nwp_init"])[["farm", "nwp_init"]].drop_duplicates()
    inputs += [study.run_path(f, i) for f, i in zip(inits["farm"], inits["nwp_init"])]
    payload = {
        **study.provenance("scripts/build_windows.py", inputs, [study.WINDOWS_PATH]),
        "rules": {
            "lookback_hours": study.LOOKBACK_HOURS, "horizon_hours": study.HORIZON_HOURS,
            "embargo_hours": study.EMBARGO_HOURS, "stride_hours": study.STRIDE_HOURS,
            "splits": {s: [a.isoformat(), b.isoformat()] for s, (a, b) in study.SPLITS.items()},
            "turbines": {f: cfg["turbines"] for f, cfg in study.FARMS.items()},
        },
        "rows": int(len(windows)),
        "counts": counts,
        "test_2024_matches_docs_evaluation": matches,
    }
    study.write_json(study.OUTPUT_DIR / "windows.json", payload)
    print(f"{len(windows):,} windows; saved {study.WINDOWS_PATH.relative_to(PROJECT_ROOT)} and outputs/study/windows.json")


if __name__ == "__main__":
    main()
