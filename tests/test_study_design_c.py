"""scripts/study_design_c.py: Design C's inputs on synthetic data (leakage guards,
shapes, the app variant), its freeze and its predictions of 2024 and 2025."""

import importlib.util
import json
import re
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest
import torch

from tests.test_study_features import Synthetic, data, window  # noqa: F401  (fixture)

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("study_design_c", ROOT / "scripts" / "study_design_c.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)
F = D.features
H = pd.Timedelta(hours=1)
ORIGIN = "2023-05-01 00:00"
SCADA = ["power", "wind_speed", "wind_direction", "density", "temperature"]


def inputs(w, variant="full"):
    query, baseline = D.query_inputs(w, variant)
    return D.history_inputs(w, variant), query, baseline


def clear():
    for f in (F._scada, F.analysis_table, F.fitted_bins):
        f.cache_clear()


def test_shapes_and_columns(data):
    w = window("validation", ORIGIN)
    history, query, baseline = inputs(w)
    assert history.shape == (1, 240, len(D.HISTORY)) and query.shape == (1, 168, len(D.QUERY))
    assert baseline.shape == (1, 168) and history.dtype == query.dtype == np.float32
    p = data.table.set_index("time")["power"]
    origin = w["origin"][0]
    np.testing.assert_allclose(history[0, :, 0], p[origin - 240 * H:origin - H] / 2.05, rtol=1e-6)
    np.testing.assert_allclose(query[0, :, 0], baseline[0], rtol=1e-6)
    hour = np.arctan2(history[0, :, D.HISTORY.index("hour_sin")], history[0, :, D.HISTORY.index("hour_cos")])
    assert np.round(np.mod(hour, 2 * np.pi) * 24 / (2 * np.pi))[-1] == 23  # the hour before a 00 UTC origin


def test_docstring_states_each_configurations_parameter_count():
    for name in D.CONFIGS:
        m = D.tc.build(len(D.HISTORY), len(D.QUERY), D.setting(name))
        assert re.search(rf"{name} {D.tc.n_parameters(m):,}\b", " ".join(D.__doc__.split()))


@pytest.mark.parametrize("variant", ["full", "app"])
def test_no_value_at_or_after_the_origin_reaches_the_history(data, variant):
    w = window("validation", ORIGIN)
    before = D.history_inputs(w, variant)
    origin = w["origin"][0]
    data.table.loc[data.table["time"] >= origin, SCADA] += 1.0
    data.analysis.loc[data.analysis["time"] >= origin, ["wind_speed_10m", "wind_speed_80m", "temperature_2m"]] += 2.0
    clear()
    np.testing.assert_array_equal(before, D.history_inputs(w, variant))
    data.table.loc[data.table["time"] == origin - H, "power"] += 1.0
    data.analysis.loc[data.analysis["time"] == origin - H, "wind_speed_10m"] += 2.0
    clear()
    after = D.history_inputs(w, variant)
    assert (after[0, -1] != before[0, -1]).any() and np.array_equal(after[0, :-1], before[0, :-1])


def test_forecast_values_enter_only_at_their_forecast_position(data):
    w = window("validation", ORIGIN)
    query, baseline = D.query_inputs(w, "full")
    origin = w["origin"][0]
    # the weather hours a window may read before its origin (from its weather start) are not read
    data.analysis.loc[(data.analysis["time"] >= origin - 24 * H) & (data.analysis["time"] < origin),
                      ["wind_speed_10m", "wind_speed_80m", "wind_direction_80m"]] += 3.0
    clear()
    q2, b2 = D.query_inputs(w, "full")
    np.testing.assert_array_equal(query, q2)
    np.testing.assert_array_equal(baseline, b2)
    data.analysis.loc[data.analysis["time"] == origin + 5 * H, ["wind_speed_10m", "wind_direction_80m"]] += 3.0
    clear()
    q3, _ = D.query_inputs(w, "full")
    changed = (q3 != query).any(axis=2)[0]
    assert changed.tolist() == [k == 5 for k in range(168)]


@pytest.mark.parametrize("variant", ["full", "app"])
def test_shuffling_the_future_of_a_window_does_not_change_its_inputs(data, variant):
    w = window("validation", ORIGIN)
    before = inputs(w, variant)
    origin = w["origin"][0]
    future = ((data.table["time"] >= origin) & (data.table["time"] < origin + 168 * H)).to_numpy()
    rng = np.random.default_rng(0)
    for c in SCADA:
        data.table.loc[future, c] = rng.permutation(data.table.loc[future, c].to_numpy())
    later = (data.analysis["time"] > origin + 167 * H).to_numpy()
    for c in ("wind_speed_10m", "wind_speed_80m", "wind_direction_80m"):
        data.analysis.loc[later, c] = rng.permutation(data.analysis.loc[later, c].to_numpy())
    clear()
    for a, b in zip(before, inputs(w, variant)):
        np.testing.assert_array_equal(a, b)


def test_the_target_is_the_residual_and_is_never_read_after_2023(data):
    w = window("validation", ORIGIN)
    _, baseline = D.query_inputs(w, "full")
    y = D.residual_target(w, baseline)
    p = data.table.set_index("time")["power"]
    origin = w["origin"][0]
    np.testing.assert_allclose(y[0], p[origin:origin + 167 * H].to_numpy() / 2.05 - baseline[0], rtol=1e-5, atol=1e-6)
    with pytest.raises(ValueError, match="training and validation windows only"):
        D.residual_target(window("test", "2024-06-02 00:00", "2024-06-01 12:00"), baseline)


def test_app_variant_reads_no_scada_and_the_library_curve(data):
    w = window("validation", ORIGIN)
    with mock.patch.object(D.study, "read_hourly", side_effect=AssertionError("SCADA read")):
        clear()
        history, query, baseline = inputs(w, "app")
    wind = F.window_weather(w)["wind_speed"][:, F.PRE_HOURS:]
    np.testing.assert_allclose(baseline, F.library_curve("kelmarsh")(wind) / 2.05, rtol=1e-6)
    np.testing.assert_allclose(query[:, :, 0], baseline, rtol=1e-6)
    assert history.shape == (1, 240, len(D.HISTORY)) and np.isfinite(history).all()


def test_app_history_of_a_2024_window_comes_from_runs_issued_before_the_origin(data):
    w = window("test", "2024-06-12 00:00", "2024-06-11 12:00")
    with mock.patch.object(D.study, "read_hourly", side_effect=AssertionError("SCADA read")), \
            mock.patch.object(D.study, "read_analysis", side_effect=AssertionError("analysis read")):
        clear()
        history = D.history_inputs(w, "app")
    assert np.isfinite(history).all()
    assert max(data.runs) <= w["origin"][0] - 7 * H


def test_shuffles_stay_within_a_farm_and_keep_the_clock(data):
    w = pd.concat([window("validation", o) for o in ("2023-05-01 00:00", "2023-05-02 06:00", "2023-05-03 12:00")],
                  ignore_index=True)
    w.loc[2, "farm"] = "other"
    order = D.within_farm(w, 0)
    assert order[2] == 2 and sorted(order[:2]) == [0, 1]
    rows = pd.concat([w.iloc[:2]] * 4, ignore_index=True)
    order = D.within_farm(rows, 0)
    assert sorted(order) == list(range(8)) and (order != np.arange(8)).any()
    history, (query, baseline) = D.history_inputs(rows, "full"), D.query_inputs(rows, "full")
    sh, (sq, sb) = D.history_inputs(rows, "full", 0), D.query_inputs(rows, "full", 0)
    clock_h = [D.HISTORY.index(c) for c in ("hour_sin", "hour_cos")]
    clock_q = [D.QUERY.index(c) for c in ("hour_sin", "hour_cos", "year_sin", "year_cos")]
    np.testing.assert_array_equal(sh[:, :, clock_h], history[:, :, clock_h])
    np.testing.assert_array_equal(sq[:, :, clock_q], query[:, :, clock_q])
    np.testing.assert_array_equal(sh[:, :, :7], history[order][:, :, :7])
    np.testing.assert_array_equal(sb, baseline[order])


def test_scaling_uses_the_training_windows_and_clips():
    rng = np.random.default_rng(0)
    history = rng.normal(5, 2, size=(4, 240, len(D.HISTORY))).astype(np.float32)
    query = rng.normal(3, 1, size=(4, 168, len(D.QUERY))).astype(np.float32)
    scaler = D.fit_scaler(history, query)
    j = D.HISTORY.index("wind_speed")
    assert scaler["history"]["mean"][j] == pytest.approx(history[:, :, j].mean(), rel=1e-6)
    assert scaler["history"]["mean"][D.HISTORY.index("power")] == 0.0
    assert scaler["query"]["std"][D.QUERY.index("curve")] == 1.0
    x = history.copy()
    x[0, 0, j], x[0, 1, j] = 1e6, np.nan
    s = D.scale(x, scaler["history"])
    assert s[0, 0, j] == D.tc.CLIP and s[0, 1, j] == 0.0 and s.dtype == np.float32


def test_training_and_prediction_end_to_end(data, tmp_path, monkeypatch):
    monkeypatch.setattr(D, "MODEL_DIR", tmp_path)
    w = pd.concat([window("train", o) for o in pd.date_range("2022-07-01", periods=6, freq="D")], ignore_index=True)
    d, scaler = D.training_data(w, "full")
    cfg = {**D.setting("C1"), "epochs": 1, "batch_windows": 4, "warmup_steps": 1}
    model, facts, _ = D.tc.fit(d["history"], d["query"], d["target"], cfg, 0, log=lambda s: None)
    path = D.save(model.state_dict(), scaler, "C1", cfg, "full")
    values, run = D.predict(path, window("validation", ORIGIN))
    assert values.shape == (1, 168, 19) and (np.diff(values, axis=2) >= 0).all()
    assert values.min() >= 0 and values.max() <= 2.05 and run["n_windows"] == 1
    saved = torch.load(path, weights_only=True)
    assert saved["variant"] == "full" and saved["scaler"] == scaler


def frozen_setup(tmp_path, monkeypatch):
    monkeypatch.setattr(D, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(D, "MODEL_DIR", tmp_path / "models" / "study" / "C")
    monkeypatch.setattr(D, "REPORT", tmp_path / "design_c.json")
    monkeypatch.setattr(D.predictions, "FROZEN_DIR", tmp_path / "frozen")
    D.MODEL_DIR.mkdir(parents=True)
    names = ["C2.pt", *(f"C_app_without_{f}.pt" for f in D.study.FARMS)]
    for n in names:
        (D.MODEL_DIR / n).write_bytes(n.encode())
    md5 = {f"models/study/C/{n}": D.study.md5(D.MODEL_DIR / n) for n in names}
    part = {"git_dirty": False, "command": "c", "git_commit": "g", "inputs_md5": {}}
    report = {"train": {**part, "outputs_md5": {k: v for k, v in md5.items() if "app" not in k}, "configs": D.CONFIGS,
                        "arch": D.ARCH, "train": D.TRAIN, "fits": {"C2": {"parameters": 1}},
                        "history_inputs": D.HISTORY, "query_inputs": D.QUERY, "threads": 8, "torch": "t"},
              "validate": {**part, "outputs_md5": {}, "choice": {"chosen": "C2"}},
              "app": {**part, "outputs_md5": {k: v for k, v in md5.items() if "app" in k}}}
    D.REPORT.write_text(json.dumps(report))
    return report, md5


def test_freeze_lists_the_chosen_models_and_refuses_others(tmp_path, monkeypatch):
    report, md5 = frozen_setup(tmp_path, monkeypatch)
    D.freeze()
    frozen = json.loads((tmp_path / "frozen" / "C.json").read_text())
    assert frozen["model_files_md5"] == md5 and frozen["chosen_configuration"] == "C2"
    assert frozen["methods"]["C"]["model_files"] == ["models/study/C/C2.pt"]
    assert frozen["hyperparameters"]["d_model"] == D.CONFIGS["C2"]["d_model"]
    (D.MODEL_DIR / "C2.pt").write_bytes(b"retrained")
    with pytest.raises(ValueError, match="not the model"):
        D.freeze()
    report["validate"]["git_dirty"] = True
    D.REPORT.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="uncommitted"):
        D.freeze()


def test_predictions_of_2024_and_2025(tmp_path, monkeypatch):
    frozen_setup(tmp_path, monkeypatch)
    farms = list(D.study.FARMS)
    origins = [pd.Timestamp("2024-03-20", tz="UTC"), pd.Timestamp("2024-05-01", tz="UTC")]
    windows = pd.DataFrame([(f, "T", o) for f in farms for o in origins], columns=["farm", "turbine", "origin"])
    used, stored = [], {}

    def fake_predict(path, w):
        used.append((path.name, sorted(set(w["farm"])), len(w)))
        return np.zeros((len(w), 168, 19)), {}

    monkeypatch.setattr(D.predictions, "scored_windows", lambda split: windows)
    monkeypatch.setattr(D, "predict", fake_predict)
    monkeypatch.setattr(D, "store", lambda name, values, w, files, extra, split: stored.update({name: len(w)}))
    D.predict_split("test_dense")
    assert used == [("C2.pt", farms, 6), *((f"C_app_without_{f}.pt", [f], 1) for f in farms)]
    assert stored == {"C": 6, "C_app": 3}
    used.clear()
    stored.clear()
    D.predict_split("confirmation")
    assert used == [("C2.pt", farms, 6)] and stored == {"C": 6}
