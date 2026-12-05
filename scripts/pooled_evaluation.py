#!/usr/bin/env python3
"""
Pool the stored evaluation results of every wind farm.

Reads the per-window error sums that evaluate.py, evaluate_app.py and
evaluate_nwp.py stored for Hill of Towie 2020, Kelmarsh 2024 and
Penmanshiel 2024 (no model is run; La Haute Borne has no scored window) and
writes, for sampling seeds 0 and 1:

  - MAE and RMSE as a share of rated power per farm and pooled, for WindFM on
    measured history, the app pipeline (clip only) and the naive baselines;
  - WindFM's skill against each baseline per farm (as stored) and pooled,
    with 95% intervals from a block bootstrap that resamples the 14-day
    blocks of each farm separately;
  - for each comparison, how many farms show beats / ties / loses;
  - the same for the issued weather forecast (Kelmarsh and Penmanshiel), on
    the windows that have one.

Errors are divided by each farm's rated power before pooling. Pooled figures
come in two weightings:
  - by window: every forecast hour of every farm counts once, so Hill of
    Towie (216 of 312 windows) dominates;
  - farm average: each farm's error counts once, whatever its number of
    windows; skill = 1 - mean error(WindFM) / mean error(reference).

Two checks change one thing at a time: seed 1 instead of seed 0, and (seed 0)
resampling the same 14-day blocks for Kelmarsh and Penmanshiel, which share
the calendar year. The script stops if a stored per-farm figure cannot be
recomputed from the per-window sums, or if the Hill of Towie tables it
reads differ from those published in docs/evaluation.md.

Usage (from the repository root):
    python scripts/pooled_evaluation.py --output outputs/evaluation/pooled/results_pooled.json
"""

import argparse
import json
import shlex
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import evaluate as ev  # noqa: E402
import evaluation_tables as et  # noqa: E402

OUT = "outputs/evaluation"
FILES = {
    0: {
        "hill_of_towie": {"measured": f"{OUT}/baselines_hot2020/results_windfm.json",
                          "app": f"{OUT}/app_pipeline_hot2020/results_app_pipeline.json"},
        "kelmarsh": {"measured": f"{OUT}/kelmarsh_2024/results_windfm.json",
                     "app": f"{OUT}/kelmarsh_2024/app_pipeline/results_app_pipeline.json",
                     "nwp": f"{OUT}/kelmarsh_2024/nwp_baseline/results_nwp.json"},
        "penmanshiel": {"measured": f"{OUT}/penmanshiel_2024/results_windfm.json",
                        "app": f"{OUT}/penmanshiel_2024/app_pipeline/results_app_pipeline.json",
                        "nwp": f"{OUT}/penmanshiel_2024/nwp_baseline/results_nwp.json"},
    },
    1: {
        "hill_of_towie": {"measured": f"{OUT}/seed_check/measured_seed1/results_windfm.json",
                          "app": f"{OUT}/seed_check/app_seed1/results_app_pipeline.json"},
        "kelmarsh": {"measured": f"{OUT}/kelmarsh_2024/seed1/results_windfm.json",
                     "app": f"{OUT}/kelmarsh_2024/app_pipeline/seed1/results_app_pipeline.json",
                     "nwp": f"{OUT}/kelmarsh_2024/nwp_baseline/seed1/results_nwp.json"},
        "penmanshiel": {"measured": f"{OUT}/penmanshiel_2024/seed1/results_windfm.json",
                        "app": f"{OUT}/penmanshiel_2024/app_pipeline/seed1/results_app_pipeline.json",
                        "nwp": f"{OUT}/penmanshiel_2024/nwp_baseline/seed1/results_nwp.json"},
    },
}
COVERAGE = f"{OUT}/farm_data/coverage.json"
NOT_SCORED = {"la_haute_borne": "La Haute Borne"}
JOINT_STRATA = [["hill_of_towie"], ["kelmarsh", "penmanshiel"]]

