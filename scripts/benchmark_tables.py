#!/usr/bin/env python3
"""Markdown tables of a benchmark_measured_history.py result file, in the layout of docs/benchmark.md.

For each dataset in the file it prints three tables: the errors of every
method (MW and % of rated power), WindFM's skill against each baseline with
the 95% block-bootstrap interval and verdict, and WindFM as a probabilistic
forecast (CRPS, 5-95% and 25-75% band coverage and width). Nothing is
recomputed; the numbers are those stored in the file.

Usage (from the repository root):
    python scripts/benchmark_tables.py outputs/benchmark/kelmarsh_2024/results_windfm.json
"""

import argparse
import json
from pathlib import Path

METHOD_NAMES = {  # result key -> row name in the tables of docs/benchmark.md
    "windfm": "WindFM, measured history",
    "windfm_app_clip": "WindFM, weather history (clipped)",
    "persistence": "persistence",
    "climatology": "climatology",
    "climatology_median": "climatology (median)",
    "blend": "blend",
    "nwp_library": "NWP forecast → library curve",
    "nwp_empirical": "NWP forecast → empirical curve",
    "archive_library": "archive wind → library curve (analysed weather, not a forecast)",
    "archive_empirical": "archive wind → empirical curve (analysed weather, not a forecast)",
}
BASELINES = {k: METHOD_NAMES[k] for k in ("persistence", "climatology", "climatology_median", "blend")}


def signed(x: float, digits: int = 3) -> str:
    """+0.123 / −0.123, with a typographic minus as in the docs."""
    return f"{x:+.{digits}f}".replace("-", "−")


def skill_cell(s: dict) -> str:
    """Skill and its 95% interval: "+0.123 [+0.050, +0.190]"."""
    lo, hi = s["ci95"]
    return f"{signed(s['skill'])} [{signed(lo)}, {signed(hi)}]"


def pct(x: float) -> str:
    """A fraction as a percentage with one decimal: 0.903 -> "90.3%"."""
    return f"{100 * x:.1f}%"


def tables(results: dict, rated_mw: float) -> list[str]:
    """The three tables for one dataset's results by horizon."""
    rated = f"{rated_mw:g} MW"
    errors = [
        f"| Horizon | Method | MAE (MW) | MAE (% of {rated}) | RMSE (MW) | RMSE (% of {rated}) |",
        "|---|---|---|---|---|---|",
    ]
    skill = [
        "| Horizon | Baseline | MAE skill [95% CI] | Verdict | RMSE skill [95% CI] | Verdict | Turbines > 0 (range) |",
        "|---|---|---|---|---|---|---|",
    ]
    prob = [
        "| Horizon | WindFM CRPS (MW) | Clim. distribution CRPS (MW) | CRPS skill [95% CI] | Verdict "
        "| WindFM 90% coverage | WindFM 90% width (MW) | WindFM 50% coverage | WindFM 50% width (MW) "
        "| Clim. 90% coverage / width (MW) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for h, r in results.items():
        cells = (f"{r['mae']:.3f}", f"{r['mae_pct_rated']:.1f}", f"{r['rmse']:.3f}", f"{r['rmse_pct_rated']:.1f}")
        errors.append(f"| {h} h | **WindFM** | " + " | ".join(f"**{c}**" for c in cells) + " |")
        for key, name in BASELINES.items():
            b = r["baselines"][key]
            errors.append(
                f"| {h} h | {name} | {b['mae']:.3f} | {b['mae_pct_rated']:.1f} "
                f"| {b['rmse']:.3f} | {b['rmse_pct_rated']:.1f} |"
            )
            s = r["skill"][key]
            pt = s["mae"]["per_turbine"]
            skill.append(
                f"| {h} h | {name} | {skill_cell(s['mae'])} | {s['mae']['verdict']} "
                f"| {skill_cell(s['rmse'])} | {s['rmse']['verdict']} "
                f"| {pt['n_positive']}/{pt['n_turbines']} ({signed(pt['min'], 2)} to {signed(pt['max'], 2)}) |"
            )
        clim = r["baselines"]["climatology"]
        crps_skill = r["skill"]["climatology"]["crps"]
        prob.append(
            f"| {h} h | {r['crps']:.3f} | {clim['crps']:.3f} | {skill_cell(crps_skill)} | {crps_skill['verdict']} "
            f"| {pct(r['coverage_90'])} | {r['pi_width_90']:.3f} | {pct(r['coverage_50'])} | {r['pi_width_50']:.3f} "
            f"| {pct(clim['coverage_90'])} / {clim['pi_width_90']:.3f} |"
        )
    return ["\n".join(t) for t in (errors, skill, prob)]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("results", type=Path, help="results_*.json written by scripts/benchmark_measured_history.py")
    args = ap.parse_args()
    d = json.loads(args.results.read_text())
    for dataset, results in d["results"].items():
        print(f"{dataset}: {d['protocol'][dataset]['n_windows']} windows\n")
        print("\n\n".join(tables(results, d["protocol"][dataset]["rated_mw"])) + "\n")


if __name__ == "__main__":
    main()
