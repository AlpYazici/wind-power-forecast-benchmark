"""
Open-Meteo Weather API Client — hub-height weather in WindFM's format.

Converts Open-Meteo hourly answers (archive, analysis or issued runs) to the
WindFM 6-feature format, with hub-height wind extrapolation and air density
calculation (_hourly_to_windfm), and fetches the historical archive that the
app-pipeline backtest (scripts/benchmark_weather_history.py) reads.

Endpoint (no API key required):
- Historical: https://archive-api.open-meteo.com/v1/archive
"""

import math
import logging
from functools import lru_cache

import numpy as np
import pandas as pd
import requests

from src.data.scada import R_D

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
HOURLY_VARIABLES = [
    "wind_speed_10m", "wind_speed_80m",
    "wind_direction_10m", "wind_direction_80m",
    "temperature_2m", "surface_pressure",
]

# Reference heights for wind shear calculation (metres)
H_REF_LOW = 10.0
H_REF_HIGH = 80.0

# API base URLs
URL_HISTORICAL = "https://archive-api.open-meteo.com/v1/archive"

# Cache: LRU with max 64 entries. The _bucket argument of
# _fetch_historical_cached is part of the cache key; scripts/benchmark_weather_history.py
# passes 0.
_CACHE_MAXSIZE = 64


# ---------------------------------------------------------------------------
# Low-level HTTP helpers
# ---------------------------------------------------------------------------
def _get_json(url: str, params: dict, timeout: int = 30) -> dict:
    """Perform a GET request and return the JSON response.

    Raises ``requests.HTTPError`` on non-2xx status codes and
    ``ValueError`` if the response body cannot be decoded as JSON.
    """
    resp = requests.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    # Open-Meteo returns errors inside the JSON body in some cases
    if "error" in data and data["error"]:
        reason = data.get("reason", "unknown error")
        raise ValueError(f"Open-Meteo API error: {reason}")
    return data


# ---------------------------------------------------------------------------
# Wind extrapolation & air density
# ---------------------------------------------------------------------------
def wind_shear_exponent(v_10: np.ndarray, v_80: np.ndarray) -> np.ndarray:
    """Calculate the empirical wind shear exponent (alpha).

    alpha = ln(v_80 / v_10) / ln(80 / 10)

    Where both speeds are <= 0 or identical, a default alpha of 1/7 (0.143)
    is used, which is the commonly accepted value over open terrain.
    """
    alpha_default = 1.0 / 7.0
    v_10 = np.asarray(v_10, dtype=np.float64)
    v_80 = np.asarray(v_80, dtype=np.float64)

    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = v_80 / v_10
        alpha = np.log(ratio) / math.log(H_REF_HIGH / H_REF_LOW)

    # Replace NaN/inf with default (occurs when v_10 == 0 or ratio <= 0)
    bad = ~np.isfinite(alpha) | (v_10 <= 0) | (v_80 <= 0)
    alpha[bad] = alpha_default
    return alpha


def extrapolate_wind(
    v_ref: np.ndarray,
    h_ref: float,
    h_hub: float,
    alpha: np.ndarray,
) -> np.ndarray:
    """Power-law hub-height wind extrapolation.

    v_hub = v_ref * (h_hub / h_ref) ^ alpha
    """
    v_ref = np.asarray(v_ref, dtype=np.float64)
    alpha = np.asarray(alpha, dtype=np.float64)
    return v_ref * (h_hub / h_ref) ** alpha


def air_density(pressure_hpa: np.ndarray, temperature_c: np.ndarray) -> np.ndarray:
    """Compute air density (kg/m^3) from pressure and temperature.

    density = (pressure_hPa * 100) / (R_d * (T_C + 273.15))
    """
    p = np.asarray(pressure_hpa, dtype=np.float64)
    t = np.asarray(temperature_c, dtype=np.float64)
    return (p * 100.0) / (R_D * (t + 273.15))


