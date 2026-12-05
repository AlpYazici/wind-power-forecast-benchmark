"""scripts/fetch_weather.py with the network replaced by fakes."""

import importlib.util
import json
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("fetch_weather", ROOT / "scripts" / "fetch_weather.py")
fw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fw)
study = fw.study

H = pd.Timedelta(hours=1)


class FakeResponse:
    def __init__(self, status, body):
        self.status_code, self._body = status, body

    def json(self):
        return self._body


@pytest.fixture
def no_pause():
    with mock.patch.object(fw, "REQUEST_PAUSE_SECONDS", 0):
        yield


def test_get_caches_answers_and_reads_the_cache(no_pause):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "a.json"
        get = mock.Mock(return_value=FakeResponse(200, {"hourly": {"time": []}}))
        with mock.patch.object(fw.requests, "get", get):
            fw.get("https://x", {"a": 1}, path)
            fw.get("https://x", {"a": 1}, path)
        assert get.call_count == 1 and json.loads(path.read_text()) == {"hourly": {"time": []}}


def test_run_not_held_is_cached_other_failures_are_not(no_pause):
    not_held = FakeResponse(400, {"error": True, "reason": "The requested model run is not available."})
    with tempfile.TemporaryDirectory() as d:
        with mock.patch.object(fw.requests, "get", return_value=not_held):
            assert fw.get("https://x", {}, Path(d) / "run.json", run_may_be_missing=True)["error"]
            with pytest.raises(RuntimeError, match="HTTP 400"):
                fw.get("https://x", {}, Path(d) / "analysis.json")
        with mock.patch.object(fw.requests, "get", return_value=FakeResponse(429, {"reason": "limit"})):
            with pytest.raises(RuntimeError, match="429"):
                fw.get("https://x", {}, Path(d) / "b.json", run_may_be_missing=True)
        assert sorted(p.name for p in Path(d).iterdir()) == ["run.json"]


def _answer(start, hours, **values):
    times = pd.date_range(start, periods=hours, freq="h")
    out = {"latitude": 1.0, "longitude": 2.0, "elevation": 3.0,
           "hourly": {"time": [t.strftime("%Y-%m-%dT%H:%M") for t in times]}}
    for v in study.WEATHER_VARIABLES:
        base = {"temperature_2m": 10.0, "surface_pressure": 1000.0}.get(v, 6.0 if "speed" in v else 270.0)
        out["hourly"][v] = list(np.resize(np.asarray(values.get(v, base), dtype=float), hours))
    return out


def _runs_from(first: pd.Timestamp):
    """Fake fetch_run: runs from *first* on are held, earlier ones are not."""
    def fetch_run(farm, init):
        if init < first:
            return {"error": True, "reason": "The requested model run is not available."}
        return _answer(init.tz_localize(None), 240)
    return fetch_run


def test_select_runs_takes_the_newest_run_issued_7_h_before_the_origin():
    first = pd.Timestamp("2024-03-14 00:00", tz="UTC")
    with mock.patch.object(fw, "fetch_run", _runs_from(first)):
        selected, runs = fw.select_runs("kelmarsh", "test")
    with_run = selected.dropna(subset=["init"])
    assert (selected.loc[selected["init"].isna(), "origin"] < first + 72 * H).all()
    # origins are at 00 UTC: 7 h earlier is 17 UTC, so the 12 UTC run of the day before
    assert ((with_run["origin"] - with_run["init"]) == 12 * H).all()
    summary = fw.run_summary(selected, runs)
    assert summary["origins_with_run"] == len(with_run)
    assert summary["lead_hours_at_origin"] == {"12": len(with_run)}
    assert summary["runs_requested_not_held"]["between_held_runs"] == []


def test_select_runs_of_the_dense_grid_needs_one_run_a_day():
    with mock.patch.object(fw, "fetch_run", _runs_from(pd.Timestamp("2024-03-14 00:00", tz="UTC"))):
        selected, runs = fw.select_runs("penmanshiel", "test_dense")
    assert selected["init"].notna().all()
    assert (selected["origin"] - selected["init"] == 12 * H).all()
    assert len(runs) == selected["origin"].nunique() == 286


def test_difference_stats_by_lead_day_and_wrapped_directions():
    origin = pd.Timestamp("2024-06-02 00:00", tz="UTC")
    init = origin - 12 * H
    analysis = _answer("2024-01-01", 24 * 366, wind_direction_80m=5.0)
    run = _answer(init.tz_localize(None), 240, wind_speed_80m=7.0, wind_direction_80m=355.0)
    selected = pd.DataFrame({"turbine": ["KWF1"], "origin": [origin], "init": [init]})
    rows = fw.comparison_rows("kelmarsh", selected, {init: run}, analysis)
    assert len(rows) == study.HORIZON_HOURS and rows["lead_day"].tolist()[:25] == [1] * 24 + [2]
    stats = fw.difference_stats(rows)
    assert stats["wind_speed_80m"]["1"]["mean_diff"] == 1.0
    assert stats["wind_speed_80m"]["all"]["n_hours"] == 168
    assert stats["wind_direction_80m"]["3"]["mean_diff"] == -10.0  # 355 vs 5 degrees
    assert stats["wind_speed_10m"]["7"]["mean_abs_diff"] == 0.0
    assert stats["wind_speed_hub"]["1"]["forecast_mean"] > stats["wind_speed_hub"]["1"]["analysis_mean"]
