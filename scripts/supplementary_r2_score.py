#!/usr/bin/env python3
"""Score round 2 of the post hoc supplementary experiments (docs/supplementary.md,
Round 2), once: set server2 (S_r2_...), or its smoke run smoke2 on its
handful of windows per farm.

Every run is scored by scripts/study_score.py's score() (the study's metrics,
windows and block bootstrap), with the reader of scripts/supplementary_score.py:
frozen methods through the study's freeze guard, supplementary methods (S_)
only after check_record has found their files with the MD5s of their records.

Runs (runs_of):

  H_<split>    validation, test, confirmation, test_dense, confirmation_dense:
               the random-hour models (each configuration and seed), the
               fixed-hour models of the same configuration and seed
               (supplementary.fixed_name: round 1's predictions where round 1
               made them, round 2's runs of round 1's models elsewhere), the
               frozen models (on validation their configurations A2, B2, C1)
               and the forecast through the fitted curve. Pairs: B, C and C
               with turbine against A and A without turbine, every pairing
               of seeds, random hours; B and C against A and A without
               turbine, every pairing, fixed hours, and frozen B and C against
               frozen A; each random-hour model against the fixed-hour model of
               its configuration and seed (C with turbine against fixed-hour C
               and random-hour C); each seed against seed 0; frozen A against
               the fitted curve. Added: success_criterion of every criterion
               pair, pairings (per design and reference, the pairings that
               meet it and the 24 h MAE verdicts at 97.5%) and seeds (each
               group's farm-averaged errors per seed and their spread)
  F_<split>    confirmation, confirmation_dense: the issued and mixed models,
               the random-hour models of seed 0 of the same configurations,
               frozen A, B, C and the fitted curve; each against the fitted
               curve and each F model against its H model
  T_<pub|B2>_<split>
               validation, test, confirmation: the stored predictions and the
               four sampled methods of T; mean against median, the paper's
               settings against mean and median, median against the stored
               predictions; for B2 each against A (on validation A2). Where
               published WindFM was sampled on a subset of validation windows
               (its sampler check failed), its validation runs are scored on
               that subset

shortcut.json: for every frozen, fixed-hour and random-hour model, each
turbine's mean day-ahead correction of the forecast through the fitted
curve (supplementary.turbine_corrections) on each H set of windows, the
spread of the corrections per farm, and at Hill of Towie, on the primary test
and 2025 windows, the correlation of the turbines' corrections with their own
validation corrections and with those of the turbines owning their start
hours in the study's training index (supplementary.shortcut_correlations).

Writes scores_<run>.json and shortcut.json into the set's output directory,
nothing unless every run completes; refuses to run if any of them exists.

Usage (from the repository root):
    python scripts/supplementary_r2_score.py --set server2
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_score as sc  # noqa: E402
import study_score_once as so  # noqa: E402
import supplementary_score as s1  # noqa: E402
from src.data import study  # noqa: E402
from src.study import predictions  # noqa: E402
from src.study import supplementary as sp  # noqa: E402

H_SPLITS = ["validation", "test", "confirmation", "test_dense", "confirmation_dense"]
F_SPLITS = ["confirmation", "confirmation_dense"]
T_SPLITS = ["validation", "test", "confirmation"]
T_MODELS = ["pub", "B2"]
T_POINTS = ["median", "mean", "mae", "rmse"]
RANDOM = {"A": "A2", "A_nt": "A2_no_turbine", "B": "B2", "C": "C1", "C_t": "C1_turbine"}
FIXED = {"A": "A2", "A_nt": "A2_no_turbine", "B": "B2", "C": "C1"}
F_BASE = {"A": "A2", "C": "C1", "B": "B2"}
HORIZONS = ["24", "48", "72", "168"]
SHORTCUT_FARM = "hill_of_towie"
SHORTCUT_SPLITS = ["test", "confirmation"]


def frozen_of(split: str) -> dict:
    """The frozen model of each design on *split*: its chosen configuration on validation."""
    return {"A": "A2", "B": "B2", "C": "C1"} if split == "validation" else {"A": "A", "B": "B", "C": "C"}


def unique(pairs: list) -> list:
    return list(dict.fromkeys(pairs))


def h_run(s: sp.RunSet, split: str) -> dict:
    rand = {g: [f"{s.prefix}{c}_seed{k}" for k in s.seeds] for g, c in RANDOM.items()}
    fixed = {g: [sp.fixed_name(s, c, k, split) for k in s.seeds] for g, c in FIXED.items()}
    fz = frozen_of(split)
    n = len(s.seeds)
    criteria = {"random_hours": [(x, r) for g in ("B", "C", "C_t") for x in rand[g] for r in [*rand["A"], *rand["A_nt"]]],
                "fixed_hours": [(x, r) for g in ("B", "C") for x in fixed[g] for r in [*fixed["A"], *fixed["A_nt"]]]
                + [(fz["B"], fz["A"]), (fz["C"], fz["A"])]}
    same_seed = ([(rand[g][i], fixed[g][i]) for g in FIXED for i in range(n)]
                 + [(rand["C_t"][i], fixed["C"][i]) for i in range(n)] + [(rand["C_t"][i], rand["C"][i]) for i in range(n)])
    seeds = [(m, grp[0]) for grp in [*rand.values(), *fixed.values()] for m in grp[1:]]
    pairs = unique([*criteria["random_hours"], *criteria["fixed_hours"], *same_seed, *seeds, (fz["A"], "nwp_fitted")])
    methods = unique([*fz.values(), "nwp_fitted", *(m for g in rand.values() for m in g),
                      *(m for g in fixed.values() for m in g)])
    return {"experiment": "H", "split": split, "set": s.name, "random_hours": rand, "fixed_hours": fixed,
            "frozen": fz, "methods": methods, "pairs": pairs, "criteria": criteria, "same_seed": same_seed}


def f_run(s: sp.RunSet, split: str) -> dict:
    models = {f"{d}_{t}": f"{s.prefix}{c}_{t}" for d, c in F_BASE.items() for t in ("issued", "mixed")}
    h0 = {d: f"{s.prefix}{c}_seed{s.seeds[0]}" for d, c in F_BASE.items()}
    pairs = unique([*((m, "nwp_fitted") for m in [*models.values(), *h0.values(), "A"]),
                    *((m, h0[k.split("_")[0]]) for k, m in models.items())])
    methods = unique(["A", "B", "C", "nwp_fitted", *h0.values(), *models.values()])
    return {"experiment": "F", "split": split, "set": s.name, "models": models, "random_hours_seed0": h0,
            "methods": methods, "pairs": pairs}


def t_methods(s: sp.RunSet, model: str) -> dict:
    return {k: f"{s.prefix}T_{model}_{k}" for k in T_POINTS}


def t_run(s: sp.RunSet, model: str, split: str) -> dict:
    m = t_methods(s, model)
    stored = "published_windfm" if model == "pub" else frozen_of(split)["B"]
    pairs = [(m["mean"], m["median"]), (m["mae"], m["mean"]), (m["mae"], m["median"]), (m["rmse"], m["mean"]),
             (m["rmse"], m["median"]), (m["median"], stored)]
    methods = [stored, *m.values()]
    if model == "B2":
        a = frozen_of(split)["A"]
        pairs += [(x, a) for x in (stored, *m.values())]
        methods.append(a)
    return {"experiment": "T", "model": model, "split": split, "set": s.name, "sampled": m, "stored": stored,
            "methods": methods, "pairs": pairs}


def runs_of(s: sp.RunSet) -> dict:
    return {**{f"H_{split}": h_run(s, split) for split in H_SPLITS},
            **{f"F_{split}": f_run(s, split) for split in F_SPLITS},
            **{f"T_{model}_{split}": t_run(s, model, split) for model in T_MODELS for split in T_SPLITS}}


def out_path(s: sp.RunSet, name: str) -> Path:
    return s.output_dir / f"scores_{name}.json"


def shortcut_path(s: sp.RunSet) -> Path:
    return s.output_dir / "shortcut.json"


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def windows_of(run: dict):
    """The scored windows of *run*: the study's; the smoke run's handful; or,
    for published WindFM sampled on a subset of validation windows, that subset."""
    smoke = run["set"] in sp.SMOKE_SETS
    base = s1.smoke_windows if smoke else s1.STUDY_SCORED_WINDOWS
    if run["experiment"] == "T" and run["model"] == "pub" and run["split"] == "validation":
        record = json.loads(sp.record_path(run["sampled"]["median"]).read_text())
        if record["sampling"]["sampler"] == "released":
            w, _, _ = predictions.read(run["sampled"]["median"], "validation")
            keys = pd.MultiIndex.from_frame(w[predictions.KEYS])

            def subset(split, index=None):
                full = base(split, index)
                return full[pd.MultiIndex.from_frame(full[predictions.KEYS]).isin(keys)].reset_index(drop=True)
            return subset
    return base


def score(run: dict) -> dict:
    with sp.swapped(sc, "read", s1.read), sp.swapped(predictions, "scored_windows", windows_of(run)):
        return sc.score(run["split"], run["methods"], run["pairs"])


def frozen_as_scored(body: dict, split: str) -> dict:
    """Largest absolute difference of each frozen method's errors from the study's score file."""
    stored = json.loads((study.OUTPUT_DIR / f"scores_{split}.json").read_text())["errors_pct_rated"]
    out = {}
    for m in body["errors_pct_rated"]["mae"]["24"]:
        if m.startswith(sp.PREFIX) or m not in stored["mae"]["24"]:
            continue
        out[m] = max(abs(body["errors_pct_rated"][k][h][m][f] - stored[k][h][m][f])
                     for k in body["errors_pct_rated"] for h in body["errors_pct_rated"][k]
                     for f in body["errors_pct_rated"][k][h][m])
    return {"study_file": f"outputs/study/scores_{split}.json", "max_abs_diff_pct_rated": out}


def seeds(body: dict, run: dict) -> dict:
    """Each group's farm-averaged errors per seed, their range and spread (random and fixed hours)."""
    out = {}
    for kind in ("random_hours", "fixed_hours"):
        for g, members in run[kind].items():
            out.setdefault(kind, {})[g] = {}
            for metric, h in s1.SEED_METRICS:
                v = {m: s1.farm_average(body, m, metric, h) for m in members}
                out[kind][g][f"{metric}_{h}"] = {"by_model": v, "min": min(v.values()), "max": max(v.values()),
                                                 "spread": max(v.values()) - min(v.values())}
    return out


