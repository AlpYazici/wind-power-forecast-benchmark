"""Steps shared by the SCADA loaders: 10-minute records to hourly WindFM features.

The output matches src/data/hot_loader.py: one row per turbine and hour with
columns TurbID, time (UTC), wind_speed (m/s), wind_direction (degrees),
power (MW), density (kg/m3), temperature (K) and pressure (Pa).

This module is also the one home of WINDFM_FEATURES (WindFM's input column
order), R_D and pressure_from_elevation, which the other loaders, the
weather client and src/benchmark/weather_history.py import from here.
"""

import numpy as np
import pandas as pd

WINDFM_FEATURES = ["wind_speed", "wind_direction", "power", "density", "temperature", "pressure"]
R_D = 287.05  # gas constant of dry air, J/(kg K)


def pressure_from_elevation(elevation_m: float) -> float:
    """Standard-atmosphere pressure in Pa at *elevation_m* (barometric formula)."""
    return 101325.0 * (1 - 2.25577e-5 * elevation_m) ** 5.25588


def hourly_means(records: pd.DataFrame, rated_mw: float) -> pd.DataFrame:
    """Average 10-minute records into hours, per turbine.

    *records* has one row per turbine and 10-minute period, with columns
    period_end (tz-aware end of the period), TurbID, wind_speed, wind_direction,
    power (MW), temperature (K) and pressure (Pa).

    Cleaning as in hot_loader.py: records without wind speed or power are
    dropped, power is clipped to [0, rated_mw] and wind speeds outside
    0-40 m/s are dropped. Status, downtime and curtailment are not filtered.
    In addition, records whose turbine and period occur more than once are
    all dropped, since nothing tells which one is right.
    Hour H holds the periods that end at H:00 to H:50, the Hill of Towie
    convention. Directions are averaged as unit vectors, everything else
    arithmetically, skipping missing values. An hour exists only if at least
    one record of it is valid; nothing is filled in. A feature with no valid
    value in an hour is NaN.
    """
    df = records.dropna(subset=["period_end", "wind_speed", "power"])
    df = df[~df.duplicated(subset=["TurbID", "period_end"], keep=False)]
    df = df[df["wind_speed"].between(0, 40)].copy()
    df["power"] = df["power"].clip(lower=0, upper=rated_mw)
    df["density"] = df["pressure"] / (R_D * df["temperature"])
    df["time"] = df["period_end"].dt.tz_convert("UTC").dt.floor("h")
    rad = np.deg2rad(df["wind_direction"])
    df["dir_sin"], df["dir_cos"] = np.sin(rad), np.cos(rad)

    hourly = (
        df.groupby(["TurbID", "time"])[
            ["wind_speed", "dir_sin", "dir_cos", "power", "density", "temperature", "pressure"]
        ]
        .mean()
        .reset_index()
    )
    hourly["wind_direction"] = np.rad2deg(np.arctan2(hourly["dir_sin"], hourly["dir_cos"])) % 360
    return hourly[["TurbID", "time", *WINDFM_FEATURES]]
