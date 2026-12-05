"""Failure behaviour of the FastAPI service: when the model cannot run, /forecast
must answer with an error and no numbers; demo data only appears when demo mode
is switched on, and is labelled; a running forecast does not hold up other
requests. The endpoints are called directly or through the ASGI app in-process,
so neither the model nor the network is used."""

import asyncio
import importlib.util
import os
import sys
import tempfile
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pandas as pd
from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_api(name: str = "windsight_api"):
    """Load the repository's api.py by path; a plain ``import api`` can pick up
    the src/api package when src/ is on sys.path (scripts/evaluate.py adds it)."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "api.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


api = _load_api()
REQUEST = api.ForecastRequest(lat=57.5, lon=-3.07, turbine_model="Vestas V90-2.0")


def _call(coro):
    return asyncio.run(coro)


def _http_error(endpoint, *args) -> HTTPException:
    try:
        endpoint(*args)
    except HTTPException as exc:
        return exc
    raise AssertionError("no HTTPException raised")


def _fake_result(hours: int = 168):
    flat = [1000.0] * hours
    return SimpleNamespace(
        timestamps=[f"2026-01-01T{h % 24:02d}:00Z" for h in range(hours)],
        power_kw={k: flat for k in ("P5", "P25", "P50", "P75", "P95")},
        daily_energy_mwh=[24.0] * 7,
        capacity_factor=0.5,
        generated_at="2026-01-01T00:00Z",
        n_samples=30,
    )


class TestForecastFailure:
    def test_model_failure_returns_503_and_no_demo_numbers(self):
        demo = mock.Mock()
        with mock.patch.object(api, "DEMO_MODE", False), \
                mock.patch.object(api, "_PIPELINE_AVAILABLE", True), \
                mock.patch.object(api, "predict", side_effect=RuntimeError("Failed to load WindFM model: boom")), \
                mock.patch.object(api, "_generate_mock_forecast", demo):
            err = _http_error(api.forecast, REQUEST)
        assert err.status_code == 503
        assert "boom" in err.detail
        demo.assert_not_called()

    def test_pipeline_import_failure_returns_503(self):
        demo = mock.Mock()
        with mock.patch.object(api, "DEMO_MODE", False), \
                mock.patch.object(api, "_PIPELINE_AVAILABLE", False), \
                mock.patch.object(api, "_PIPELINE_ERROR", "ModuleNotFoundError: No module named 'torch'"), \
                mock.patch.object(api, "_generate_mock_forecast", demo):
            err = _http_error(api.forecast, REQUEST)
        assert err.status_code == 503
        assert "No module named 'torch'" in err.detail
        demo.assert_not_called()

    def test_health_reports_unavailable_pipeline(self):
        with mock.patch.object(api, "DEMO_MODE", False), \
                mock.patch.object(api, "_PIPELINE_AVAILABLE", False), \
                mock.patch.object(api, "_PIPELINE_ERROR", "ImportError: x"):
            body = _call(api.health())
        assert body["status"] == "degraded"
        assert body["pipeline_available"] is False
        assert body["pipeline_error"] == "ImportError: x"
        assert body["demo_mode"] is False

    def test_unknown_turbine_returns_404(self):
        req = api.ForecastRequest(lat=0.0, lon=0.0, turbine_model="FakeTurbine XYZ-9000")
        assert _http_error(api.forecast, req).status_code == 404


class TestModelLoadMessage:
    """predict()'s model-load error, which /forecast passes on in its 503 detail:
    the hint about where the weights belong only when they are missing."""

    @staticmethod
    def _load_error(model_dir: Path, tokenizer_dir: Path) -> str:
        from src.pipeline import predictor
        with mock.patch.object(predictor, "fetch_weather", return_value=pd.DataFrame({"time": [0]})), \
                mock.patch.object(predictor, "prepare_model_inputs", return_value=(None, None)), \
                mock.patch.object(predictor, "WindFMWrapper", side_effect=RuntimeError("device error")), \
                mock.patch.object(predictor, "_DEFAULT_MODEL_PATH", model_dir), \
                mock.patch.object(predictor, "_DEFAULT_TOKENIZER_PATH", tokenizer_dir):
            try:
                predictor.predict(57.5, -3.07, "Vestas V90-2.0")
            except RuntimeError as exc:
                return str(exc)
        raise AssertionError("no RuntimeError raised")

    def test_no_weights_hint_when_the_weights_are_there(self):
        with tempfile.TemporaryDirectory() as d:
            msg = self._load_error(Path(d), Path(d))
        assert msg == "Failed to load WindFM model: device error"

    def test_weights_hint_when_a_weights_folder_is_missing(self):
        with tempfile.TemporaryDirectory() as d:
            msg = self._load_error(Path(d), Path(d) / "missing")
        assert msg.startswith("Failed to load WindFM model: device error. ")
        assert "models/windfm-tokenizer" in msg


class TestForecastSuccess:
    def test_model_forecast_is_labelled_windfm(self):
        with mock.patch.object(api, "DEMO_MODE", False), \
                mock.patch.object(api, "_PIPELINE_AVAILABLE", True), \
                mock.patch.object(api, "predict", return_value=_fake_result()), \
                mock.patch.object(api, "get_elevation", return_value=250.0):
            resp = api.forecast(REQUEST)
        assert resp.source == "windfm"
        assert resp.notice is None
        assert len(resp.forecast) == 168
        assert resp.forecast[0].p50 == 1000.0
        assert resp.n_samples == 30
        assert "median" in resp.band_method and "30 sampled WindFM forecasts" in resp.band_method


async def _asgi_request(method: str, path: str, body: bytes = b"") -> tuple[int, bytes]:
    """Send one HTTP request through the ASGI app in-process; return (status, body)."""
    pending = [{"type": "http.request", "body": body, "more_body": False}]
    done = asyncio.Event()
    status, chunks = [], []

    async def receive():
        if pending:
            return pending.pop()
        await done.wait()
        return {"type": "http.disconnect"}

    async def send(message):
        if message["type"] == "http.response.start":
            status.append(message["status"])
        elif message["type"] == "http.response.body":
            chunks.append(message.get("body", b""))
            if not message.get("more_body", False):
                done.set()

    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method,
             "scheme": "http", "path": path, "raw_path": path.encode(), "root_path": "",
             "query_string": b"", "client": ("test", 0), "server": ("test", 80),
             "headers": [(b"host", b"test"), (b"content-type", b"application/json")]}
    await api.app(scope, receive, send)
    return status[0], b"".join(chunks)


class TestForecastDoesNotBlock:
    def test_other_requests_are_answered_while_a_forecast_runs(self):
        """predict() blocks for seconds; meanwhile the server must keep answering
        other requests, so it may not run predict() on the event loop."""
        started, health_answered = threading.Event(), threading.Event()

        def slow_predict(*args, **kwargs):
            started.set()
            if not health_answered.wait(timeout=5):
                raise RuntimeError("/health was not answered while predict() ran")
            return _fake_result()

        async def scenario():
            forecast = asyncio.create_task(
                _asgi_request("POST", "/forecast", REQUEST.model_dump_json().encode()))
            await asyncio.to_thread(started.wait, 5)
            health = await _asgi_request("GET", "/health")
            health_answered.set()
            return health, await forecast

        with mock.patch.object(api, "DEMO_MODE", False), \
                mock.patch.object(api, "_PIPELINE_AVAILABLE", True), \
                mock.patch.object(api, "predict", side_effect=slow_predict), \
                mock.patch.object(api, "get_elevation", return_value=250.0):
            health, forecast = asyncio.run(scenario())
        assert health[0] == 200
        assert forecast[0] == 200, forecast[1]


class TestDemoMode:
    def test_off_by_default(self):
        env = {k: v for k, v in os.environ.items() if k != "WINDSIGHT_DEMO_MODE"}
        with mock.patch.dict(os.environ, env, clear=True):
            assert _load_api("windsight_api_default_env").DEMO_MODE is False

    def test_on_only_when_set(self):
        with mock.patch.dict(os.environ, {"WINDSIGHT_DEMO_MODE": "1"}):
            assert _load_api("windsight_api_demo_env").DEMO_MODE is True

    def test_demo_output_is_labelled_and_skips_the_model(self):
        model = mock.Mock()
        with mock.patch.object(api, "DEMO_MODE", True), \
                mock.patch.object(api, "predict", model), \
                mock.patch.object(api, "fetch_forecast", side_effect=RuntimeError("offline")), \
                mock.patch.object(api, "get_elevation", side_effect=RuntimeError("offline")):
            resp = api.forecast(REQUEST)
        model.assert_not_called()
        assert resp.source == "demo"
        assert resp.notice and resp.notice.startswith("DEMO DATA")
        assert len(resp.forecast) == 168
        assert resp.n_samples is None
        assert resp.band_method.startswith("Not sampled")

