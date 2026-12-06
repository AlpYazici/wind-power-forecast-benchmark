#!/usr/bin/env python3
"""The one scoring of the 2024 and 2025 windows (docs/study_protocol.md,
Scoring once, and the plan in its Changes of 6 December 2026): every run of
RUNS, made from one commit by scripts/study_score.py's score(), each written
to outputs/study/scores_<run>.json. Nothing is written unless every run
completes. The protocol's decision rules, fixed here before any score exists,
are applied to the results and written with them:

  success_criterion  (scores_<split>.json of every run with B and C against
                     A) the three conditions of Success criterion for B and
                     for C, farm average; binding on the raw primary run only
  question_rule      (scores_test.json) Question's rule on the primary metric:
                     from the fitted curve, then A, C, B, a candidate replaces
                     the current choice only if it beats it (against A: the
                     success criterion; otherwise the 95% interval of the
                     24 h MAE skill against the current choice above 0)
  confirmation_rule  (scores_confirmation.json) whether the chosen method's
                     24 h MAE skill against the method it replaced loses at
                     Hill of Towie in 2025
  app_rule           (scores_app_test.json) amendment 4's rule: a variant
                     qualifies if it beats the library curve on the 24 h MAE;
                     among those, from A, C, B, one replaces the current
                     choice only if it beats it (95% interval)

--check, before the scoring: for every run, loads each method's predictions
as the scorer will (the file exists, covers the run's windows, and a design's
passes the freeze guard of src/study/predictions.py) and, for the
recalibrated runs, the dense predictions each forecast-driven method is
fitted on; checks that every method of every frozen configuration is in
REQUIRED, that every method is scored on every split REQUIRED lists, that
every model file still has its frozen MD5, and that no scores_<run>.json
exists. Reads no measured power. Writes outputs/study/prescore_check.json and
exits with status 1 if a check fails.

Usage (from the repository root):
    python scripts/study_score_once.py --check
    python scripts/study_score_once.py
"""

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import predictions  # noqa: E402

BASELINES = ["persistence", "climatology", "climatological_distribution", "blend", "nwp_library", "nwp_fitted"]
DESIGNS = ["A", "A_no_history", "B", "C"]
APP_VARIANTS = ["A_app", "C_app", "B_app"]  # from the simplest, as amendment 4 orders them
APP_FIRST_ORIGIN = "2024-03-24T12:00"  # amendment 4: the first origin whose 240 h the held runs cover
CRITERION = [("B", "A"), ("C", "A")]
SECONDARY = [*((x, ref) for x in ("A", "B", "C") for ref in BASELINES[::-1]),
             ("B", "C"), ("A", "A_no_history"), ("nwp_fitted", "nwp_library"), ("nwp_fitted", "persistence"),
             ("nwp_library", "persistence")]
PUBLISHED = [("B", "published_windfm"), *(("published_windfm", ref) for ref in
                                          ("persistence", "blend", "climatology", "climatological_distribution",
                                           "nwp_fitted", "nwp_library"))]
APP_PAIRS = [*((x, "nwp_library") for x in APP_VARIANTS), ("C_app", "A_app"), ("B_app", "A_app"),
             ("B_app", "C_app")]
WORKERS = 4


def _runs() -> dict[str, dict]:
    base = {
        "test": {"split": "test", "methods": [*BASELINES, "published_windfm", *DESIGNS],
                 "pairs": [*CRITERION, *SECONDARY, *PUBLISHED]},
        "confirmation": {"split": "confirmation", "methods": [*BASELINES, "published_windfm", *DESIGNS, "A_app"],
                         "pairs": [*CRITERION, *SECONDARY, *PUBLISHED, ("A_app", "nwp_library")]},
        "test_dense": {"split": "test_dense", "methods": [*BASELINES, *DESIGNS], "pairs": [*CRITERION, *SECONDARY]},
        "confirmation_dense": {"split": "confirmation_dense", "methods": [*BASELINES, *DESIGNS, "A_app"],
                               "pairs": [*CRITERION, *SECONDARY, ("A_app", "nwp_library")]},
        "app_test": {"split": "test", "methods": ["nwp_library", "nwp_fitted", "A", "B", "C", *APP_VARIANTS],
                     "pairs": APP_PAIRS, "first_origin": APP_FIRST_ORIGIN},
        "app_test_dense": {"split": "test_dense", "methods": ["nwp_library", "nwp_fitted", "A", "B", "C",
                                                              *APP_VARIANTS],
                           "pairs": APP_PAIRS, "first_origin": APP_FIRST_ORIGIN},
    }
    out = {}
    for recalibrate in (False, True):
        for name, run in base.items():
            out[name + ("_recalibrated" if recalibrate else "")] = {
                "first_origin": None, **run, "pairs": [list(p) for p in run["pairs"]], "recalibrate": recalibrate}
    return out


