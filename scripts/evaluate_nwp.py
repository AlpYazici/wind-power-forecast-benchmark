#!/usr/bin/env python3
"""
Score a physical weather-forecast baseline on the windows of an evaluate.py run.

The standard reference for day-ahead wind power is a numerical weather
prediction (NWP) of hub-height wind put through the turbine's power curve.
This script builds it from forecasts as they were issued and scores it, on the
same windows and horizons, against WindFM on measured history (an evaluate.py
result file) and, if given, the app pipeline (an evaluate_app.py result file).
No model is run: the per-window error sums of WindFM, the app and the naive
baselines are read from those files.

Forecast. For a window whose first forecast hour is O, the newest ECMWF IFS
HRES run (Open-Meteo Single Runs API, models=ecmwf_ifs) that was initialised
at least PUBLICATION_DELAY_HOURS before O and has wind for all FORECAST_HOURS
hours from O. Runs are tried every 6 h back from there until one is archived
and covers the window. Windows without such a run are left out of every
comparison here; no hour is taken from a run issued later or from analysed
weather.

Hub height. weather._hourly_to_windfm, as in the app: a power law through the
10 m and 80 m wind, evaluated at each turbine's hub height (hub_heights_m in
evaluate.py's DATASET_REGISTRY).

Power curves.
  library    the turbine model's curve in data/turbine_specs.json, the one the
             app uses (src/data/turbine_db.py).
  empirical  the method of bins of scripts/fit_power_curve.py (0.5 m/s bins of
             at least 30 records, curve ends before the first sparser bin, last
             point held to cut-out, records below 0.75 m/s left out) applied to
             the reference year's hourly SCADA: nacelle wind speed against
             power, all turbines and hours, stops and curtailment included like
             the evaluation target.

Methods (point forecasts for hours 1..h after the origin):
  nwp_library, nwp_empirical
                      the issued forecast through each curve
  archive_library, archive_empirical
                      the Open-Meteo archive (analysis) wind of the forecast
                      hours through each curve. NOT FORECASTS: they use
                      analysed weather of the forecast hours. Through a fixed
                      curve they are not a strict upper bound either (see
                      wind_vs_nacelle in the output).
  windfm, persistence, climatology, climatology_median, blend
                      from the evaluate.py file
  windfm_app_clip     from the evaluate_app.py file (clipping only)

Usage (from the repository root; the archive weather is the cached file of
evaluate_app.py, the runs are cached in the same folder):
    python scripts/evaluate_nwp.py --dataset kelmarsh \\
        --measured_results outputs/evaluation/kelmarsh_2024/results_windfm.json \\
        --app_results outputs/evaluation/kelmarsh_2024/app_pipeline/results_app_pipeline.json \\
        --output_dir outputs/evaluation/kelmarsh_2024/nwp_baseline
"""

import argparse
import hashlib
import json
import platform
import shlex
import sys
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import evaluate as ev  # noqa: E402
import evaluate_app as ea  # noqa: E402
import evaluation_tables as et  # noqa: E402
import fit_power_curve as fpc  # noqa: E402
from src.api import weather  # noqa: E402
from src.data.turbine_db import get_turbine  # noqa: E402
from src.evaluation.baselines import reference_statistics  # noqa: E402
from src.pipeline.predictor import FORECAST_HOURS  # noqa: E402
from src.pipeline.synthetic_power import generate_synthetic_power  # noqa: E402

SINGLE_RUNS_URL = "https://single-runs-api.open-meteo.com/v1/forecast"
NWP_MODEL = "ecmwf_ifs"
# A run counts as issued this long after its initialisation time. ECMWF
# disseminates a whole HRES run within about 6.5 h; with forecast origins at
# 00 UTC any value from 7 to 12 h selects the same runs.
PUBLICATION_DELAY_HOURS = 7
RUN_HOURS = 240  # requested length of each run (forecast_days=10)
REQUEST_PAUSE_SECONDS = 1.0
NWP = ["nwp_library", "nwp_empirical"]
# Skill of each model against each reference; for CRPS the point forecasts
# count as a single value, whose CRPS is the absolute error.
SKILL_REFS = {
    "windfm": NWP,
    "windfm_app_clip": NWP,
    "nwp_library": ["persistence", "blend"],
    "nwp_empirical": ["persistence", "blend"],
}
CRPS_SKILL_REFS = {"windfm": NWP, "windfm_app_clip": NWP}
BASELINES = ["persistence", "climatology", "climatology_median", "blend"]