# ---------------------------------------------------------------------------
# Historical weather
# ---------------------------------------------------------------------------
@lru_cache(maxsize=_CACHE_MAXSIZE)
def _fetch_historical_cached(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    _bucket: int,
) -> dict:
    """Cached wrapper around the Open-Meteo Historical API (the archive weather
    of the app-pipeline backtest, scripts/benchmark_weather_history.py)."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": ",".join(HOURLY_VARIABLES),
        "wind_speed_unit": "ms",
        "timezone": "UTC",
    }
    return _get_json(URL_HISTORICAL, params)


# ---------------------------------------------------------------------------
# Internal: convert hourly JSON to WindFM DataFrame
# ---------------------------------------------------------------------------
def _hourly_to_windfm(data: dict, hub_height: float) -> pd.DataFrame:
    """Convert Open-Meteo hourly JSON response to WindFM DataFrame.

    Steps:
    1. Parse timestamps as UTC.
    2. Compute wind shear exponent alpha from 10 m and 80 m wind speeds.
    3. Extrapolate wind speed to hub height via power law.
    4. Interpolate wind direction between 10 m and 80 m using hub height.
    5. Convert temperature to Kelvin, pressure to Pascals.
    6. Compute air density.
    7. Set power to NaN (to be filled later by synthetic generation).
    """
    hourly = data["hourly"]

    time = pd.to_datetime(hourly["time"], utc=True)

    v10 = np.array(hourly["wind_speed_10m"], dtype=np.float64)
    v80 = np.array(hourly["wind_speed_80m"], dtype=np.float64)
    dir10 = np.array(hourly["wind_direction_10m"], dtype=np.float64)
    dir80 = np.array(hourly["wind_direction_80m"], dtype=np.float64)
    temp_c = np.array(hourly["temperature_2m"], dtype=np.float64)
    # Open-Meteo returns surface pressure in hPa
    pressure_hpa = np.array(hourly["surface_pressure"], dtype=np.float64)

    # Wind shear exponent and hub-height extrapolation
    alpha = wind_shear_exponent(v10, v80)

    if hub_height == H_REF_HIGH:
        wind_speed = v80.copy()
    elif hub_height == H_REF_LOW:
        wind_speed = v10.copy()
    else:
        wind_speed = extrapolate_wind(v10, H_REF_LOW, hub_height, alpha)

    # Interpolate wind direction: linear weight between 10 m and 80 m
    if hub_height <= H_REF_LOW:
        wind_dir = dir10.copy()
    elif hub_height >= H_REF_HIGH:
        wind_dir = dir80.copy()
    else:
        weight = (hub_height - H_REF_LOW) / (H_REF_HIGH - H_REF_LOW)
        # Circular interpolation of angles
        wind_dir = _circular_interp(dir10, dir80, weight)

    # Unit conversions
    temperature_k = temp_c + 273.15
    pressure_pa = pressure_hpa * 100.0
    rho = air_density(pressure_hpa, temp_c)

    df = pd.DataFrame({
        "time": time,
        "wind_speed": wind_speed,
        "wind_direction": wind_dir,
        "power": np.nan,
        "density": rho,
        "temperature": temperature_k,
        "pressure": pressure_pa,
    })

    return df


def _circular_interp(
    angle_a: np.ndarray,
    angle_b: np.ndarray,
    weight: float,
) -> np.ndarray:
    """Linearly interpolate between two angle arrays (in degrees).

    Uses the shortest-arc method so that e.g. 350 → 10 interpolates through
    0 rather than going the long way around.
    """
    a = np.deg2rad(angle_a)
    b = np.deg2rad(angle_b)
    sin_interp = (1 - weight) * np.sin(a) + weight * np.sin(b)
    cos_interp = (1 - weight) * np.cos(a) + weight * np.cos(b)
    return np.rad2deg(np.arctan2(sin_interp, cos_interp)) % 360
