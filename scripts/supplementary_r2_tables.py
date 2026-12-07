#!/usr/bin/env python3
"""The result tables of round 2 of the supplementary experiments
(docs/supplementary.md, Round 2), rendered as Markdown from the set's output
directory: its score files and shortcut.json (scripts/supplementary_r2_score.py),
sampler_check.json, windows_random_hours.json and the records. Post hoc, like
the experiments.

--write saves them as tables.md in the set's output directory and puts them
between the round 2 markers of docs/supplementary.md (BEGIN, END), leaving the
rest of the file, round 1's results included, as it is. For the smoke run
(smoke2) a copy of docs/supplementary.md in its output directory is updated
instead.

Usage (from the repository root):
    python scripts/supplementary_r2_tables.py --set server2 --write
"""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import benchmark_tables as et  # noqa: E402
import study_score as sc  # noqa: E402
import supplementary_r2_sample as r2s  # noqa: E402
import supplementary_r2_score as r2  # noqa: E402
from src.study import supplementary as sp  # noqa: E402

DOC = PROJECT_ROOT / "docs" / "supplementary.md"
BEGIN = "<!-- results of round 2: begin (written by scripts/supplementary_r2_tables.py --write) -->"
END = "<!-- results of round 2: end -->"
HORIZONS = r2.HORIZONS
GROUP_NAMES = {"A": "A", "A_nt": "A without turbine", "B": "B", "C": "C", "C_t": "C with turbine"}
SPLIT_NAMES = {"validation": "validation 2023", "test": "primary test", "confirmation": "Hill of Towie 2025",
               "test_dense": "dense 2024", "confirmation_dense": "dense Hill of Towie 2025"}
FARMS = {"hill_of_towie": "Hill of Towie", "kelmarsh": "Kelmarsh", "penmanshiel": "Penmanshiel"}
T_NAMES = {"median": "median of 50, T 1", "mean": "mean of 50, T 1", "mae": "mean of 20, T 0.6, top-p 0.9",
           "rmse": "mean of 20, T 0.9, top-p 0.9"}
T_MODEL_NAMES = {"pub": "published WindFM", "B2": "B"}
DAYS = [str(d) for d in range(1, 8)]
Q95 = 18  # index of the 0.95 quantile in the calibration lists