METHODS = {  # key in the per-window records -> name in the tables
    "windfm": "WindFM, measured history",
    "windfm_app_clip": "App, no forecast-hour weather",
    "persistence": "persistence",
    "climatology": "climatology",
    "climatology_median": "climatology (median)",
    "blend": "blend",
    "nwp_library": "NWP forecast → library curve",
    "nwp_empirical": "NWP forecast → empirical curve",
}
POINT_METHODS = ["windfm", "windfm_app_clip", *ev.BASELINES]
NWP = ["nwp_library", "nwp_empirical"]
# (reference, metric); the CRPS reference "climatology" is the climatological distribution
COMPARISONS = [(b, m) for b in ev.BASELINES for m in ("mae", "rmse")] + [("climatology", "crps")]
NWP_COMPARISONS = [(n, m) for n in NWP for m in ("mae", "rmse", "crps")]
KIND = {"mae": ("abs_err_sum", False), "rmse": ("sq_err_sum", True), "crps": ("crps_sum", False)}
TOLERANCE = 1e-9


def load(seed: int) -> dict:
    """Per-window records of every scored farm, checked against the stored per-farm results."""
    farms = {}
    for farm, paths in FILES[seed].items():
        measured = json.loads((PROJECT_ROOT / paths["measured"]).read_text())
        app = json.loads((PROJECT_ROOT / paths["app"]).read_text())
        if measured["seed"] != seed or app["settings"]["seed"] != seed:
            raise ValueError(f"{farm}: files are not for sampling seed {seed}")
        windows = {(w["turbine"], w["origin"]): w for w in measured["windows"][farm]}
        app_windows = {(w["turbine"], w["origin"]): w for w in app["windows"]}
        if app_windows.keys() != windows.keys():
            raise ValueError(f"{paths['app']} was computed on other windows than {paths['measured']}")
        horizons = [str(h) for h in measured["pred_horizons"]]
        for key, w in windows.items():
            for h in horizons:
                for kind in ("abs_err_sum", "sq_err_sum", "crps_sum"):
                    w[h][kind]["windfm_app_clip"] = app_windows[key][h][kind]["windfm_app_clip"]
        protocol = measured["protocol"][farm]
        entry = {
            "name": ev.DATASET_REGISTRY[farm]["name"],
            "test_year": int(protocol["t0"][:4]),
            "reference_period": protocol["reference"]["period"],
            "rated_mw": protocol["rated_mw"],
            "t0": protocol["t0"],
            "files": dict(paths),
            "windows": list(windows.values()),
            "results": measured["results"][farm],
            "app_results": app["results"],
        }
        if "nwp" in paths:
            nwp = json.loads((PROJECT_ROOT / paths["nwp"]).read_text())
            if nwp["measured_results"]["path"] != paths["measured"]:
                raise ValueError(f"{paths['nwp']} pairs with {nwp['measured_results']['path']}")
            for w in nwp["windows"]:
                same = windows[(w["turbine"], w["origin"])]
                for h in horizons:
                    for kind in ("abs_err_sum", "sq_err_sum", "crps_sum"):
                        if abs(w[h][kind]["windfm"] - same[h][kind]["windfm"]) > TOLERANCE:
                            raise ValueError(f"{paths['nwp']}: WindFM's errors differ from {paths['measured']}")
            entry["nwp_windows"], entry["nwp_results"] = nwp["windows"], nwp["results"]
        farms[farm] = entry
    check_stored(farms, seed)
    return farms


def farm_arrays(windows: list[dict], h: str, kind: str, methods: list[str]) -> tuple[np.ndarray, ...]:
    """Per-window error sums of *kind* at horizon *h* (one column per method,
    in MW or MW^2 for squared errors), with each window's bootstrap block and
    turbine."""
    sums = np.array([[w[h][kind][m] for m in methods] for w in windows])
    blocks = np.array([w["block"] for w in windows])
    turbines = np.array([w["turbine"] for w in windows])
    return sums, blocks, turbines


