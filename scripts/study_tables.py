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

import benchmark_tables as et  # noqa: E402
import study_score as sc  # noqa: E402

OUT = PROJECT_ROOT / "outputs" / "study"
NAMES = {
    "persistence": "persistence", "climatology": "climatology (mean)",
    "climatological_distribution": "climatological distribution", "blend": "blend",
    "nwp_library": "library power curve", "nwp_fitted": "fitted power curve",
    "A1": "A1", "A2": "A2", "A3": "A3", "A_no_history": "gradient boosting without history",
    "A_app": "gradient boosting, unseen farm",
    "published_windfm": "published WindFM", "B1": "B1", "B2": "B2", "B3": "B3",
    "B_shuffled_forecast": "B with shuffled forecast", "B_app": "fine-tuned WindFM, unseen farm",
    "C1": "C1", "C2": "C2", "C3": "C3", "C_shuffled_history": "C with shuffled history",
    "C_shuffled_forecast": "C with shuffled forecast", "C_app": "small transformer, unseen farm",
}
VALIDATION_METHODS = list(NAMES)
NAMES.update({"A": "gradient boosting (A)", "B": "fine-tuned WindFM (B)", "C": "small transformer (C)"})
HORIZONS = ["24", "48", "72", "168"]
FARMS = ["hill_of_towie", "kelmarsh", "penmanshiel", "farm_average"]
LEVELS = {"5%": 0, "25%": 4, "50%": 9, "75%": 14, "95%": 18}


def load(name: str) -> dict:
    return json.loads((OUT / name).read_text())


def chosen() -> str:
    return load("design_a.json")["choice"]["chosen"]


def chosen_b() -> str:
    return load("design_b.json")["validate"]["choice"]["chosen"]


def chosen_c() -> str:
    return load("design_c.json")["validate"]["choice"]["chosen"]


def validation_pairs() -> list[str]:
    a, b, c = chosen(), chosen_b(), chosen_c()
    return [*(f"{x} vs nwp_fitted" for x in ("A1", "A2", "A3")), f"{a} vs A_no_history", "A_app vs nwp_library",
            f"{b} vs nwp_fitted", f"{b} vs published_windfm", f"{b} vs {a}", f"{b} vs B_shuffled_forecast",
            "B_app vs nwp_library", "B_app vs A_app", f"{c} vs nwp_fitted", f"{c} vs {a}",
            f"{c} vs C_shuffled_history", f"{c} vs C_shuffled_forecast", f"{b} vs {c}", "C_app vs nwp_library",
            "C_app vs A_app", "B_app vs C_app"]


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


def calibration_table(design: str = "A") -> str:
    """Chosen configuration of *design*: share of measured hours at or below each quantile, by lead day,
    farm-averaged, and the mean width of its 5-95% band."""
    if design == "A":
        m = chosen()
        width = load("design_a.json")["band_width_5_95_pct_rated_by_lead_day"][m]
    else:
        m = chosen_b() if design == "B" else chosen_c()
        width = load(f"design_{design.lower()}.json")["validate"]["band_width_5_95_pct_rated_by_lead_day"][m]
    cal = load("scores_validation.json")["calibration"][m]["farm_average"]
    rows = ["| Lead day | " + " | ".join(f"at or below {k}" for k in LEVELS) + " | 5–95% width |",
            "|---" * (len(LEVELS) + 2) + "|"]
    for day, shares in cal.items():
        rows.append(f"| {day} | " + " | ".join(f"{100 * shares[i]:.1f}%" for i in LEVELS.values())
                    + f" | {width[day]:.1f}% |")
    return "\n".join(rows)


def curtailment_table(design: str = "A") -> str:
    """Hill of Towie 2023 by quarter of the origin: MAE / mean error over hours 1-24, % of rated."""
    check = (load("design_a.json")["curtailment_hill_of_towie_2023"] if design == "A"
             else load(f"design_{design.lower()}.json")["validate"]["curtailment_hill_of_towie_2023"])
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
        label = f"A for an unseen farm, trained without {sc.FARM_NAMES[farm]}" if farm != name else NAMES[name]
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


