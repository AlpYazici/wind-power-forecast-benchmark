#!/usr/bin/env python3
"""Post hoc, added after the one scoring: how far the verdicts that rest on an interval end
near zero, and the stated non-overlap of two intervals, depend on the bootstrap's random draw.

Not part of the protocol's plan of the one scoring. Reads the window index, the hourly SCADA,
the stored predictions (the study's methods through the scorer's loader and its freeze guard,
the supplementary S_srv_ models after the record check of scripts/supplementary_score.py) and,
for the benchmark of published WindFM, its stored per-window results; writes nothing but its
own record.

Verdicts. VERDICTS lists the skill verdicts that paper/paper.tex states in its text or prints in
its tables at commit 5c0eda9 (original identifier; docs/commit_map.md): each is a run, a pair,
a score, a horizon, a farm or the farm average, and the interval the verdict uses (95%, or 97.5%
for the success criterion's first condition and the rows that print it). Those whose interval
has an end within NEAR (0.005) of zero are recomputed with the study's own procedure
(scripts/study_score.py skill(): 14-day blocks of origins from the start of the split's period,
drawn separately per farm; for Part 1, scripts/benchmark_pooled.py pooled_skill()): with seed 0
and 2,000 resamples, which must give the stored interval; with each of the bootstrap seeds
1-100 and 2,000 resamples; and once with seed 0 and 200,000 resamples. For each: the ends over
the 100 seeds, how many of the 100 give the stored verdict, and the 200,000-resample interval and
verdict.

Non-overlap. The paper states that C's 24 h MAE skill against A has 95% intervals on the primary
and on the dense 2024 windows that do not overlap. For each bootstrap seed 0-100 (the same seed
for both sets) and for 200,000 resamples: both intervals, and whether they overlap.

Writes outputs/study/posthoc/interval_seeds.json.

Usage (from the repository root):
    python scripts/posthoc_interval_seeds.py
"""