# ---------------------------------------------------------------------------
# Issued forecasts
# ---------------------------------------------------------------------------

def run_path(lat: float, lon: float, init: pd.Timestamp, cache_dir: Path) -> Path:
    """Cache file of one run."""
    return Path(cache_dir) / f"single_run_{NWP_MODEL}_{lat}_{lon}_{init:%Y-%m-%dT%H%M}.json"


def fetch_run(lat: float, lon: float, init: pd.Timestamp, cache_dir: Path) -> dict:
    """One ECMWF IFS HRES run at (lat, lon) from the Single Runs API with the
    app's hourly variables, cached as JSON in *cache_dir*.

    A run the archive does not hold is cached as Open-Meteo's error answer.
    Any other failure, the rate limit (HTTP 429) included, raises without
    caching, so a later call asks again.
    """
    path = run_path(lat, lon, init, cache_dir)
    if not path.exists():
        time.sleep(REQUEST_PAUSE_SECONDS)
        r = requests.get(SINGLE_RUNS_URL, timeout=60, params={
            "latitude": lat, "longitude": lon, "run": f"{init:%Y-%m-%dT%H:%M}",
            "hourly": ",".join(weather.HOURLY_VARIABLES), "models": NWP_MODEL,
            "wind_speed_unit": "ms", "timezone": "UTC", "forecast_days": RUN_HOURS // 24,
        })
        if r.status_code == 429:
            raise RuntimeError("Open-Meteo rate limit reached (HTTP 429); stopped, cached runs are kept")
        data = r.json()
        not_archived = r.status_code == 400 and "not available" in str(data.get("reason"))
        if r.status_code != 200 and not not_archived:
            raise RuntimeError(f"Open-Meteo answered HTTP {r.status_code}: {data.get('reason')}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
    return json.loads(path.read_text())


def issued_forecast(origin: pd.Timestamp, hub_height: float, get_run) -> tuple[pd.Timestamp, np.ndarray] | None:
    """Hub-height wind for the FORECAST_HOURS hours from *origin* from the newest
    run initialised at least PUBLICATION_DELAY_HOURS before *origin* that covers
    all of them, as (initialisation time, wind in m/s); None if no archived run
    does. *get_run(init)* returns the run's Open-Meteo answer."""
    hours = pd.date_range(origin, periods=FORECAST_HOURS, freq="h")
    init = (origin - pd.Timedelta(hours=PUBLICATION_DELAY_HOURS)).floor("6h")
    while init + pd.Timedelta(hours=RUN_HOURS - 1) >= hours[-1]:
        run = get_run(init)
        if not run.get("error"):
            wind = weather._hourly_to_windfm(run, hub_height).set_index("time")["wind_speed"].reindex(hours)
            if wind.notna().all():
                return init, wind.to_numpy()
        init -= pd.Timedelta(hours=6)
    return None


# ---------------------------------------------------------------------------
# Power curves
# ---------------------------------------------------------------------------

def empirical_curve(ref_df: pd.DataFrame, cut_out: float) -> tuple[list[dict], Callable]:
    """Method-of-bins curve of hourly nacelle wind speed against power (MW) in
    *ref_df*. Returns (the bins, the curve as a function of wind speed in MW)."""
    rec = pd.DataFrame({
        "ws": ref_df["wind_speed"].to_numpy(dtype=np.float64),
        "power_kw": 1000.0 * ref_df["power"].to_numpy(dtype=np.float64),
    })
    bins = fpc.bin_curve(rec[rec["ws"] >= fpc.MIN_WS])
    curve_kw = fpc.interp_curve(*fpc.app_curve(bins), cut_out)
    return bins, lambda v: curve_kw(np.asarray(v, dtype=np.float64)) / 1000.0


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def score(
    df: pd.DataFrame,
    ref_df: pd.DataFrame,
    measured: dict,
    app_windows: list[dict] | None,
    nwp_wind: dict,
    archive_wind: dict,
    curves: dict,
    rated_mw: float,
    seed: int,
) -> tuple[dict, list[dict]]:
    """Score every method on the windows of *measured* that have an issued forecast.

    *measured* holds ``windows``, ``pred_horizons`` and ``lookback`` of an
    evaluate.py run for this dataset; *app_windows* the windows of an
    evaluate_app.py run on the same windows, or None. *nwp_wind* and
    *archive_wind* map (turbine, origin) to the hub-height wind of the
    forecast hours (issued forecast; archive); *curves* maps a curve name to a
    function from wind speed to MW. The naive baselines are recomputed from
    *df* and *ref_df* and must equal the stored ones.

    Returns (results by horizon, one record per scored window).
    """
    horizons = [str(h) for h in measured["pred_horizons"]]
    lookback = measured["lookback"]
    ref_stats = reference_statistics(ref_df, FORECAST_HOURS)
    power = {t: g.set_index("time")["power"] for t, g in df.groupby("TurbID")}
    app = None if app_windows is None else {(w["turbine"], w["origin"]): w for w in app_windows}
    if app is not None and sorted(app) != sorted((w["turbine"], w["origin"]) for w in measured["windows"]):
        raise ValueError("--app_results was computed on different windows")

    records, max_diff = [], 0.0
    for w in measured["windows"]:
        key = (w["turbine"], w["origin"])
        if key not in nwp_wind:
            continue
        origin = pd.Timestamp(w["origin"])
        p = power[w["turbine"]]
        y = p.reindex(pd.date_range(origin, periods=FORECAST_HOURS, freq="h")).to_numpy(dtype=np.float64)
        ctx = p.reindex(pd.date_range(origin - pd.Timedelta(hours=lookback), periods=lookback, freq="h"))
        points = ev.baseline_points(ctx.to_numpy(dtype=np.float64), ref_stats[w["turbine"]], FORECAST_HOURS)
        for name, f in curves.items():
            points[f"nwp_{name}"] = f(nwp_wind[key])
            points[f"archive_{name}"] = f(archive_wind[key])

        record = {"turbine": w["turbine"], "origin": w["origin"], "block": w["block"]}
        for h in horizons:
            err = {m: y[: int(h)] - pt[: int(h)] for m, pt in points.items()}
            abs_sum = {m: float(np.abs(e).sum()) for m, e in err.items()}
            sq_sum = {m: float((e ** 2).sum()) for m, e in err.items()}
            for m in BASELINES:
                max_diff = max(max_diff, abs(abs_sum[m] - w[h]["abs_err_sum"][m]),
                               abs(sq_sum[m] - w[h]["sq_err_sum"][m]))
            stored = {"windfm": w, "windfm_app_clip": None if app is None else app[key]}
            crps_sum = {"climatology": w[h]["crps_sum"]["climatology"]}
            for m, src in stored.items():
                if src is not None:
                    abs_sum[m] = src[h]["abs_err_sum"][m]
                    sq_sum[m] = src[h]["sq_err_sum"][m]
                    crps_sum[m] = src[h]["crps_sum"][m]
            crps_sum.update({m: abs_sum[m] for m in points if m.startswith(("nwp_", "archive_"))})
            record[h] = {"abs_err_sum": abs_sum, "sq_err_sum": sq_sum, "crps_sum": crps_sum}
        records.append(record)

    if not records:
        raise ValueError("No window has an issued forecast")
    if max_diff > 1e-9:
        raise ValueError(f"Recomputed baseline errors differ from --measured_results by {max_diff}")

    blocks = np.array([r["block"] for r in records])
    turbines = np.array([r["turbine"] for r in records])
    results = {}
    for h in horizons:
        n = len(records) * int(h)

        def sums(kind: str, m: str) -> np.ndarray:
            return np.array([r[h][kind][m] for r in records])

        methods = {}
        for m in records[0][h]["abs_err_sum"]:
            mae, rmse = sums("abs_err_sum", m).sum() / n, np.sqrt(sums("sq_err_sum", m).sum() / n)
            methods[m] = {"mae": float(mae), "rmse": float(rmse),
                          "mae_pct_rated": float(100.0 * mae / rated_mw),
                          "rmse_pct_rated": float(100.0 * rmse / rated_mw)}
        for m in records[0][h]["crps_sum"]:
            methods[m]["crps"] = float(sums("crps_sum", m).sum() / n)

        skill = {}
        for model, refs in SKILL_REFS.items():
            if model not in methods:
                continue
            for ref in refs:
                skill.setdefault(model, {})[ref] = {
                    "mae": ev.summarize_skill(sums("abs_err_sum", model), sums("abs_err_sum", ref),
                                              blocks, turbines, root=False, seed=seed),
                    "rmse": ev.summarize_skill(sums("sq_err_sum", model), sums("sq_err_sum", ref),
                                               blocks, turbines, root=True, seed=seed),
                }
                if ref in CRPS_SKILL_REFS.get(model, []):
                    skill[model][ref]["crps"] = ev.summarize_skill(
                        sums("crps_sum", model), sums("crps_sum", ref), blocks, turbines, root=False, seed=seed)
        results[h] = {"n_windows": len(records), "n_timesteps": n, "methods": methods, "skill": skill}
    return results, records


def wind_check(df: pd.DataFrame, records: list[dict], nwp_wind: dict, archive_wind: dict) -> dict:
    """Issued-forecast and archive hub-height wind against the turbines' measured
    nacelle wind on the scored windows, by forecast day (hours 1-24 after the
    origin are day 1): mean wind (m/s), and the mean absolute difference (m/s)
    and correlation of each with the nacelle wind."""
    nacelle = {t: g.set_index("time")["wind_speed"] for t, g in df.groupby("TurbID")}
    data = pd.concat([
        pd.DataFrame({
            "day": np.arange(FORECAST_HOURS) // 24 + 1,
            "nacelle": nacelle[r["turbine"]].reindex(
                pd.date_range(pd.Timestamp(r["origin"]), periods=FORECAST_HOURS, freq="h")).to_numpy(),
            "forecast": nwp_wind[(r["turbine"], r["origin"])],
            "archive": archive_wind[(r["turbine"], r["origin"])],
        })
        for r in records
    ])
    return {
        str(day): {
            "n_hours": int(len(g)),
            "mean_ms": {c: float(g[c].mean()) for c in ("nacelle", "forecast", "archive")},
            **{f"{c}_vs_nacelle": {"mean_abs_diff_ms": float((g[c] - g["nacelle"]).abs().mean()),
                                   "correlation": float(g[c].corr(g["nacelle"]))}
               for c in ("forecast", "archive")},
        }
        for day, g in data.groupby("day")
    }


# ---------------------------------------------------------------------------
# Tables for docs/evaluation.md
# ---------------------------------------------------------------------------

METHOD_NAMES = {
    "windfm": "WindFM, measured history",
    "windfm_app_clip": "App, no forecast-hour weather",
    "persistence": "persistence",
    "climatology": "climatology",
    "climatology_median": "climatology (median)",
    "blend": "blend",
    "nwp_library": "NWP forecast → library curve",
    "nwp_empirical": "NWP forecast → empirical curve",
    "archive_library": "archive wind → library curve (analysed weather, not a forecast)",
    "archive_empirical": "archive wind → empirical curve (analysed weather, not a forecast)",
}


def markdown_tables(results: dict) -> list[str]:
    """MAE and RMSE of every method, and the skill table, as in docs/evaluation.md."""
    horizons = list(results)
    head = "| Method | " + " | ".join(f"{h} h" for h in horizons) + " |"
    rule = "|---" * (len(horizons) + 1) + "|"
    first = results[horizons[0]]["methods"]
    error_tables = []
    for metric in ("mae", "rmse"):
        rows = [head, rule]
        for m, name in METHOD_NAMES.items():
            if m in first:
                cells = [f"{results[h]['methods'][m][metric]:.3f} ({results[h]['methods'][m][metric + '_pct_rated']:.1f}%)"
                         for h in horizons]
                if m in NWP:
                    name, cells = f"**{name}**", [f"**{c}**" for c in cells]
                rows.append(f"| {name} | " + " | ".join(cells) + " |")
        error_tables.append("\n".join(rows))
    rows = ["| Model vs reference | Metric | " + " | ".join(f"{h} h" for h in horizons) + " |",
            "|---|---" + "|---" * len(horizons) + "|"]
    for model, refs in results[horizons[0]]["skill"].items():
        for ref, by_metric in refs.items():
            for metric in by_metric:
                cells = (f"{et.skill_cell(s)} {s['verdict']}"
                         for s in (results[h]["skill"][model][ref][metric] for h in horizons))
                rows.append(f"| {METHOD_NAMES[model]} vs {METHOD_NAMES[ref]} "
                            f"| {metric.upper()} | " + " | ".join(cells) + " |")
    return error_tables + ["\n".join(rows)]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Score an issued weather forecast through the power curve on evaluate.py's windows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--dataset", required=True,
                        choices=[k for k, v in ev.DATASET_REGISTRY.items() if "hub_heights_m" in v])
    parser.add_argument("--measured_results", required=True, help="evaluate.py results (one dataset).")
    parser.add_argument("--app_results", help="evaluate_app.py results on the same windows.")
    parser.add_argument("--weather_cache", default=str(ea.WEATHER_CACHE_DIR.relative_to(PROJECT_ROOT)))
    parser.add_argument("--output_dir", required=True)
    return parser.parse_args()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    args = parse_args()
    info = ev.DATASET_REGISTRY[args.dataset]
    spec = get_turbine(info["turbine_model"])
    lat, lon = info["site_lat_lon"]
    cache_dir = PROJECT_ROOT / args.weather_cache

    measured_file = json.loads((PROJECT_ROOT / args.measured_results).read_text())
    measured = {"windows": measured_file["windows"][args.dataset],
                "pred_horizons": measured_file["pred_horizons"], "lookback": measured_file["lookback"]}
    app_file, app_windows = None, None
    if args.app_results:
        app_file = json.loads((PROJECT_ROOT / args.app_results).read_text())
        if (app_file["settings"]["dataset"], app_file["settings"]["seed"]) != (args.dataset, measured_file["seed"]):
            raise ValueError("--app_results is for another dataset or sampling seed")
        app_windows = app_file["windows"]

    df = pd.read_parquet(info["path"])
    df["time"] = pd.to_datetime(df["time"])
    ref_df = pd.read_parquet(info["reference_path"])
    ref_df["time"] = pd.to_datetime(ref_df["time"])

    bins, empirical = empirical_curve(ref_df, spec.cut_out_speed_ms)
    curves = {"library": lambda v: generate_synthetic_power(v, info["turbine_model"]), "empirical": empirical}

    runs: dict[pd.Timestamp, dict] = {}

    def get_run(init):
        if init not in runs:
            runs[init] = fetch_run(lat, lon, init, cache_dir)
        return runs[init]

    start, end = df["time"].min().date().isoformat(), df["time"].max().date().isoformat()
    archive, nwp_wind, archive_wind, issued, not_issued = {}, {}, {}, [], []
    for w in measured["windows"]:
        key, origin = (w["turbine"], w["origin"]), pd.Timestamp(w["origin"])
        hub = info["hub_heights_m"][w["turbine"]]
        found = issued_forecast(origin, hub, get_run)
        if found is None:
            not_issued.append({"turbine": w["turbine"], "origin": w["origin"]})
            continue
        init, nwp_wind[key] = found
        if hub not in archive:
            archive[hub], _, archive_path = ea.load_archive_weather(lat, lon, start, end, hub, cache_dir)
        hours = pd.date_range(origin, periods=FORECAST_HOURS, freq="h")
        archive_wind[key] = archive[hub].set_index("time")["wind_speed"].reindex(hours).to_numpy()
        issued.append({"turbine": w["turbine"], "origin": w["origin"], "run": init.isoformat(),
                       "lead_hours": [int((origin - init) / pd.Timedelta(hours=1)),
                                      int((hours[-1] - init) / pd.Timedelta(hours=1))]})

    results, records = score(df, ref_df, measured, app_windows, nwp_wind, archive_wind, curves,
                             info["rated_mw"], measured_file["seed"])

    used = sorted({pd.Timestamp(r["run"]) for r in issued})
    grid_cells = sorted({(runs[i]["latitude"], runs[i]["longitude"], runs[i]["elevation"]) for i in used})
    leads = np.array([r["lead_hours"][0] for r in issued])
    payload = {
        "command": shlex.join(["python", "scripts/evaluate_nwp.py", *sys.argv[1:]]),
        "dataset": args.dataset,
        "turbine_model": info["turbine_model"],
        "site_lat_lon": [lat, lon],
        "hub_heights_m": info["hub_heights_m"],
        "measured_results": {"path": args.measured_results, "command": measured_file["command"],
                             "seed": measured_file["seed"]},
        "app_results": None if app_file is None else {"path": args.app_results, "command": app_file["command"]},
        "forecast": {
            "source": "Open-Meteo Single Runs API, ECMWF IFS HRES 9 km",
            "url": SINGLE_RUNS_URL,
            "model": NWP_MODEL,
            "variables": weather.HOURLY_VARIABLES,
            "rule": (f"newest run initialised at least {PUBLICATION_DELAY_HOURS} h before the window's first "
                     f"forecast hour that has wind for all {FORECAST_HOURS} hours; runs tried every 6 h back"),
            "hub_height": "weather._hourly_to_windfm: power law through the 10 m and 80 m wind",
            "grid_cells_lat_lon_elevation": grid_cells,
            "n_windows_with_forecast": len(issued),
            "n_windows_without_forecast": len(not_issued),
            "lead_hours_at_first_forecast_hour": {"min": int(leads.min()), "max": int(leads.max()),
                                                  "counts": {str(k): int(v) for k, v in
                                                             zip(*np.unique(leads, return_counts=True))}},
            "runs_requested_not_archived": sorted(i.isoformat() for i, r in runs.items() if r.get("error")),
            "windows": issued,
            "windows_without_forecast": not_issued,
            "cache_files_sha256": {str(f.relative_to(PROJECT_ROOT)): _sha256(f)
                                   for f in (run_path(lat, lon, i, cache_dir) for i in used)},
        },
        "archive": {
            "source": "Open-Meteo Historical Weather API (archive), the request of scripts/evaluate_app.py",
            "cache_file": str(archive_path.relative_to(PROJECT_ROOT)),
            "cache_sha256": _sha256(archive_path),
        },
        "power_curves": {
            "library": {"type": spec.power_curve_type, "source": spec.power_curve_source,
                        "cut_in_ms": spec.cut_in_speed_ms, "cut_out_ms": spec.cut_out_speed_ms},
            "empirical": {
                "data": str(info["reference_path"].relative_to(PROJECT_ROOT)),
                "period": [ref_df["time"].min().isoformat(), ref_df["time"].max().isoformat()],
                "n_hours_at_least_min_ws": int((ref_df["wind_speed"] >= fpc.MIN_WS).sum()),
                "method": ("scripts/fit_power_curve.py bin_curve/app_curve/interp_curve on hourly nacelle wind "
                           f"speed (>= {fpc.MIN_WS} m/s) and power of all turbines; held to cut-out "
                           f"{spec.cut_out_speed_ms} m/s"),
                "bins": bins,
            },
        },
        "wind_vs_nacelle": wind_check(df, records, nwp_wind, archive_wind),
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "machine": platform.machine(),
            "git_commit": ea._git("rev-parse", "HEAD"),
            "git_dirty": bool(ea._git("status", "--porcelain", "--untracked-files=no")),
        },
        "results": results,
        "windows": records,
    }
    output_dir = PROJECT_ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "results_nwp.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(f"{len(issued)} windows with an issued forecast, {len(not_issued)} without; "
          f"saved {args.output_dir}/results_nwp.json\n")
    print("\n\n".join(markdown_tables(results)))


if __name__ == "__main__":
    main()
