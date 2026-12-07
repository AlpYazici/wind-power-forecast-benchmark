#!/usr/bin/env python3
"""Score one set of post hoc supplementary models of docs/supplementary.md, once.

The models scored are the server's (--set server; docs/supplementary.md, Runs
moved to a Linux server): A2, B2, C1 and A2 without the turbine input
(S_srv_..._seed<k>), seeds 0, 1 and 2, all trained on one machine; or the
smoke run's (--set smoke), the same tiny, seeds 0 and 1, on its handful of
windows per farm. The laptop's runs are not scored. One run per set of windows
(runs_of): the 253 primary test windows, the 194 Hill of Towie 2025 windows
and the two dense grids; B's supplementary models predict no dense windows.
The frozen A, B, C and the forecast through the fitted curve are scored next
to them.

Every run is scored by scripts/study_score.py's score() (the study's metrics,
windows and block bootstrap), with one change made in this process only: the
function that reads a prediction file. A frozen method is read by
study_score.read, freeze guard included; a supplementary method (name
beginning with S_) only after src/study/supplementary.py's check_record has
found its model and prediction files with the MD5s of its record. The study's
own scorer refuses S_ files on 2024 and 2025 windows; nothing in it is
changed.

Added to each run's file:
  success_criterion   the three conditions of the protocol's success criterion
                      (study_score_once.success_criterion) for B and C, each
                      seed, against A, each seed, and against A without
                      turbine, each seed; and for frozen B and C against frozen
                      A. Descriptive: it decides nothing here
  seed_verdicts       for B and C, the criterion result and every
                      farm-averaged verdict of each pairing of seeds, and the
                      pairings where it differs from the frozen pairing's
                      (against A) or from seed 0 against seed 0 (against A
                      without turbine)
  seeds               per design, the farm-averaged MAE and probabilistic score
                      at 24 h and 168 h of each seed and of the frozen model,
                      the seeds' spread, and the gaps between designs' ranges
  ranking             the farm-averaged 24 h MAE of A, A without turbine, B and
                      C, per seed and frozen
  frozen_as_scored    for every frozen method, the largest absolute difference
                      of its errors from the study's score file of the same
                      windows (outputs/study/scores_<split>.json; not on the
                      smoke run's windows)

Writes scores_<split>.json for every run into the set's output directory, and
nothing unless every run completes; refuses to run if any of them exists.

Usage (from the repository root):
    python scripts/supplementary_score.py --set server
"""

import argparse
import json
import sys
import time
from itertools import combinations
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_score as sc  # noqa: E402
import study_score_once as so  # noqa: E402
from src.data import study  # noqa: E402
from src.study import predictions  # noqa: E402
from src.study import supplementary as sp  # noqa: E402

SPLITS = ["test", "confirmation", "test_dense", "confirmation_dense"]
B_SPLITS = ["test", "confirmation"]  # B's supplementary models predict no dense windows
BASE = {"A": "A2", "B": "B2", "C": "C1", "A_nt": "A2_no_turbine"}
GROUPS = ["A", "A_nt", "B", "C"]  # A_nt: A2 without the turbine input
FROZEN = {"A": "A", "B": "B", "C": "C"}  # the frozen model of each design (A_nt has none)
HORIZONS = ["24", "48", "72", "168"]
SEED_METRICS = [("mae", "24"), ("mae", "168"), ("prob", "24"), ("prob", "168")]
FROZEN_METHODS = ["A", "B", "C", "nwp_fitted"]
STUDY_READ = sc.read  # the study's reader with its freeze guard, kept before score_run swaps sc.read
STUDY_SCORED_WINDOWS = predictions.scored_windows  # kept before the smoke run swaps it


def seeds_of(s: sp.RunSet, group: str, split: str) -> list[str]:
    """The set's models of *group* (one per seed) scored on *split*."""
    if group == "B" and split not in B_SPLITS:
        return []
    return [f"{s.prefix}{BASE[group]}_seed{k}" for k in s.seeds]