import json
import sys
import time
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT, PROJECT_ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import benchmark_pooled as pe  # noqa: E402
import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "interval_seeds.json"
NEAR = 0.005
OTHER_SEEDS = range(1, 101)
LARGE = 200_000
H4 = ["24", "48", "72", "168"]
AVG = ["farm_average"]
FARMS3 = ["hill_of_towie", "kelmarsh", "penmanshiel", "farm_average"]
SUPP = "supplementary/server"
# Runs: score file, split, first origin, recalibrated
RUNS = {
    "v": ("scores_validation.json", "validation", None, False),
    "t": ("scores_test.json", "test", None, False), "c": ("scores_confirmation.json", "confirmation", None, False),
    "td": ("scores_test_dense.json", "test_dense", None, False),
    "cd": ("scores_confirmation_dense.json", "confirmation_dense", None, False),
    "tr": ("scores_test_recalibrated.json", "test", None, True),
    "cr": ("scores_confirmation_recalibrated.json", "confirmation", None, True),
    "tdr": ("scores_test_dense_recalibrated.json", "test_dense", None, True),
    "cdr": ("scores_confirmation_dense_recalibrated.json", "confirmation_dense", None, True),
    "at": ("scores_app_test.json", "test", "2024-03-24T12:00", False),
    "atd": ("scores_app_test_dense.json", "test_dense", "2024-03-24T12:00", False),
    **{f"s{k}": (f"{SUPP}/scores_{s}.json", s, None, False)
       for k, s in (("t", "test"), ("c", "confirmation"), ("td", "test_dense"), ("cd", "confirmation_dense"))},
}
NT = [f"S_srv_A2_no_turbine_seed{k} vs S_srv_A2_seed{k}" for k in (0, 1, 2)]
# (where in the paper, what it says, runs, pairs, scores, horizons, farms, interval)
VERDICTS = [
    ("The primary question; Table 2", "B's and C's 97.5% intervals against A lie below zero (condition 1)",
     ["t"], ["B vs A", "C vs A"], ["mae"], ["24"], AVG, "ci975"),
    ("The primary question; Horizons; Table 2", "B and C lost to A on the MAE at 48, 72 and 168 h",
     ["t"], ["B vs A", "C vs A"], ["mae"], ["48", "72", "168"], AVG, "ci95"),
    ("The primary question; Horizons; Table 2", "and on the probabilistic score at all four horizons",
     ["t"], ["B vs A", "C vs A"], ["prob"], H4, AVG, "ci95"),
    ("Horizons; Conclusion", "A beat the forecast through the fitted curve at every horizon",
     ["t"], ["A vs nwp_fitted"], ["mae"], H4, AVG, "ci95"),
    ("Horizons", "A beat A without history at every horizon", ["t"], ["A vs A_no_history"], ["mae"], H4, AVG, "ci95"),
    ("Horizons", "On the MAE, B and C tied with the fitted curve at 24 h",
     ["t"], ["B vs nwp_fitted", "C vs nwp_fitted"], ["mae"], ["24"], AVG, "ci95"),
    ("Horizons", "B lost to the fitted curve at 72 h", ["t"], ["B vs nwp_fitted"], ["mae"], ["72"], AVG, "ci95"),
    ("Horizons", "On the probabilistic score B and C beat the curve at every horizon",
     ["t"], ["B vs nwp_fitted", "C vs nwp_fitted"], ["prob"], H4, AVG, "ci95"),
    ("Horizons", "B tied with C at 24 h and lost to it at 48 and 72 h",
     ["t"], ["B vs C"], ["mae"], ["24", "48", "72"], AVG, "ci95"),
    ("Published WindFM", "published WindFM tied with persistence on the 24 h MAE",
     ["t"], ["published_windfm vs persistence"], ["mae"], ["24"], AVG, "ci95"),
    ("Published WindFM", "published WindFM lost to both curves at every horizon",
     ["t"], ["published_windfm vs nwp_library", "published_windfm vs nwp_fitted"], ["mae"], H4, AVG, "ci95"),
    ("Published WindFM", "B beat published WindFM at 24 h", ["t"], ["B vs published_windfm"], ["mae"], ["24"], AVG,
     "ci95"),
    ("Magnitudes; Table runs", "on every run B and C lost to A, and A beat the fitted curve (24 h MAE)",
     ["v", "t", "c", "td", "cd"], ["B vs A", "C vs A", "A vs nwp_fitted"], ["mae"], ["24"], AVG, "ci95"),
    ("Magnitudes", "on the dense 2024 windows C beat the fitted curve at 24 h and B lost to it",
     ["td"], ["C vs nwp_fitted", "B vs nwp_fitted"], ["mae"], ["24"], AVG, "ci95"),
    ("Magnitudes, 2025", "both transformers lost to A at every horizon on both scores",
     ["c"], ["B vs A", "C vs A"], ["mae", "prob"], H4, AVG, "ci95"),
    ("Validation against test", "on validation B tied with the fitted curve", ["v"], ["B vs nwp_fitted"], ["mae"],
     ["24"], AVG, "ci95"),
    ("Recalibration; Table runs", "after recalibration B and C still lost to A on every run",
     ["tr", "cr", "tdr", "cdr"], ["B vs A", "C vs A", "A vs nwp_fitted"], ["mae"], ["24"], AVG, "ci95"),
    ("Unseen farm; Appendix; Table unseen skill", "the unseen-farm variants against the library curve",
     ["at", "atd"], ["A_app vs nwp_library", "B_app vs nwp_library", "C_app vs nwp_library"], ["mae"], ["24"], FARMS3,
     "ci95"),
    ("The turbine's identity; Table seeds without turbine", "A without turbine against A of the same seed",
     ["st", "sc", "std", "scd"], NT, ["mae", "prob"], H4, AVG, "ci95"),
    ("The turbine's identity; Table seeds without turbine", "the same, 97.5% intervals at 24 h",
     ["st", "sc", "std", "scd"], NT, ["mae", "prob"], ["24"], AVG, "ci975"),
    ("The turbine's identity", "in 2025 A without turbine lost at every horizon (95% and 97.5%)",
     ["sc"], NT, ["mae", "prob"], ["48", "72", "168"], AVG, "ci975"),
    ("Hardware; Table seeds hardware", "seed 0 retrained on the server against the frozen model (24 h MAE, 97.5%)",
     ["st", "sc"], ["S_srv_A2_seed0 vs A", "S_srv_B2_seed0 vs B", "S_srv_C1_seed0 vs C"], ["mae"], ["24"], AVG,
     "ci975"),
]
CRITERION = "Seeds; Table seed pairs: no pairing of a B or C seed with an A or A-without-turbine seed met the success criterion"
BENCHMARK = [  # Part 1 (Table benchmark and its text): (part, reference, score, horizons)
    ("all_windows", "persistence", "mae", ["24", "168"]), ("all_windows", "climatology", "mae", ["24", "168"]),
    ("all_windows", "blend", "mae", ["24", "168"]), ("all_windows", "blend", "rmse", ["24", "168"]),
    ("issued_forecast", "nwp_library", "mae", ["24", "168"]), ("issued_forecast", "nwp_empirical", "mae", ["24", "168"]),
]
CHOSEN = {"A": "A2", "B": "B2", "C": "C1"}


