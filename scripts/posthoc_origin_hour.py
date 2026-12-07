#!/usr/bin/env python3
"""Post hoc, added after the one scoring: origin hours per turbine and split,
and the frozen designs' errors by origin hour at Hill of Towie.

Not part of the protocol's plan of the one scoring. Reads the window index
and the stored predictions (through the scorer's own loader and its freeze
guard) and the hourly SCADA; writes nothing but its own report. Nothing in
the prediction store, the frozen files or the score files is changed.

1. Origin hours. For every split, the hour of day (UTC) of each turbine's
   origins in the scored windows (training and validation: every window;
   2024 and 2025: those with an issued run), the number of distinct hours
   per turbine, the windows per hour and farm, the first and last origin per
   farm, and per farm how many turbines have the same origin hour in the
   test (or confirmation) split as in training.
2. By origin hour. Hill of Towie is the only farm whose 2024 and 2025
   primary origins fall on more than one hour of day. For each of its
   origin hours: windows, and the MAE (hours 1-24 and 1-168, % of rated
   power) and probabilistic score (1-24) of A, B, C, A without history and
   the forecast through the fitted curve, as the scorer computes them. The
   errors over all hours are checked against the stored score files.

Writes outputs/study/posthoc/origin_hour.json.

Usage (from the repository root):
    python scripts/posthoc_origin_hour.py
"""

import json
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT, PROJECT_ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402

OUT = study.OUTPUT_DIR / "posthoc" / "origin_hour.json"
SPLITS = ["train", "validation", "test", "confirmation", "test_dense", "confirmation_dense"]
BY_HOUR_SPLITS = {"test": "scores_test.json", "confirmation": "scores_confirmation.json"}
METHODS = ["A", "B", "C", "A_no_history", "nwp_fitted"]
FARM = "hill_of_towie"


def origin_hours(index) -> dict:
    out = {}
    train_hour = {}
    for split in SPLITS:
        w = predictions.scored_windows(split, index)
        w = w.assign(hour=w["origin"].dt.hour)
        per_split = {}
        for farm, g in w.groupby("farm", sort=False):
            hours = g.groupby("turbine")["hour"].agg(lambda x: sorted(set(int(h) for h in x)))
            entry = {"windows": int(len(g)),
                     "first_origin": str(g["origin"].min()), "last_origin": str(g["origin"].max()),
                     "distinct_hours_per_turbine_max": int(hours.map(len).max()),
                     "hour_by_turbine": {t: h[0] if len(h) == 1 else h for t, h in hours.items()},
                     "windows_by_hour": {str(h): int(n) for h, n in g["hour"].value_counts().sort_index().items()}}
            if split == "train":
                train_hour[farm] = entry["hour_by_turbine"]
            elif split in ("test", "confirmation"):
                same = [t for t, h in entry["hour_by_turbine"].items() if train_hour[farm].get(t) == h]
                entry["turbines_with_training_origin_hour"] = len(same)
                entry["turbines"] = len(entry["hour_by_turbine"])
            per_split[farm] = entry
        out[split] = per_split
    return out


def by_origin_hour(split: str, index) -> dict:
    windows = predictions.scored_windows(split, index)
    windows = windows[windows["farm"] == FARM].reset_index(drop=True)
    loaded = sc.load(METHODS, split, windows)
    target = features.window_scada(windows, "target")["power"]
    rated = study.FARMS[FARM]["rated_mw"]
    stored = json.loads((study.OUTPUT_DIR / BY_HOUR_SPLITS[split]).read_text())["errors_pct_rated"]
    hours = windows["origin"].dt.hour.to_numpy()

    def errors(rows) -> dict:
        n = int(rows.sum())
        out = {"windows": n}
        for m, (v, _) in loaded.items():
            s24 = sc.window_sums(v[rows], target[rows], 24)
            s168 = sc.window_sums(v[rows], target[rows], 168)
            out[m] = {"mae24": 100 * float(s24["abs"].sum()) / (24 * n) / rated,
                      "mae168": 100 * float(s168["abs"].sum()) / (168 * n) / rated,
                      "prob24": 100 * float(s24["pin"].sum()) / (24 * n) / rated}
        return out

    every = errors(np.ones(len(windows), dtype=bool))
    for m in METHODS:  # the all-hours errors are the stored ones
        for key, (metric, h) in {"mae24": ("mae", "24"), "mae168": ("mae", "168"), "prob24": ("prob", "24")}.items():
            if abs(every[m][key] - stored[metric][h][m][FARM]) > 1e-9:
                raise ValueError(f"{m} {key} differs from {BY_HOUR_SPLITS[split]}")
    return {"all_hours": every, "by_hour": {str(h): errors(hours == h) for h in sorted(set(hours))}}


def main() -> None:
    index = study.read_windows()
    hours = origin_hours(index)
    result = {
        **study.provenance("scripts/posthoc_origin_hour.py", [study.WINDOWS_PATH], []),
        "post_hoc": True,
        "what": __doc__.split("\n\n")[1].replace("\n", " ").strip(),
        "origin_hours": hours,
        "by_origin_hour": {split: by_origin_hour(split, index) for split in BY_HOUR_SPLITS},
        "methods": METHODS,
        "farm": FARM,
        "units": "MAE and probabilistic score in % of rated power; hours UTC",
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    for split, r in result["by_origin_hour"].items():
        print(split, {h: (x["windows"], round(x["A"]["mae24"], 2), round(x["C"]["mae24"], 2)) for h, x in r["by_hour"].items()})


if __name__ == "__main__":
    main()