def pairings(body: dict, run: dict) -> dict:
    """Per hour scheme, design and reference: each pairing's success criterion and 24 h MAE verdict (97.5%)."""
    out = {}
    for kind, designs in (("random_hours", ("B", "C", "C_t")), ("fixed_hours", ("B", "C"))):
        g = run[kind]
        for d in designs:
            for ref in ("A", "A_nt"):
                pairs = [f"{x} vs {r}" for x in g[d] for r in g[ref]]
                met = {p: body["success_criterion"][p]["beats_gradient_boosting"] for p in pairs}
                mae = {p: body["skill"][p]["mae"]["24"]["farm_average"] for p in pairs}
                out.setdefault(kind, {}).setdefault(d, {})[ref] = {
                    "pairings": pairs, "criterion_met": met, "n_met": sum(met.values()),
                    "mae_24_verdict_975": {p: v["verdict_975"] for p, v in mae.items()},
                    "mae_24_skill": {p: v["skill"] for p, v in mae.items()}}
    return out


def score_run(run: dict) -> dict:
    body = score(run)
    if run["experiment"] == "H":
        body["success_criterion"] = {f"{x} vs {a}": so.success_criterion(body, x, a)
                                     for kind in run["criteria"].values() for x, a in kind}
        body["pairings"] = pairings(body, run)
        body["seeds"] = seeds(body, run)
    body["frozen_as_scored"] = None if run["set"] in sp.SMOKE_SETS else frozen_as_scored(body, run["split"])
    return body