def run_of(s: sp.RunSet, split: str) -> dict:
    g = {group: seeds_of(s, group, split) for group in GROUPS}
    criteria = [(x, r) for d in "BC" for x in g[d] for r in [*g["A"], *g["A_nt"]]] + [("B", "A"), ("C", "A")]
    pairs = [*criteria, ("A", "nwp_fitted"),
             *((g[d][0], FROZEN[d]) for d in "ABC" if g[d]),  # the set's seed 0 against the frozen model
             *((nt, a) for nt, a in zip(g["A_nt"], g["A"])), *((nt, "nwp_fitted") for nt in g["A_nt"]),
             *((m, g[d][0]) for d in GROUPS for m in g[d][1:])]  # each seed against seed 0
    methods = [*FROZEN_METHODS, *(m for d in GROUPS for m in g[d])]
    return {"split": split, "set": s.name, "groups": g, "methods": methods, "pairs": pairs, "criteria": criteria}


def runs_of(s: sp.RunSet) -> dict:
    return {split: run_of(s, split) for split in SPLITS}


def out_path(s: sp.RunSet, name: str) -> Path:
    return s.output_dir / f"scores_{name}.json"


def read(method: str, split: str):
    """study_score.read for frozen methods; for S_ methods the stored file after check_record."""
    if not method.startswith(sp.PREFIX):
        return STUDY_READ(method, split)
    w, values, meta = predictions.read(method, split)
    sp.check_record(method, split, meta)
    return w, values, meta


def farm_average(body: dict, m: str, metric: str, h: str) -> float:
    return body["errors_pct_rated"][metric][h][m]["farm_average"]


def seeds_summary(body: dict, run: dict) -> dict:
    """Each group's seeds and frozen model, the seeds' spread, and the gaps between groups' seed ranges."""
    groups = {d: m for d, m in run["groups"].items() if m}
    out = {"what": ("farm-averaged errors, % of rated; spread = largest minus smallest of the seeds; two ranges "
                    "overlap if neither's smallest value exceeds the other's largest, else gap_between_ranges is "
                    "the distance between them and lower the group below; frozen is the frozen model, not a seed"),
           "groups": {}, "gaps": {}}
    for d, members in groups.items():
        out["groups"][d] = {}
        for metric, h in SEED_METRICS:
            v = {f"seed{k}": farm_average(body, m, metric, h) for k, m in zip(sp.set_of(members[0]).seeds, members)}
            values = list(v.values())
            v.update(n_seeds=len(values), min=min(values), max=max(values), spread=max(values) - min(values),
                     mean=sum(values) / len(values))
            v["frozen"] = farm_average(body, FROZEN[d], metric, h) if d in FROZEN else None
            out["groups"][d][f"{metric}_{h}"] = v
    for x, y in combinations(groups, 2):
        out["gaps"][f"{x} vs {y}"] = {}
        for key in out["groups"][x]:
            a, b = out["groups"][x][key], out["groups"][y][key]
            out["gaps"][f"{x} vs {y}"][key] = {
                "overlap": not (a["min"] > b["max"] or b["min"] > a["max"]),
                "gap_between_ranges": max(a["min"] - b["max"], b["min"] - a["max"], 0.0),
                "lower": x if a["max"] < b["min"] else y if b["max"] < a["min"] else None,
                "difference_of_means": a["mean"] - b["mean"]}
    return out


def seed_verdicts(body: dict, run: dict) -> dict:
    """For B and C against A (each pairing of seeds) and against A without turbine (each pairing): the
    criterion result and each farm-averaged verdict (24 h MAE at 97.5%, the rest at 95%), and the
    pairings where it differs from the reference pairing: frozen B or C against frozen A; seed 0 against
    seed 0 for A without turbine, which has no frozen model."""
    g, out = run["groups"], {}
    for d in "BC":
        if not g[d]:
            continue
        out[d] = {}
        for ref, reference in (("A", f"{d} vs A"), ("A_nt", f"{g[d][0]} vs {g['A_nt'][0]}")):
            pairings = [f"{x} vs {r}" for x in g[d] for r in g[ref]]
            met = {p: body["success_criterion"][p]["beats_gradient_boosting"] for p in [reference, *pairings]}
            verdicts = {}
            for metric in ("mae", "prob"):
                for h in HORIZONS:
                    key = "verdict_975" if (metric, h) == ("mae", "24") else "verdict"
                    v = {p: body["skill"][p][metric][h]["farm_average"][key] for p in [reference, *pairings]}
                    verdicts[f"{metric}_{h}"] = {
                        "by_pairing": v, "differs_from_reference": [p for p in pairings if v[p] != v[reference]]}
            changed = [p for p in pairings if met[p] != met[reference]]
            out[d][ref] = {"reference": reference, "pairings": pairings, "criterion_met": met,
                           "n_pairings_met": sum(met[p] for p in pairings),
                           "criterion_differs_from_reference": changed, "verdicts": verdicts,
                           "any_change": bool(changed or any(v["differs_from_reference"] for v in verdicts.values()))}
    return out


