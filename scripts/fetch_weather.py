#!/usr/bin/env python3
"""Fetch and cache the Open-Meteo weather of the forecasting study.

Both sources are ECMWF IFS HRES 9 km, pinned with models=ecmwf_ifs, with the
ten hourly variables of src/data/study.py WEATHER_VARIABLES, at each farm's
grid point (FARMS site_lat_lon):

  analysis      Historical Weather API (archive), one request per farm and
                year. The weather input of training and validation windows;
                study.read_analysis returns only hours before 2024. The test
                and confirmation years are fetched too, only to measure how
                analysis and issued forecasts differ (below).
  issued runs   Single Runs API. For every origin of the test and confirmation
                grids and of their dense grids (study.grid_origins), the newest
                run initialised at least
                7 h before the origin that has wind for all 168 forecast hours,
                chosen by benchmark_issued_forecast.issued_forecast, the rule of the
                forecast baseline in docs/benchmark.md.

Every answer is cached as JSON in data/open_meteo/raw/ (a run Open-Meteo does
not hold as its error answer), so a rerun sends no request. Requests go one at
a time, REQUEST_PAUSE_SECONDS apart, without a key and with requests' default
User-Agent; HTTP 429 stops the script and keeps what is cached.

Report (outputs/study/weather.json): provenance; the variables each source
returns, from a one-day probe of a longer list; grid cells; analysis hours per
year; for each grid the origins with a run and their lead times; and the
issued forecast minus the analysis on the forecast hours of those origins, by
lead day (hours 1-24 after the origin are day 1).

Usage (from the repository root):
    python scripts/fetch_weather.py
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import benchmark_issued_forecast  # noqa: E402
from src.weather import open_meteo as weather  # noqa: E402
from src.data import study  # noqa: E402

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
SINGLE_RUNS_URL = benchmark_issued_forecast.SINGLE_RUNS_URL
REQUEST_PAUSE_SECONDS = 1.0
ISSUED_SPLITS = study.ISSUED_SPLITS
# One day of each source with a longer variable list, to record what it holds.
PROBE_FARM = "kelmarsh"
PROBE_VARIABLES = [
    "wind_speed_10m", "wind_speed_80m", "wind_speed_100m", "wind_speed_120m", "wind_speed_180m",
    "wind_direction_10m", "wind_direction_80m", "wind_direction_100m", "wind_direction_120m",
    "wind_direction_180m", "wind_gusts_10m", "temperature_2m", "temperature_80m", "temperature_120m",
    "surface_pressure", "pressure_msl", "relative_humidity_2m", "dew_point_2m", "boundary_layer_height", "cape",
]
PROBE_DAY = pd.Timestamp("2024-06-01", tz="UTC")
DIRECTIONS = [v for v in study.WEATHER_VARIABLES if v.startswith("wind_direction")]


def get(url: str, params: dict, path: Path, run_may_be_missing: bool = False) -> dict:
    """Open-Meteo's answer from the cache file *path*, fetched and cached first
    if missing. With *run_may_be_missing*, Open-Meteo's "run not available"
    answer is cached like data; any other failure raises without caching."""
    if path.exists():
        return json.loads(path.read_text())
    time.sleep(REQUEST_PAUSE_SECONDS)
    r = requests.get(url, params=params, timeout=120)
    if r.status_code == 429:
        raise RuntimeError("Open-Meteo rate limit reached (HTTP 429); stopped, cached answers are kept")
    data = r.json()
    not_held = run_may_be_missing and r.status_code == 400 and "not available" in str(data.get("reason"))
    if r.status_code != 200 and not not_held:
        raise RuntimeError(f"Open-Meteo answered HTTP {r.status_code}: {data.get('reason')}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    return data


def base_params(farm: str, variables: list[str]) -> dict:
    lat, lon = study.FARMS[farm]["site_lat_lon"]
    return {"latitude": lat, "longitude": lon, "hourly": ",".join(variables), "models": study.WEATHER_MODEL,
            "wind_speed_unit": "ms", "timezone": "UTC"}


def fetch_analysis(farm: str, year: int) -> dict:
    """The analysis of *year* at *farm*, 00:00 on 1 January to 23:00 on 31 December."""
    return get(ARCHIVE_URL, {**base_params(farm, study.WEATHER_VARIABLES),
                             "start_date": f"{year}-01-01", "end_date": f"{year}-12-31"},
               study.analysis_path(farm, year))


def fetch_run(farm: str, init: pd.Timestamp) -> dict:
    """The run initialised at *init*, benchmark_issued_forecast.RUN_HOURS long."""
    return get(SINGLE_RUNS_URL, {**base_params(farm, study.WEATHER_VARIABLES), "run": f"{init:%Y-%m-%dT%H:%M}",
                                 "forecast_days": benchmark_issued_forecast.RUN_HOURS // 24},
               study.run_path(farm, init), run_may_be_missing=True)


def probe() -> tuple[dict, list[Path]]:
    """Non-null hours per PROBE_VARIABLES in one day of each source."""
    lat, lon = study.FARMS[PROBE_FARM]["site_lat_lon"]
    params = base_params(PROBE_FARM, PROBE_VARIABLES)
    requests_ = {
        "analysis": (ARCHIVE_URL, {**params, "start_date": f"{PROBE_DAY:%Y-%m-%d}", "end_date": f"{PROBE_DAY:%Y-%m-%d}"}),
        "issued_run": (SINGLE_RUNS_URL, {**params, "run": f"{PROBE_DAY:%Y-%m-%dT%H:%M}", "forecast_days": 1}),
    }
    out, paths = {}, []
    for source, (url, p) in requests_.items():
        path = study.WEATHER_DIR / f"ifs_probe_{source}_{lat}_{lon}_{PROBE_DAY:%Y-%m-%d}.json"
        hourly = get(url, p, path)["hourly"]
        out[source] = {"request": {"url": url, **p},
                       "non_null_hours": {v: sum(x is not None for x in hourly[v]) for v in PROBE_VARIABLES}}
        paths.append(path)
    return out, paths


def select_runs(farm: str, split: str) -> tuple[pd.DataFrame, dict]:
    """The issued run of every grid origin of *split* at *farm* (init NaT if
    none), and every run answer requested, by initialisation time."""
    runs: dict[pd.Timestamp, dict] = {}

    def get_run(init):
        if init not in runs:
            runs[init] = fetch_run(farm, init)
        return runs[init]

    rows = []
    for turbine, origin in study.grid_origins(farm, split).itertuples(index=False):
        found = benchmark_issued_forecast.issued_forecast(origin, study.FARMS[farm]["hub_heights_m"][turbine], get_run)
        rows.append((turbine, origin, found[0] if found else pd.NaT))
    return pd.DataFrame(rows, columns=["turbine", "origin", "init"]), runs


def run_summary(selected: pd.DataFrame, runs: dict) -> dict:
    """Origins with a run, their lead times and the runs Open-Meteo did not hold."""
    with_run = selected.dropna(subset=["init"])
    held = sorted(i for i, r in runs.items() if not r.get("error"))
    missing = sorted(i for i, r in runs.items() if r.get("error"))
    lead = ((with_run["origin"] - with_run["init"]) / pd.Timedelta(hours=1)).astype(int)
    return {
        "grid_origins": int(len(selected)),
        "origins_with_run": int(len(with_run)),
        "first_origin_with_run": with_run["origin"].min().isoformat() if len(with_run) else None,
        "origins_without_run_after_the_first_with_one": int(
            ((selected["origin"] > with_run["origin"].min()) & selected["init"].isna()).sum()) if len(with_run) else 0,
        "lead_hours_at_origin": {str(k): int(v) for k, v in lead.value_counts().sort_index().items()},
        "runs_used": int(with_run["init"].nunique()),
        "runs_requested_not_held": {
            "before_the_first_held_run": int(sum(i < held[0] for i in missing)) if held else len(missing),
            "between_held_runs": [i.isoformat() for i in missing if held and held[0] < i < held[-1]],
        },
    }


def comparison_rows(farm: str, selected: pd.DataFrame, runs: dict, analysis: dict) -> pd.DataFrame:
    """Issued forecast and analysis at the same valid times: the forecast hours
    of every origin with a run, with the lead day and the hub-height wind of
    weather._hourly_to_windfm (the app's method) as an extra variable."""
    a_frame = study.weather_frame(analysis).set_index("time")
    a_hub = {}
    frames = []
    for turbine, origin, init in selected.dropna(subset=["init"]).itertuples(index=False):
        hub = study.FARMS[farm]["hub_heights_m"][turbine]
        if hub not in a_hub:
            a_hub[hub] = weather._hourly_to_windfm(analysis, hub).set_index("time")["wind_speed"]
        hours = pd.date_range(origin, periods=study.HORIZON_HOURS, freq="h")
        f = study.weather_frame(runs[init]).set_index("time").reindex(hours)
        f["wind_speed_hub"] = weather._hourly_to_windfm(runs[init], hub).set_index("time")["wind_speed"].reindex(hours)
        a = a_frame.reindex(hours)
        a["wind_speed_hub"] = a_hub[hub].reindex(hours)
        frames.append(pd.concat([f.add_prefix("forecast:"), a.add_prefix("analysis:")], axis=1).assign(
            lead_day=np.arange(study.HORIZON_HOURS) // 24 + 1))
    return pd.concat(frames, ignore_index=True)


def difference_stats(rows: pd.DataFrame) -> dict:
    """By variable and lead day (and all days): hours, means of both sources,
    mean and mean absolute difference (forecast minus analysis; for directions
    the angle wrapped to [-180, 180)) and, for non-directions, the correlation."""
    out = {}
    for var in ["wind_speed_hub", *study.WEATHER_VARIABLES]:
        out[var] = {}
        for day, g in [*rows.groupby("lead_day"), ("all", rows)]:
            f, a = g[f"forecast:{var}"], g[f"analysis:{var}"]
            ok = f.notna() & a.notna()
            f, a = f[ok], a[ok]
            diff = (f - a + 180) % 360 - 180 if var in DIRECTIONS else f - a
            stats = {"n_hours": int(ok.sum()), "mean_diff": round(float(diff.mean()), 3),
                     "mean_abs_diff": round(float(diff.abs().mean()), 3)}
            if var not in DIRECTIONS:
                stats.update({"analysis_mean": round(float(a.mean()), 3), "forecast_mean": round(float(f.mean()), 3),
                              "correlation": round(float(f.corr(a)), 4)})
            out[var][str(day)] = stats
    return out


def main() -> None:
    files, farms = [], {}
    probes, probe_paths = probe()
    files += probe_paths
    for farm, cfg in study.FARMS.items():
        print(f"{farm}: analysis", flush=True)
        analysis = {}
        for year in cfg["years"]:
            analysis[year] = fetch_analysis(farm, year)
            files.append(study.analysis_path(farm, year))
        report = {
            "grid_cell_lat_lon_elevation": [analysis[cfg["years"][0]][k] for k in ("latitude", "longitude", "elevation")],
            "analysis_hours": {str(y): {"hours": len(a["hourly"]["time"]),
                                        "hours_with_all_variables": int(study.weather_frame(a).dropna().shape[0])}
                               for y, a in analysis.items()},
            "issued_runs": {}, "issued_minus_analysis": {},
        }
        for split in ISSUED_SPLITS:
            if study.base_split(split) not in cfg["turbines"]:
                continue
            print(f"{farm}: issued runs for the {split} grid", flush=True)
            selected, runs = select_runs(farm, split)
            report["issued_runs"][split] = run_summary(selected, runs)
            files += [study.run_path(farm, i) for i in sorted(selected["init"].dropna().unique())]
            year = study.SPLITS[study.base_split(split)][0].year
            rows = comparison_rows(farm, selected, runs, analysis[year])
            report["issued_minus_analysis"][split] = difference_stats(rows)
            cells = {tuple(runs[i][k] for k in ("latitude", "longitude", "elevation"))
                     for i in selected["init"].dropna().unique()}
            report["issued_runs"][split]["grid_cells_lat_lon_elevation"] = sorted(list(c) for c in cells)
        farms[farm] = report
    payload = {
        **study.provenance("scripts/fetch_weather.py", [], files),
        "model": study.WEATHER_MODEL,
        "variables": study.WEATHER_VARIABLES,
        "sources": {"analysis": ARCHIVE_URL, "issued_runs": SINGLE_RUNS_URL,
                    "run_rule": (f"newest run initialised at least "
                                 f"{benchmark_issued_forecast.PUBLICATION_DELAY_HOURS} h before the origin with wind "
                                 f"for all {study.HORIZON_HOURS} forecast hours; runs tried every 6 h back "
                                 "(benchmark_issued_forecast.issued_forecast)"),
                    "request_pause_seconds": REQUEST_PAUSE_SECONDS, "user_agent": "requests default"},
        "probe": probes,
        "farms": farms,
    }
    out = study.OUTPUT_DIR / "weather.json"
    study.write_json(out, payload)
    print(f"saved {out.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
