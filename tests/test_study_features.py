"""src/study/features.py: weather and SCADA inputs of a window and the leakage
guards of docs/study_protocol.md (synthetic data only)."""

from unittest import mock

import numpy as np
import pandas as pd
import pytest

from src.data import study
from src.study import features as F

H = pd.Timedelta(hours=1)
FARM, TURBINE = "kelmarsh", "KWF1"


def weather_answer(times, seed):
    rng = np.random.default_rng(seed)
    n = len(times)
    hourly = {"time": pd.DatetimeIndex(times).strftime("%Y-%m-%dT%H:%M").tolist()}
    for v in study.WEATHER_VARIABLES:
        if "speed" in v or "gust" in v:
            hourly[v] = rng.uniform(1, 15, n).tolist()
        elif "direction" in v:
            hourly[v] = rng.uniform(0, 360, n).tolist()
        elif v == "temperature_2m":
            hourly[v] = rng.uniform(-5, 25, n).tolist()
        else:
            hourly[v] = rng.uniform(980, 1030, n).tolist()
    return {"hourly": hourly}


class Synthetic:
    """A one-turbine farm: hourly SCADA, analysis and issued runs that tests can edit."""

    def __init__(self):
        times = pd.date_range("2022-06-01", "2024-12-31 23:00", freq="h", tz="UTC")
        rng = np.random.default_rng(1)
        self.table = pd.DataFrame({"TurbID": TURBINE, "time": times, "wind_speed": rng.uniform(0, 20, len(times)),
                                   "wind_direction": rng.uniform(0, 360, len(times)),
                                   "power": rng.uniform(0, 2.05, len(times)), "density": 1.2,
                                   "temperature": 280.0, "pressure": 1e5})
        analysis_times = times[times < study.ANALYSIS_INPUT_END]
        self.analysis = study.weather_frame(weather_answer(analysis_times, 2))
        self.runs = {}

    def run(self, farm, init):
        if init not in self.runs:
            self.runs[init] = weather_answer(pd.date_range(init, periods=240, freq="h"), init.value % 1000)
        return self.runs[init]


@pytest.fixture
def data():
    syn = Synthetic()
    for f in (F.analysis_table, F._scada, F.fitted_bins):
        f.cache_clear()
    with mock.patch.object(study, "read_hourly", lambda farm: syn.table.copy()), \
            mock.patch.object(study, "read_analysis", lambda farm: syn.analysis.copy()), \
            mock.patch.object(study, "read_run", syn.run):
        yield syn
    for f in (F.analysis_table, F._scada, F.fitted_bins):
        f.cache_clear()


def window(split, origin, init=None):
    return pd.DataFrame({"farm": [FARM], "turbine": [TURBINE], "split": [split],
                         "origin": [pd.Timestamp(origin, tz="UTC")],
                         "nwp_init": pd.Series([init], dtype="datetime64[us, UTC]")})


def test_weather_start_of_analysis_windows_is_the_latest_00_or_12_utc_7_h_before():
    w = pd.concat([window("validation", o) for o in
                   ("2023-05-01 00:00", "2023-05-01 06:00", "2023-05-01 14:00", "2023-05-01 19:00")])
    assert F.weather_start(w).dt.strftime("%d %H").tolist() == ["30 12", "30 12", "01 00", "01 12"]


def test_weather_start_of_issued_windows_is_their_run():
    w = window("test_dense", "2024-06-02 00:00", "2024-06-01 12:00")
    assert F.weather_start(w).iloc[0] == pd.Timestamp("2024-06-01 12:00", tz="UTC")
    with pytest.raises(ValueError, match="without an issued run"):
        F.weather_start(window("test", "2024-06-02 00:00"))
    with pytest.raises(ValueError, match="less than 7 h"):
        F.weather_start(window("confirmation", "2025-06-02 00:00", "2025-06-01 18:00"))


def test_weather_is_nan_before_the_weather_start_and_complete_after(data):
    for w in (window("validation", "2023-05-01 00:00"), window("test", "2024-06-02 00:00", "2024-06-01 12:00")):
        x = F.window_weather(w)["wind_speed"][0]
        assert np.isnan(x[:F.PRE_HOURS - 12]).all() and not np.isnan(x[F.PRE_HOURS - 12:]).any()


