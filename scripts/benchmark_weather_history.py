#!/usr/bin/env python3
"""
Benchmark WindFM on a history built from weather against measured turbine output.

scripts/benchmark_measured_history.py gives WindFM the turbine's measured SCADA
history. Here WindFM never sees measured power: src/benchmark/weather_history.py
builds the history from Open-Meteo weather, turns hub-height wind into power
with the turbine's power curve and lets WindFM continue that series (the
forecast of the removed web app this repository started as). This script runs those steps
(weather._hourly_to_windfm, weather_history.prepare_model_inputs,
weather_history.sample_power, weather_history.constrain_samples) for past
forecast origins on the windows of benchmark_measured_history.py for one
dataset, and scores them against the measured output with the same metrics and
baselines. The dataset's turbine model and site come from
benchmark_measured_history.py's DATASET_REGISTRY; every turbine is modelled as
that model, with its hub height and power curve from data/turbine_specs.json,
at the one archive grid cell of the site. The weather is the Open-Meteo
historical archive (an analysis, not a forecast), and the history is exactly
--lookback hours.

The method keys windfm_app* and the option --app_samples keep the "app" of
that web app; they are the names recorded in the stored result files.

Methods (the WindFM point forecast is the median of its samples):
  windfm_app          Every sample clipped to [0, rated] and set to 0 where the
                      forecast-hour wind is below cut-in or above cut-out. Here
                      that wind is the archive wind, which a real forecast only
                      has as a forecast, so this method is optimistic.
  windfm_app_clip     The same samples, only clipped to [0, rated]: uses no
                      weather of the forecast hours.
  windfm_app_n<k>     windfm_app from the first k samples (k = SAMPLE_COUNT,
                      the web app's sample count).
  windfm_weather      The raw samples, scored as benchmark_measured_history.py
                      scores WindFM (no clipping): like for like with
                      windfm_measured.
  windfm_measured     WindFM on measured history, from the per-window errors of
                      a benchmark_measured_history.py run on the same windows
                      (--measured_results).
  persistence, climatology, climatology_median, blend
                      As in benchmark_measured_history.py (from measured power).
  archive_wind_curve  The archive wind of the forecast hours through the power
                      curve, no neural network. NOT A FORECAST: it uses the
                      analysed weather of the forecast hours. It was meant as an
                      upper bound for a forecast driven by weather, but issued
                      forecasts through the same curve, scored by
                      scripts/benchmark_issued_forecast.py, did better at Kelmarsh and
                      Penmanshiel from 24 to 72 h, so the bound is approximate.

Usage (from the repository root; needs the parquet files of
benchmark_measured_history.py and its results on the same windows):
    python scripts/benchmark_weather_history.py --output_dir outputs/benchmark/weather_history_hot2020
    python scripts/benchmark_weather_history.py --dataset kelmarsh \\
        --measured_results outputs/benchmark/kelmarsh_2024/results_windfm.json \\
        --output_dir outputs/benchmark/kelmarsh_2024/weather_history
"""

import argparse
import json
import platform
import shlex
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import benchmark_measured_history as ev  # noqa: E402  (also puts WindFM/ on sys.path)
from src.weather import open_meteo as weather  # noqa: E402
from src.data.turbine_db import get_turbine  # noqa: E402
from src.evaluation.baselines import climatology_crps, reference_statistics  # noqa: E402
from src.evaluation.metrics import (  # noqa: E402
    compute_all_metrics, coverage, crps, mae, pi_width, r_squared, rmse,
)
from src.models.windfm_wrapper import WindFMWrapper, select_device  # noqa: E402
from src.benchmark import weather_history as P  # noqa: E402

WEATHER_CACHE_DIR = PROJECT_ROOT / "data" / "open_meteo" / "raw"