def check_stored(farms: dict, seed: int) -> None:
    """Every per-farm figure used here must follow from the per-window sums."""
    def close(a, b, what):
        if abs(a - b) > TOLERANCE:
            raise ValueError(f"{what}: recomputed {a}, stored {b}")

    for farm, f in farms.items():
        for h, r in f["results"].items():
            n = len(f["windows"]) * int(h)
            stored = {"windfm": r, "windfm_app_clip": f["app_results"][h]["methods"]["windfm_app_clip"],
                      **r["baselines"]}
            for m in POINT_METHODS:
                for metric in ("mae", "rmse"):
                    kind, root = KIND[metric]
                    s = farm_arrays(f["windows"], h, kind, [m])[0].sum() / n
                    close(np.sqrt(s) if root else s, stored[m][metric], f"{farm} seed {seed} {h} h {m} {metric}")
            for ref, metric in COMPARISONS:
                check_skill(f["windows"], h, ref, metric, r["skill"][ref][metric], seed, f"{farm} {h} h")
            if "nwp_windows" in f:
                for ref, metric in NWP_COMPARISONS:
                    check_skill(f["nwp_windows"], h, ref, metric, f["nwp_results"][h]["skill"]["windfm"][ref][metric],
                                seed, f"{farm} {h} h")
    if seed == 0:
        hot = farms["hill_of_towie"]
        app = [hot["app_results"][h]["methods"]["windfm_app_clip"] for h in hot["app_results"]]
        published = [*et.tables(hot["results"], hot["rated_mw"]),
                     "| **App, no forecast-hour weather** | "
                     + " | ".join(f"**{a['mae']:.3f} ({a['mae_pct_rated']:.1f}%)**" for a in app) + " |"]
        doc = (PROJECT_ROOT / "docs" / "evaluation.md").read_text()
        for text in published:
            if text not in doc:
                raise ValueError(f"Hill of Towie figures read from {hot['files']} differ from "
                                 f"those published in docs/evaluation.md:\n{text}")


def check_skill(windows, h, ref, metric, stored, seed, what) -> None:
    """Raise if WindFM's skill against *ref*, recomputed from the per-window
    sums, differs from the *stored* skill, interval or verdict."""
    kind, root = KIND[metric]
    sums, blocks, turbines = farm_arrays(windows, h, kind, ["windfm", ref])
    s = ev.summarize_skill(sums[:, 0], sums[:, 1], blocks, turbines, root=root, seed=seed)
    diff = max(abs(s["skill"] - stored["skill"]), *(abs(a - b) for a, b in zip(s["ci95"], stored["ci95"])))
    if diff > TOLERANCE or s["verdict"] != stored["verdict"]:
        raise ValueError(f"{what} WindFM vs {ref} {metric}: recomputed skill differs from the stored one by {diff}")


# ---------------------------------------------------------------------------
# Pooling
# ---------------------------------------------------------------------------

def normalised(windows, h, metric, methods, rated_mw) -> np.ndarray:
    """Per-window error sums in units of rated power, then a column of ones (window count)."""
    kind, root = KIND[metric]
    sums = farm_arrays(windows, h, kind, methods)[0] / rated_mw ** (2 if root else 1)
    return np.column_stack([sums, np.ones(len(windows))])


def pooled_errors(farm_sums: np.ndarray, h: int, root: bool) -> tuple[np.ndarray, np.ndarray]:
    """Errors (share of rated power) by window and farm average.

    farm_sums: (..., n_farms, k + 1), column sums of normalised() per farm.
    Returns two arrays of shape (..., k).
    """
    f = np.sqrt if root else (lambda x: x)
    err, n_hours = farm_sums[..., :-1], farm_sums[..., -1:] * h
    return f(err.sum(axis=-2) / n_hours.sum(axis=-2)), f(err / n_hours).mean(axis=-2)


def resampled_sums(sums: dict, blocks: dict, strata: list[list[str]], seed: int) -> np.ndarray:
    """Block-bootstrap resamples of each farm's column sums.

    Within a stratum (a list of farms) whole blocks are drawn with replacement,
    as many as the stratum has blocks; farms in the same stratum get the same
    blocks. Farms of a stratum that are not in *sums* are ignored. Returns
    (N_BOOTSTRAP, n_farms, k) in the order of *sums*.
    """
    rng = np.random.default_rng(seed)
    out = {}
    for stratum in ([f for f in s if f in sums] for s in strata):
        if not stratum:
            continue
        labels = np.unique(np.concatenate([blocks[f] for f in stratum]))
        draws = rng.integers(0, len(labels), size=(ev.N_BOOTSTRAP, len(labels)))
        for f in stratum:
            block_sums = np.zeros((len(labels), sums[f].shape[1]))
            np.add.at(block_sums, np.searchsorted(labels, blocks[f]), sums[f])
            out[f] = block_sums[draws].sum(axis=1)
    return np.stack([out[f] for f in sums], axis=1)


