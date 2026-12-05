#!/usr/bin/env python3
"""Check the La Haute Borne SCADA against Open-Meteo archive wind.

1. Which clock the timestamps are on. Each 10-minute record carries a +01:00
   or +02:00 offset. The farm-mean hourly wind speed of 2016-2017 is
   correlated with the archive 100 m wind at lags of -3..+3 h, separately for
   winter (Nov-Feb, offset +01:00) and summer (May-Aug, offset +02:00),
   reading the stamps two ways: with the offset, and as UTC clock time.
   Kelmarsh's reference year (Greenbyte data stated to be UTC) shows where
   the peak lies when the clock is right. A lag of +k pairs the SCADA hour
   with the archive hour k hours later. Hours are built as in src/data/scada.py.
2. What weather the missing hours had: per turbine, the archive wind in the
   hours of the test year (2017) that are present in the hourly table and in
   those that are absent.

Usage (from the repository root, after building data/kelmarsh/processed/reference.parquet
and data/la_haute_borne/processed/eval.parquet):
    python scripts/check_la_haute_borne.py --out outputs/evaluation/farm_data/la_haute_borne_checks.json
"""

import argparse
import json
import shlex
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.la_haute_borne_loader import PERIOD, ZIP_PATH, utc_clock_time  # noqa: E402

ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
SITES = {  # centroid of the static file, period
    "la_haute_borne": ((48.4516, 5.5879), "2016-01-01", "2017-12-31"),
    "kelmarsh": ((52.4015, -0.9431), "2023-01-01", "2023-12-31"),
}
SEASONS = {"winter_nov_feb": [11, 12, 1, 2], "summer_may_aug": [5, 6, 7, 8]}
LAGS = range(-3, 4)


def archive_wind(site: str) -> tuple[str, pd.Series]:
    """Request URL and hourly 100 m wind speed (m/s, UTC index) of the
    Open-Meteo archive at *site* over its period in SITES."""
    (lat, lon), start, end = SITES[site]
    params = {"latitude": lat, "longitude": lon, "start_date": start, "end_date": end,
              "hourly": "wind_speed_100m", "wind_speed_unit": "ms", "timezone": "UTC"}
    r = requests.get(ARCHIVE, params=params, timeout=120)
    r.raise_for_status()
    h = r.json()["hourly"]
    return r.url, pd.Series(h["wind_speed_100m"], index=pd.to_datetime(h["time"]).tz_localize("UTC"))


def lag_correlations(scada: pd.Series, archive: pd.Series) -> dict:
    """Per season, the correlation of the hourly SCADA wind with the archive
    wind shifted by each lag in LAGS (hours), and the best lag."""
    out = {}
    for season, months in SEASONS.items():
        s = scada[scada.index.month.isin(months)]
        corr = {}
        for lag in LAGS:
            a = archive.reindex(s.index + pd.Timedelta(hours=lag)).to_numpy()
            ok = ~np.isnan(a)
            corr[f"{lag:+d}h"] = round(float(np.corrcoef(s.to_numpy()[ok], a[ok])[0, 1]), 4)
        out[season] = {"hours": int(len(s)), "correlation_by_lag": corr,
                       "best_lag": max(corr, key=corr.get)}
    return out


def lhb_hourly_wind(with_offset: bool) -> pd.Series:
    """Farm-mean hourly wind speed of the _F99 files, 2016-2017."""
    frames = []
    with zipfile.ZipFile(ZIP_PATH) as zf:
        for name in sorted(n for n in zf.namelist() if n.endswith("_F99.csv")):
            with zf.open(name) as f:
                df = pd.read_csv(f, usecols=["Date_time", "Ws_avg"])
            start = (pd.to_datetime(df["Date_time"], utc=True, format="ISO8601") if with_offset
                     else utc_clock_time(df["Date_time"]))
            keep = ~start.duplicated(keep=False)
            frames.append(pd.DataFrame({"time": (start[keep] + PERIOD).dt.floor("h"),
                                        "ws": df.loc[keep, "Ws_avg"]}))
    hourly = pd.concat(frames).groupby("time")["ws"].mean()
    return hourly[(hourly.index >= "2016-01-01") & (hourly.index < "2018-01-01")]


def missing_hours_wind(table: pd.DataFrame, archive: pd.Series) -> dict:
    """Archive wind in the hours of the test year present in and absent from *table*."""
    year = archive[(archive.index >= "2017-01-01") & (archive.index < "2018-01-01")]
    out = {}
    for turbine, g in table.groupby("TurbID"):
        present = year.index.isin(g["time"])
        out[turbine] = {
            "hours_present": int(present.sum()),
            "hours_absent": int((~present).sum()),
            "mean_wind_present_m_s": round(float(year[present].mean()), 2),
            "mean_wind_absent_m_s": round(float(year[~present].mean()), 2),
            "share_below_4_m_s_present": round(float((year[present] < 4).mean()), 3),
            "share_below_4_m_s_absent": round(float((year[~present] < 4).mean()), 3),
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    lhb_url, lhb_archive = archive_wind("la_haute_borne")
    kel_url, kel_archive = archive_wind("kelmarsh")
    kelmarsh = pd.read_parquet(ROOT / "data" / "kelmarsh" / "processed" / "reference.parquet")
    lhb_2017 = pd.read_parquet(ROOT / "data" / "la_haute_borne" / "processed" / "eval.parquet")
    out = {
        "command": shlex.join(["python", "scripts/check_la_haute_borne.py", *sys.argv[1:]]),
        "archive_requests": [lhb_url, kel_url],
        "la_haute_borne_with_offset": lag_correlations(lhb_hourly_wind(True), lhb_archive),
        "la_haute_borne_clock_time_as_utc": lag_correlations(lhb_hourly_wind(False), lhb_archive),
        "kelmarsh_2023_utc": lag_correlations(kelmarsh.groupby("time")["wind_speed"].mean(),
                                              kel_archive),
        "la_haute_borne_2017_archive_wind_in_present_and_absent_hours":
            missing_hours_wind(lhb_2017, lhb_archive),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    for key in list(out)[2:5]:
        print(key, {s: v["best_lag"] for s, v in out[key].items()})


if __name__ == "__main__":
    main()
