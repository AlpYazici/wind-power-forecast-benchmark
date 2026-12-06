"""La Haute Borne SCADA to hourly WindFM features.

Source: Mendeley Data vmyg4yp3s8, version 2 (CC BY 4.0), one zip saved as
data/la_haute_borne/raw/la_haute_borne_scada_v2.zip (see docs/data.md).
Turbines: 4 x Senvion MM82 (2.05 MW, 80 m hub), Meuse, France.

The publisher cleaned the 10-minute data before upload, in two variants; the
less filtered "_F99" files are read. Two things are missing, so this farm
cannot be scored with the protocol of scripts/benchmark_measured_history.py (docs/data.md):
- the files keep only records with power > 0 and wind speeds of about
  2.3-17.7 m/s, so calm hours are absent and gaps are frequent;
- there is no wind direction, yaw or outdoor temperature column, so
  wind_direction, temperature and density are left NaN.

Timestamps carry a +01:00 or +02:00 offset, but their clock time is UTC:
read with the offset, the hourly wind matches Open-Meteo's archive wind best
1 h later in winter and 2 h later in summer; read as UTC it matches with
no shift in both seasons, as Kelmarsh's UTC data do
(scripts/check_la_haute_borne.py). The offset is therefore ignored. Where the
offsets were attached, each spring clock change turned 02:00-02:50 into a
second copy of 03:00-03:50; such repeated times are dropped. The files do not
say whether a time is the start or the end of the period; it is read as the
start, because each series begins at 00:00 on 1 January 2013.

Usage (from the repository root):
    python -m src.data.la_haute_borne_loader --year 2016 --out reference.parquet
    python -m src.data.la_haute_borne_loader --year 2017 --out eval.parquet
"""

import argparse
import zipfile
from pathlib import Path

import pandas as pd

from src.data.scada import hourly_means, pressure_from_elevation

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "la_haute_borne"
ZIP_PATH = DATA_DIR / "raw" / "la_haute_borne_scada_v2.zip"
PERIOD = pd.Timedelta(minutes=10)


def read_static(zf: zipfile.ZipFile) -> pd.DataFrame:
    """Turbine table from static-information.csv, indexed by turbine name."""
    name = next(n for n in zf.namelist() if n.endswith("static-information.csv"))
    with zf.open(name) as f:
        static = pd.read_csv(f, sep=";", encoding="utf-8-sig")
    return static.set_index("Wind_turbine_name")


def utc_clock_time(stamps: pd.Series) -> pd.Series:
    """"2017-06-01T12:00:00+02:00" -> 2017-06-01 12:00 UTC (the offset is wrong)."""
    return pd.to_datetime(stamps.str[:19], format="%Y-%m-%dT%H:%M:%S").dt.tz_localize("UTC")


def read_turbine_csv(f, static: pd.DataFrame) -> pd.DataFrame:
    """10-minute records of one turbine file, in the layout hourly_means expects."""
    raw = pd.read_csv(f, usecols=["Date_time", "Wind_turbine_name", "P_avg", "Ws_avg"])
    elevation = raw["Wind_turbine_name"].map(static["Altitude (m)"])
    return pd.DataFrame({
        "period_end": utc_clock_time(raw["Date_time"]) + PERIOD,
        "TurbID": raw["Wind_turbine_name"],
        "wind_speed": raw["Ws_avg"],
        "wind_direction": float("nan"),
        "power": raw["P_avg"] / 1000.0,
        "temperature": float("nan"),
        "pressure": pressure_from_elevation(elevation),
    })


def load_year(zip_path: Path, year: int) -> pd.DataFrame:
    """Hourly table of every turbine for the periods that start in *year* (UTC)."""
    frames = []
    with zipfile.ZipFile(zip_path) as zf:
        static = read_static(zf)
        if static["Rated power (kW)"].nunique() != 1:
            raise ValueError("turbines with different rated power")
        rated_kw = float(static["Rated power (kW)"].iloc[0])
        for name in sorted(n for n in zf.namelist() if n.endswith("_F99.csv")):
            with zf.open(name) as f:
                records = read_turbine_csv(f, static)
            start = records["period_end"] - PERIOD
            frames.append(records[start.dt.year == year])
    return hourly_means(pd.concat(frames, ignore_index=True), rated_kw / 1000.0)


def main() -> None:
    parser = argparse.ArgumentParser(description="La Haute Borne SCADA to hourly parquet.")
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--out", required=True, help="file name under data/la_haute_borne/processed/")
    args = parser.parse_args()
    hourly = load_year(ZIP_PATH, args.year)
    out = DATA_DIR / "processed" / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    hourly.to_parquet(out, index=False)
    print(f"{out}: {len(hourly):,} hourly rows, {hourly['TurbID'].nunique()} turbines, "
          f"{hourly['time'].min()} .. {hourly['time'].max()}")


if __name__ == "__main__":
    main()