# Skill of each model against each reference, where both are available
SKILL_REFS = {
    "windfm_app": ["windfm_measured", "persistence", "climatology",
                   "climatology_median", "blend", "archive_wind_curve"],
    "windfm_app_clip": ["windfm_measured", "persistence", "climatology",
                        "climatology_median", "blend"],
    "windfm_weather": ["windfm_measured"],
}
CRPS_SKILL_REFS = {
    "windfm_app": ["windfm_measured", "climatology"],
    "windfm_app_clip": ["windfm_measured", "climatology"],
    "windfm_weather": ["windfm_measured"],
}
MEASURED_METRICS = ("mae", "rmse", "r_squared", "crps", "coverage_90", "coverage_50",
                    "pi_width_90", "pi_width_50", "mae_pct_rated", "rmse_pct_rated", "n_samples")


# ---------------------------------------------------------------------------
# Weather
# ---------------------------------------------------------------------------

def load_archive_weather(
    lat: float,
    lon: float,
    start_date: str,
    end_date: str,
    hub_height: float,
    cache_dir: Path,
) -> tuple[pd.DataFrame, dict, Path]:
    """Hourly Open-Meteo archive weather for start_date..end_date (UTC,
    inclusive) in WindFM's format (weather._hourly_to_windfm).

    The raw response is cached as JSON in *cache_dir*. The request
    (weather.fetch_archive) is one call for the whole period, made only when
    the cache file is missing.

    Returns (weather rows, raw response, cache file path).
    """
    path = Path(cache_dir) / f"archive_{lat}_{lon}_{start_date}_{end_date}.json"
    if not path.exists():
        data = weather.fetch_archive(lat, lon, start_date, end_date)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
    data = json.loads(path.read_text())
    return weather._hourly_to_windfm(data, hub_height), data, path


# ---------------------------------------------------------------------------
# One forecast
# ---------------------------------------------------------------------------

def weather_history_window(
    weather_df: pd.DataFrame,
    origin: pd.Timestamp,
    lookback: int,
    wrapper,
    n_samples: int,
    turbine_model: str,
) -> tuple[pd.DataFrame, np.ndarray]:
    """WindFM's forecast from a weather history for the first forecast hour
    *origin*, made from the *lookback* weather hours before it.

    Returns (the FORECAST_HOURS weather rows from *origin*, whose ``power`` is
    the power curve of their wind; raw WindFM samples in MW, shape
    (FORECAST_HOURS, n_samples)).
    """
    rows = weather_df[
        (weather_df["time"] >= origin - pd.Timedelta(hours=lookback))
        & (weather_df["time"] < origin + pd.Timedelta(hours=P.FORECAST_HOURS))
    ]
    if len(rows) != lookback + P.FORECAST_HOURS:
        raise ValueError(f"Archive weather does not cover the window of origin {origin}")
    history, forecast = P.prepare_model_inputs(
        rows, turbine_model, now=origin - pd.Timedelta(hours=1)
    )
    samples = P.sample_power(wrapper, history, forecast, n_samples, verbose=False)
    return forecast, samples.to_numpy(dtype=np.float64)


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------