RUNS = _runs()
# Splits on which each method must be scored (B_app and C_app from APP_FIRST_ORIGIN on)
REQUIRED = {**{m: ["test", "confirmation", "test_dense", "confirmation_dense"]
               for m in [*BASELINES, *DESIGNS, "A_app"]},
            "published_windfm": ["test", "confirmation"],
            "B_app": ["test", "test_dense"], "C_app": ["test", "test_dense"]}


def out_path(name: str) -> Path:
    return study.OUTPUT_DIR / f"scores_{name}.json"


def first_origin(run: dict) -> pd.Timestamp | None:
    return None if run["first_origin"] is None else pd.Timestamp(run["first_origin"], tz="UTC")


def windows_of(run: dict) -> pd.DataFrame:
    """The windows a run scores, as score() selects them."""
    w = predictions.scored_windows(run["split"])
    start = first_origin(run)
    return w if start is None else w[w["origin"] >= start].reset_index(drop=True)


def inputs_of(run: dict, recalibrated: list[str]) -> list[Path]:
    """Every prediction file a run reads."""
    return [predictions.path(m, run["split"]) for m in run["methods"]] + [
        predictions.path(m, s) for m in recalibrated for s in sc.RECALIBRATION_POOL[run["split"]]]


# ---------------------------------------------------------------------------
# The protocol's rules
# ---------------------------------------------------------------------------

def success_criterion(result: dict, x: str, a: str = "A") -> dict:
    """Success criterion for design *x* against *a*, farm average."""
    sk = result["skill"][f"{x} vs {a}"]
    first = sk["mae"]["24"]["farm_average"]
    second = {h: sk["mae"][h]["farm_average"] for h in ("48", "72", "168")}
    third = {h: sk["prob"][h]["farm_average"] for h in ("24", "48", "72", "168")}
    conditions = {
        "1_mae_24h_ci975_above_0": {"skill": first["skill"], "ci975": first["ci975"],
                                    "met": first["verdict_975"] == "beats"},
        "2_mae_48_72_168h_not_losing_ci95": {"by_horizon": {h: {"skill": c["skill"], "ci95": c["ci95"],
                                                                "verdict": c["verdict"]} for h, c in second.items()},
                                             "met": all(c["verdict"] != "loses" for c in second.values())},
        "3_prob_24_48_72_168h_not_losing_ci95": {"by_horizon": {h: {"skill": c["skill"], "ci95": c["ci95"],
                                                                    "verdict": c["verdict"]} for h, c in third.items()},
                                                 "met": all(c["verdict"] != "loses" for c in third.values())},
    }
    return {"conditions": conditions, "beats_gradient_boosting": all(c["met"] for c in conditions.values())}


def question_rule(result: dict, criterion: dict) -> dict:
    """Question's rule on the primary metric, from the simplest candidate."""
    current, steps = "nwp_fitted", []
    for candidate in ("A", "C", "B"):
        if current == "A":
            beats = criterion[candidate]["beats_gradient_boosting"]
            how = "success criterion against A"
        else:
            beats = result["skill"][f"{candidate} vs {current}"]["mae"]["24"]["farm_average"]["verdict"] == "beats"
            how = "95% interval of the 24 h MAE skill"
        steps.append({"candidate": candidate, "against": current, "by": how, "beats": beats})
        if beats:
            current = candidate
    replaced = [s["against"] for s in steps if s["beats"] and s["candidate"] == current]
    return {"steps": steps, "chosen": current, "replaced": replaced[0] if replaced else None}


def confirmation_rule(confirmation: dict, rule: dict) -> dict:
    """Whether the chosen method's 24 h MAE skill against the one it replaced loses in 2025."""
    if rule["replaced"] is None:
        return {"chosen": rule["chosen"], "replaced": None, "held": None}
    c = confirmation["skill"][f"{rule['chosen']} vs {rule['replaced']}"]["mae"]["24"]["farm_average"]
    return {"chosen": rule["chosen"], "replaced": rule["replaced"], "skill": c["skill"], "ci95": c["ci95"],
            "verdict": c["verdict"], "held": c["verdict"] != "loses"}


def app_rule(result: dict) -> dict:
    """Amendment 4's rule among the app-eligible variants (no app decision hangs on it any more)."""
    verdict = {p: result["skill"][p]["mae"]["24"]["farm_average"]["verdict"] for p in result["skill"]}
    qualifying = [x for x in APP_VARIANTS if verdict[f"{x} vs nwp_library"] == "beats"]
    current, steps = "nwp_library", []
    for candidate in qualifying:
        beats = verdict[f"{candidate} vs {current}"] == "beats"
        steps.append({"candidate": candidate, "against": current, "beats": beats})
        if beats:
            current = candidate
    return {"qualifying": qualifying, "steps": steps, "chosen": current}


# ---------------------------------------------------------------------------
# Modes
# ---------------------------------------------------------------------------