def verdict(lo: float, hi: float) -> str:
    """"beats" if the whole 95% skill interval is above 0, "loses" if below, else "tie"."""
    return "beats" if lo > 0 else ("loses" if hi < 0 else "tie")


def pooled_skill(farms: dict, windows_key: str, h: str, ref: str, metric: str, strata, seed: int) -> dict:
    """WindFM's skill against *ref*, pooled by window and as a farm average, with 95% intervals."""
    sums = {f: normalised(d[windows_key], h, metric, ["windfm", ref], d["rated_mw"]) for f, d in farms.items()}
    blocks = {f: np.array([w["block"] for w in d[windows_key]]) for f, d in farms.items()}
    root = KIND[metric][1]
    point = pooled_errors(np.stack([s.sum(axis=0) for s in sums.values()]), int(h), root)
    boot = pooled_errors(resampled_sums(sums, blocks, strata, seed), int(h), root)
    out = {}
    for name, p, b in zip(("by_window", "farm_average"), point, boot):
        lo, hi = np.percentile(1 - b[:, 0] / b[:, 1], [2.5, 97.5])
        out[name] = {"skill": float(1 - p[0] / p[1]), "ci95": [float(lo), float(hi)], "verdict": verdict(lo, hi)}
    return out


def error_table(farms: dict, windows_key: str, methods: list[str], horizons: list[str]) -> dict:
    """MAE and RMSE in % of rated power per farm, by window and as a farm average."""
    out = {}
    for metric in ("mae", "rmse"):
        out[metric] = {}
        for h in horizons:
            farm_sums = np.stack([normalised(d[windows_key], h, metric, methods, d["rated_mw"]).sum(axis=0)
                                  for d in farms.values()])
            by_window, farm_average = pooled_errors(farm_sums, int(h), KIND[metric][1])
            per_farm = pooled_errors(farm_sums[:, None, :], int(h), KIND[metric][1])[0]
            out[metric][h] = {
                m: {**{f: 100 * float(per_farm[i, j]) for i, f in enumerate(farms)},
                    "by_window": 100 * float(by_window[j]), "farm_average": 100 * float(farm_average[j])}
                for j, m in enumerate(methods)
            }
    return out


def tally(farms: dict, stored_skill, ref: str, metric: str, absent: tuple[str, list[str]]) -> dict:
    """The stored per-farm verdicts and a one-line count over all four farms.

    *absent* is (reason, farm names) for the farms without this comparison.
    """
    verdicts = {f: stored_skill(d)[ref][metric]["verdict"] for f, d in farms.items()}
    groups = {v: [farms[f]["name"] for f, x in verdicts.items() if x == v] for v in ("beats", "tie", "loses")}
    reason, names = absent
    listed = {v: f" ({', '.join(g)})" if g else "" for v, g in groups.items()}
    statement = (f"beats at {len(groups['beats'])} of {len(farms) + len(names)} farms{listed['beats']}, "
                 f"ties at {len(groups['tie'])}{listed['tie']}, loses at {len(groups['loses'])}{listed['loses']}; "
                 f"{reason} at {len(names)} ({', '.join(names)})")
    return {"per_farm": verdicts, "beats": len(groups["beats"]), "ties": len(groups["tie"]),
            "loses": len(groups["loses"]), reason.replace(" ", "_"): names, "statement": statement}


