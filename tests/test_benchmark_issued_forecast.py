"""scripts/benchmark_issued_forecast.py scores an issued weather forecast, put through a
power curve, on the windows of a benchmark_measured_history.py run. Synthetic runs in the
Open-Meteo format stand in for the downloads (the network is blocked) and
synthetic windows for the result files of benchmark_measured_history.py and benchmark_weather_history.py."""

import importlib.util
import json
import math
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("benchmark_issued_forecast",
                                               ROOT / "scripts" / "benchmark_issued_forecast.py")
EN = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EN)

from src.evaluation.baselines import reference_statistics  # noqa: E402  (ROOT is on sys.path now)

H = EN.FORECAST_HOURS
HOUR = pd.Timedelta(hours=1)
ORIGIN = pd.Timestamp("2024-06-10 00:00", tz="UTC")


def fake_run(init, null_from=None):
    """An Open-Meteo answer for one run: RUN_HOURS hourly values from *init*,
    10 m wind 4-6 m/s and 80 m wind 1.5 times that; wind is null from hour
    *null_from* of the run on."""
    times = pd.date_range(init, periods=EN.RUN_HOURS, freq="h")
    k = np.arange(EN.RUN_HOURS)
    v10 = 5.0 + np.sin(k / 7.0)
    hourly = {
        "time": [t.strftime("%Y-%m-%dT%H:%M") for t in times],
        "wind_speed_10m": list(v10),
        "wind_speed_80m": list(1.5 * v10),
        "wind_direction_10m": [200.0] * len(k),
        "wind_direction_80m": [210.0] * len(k),
        "temperature_2m": [10.0] * len(k),
        "surface_pressure": [1000.0] * len(k),
    }
    if null_from is not None:
        for var in ("wind_speed_10m", "wind_speed_80m"):
            hourly[var][null_from:] = [None] * (EN.RUN_HOURS - null_from)
    return {"latitude": 52.4, "longitude": -1.0, "elevation": 141.0, "hourly": hourly}


NOT_ARCHIVED = {"error": True, "reason": "The requested model run is not available."}


class TestIssuedForecast:
    def test_newest_run_issued_before_the_origin_is_used(self):
        tried = []

        def get_run(init):
            tried.append(init)
            return fake_run(init)

        init, wind = EN.issued_forecast(ORIGIN, 59.0, get_run)
        assert init == ORIGIN - 12 * HOUR  # 12 UTC run of the day before; the 18 UTC run is too late
        assert tried == [init]
        # power law through the 10 m and 80 m wind, at 59 m
        k = np.arange(12, 12 + H)
        v10 = 5.0 + np.sin(k / 7.0)
        alpha = math.log(1.5) / math.log(8.0)
        np.testing.assert_allclose(wind, v10 * (59.0 / 10.0) ** alpha, rtol=1e-12)

    def test_publication_delay_sets_the_newest_run(self):
        for origin_hour, run_hours_before in ((7, 7), (8, 8), (6, 12), (13, 7)):
            origin = ORIGIN + origin_hour * HOUR
            init, _ = EN.issued_forecast(origin, 80.0, fake_run)
            assert origin - init == run_hours_before * HOUR
            assert origin - init >= EN.PUBLICATION_DELAY_HOURS * HOUR

    def test_missing_and_short_runs_fall_back_to_older_runs(self):
        answers = {
            ORIGIN - 12 * HOUR: NOT_ARCHIVED,
            ORIGIN - 18 * HOUR: fake_run(ORIGIN - 18 * HOUR, null_from=100),  # ends before the window does
            ORIGIN - 24 * HOUR: fake_run(ORIGIN - 24 * HOUR),
        }
        init, wind = EN.issued_forecast(ORIGIN, 80.0, answers.__getitem__)
        assert init == ORIGIN - 24 * HOUR
        assert len(wind) == H and np.isfinite(wind).all()

    def test_no_forecast_when_no_archived_run_covers_the_window(self):
        tried = []

        def get_run(init):
            tried.append(init)
            return NOT_ARCHIVED

        assert EN.issued_forecast(ORIGIN, 80.0, get_run) is None
        # every 6 h back to the oldest run long enough to reach the window's last hour
        oldest = ORIGIN + (H - 1) * HOUR - (EN.RUN_HOURS - 1) * HOUR
        assert tried == list(pd.date_range(oldest, ORIGIN - 12 * HOUR, freq="6h"))[::-1]