def check() -> tuple[dict, list[str]]:
    """The pre-scoring check's report and its problems (none means ready)."""
    problems, runs, scored = [], {}, set()
    for name, run in RUNS.items():
        windows = windows_of(run)
        pools = {}
        try:
            loaded = sc.load(run["methods"], run["split"], windows)
            for m, (_, meta) in loaded.items():
                if run["recalibrate"] and sc.forecast_driven(m, meta):
                    pools[m] = sc.RECALIBRATION_POOL[run["split"]]
                    for s in pools[m]:
                        sc.read(m, s)  # exists and passes the freeze guard
        except (OSError, ValueError) as e:
            problems.append(f"{name}: {type(e).__name__}: {e}")
            continue
        scored |= {(m, run["split"]) for m in run["methods"]}
        runs[name] = {"split": run["split"], "first_origin": run["first_origin"], "recalibrate": run["recalibrate"],
                      "n_windows": {f: int(n) for f, n in windows["farm"].value_counts().sort_index().items()},
                      "methods": {m: {"design": meta["design"],
                                      "file": str(predictions.path(m, run["split"]).relative_to(PROJECT_ROOT))}
                                  for m, (_, meta) in loaded.items()},
                      "recalibration_pools": pools, "n_pairs": len(run["pairs"])}
    frozen = {}
    for path in sorted(predictions.FROZEN_DIR.glob("*.json")):
        config = json.loads(path.read_text())
        try:
            predictions.require_frozen(config["design"], config["model_files_md5"])
        except PermissionError as e:
            problems.append(f"{path.name}: {e}")
        changed = [f for f, md5 in config["model_files_md5"].items() if study.md5(PROJECT_ROOT / f) != md5]
        problems += [f"{f}: MD5 differs from {path.name}" for f in changed]
        problems += [f"{m} of {path.name} is not in REQUIRED" for m in config["methods"] if m not in REQUIRED]
        frozen[path.name] = {"methods": list(config["methods"]), "model_files": len(config["model_files_md5"]),
                             "model_files_unchanged": not changed}
    missing = [f"{m} on {s}" for m, splits in REQUIRED.items() for s in splits if (m, s) not in scored]
    problems += [f"not scored by any run: {x}" for x in missing]
    present = [str(out_path(n).relative_to(PROJECT_ROOT)) for n in RUNS if out_path(n).exists()]
    problems += [f"exists already: {x}" for x in present]
    report = {"runs": runs, "required": REQUIRED, "frozen": frozen, "score_files_present": present,
              "problems": problems}
    return report, problems


def run_one(name: str) -> tuple[str, dict, float]:
    run, started = RUNS[name], time.time()
    body = sc.score(run["split"], run["methods"], [tuple(p) for p in run["pairs"]], None, first_origin(run),
                    run["recalibrate"])
    return name, body, time.time() - started


def with_rules(bodies: dict) -> dict:
    """The protocol's rules, added to the bodies they belong to."""
    for body in bodies.values():
        if all(f"{x} vs {a}" in body["skill"] for x, a in CRITERION):
            body["success_criterion"] = {x: success_criterion(body, x, a) for x, a in CRITERION}
    rule = question_rule(bodies["test"], bodies["test"]["success_criterion"])
    bodies["test"]["question_rule"] = rule
    bodies["confirmation"]["confirmation_rule"] = confirmation_rule(bodies["confirmation"], rule)
    bodies["app_test"]["app_rule"] = app_rule(bodies["app_test"])
    return bodies


def score_all() -> None:
    present = [n for n in RUNS if out_path(n).exists()]
    if present:
        raise FileExistsError(f"already scored: {present}; the 2024 and 2025 windows are scored once")
    bodies = {}
    with ProcessPoolExecutor(WORKERS) as pool:
        for name, body, seconds in pool.map(run_one, RUNS):
            bodies[name] = body
            print(f"{name}: {seconds:.0f} s", flush=True)
    for name, body in with_rules(bodies).items():
        inputs = [study.WINDOWS_PATH, *inputs_of(RUNS[name], body["recalibrated"] or [])]
        payload = {**study.provenance("scripts/study_score_once.py", inputs, []), "run": name, **body}
        study.write_json(out_path(name), payload)
        print(f"saved {out_path(name).relative_to(PROJECT_ROOT)}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--check", action="store_true", help="check that every run can be scored; score nothing")
    args = p.parse_args()
    if args.check:
        report, problems = check()
        out = study.OUTPUT_DIR / "prescore_check.json"
        study.write_json(out, {**study.provenance("scripts/study_score_once.py", [study.WINDOWS_PATH], []), **report})
        print("\n".join(problems) if problems else f"ready: {len(RUNS)} runs; saved {out.relative_to(PROJECT_ROOT)}")
        sys.exit(1 if problems else 0)
    score_all()


if __name__ == "__main__":
    main()