class Tables:
    def __init__(self, s: sp.RunSet):
        self.s = s
        self.plan = r2.runs_of(s)
        self.runs = {name: json.loads(r2.out_path(s, name).read_text()) for name in self.plan}
        self.shortcut = json.loads(r2.shortcut_path(s).read_text())
        self.names = {"A": "frozen A", "B": "frozen B", "C": "frozen C", "A2": "frozen A", "B2": "frozen B",
                      "C1": "frozen C", "nwp_fitted": "weather → fitted curve", "published_windfm": "published WindFM"}
        for name, run in self.plan.items():
            if run["experiment"] == "H":
                for kind, label in (("random_hours", "random hours"), ("fixed_hours", "fixed hours")):
                    for g, members in run[kind].items():
                        for k, m in zip(s.seeds, members):
                            self.names[m] = f"{GROUP_NAMES[g]} seed {k}, {label}"
            elif run["experiment"] == "F":
                for key, m in run["models"].items():
                    d, t = key.split("_")
                    self.names[m] = f"{d} {t}"
            else:
                for point, m in run["sampled"].items():
                    self.names[m] = f"{T_MODEL_NAMES[run['model']]}, {T_NAMES[point]}"

    # -- helpers --------------------------------------------------------------

    @staticmethod
    def signed(x: float) -> str:
        return et.signed(x)

    def interval(self, c: dict, key: str = "ci95") -> str:
        return f"{self.signed(c['skill'])} [{self.signed(c[key][0])}, {self.signed(c[key][1])}]"

    @staticmethod
    def header(*cols: str) -> list[str]:
        return ["| " + " | ".join(cols) + " |", "|---" * len(cols) + "|"]

    def windows(self, name: str) -> str:
        r = self.runs[name]
        return f"{SPLIT_NAMES[r['split']]} ({sum(r['n_windows'].values()):,})"

    def pair_name(self, pair: str) -> str:
        x, y = pair.split(" vs ")
        return f"{self.names[x]} vs {self.names[y]}"

    def h(self) -> list[str]:
        return [n for n, r in self.plan.items() if r["experiment"] == "H"]

    @staticmethod
    def number(x) -> str:
        return "–" if x is None else f"{x:.2f}"

    # -- runs and checks --------------------------------------------------------

    def runtime_table(self) -> str:
        rows = self.header("Run", "Experiment", "Training windows", "Training (min)", "Predictions (min)", "Device",
                           "Threads", "Jobs at once (CPU / device)", "Peak memory (MB)", "Machine")
        for path in sorted(self.s.output_dir.glob("model_*.json")):
            r = json.loads(path.read_text())
            hw = r["hardware"]
            machine = f"{hw['system']} {hw['machine']}" + (f", {hw['gpu']}" if hw.get("gpu") else "")
            tw = r.get("training_windows")
            n = f"{sum(tw['n_windows'].values()):,}" if tw else "–"
            sec = r["seconds"]
            jobs = r.get("jobs_at_once") or {}
            mem = r.get("peak_memory_mb") or {}
            memory = " / ".join(str(mem[k]) for k in ("cpu_max_rss_mb", "gpu_max_allocated_mb") if k in mem) or "–"
            rows.append(f"| `{r['name']}` | {r['experiment']} | {n} | {sec.get('training', 0) / 60:.0f} | "
                        f"{sec.get('predictions', sec['total']) / 60:.0f} | {r['device']} | {r['threads']} | "
                        f"{jobs.get('cpu_jobs', '–')} / {jobs.get('gpu_jobs', '–')} | {memory} | {machine} |")
        return "\n".join(rows)

    def index_table(self) -> str:
        r = json.loads(sp.random_hours_record(self.s).read_text())
        rows = self.header("Farm", "Windows, random hours", "Windows, study's index", "Cramér's V, random hours",
                           "Cramér's V, study's index", "Start hours per turbine, random hours",
                           "Start hours per turbine, study's index")
        for f, v in r["random_hours"].items():
            st = r["study_index"][f]
            span = v["start_hours_per_turbine"]
            st_span = st["start_hours_per_turbine"]
            rows.append(f"| {FARMS[f]} | {v['windows']:,} | {st['windows']:,} | {v['cramers_v_turbine_start_hour']:.3f} | "
                        f"{st['cramers_v_turbine_start_hour']:.3f} | {span['min']}–{span['max']} | "
                        f"{st_span['min']}–{st_span['max']} |")
        return (f"Days {r['days']['first']} to {r['days']['last']} ({r['days']['n']:,}), seed {r['seed']}; "
                f"{r['complete_windows']:,} of {r['candidate_windows']:,} drawn windows complete.\n\n" + "\n".join(rows))

    def sampler_table(self) -> str:
        r = json.loads(r2s.check_path(self.s).read_text())
        rows = self.header("Setting", "Samples", "Temperature", "Top-p", "Windows reproduced",
                           "Seconds per window, cached / released")
        for k, v in r["settings"].items():
            sec = v["seconds_per_window"]
            rows.append(f"| {k} | {v['n_samples']} | {v['temperature']} | {v['top_p']} | "
                        f"{v['reproduced']} of {v['windows']} | {sec['cached']} / {sec['released']} |")
        return ("\n".join(rows) + f"\n\nRule: at least {r['gate']} of {len(r['windows']['farm'])} windows in every "
                f"setting; {'met' if r['passed'] else 'not met'}: published WindFM was sampled with the "
                f"{r['published_sampler']} sampler (device {r['device']}).")

    def frozen_check_line(self) -> str:
        found = [r["frozen_as_scored"] for r in self.runs.values() if r["frozen_as_scored"]]
        if not found:
            return "The frozen methods' errors are not compared with the study's score files on these windows."
        worst = max(v for f in found for v in f["max_abs_diff_pct_rated"].values())
        return (f"Largest absolute difference between a frozen or stored method's errors in these files and in the "
                f"study's score files of the same windows: {worst:.1g} percentage points.")

    # -- generic tables ---------------------------------------------------------

    def error_table(self, name: str, metrics=("mae", "prob")) -> str:
        e = self.runs[name]["errors_pct_rated"]
        rows = self.header("Method", *(f"{h} h" for h in HORIZONS))
        for m in self.plan[name]["methods"]:
            rows.append(f"| {self.names[m]} | " + " | ".join(
                " / ".join(f"{e[k][h][m]['farm_average']:.2f}" for k in metrics) for h in HORIZONS) + " |")
        return "\n".join(rows)

    def skill_table(self, names: list[str], pairs, metrics=("mae", "prob")) -> str:
        """Farm-averaged skill and verdict by horizon: the 24 h interval at 97.5%, the others at 95%."""
        rows = self.header("Windows", "Comparison", "Metric", "24 h (97.5%)", "48 h", "72 h", "168 h")
        for name in names:
            sk = self.runs[name]["skill"]
            for x, y in pairs(name):
                pair = f"{x} vs {y}"
                for metric in metrics:
                    c = {h: sk[pair][metric][h]["farm_average"] for h in HORIZONS}
                    cells = [f"{self.interval(c['24'], 'ci975')} {c['24']['verdict_975']}",
                             *(f"{self.interval(c[h])} {c[h]['verdict']}" for h in HORIZONS[1:])]
                    rows.append(f"| {self.windows(name)} | {self.pair_name(pair)} | {sc.METRIC_NAMES[metric]} | "
                                + " | ".join(cells) + " |")
        return "\n".join(rows)

    def lead_day_table(self, name: str, methods: list[str], what: str) -> str:
        r = self.runs[name]
        rows = self.header("Method", *(f"day {d}" for d in DAYS))
        for m in methods:
            if what == "mae_q95":
                day = r["by_lead_day"][m]["farm_average"]
                cells = [f"{day[d]['mae']:.2f} / {et.signed(day[d]['mean_error'], 2)} / {day[d]['band_5_95']:.1f} / "
                         f"{100 * r['calibration'][m]['farm_average'][d][Q95]:.0f}%" for d in DAYS]
            else:
                cells = [f"{r['by_lead_day'][m]['farm_average'][d]['mae']:.2f}" for d in DAYS]
            rows.append(f"| {self.names[m]} | " + " | ".join(cells) + " |")
        return "\n".join(rows)

    # -- H ----------------------------------------------------------------------

    def seeds_table(self) -> str:
        cols = [f"Seed {k}" for k in self.s.seeds]
        rows = self.header("Windows", "Hours", "Design", *cols, "Spread")
        for name in self.h():
            for kind, label in (("random_hours", "random"), ("fixed_hours", "fixed")):
                for g, v in self.runs[name]["seeds"][kind].items():
                    v = v["mae_24"]
                    rows.append(f"| {self.windows(name)} | {label} | {GROUP_NAMES[g]} | "
                                + " | ".join(f"{x:.2f}" for x in v["by_model"].values()) + f" | {v['spread']:.2f} |")
        return "\n".join(rows)

    def pairing_matrix(self, kind: str, ref: str) -> str:
        """Each seed of B, C (and C with turbine) against each seed of *ref*: the 24 h MAE skill with its
        97.5% interval, and whether the success criterion is met (else the conditions not met)."""
        cols = [f"against {GROUP_NAMES[ref]} seed {k}" for k in self.s.seeds]
        rows = self.header("Windows", "Model", *cols)
        for name in self.h():
            r, plan = self.runs[name], self.plan[name]
            for d in (("B", "C", "C_t") if kind == "random_hours" else ("B", "C")):
                for x in plan[kind][d]:
                    cells = []
                    for a in plan[kind][ref]:
                        crit = r["success_criterion"][f"{x} vs {a}"]
                        first = crit["conditions"]["1_mae_24h_ci975_above_0"]
                        failed = [c[0] for c, v in crit["conditions"].items() if not v["met"]]
                        cells.append(f"{self.interval(first, 'ci975')}, " + (
                            "meets" if crit["beats_gradient_boosting"] else f"not met ({', '.join(failed)})"))
                    rows.append(f"| {self.windows(name)} | {self.names[x]} | " + " | ".join(cells) + " |")
        return "\n".join(rows)

    def pairing_counts(self) -> str:
        rows = self.header("Windows", "Hours", "Design", "Against", "Pairings meeting the criterion",
                           "24 h MAE skill, range over pairings", "24 h MAE verdicts (97.5%)")
        for name in self.h():
            for kind, per in self.runs[name]["pairings"].items():
                for d, refs in per.items():
                    for ref, v in refs.items():
                        skills = list(v["mae_24_skill"].values())
                        verdicts = list(v["mae_24_verdict_975"].values())
                        counts = ", ".join(f"{verdicts.count(x)} {x}" for x in ("beats", "ties", "loses")
                                           if verdicts.count(x))
                        rows.append(f"| {self.windows(name)} | {kind.split('_')[0]} | {GROUP_NAMES[d]} | "
                                    f"{GROUP_NAMES[ref]} | {v['n_met']} of {len(v['pairings'])} | "
                                    f"{self.signed(min(skills))} to {self.signed(max(skills))} | {counts} |")
        return "\n".join(rows)

    def frozen_pairs(self, name: str) -> list:
        fz = self.plan[name]["frozen"]
        return [(fz["B"], fz["A"]), (fz["C"], fz["A"]), (fz["A"], "nwp_fitted")]

    def same_seed(self, name: str) -> list:
        return self.plan[name]["same_seed"]

    def within(self, name: str) -> list:
        plan = self.plan[name]
        return [(m, grp[0]) for kind in ("random_hours", "fixed_hours") for grp in plan[kind].values() for m in grp[1:]]

    def shortcut_table(self) -> str:
        cut = self.shortcut["models"]
        rows = self.header("Model", "Primary test: own", "Primary test: owner of start hour",
                           "Hill of Towie 2025: own", "Hill of Towie 2025: owner of start hour",
                           *(f"Spread, dense 2024, {FARMS[f]}" for f in FARMS), "Spread, dense Hill of Towie 2025")
        for key, v in cut.items():
            cells = []
            for split in r2.SHORTCUT_SPLITS:
                c = v["correlations"][split]
                cells += ["–", "–"] if c is None else [self.number(c["own"]), self.number(c["owner_of_start_hour"])]
            spread = v["spread_pct_rated"]
            cells += [self.number(spread["test_dense"].get(f)) for f in FARMS]
            cells.append(self.number(spread["confirmation_dense"].get("hill_of_towie")))
            rows.append(f"| {key} | " + " | ".join(cells) + " |")
        hours = self.shortcut["test_start_hours"]
        owners = self.shortcut["owners_of_start_hours"]
        line = "; ".join(f"{h} UTC: {t}" for h, t in owners.items() if any(
            int(h) == x[0] for split in hours.values() for x in split.values()))
        return (f"Owners of the Hill of Towie test start hours in the study's training index: {line or '–'}.\n\n"
                + "\n".join(rows))

    # -- F ----------------------------------------------------------------------

    def f_names(self) -> list[str]:
        return [n for n, r in self.plan.items() if r["experiment"] == "F"]

    def f_curve_pairs(self, name: str) -> list:
        plan = self.plan[name]
        return [(m, "nwp_fitted") for m in [*plan["models"].values(), *plan["random_hours_seed0"].values(), "A"]]

    def f_h_pairs(self, name: str) -> list:
        plan = self.plan[name]
        return [(m, plan["random_hours_seed0"][k.split("_")[0]]) for k, m in plan["models"].items()]

    # -- T ----------------------------------------------------------------------

    def t_names(self, model: str) -> list[str]:
        return [n for n, r in self.plan.items() if r["experiment"] == "T" and r["model"] == model]

    def t_mae_pairs(self, name: str) -> list:
        m, stored = self.plan[name]["sampled"], self.plan[name]["stored"]
        return [(m["mean"], m["median"]), (m["mae"], m["mean"]), (m["mae"], m["median"]), (m["median"], stored)]

    def t_rmse_pairs(self, name: str) -> list:
        m = self.plan[name]["sampled"]
        return [(m["mean"], m["median"]), (m["rmse"], m["mean"]), (m["rmse"], m["median"])]

    def t_a_pairs(self, name: str) -> list:
        plan = self.plan[name]
        a = r2.frozen_of(plan["split"])["A"]
        return [(x, a) for x in (plan["stored"], *plan["sampled"].values())]

    def t_error_table(self, name: str) -> str:
        e = self.runs[name]["errors_pct_rated"]
        plan = self.plan[name]
        rows = self.header("Method", *(f"{h} h" for h in HORIZONS))
        for m in [plan["stored"], *plan["sampled"].values()]:
            rows.append(f"| {self.names[m]} | " + " | ".join(
                f"{e['mae'][h][m]['farm_average']:.2f} / {e['rmse'][h][m]['farm_average']:.2f}" for h in HORIZONS)
                + " |")
        return "\n".join(rows)

    # -- all ----------------------------------------------------------------------

    def tables(self) -> str:
        h, main = self.h(), ["H_test", "H_confirmation"]
        out = [
            f"Set `{self.s.name}`: models `{self.s.prefix}...`, seeds {', '.join(map(str, self.s.seeds))}. "
            "Errors and skills in % of rated power, farm averages; skill = 1 − error / reference error; "
            "intervals from the study's block bootstrap.",
            "### Runs", self.runtime_table(),
            "### H: training windows with random start hours", self.index_table(),
            "### T: the sampler against the released sampler", self.sampler_table(),
            self.frozen_check_line(),
            "### H: day-ahead MAE of each seed and spread", self.seeds_table(),
            "### H: random hours against fixed hours, same configuration and seed",
            self.skill_table(h, self.same_seed),
            "### H: success criterion over seed pairings", self.pairing_counts(),
            "### H: random hours, B, C and C with turbine against A (24 h MAE skill, 97.5% interval; criterion)",
            self.pairing_matrix("random_hours", "A"),
            "### H: random hours, against A without turbine", self.pairing_matrix("random_hours", "A_nt"),
            "### H: fixed hours, B and C against A", self.pairing_matrix("fixed_hours", "A"),
            "### H: fixed hours, against A without turbine", self.pairing_matrix("fixed_hours", "A_nt"),
            "### H: each seed against seed 0", self.skill_table(main, self.within, ("mae",)),
            "### H: frozen designs on the same windows", self.skill_table(h, self.frozen_pairs),
            "### H: the shortcut (correlation of each turbine's day-ahead correction with its own validation "
            "correction and with that of the owner of its start hour; spread of the corrections, points)",
            self.shortcut_table(),
        ]
        for name in h:
            out += [f"### H: errors, {self.windows(name)} (MAE / probabilistic score by horizon)",
                    self.error_table(name)]
        for name in self.f_names():
            methods = self.plan[name]["methods"]
            out += [f"### F: errors, {self.windows(name)} (MAE / probabilistic score by horizon)",
                    self.error_table(name),
                    f"### F: by lead day, {self.windows(name)} (MAE / mean error / 5–95% band width / share of "
                    "hours at or below the 95% quantile)",
                    self.lead_day_table(name, methods, "mae_q95")]
        out += ["### F: against the fitted curve", self.skill_table(self.f_names(), self.f_curve_pairs),
                "### F: against the random-hour model of the same design (seed 0)",
                self.skill_table(self.f_names(), self.f_h_pairs)]
        for model in r2.T_MODELS:
            names = self.t_names(model)
            for name in names:
                out += [f"### T: {T_MODEL_NAMES[model]}, {self.windows(name)} (MAE / RMSE by horizon)",
                        self.t_error_table(name),
                        f"### T: {T_MODEL_NAMES[model]}, {self.windows(name)}, MAE by lead day",
                        self.lead_day_table(name, [self.plan[name]["stored"], *self.plan[name]["sampled"].values()],
                                            "mae")]
            out += [f"### T: {T_MODEL_NAMES[model]}, MAE skills between settings",
                    self.skill_table(names, self.t_mae_pairs, ("mae",)),
                    f"### T: {T_MODEL_NAMES[model]}, RMSE skills between settings",
                    self.skill_table(names, self.t_rmse_pairs, ("rmse",))]
        out += ["### T: B in each setting against A", self.skill_table(self.t_names("B2"), self.t_a_pairs, ("mae",))]
        return "\n\n".join(out) + "\n"


def write_section(doc: Path, text: str) -> None:
    """Put *text* between BEGIN and END in *doc*, adding the section at the end if they are missing."""
    old = doc.read_text()
    if BEGIN in old and END in old:
        head, rest = old.split(BEGIN, 1)
        new = head + BEGIN + "\n\n" + text + "\n" + END + rest.split(END, 1)[1]
    else:
        new = old.rstrip("\n") + "\n\n### Results of round 2\n\n" + BEGIN + "\n\n" + text + "\n" + END + "\n"
    doc.write_text(new)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--set", required=True, choices=["server2", "smoke2"])
    p.add_argument("--write", action="store_true", help="save tables.md and update the round 2 results section")
    args = p.parse_args()
    s = sp.SETS[args.set]
    text = Tables(s).tables()
    if not args.write:
        print(text)
        return
    (s.output_dir / "tables.md").write_text(text)
    doc = DOC
    if s.name in sp.SMOKE_SETS:
        doc = s.output_dir / DOC.name
        doc.write_text(DOC.read_text())
    write_section(doc, text)
    print(f"saved {(s.output_dir / 'tables.md').relative_to(PROJECT_ROOT)}; updated {doc.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
