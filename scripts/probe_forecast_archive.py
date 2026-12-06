#!/usr/bin/env python3
"""Probe which archived weather forecasts Open-Meteo serves for the evaluation farms.

Endpoints, as Open-Meteo documents them (checked 2026-12-04):
  archive              archive-api: reanalysis and analysis (ERA5, IFS analysis).
                       Not a forecast. Requested only for comparison.
  historical_forecast  historical-forecast-api: the first hours of each model run
                       stitched into one hourly series. Close to an analysis, NOT a
                       multi-day forecast.
  previous_runs        previous-runs-api: <variable>_previous_dayN is the value that
                       was predicted N x 24 h before the valid time (N = 1..7), so
                       it is a forecast at a fixed lead time.
  single_runs          single-runs-api: the whole horizon of one run, chosen by its
                       initialisation time (&run=).

Every request asks for one day of hourly data (or one run) at one farm centroid.
The first day with data is found by bisection over days at the Kelmarsh centroid,
which assumes that a model's archive has no gaps once it starts and starts on
the same day everywhere; spot checks on fixed days at every farm test that. The
lead-time check matches each previous_dayN value of one day against the single
runs of the same model to show which run, and so which lead time, it comes from.
ECMWF IFS 0.25 deg is the only model with a previous-runs archive in 2024 that is
also in the single-runs archive, which holds it only from April 2026, so the
check uses a 2026 day. Every record keeps its exact request URL.

Usage (from the repository root):
    python scripts/probe_forecast_archive.py \
        --out outputs/benchmark/farm_data/open_meteo_forecast_archive.json
    # only the given single runs (site,model,run), nothing else
    python scripts/probe_forecast_archive.py \
        --runs hill_of_towie,ecmwf_ifs,2020-06-01T00:00 \
        --out outputs/benchmark/farm_data/open_meteo_single_runs_2017_2020.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shlex
import sys
import time
from pathlib import Path

import requests

HOSTS = {
    "archive": "https://archive-api.open-meteo.com/v1/archive",
    "historical_forecast": "https://historical-forecast-api.open-meteo.com/v1/forecast",
    "previous_runs": "https://previous-runs-api.open-meteo.com/v1/forecast",
    "single_runs": "https://single-runs-api.open-meteo.com/v1/forecast",
}
# Farm centroids: mean of the turbine coordinates in each dataset's static file
# (Hill of Towie: the centroid scripts/benchmark_weather_history.py uses).
SITES = {
    "kelmarsh": (52.4015, -0.9431),
    "penmanshiel": (55.9037, -2.2920),
    "la_haute_borne": (48.4516, 5.5879),
    "hill_of_towie": (57.5058, -3.0684),
}
MODELS = ["best_match", "ecmwf_ifs", "ecmwf_ifs025", "gfs_seamless", "icon_seamless",
          "ukmo_seamless", "meteofrance_seamless", "jma_gsm"]
WIND = ["wind_speed_10m", "wind_speed_80m", "wind_speed_100m"]
LEAD_DAYS = range(1, 8)
PREVIOUS = [f"{v}_previous_day{n}" for v in ("wind_speed_10m", "wind_speed_100m") for n in LEAD_DAYS]
SEARCH_RANGE = (dt.date(2016, 1, 1), dt.date(2025, 6, 1))
SPOT_DAYS = {  # a day of the reference year, then first, middle and last day of the test year
    "kelmarsh": ["2023-06-01", "2024-01-01", "2024-06-01", "2024-12-31"],
    "penmanshiel": ["2023-06-01", "2024-01-01", "2024-06-01", "2024-12-31"],
    "la_haute_borne": ["2016-06-01", "2017-01-01", "2017-06-01", "2017-12-31"],
    "hill_of_towie": ["2019-06-01", "2020-01-01", "2020-06-01", "2020-12-31"],
}
LEAD_CHECK = ("ecmwf_ifs025", dt.date(2026, 6, 3))  # model and valid day, Kelmarsh

_cache: dict[str, dict] = {}


def fetch(endpoint: str, params: dict) -> tuple[str, dict]:
    """GET one Open-Meteo request (cached); returns (URL, JSON or error record)."""
    url = requests.Request("GET", HOSTS[endpoint], params=params).prepare().url
    if url not in _cache:
        time.sleep(0.2)
        r = requests.get(url, timeout=60)
        is_json = r.headers.get("content-type", "").startswith("application/json")
        _cache[url] = r.json() if is_json else {"error": True, "reason": f"HTTP {r.status_code}"}
    return url, _cache[url]


def day_params(site: str, day: dt.date, variables: list[str], model: str) -> dict:
    """Query parameters for one UTC day of *variables* from *model* at *site*."""
    lat, lon = SITES[site]
    return {"latitude": lat, "longitude": lon, "start_date": day.isoformat(),
            "end_date": day.isoformat(), "hourly": ",".join(variables), "models": model,
            "wind_speed_unit": "ms", "timezone": "UTC"}


def run_params(site: str, run: dt.datetime, variables: list[str], model: str) -> dict:
    """Query parameters for the 9-day forecast of *model* initialised at *run* (UTC)."""
    lat, lon = SITES[site]
    return {"latitude": lat, "longitude": lon, "run": run.strftime("%Y-%m-%dT%H:%M"),
            "hourly": ",".join(variables), "models": model, "wind_speed_unit": "ms",
            "timezone": "UTC", "forecast_days": 9}


def summarise(url: str, resp: dict, variables: list[str]) -> dict:
    """Grid cell and number of non-null hours per variable of one response."""
    if resp.get("error"):
        return {"url": url, "error": resp.get("reason")}
    hourly = resp.get("hourly", {})
    return {
        "url": url,
        "grid_cell": [resp.get("latitude"), resp.get("longitude"), resp.get("elevation")],
        "hours_returned": len(hourly.get("time", [])),
        "non_null": {v: sum(x is not None for x in hourly.get(v, [])) for v in variables},
    }


def has_data(endpoint: str, day: dt.date, var: str, variables: list[str], model: str) -> bool:
    """Whether *endpoint* returns any non-null hour of *var* for *day* at Kelmarsh."""
    _, resp = fetch(endpoint, day_params("kelmarsh", day, variables, model))
    return any(x is not None for x in resp.get("hourly", {}).get(var, []))


def first_day(endpoint: str, var: str, variables: list[str], model: str) -> str | None:
    """First day in SEARCH_RANGE with a non-null *var*, by bisection; None if the
    last day has no data either."""
    lo, hi = SEARCH_RANGE
    if not has_data(endpoint, hi, var, variables, model):
        return None
    if has_data(endpoint, lo, var, variables, model):
        return lo.isoformat()
    while (hi - lo).days > 1:  # invariant: no data on lo, data on hi
        mid = lo + (hi - lo) // 2
        if has_data(endpoint, mid, var, variables, model):
            hi = mid
        else:
            lo = mid
    return hi.isoformat()


def single_run(site: str, model: str, run: str) -> dict:
    """Whether the Single Runs API has the run of *model* initialised at *run*
    (UTC, "YYYY-MM-DDTHH:MM") at *site*, with the 10 and 100 m wind it returns."""
    url, resp = fetch("single_runs", run_params(site, dt.datetime.fromisoformat(run),
                                                 ["wind_speed_10m", "wind_speed_100m"], model))
    hourly = resp.get("hourly", {})
    valid = [t for t, x in zip(hourly.get("time", []), hourly.get("wind_speed_100m", [])) if x is not None]
    return {"site": site, "model": model, "run": run,
            **summarise(url, resp, ["wind_speed_10m", "wind_speed_100m"]),
            "valid_time_range_wind_speed_100m": [valid[0], valid[-1]] if valid else None}


def lead_time_check() -> dict:
    """Match the previous_dayN values of one valid day to single runs.

    For every hour and N, the lead times (hours) of the runs (6-hourly, up to
    8 days earlier) that give exactly the previous_dayN value (to 0.005 m/s)
    are recorded. Only hours on the model's native time step can be expected
    to match; the hours between are interpolated.
    """
    model, day = LEAD_CHECK
    var = "wind_speed_100m"
    url, resp = fetch("previous_runs", day_params(
        "kelmarsh", day, [f"{var}_previous_day{n}" for n in LEAD_DAYS], model))
    valid = [dt.datetime.fromisoformat(t) for t in resp["hourly"]["time"]]
    day_start = dt.datetime.combine(day, dt.time())
    runs = {}
    for k in range(1, 4 * 8 + 1):
        init = day_start - dt.timedelta(hours=6 * k)
        run_url, run_resp = fetch("single_runs", run_params("kelmarsh", init, [var], model))
        if not run_resp.get("error"):
            h = run_resp["hourly"]
            runs[init] = (run_url, dict(zip(h["time"], h[var])))
    out = {"valid_day": day.isoformat(), "variable": var, "model": model,
           "previous_runs_url": url, "single_run_urls": [u for u, _ in runs.values()],
           "by_lead_day": {}}
    for n in LEAD_DAYS:
        values = resp["hourly"][f"{var}_previous_day{n}"]
        out["by_lead_day"][f"previous_day{n}"] = {
            t.strftime("%H:%M"): sorted(
                int((t - init).total_seconds() // 3600) for init, (_, r) in runs.items()
                if v is not None and r.get(t.strftime("%Y-%m-%dT%H:%M")) is not None
                and abs(r[t.strftime("%Y-%m-%dT%H:%M")] - v) < 0.005)
            for t, v in zip(valid, values)
        }
    return out


def probe_all(out: dict) -> None:
    """The full probe: first days by bisection, spot checks, single runs, lead times."""
    out.update({"first_day_with_data": [], "spot_checks": [], "single_runs_availability": []})

    for model in MODELS:
        out["first_day_with_data"].append({
            "endpoint": "historical_forecast", "site": "kelmarsh", "model": model,
            "variable": "wind_speed_10m",
            "first_day": first_day("historical_forecast", "wind_speed_10m", WIND, model)})
        for n in (1, 7):
            var = f"wind_speed_10m_previous_day{n}"
            out["first_day_with_data"].append({
                "endpoint": "previous_runs", "site": "kelmarsh", "model": model, "variable": var,
                "first_day": first_day("previous_runs", var, PREVIOUS, model)})

    for site, days in SPOT_DAYS.items():
        for day in map(dt.date.fromisoformat, days):
            url, resp = fetch("archive", day_params(site, day, WIND, "best_match"))
            archive_ws10 = resp.get("hourly", {}).get("wind_speed_10m")
            out["spot_checks"].append({"endpoint": "archive", "site": site, "day": day.isoformat(),
                                       "model": "best_match", **summarise(url, resp, WIND)})
            for model in MODELS:
                url, resp = fetch("historical_forecast", day_params(site, day, WIND, model))
                ws10 = resp.get("hourly", {}).get("wind_speed_10m")
                out["spot_checks"].append({
                    "endpoint": "historical_forecast", "site": site, "day": day.isoformat(),
                    "model": model, **summarise(url, resp, WIND),
                    "wind_speed_10m_equals_archive": bool(ws10) and ws10 == archive_ws10})
                url, resp = fetch("previous_runs", day_params(site, day, PREVIOUS, model))
                out["spot_checks"].append({
                    "endpoint": "previous_runs", "site": site, "day": day.isoformat(),
                    "model": model, **summarise(url, resp, PREVIOUS)})

    for site, model, run in [
        ("kelmarsh", "ecmwf_ifs", "2024-03-13T00:00"),
        ("kelmarsh", "ecmwf_ifs", "2024-03-14T00:00"),
        ("kelmarsh", "ecmwf_ifs", "2024-06-01T06:00"),
        ("kelmarsh", "ecmwf_ifs", "2024-12-31T00:00"),
        ("penmanshiel", "ecmwf_ifs", "2024-06-01T00:00"),
        ("kelmarsh", "gfs_seamless", "2024-06-01T00:00"),
        ("kelmarsh", "icon_seamless", "2024-06-01T00:00"),
        ("kelmarsh", "ukmo_seamless", "2024-06-01T00:00"),
    ]:
        out["single_runs_availability"].append(single_run(site, model, run))

    out["lead_time_check"] = lead_time_check()
    for r in out["first_day_with_data"]:
        print(r)
    print(json.dumps(out["lead_time_check"]["by_lead_day"], indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--runs", nargs="+", metavar="SITE,MODEL,RUN",
                    help="probe only these single runs, e.g. hill_of_towie,ecmwf_ifs,2020-06-01T00:00")
    args = ap.parse_args()

    out = {
        "command": shlex.join(["python", "scripts/probe_forecast_archive.py", *sys.argv[1:]]),
        "checked_on": dt.date.today().isoformat(),
        "endpoints": HOSTS,
        "sites": SITES,
    }
    if args.runs:
        out["single_runs_availability"] = [single_run(*r.split(",")) for r in args.runs]
        for r in out["single_runs_availability"]:
            print(r["site"], r["model"], r["run"], r.get("error") or r["non_null"])
    else:
        probe_all(out)
    out["n_requests"] = len(_cache)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