def stored_file(run: str) -> dict:
    return json.loads((study.OUTPUT_DIR / RUNS[run][0]).read_text())


def pair_name(run: str, pair: str) -> str:
    """The stored name of a pair (the chosen configurations in the validation run)."""
    x, y = pair.split(" vs ")
    return f"{CHOSEN.get(x, x)} vs {CHOSEN.get(y, y)}" if run == "v" else pair


def criterion_entries(files: dict) -> list[tuple]:
    """Every interval the success criterion reads, for every pairing of seeds the paper's table counts."""
    out = []
    for run in ("st", "sc", "std", "scd"):
        for per in files[run]["seed_verdicts"].values():
            for v in per.values():
                for pair in v["pairings"]:
                    out.append((CRITERION, run, pair, "mae", "24", "farm_average", "ci975"))
                    out += [(CRITERION, run, pair, "mae", h, "farm_average", "ci95") for h in ("48", "72", "168")]
                    out += [(CRITERION, run, pair, "prob", h, "farm_average", "ci95") for h in H4]
    return out


def entries(files: dict) -> list[tuple]:
    """(where and what, run, stored pair, score, horizon, farm, interval) of every listed verdict."""
    out = []
    for where, says, runs, pairs, scores, horizons, farms, level in VERDICTS:
        for run in runs:
            for pair in pairs:
                for metric in scores:
                    for h in horizons:
                        for farm in farms:
                            if farm in files[run]["farms"] or farm == "farm_average":
                                out.append((f"{where}: {says}", run, pair_name(run, pair), metric, h, farm, level))
    return list(dict.fromkeys(out + criterion_entries(files)))


def interval_of(s: dict, level: str) -> tuple[list[float], str]:
    return s[level], s["verdict" if level == "ci95" else "verdict_975"]


def near_zero(ends: list[float]) -> bool:
    return min(abs(ends[0]), abs(ends[1])) <= NEAR


# --- Recomputing an interval -------------------------------------------------------------------------

class RunData:
    """Per-window sums of a run's methods, as scripts/study_score.py's score() computes them."""

    def __init__(self, run: str):
        _, split, first, self.recalibrate = RUNS[run]
        windows = predictions.scored_windows(split)
        if first is not None:
            windows = windows[windows["origin"] >= pd.Timestamp(first, tz="UTC")].reset_index(drop=True)
        self.run, self.split, self.windows = run, split, windows
        self.farms = [f for f in study.FARMS if f in set(windows["farm"])]
        self.rows = {f: (windows["farm"] == f).to_numpy() for f in self.farms}
        self.block = {f: sc.blocks(windows[self.rows[f]], split) for f in self.farms}
        self.target = features.window_scada(windows, "target")["power"]
        self.sums = {h: {f: {} for f in self.farms} for h in H4}
        self.files = []

    def add(self, method: str) -> None:
        if method in self.sums["24"][self.farms[0]]:
            return
        v, meta = posthoc.load([method], self.split, self.windows)[method]
        self.files.append(predictions.path(method, self.split))
        if self.recalibrate and sc.forecast_driven(method, meta):
            v, _ = sc.recalibrated(method, self.split, self.windows, v)
            self.files += [predictions.path(method, s) for s in sc.RECALIBRATION_POOL[self.split]]
        for h in H4:
            for f in self.farms:
                rated = study.FARMS[f]["rated_mw"]
                s = sc.window_sums(v[self.rows[f]], self.target[self.rows[f]], int(h))
                self.sums[h][f][method] = {k: x / rated ** (2 if k == "sq" else 1) for k, x in s.items()}

    def interval(self, pair: str, metric: str, h: str, farm: str, level: str, seed: int, resamples: int):
        x, y = pair.split(" vs ")
        kind, root = sc.METRICS[metric]
        farms = self.farms if farm == "farm_average" else [farm]
        s = posthoc.skill(self.sums[h], self.block, farms, x, y, kind, int(h), root, seed, resamples)
        return interval_of(s[farm], level)


