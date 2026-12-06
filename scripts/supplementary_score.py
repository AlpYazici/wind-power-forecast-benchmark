#!/usr/bin/env python3
"""Score the post hoc supplementary models of docs/supplementary.md, once.

Every run of RUNS is scored by scripts/study_score.py's score() (the study's
metrics, windows and block bootstrap), with one change made in this process
only: the function that reads a prediction file. A frozen method is read by
study_score.read, freeze guard included; a supplementary method (name
beginning with S_) only after src/study/supplementary.py's check_record has
found its record committed and unchanged and its model and prediction files
with the recorded MD5s. The study's own scorer refuses S_ files on 2024 and
2025 windows; nothing in it is changed.

Added to each run's file:
  success_criterion   for the pairs of the run's "criteria"
                      (study_score_once.success_criterion; descriptive here)
  seeds               (S1) per design, the farm-averaged MAE and probabilistic
                      score at 24 h and 168 h of seeds 0 (frozen), 1 and 2 and
                      the seed 0 rerun; the spread of seeds 0-2; for each pair of
                      designs whether their seed ranges overlap
  ranking             (S2) the farm-averaged 24 h MAE of the method sets of RANKINGS
  frozen_as_scored    for every frozen method of the run, the largest absolute
                      difference of its errors from the study's score file of
                      the same windows (outputs/study/scores_<split>.json)

Writes outputs/study/supplementary/scores_<run>.json for every run, and
nothing unless every run completes; refuses to run if any of them exists.

Usage (from the repository root):
    python scripts/supplementary_score.py
"""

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

BASE = {"A": "A2", "B": "B2", "C": "C1"}
SEEDS = {d: {0: d, 1: f"S_{BASE[d]}_seed1", 2: f"S_{BASE[d]}_seed2"} for d in "ABC"}
RERUN = {d: f"S_{BASE[d]}_seed0" for d in "ABC"}
SEED_METRICS = [("mae", "24"), ("mae", "168"), ("prob", "24"), ("prob", "168")]
S2_MODELS = ["S_A2_no_turbine", "S_C1_turbine"]
RANKINGS = {"A without turbine, C, B": ["S_A2_no_turbine", "C", "B"], "A, C with turbine, B": ["A", "S_C1_turbine", "B"],
            "frozen A, C, B": ["A", "C", "B"]}
S3_MODELS = ["S_A2_issued", "S_A2_mixed", "S_C1_issued", "S_C1_mixed"]
FROZEN_METHODS = ["A", "B", "C", "nwp_fitted"]
STUDY_READ = sc.read  # the study's reader with its freeze guard, kept before score_run swaps sc.read


def _unique(pairs: list) -> list:
    return list(dict.fromkeys(pairs))


def s1(split: str, designs: str) -> dict:
    sup = {d: [SEEDS[d][1], SEEDS[d][2], RERUN[d]] for d in designs}
    pairs = [*((d, "A") for d in designs if d != "A"),
             *((m, "A") for d in designs for m in sup[d]),
             *((m, d) for d in designs for m in sup[d]),
             *((SEEDS[d][k], SEEDS["A"][k]) for d in designs if d != "A" for k in (1, 2))]
    criteria = [(SEEDS[d][k], a) for d in designs if d != "A" for k in (1, 2) for a in ("A", SEEDS["A"][k])]
    return {"experiment": "S1", "split": split, "methods": [*designs, *(m for d in designs for m in sup[d])],
            "pairs": _unique(pairs), "criteria": criteria if split == "test" else [], "designs": list(designs)}


def s2(split: str, with_b: bool) -> dict:
    pairs = [("S_A2_no_turbine", "A"), ("S_C1_turbine", "C"), ("S_C1_turbine", "A"), ("C", "S_A2_no_turbine"),
             ("S_C1_turbine", "S_A2_no_turbine"), ("C", "A")]
    criteria = [("C", "S_A2_no_turbine"), ("S_C1_turbine", "A"), ("S_C1_turbine", "S_A2_no_turbine")]
    if with_b:
        pairs += [("B", "S_A2_no_turbine"), ("B", "S_C1_turbine"), ("B", "A")]
        criteria = [("B", "S_A2_no_turbine"), *criteria]
    return {"experiment": "S2", "split": split, "methods": ["A", *(["B"] if with_b else []), "C", *S2_MODELS],
            "pairs": pairs, "criteria": criteria if split == "test" else []}


def s3(split: str) -> dict:
    return {"experiment": "S3", "split": split, "methods": ["A", "C", "nwp_fitted", *S3_MODELS],
            "pairs": [(m, ref) for m in S3_MODELS for ref in ("A", "C", "nwp_fitted")], "criteria": []}


RUNS = {
    "S1_test": s1("test", "ABC"), "S1_confirmation": s1("confirmation", "ABC"),
    "S1_test_dense": s1("test_dense", "AC"), "S1_confirmation_dense": s1("confirmation_dense", "AC"),
    "S2_test": s2("test", True), "S2_confirmation": s2("confirmation", True),
    "S2_test_dense": s2("test_dense", False), "S2_confirmation_dense": s2("confirmation_dense", False),
    "S3_confirmation": s3("confirmation"), "S3_confirmation_dense": s3("confirmation_dense"),
}


