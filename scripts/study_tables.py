#!/usr/bin/env python3
"""The tables of docs/study.md, rendered from the stored results under
outputs/study/ (scripts/check_doc_numbers.py rebuilds them to trace every
number in the document).

Usage (from the repository root):
    python scripts/study_tables.py
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_score as sc  # noqa: E402

OUT = PROJECT_ROOT / "outputs" / "study"
NAMES = {
    "persistence": "persistence", "climatology": "climatology (mean)",
    "climatological_distribution": "climatological distribution", "blend": "blend",
    "nwp_library": "weather → library curve", "nwp_fitted": "weather → fitted curve",
    "A1": "A1", "A2": "A2", "A3": "A3", "A_no_history": "A without history",
    "A_app": "A app-eligible (leave one farm out)",
}
VALIDATION_METHODS = list(NAMES)
LEVELS = {"5%": 0, "25%": 4, "50%": 9, "75%": 14, "95%": 18}


def load(name: str) -> dict:
    return json.loads((OUT / name).read_text())


def chosen() -> str:
    return load("design_a.json")["choice"]["chosen"]


def validation_pairs() -> list[str]:
    a = chosen()
    return [*(f"{c} vs nwp_fitted" for c in ("A1", "A2", "A3")), f"{a} vs A_no_history", "A_app vs nwp_library"]


def validation_tables() -> list[str]:
    """Errors of every method, then the skills, on the 2023 validation windows."""
    scores = load("scores_validation.json")
    return [sc.error_table(scores, VALIDATION_METHODS, NAMES), sc.skill_table(scores, validation_pairs(), NAMES)]


def summary_table() -> str:
    """Farm-averaged MAE and probabilistic score at 24 h and 168 h, every method, validation."""
    e = load("scores_validation.json")["errors_pct_rated"]
    rows = ["| Method | MAE 24 h | MAE 168 h | Probabilistic score 24 h | Probabilistic score 168 h |",
            "|---|---|---|---|---|"]
    for m in VALIDATION_METHODS:
        rows.append(f"| {NAMES[m]} | " + " | ".join(f"{e[k][h][m]['farm_average']:.1f}%" for k in ("mae", "prob")
                                                    for h in ("24", "168")) + " |")
    return "\n".join(rows)


def calibration_table() -> str:
    """Chosen configuration: share of measured hours at or below each quantile, by lead day, farm-averaged."""
    a = chosen()
    cal = load("scores_validation.json")["calibration"][a]["farm_average"]
    width = load("design_a.json")["band_width_5_95_pct_rated_by_lead_day"][a]
    rows = ["| Lead day | " + " | ".join(f"below {k}" for k in LEVELS) + " | inside 5–95% | 5–95% width |",
            "|---" * (len(LEVELS) + 3) + "|"]
    for day, shares in cal.items():
        rows.append(f"| {day} | " + " | ".join(f"{100 * shares[i]:.1f}%" for i in LEVELS.values())
                    + f" | {100 * (shares[18] - shares[0]):.1f}% | {width[day]:.1f}% |")
    return "\n".join(rows)


def curtailment_table() -> str:
    """Hill of Towie 2023 by quarter of the origin: MAE / mean error over hours 1-24, % of rated."""
    check = load("design_a.json")["curtailment_hill_of_towie_2023"]
    quarters = list(next(iter(check.values())))
    rows = ["| Method | " + " | ".join(f"{q} ({check[next(iter(check))][q]['n_windows']})" for q in quarters) + " |",
            "|---" * (len(quarters) + 1) + "|"]
    for m, by_q in check.items():
        rows.append(f"| {NAMES[m]} | " + " | ".join(f"{by_q[q]['mae']:.1f} / {by_q[q]['mean_error']:+.1f}".replace(
            "-", "−") for q in quarters) + " |")
    return "\n".join(rows)


def fit_table() -> str:
    """Per model: training windows and rows, and, on its validation windows, how often
    quantiles crossed or left [0, rated] before sorting and clipping."""
    d = load("design_a.json")
    rows = ["| Model | Training windows | Rows | Hours with crossing quantiles | Quantiles below 0 "
            "| Quantiles above rated |", "|---|---|---|---|---|---|"]
    for name, fit in d["fits"].items():
        farm = name.removeprefix("A_app_without_")
        v = d["validation"]["A_app"][farm] if farm != name else d["validation"][name]
        label = f"A app-eligible, trained without {sc.FARM_NAMES[farm]}" if farm != name else NAMES[name]
        rows.append(f"| {label} | {fit['train_windows']:,} | {fit['train_rows']:,} "
                    f"| {100 * v['hours_with_crossing_quantiles']:.1f}% | {100 * v['quantiles_below_0']:.1f}% "
                    f"| {100 * v['quantiles_above_rated']:.1f}% |")
    return "\n".join(rows)


def config_table() -> str:
    """Design A's configurations, as listed in scripts/study_design_a.py before validation."""
    d = load("design_a.json")
    keys = list(next(iter(d["configs"].values())))
    rows = ["| Configuration | " + " | ".join(f"`{k}`" for k in keys) + " |", "|---" * (len(keys) + 1) + "|"]
    for name, config in d["configs"].items():
        rows.append(f"| {name} | " + " | ".join(f"{config[k]:g}" for k in keys) + " |")
    return "\n".join(rows)


def window_table() -> str:
    """Complete windows per farm and split; for the test grids, those with an issued run."""
    counts = load("windows.json")["counts"]
    splits = {"train": "Train 2017–2022", "validation": "Validation 2023", "test": "Test 2024, with a run",
              "test_dense": "Dense test 2024", "confirmation": "Confirmation 2025", "confirmation_dense":
              "Dense confirmation 2025"}
    rows = ["| Farm | " + " | ".join(splits.values()) + " |", "|---" * (len(splits) + 1) + "|"]
    total = dict.fromkeys(splits, 0)
    for farm, by_split in counts.items():
        cells = []
        for s, c in ((s, by_split.get(s)) for s in splits):
            n = None if c is None else c.get("with_issued_run", c["complete_windows"])
            total[s] += n or 0
            cells.append("–" if n is None else f"{n:,}")
        rows.append(f"| {sc.FARM_NAMES[farm]} | " + " | ".join(cells) + " |")
    rows.append("| All | " + " | ".join(f"{n:,}" for n in total.values()) + " |")
    return "\n".join(rows)


def tables() -> list[str]:
    return [window_table(), config_table(), summary_table(), *validation_tables(), calibration_table(),
            curtailment_table(), fit_table()]


if __name__ == "__main__":
    print("\n\n".join(tables()))