# ---------------------------------------------------------------------------
# The shortcut
# ---------------------------------------------------------------------------

def identities(s: sp.RunSet) -> dict:
    """Each model of the shortcut diagnostic: key -> its method on each H split."""
    out = {f"frozen {d}": {split: frozen_of(split)[d] for split in H_SPLITS} for d in "ABC"}
    for k in s.seeds:
        for g, c in FIXED.items():
            out[f"fixed {g} seed{k}"] = {split: sp.fixed_name(s, c, k, split) for split in H_SPLITS}
        for g, c in RANDOM.items():
            out[f"random {g} seed{k}"] = {split: f"{s.prefix}{c}_seed{k}" for split in H_SPLITS}
    return out


def values_on(method: str, split: str, windows: pd.DataFrame) -> np.ndarray:
    with sp.swapped(sc, "read", s1.read):
        return sc.load([method], split, windows)[method][0]


def start_hours(windows: pd.DataFrame, farm: str) -> dict:
    """Each turbine's start hours on *windows* of *farm*, most frequent first."""
    w = windows[windows["farm"] == farm]
    return {t: g["origin"].dt.hour.value_counts().index.tolist() for t, g in w.groupby("turbine")}


def shortcut(s: sp.RunSet) -> dict:
    smoke = s.name in sp.SMOKE_SETS
    scored = s1.smoke_windows if smoke else s1.STUDY_SCORED_WINDOWS
    windows = {split: scored(split) for split in H_SPLITS}
    curves = {split: values_on("nwp_fitted", split, windows[split]) for split in H_SPLITS}
    owners = sp.start_hour_owners(SHORTCUT_FARM)
    hours = {split: start_hours(windows[split], SHORTCUT_FARM) for split in SHORTCUT_SPLITS}
    models = {}
    for key, methods in identities(s).items():
        corrections = {split: sp.turbine_corrections(windows[split], values_on(m, split, windows[split]), curves[split])
                       for split, m in methods.items()}
        entry = {"methods": methods,
                 "corrections_pct_rated": {split: {f: {t: float(v) for t, v in c.loc[f].items()}
                                                   for f in c.index.get_level_values(0).unique()}
                                           for split, c in corrections.items()},
                 "spread_pct_rated": {split: {f: float(c.loc[f].max() - c.loc[f].min())
                                              for f in c.index.get_level_values(0).unique()}
                                      for split, c in corrections.items()},
                 "correlations": {}}
        validation = corrections["validation"]
        for split in SHORTCUT_SPLITS:
            test = corrections[split]
            if SHORTCUT_FARM not in test.index.get_level_values(0) or SHORTCUT_FARM not in validation.index.get_level_values(0):
                entry["correlations"][split] = None
                continue
            first = pd.Series({t: h[0] for t, h in hours[split].items()})
            entry["correlations"][split] = sp.shortcut_correlations(test.loc[SHORTCUT_FARM], validation.loc[SHORTCUT_FARM],
                                                                    first, owners)
        models[key] = entry
        print(f"  shortcut: {key}", flush=True)
    return {"what": ("each turbine's mean correction of the forecast through the fitted curve over hours 1-24 "
                     "(median minus fitted-curve forecast, % of rated), per model and set of windows; at Hill of "
                     "Towie on the primary test and 2025 windows, the Pearson correlation over turbines of the test "
                     "correction with the turbine's own validation correction and with the validation correction "
                     "of the turbine that owns its test start hour in the study's training index"),
            "farm": SHORTCUT_FARM, "owners_of_start_hours": {str(h): t for h, t in sorted(owners.items())},
            "test_start_hours": {split: {t: h for t, h in v.items()} for split, v in hours.items()},
            "turbines_with_more_than_one_test_start_hour": {split: sorted(t for t, h in v.items() if len(h) > 1)
                                                            for split, v in hours.items()},
            "models": models}