def evaluate_weather_history(
    df: pd.DataFrame,
    ref_df: pd.DataFrame,
    weather_df: pd.DataFrame,
    wrapper,
    turbine_model: str,
    pred_horizons: list[int],
    n_samples: int,
    app_samples: int,
    lookback: int,
    origin_stride: int,
    seed: int,
    measured: dict | None = None,
) -> tuple[dict, list[dict], dict]:
    """Score WindFM on a weather history and the baselines on
    benchmark_measured_history.py's windows.

    *df* and *ref_df* are measured hourly data (evaluation and reference
    period) as read by benchmark_measured_history.py. *measured* holds the ``windows`` and
    ``results`` of a benchmark_measured_history.py run on the same dataset and windows; its
    WindFM errors become the ``windfm_measured`` method.

    Returns (results by horizon, one record per window, protocol details).
    """
    max_h = P.FORECAST_HOURS  # every window is forecast this far
    if max(pred_horizons) > max_h or app_samples > n_samples:
        raise ValueError("horizons must be <= FORECAST_HOURS and app_samples <= n_samples")
    rated_mw = get_turbine(turbine_model).rated_power_kw / 1000.0
    t0 = df["time"].min()
    turbine_ids = sorted(df["TurbID"].unique())
    ref_stats = reference_statistics(ref_df, max_h)
    ref_end = ref_df["time"].max()
    app_n = f"windfm_app_n{app_samples}"

    records, y_true_all, clim_bands = [], [], []
    samples_all: dict[str, list[np.ndarray]] = {}
    points_all: dict[str, list[np.ndarray]] = {}
    offsets, n_grid_total = {}, 0

    windows = ev.turbine_windows(df, turbine_ids, t0, lookback, max_h, origin_stride)
    for turb_id, turb_df, offset, positions, n_grid in windows:
        offsets[turb_id] = offset
        n_grid_total += n_grid
        print(f"    Turbine {turb_id}: {len(positions)}/{n_grid} window(s) ...", end="", flush=True)
        for pos in positions:
            ctx_df = turb_df.iloc[pos : pos + lookback]
            gt_df = turb_df.iloc[pos + lookback : pos + lookback + max_h]
            origin = gt_df["time"].iloc[0]
            if origin <= ref_end:
                raise ValueError(f"Reference data reaches {ref_end}, not before forecast origin {origin}")

            forecast, raw = weather_history_window(weather_df, origin, lookback, wrapper, n_samples,
                                                   turbine_model)
            app = P.constrain_samples(
                raw * 1000.0, forecast["wind_speed"].to_numpy(), turbine_model
            ) / 1000.0
            sample_sets = {
                "windfm_app": app,
                "windfm_app_clip": np.clip(raw, 0.0, rated_mw),
                app_n: app[:, :app_samples],
                "windfm_weather": raw,
            }

            y_true = gt_df["power"].to_numpy(dtype=np.float64)
            ref = ref_stats[turb_id]
            points = {m: np.median(s, axis=1) for m, s in sample_sets.items()}
            points.update(ev.baseline_points(ctx_df["power"].to_numpy(dtype=np.float64), ref, max_h))
            points["archive_wind_curve"] = forecast["power"].to_numpy(dtype=np.float64)
            crps_clim = climatology_crps(ref["values"], y_true)
            clim_bands.append(np.percentile(ref["values"], [5, 95]))

            record = {
                "turbine": turb_id,
                "origin": origin.isoformat(),
                "block": int((origin - t0) // pd.Timedelta(hours=ev.BOOTSTRAP_BLOCK_HOURS)),
            }
            for h in pred_horizons:
                err = {m: y_true[:h] - p[:h] for m, p in points.items()}
                record[str(h)] = {
                    "abs_err_sum": {m: float(np.abs(e).sum()) for m, e in err.items()},
                    "sq_err_sum": {m: float((e ** 2).sum()) for m, e in err.items()},
                    "crps_sum": {
                        **{m: crps(y_true[:h], s[:h]) * h for m, s in sample_sets.items()},
                        "climatology": float(crps_clim[:h].sum()),
                    },
                }
            records.append(record)
            y_true_all.append(y_true)
            for m, s in sample_sets.items():
                samples_all.setdefault(m, []).append(s)
            for m, p in points.items():
                if m not in sample_sets:
                    points_all.setdefault(m, []).append(p)
        print(" done")

    if not records:
        raise ValueError("No evaluation windows")

    consistency = None
    if measured is not None:
        consistency = _attach_measured(records, measured, pred_horizons)

    blocks = np.array([r["block"] for r in records])
    turbines = np.array([r["turbine"] for r in records])
    results = {}
    for h in pred_horizons:
        yt = np.concatenate([y[:h] for y in y_true_all])
        methods = {}
        for m, lst in samples_all.items():
            ys = np.concatenate([s[:h] for s in lst])
            methods[m] = compute_all_metrics(yt, ys)
            methods[m].update(
                mae_pct_rated=100.0 * methods[m]["mae"] / rated_mw,
                rmse_pct_rated=100.0 * methods[m]["rmse"] / rated_mw,
                n_samples=int(ys.shape[1]),
            )
        for m, lst in points_all.items():
            yp = np.concatenate([p[:h] for p in lst])
            methods[m] = {
                "mae": mae(yt, yp),
                "rmse": rmse(yt, yp),
                "r_squared": r_squared(yt, yp),
                "mae_pct_rated": 100.0 * mae(yt, yp) / rated_mw,
                "rmse_pct_rated": 100.0 * rmse(yt, yp) / rated_mw,
            }
        lo = np.concatenate([np.full(h, b[0]) for b in clim_bands])
        hi = np.concatenate([np.full(h, b[1]) for b in clim_bands])
        methods["climatology"].update({
            "crps": float(sum(r[str(h)]["crps_sum"]["climatology"] for r in records) / len(yt)),
            "coverage_90": coverage(yt, lo, hi),
            "pi_width_90": pi_width(lo, hi),
        })
        if measured is not None:
            stored = measured["results"][str(h)]
            methods["windfm_measured"] = {k: stored[k] for k in MEASURED_METRICS}

        def sums(kind: str, method: str) -> np.ndarray:
            return np.array([r[str(h)][kind][method] for r in records])

        skill = {}
        for model, refs in SKILL_REFS.items():
            for ref_m in refs:
                if ref_m not in methods:
                    continue
                skill.setdefault(model, {})[ref_m] = {
                    "mae": ev.summarize_skill(sums("abs_err_sum", model), sums("abs_err_sum", ref_m),
                                              blocks, turbines, root=False, seed=seed),
                    "rmse": ev.summarize_skill(sums("sq_err_sum", model), sums("sq_err_sum", ref_m),
                                               blocks, turbines, root=True, seed=seed),
                }
        for model, refs in CRPS_SKILL_REFS.items():
            for ref_m in refs:
                if ref_m in methods:
                    skill[model][ref_m]["crps"] = ev.summarize_skill(
                        sums("crps_sum", model), sums("crps_sum", ref_m),
                        blocks, turbines, root=False, seed=seed,
                    )
        results[str(h)] = {
            "n_windows": len(records),
            "n_timesteps": int(len(yt)),
            "methods": methods,
            "skill": skill,
        }

    protocol = {
        "t0": t0.isoformat(),
        "rated_mw": rated_mw,
        "lookback_hours": lookback,
        "origin_stride_hours": origin_stride,
        "turbine_offsets_hours": offsets,
        "n_grid_origins": n_grid_total,
        "n_windows": len(records),
        "reference_period": [ref_df["time"].min().isoformat(), ref_end.isoformat()],
        "measured_results_consistency": consistency,
    }
    return results, records, protocol


def _attach_measured(records: list[dict], measured: dict, pred_horizons: list[int]) -> dict:
    """Add the WindFM errors of a benchmark_measured_history.py run (measured history) to
    *records* as ``windfm_measured``, after checking that the run used the same
    windows and gave the same baseline errors."""
    stored = {(r["turbine"], r["origin"]): r for r in measured["windows"]}
    if sorted(stored) != sorted((r["turbine"], r["origin"]) for r in records):
        raise ValueError("--measured_results was computed on different windows")
    max_diff = 0.0
    for r in records:
        s = stored[(r["turbine"], r["origin"])]
        for h in map(str, pred_horizons):
            for kind in ("abs_err_sum", "sq_err_sum"):
                for m in ev.BASELINES:
                    max_diff = max(max_diff, abs(r[h][kind][m] - s[h][kind][m]))
                r[h][kind]["windfm_measured"] = s[h][kind]["windfm"]
            r[h]["crps_sum"]["windfm_measured"] = s[h]["crps_sum"]["windfm"]
    if max_diff > 1e-9:
        raise ValueError(f"Baseline errors differ from --measured_results by {max_diff}")
    return {"windows_match": True, "max_abs_diff_baseline_error_sums": max_diff}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark WindFM on a history built from weather at one wind farm.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--dataset", type=str, default="hill_of_towie",
                        choices=[k for k, v in ev.DATASET_REGISTRY.items() if "turbine_model" in v])
    parser.add_argument("--measured_results", type=str,
                        default="outputs/benchmark/baselines_hot2020/results_windfm.json",
                        help=("benchmark_measured_history.py results on the same windows "
                              "(WindFM with measured history)."))
    parser.add_argument("--pred_horizons", type=str, default=",".join(map(str, ev.PRED_HORIZONS)))
    parser.add_argument("--n_samples", type=int, default=50,
                        help="WindFM samples per forecast (as in the measured-history run).")
    parser.add_argument("--app_samples", type=int, default=P.SAMPLE_COUNT,
                        help="Also score the first this many samples (the web app's count).")
    parser.add_argument("--lookback", type=int, default=ev.LOOKBACK_HOURS)
    parser.add_argument("--origin_stride", type=int, default=ev.ORIGIN_STRIDE_HOURS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--device", type=str, default="auto", choices=["auto", "mps", "cpu", "cuda"])
    parser.add_argument("--weather_cache", type=str, default=str(WEATHER_CACHE_DIR.relative_to(PROJECT_ROOT)))
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    device = select_device(args.device)
    pred_horizons = [int(h) for h in args.pred_horizons.split(",")]
    output_dir = PROJECT_ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    info = ev.DATASET_REGISTRY[args.dataset]
    turbine_model = info["turbine_model"]
    site_lat, site_lon = info["site_lat_lon"]
    spec = get_turbine(turbine_model)
    if spec.rated_power_kw / 1000.0 != info["rated_mw"]:
        raise ValueError("Turbine spec and dataset registry disagree on rated power")

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)

    df = pd.read_parquet(info["path"])
    df["time"] = pd.to_datetime(df["time"])
    ref_df = pd.read_parquet(info["reference_path"])
    ref_df["time"] = pd.to_datetime(ref_df["time"])
    measured_file = json.loads((PROJECT_ROOT / args.measured_results).read_text())
    measured = {k: measured_file[k][args.dataset] for k in ("windows", "results")}

    start, end = df["time"].min().date().isoformat(), df["time"].max().date().isoformat()
    weather_df, raw_weather, cache_path = load_archive_weather(
        site_lat, site_lon, start, end, spec.hub_height_m, PROJECT_ROOT / args.weather_cache
    )
    print(f"Weather: {len(weather_df)} archive hours {start}..{end} from {cache_path.name}")

    wrapper = WindFMWrapper(device=device)
    wall_start = time.time()
    results, records, protocol = evaluate_weather_history(
        df, ref_df, weather_df, wrapper, turbine_model, pred_horizons, args.n_samples,
        args.app_samples, args.lookback, args.origin_stride, args.seed, measured,
    )
    wall = time.time() - wall_start

    payload = {
        "command": shlex.join(["python", "scripts/benchmark_weather_history.py", *sys.argv[1:]]),
        "settings": {
            "dataset": args.dataset,
            "turbine_model": turbine_model,
            "site_lat_lon": [site_lat, site_lon],
            "pred_horizons": pred_horizons,
            "lookback_hours": args.lookback,
            "n_samples": args.n_samples,
            "app_samples": args.app_samples,
            "temperature": P.TEMPERATURE,
            "top_p": P.TOP_P,
            "origin_stride": args.origin_stride,
            "seed": args.seed,
            "device": device,
        },
        "weather": {
            "source": "Open-Meteo Historical Weather API (archive), app request parameters",
            "url": weather.URL_HISTORICAL,
            "variables": weather.HOURLY_VARIABLES,
            "period": [start, end],
            "grid_cell": {k: raw_weather.get(k) for k in ("latitude", "longitude", "elevation")},
            "hub_height_m": spec.hub_height_m,
            "cache_file": str(cache_path.relative_to(PROJECT_ROOT)),
            "cache_sha256": ev.file_sha256(cache_path),
            "n_hours": int(len(weather_df)),
            "n_missing_values": int(weather_df.drop(columns=["power"]).isna().sum().sum()),
        },
        "measured_results": {
            "path": args.measured_results,
            "command": measured_file["command"],
            "note": "Read from file, not re-run; its environment may differ from this run's.",
        },
        "wall_time_seconds": round(wall, 1),
        "environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "machine": platform.machine(),
            **ev.git_state(),
        },
        "results": results,
        "protocol": protocol,
        "windows": records,
    }
    out = output_dir / "results_weather_history.json"
    out.write_text(json.dumps(payload, indent=2))
    print(f"\nResults saved to {out}  ({wall / 60:.1f} min)")

    for h in pred_horizons:
        line = f"{h:>4}h MAE (MW):"
        for m, v in results[str(h)]["methods"].items():
            line += f"  {m} {v['mae']:.3f}"
        print(line)


if __name__ == "__main__":
    main()
