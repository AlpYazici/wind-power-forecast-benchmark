#!/usr/bin/env python3
"""Check the study's SCADA against its analysis weather, training and
validation years only (2017-2023; no test or confirmation hour is read).

1. Power against analysed wind, per turbine and year. Each turbine's
   reference curve is its mean power in 0.5 m/s bins of the analysis
   hub-height wind (the app's power law, weather._hourly_to_windfm) over its
   operating hours of 2017-2021; at Hill of Towie only hours before the
   turbine's AeroUp works. For every year, ratio = sum of measured power /
   sum of the reference curve at the analysed wind, over operating hours;
   also by quarter (farm median), to date any change.
   A step at Hill of Towie after the works is the retrofit; a drift at
   Kelmarsh and Penmanshiel, which had no retrofit, would be a change in the
   turbines, the curtailment or the analysis itself. To tell these apart,
   the same table holds the ratio of the turbine's own wind speed to the
   analysed wind (sum over operating hours): a step in both at every farm
   points at the analysis, a step in power alone at the turbines.
2. SCADA wind direction minus analysed direction at hub height (circular
   mean, operating hours), per turbine and year. Hill of Towie's turbines
   report direction in an uncalibrated "turbine north" frame
   (Hill_of_Towie_data_dictionary.md); a large or changing offset shows how
   far the SCADA direction can be trusted.
3. Hill of Towie only: the share of 10-minute records per month whose power
   set-point (wtc_PowerRef_endvalue, as in fit_power_curve.py) is below the
   rated 2,300 kW, i.e. curtailed or derated, to explain changes in item 1.

Operating hour: mean power at least 5% of rated.

Writes outputs/study/data_checks.json (provenance and both tables).

Usage (from the repository root, after build_hourly_tables.py and fetch_weather.py):
    python scripts/check_study_data.py
"""

import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.weather import open_meteo as weather  # noqa: E402
from src.data import study  # noqa: E402

REFERENCE_YEARS = range(2017, 2022)
BIN_MS = 0.5
OPERATING_SHARE = 0.05
AEROUP_FILE = "Hill_of_Towie_AeroUp_install_dates.csv"
HOT_RATED_KW = 2300


def hub_weather(analysis: pd.DataFrame, hub: float) -> pd.DataFrame:
    """Analysis wind speed and direction at *hub* m, by the app's method
    (weather._hourly_to_windfm: power law through 10 and 80 m)."""
    hub_df = weather._hourly_to_windfm({"hourly": analysis}, hub)
    return hub_df[["time", "wind_speed", "wind_direction"]].rename(
        columns={"wind_speed": "wind_hub", "wind_direction": "direction_hub"})


def circular_mean_deg(angles: pd.Series) -> float:
    rad = np.deg2rad(angles)
    return float((np.rad2deg(np.arctan2(np.sin(rad).mean(), np.cos(rad).mean())) + 180) % 360 - 180)