def out_path(name: str) -> Path:
    return sp.OUTPUT_DIR / f"scores_{name}.json"


def read(method: str, split: str):
    """study_score.read for frozen methods; for S_ methods the stored file after check_record."""
    if not method.startswith(sp.PREFIX):
        return STUDY_READ(method, split)
    w, values, meta = predictions.read(method, split)
    sp.check_record(method, split, meta)
    return w, values, meta


def seeds_summary(body: dict, designs: list[str]) -> dict:
    """Seeds 0 (frozen), 1, 2 and the seed 0 rerun per design; spread and overlap of the seed ranges."""
    e = body["errors_pct_rated"]

    def value(m, metric, h):
        return e[metric][h][m]["farm_average"]

    out = {"what": ("farm-averaged errors, % of rated; spread = largest minus smallest of seeds 0 (frozen), 1 "
                    "and 2; ranges of two designs overlap if neither's smallest value exceeds the other's largest"),
           "designs": {}, "overlap": {}}
    for d in designs:
        per = {f"{metric}_{h}": {"seed0_frozen": value(SEEDS[d][0], metric, h), "seed1": value(SEEDS[d][1], metric, h),
                                 "seed2": value(SEEDS[d][2], metric, h), "seed0_rerun": value(RERUN[d], metric, h)}
               for metric, h in SEED_METRICS}
        for v in per.values():
            three = [v["seed0_frozen"], v["seed1"], v["seed2"]]
            v.update(min=min(three), max=max(three), spread=max(three) - min(three))
        out["designs"][d] = per
    for x, y in combinations(designs, 2):
        out["overlap"][f"{x} vs {y}"] = {}
        for key in out["designs"][x]:
            a, b = out["designs"][x][key], out["designs"][y][key]
            out["overlap"][f"{x} vs {y}"][key] = {
                "overlap": not (a["min"] > b["max"] or b["min"] > a["max"]),
                "gap_between_ranges": max(a["min"] - b["max"], b["min"] - a["max"], 0.0)}
    return out


def ranking(body: dict) -> dict:
    mae = body["errors_pct_rated"]["mae"]["24"]
    out = {}
    for name, methods in RANKINGS.items():
        present = [m for m in methods if m in mae]
        order = sorted(present, key=lambda m: mae[m]["farm_average"])
        out[name] = {"mae_24h_farm_average": {m: mae[m]["farm_average"] for m in present}, "lowest_first": order}
    return out


def frozen_as_scored(body: dict, split: str) -> dict:
    """Largest absolute difference of the frozen methods' errors from the study's score file."""
    stored = json.loads((study.OUTPUT_DIR / f"scores_{split}.json").read_text())["errors_pct_rated"]
    out = {}
    for m in (m for m in FROZEN_METHODS if m in body["methods"]):
        out[m] = max(abs(body["errors_pct_rated"][k][h][m][f] - stored[k][h][m][f])
                     for k in body["errors_pct_rated"] for h in body["errors_pct_rated"][k]
                     for f in body["errors_pct_rated"][k][h][m])
    return {"study_file": f"outputs/study/scores_{split}.json", "max_abs_diff_pct_rated": out}


def score_run(name: str) -> dict:
    run = RUNS[name]
    with sp.swapped(sc, "read", read):
        body = sc.score(run["split"], run["methods"], run["pairs"])
    body["success_criterion"] = {f"{x} vs {a}": so.success_criterion(body, x, a) for x, a in run["criteria"]}
    if run["experiment"] == "S1":
        body["seeds"] = seeds_summary(body, run["designs"])
    if run["experiment"] == "S2":
        body["ranking"] = ranking(body)
    body["frozen_as_scored"] = frozen_as_scored(body, run["split"])
    return body


def inputs_of(run: dict) -> list[Path]:
    return [study.WINDOWS_PATH, *(predictions.path(m, run["split"]) for m in run["methods"]),
            *(sp.record_path(m) for m in run["methods"] if m.startswith(sp.PREFIX))]


def main() -> None:
    present = [n for n in RUNS if out_path(n).exists()]
    if present:
        raise FileExistsError(f"already scored: {present}; the supplementary models are scored once")
    bodies = {}
    for name in RUNS:
        started = time.time()
        bodies[name] = score_run(name)
        print(f"{name}: {time.time() - started:.0f} s", flush=True)
    for name, body in bodies.items():
        run = RUNS[name]
        payload = {**study.provenance("scripts/supplementary_score.py", inputs_of(run), []), "run": name,
                   "post_hoc": "docs/supplementary.md: scored after the 2024 and 2025 windows were scored once",
                   "experiment": run["experiment"], **body}
        study.write_json(out_path(name), payload)
        print(f"saved {out_path(name).relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
