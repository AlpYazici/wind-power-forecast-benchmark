#!/usr/bin/env python3
"""The result tables of one set of supplementary runs (docs/supplementary.md),
rendered as Markdown from the set's output directory: its score files
(scripts/supplementary_score.py), seed0_check.json and model records. Post hoc,
like the experiments.

--write saves them as tables.md in the set's output directory and puts them
between the markers of docs/supplementary.md's results section (BEGIN, END;
the section is added at the end if the markers are missing). For the smoke
run, a copy of docs/supplementary.md in its output directory is updated
instead.

Usage (from the repository root):
    python scripts/supplementary_tables.py --set server --write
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
import supplementary_score as ss  # noqa: E402
from src.study import supplementary as sp  # noqa: E402

DOC = PROJECT_ROOT / "docs" / "supplementary.md"
BEGIN = "<!-- results of the server run: begin (written by scripts/supplementary_tables.py --write) -->"
END = "<!-- results of the server run: end -->"
HORIZONS = ss.HORIZONS
GROUP_NAMES = {"A": "A", "A_nt": "A without turbine", "B": "B", "C": "C"}
SPLIT_NAMES = {"test": "primary test", "confirmation": "Hill of Towie 2025", "test_dense": "dense 2024",
               "confirmation_dense": "dense Hill of Towie 2025"}
METRICS = {"mae": "MAE", "prob": "prob. score"}
KEYS = {"mae_24": "MAE 24 h", "mae_168": "MAE 168 h", "prob_24": "prob. score 24 h", "prob_168": "prob. score 168 h"}


class Tables:
    def __init__(self, s: sp.RunSet):
        self.s = s
        self.runs = {split: json.loads(ss.out_path(s, split).read_text()) for split in ss.SPLITS}
        self.sets = {split: f"{SPLIT_NAMES[split]} ({sum(r['n_windows'].values()):,})"
                     for split, r in self.runs.items()}
        self.names = {"A": "frozen A", "B": "frozen B", "C": "frozen C", "nwp_fitted": "weather → fitted curve"}
        for split in ss.SPLITS:
            for g, members in ss.run_of(s, split)["groups"].items():
                for k, m in zip(s.seeds, members):
                    self.names[m] = f"{GROUP_NAMES[g]} seed {k}"

    # -- helpers --------------------------------------------------------------

    @staticmethod
    def signed(x: float) -> str:
        return et.signed(x)

    def interval(self, c: dict, key: str = "ci95") -> str:
        return f"{self.signed(c['skill'])} [{self.signed(c[key][0])}, {self.signed(c[key][1])}]"

    @staticmethod
    def header(*cols: str) -> list[str]:
        return ["| " + " | ".join(cols) + " |", "|---" * len(cols) + "|"]

    def pair_name(self, pair: str) -> str:
        x, y = pair.split(" vs ")
        return f"{self.names[x]} vs {self.names[y]}"

    def groups(self, split: str) -> dict:
        return ss.run_of(self.s, split)["groups"]

    # -- tables ---------------------------------------------------------------

    def runtime_table(self) -> str:
        rows = self.header("Model", "Training windows", "Training (min)", "Predictions (min)", "Device",
                           "Threads", "Machine")
        for path in sorted(self.s.output_dir.glob("model_*.json")):
            r = json.loads(path.read_text())
            hw = r["hardware"]
            machine = f"{hw['system']} {hw['machine']}" + (f", {hw['gpu']}" if hw.get("gpu") else "")
            n = sum(r["training_windows"]["n_windows"].values())
            rows.append(f"| `{r['name']}` | {n:,} | {r['seconds']['training'] / 60:.0f} | "
                        f"{r['seconds']['predictions'] / 60:.0f} | {r['device']} | {r['threads']} | {machine} |")
        return "\n".join(rows)

    def check_table(self) -> str:
        c = json.loads((self.s.output_dir / "seed0_check.json").read_text())["training_path"]["designs"]
        rows = self.header("Design", "Weights against the frozen model", "Test predictions against the frozen model")
        for d in "ABC":
            w, tp = c[d]["weights"], c[d]["test_predictions"]
            if w is None:
                weights = "frozen model file not present"
            elif d == "A":
                weights = f"{w['trees_with_identical_nodes']:,} of {w['trees']:,} trees identical"
            else:
                weights = (f"{w['tensors_identical']} of {w['tensors']} tensors identical, largest difference "
                           f"{w['max_abs_weight_diff']:.1e}")
            preds = ("identical" if tp["identical"] else
                     f"largest difference {tp['max_abs_diff_mw']:.3f} MW, mean {tp['mean_abs_diff_mw']:.1e} MW")
            rows.append(f"| {d} | {weights} | {preds} |")
        return "\n".join(rows)

    def frozen_check_line(self) -> str:
        found = [r["frozen_as_scored"] for r in self.runs.values() if r["frozen_as_scored"]]
        if not found:
            return "The frozen methods' errors are not compared with the study's score files on these windows."
        worst = max(v for f in found for v in f["max_abs_diff_pct_rated"].values())
        return (f"Largest absolute difference between a frozen method's errors in these files and in the study's "
                f"score files of the same windows: {worst:.1g} percentage points.")

    def error_table(self, split: str) -> str:
        """Farm-averaged MAE / probabilistic score, % of rated, by horizon."""
        e = self.runs[split]["errors_pct_rated"]
        rows = self.header("Method", *(f"{h} h" for h in HORIZONS))
        for m in [*ss.FROZEN_METHODS, *(m for members in self.groups(split).values() for m in members)]:
            rows.append(f"| {self.names[m]} | " + " | ".join(
                f"{e['mae'][h][m]['farm_average']:.2f} / {e['prob'][h][m]['farm_average']:.2f}" for h in HORIZONS)
                + " |")
        return "\n".join(rows)

    def seeds_table(self, splits: list[str]) -> str:
        cols = [f"Seed {k}" for k in self.s.seeds]
        rows = self.header("Windows", "Metric", "Design", *cols, "Spread", "Frozen")
        for split in splits:
            g = self.runs[split]["seeds"]["groups"]
            for key, label in KEYS.items():
                for d, v in g.items():
                    v = v[key]
                    rows.append(f"| {self.sets[split]} | {label} | {GROUP_NAMES[d]} | "
                                + " | ".join(f"{v[f'seed{k}']:.2f}" for k in self.s.seeds)
                                + f" | {v['spread']:.2f} | " + ("–" if v["frozen"] is None else f"{v['frozen']:.2f}")
                                + " |")
        return "\n".join(rows)

    def gaps_table(self, splits: list[str]) -> str:
        """Gaps between groups' seed ranges, next to the spreads."""
        rows = self.header("Windows", "Metric", "Spread (A / A without turbine / B / C)", "Between seed ranges")
        for split in splits:
            sd = self.runs[split]["seeds"]
            for key, label in KEYS.items():
                spreads = " / ".join(f"{sd['groups'][d][key]['spread']:.2f}" if d in sd["groups"] else "–"
                                     for d in ss.GROUPS)
                cells = []
                for pair, per in sd["gaps"].items():
                    x, y = pair.split(" vs ")
                    gap = per[key]
                    cells.append(f"{GROUP_NAMES[x]} / {GROUP_NAMES[y]}: " + (
                        "overlap" if gap["overlap"] else
                        f"{GROUP_NAMES[gap['lower']]} lower by {gap['gap_between_ranges']:.2f}"))
                rows.append(f"| {self.sets[split]} | {label} | {spreads} | " + "; ".join(cells) + " |")
        return "\n".join(rows)

    def pairing_matrix(self, splits: list[str], ref: str) -> str:
        """B and C, each seed, against *ref* (A or A_nt), each seed: the 24 h MAE skill with its 97.5%
        interval, and whether the whole criterion is met."""
        cols = [f"against {GROUP_NAMES[ref]} seed {k}" for k in self.s.seeds]
        rows = self.header("Windows", "Design", *cols)
        for split in splits:
            r, g = self.runs[split], self.groups(split)
            for d in "BC":
                for x in g[d]:
                    cells = []
                    for a in g[ref]:
                        crit = r["success_criterion"][f"{x} vs {a}"]
                        first = crit["conditions"]["1_mae_24h_ci975_above_0"]
                        cells.append(f"{self.interval(first, 'ci975')}, "
                                     f"{'meets' if crit['beats_gradient_boosting'] else 'does not meet'}")
                    rows.append(f"| {self.sets[split]} | {self.names[x]} | " + " | ".join(cells) + " |")
        return "\n".join(rows)

    def criterion_table(self, splits: list[str], pairs) -> str:
        rows = self.header("Windows", "Design", "Against", "1. MAE 24 h, 97.5%", "2. MAE 48, 72, 168 h, 95%",
                           "3. prob. score 24, 48, 72, 168 h, 95%", "Met")
        for split in splits:
            crit = self.runs[split]["success_criterion"]
            for pair in pairs(split):
                x, y = pair.split(" vs ")
                k = crit[pair]["conditions"]
                first = k["1_mae_24h_ci975_above_0"]
                second, third = k["2_mae_48_72_168h_not_losing_ci95"], k["3_prob_24_48_72_168h_not_losing_ci95"]
                rows.append(f"| {self.sets[split]} | {self.names[x]} | {self.names[y]} | "
                            f"{self.interval(first, 'ci975')} {'met' if first['met'] else 'not met'} | "
                            + ", ".join(v["verdict"] for v in second["by_horizon"].values())
                            + f": {'met' if second['met'] else 'not met'} | "
                            + ", ".join(v["verdict"] for v in third["by_horizon"].values())
                            + f": {'met' if third['met'] else 'not met'} | "
                            + ("yes" if crit[pair]["beats_gradient_boosting"] else "no") + " |")
        return "\n".join(rows)

    def skill_table(self, splits: list[str], pairs) -> str:
        """Farm-averaged skill and verdict by horizon: the 24 h interval at 97.5%, the others at 95%."""
        rows = self.header("Windows", "Comparison", "Metric", "24 h (97.5%)", "48 h", "72 h", "168 h")
        for split in splits:
            sk = self.runs[split]["skill"]
            for pair in pairs(split):
                for metric in ("mae", "prob"):
                    c = {h: sk[pair][metric][h]["farm_average"] for h in HORIZONS}
                    cells = [f"{self.interval(c['24'], 'ci975')} {c['24']['verdict_975']}",
                             *(f"{self.interval(c[h])} {c[h]['verdict']}" for h in HORIZONS[1:])]
                    rows.append(f"| {self.sets[split]} | {self.pair_name(pair)} | {sc.METRIC_NAMES[metric]} | "
                                + " | ".join(cells) + " |")
        return "\n".join(rows)

    def verdict_table(self, splits: list[str]) -> str:
        rows = self.header("Windows", "Design", "Against", "Reference pairing", "Pairings meeting the criterion",
                           "Criterion differs from the reference in", "Verdicts differ from the reference in")
        for split in splits:
            for d, per in self.runs[split]["seed_verdicts"].items():
                for ref, v in per.items():
                    diffs = [f"{METRICS[k.split('_')[0]]} {k.split('_')[1]} h: "
                             + ", ".join(self.pair_name(p) for p in x["differs_from_reference"])
                             for k, x in v["verdicts"].items() if x["differs_from_reference"]]
                    rows.append(f"| {self.sets[split]} | {d} | {GROUP_NAMES[ref]} | {self.pair_name(v['reference'])} | "
                                f"{v['n_pairings_met']} of {len(v['pairings'])} | "
                                + (", ".join(self.pair_name(p) for p in v["criterion_differs_from_reference"])
                                   or "none") + " | " + ("; ".join(diffs) or "none") + " |")
        return "\n".join(rows)

    def ranking_table(self, splits: list[str]) -> str:
        rows = self.header("Windows", "Models", "Farm-averaged 24 h MAE, % of rated, lowest first")
        for split in splits:
            for label, r in self.runs[split]["ranking"].items():
                mae = r["mae_24h_farm_average"]
                rows.append(f"| {self.sets[split]} | {label} | "
                            + " < ".join(f"{self.names[m]} {mae[m]:.2f}" for m in r["lowest_first"]) + " |")
        return "\n".join(rows)

    # -- pair lists -------------------------------------------------------------

    def same_seed(self, split: str) -> list[str]:
        g = self.groups(split)
        return [f"{x} vs {r}" for d in "BC" for ref in ("A", "A_nt") for x, r in zip(g[d], g[ref])]

    def no_turbine(self, split: str) -> list[str]:
        g = self.groups(split)
        return [*(f"{nt} vs {a}" for nt, a in zip(g["A_nt"], g["A"])), *(f"{nt} vs nwp_fitted" for nt in g["A_nt"])]

    def within(self, split: str) -> list[str]:
        return [f"{m} vs {members[0]}" for members in self.groups(split).values() for m in members[1:]]

    def hardware_pairs(self, split: str) -> list[str]:
        return [f"{members[0]} vs {ss.FROZEN[d]}" for d, members in self.groups(split).items()
                if members and d in ss.FROZEN]

    @staticmethod
    def frozen_pairs(split: str) -> list[str]:
        return ["B vs A", "C vs A", "A vs nwp_fitted"]

    def tables(self) -> str:
        all_, main = ss.SPLITS, ["test", "confirmation"]
        out = [
            f"Set `{self.s.name}`: models `{self.s.prefix}...`, seeds {', '.join(map(str, self.s.seeds))}. "
            "Errors and skills in % of rated power, farm averages; skill = 1 − error / reference error; "
            "intervals from the study's block bootstrap.",
            "### Runs", self.runtime_table(),
            "### Seed 0 on this machine against the frozen model (trained on the laptop)", self.check_table(),
            self.skill_table(all_, self.hardware_pairs), self.frozen_check_line(),
            "### Seeds: values, spread and gaps between designs", self.seeds_table(all_), self.gaps_table(all_),
            "### Each seed against seed 0 of its design", self.skill_table(all_, self.within),
            "### Seed pairings: B and C against A (24 h MAE skill, 97.5% interval; whole criterion)",
            self.pairing_matrix(all_, "A"),
            "### Seed pairings: B and C against A without turbine", self.pairing_matrix(all_, "A_nt"),
            "### Does any seed change a verdict", self.verdict_table(all_),
            "### Same seed: B and C against A and against A without turbine, every horizon",
            self.skill_table(main, self.same_seed),
            "### Same seed: success criterion", self.criterion_table(all_, self.same_seed),
            "### A without turbine against A and against the fitted curve", self.skill_table(all_, self.no_turbine),
            "### Frozen designs on the same windows (the study's result, for reference)",
            self.skill_table(all_, self.frozen_pairs),
            "### Ranking", self.ranking_table(all_),
        ]
        for split in all_:
            out += [f"### Errors, {self.sets[split]} (MAE / probabilistic score by horizon)", self.error_table(split)]
        return "\n\n".join(out) + "\n"


def write_section(doc: Path, text: str) -> None:
    """Put *text* between BEGIN and END in *doc*, adding the section at the end if they are missing."""
    old = doc.read_text()
    if BEGIN in old and END in old:
        head, rest = old.split(BEGIN, 1)
        new = head + BEGIN + "\n\n" + text + "\n" + END + rest.split(END, 1)[1]
    else:
        new = old.rstrip("\n") + "\n\n## Results of the server run\n\n" + BEGIN + "\n\n" + text + "\n" + END + "\n"
    doc.write_text(new)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--set", required=True, choices=["server", "smoke"])
    p.add_argument("--write", action="store_true", help="save tables.md and update the results section")
    args = p.parse_args()
    s = sp.SETS[args.set]
    text = Tables(s).tables()
    if not args.write:
        print(text)
        return
    (s.output_dir / "tables.md").write_text(text)
    doc = DOC
    if s.name == "smoke":
        doc = s.output_dir / DOC.name
        doc.write_text(DOC.read_text())
    write_section(doc, text)
    print(f"saved {(s.output_dir / 'tables.md').relative_to(PROJECT_ROOT)}; updated {doc.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