class BenchmarkData:
    """Part 1's per-window results (scripts/benchmark_pooled.py, sampling seed 0)."""

    def __init__(self):
        self.farms = pe.load(0)
        self.files = sorted({PROJECT_ROOT / p for d in self.farms.values() for p in d["files"].values()})

    def interval(self, part: str, ref: str, metric: str, h: str, seed: int, resamples: int):
        key, group = ("windows", self.farms) if part == "all_windows" else (
            "nwp_windows", {f: d for f, d in self.farms.items() if "nwp_windows" in d})
        with mock.patch.object(pe.ev, "N_BOOTSTRAP", resamples):
            s = pe.pooled_skill(group, key, h, ref, metric, [[f] for f in group], seed)["farm_average"]
        return s["ci95"], s["verdict"]


def robustness(compute, stored_ends: list[float], stated: str) -> dict:
    """The interval with seed 0 (checked against the stored one), the 100 other seeds, and 200,000 resamples."""
    ends, verdict = compute(0, posthoc.RESAMPLES)
    if max(abs(a - b) for a, b in zip(ends, stored_ends)) > 1e-12 or verdict != stated:
        raise ValueError(f"seed 0 gives {ends} {verdict}, stored {stored_ends} {stated}")
    others = [compute(s, posthoc.RESAMPLES) for s in OTHER_SEEDS]
    lows, highs = np.array([e[0][0] for e in others]), np.array([e[0][1] for e in others])
    large, large_verdict = compute(0, LARGE)
    return {"stored": {"ci": stored_ends, "verdict": stated},
            "other_seeds": {"n": len(others), "same_verdict": sum(v == stated for _, v in others),
                            "verdicts": {k: sum(v == k for _, v in others) for k in ("beats", "tie", "loses")},
                            "lower_end": {"min": float(lows.min()), "median": float(np.median(lows)), "max": float(lows.max())},
                            "upper_end": {"min": float(highs.min()), "median": float(np.median(highs)),
                                          "max": float(highs.max())}},
            "resamples_200000": {"ci": [float(x) for x in large], "verdict": large_verdict,
                                 "same_verdict": large_verdict == stated}}


