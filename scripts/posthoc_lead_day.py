#!/usr/bin/env python3
"""Post hoc, added after the one scoring: MAE by lead day with block-bootstrap intervals for
the differences A minus the fitted curve and A minus B.

Not part of the protocol's plan of the one scoring, which reports lead days without
intervals. Reads the window index, the hourly SCADA and the stored predictions through the
scorer's loader and its freeze guard; writes nothing but its own record.

For the primary 2024 test windows, the Hill of Towie 2025 windows and the two dense grids: the
MAE of A, B, C, the forecast through the fitted curve and the forecast through the library
curve on each lead day (hours 24d-23 to 24d, lead day 1 = hours 1-24) per farm and as the
farm average, checked against the stored score files; and, per lead day and over days 5-7
together (hours 97-168), the farm-averaged MAE of A minus that of the fitted curve and of B, in
points of rated power, with a 95% interval from the study's block bootstrap (14-day blocks of
origins from the start of the split's period, drawn separately per farm, 2,000 resamples, seed
0). The intervals are not corrected for the seven lead days looked at.

Writes outputs/study/posthoc/lead_day.json.

Usage (from the repository root):
    python scripts/posthoc_lead_day.py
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

OUT = posthoc.POSTHOC_DIR / "lead_day.json"
SETS = ["test", "confirmation", "test_dense", "confirmation_dense"]
METHODS = ["A", "B", "C", "nwp_fitted", "nwp_library"]
DIFFERENCES = [("A", "nwp_fitted"), ("A", "B")]
DAYS = {**{str(d): slice(24 * (d - 1), 24 * d) for d in range(1, 8)}, "5-7": slice(96, 168)}


def lead_days(split: str) -> tuple[dict, list[Path]]:
    windows = predictions.scored_windows(split)
    farms = [f for f in study.FARMS if f in set(windows["farm"])]
    rows = {f: (windows["farm"] == f).to_numpy() for f in farms}
    block = {f: sc.blocks(windows[rows[f]], split) for f in farms}
    med = posthoc.medians(METHODS, split, windows)
    target = features.window_scada(windows, "target")["power"]
    stored = json.loads((study.OUTPUT_DIR / f"scores_{split}.json").read_text())["by_lead_day"]
    out = {"windows": {f: int(rows[f].sum()) for f in farms}, "mae": {}, "differences": {}}
    for day, hours in DAYS.items():
        h = hours.stop - hours.start
        s = {f: {m: posthoc.sums(med[m][rows[f]], target[rows[f]], study.FARMS[f]["rated_mw"], hours)["abs"]
                 for m in METHODS} for f in farms}
        mae = {m: {f: 100 * float(s[f][m].sum()) / (h * rows[f].sum()) for f in farms} for m in METHODS}
        for m in METHODS:
            mae[m]["farm_average"] = float(np.mean([mae[m][f] for f in farms]))
            if day in stored[m]["farm_average"]:
                for f in [*farms, "farm_average"]:
                    if abs(mae[m][f] - stored[m][f][day]["mae"]) > 1e-9:
                        raise ValueError(f"{split} {m} {f} day {day}: MAE differs from the stored score file")
        out["mae"][day] = mae
        out["differences"][day] = {f"{x} minus {y}": posthoc.difference(s, block, farms, x, y, h)
                                   for x, y in DIFFERENCES}
    return out, [predictions.path(m, split) for m in METHODS]


def main() -> None:
    sets, files = {}, []
    for split in SETS:
        sets[split], read = lead_days(split)
        files += read
    result = {
        **study.provenance("scripts/posthoc_lead_day.py", [study.WINDOWS_PATH, *files], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "methods": METHODS,
        "lead_days": {d: [s.start + 1, s.stop] for d, s in DAYS.items()},
        "bootstrap": {"blocks": "14-day blocks of origins from the start of the split's period, per farm",
                      "resamples": posthoc.RESAMPLES, "seed": sc.SEED,
                      "interval": "95%, percentile; not corrected for the number of lead days"},
        "sets": sets,
        "units": "MAE in % of rated power; differences in points of rated power (positive: A's error is higher)",
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    for split, r in sets.items():
        for d in ("5", "6", "7", "5-7"):
            print(split, d, {k: (round(v["difference"], 3), [round(x, 3) for x in v["ci95"]])
                             for k, v in r["differences"][d].items()})


if __name__ == "__main__":
    main()