class _Response:
    def __init__(self, status, body):
        self.status_code, self._body = status, body

    def json(self):
        return self._body


class TestFetchRun:
    INIT = pd.Timestamp("2024-06-09 12:00", tz="UTC")

    def test_answers_are_cached_and_reused(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(EN.time, "sleep"), \
                mock.patch.object(EN.requests, "get", return_value=_Response(200, fake_run(self.INIT))) as get:
            first = EN.fetch_run(52.4, -1.0, self.INIT, Path(tmp))
            second = EN.fetch_run(52.4, -1.0, self.INIT, Path(tmp))
            files = list(Path(tmp).iterdir())
        assert first == second and get.call_count == 1
        assert [f.name for f in files] == ["single_run_ecmwf_ifs_52.4_-1.0_2024-06-09T1200.json"]
        params = get.call_args.kwargs["params"]
        assert (params["models"], params["run"], params["forecast_days"]) == ("ecmwf_ifs", "2024-06-09T12:00", 10)

    def test_a_run_not_archived_is_cached_as_such(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(EN.time, "sleep"), \
                mock.patch.object(EN.requests, "get", return_value=_Response(400, NOT_ARCHIVED)) as get:
            assert EN.fetch_run(52.4, -1.0, self.INIT, Path(tmp))["error"]
            assert EN.fetch_run(52.4, -1.0, self.INIT, Path(tmp))["error"]
        assert get.call_count == 1

    def test_rate_limit_stops_without_caching(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(EN.time, "sleep"), \
                mock.patch.object(EN.requests, "get", return_value=_Response(429, {"error": True, "reason": "limit"})):
            with pytest.raises(RuntimeError, match="rate limit"):
                EN.fetch_run(52.4, -1.0, self.INIT, Path(tmp))
            assert not list(Path(tmp).iterdir())


class TestEmpiricalCurve:
    def test_bins_follow_the_data_and_the_curve_rules(self):
        rng = np.random.default_rng(0)
        ws = rng.uniform(0.0, 14.0, 20_000)
        power = np.clip((ws - 3.0) / 9.0, 0.0, 1.0) * 2.0  # MW, linear from 3 to 12 m/s
        power[ws < 0.75] = 1.5  # below the minimum speed: must be ignored
        bins, curve = EN.empirical_curve(pd.DataFrame({"wind_speed": ws, "power": power}), cut_out=25.0)
        assert bins[0]["bin_centre"] == 1.0
        # the curve passes through the bin means (stored rounded to 0.01 m/s and 0.1 kW)
        for b in bins:
            assert b["n"] >= 30
            assert abs(curve(b["ws_mean"]) - b["power_mean_kw"] / 1000.0) < 2e-3
        assert abs(curve(20.0) - bins[-1]["power_mean_kw"] / 1000.0) < 1e-4  # last bin held to cut-out
        assert curve(25.5) == 0.0 and curve(0.5) == 0.0


# ---------------------------------------------------------------------------
# Scoring on synthetic windows
# ---------------------------------------------------------------------------

LOOKBACK = 24
HORIZONS = [24, 168]
WINDOWS = [("T01", "2024-06-02T00:00:00+00:00", 0), ("T01", "2024-06-05T00:00:00+00:00", 0),
           ("T02", "2024-06-03T00:00:00+00:00", 1)]


def _tables():
    rng = np.random.default_rng(1)

    def frame(times):
        return pd.concat([pd.DataFrame({"time": times, "TurbID": t, "power": rng.uniform(0, 2.05, len(times))})
                          for t in ("T01", "T02")], ignore_index=True)

    return (frame(pd.date_range("2024-06-01", "2024-06-20", freq="h", tz="UTC")),
            frame(pd.date_range("2024-05-01", "2024-05-31 23:00", freq="h", tz="UTC")))


def _measured(df, ref_df):
    """benchmark_measured_history.py-style windows whose baseline sums are computed from the tables
    and whose WindFM sums are made up."""
    stats = reference_statistics(ref_df, H)
    power = {t: g.set_index("time")["power"] for t, g in df.groupby("TurbID")}
    windows = []
    for k, (turb, origin, block) in enumerate(WINDOWS):
        o = pd.Timestamp(origin)
        y = power[turb].reindex(pd.date_range(o, periods=H, freq="h")).to_numpy()
        ctx = power[turb].reindex(pd.date_range(o - LOOKBACK * HOUR, periods=LOOKBACK, freq="h")).to_numpy()
        points = EN.ev.baseline_points(ctx, stats[turb], H)
        w = {"turbine": turb, "origin": origin, "block": block}
        for h in HORIZONS:
            e = {m: y[:h] - p[:h] for m, p in points.items()}
            w[str(h)] = {
                "abs_err_sum": {**{m: float(np.abs(v).sum()) for m, v in e.items()}, "windfm": 10.0 * (k + 1) * h},
                "sq_err_sum": {**{m: float((v ** 2).sum()) for m, v in e.items()}, "windfm": 5.0 * (k + 1) * h},
                "crps_sum": {"windfm": 7.0 * h, "climatology": 9.0 * h},
            }
        windows.append(w)
    return {"windows": windows, "pred_horizons": HORIZONS, "lookback": LOOKBACK}


def _app(measured):
    windows = []
    for w in measured["windows"]:
        a = {"turbine": w["turbine"], "origin": w["origin"], "block": w["block"]}
        for h in map(str, HORIZONS):
            a[h] = {kind: {"windfm_app_clip": 0.5 * w[h][kind]["windfm"]} for kind in ("abs_err_sum", "sq_err_sum")}
            a[h]["crps_sum"] = {"windfm_app_clip": 3.0 * int(h)}
        windows.append(a)
    return windows


CURVES = {"library": lambda v: 0.1 * np.asarray(v), "empirical": lambda v: 0.2 * np.asarray(v)}


def _winds():
    """Issued-forecast and archive wind for the first and the last window only."""
    keys = [(t, o) for t, o, _ in WINDOWS]
    hours = np.arange(H)
    nwp = {keys[0]: 6.0 + np.cos(hours / 5.0), keys[2]: 8.0 + np.sin(hours / 3.0)}
    archive = {k: v + 0.5 for k, v in nwp.items()}
    return nwp, archive


def _score(measured=None, app=None):
    df, ref_df = _tables()
    measured = measured or _measured(df, ref_df)
    nwp, archive = _winds()
    return df, measured, EN.score(df, ref_df, measured, app, nwp, archive, CURVES, 2.05, 0)


class TestScore:
    def test_only_windows_with_an_issued_forecast_are_scored(self):
        _, _, (results, records) = _score()
        assert [(r["turbine"], r["origin"]) for r in records] == [(t, o) for t, o, _ in (WINDOWS[0], WINDOWS[2])]
        assert results["168"]["n_windows"] == 2 and results["168"]["n_timesteps"] == 2 * H

    def test_errors_match_hand_computation(self):
        df, measured, (results, records) = _score()
        nwp, archive = _winds()
        power = {t: g.set_index("time")["power"] for t, g in df.groupby("TurbID")}
        for r in records:
            key = (r["turbine"], r["origin"])
            y = power[r["turbine"]].reindex(pd.date_range(pd.Timestamp(r["origin"]), periods=H, freq="h")).to_numpy()
            stored = next(w for w in measured["windows"] if (w["turbine"], w["origin"]) == key)
            for h in map(str, HORIZONS):
                n = int(h)
                for name, f in CURVES.items():
                    for prefix, wind in (("nwp", nwp), ("archive", archive)):
                        expected = np.abs(y[:n] - f(wind[key])[:n]).sum()
                        np.testing.assert_allclose(r[h]["abs_err_sum"][f"{prefix}_{name}"], expected, rtol=1e-12)
                        # a point forecast's CRPS is its absolute error
                        assert r[h]["crps_sum"][f"{prefix}_{name}"] == r[h]["abs_err_sum"][f"{prefix}_{name}"]
                for kind in ("abs_err_sum", "sq_err_sum"):
                    for m in ("windfm", *EN.ev.BASELINES):
                        np.testing.assert_allclose(r[h][kind][m], stored[h][kind][m], rtol=1e-12)
        mae = sum(r["168"]["abs_err_sum"]["nwp_library"] for r in records) / (2 * H)
        np.testing.assert_allclose(results["168"]["methods"]["nwp_library"]["mae"], mae, rtol=1e-12)
        np.testing.assert_allclose(results["168"]["methods"]["nwp_library"]["mae_pct_rated"], 100 * mae / 2.05)

    def test_skill_is_the_block_bootstrap_of_evaluate(self):
        _, _, (results, records) = _score()
        blocks, turbines = np.array([0, 1]), np.array(["T01", "T02"])
        for h in map(str, HORIZONS):
            for kind, metric, root in (("abs_err_sum", "mae", False), ("sq_err_sum", "rmse", True),
                                       ("crps_sum", "crps", False)):
                expected = EN.ev.summarize_skill(
                    np.array([r[h][kind]["windfm"] for r in records]),
                    np.array([r[h][kind]["nwp_empirical"] for r in records]),
                    blocks, turbines, root=root, seed=0)
                assert results[h]["skill"]["windfm"]["nwp_empirical"][metric] == expected
            assert set(results[h]["skill"]) == {"windfm", "nwp_library", "nwp_empirical"}
            assert set(results[h]["skill"]["nwp_library"]) == {"persistence", "blend"}

    def test_weather_history_is_added_when_given(self):
        df, ref_df = _tables()
        measured = _measured(df, ref_df)
        *_, (results, records) = _score(measured, _app(measured))
        assert records[1]["24"]["abs_err_sum"]["windfm_app_clip"] == 0.5 * measured["windows"][2]["24"]["abs_err_sum"]["windfm"]
        assert set(results["24"]["skill"]["windfm_app_clip"]["nwp_library"]) == {"mae", "rmse", "crps"}

    def test_app_results_on_other_windows_are_rejected(self):
        df, ref_df = _tables()
        measured = _measured(df, ref_df)
        with pytest.raises(ValueError, match="different windows"):
            _score(measured, _app(measured)[:2])

    def test_baselines_that_do_not_match_the_tables_are_rejected(self):
        df, ref_df = _tables()
        measured = _measured(df, ref_df)
        measured["windows"][2]["24"]["abs_err_sum"]["blend"] += 1e-6
        with pytest.raises(ValueError, match="differ from --measured_results"):
            _score(measured)

    def test_wind_check_compares_with_the_nacelle_wind_by_forecast_day(self):
        df, _ = _tables()
        df["wind_speed"] = 3.0 + df["power"]
        nwp, archive = _winds()
        records = [{"turbine": t, "origin": o} for t, o in nwp]
        nacelle = {k: df[df["TurbID"] == k[0]].set_index("time")["wind_speed"]
                   .reindex(pd.date_range(pd.Timestamp(k[1]), periods=H, freq="h")).to_numpy() for k in nwp}
        nwp = {k: v + 1.0 for k, v in nacelle.items()}  # forecast = nacelle wind + 1 m/s
        check = EN.wind_check(df, records, nwp, archive)
        assert list(check) == [str(d) for d in range(1, 8)]
        day2 = check["2"]
        assert day2["n_hours"] == 2 * 24
        np.testing.assert_allclose(day2["forecast_vs_nacelle"]["mean_abs_diff_ms"], 1.0)
        np.testing.assert_allclose(day2["forecast_vs_nacelle"]["correlation"], 1.0)
        expected = np.mean([archive[k][24:48] for k in nwp])
        np.testing.assert_allclose(day2["mean_ms"]["archive"], expected)

    def test_markdown_tables_list_every_method_and_comparison(self):
        _, _, (results, _) = _score()
        mae_table, rmse_table, skill_table = EN.markdown_tables(results)
        assert mae_table.splitlines()[0] == "| Method | 24 h | 168 h |"
        assert "| **NWP forecast → library curve** | **" in mae_table
        assert "(analysed weather, not a forecast)" in rmse_table
        assert "| WindFM, measured history vs NWP forecast → empirical curve | CRPS |" in skill_table


def test_docs_tables_match_the_stored_results():
    doc = (ROOT / "docs" / "benchmark.md").read_text()
    for farm in ("kelmarsh", "penmanshiel"):
        path = ROOT / "outputs" / "benchmark" / f"{farm}_2024" / "nwp_baseline" / "results_nwp.json"
        for table in EN.markdown_tables(json.loads(path.read_text())["results"]):
            assert table in doc, f"{path.relative_to(ROOT)}: table not in docs/benchmark.md:\n{table}"
