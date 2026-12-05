#!/usr/bin/env python3
"""Build the study's hourly SCADA tables: one per farm, all its study years.

For each farm the 10-minute records of every year in src/data/study.py are
pooled, exact repeats of a record are kept once, and the records are averaged
into hours once by scada.hourly_means: the cleaning and hour labels of
docs/data.md, directions averaged on the circle, and a turbine and period that
still occur twice (with different values) dropped. Hours missing any feature
are dropped and nothing is filled. Each turbine's rows end with the last hour
of its last year with a file (2022 for Penmanshiel T01-T10, whose 2023 files
are not used), so no hour is left holding only one year's last record.

Pooling first matters at year ends: the hour labelled 00:00 on 1 January
holds the last period of one year file and the first five of the next. Exact
repeats occur at Hill of Towie, whose monthly files both hold the record that
ends at 00:00 on the first of the month.

- Hill of Towie: hot_loader.load_zip. The direction is the nacelle yaw
  position in every year, so it means the same in training, validation and
  test; the turbines' own wind-direction signal exists only from April 2022
  and is compared with the yaw position in the report.
- Kelmarsh, Penmanshiel: greenbyte_loader.load_records.

Writes data/<farm>/processed/study_hourly.parquet (git-ignored) and
outputs/study/hourly_tables.json: provenance (command, git commit, MD5 of
every input and output file), the 10-minute records read and removed, and per
farm and year the hours present, dropped for a missing feature, per turbine.

Usage (from the repository root, after scripts/download_data.py):
    python scripts/build_hourly_tables.py
"""

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import greenbyte_loader, hot_loader, study  # noqa: E402
from src.data.scada import hourly_means  # noqa: E402

STATIC_FILES = {"kelmarsh": "Kelmarsh_WT_static.csv", "penmanshiel": "Penmanshiel_WT_static.csv"}
HOT_METADATA = "Hill_of_Towie_turbine_metadata.csv"
PRODUCING_SHARE = 0.05  # an hour counts as producing at a mean power of at least 5% of rated


def year_records(farm: str, year: int) -> pd.DataFrame:
    """10-minute records of *farm* for the periods of *year*, in scada.hourly_means'
    input format (Hill of Towie also has actual_wind_direction)."""
    zips = study.scada_zips(farm, year)
    if farm == "hill_of_towie":
        (zip_path,) = zips
        df = hot_loader.load_zip(zip_path)
        return df.rename(columns={"time": "period_end"}).drop(columns="density")
    static = greenbyte_loader.read_static(study.raw_path(farm, STATIC_FILES[farm]))
    return greenbyte_loader.load_records(zips, static, year)


def angle_diff(a: pd.Series, b: pd.Series) -> pd.Series:
    """a - b in degrees, wrapped to [-180, 180)."""
    return (a - b + 180) % 360 - 180


def direction_check(records: pd.DataFrame, rated_mw: float) -> dict | None:
    """Hourly yaw position against the turbines' wind-direction signal, where
    both exist: absolute difference (degrees) in producing and other hours."""
    rec = records.dropna(subset=["actual_wind_direction"])
    if rec.empty:
        return None
    yaw = hourly_means(rec, rated_mw)
    actual = hourly_means(rec.assign(wind_direction=rec["actual_wind_direction"]), rated_mw)
    both = yaw.merge(actual[["TurbID", "time", "wind_direction"]], on=["TurbID", "time"], suffixes=("", "_actual"))
    diff = angle_diff(both["wind_direction_actual"], both["wind_direction"]).abs()
    producing = both["power"] >= PRODUCING_SHARE * rated_mw
    out = {"first_hour": both["time"].min().isoformat(), "n_hours": int(diff.notna().sum())}
    for name, mask in (("producing", producing), ("not_producing", ~producing)):
        d = diff[mask].dropna()
        out[name] = {"n_hours": int(len(d)), "mean_abs_deg": round(float(d.mean()), 2),
                     "median_abs_deg": round(float(d.median()), 2),
                     "share_over_30_deg": round(float((d > 30).mean()), 4)}
    return out


