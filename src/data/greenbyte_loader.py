"""Kelmarsh and Penmanshiel SCADA to hourly WindFM features.

Sources (CC BY 4.0, see docs/data.md): "Kelmarsh wind farm data" (Zenodo record
16807551) and "Penmanshiel wind farm data" (Zenodo record 16807304).
Kelmarsh: 6 x Senvion MM92 (2.05 MW), Northamptonshire, England.
Penmanshiel: 14 x Senvion MM82 (2.05 MW), Scottish Borders; the 2024 data
cover only T11-T15.

Both are Greenbyte exports: a zip per year holding one
"Turbine_Data_<Farm>_<n>_<from>_-_<to>_<id>.csv" per turbine. Each CSV starts
with "#" comment lines, the last of which is the header ("# Date and time,...").
The rows are 10-minute periods in UTC, stamped with the start of the period
(each year runs from 00:00 on 1 January to 23:50 on 31 December). The 2023 and
2024 files repeat every timestamp about 40 times; all repeats but one are empty
in the columns read here and are dropped like any record without wind speed
or power.

Columns used: Wind speed (m/s), Wind direction (°), Power (kW) and Nacelle
ambient temperature (°C). Pressure is the standard-atmosphere value at each
turbine's elevation from the farm's *_WT_static.csv. Turbine IDs are that
file's "Alternative Title" (KWF1-KWF6, T01-T15). Hours missing any feature are
dropped, as in hot_loader.py.

Usage (from the repository root):
    python -m src.data.greenbyte_loader kelmarsh --year 2023 \
        --zips data/kelmarsh/raw/Kelmarsh_SCADA_2023_5961.zip --out reference.parquet
"""

import argparse
import csv
import io
import zipfile
from pathlib import Path

import pandas as pd

from src.data.scada import hourly_means, pressure_from_elevation

DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
STATIC_FILES = {
    "kelmarsh": "Kelmarsh_WT_static.csv",
    "penmanshiel": "Penmanshiel_WT_static.csv",
}
COLUMNS = {
    "Date and time": "start",
    "Wind speed (m/s)": "wind_speed",
    "Wind direction (°)": "wind_direction",
    "Power (kW)": "power",
    "Nacelle ambient temperature (°C)": "temperature",
}
PERIOD = pd.Timedelta(minutes=10)


def read_static(path: Path) -> pd.DataFrame:
    """Turbine table of a *_WT_static.csv, indexed by "Title" (e.g. "Kelmarsh 1")."""
    static = pd.read_csv(path, encoding="utf-8-sig").dropna(subset=["Title"])
    return static.set_index("Title")


def read_turbine_csv(f) -> pd.DataFrame:
    """The COLUMNS of one Greenbyte turbine CSV (binary file object), renamed."""
    text = io.TextIOWrapper(f, encoding="utf-8")
    for line in text:
        if line.startswith("# Date and time"):
            names = next(csv.reader([line[2:]]))
            break
    else:
        raise ValueError("no '# Date and time' header line")
    df = pd.read_csv(text, names=names, usecols=list(COLUMNS)).rename(columns=COLUMNS)
    df = df.dropna(subset=["wind_speed", "wind_direction", "power", "temperature"], how="all")
    df["start"] = pd.to_datetime(df["start"], utc=True, format="%Y-%m-%d %H:%M:%S")
    return df


def rated_mw(static: pd.DataFrame) -> float:
    """The turbines' common rated power in MW."""
    if static["Rated power (kW)"].nunique() != 1:
        raise ValueError("turbines with different rated power")
    return float(static["Rated power (kW)"].iloc[0]) / 1000.0


def load_records(zip_paths: list[Path], static: pd.DataFrame, year: int) -> pd.DataFrame:
    """10-minute records of every turbine in *static* for the periods starting in
    *year*, in the input format of scada.hourly_means."""
    prefixes = {f"Turbine_Data_{title.replace(' ', '_')}_": title for title in static.index}
    frames = []
    for zip_path in zip_paths:
        with zipfile.ZipFile(zip_path) as zf:
            for name in sorted(n for n in zf.namelist() if Path(n).name.startswith("Turbine_Data_")):
                titles = [t for prefix, t in prefixes.items() if Path(name).name.startswith(prefix)]
                if len(titles) != 1:
                    raise ValueError(f"{name}: no single turbine in the static file matches")
                with zf.open(name) as f:
                    df = read_turbine_csv(f)
                df = df[df["start"].dt.year == year]
                turbine = static.loc[titles[0]]
                frames.append(pd.DataFrame({
                    "period_end": df["start"] + PERIOD,
                    "TurbID": turbine["Alternative Title"],
                    "wind_speed": df["wind_speed"],
                    "wind_direction": df["wind_direction"],
                    "power": df["power"] / 1000.0,
                    "temperature": df["temperature"] + 273.15,
                    "pressure": pressure_from_elevation(turbine["Elevation (m)"]),
                }))
    return pd.concat(frames, ignore_index=True)


def load_year(zip_paths: list[Path], static: pd.DataFrame, year: int) -> pd.DataFrame:
    """Hourly table of every turbine in *static* for the periods starting in *year*."""
    hourly = hourly_means(load_records(zip_paths, static, year), rated_mw(static))
    return hourly.dropna().reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Greenbyte SCADA year zips to hourly parquet.")
    parser.add_argument("farm", choices=sorted(STATIC_FILES))
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--zips", nargs="+", type=Path, required=True)
    parser.add_argument("--out", required=True, help="file name under data/<farm>/processed/")
    args = parser.parse_args()
    static = read_static(DATA_ROOT / args.farm / "raw" / STATIC_FILES[args.farm])
    hourly = load_year(args.zips, static, args.year)
    out = DATA_ROOT / args.farm / "processed" / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    hourly.to_parquet(out, index=False)
    print(f"{out}: {len(hourly):,} hourly rows, {hourly['TurbID'].nunique()} turbines, "
          f"{hourly['time'].min()} .. {hourly['time'].max()}")


if __name__ == "__main__":
    main()