def main() -> None:
    started = time.time()
    files = {run: stored_file(run) for run in RUNS}
    listed = entries(files)
    near = []
    for item in listed:
        where, run, pair, metric, h, farm, level = item
        ends, verdict = interval_of(files[run]["skill"][pair][metric][h][farm], level)
        if near_zero(ends):
            near.append((item, ends, verdict))
    bench_stored = json.loads((PROJECT_ROOT / "outputs/benchmark/pooled/results_pooled.json").read_text())["seeds"]["0"]
    bench_near = []
    for part, ref, metric, horizons in BENCHMARK:
        for h in horizons:
            s = bench_stored[part]["skill"][ref][metric][h]["farm_average"]
            if near_zero(s["ci95"]):
                bench_near.append(((part, ref, metric, h), s["ci95"], s["verdict"]))
    print(f"{len(listed)} study verdicts, {len(near)} near zero; Part 1: {len(bench_near)} near zero", flush=True)

    data, results = {}, []
    for (where, run, pair, metric, h, farm, level), ends, verdict in near:
        if run not in data:
            data[run] = RunData(run)
        for m in pair.split(" vs "):
            data[run].add(m)
        d = data[run]
        r = robustness(lambda seed, n: d.interval(pair, metric, h, farm, level, seed, n), ends, verdict)
        results.append({"paper": where, "run": RUNS[run][0], "pair": pair, "score": metric, "horizon_h": int(h),
                        "farm": farm, "interval": {"ci95": "95%", "ci975": "97.5%"}[level], **r})
        print(f"  {run} {pair} {metric} {h} {farm} {level}: stored {verdict}; "
              f"{r['other_seeds']['same_verdict']}/100; 200k {r['resamples_200000']['verdict']}", flush=True)
    bench = BenchmarkData() if bench_near else None
    for (part, ref, metric, h), ends, verdict in bench_near:
        r = robustness(lambda seed, n: bench.interval(part, ref, metric, h, seed, n), ends, verdict)
        results.append({"paper": "Part 1, Table benchmark", "run": "outputs/benchmark/pooled/results_pooled.json",
                        "pair": f"published WindFM vs {ref} ({part})", "score": metric, "horizon_h": int(h),
                        "farm": "farm_average", "interval": "95%", **r})

    for run in ("t", "td"):
        if run not in data:
            data[run] = RunData(run)
        for m in ("C", "A"):
            data[run].add(m)
    overlap = {"what": ("C against A, 24 h MAE, 95% intervals on the primary 2024 windows (scores_test.json) and on "
                        "the dense 2024 windows (scores_test_dense.json), with the same bootstrap seed for both; "
                        "they overlap if the primary interval's upper end is at or above the dense interval's lower end"),
               "by_seed": {}}
    for seed, n in [*((s, posthoc.RESAMPLES) for s in [0, *OTHER_SEEDS]), (0, LARGE)]:
        primary, _ = data["t"].interval("C vs A", "mae", "24", "farm_average", "ci95", seed, n)
        dense, _ = data["td"].interval("C vs A", "mae", "24", "farm_average", "ci95", seed, n)
        key = f"seed {seed}" if n == posthoc.RESAMPLES else f"seed {seed}, {n} resamples"
        overlap["by_seed"][key] = {"primary": primary, "dense": dense, "gap": dense[0] - primary[1],
                                   "overlap": primary[1] >= dense[0]}
    seeds = [overlap["by_seed"][f"seed {s}"] for s in OTHER_SEEDS]
    overlap["other_seeds_without_overlap"] = sum(not x["overlap"] for x in seeds)
    overlap["other_seeds"] = len(seeds)
    overlap["seed_0_overlap"] = overlap["by_seed"]["seed 0"]["overlap"]
    overlap["resamples_200000_overlap"] = overlap["by_seed"][f"seed 0, {LARGE} resamples"]["overlap"]

    inputs = [study.WINDOWS_PATH, *(study.OUTPUT_DIR / f for f, *_ in RUNS.values()),
              *sorted({p for d in data.values() for p in d.files}), *(bench.files if bench else [])]
    result = {
        **study.provenance("scripts/posthoc_interval_seeds.py", inputs, []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "paper_commit": "5c0eda9 (original identifier; docs/commit_map.md gives the published one)",
        "near": NEAR,
        "procedure": {"blocks": "14-day blocks of origins from the start of the split's period, per farm",
                      "resamples": posthoc.RESAMPLES, "stored_seed": 0, "other_seeds": [OTHER_SEEDS.start,
                                                                                       OTHER_SEEDS.stop - 1],
                      "large_run": {"seed": 0, "resamples": LARGE}},
        "verdicts_listed": len(listed),
        "verdicts_near_zero": len(results),
        "verdicts": results,
        "non_overlap": overlap,
        "seconds": round(time.time() - started),
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)} ({result['seconds']} s)")
    print("non-overlap: other seeds without overlap", overlap["other_seeds_without_overlap"], "of", len(seeds),
          "; 200k overlap", overlap["resamples_200000_overlap"])


if __name__ == "__main__":
    main()