def analyse(farms: dict, seed: int, strata: list[list[str]]) -> dict:
    """Errors and pooled skills of one seed's farms; *strata* as in resampled_sums()."""
    horizons = list(next(iter(farms.values()))["results"])
    nwp_farms = {f: d for f, d in farms.items() if "nwp_windows" in d}
    not_scored = ("not scored", list(NOT_SCORED.values()))
    without_nwp = ("no issued forecast",
                   [d["name"] for f, d in farms.items() if f not in nwp_farms] + list(NOT_SCORED.values()))
    all_windows = {"errors_pct_rated": error_table(farms, "windows", POINT_METHODS, horizons), "skill": {}}
    issued = {"errors_pct_rated": error_table(nwp_farms, "nwp_windows", list(METHODS), horizons), "skill": {}}
    for h in horizons:
        for target, group, key, comparisons, stored, absent in (
            (all_windows, farms, "windows", COMPARISONS, lambda d: d["results"][h]["skill"], not_scored),
            (issued, nwp_farms, "nwp_windows", NWP_COMPARISONS,
             lambda d: d["nwp_results"][h]["skill"]["windfm"], without_nwp),
        ):
            for ref, metric in comparisons:
                target["skill"].setdefault(ref, {}).setdefault(metric, {})[h] = {
                    **pooled_skill(group, key, h, ref, metric, strata, seed),
                    "farms": tally(group, stored, ref, metric, absent),
                }
    return {
        "n_windows": {**{f: len(d["windows"]) for f, d in farms.items()},
                      "total": sum(len(d["windows"]) for d in farms.values())},
        "n_windows_with_issued_forecast": {**{f: len(d["nwp_windows"]) for f, d in nwp_farms.items()},
                                           "total": sum(len(d["nwp_windows"]) for d in nwp_farms.values())},
        "all_windows": all_windows,
        "issued_forecast": issued,
    }


def changed_verdicts(a: dict, b: dict) -> list[dict]:
    """Pooled verdicts that differ between two analyse() results."""
    out = []
    for table in ("all_windows", "issued_forecast"):
        for ref, by_metric in a[table]["skill"].items():
            for metric, by_h in by_metric.items():
                for h, x in by_h.items():
                    y = b[table]["skill"][ref][metric][h]
                    for w in ("by_window", "farm_average"):
                        if x[w]["verdict"] != y[w]["verdict"]:
                            out.append({"table": table, "reference": ref, "metric": metric, "horizon": h,
                                        "weighting": w, "first": x[w], "second": y[w]})
    return out


# ---------------------------------------------------------------------------
# Tables for docs/evaluation.md
# ---------------------------------------------------------------------------

REFERENCE_NAMES = {**METHODS, "climatology_crps": "climatological distribution"}


def markdown_tables(result: dict) -> list[str]:
    """Errors and pooled skill, all windows and issued-forecast windows, as in docs/evaluation.md."""
    farms = result["farms"]
    seed0 = result["seeds"]["0"]
    tables = []
    for table, methods in (("all_windows", POINT_METHODS),
                           ("issued_forecast", ["windfm", "windfm_app_clip", "persistence", "blend", *NWP])):
        part = seed0[table]
        n = seed0["n_windows" if table == "all_windows" else "n_windows_with_issued_forecast"]
        names = [f for f in n if f != "total"]
        head = ("| Horizon | Method | "
                + " | ".join(f"{farms[f]['name']} {farms[f]['test_year']} ({n[f]})" for f in names)
                + f" | Pooled by window ({n['total']}) | Farm average |")
        rows = [head, "|---|---" + "|---" * (len(names) + 2) + "|"]
        for h, by_method in part["errors_pct_rated"]["mae"].items():
            for m in methods:
                e = by_method[m]
                rows.append(f"| {h} h | {METHODS[m]} | "
                            + " | ".join(f"{e[k]:.1f}%" for k in [*names, "by_window", "farm_average"]) + " |")
        tables.append("\n".join(rows))
        rows = ["| Reference | Metric | Horizon | Farms: beats / ties / loses | Pooled by window [95% CI] "
                "| Verdict | Farm average [95% CI] | Verdict |",
                "|---|---|---|---|---|---|---|---|"]
        for ref, by_metric in part["skill"].items():
            for metric, by_h in by_metric.items():
                name = REFERENCE_NAMES["climatology_crps" if (ref, metric) == ("climatology", "crps") else ref]
                for h, s in by_h.items():
                    t = s["farms"]
                    rows.append(f"| {name} | {metric.upper()} | {h} h | {t['beats']} / {t['ties']} / {t['loses']} "
                                f"| {et.skill_cell(s['by_window'])} | {s['by_window']['verdict']} "
                                f"| {et.skill_cell(s['farm_average'])} | {s['farm_average']['verdict']} |")
        tables.append("\n".join(rows))
    return tables


README_ROWS = [("all_windows", "persistence", "mae"), ("all_windows", "climatology", "mae"),
               ("all_windows", "blend", "mae"), ("all_windows", "blend", "rmse"),
               ("issued_forecast", "nwp_library", "mae")]