def test_analysis_window_reads_the_analysis_with_the_app_hub_height_wind(data):
    w = window("validation", "2023-05-01 00:00")
    x = F.window_weather(w)
    hours = pd.date_range(w["origin"][0] - 12 * H, periods=12 + 168, freq="h")
    a = data.analysis.set_index("time").reindex(hours)
    alpha = np.log(a["wind_speed_80m"] / a["wind_speed_10m"]) / np.log(8)
    np.testing.assert_allclose(x["wind_speed"][0, 12:], a["wind_speed_10m"] * (78.5 / 10) ** alpha, rtol=1e-5)
    np.testing.assert_allclose(x["shear"][0, 12:], alpha, rtol=1e-5)


def test_issued_window_reads_its_run_and_never_the_analysis(data):
    w = window("test", "2024-06-02 00:00", "2024-06-01 12:00")
    with mock.patch.object(study, "read_analysis", side_effect=AssertionError("analysis read")):
        x = F.window_weather(w)
    run = data.runs[pd.Timestamp("2024-06-01 12:00", tz="UTC")]["hourly"]
    np.testing.assert_allclose(x["temperature"][0, 12:], np.array(run["temperature_2m"][:180]) + 273.15, rtol=1e-6)


def test_analysis_windows_stop_before_2024(data):
    with pytest.raises(ValueError, match="past the end of the validation year"):
        F.window_weather(window("validation", "2023-12-26 00:00"))


@pytest.mark.parametrize("w", [window("validation", "2023-05-01 00:00"),
                               window("test", "2024-06-02 00:00", "2024-06-01 12:00")])
def test_weather_outside_the_window_hours_does_not_matter(data, w):
    before = F.window_weather(w)
    start, last = w["origin"][0] - 12 * H, w["origin"][0] + 167 * H
    outside = (data.analysis["time"] < start) | (data.analysis["time"] > last)
    data.analysis.loc[outside, study.WEATHER_VARIABLES] += 3.0
    for answer in data.runs.values():
        t = pd.to_datetime(answer["hourly"]["time"], utc=True)
        for v in ("wind_speed_10m", "wind_speed_80m"):
            answer["hourly"][v] = list(np.where(t > last, np.array(answer["hourly"][v]) + 3.0,
                                                answer["hourly"][v]))
    F.analysis_table.cache_clear()
    after = F.window_weather(w)
    for k in F.WEATHER_KEYS:
        np.testing.assert_array_equal(before[k], after[k])


def test_history_ends_before_the_origin_and_target_is_the_forecast_hours(data):
    w = window("validation", "2023-02-01 00:00")
    before = F.window_scada(w, "history", ("power", "wind_speed"))
    target = F.window_scada(w, "target")["power"][0]
    p = data.table.set_index("time")["power"]
    np.testing.assert_array_equal(target, p[w["origin"][0]:w["origin"][0] + 167 * H].to_numpy())
    data.table.loc[data.table["time"] >= w["origin"][0], ["power", "wind_speed"]] += 1.0
    F._scada.cache_clear()
    after = F.window_scada(w, "history", ("power", "wind_speed"))
    for k in before:
        np.testing.assert_array_equal(before[k], after[k])
    np.testing.assert_array_equal(after["power"][0], p[w["origin"][0] - 240 * H:w["origin"][0] - H].to_numpy())


def test_missing_hour_is_refused(data):
    data.table = data.table[data.table["time"] != pd.Timestamp("2023-01-25 05:00", tz="UTC")]
    with pytest.raises(ValueError, match="missing hour"):
        F.window_scada(window("validation", "2023-02-01 00:00"), "history")


def test_fitted_curve_sees_only_2017_to_2022(data):
    before = F.fitted_bins(FARM)
    data.table.loc[data.table["time"] >= F.CURVE_FIT_END, "power"] = 0.0
    F._scada.cache_clear()
    F.fitted_bins.cache_clear()
    assert F.fitted_bins(FARM) == before
    data.table.loc[data.table["time"] < F.CURVE_FIT_END, "power"] *= 0.5
    F._scada.cache_clear()
    F.fitted_bins.cache_clear()
    assert F.fitted_bins(FARM) != before
