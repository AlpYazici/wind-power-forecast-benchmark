#!/usr/bin/env python3
"""Write the baselines of docs/study_protocol.md for the windows of one split
to the prediction store (src/study/baselines.py, src/study/predictions.py).

Windows: predictions.scored_windows (all windows of training and validation,
those with an issued run in 2024 and 2025). Each method's metadata file holds
the command, the git commit and the MD5 of the window index, the hourly
tables and the weather files read, and the points of the fitted curves.

Usage (from the repository root):
    python scripts/study_baselines.py --split validation
"""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import study  # noqa: E402
from src.study import baselines, features, predictions  # noqa: E402


def weather_files(windows) -> list[Path]:
    """The cached weather the baselines of *windows* read: every analysis year
    before 2024 (the fitted curve, and analysis windows), and the windows' runs."""
    files = [study.analysis_path(f, y) for f in study.FARMS for y in study.FARMS[f]["years"]
             if y < study.ANALYSIS_INPUT_END.year]
    runs = windows.dropna(subset=["nwp_init"])[["farm", "nwp_init"]].drop_duplicates()
    return files + [study.run_path(f, i) for f, i in zip(runs["farm"], runs["nwp_init"])]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--split", required=True, choices=["validation", *study.ISSUED_SPLITS])
    args = p.parse_args()
    windows = predictions.scored_windows(args.split)
    inputs = [study.WINDOWS_PATH, *(study.hourly_path(f) for f in study.FARMS), *weather_files(windows)]
    meta = {"design": None, **study.provenance("scripts/study_baselines.py", inputs, []),
            "fitted_curves_wind_ms_power_kw": {f: features.fitted_bins(f) for f in study.FARMS}}
    for method, values in baselines.forecasts(windows).items():
        out = predictions.write(method, args.split, windows[predictions.KEYS], values, meta)
        print(f"{method}: {len(windows)} windows -> {out.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
