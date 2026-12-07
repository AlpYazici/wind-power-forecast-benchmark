#!/usr/bin/env python3
"""Post hoc, added after the one scoring: the RMSE, the protocol's second point score, as the
stored score files hold it.

Not part of the protocol's plan of the one scoring; reads only the stored score files (the
scoring run computed the RMSE of every method and the RMSE skill of every scored pair, which
the write-ups have not reported). Nothing is recomputed: every value below is stored.

For the 2023 validation windows, the primary 2024 test windows, the dense 2024 windows, the
Hill of Towie 2025 windows and the dense 2025 windows: the RMSE over hours 1..h (h = 24, 48, 72,
168) of every scored method, per farm and as the farm average; and, beside the MAE skill, the
RMSE skill with its 95% and 97.5% intervals and verdicts for B and C against A, A against the
forecast through the fitted curve and A against A without history (on the validation windows
the chosen configurations A2, B2 and C1). The skill of an RMSE compares root mean squared errors,
1 - RMSE(X) / RMSE(Y), farm-averaged over the farms' RMSEs (scripts/study_score.py).

Writes outputs/study/posthoc/rmse.json.

Usage (from the repository root):
    python scripts/posthoc_rmse.py
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import study  # noqa: E402
from src.study import posthoc  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "rmse.json"
RUNS = ["validation", "test", "test_dense", "confirmation", "confirmation_dense"]
HORIZONS = ["24", "48", "72", "168"]
PAIRS = [("B", "A"), ("C", "A"), ("A", "nwp_fitted"), ("A", "A_no_history")]
CHOSEN = {"A": "A2", "B": "B2", "C": "C1"}  # the methods of the validation run


def name(method: str, run: str) -> str:
    return CHOSEN.get(method, method) if run == "validation" else method


def entry(s: dict) -> dict:
    return {k: s[k] for k in ("skill", "ci95", "verdict", "ci975", "verdict_975")}


def run_summary(run: str) -> dict:
    stored = json.loads((study.OUTPUT_DIR / f"scores_{run}.json").read_text())
    farms = [*stored["farms"], "farm_average"]
    rmse = stored["errors_pct_rated"]["rmse"]
    out = {"file": f"outputs/study/scores_{run}.json", "n_windows": stored["n_windows"],
           "rmse": {m: {h: {f: rmse[h][m][f] for f in farms} for h in HORIZONS} for m in rmse["24"]},
           "skills": {}}
    for x, y in PAIRS:
        pair = f"{name(x, run)} vs {name(y, run)}"
        sk = stored["skill"][pair]
        out["skills"][f"{x} vs {y}"] = {"stored_as": pair, **{metric: {h: {f: entry(sk[metric][h][f]) for f in farms}
                                                                     for h in HORIZONS} for metric in ("rmse", "mae")}}
    return out


def main() -> None:
    runs = {run: run_summary(run) for run in RUNS}
    result = {
        **study.provenance("scripts/posthoc_rmse.py", [study.OUTPUT_DIR / f"scores_{r}.json" for r in RUNS], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "runs": runs,
        "units": "RMSE in % of rated power; skills as stored (1 - error(X) / error(Y), farm average of the farms' errors)",
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    for run, r in runs.items():
        for pair, s in r["skills"].items():
            print(run, pair, {h: (round(s["rmse"][h]["farm_average"]["skill"], 3), s["rmse"][h]["farm_average"]["verdict"])
                              for h in HORIZONS})


if __name__ == "__main__":
    main()
