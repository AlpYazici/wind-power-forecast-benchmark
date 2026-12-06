"""scripts/study_score.py and src/study/baselines.py on synthetic predictions."""

import importlib.util
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest

from src.data import study
from src.evaluation import baselines as naive
from src.study import baselines, predictions

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("study_score", ROOT / "scripts" / "study_score.py")
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)

H = pd.Timedelta(hours=1)
Q = predictions.QUANTILES


def test_window_sums_of_a_point_forecast_and_of_quantiles():
    y = np.array([[1.0, 2.0, 0.0]])
    point = np.repeat(np.array([[0.5, 2.5, 0.0]])[:, :, None], 19, axis=2)
    s = sc.window_sums(point, y, 3)
    assert s["abs"][0] == pytest.approx(1.0) and s["sq"][0] == pytest.approx(0.5)
    assert s["pin"][0] == pytest.approx(s["abs"][0])  # a point forecast's score is its absolute error
    # quantiles of a uniform distribution on [0, 1] against an outcome of 0.5: 2 * mean pinball
    uniform = np.broadcast_to(Q, (1, 1, 19)).copy()
    expected = 2 * np.mean(np.maximum(Q * (0.5 - Q), (Q - 1) * (0.5 - Q)))
    assert sc.window_sums(uniform, np.array([[0.5]]), 1)["pin"][0] == pytest.approx(expected)


def test_blocks_count_14_days_from_the_start_of_the_split_period():
    w = pd.DataFrame({"origin": pd.to_datetime(["2024-01-14 23:00", "2024-01-15 00:00", "2024-03-15 00:00"],
                                               utc=True)})
    assert sc.blocks(w, "test").tolist() == [0, 1, 5]
    assert sc.blocks(w, "test_dense").tolist() == [0, 1, 5]


def test_single_farm_skill_is_evaluate_py_summarize_skill():
    rng = np.random.default_rng(3)
    n = 60
    x, y = rng.uniform(5, 15, n), rng.uniform(5, 15, n)
    block = np.repeat(np.arange(12), 5)
    sums = {"kelmarsh": {"x": {"abs": x}, "y": {"abs": y}}}
    mine = sc.skill(sums, {"kelmarsh": block}, ["kelmarsh"], "x", "y", "abs", 24, False)["kelmarsh"]
    theirs = sc.pe.ev.summarize_skill(x, y, block, np.zeros(n), root=False, seed=0)
    assert mine["skill"] == pytest.approx(theirs["skill"]) and np.allclose(mine["ci95"], theirs["ci95"])
    assert mine["verdict"] == theirs["verdict"]
    assert mine["ci975"][0] <= mine["ci95"][0] and mine["ci975"][1] >= mine["ci95"][1]


def test_farm_average_weights_farms_equally():
    sums = {"hill_of_towie": {"x": {"abs": np.full(100, 2.0)}, "y": {"abs": np.full(100, 4.0)}},
            "kelmarsh": {"x": {"abs": np.full(5, 3.0)}, "y": {"abs": np.full(5, 3.0)}}}
    block = {"hill_of_towie": np.arange(100) % 10, "kelmarsh": np.arange(5)}
    out = sc.skill(sums, block, ["hill_of_towie", "kelmarsh"], "x", "y", "abs", 1, False)
    assert out["farm_average"]["skill"] == pytest.approx(1 - 2.5 / 3.5)  # not 1 - 215 / 415


def index():
    origins = pd.date_range("2024-04-01", periods=4, freq="D", tz="UTC")
    return pd.DataFrame({"farm": "kelmarsh", "turbine": "KWF1", "split": "test", "origin": origins,
                         "nwp_init": origins - 12 * H, "aeroup": None})


def stored(meta, windows=None):
    w = index()[predictions.KEYS] if windows is None else windows
    return lambda m, split: (w, np.zeros((len(w), 168, 19)), meta)


def test_a_design_is_not_scored_on_test_windows_before_its_freeze():
    with mock.patch.object(study, "read_windows", index), \
            mock.patch.object(predictions, "read", stored({"design": "A", "model_files_md5": {"m": "x"}})):
        with pytest.raises(PermissionError):
            sc.load(["A_c1"], "test", predictions.scored_windows("test"))
        with mock.patch.object(predictions, "require_frozen") as frozen:
            sc.load(["A_c1"], "test", predictions.scored_windows("test"))
        frozen.assert_called_once_with("A", {"m": "x"})


def test_every_method_must_cover_the_scored_windows():
    with mock.patch.object(study, "read_windows", index), \
            mock.patch.object(predictions, "read", stored({"design": None}, index()[predictions.KEYS].iloc[:3])):
        with pytest.raises(ValueError, match="not the scored windows"):
            sc.load(["persistence"], "test", predictions.scored_windows("test"))


def test_a_method_may_cover_more_windows_than_the_scored_subset():
    w = index()[predictions.KEYS]
    values = np.arange(4.0)[:, None, None] * np.ones((4, 168, 19))
    with mock.patch.object(predictions, "read", lambda m, split: (w, values, {"design": None})):
        out = sc.load(["persistence"], "test", w.iloc[2:].reset_index(drop=True))
    assert out["persistence"][0][:, 0, 0].tolist() == [2.0, 3.0]


def test_baselines_follow_src_evaluation_baselines():
    times = pd.date_range("2022-01-01", "2023-12-31 23:00", freq="h", tz="UTC")
    rng = np.random.default_rng(5)
    table = pd.DataFrame({"TurbID": "KWF1", "time": times, "power": rng.uniform(0, 2, len(times)),
                          "wind_speed": 8.0, "wind_direction": 0.0, "density": 1.2, "temperature": 280.0,
                          "pressure": 1e5})
    w = pd.DataFrame({"farm": ["kelmarsh"], "turbine": ["KWF1"], "split": ["validation"],
                      "origin": [pd.Timestamp("2023-03-01", tz="UTC")],
                      "nwp_init": pd.Series([None], dtype="datetime64[us, UTC]")})
    baselines.reference.cache_clear()
    baselines.features._scada.cache_clear()
    with mock.patch.object(study, "read_hourly", lambda farm: table):
        out = baselines.forecasts(w, ["persistence", "climatology", "climatological_distribution", "blend"])
    baselines.reference.cache_clear()
    baselines.features._scada.cache_clear()
    ref = table[(table["time"] >= "2022-01-01") & (table["time"] <= "2023-01-01")]
    stats = naive.reference_statistics(ref, 168)["KWF1"]
    last = table.loc[table["time"] == pd.Timestamp("2023-02-28 23:00", tz="UTC"), "power"].item()
    assert (out["persistence"] == last).all()
    assert (out["climatology"] == stats["mean"]).all()
    np.testing.assert_allclose(out["blend"][0, :, 0], naive.blend_forecast(last, stats["mean"], stats["rho"]))
    np.testing.assert_allclose(out["climatological_distribution"][0, 5], np.quantile(stats["values"], Q))
    assert out["climatological_distribution"][0, 5, 9] == pytest.approx(stats["median"])