def coverage(averaged: pd.DataFrame, complete: pd.DataFrame, year: int, turbines: list[str]) -> dict:
    """Hours of *year* (by hour label) of *turbines*: with a valid record, dropped
    for a missing feature, and present in the table, overall and per turbine."""
    start = pd.Timestamp(f"{year}-01-01", tz="UTC")
    end = pd.Timestamp(f"{year + 1}-01-01", tz="UTC")
    n_hours = int((end - start) / pd.Timedelta(hours=1))

    def in_year(df):
        return df[(df["time"] >= start) & (df["time"] < end) & df["TurbID"].isin(turbines)]

    present = in_year(complete).groupby("TurbID").size().reindex(turbines, fill_value=0)
    averaged_n = len(in_year(averaged))
    return {
        "hours_in_year": n_hours,
        "turbines": len(turbines),
        "hours_with_a_valid_record": averaged_n,
        "hours_dropped_missing_a_feature": int(averaged_n - present.sum()),
        "hours_present": int(present.sum()),
        "share_present": round(float(present.sum() / (n_hours * len(turbines))), 4),
        "hours_present_per_turbine": {t: int(n) for t, n in present.items()},
    }


def build_farm(farm: str) -> tuple[pd.DataFrame, dict]:
    """The hourly table of *farm* and its report."""
    cfg = study.FARMS[farm]
    rated_mw = cfg["rated_mw"]
    frames, report, turbines = [], {"years": {}}, {}
    for year in cfg["years"]:
        records = year_records(farm, year)
        frames.append(records)
        turbines[year] = sorted(records["TurbID"].unique())
        report["years"][str(year)] = {"records_10min_read": int(len(records))}
        if farm == "hill_of_towie":
            report["years"][str(year)]["yaw_vs_wind_direction"] = direction_check(records.drop_duplicates(), rated_mw)
        print(f"  {farm} {year}: {len(records):,} records", flush=True)

    records = pd.concat(frames, ignore_index=True)
    n_read = len(records)
    records = records.drop_duplicates()
    valid = records.dropna(subset=["period_end", "wind_speed", "power"])
    report["records_10min"] = {
        "read": n_read,
        "exact_repeats_removed": n_read - len(records),
        "with_wind_speed_and_power": int(len(valid)),
        "conflicting_repeats_dropped": int(valid.duplicated(subset=["TurbID", "period_end"], keep=False).sum()),
    }
    averaged = hourly_means(records.drop(columns="actual_wind_direction", errors="ignore"), rated_mw)
    last_year = {t: year for year in cfg["years"] for t in turbines[year]}
    end = averaged["TurbID"].map(lambda t: pd.Timestamp(f"{last_year[t] + 1}-01-01", tz="UTC"))
    averaged = averaged[averaged["time"] < end]
    complete = averaged.dropna().reset_index(drop=True)
    report["hours_missing_each_feature"] = {f: int(n) for f, n in averaged.isna().sum().items() if n}
    report["rows"] = int(len(complete))
    report["period"] = [complete["time"].min().isoformat(), complete["time"].max().isoformat()]
    for year in cfg["years"]:
        report["years"][str(year)]["coverage"] = coverage(averaged, complete, year, turbines[year])
    return complete, report


def main() -> None:
    inputs, outputs, farms = [], [], {}
    for farm in study.FARMS:
        print(f"{farm} ...", flush=True)
        hourly, farms[farm] = build_farm(farm)
        path = study.hourly_path(farm)
        path.parent.mkdir(parents=True, exist_ok=True)
        hourly.to_parquet(path, index=False)
        print(f"  {path.relative_to(PROJECT_ROOT)}: {len(hourly):,} rows", flush=True)
        outputs.append(path)
        inputs += [study.raw_path(f, name) for f, year, name, _, _ in study.FILES
                   if f == farm and (year is not None or name in (HOT_METADATA, *STATIC_FILES.values()))]
    payload = {
        **study.provenance("scripts/build_hourly_tables.py", inputs, outputs),
        "producing_hour": f"mean power at least {PRODUCING_SHARE:.0%} of rated",
        "farms": farms,
    }
    study.write_json(study.OUTPUT_DIR / "hourly_tables.json", payload)
    print(f"saved {(study.OUTPUT_DIR / 'hourly_tables.json').relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