def readme_table(result: dict) -> str:
    """The short pooled table of README.md: day-ahead and 7-day skill of the main comparisons."""
    rows = ["| WindFM on measured history vs | Metric | Horizon | Farms: beats / ties / loses "
            "| Pooled by window | Farm average |",
            "|---|---|---|---|---|---|"]
    for table, ref, metric in README_ROWS:
        for h in ("24", "168"):
            s = result["seeds"]["0"][table]["skill"][ref][metric][h]
            t = s["farms"]
            rows.append(f"| {METHODS[ref]} | {metric.upper()} | {h} h | {t['beats']} / {t['ties']} / {t['loses']} | "
                        + " | ".join(f"{et.signed(s[w]['skill'])} {s[w]['verdict']}"
                                     for w in ("by_window", "farm_average")) + " |")
    return "\n".join(rows)


def pooled() -> dict:
    """The content of the output file without its command."""
    coverage = json.loads((PROJECT_ROOT / COVERAGE).read_text())["farms"]
    by_seed = {seed: load(seed) for seed in FILES}
    for stratum in JOINT_STRATA:
        if len({by_seed[0][f]["t0"] for f in stratum}) != 1:
            raise ValueError(f"{stratum} do not share the block grid (different t0)")
    seeds = {str(seed): analyse(farms, seed, [[f] for f in farms]) for seed, farms in by_seed.items()}
    joint = analyse(by_seed[0], 0, JOINT_STRATA)
    return {
        "what": (
            "Errors in % of each farm's rated power. by_window: all forecast hours of all farms pooled; "
            "farm_average: mean of the farms' errors, skill = 1 - mean error(WindFM) / mean error(reference). "
            "RMSE skill compares root mean squared errors; the CRPS reference 'climatology' is the "
            "climatological distribution, and the issued forecast's CRPS is its absolute error. 95% intervals: "
            f"{ev.N_BOOTSTRAP} resamples of the 14-day blocks of origins, drawn separately for each farm "
            "(bootstrap seed = sampling seed). farms: the stored per-farm verdicts (14-day blocks). "
            "all_windows: every window of the measured-history runs; issued_forecast: the windows with an "
            "issued ECMWF IFS HRES run (Kelmarsh and Penmanshiel only)."
        ),
        "farms": {
            **{f: {k: d[k] for k in ("name", "test_year", "reference_period", "rated_mw", "files")}
               | {"n_blocks": len({w["block"] for w in d["windows"]}),
                  "n_turbines": len({w["turbine"] for w in d["windows"]}),
                  "seed1_files": by_seed[1][f]["files"]}
               for f, d in by_seed[0].items()},
            **{f: {"name": name, "scored": False, "test_year": int(coverage[f]["test"]["year"]),
                   "n_windows": coverage[f]["test_windows"]["n_windows"],
                   "n_grid_origins": coverage[f]["test_windows"]["n_grid_origins"], "source": COVERAGE,
                   "reason": ("no grid origin has 408 consecutive hours (the published files leave out the calm "
                              "hours), and the files have no wind direction or temperature")}
               for f, name in NOT_SCORED.items()},
        },
        "seeds": seeds,
        "seed_check": {"what": "pooled verdicts that differ between seed 0 (first) and seed 1 (second)",
                       "changed": changed_verdicts(seeds["0"], seeds["1"])},
        "joint_blocks_check": {
            "what": ("seed 0 with Kelmarsh and Penmanshiel resampled by the same 14-day blocks of 2024 "
                     "(strata " + ", ".join("+".join(s) for s in JOINT_STRATA) + "): pooled verdicts that "
                     "differ from the independent resampling (first) when the blocks are shared (second)"),
            "changed": changed_verdicts(seeds["0"], joint),
            "skill": {t: joint[t]["skill"] for t in ("all_windows", "issued_forecast")},
        },
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--output", required=True)
    args = p.parse_args()

    payload = {"command": shlex.join(["python", "scripts/pooled_evaluation.py", *sys.argv[1:]]), **pooled()}
    out_path = PROJECT_ROOT / args.output
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"Saved {args.output}\n")
    print("\n\n".join([*markdown_tables(payload), readme_table(payload)]))


if __name__ == "__main__":
    main()