def b_config_table() -> str:
    """Design B's configurations, as listed in scripts/study_design_b.py before validation, their
    training and their farm-averaged day-ahead validation MAE."""
    d = load("design_b.json")
    mae = d["validate"]["choice"]["mae_24h_farm_average_pct_rated"]
    rows = ["| Configuration | Peak learning rate | Epochs | Steps | Training time | Training loss, last 200 steps "
            "| MAE 24 h |", "|---|---|---|---|---|---|---|"]
    for name, config in d["train"]["configs"].items():
        fit = d["train"]["fits"][name]
        rows.append(f"| {name} | {config['learning_rate']:g} | {config['epochs']} | {fit['steps']:,} "
                    f"| {fit['seconds'] / 60:.0f} min | {fit['loss_last_200_steps'][0]:.2f} | {mae[name]:.2f}% |")
    return "\n".join(rows)


def b_app_table() -> str:
    """B's three models for an unseen farm: training windows, steps and time."""
    fits = load("design_b.json")["app"]["fits"]
    rows = ["| Model | Training windows | Steps | Training time | Training loss, last 200 steps |",
            "|---|---|---|---|---|"]
    for farm, fit in fits.items():
        rows.append(f"| B for an unseen farm, trained without {sc.FARM_NAMES[farm]} | {fit['train_windows']:,} "
                    f"| {fit['steps']:,} | {fit['seconds'] / 60:.0f} min | {fit['loss_last_200_steps'][0]:.2f} |")
    return "\n".join(rows)


def c_config_table() -> str:
    """Design C's configurations, as listed in scripts/study_design_c.py before validation, their
    size and training, and their farm-averaged day-ahead validation MAE."""
    d = load("design_c.json")
    mae = d["validate"]["choice"]["mae_24h_farm_average_pct_rated"]
    rows = ["| Configuration | Width | Heads | Encoder layers | Decoder layers | Feed-forward width | Parameters "
            "| Steps | Training time | MAE 24 h |", "|---" * 10 + "|"]
    for name, config in d["train"]["configs"].items():
        fit = d["train"]["fits"][name]
        rows.append(f"| {name} | {config['d_model']} | {config['n_heads']} | {config['encoder_layers']} "
                    f"| {config['decoder_layers']} | {config['ff_dim']} | {fit['parameters']:,} | {fit['steps']:,} "
                    f"| {fit['seconds'] / 60:.0f} min | {mae[name]:.2f}% |")
    return "\n".join(rows)


def c_loss_table() -> str:
    """Design C's loss after each epoch (mean pinball loss over the 19 levels, % of rated power) on the
    validation windows and on as many training windows."""
    d = load("design_c.json")["validate"]["loss_by_epoch"]
    n = len(d[next(iter(load("design_c.json")["train"]["configs"]))]["validation"])
    rows = ["| Configuration | Windows | " + " | ".join(str(e) for e in range(1, n + 1)) + " |", "|---" * (n + 2) + "|"]
    for name in load("design_c.json")["train"]["configs"]:
        for part, label in (("train_sample", "training"), ("validation", "validation")):
            rows.append(f"| {name} | {label} | " + " | ".join(f"{100 * x:.2f}" for x in d[name][part]) + " |")
    return "\n".join(rows)


def c_app_table() -> str:
    """C's three models for an unseen farm: training windows, steps and time."""
    fits = load("design_c.json")["app"]["fits"]
    rows = ["| Model | Training windows | Steps | Training time |", "|---|---|---|---|"]
    for farm, fit in fits.items():
        rows.append(f"| C for an unseen farm, trained without {sc.FARM_NAMES[farm]} | {fit['train_windows']:,} "
                    f"| {fit['steps']:,} | {fit['seconds'] / 60:.0f} min |")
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