def inputs_of(run: dict) -> list[Path]:
    return [study.WINDOWS_PATH, *(predictions.path(m, run["split"]) for m in run["methods"]),
            *(sp.record_path(m) for m in run["methods"] if m.startswith(sp.PREFIX))]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--set", required=True, choices=["server2", "smoke2"])
    s = sp.SETS[p.parse_args().set]
    runs = runs_of(s)
    present = [n for n in runs if out_path(s, n).exists()] + ([shortcut_path(s).name] if shortcut_path(s).exists() else [])
    if present:
        raise FileExistsError(f"already scored: {present}; round 2 is scored once")
    bodies = {}
    for name, run in runs.items():
        started = time.time()
        bodies[name] = score_run(run)
        print(f"{name}: {time.time() - started:.0f} s", flush=True)
    started = time.time()
    cut = shortcut(s)
    print(f"shortcut: {time.time() - started:.0f} s", flush=True)
    post_hoc = "docs/supplementary.md, Round 2: scored after the 2024 and 2025 windows were scored once"
    for name, body in bodies.items():
        payload = {**study.provenance("scripts/supplementary_r2_score.py", inputs_of(runs[name]), []), "run": name,
                   "set": s.name, "post_hoc": post_hoc, "plan": {k: v for k, v in runs[name].items()
                                                                if k not in ("methods", "pairs")}, **body}
        study.write_json(out_path(s, name), payload)
        print(f"saved {out_path(s, name).name}")
    h_inputs = sorted({p for name, run in runs.items() if run["experiment"] == "H" for p in inputs_of(run)})
    study.write_json(shortcut_path(s), {**study.provenance("scripts/supplementary_r2_score.py", h_inputs, []),
                                        "set": s.name, "post_hoc": post_hoc, **cut})
    print(f"saved {shortcut_path(s).name}")


if __name__ == "__main__":
    main()