def ranking(body: dict, run: dict) -> dict:
    mae = body["errors_pct_rated"]["mae"]["24"]
    sets = {"frozen": ["A", "B", "C"]}
    for i, k in enumerate(sp.SETS[run["set"]].seeds):
        sets[f"seed {k}"] = [run["groups"][d][i] for d in GROUPS if run["groups"][d]]
    return {name: {"mae_24h_farm_average": {m: mae[m]["farm_average"] for m in methods},
                   "lowest_first": sorted(methods, key=lambda m: mae[m]["farm_average"])}
            for name, methods in sets.items()}


def frozen_as_scored(body: dict, split: str) -> dict:
    """Largest absolute difference of the frozen methods' errors from the study's score file."""
    stored = json.loads((study.OUTPUT_DIR / f"scores_{split}.json").read_text())["errors_pct_rated"]
    out = {}
    for m in FROZEN_METHODS:
        out[m] = max(abs(body["errors_pct_rated"][k][h][m][f] - stored[k][h][m][f])
                     for k in body["errors_pct_rated"] for h in body["errors_pct_rated"][k]
                     for f in body["errors_pct_rated"][k][h][m])
    return {"study_file": f"outputs/study/scores_{split}.json", "max_abs_diff_pct_rated": out}


def smoke_windows(split: str, index=None):
    """The smoke run's scored windows: those its models predicted."""
    return sp.smoke_subset(STUDY_SCORED_WINDOWS(split, index), sp.SMOKE_WINDOWS["scored"])


def score_run(run: dict) -> dict:
    smoke = run["set"] == "smoke"
    with sp.swapped(sc, "read", read), sp.swapped(predictions, "scored_windows",
                                                  smoke_windows if smoke else STUDY_SCORED_WINDOWS):
        body = sc.score(run["split"], run["methods"], run["pairs"])
    body["success_criterion"] = {f"{x} vs {a}": so.success_criterion(body, x, a) for x, a in run["criteria"]}
    body["seed_verdicts"] = seed_verdicts(body, run)
    body["seeds"] = seeds_summary(body, run)
    body["ranking"] = ranking(body, run)
    body["frozen_as_scored"] = None if smoke else frozen_as_scored(body, run["split"])
    return body


def inputs_of(run: dict) -> list[Path]:
    return [study.WINDOWS_PATH, *(predictions.path(m, run["split"]) for m in run["methods"]),
            *(sp.record_path(m) for m in run["methods"] if m.startswith(sp.PREFIX))]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--set", required=True, choices=["server", "smoke"])
    s = sp.SETS[p.parse_args().set]
    runs = runs_of(s)
    present = [n for n in runs if out_path(s, n).exists()]
    if present:
        raise FileExistsError(f"already scored: {present}; the supplementary models are scored once")
    bodies = {}
    for name, run in runs.items():
        started = time.time()
        bodies[name] = score_run(run)
        print(f"{name}: {time.time() - started:.0f} s", flush=True)
    for name, body in bodies.items():
        payload = {**study.provenance("scripts/supplementary_score.py", inputs_of(runs[name]), []), "run": name,
                   "set": s.name, "post_hoc": "docs/supplementary.md: scored after the 2024 and 2025 windows were "
                                              "scored once", **body}
        study.write_json(out_path(s, name), payload)
        print(f"saved {out_path(s, name).relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