# ---------------------------------------------------------------------------
# 2024 and 2025 (scripts/study_score_once.py)
# ---------------------------------------------------------------------------

def run(name: str) -> dict:
    return load(f"scores_{name}.json")


def methods_of(name: str) -> list[str]:
    return list(run(name)["methods"])


def mae_24_table(name: str = "test") -> str:
    """24 h MAE, % of rated, per farm and farm average, every method of a run."""
    r = run(name)
    farms = [*r["farms"], "farm_average"]
    e = r["errors_pct_rated"]["mae"]["24"]
    rows = ["| Method | " + " | ".join(sc.FARM_NAMES[f].capitalize() if f == "farm_average" else sc.FARM_NAMES[f]
                                     for f in farms) + " |", "|---" * (len(farms) + 1) + "|"]
    for m in r["methods"]:
        rows.append(f"| {NAMES[m]} | " + " | ".join(f"{e[m][f]:.1f}%" for f in farms) + " |")
    return "\n".join(rows)


def horizon_table(name: str) -> str:
    """Farm-averaged MAE / probabilistic score, % of rated, by horizon, every method of a run."""
    r = run(name)
    e = r["errors_pct_rated"]
    rows = ["| Method | " + " | ".join(f"{h} h" for h in HORIZONS) + " |", "|---" * (len(HORIZONS) + 1) + "|"]
    for m in r["methods"]:
        rows.append(f"| {NAMES[m]} | " + " | ".join(
            f"{e['mae'][h][m]['farm_average']:.1f} / {e['prob'][h][m]['farm_average']:.1f}" for h in HORIZONS) + " |")
    return "\n".join(rows)


def criterion_table(name: str = "test") -> str:
    """The success criterion for B and C against A: each condition's skill, interval and verdict."""
    crit = run(name)["success_criterion"]
    designs = list(crit)
    rows = ["| Condition | Metric | Horizon | Interval | " + " | ".join(designs) + " |", "|---" * (4 + len(designs)) + "|"]

    def cell(c, key, verdict):
        return f"{et.signed(c['skill'])} [{et.signed(c[key][0])}, {et.signed(c[key][1])}] {c[verdict]}"

    first = {x: crit[x]["conditions"]["1_mae_24h_ci975_above_0"] for x in designs}
    rows.append("| 1. above 0 | MAE | 24 h | 97.5% | " + " | ".join(
        f"{et.signed(first[x]['skill'])} [{et.signed(first[x]['ci975'][0])}, {et.signed(first[x]['ci975'][1])}] "
        f"{'met' if first[x]['met'] else 'not met'}" for x in designs) + " |")
    for number, key, metric in (("2. not losing", "2_mae_48_72_168h_not_losing_ci95", "MAE"),
                                ("3. not losing", "3_prob_24_48_72_168h_not_losing_ci95", "probabilistic score")):
        for h in crit[designs[0]]["conditions"][key]["by_horizon"]:
            rows.append(f"| {number} | {metric} | {h} h | 95% | " + " | ".join(
                cell(crit[x]["conditions"][key]["by_horizon"][h], "ci95", "verdict") for x in designs) + " |")
        rows.append(f"| {number.split('.')[0]}. met | | | | " + " | ".join(
            "met" if crit[x]["conditions"][key]["met"] else "not met" for x in designs) + " |")
    rows.append("| **Beats gradient boosting** | | | | " + " | ".join(
        "**yes**" if crit[x]["beats_gradient_boosting"] else "**no**" for x in designs) + " |")
    return "\n".join(rows)


