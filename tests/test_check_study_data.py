"""scripts/check_study_data.py on synthetic tables, weather and zips."""

import importlib.util
import tempfile
import zipfile
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_study_data", ROOT / "scripts" / "check_study_data.py")
csd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(csd)
study = csd.study


def test_circular_mean_wraps():
    assert np.isclose(csd.circular_mean_deg(pd.Series([350.0, 10.0])), 0.0, atol=1e-9)
    assert np.isclose(csd.circular_mean_deg(pd.Series([170.0, -170.0])), -180.0)


def test_setpoint_share_per_month():
    with tempfile.TemporaryDirectory() as d:
        zp = Path(d) / "2022.zip"
        with zipfile.ZipFile(zp, "w") as zf:
            zf.writestr("tblSCTurbine_2022_09.csv", "TimeStamp,wtc_PowerRef_endvalue\na,2300\nb,1000\nc,2300\nd,2300\n")
            zf.writestr("tblSCTurbine_2022_10.csv", "TimeStamp,wtc_PowerRef_endvalue\na,2300\nb,\n")
            zf.writestr("tblSCTurGrid_2022_09.csv", "TimeStamp,wtc_ActPower_mean\na,1\n")
        assert csd.setpoint_below_rated(zp) == {"2022-09": 0.25, "2022-10": 0.0}


@pytest.fixture
def synthetic_farm():
    """One turbine at 59 m, 2017-2023: power follows the analysed wind, with
    power 10% lower from the first works day (2022-07-01) and direction 20 deg
    clockwise of the analysis."""
    times = pd.date_range("2017-01-01", "2023-12-31 23:00", freq="h", tz="UTC")
    rng = np.random.default_rng(0)
    v10 = rng.uniform(2, 12, len(times))
    analysis = pd.DataFrame({"time": times, "wind_speed_10m": v10, "wind_speed_80m": v10 * 1.3,
                             "wind_direction_10m": 200.0, "wind_direction_80m": 200.0,
                             "temperature_2m": 10.0, "surface_pressure": 1000.0})
    hub = csd.hub_weather(analysis, 59.0)
    power = np.clip((hub["wind_hub"] / 12) ** 3, 0, 1) * 2.3
    works = pd.Timestamp("2022-07-01", tz="UTC")
    power = np.where(times >= works, 0.9 * power, power)
    table = pd.DataFrame({"TurbID": "T01", "time": times, "wind_speed": hub["wind_hub"] * 1.05,
                          "wind_direction": 220.0, "power": power})
    cfg = {"rated_mw": 2.3, "hub_heights_m": {"T01": 59.0}}
    with mock.patch.dict(study.FARMS, {"synthetic": cfg}), \
            mock.patch.object(study, "read_analysis", lambda farm: analysis), \
            mock.patch.object(study, "read_hourly", lambda farm: table):
        yield works


def test_hub_weather_is_the_app_conversion():
    analysis = pd.DataFrame({"time": pd.date_range("2020-01-01", periods=2, freq="h", tz="UTC"),
                             "wind_speed_10m": [5.0, 6.0], "wind_speed_80m": [7.0, 6.0],
                             "wind_direction_10m": [350.0, 90.0], "wind_direction_80m": [10.0, 90.0],
                             "temperature_2m": [10.0, 10.0], "surface_pressure": [1000.0, 1000.0]})
    hub = csd.hub_weather(analysis, 80.0)
    np.testing.assert_allclose(hub["wind_hub"], [7.0, 6.0])
    np.testing.assert_allclose(hub["direction_hub"], [10.0, 90.0])


def test_farm_checks(synthetic_farm):
    out = csd.farm_checks("synthetic", {"T01": synthetic_farm})
    ratio = out["power_vs_reference_curve"]["per_turbine"]["T01"]
    assert all(abs(ratio[str(y)] - 1) < 0.01 for y in range(2017, 2022))
    assert abs(ratio["2023"] - 0.9) < 0.01 and 0.9 < ratio["2022"] < 1.0
    assert out["scada_wind_over_analysis_wind"]["farm_median"]["2019"] == pytest.approx(1.05, abs=1e-3)
    assert out["direction_minus_analysis_deg"]["per_turbine"]["T01"]["2020"] == pytest.approx(20.0)