def farm_checks(farm: str, works_start: dict) -> dict:
    """Checks 1 and 2 for every turbine and year of *farm* up to 2023."""
    cfg = study.FARMS[farm]
    analysis = study.read_analysis(farm)
    table = study.read_hourly(farm)
    table = table[table["time"] < study.ANALYSIS_INPUT_END]
    ratio, quarterly, wind_ratio, offset = {}, {}, {}, {}
    for turbine, g in table.groupby("TurbID"):
        hub = hub_weather(analysis, cfg["hub_heights_m"][turbine])
        d = g.merge(hub, on="time")
        d = d[d["power"] >= OPERATING_SHARE * cfg["rated_mw"]].assign(year=d["time"].dt.year)
        ref = d[d["year"].isin(REFERENCE_YEARS)]
        if turbine in works_start:
            ref = ref[ref["time"] < works_start[turbine]]
        bins = np.floor(d["wind_hub"] / BIN_MS)
        curve = ref.groupby(np.floor(ref["wind_hub"] / BIN_MS))["power"].mean()
        d = d.assign(expected=bins.map(curve)).dropna(subset=["expected"])
        ratio[turbine] = {str(y): round(float(y_d["power"].sum() / y_d["expected"].sum()), 4)
                          for y, y_d in d.groupby("year")}
        quarter = d["year"].astype(str) + "Q" + d["time"].dt.quarter.astype(str)
        quarterly[turbine] = {q: float(q_d["power"].sum() / q_d["expected"].sum()) for q, q_d in d.groupby(quarter)}
        wind_ratio[turbine] = {str(y): round(float(y_d["wind_speed"].sum() / y_d["wind_hub"].sum()), 4)
                               for y, y_d in d.groupby("year")}
        diff = (d["wind_direction"] - d["direction_hub"] + 180) % 360 - 180
        offset[turbine] = {str(y): round(circular_mean_deg(diff[d["year"] == y]), 1) for y in sorted(d["year"].unique())}

    def farm_median(per_turbine: dict) -> dict:
        years = sorted({y for v in per_turbine.values() for y in v})
        return {y: round(float(np.median([v[y] for v in per_turbine.values() if y in v])), 4) for y in years}

    return {"power_vs_reference_curve": {"farm_median": farm_median(ratio),
                                         "farm_median_by_quarter": farm_median(quarterly), "per_turbine": ratio},
            "scada_wind_over_analysis_wind": {"farm_median": farm_median(wind_ratio), "per_turbine": wind_ratio},
            "direction_minus_analysis_deg": {"farm_median": farm_median(offset), "per_turbine": offset}}


def setpoint_below_rated(zip_path: Path) -> dict:
    """Per month of a Hill of Towie zip: share of 10-minute records whose power
    set-point at the end of the period is below rated."""
    out = {}
    with zipfile.ZipFile(zip_path) as zf:
        for name in sorted(zf.namelist()):
            if m := re.search(r"tblSCTurbine_(\d{4})_(\d{2})\.csv$", name):
                ref = pd.read_csv(zf.open(name), usecols=["wtc_PowerRef_endvalue"])["wtc_PowerRef_endvalue"].dropna()
                out[f"{m.group(1)}-{m.group(2)}"] = round(float((ref < HOT_RATED_KW).mean()), 4)
    return out


def main() -> None:
    dates = pd.read_csv(study.raw_path("hill_of_towie", AEROUP_FILE))
    works_start = dict(zip(dates["Turbine"], pd.to_datetime(dates["First date of AeroUp works"], utc=True)))
    farms = {farm: farm_checks(farm, works_start if farm == "hill_of_towie" else {}) for farm in study.FARMS}
    hot_zips = [z for y in study.FARMS["hill_of_towie"]["years"] if y < study.ANALYSIS_INPUT_END.year
                for z in study.scada_zips("hill_of_towie", y)]
    setpoint = {k: v for z in hot_zips for k, v in setpoint_below_rated(z).items()}
    inputs = [study.hourly_path(f) for f in study.FARMS] + [study.raw_path("hill_of_towie", AEROUP_FILE)] + hot_zips
    inputs += [study.analysis_path(f, y) for f, cfg in study.FARMS.items() for y in cfg["years"]
               if pd.Timestamp(f"{y}-01-01", tz="UTC") < study.ANALYSIS_INPUT_END]
    payload = {
        **study.provenance("scripts/check_study_data.py", inputs, []),
        "years": [2017, 2023],
        "reference_years": [REFERENCE_YEARS[0], REFERENCE_YEARS[-1]],
        "operating_hour": f"mean power at least {OPERATING_SHARE:.0%} of rated",
        "bin_ms": BIN_MS,
        "farms": farms,
        "hill_of_towie_share_of_records_with_setpoint_below_rated": setpoint,
    }
    study.write_json(study.OUTPUT_DIR / "data_checks.json", payload)
    for farm, r in farms.items():
        print(farm, "power / reference curve:", r["power_vs_reference_curve"]["farm_median"])
        print(farm, "SCADA wind / analysis wind:", r["scada_wind_over_analysis_wind"]["farm_median"])
        print(farm, "direction - analysis (deg):", r["direction_minus_analysis_deg"]["farm_median"])


if __name__ == "__main__":
    main()