def farm_average_skill_table(name: str, pairs: list[str] | None = None, metrics=("mae", "prob")) -> str:
    """Farm-averaged skill with its 95% interval and verdict, per pair and metric, by horizon
    (every comparison of the run, in its order, unless *pairs* is given)."""
    sk = run(name)["skill"]
    rows = ["| Comparison | Metric | " + " | ".join(f"{h} h" for h in HORIZONS) + " |",
            "|---|---" + "|---" * len(HORIZONS) + "|"]
    for pair in pairs or sk:
        x, y = pair.split(" vs ")
        for metric in metrics:
            cells = (sk[pair][metric][h]["farm_average"] for h in HORIZONS)
            rows.append(f"| {NAMES[x]} vs {NAMES[y]} | {sc.METRIC_NAMES[metric]} | "
                        + " | ".join(f"{et.skill_cell(c)} {c['verdict']}" for c in cells) + " |")
    return "\n".join(rows)


def recalibration_table(names: list[str]) -> str:
    """Farm-averaged 24 h and 168 h MAE and probabilistic score, raw -> recalibrated, of each
    recalibrated method of each run."""
    rows = ["| Windows | Method | MAE 24 h | MAE 168 h | Probabilistic score 24 h | Probabilistic score 168 h |",
            "|---|---|---|---|---|---|"]
    for name in names:
        raw, fixed = run(name), run(f"{name}_recalibrated")
        for m in fixed["recalibrated"]:
            cells = []
            for metric in ("mae", "prob"):
                for h in ("24", "168"):
                    a, b = (r["errors_pct_rated"][metric][h][m]["farm_average"] for r in (raw, fixed))
                    cells.append(f"{a:.1f} → {b:.1f}")
            rows.append(f"| `{name}` | {NAMES[m]} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


POINT_METHODS = {"nwp_library", "nwp_fitted"}  # one value per hour: the spread factor s changes nothing


def fit_by_lead_day_table(name: str, methods: list[str]) -> str:
    """The recalibration of a run by lead day: the share of windows corrected and the mean
    intercept a (% of rated), slope b and spread factor s over them, farms weighted equally."""
    fits = run(name)["recalibration"]
    rows = ["| Method | Fit | " + " | ".join(f"day {d}" for d in range(1, 8)) + " |", "|---" * 9 + "|"]
    for m in methods:
        by_farm = fits[m]["by_farm_and_lead_day"]
        for key, label, fmt in (("share_corrected", "windows corrected", lambda x: f"{100 * x:.0f}%"),
                                ("a_pct_rated", "intercept a", lambda x: f"{x:.1f}%"),
                                ("b", "slope b", lambda x: f"{x:.2f}"), ("s", "spread factor s", lambda x: f"{x:.2f}")):
            if key == "s" and m in POINT_METHODS:
                continue
            cells = []
            for d in map(str, range(1, 8)):
                values = [by_farm[f][d][key] for f in by_farm if by_farm[f][d][key] is not None]
                cells.append(fmt(sum(values) / len(values)))
            rows.append(f"| {NAMES[m]} | {label} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def lead_day_table(name: str, key: str, methods: list[str] | None = None) -> str:
    """A by-lead-day quantity (mae, mean_error, prob, band_5_95), farm average, % of rated, per method."""
    r = run(name)
    rows = ["| Method | " + " | ".join(f"day {d}" for d in range(1, 8)) + " |", "|---" * 8 + "|"]
    for m in methods or r["methods"]:
        days = r["by_lead_day"][m]["farm_average"]
        fmt = (lambda x: f"{x:+.1f}".replace("-", "−")) if key == "mean_error" else (lambda x: f"{x:.1f}")
        rows.append(f"| {NAMES[m]} | " + " | ".join(fmt(days[str(d)][key]) for d in range(1, 8)) + " |")
    return "\n".join(rows)


def mean_error_by_farm_table(name: str, methods: list[str]) -> str:
    """Mean error (measured - median), % of rated, by farm and lead day, per method."""
    r = run(name)
    rows = ["| Method | Farm | " + " | ".join(f"day {d}" for d in range(1, 8)) + " |", "|---" * 9 + "|"]
    for m in methods:
        for f in r["farms"]:
            days = r["by_lead_day"][m][f]
            rows.append(f"| {NAMES[m]} | {sc.FARM_NAMES[f]} | " + " | ".join(
                f"{days[str(d)]['mean_error']:+.1f}".replace("-", "−") for d in range(1, 8)) + " |")
    return "\n".join(rows)


def interval_width_table(names: list[str], pairs: list[str]) -> str:
    """Width of the 95% interval of the 24 h MAE skill, per farm and farm average, per run and pair."""
    rows = ["| Windows | Comparison | Hill of Towie | Kelmarsh | Penmanshiel | Farm average |", "|---" * 6 + "|"]
    for name in names:
        sk = run(name)["skill"]
        for pair in pairs:
            x, y = pair.split(" vs ")
            c = sk[pair]["mae"]["24"]
            rows.append(f"| `{name}` | {NAMES[x]} vs {NAMES[y]} | " + " | ".join(
                f"{c[f]['ci95'][1] - c[f]['ci95'][0]:.3f}" for f in FARMS) + " |")
    return "\n".join(rows)


def test_calibration_table(name: str, methods: list[str]) -> str:
    """Share of measured hours at or below the 5%, 25%, 50%, 75% and 95% quantiles by lead day,
    farm average, and the 5-95% band width, per method."""
    r = run(name)
    rows = ["| Method | Lead day | " + " | ".join(f"at or below {k}" for k in LEVELS) + " | 5–95% width |",
            "|---" * (len(LEVELS) + 3) + "|"]
    for m in methods:
        for d in map(str, range(1, 8)):
            shares = r["calibration"][m]["farm_average"][d]
            rows.append(f"| {NAMES[m]} | {d} | " + " | ".join(f"{100 * shares[i]:.1f}%" for i in LEVELS.values())
                        + f" | {r['by_lead_day'][m]['farm_average'][d]['band_5_95']:.1f}% |")
    return "\n".join(rows)


GAP = {"persistence": "persistence", "climatology": "climatology", "climatological_distribution":
       "climatological_distribution", "blend": "blend", "nwp_library": "nwp_library", "nwp_fitted": "nwp_fitted",
       "published_windfm": "published_windfm", "A": "A2", "A_no_history": "A_no_history", "B": "B2", "C": "C1"}


def gap_table() -> str:
    """Farm-averaged MAE and probabilistic score at 24 h and 168 h: 2023 validation (analysis weather)
    against the 2024 primary test (issued forecasts), every method scored on both."""
    v, t = load("scores_validation.json")["errors_pct_rated"], run("test")["errors_pct_rated"]
    rows = ["| Method | MAE 24 h | MAE 168 h | Probabilistic score 24 h | Probabilistic score 168 h |",
            "|---|---|---|---|---|"]
    for m, vm in GAP.items():
        cells = [f"{v[k][h][vm]['farm_average']:.1f} → {t[k][h][m]['farm_average']:.1f}"
                 for k in ("mae", "prob") for h in ("24", "168")]
        rows.append(f"| {NAMES[m]} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


DETAIL_PAIRS = ["B vs A", "C vs A", "B vs C", "A vs nwp_fitted", "B vs nwp_fitted", "C vs nwp_fitted",
                "A vs nwp_library", "A vs A_no_history", "published_windfm vs persistence",
                "published_windfm vs nwp_fitted", "published_windfm vs nwp_library"]
RECALIBRATED_PAIRS = ["B vs A", "C vs A", "B vs C", "A vs nwp_fitted", "B vs nwp_fitted", "C vs nwp_fitted",
                      "A vs nwp_library", "A vs A_no_history", "nwp_fitted vs nwp_library"]
APP_PAIRS = ["A_app vs nwp_library", "C_app vs nwp_library", "B_app vs nwp_library", "C_app vs A_app",
             "B_app vs A_app", "B_app vs C_app"]
WIDTH_PAIRS = ["B vs A", "C vs A", "B vs C", "A vs nwp_fitted", "A vs nwp_library", "A vs A_no_history",
               "nwp_fitted vs nwp_library"]
RAW_RUNS = ["test", "confirmation", "test_dense", "confirmation_dense", "app_test", "app_test_dense"]
CRITERION_RUNS = ["test", "test_recalibrated", "confirmation", "confirmation_recalibrated", "test_dense",
                  "test_dense_recalibrated", "confirmation_dense", "confirmation_dense_recalibrated"]


def criterion_summary_table(names: list[str]) -> str:
    """The success criterion on each run (deciding on `test` only): B's and C's 24 h MAE skill
    against A with its 97.5% interval, whether each condition is met, and the verdict."""
    rows = ["| Windows | Design | 24 h MAE skill against A, 97.5% interval | 1. | 2. | 3. | Beats gradient boosting |",
            "|---" * 7 + "|"]
    for name in names:
        for x, c in run(name)["success_criterion"].items():
            first = c["conditions"]["1_mae_24h_ci975_above_0"]
            met = ["met" if v["met"] else "not met" for v in c["conditions"].values()]
            rows.append(f"| `{name}` | {x} | {et.signed(first['skill'])} [{et.signed(first['ci975'][0])}, "
                        f"{et.signed(first['ci975'][1])}] | " + " | ".join(met)
                        + f" | {'yes' if c['beats_gradient_boosting'] else 'no'} |")
    return "\n".join(rows)


def test_tables() -> list[str]:
    """Every table of docs/study.md's 2024 and 2025 results, in the order of the page."""
    probabilistic = ["A", "A_no_history", "B", "C", "published_windfm", "climatological_distribution"]
    return [mae_24_table("test"), criterion_table("test"),
            sc.error_table(run("test"), methods_of("test"), NAMES), farm_average_skill_table("test"),
            sc.skill_table(run("test"), DETAIL_PAIRS, NAMES),
            horizon_table("confirmation"), farm_average_skill_table("confirmation"),
            sc.error_table(run("test_dense"), methods_of("test_dense"), NAMES), farm_average_skill_table("test_dense"),
            horizon_table("confirmation_dense"), farm_average_skill_table("confirmation_dense"),
            criterion_summary_table(CRITERION_RUNS), recalibration_table(RAW_RUNS),
            fit_by_lead_day_table("test_recalibrated", ["nwp_library", "nwp_fitted", "A", "A_no_history", "B", "C"]),
            fit_by_lead_day_table("confirmation_recalibrated", ["nwp_library", "nwp_fitted", "A", "A_no_history", "B",
                                                                "C", "A_app"]),
            *(farm_average_skill_table(f"{name}_recalibrated", RECALIBRATED_PAIRS)
              for name in ("test", "confirmation", "test_dense", "confirmation_dense")),
            mae_24_table("app_test"), horizon_table("app_test"), sc.skill_table(run("app_test"), APP_PAIRS, NAMES),
            horizon_table("app_test_dense"), farm_average_skill_table("app_test_dense"),
            farm_average_skill_table("app_test_recalibrated"), farm_average_skill_table("app_test_dense_recalibrated"),
            lead_day_table("test", "mae"), lead_day_table("test", "mean_error"),
            mean_error_by_farm_table("test", ["nwp_fitted", "A", "B", "C"]), lead_day_table("test", "prob"),
            lead_day_table("test", "band_5_95", probabilistic), lead_day_table("test_dense", "mae"),
            test_calibration_table("test", ["A", "B", "C", "published_windfm"]), gap_table(),
            interval_width_table(["test", "test_dense"], WIDTH_PAIRS)]


def tables() -> list[str]:
    return [window_table(), config_table(), summary_table(), *validation_tables(), calibration_table(),
            curtailment_table(), fit_table(), b_config_table(), calibration_table("B"), curtailment_table("B"),
            b_app_table(), c_config_table(), c_loss_table(), calibration_table("C"), curtailment_table("C"),
            c_app_table(), *test_tables()]


if __name__ == "__main__":
    print("\n\n".join(tables()))
