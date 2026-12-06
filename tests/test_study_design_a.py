"""scripts/study_design_a.py: Design A's inputs on synthetic data (no data after the origin but the forecast)."""

import importlib.util
import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tests.test_study_features import Synthetic, data, window  # noqa: F401  (fixture)

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("study_design_a", ROOT / "scripts" / "study_design_a.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
F = A.features
H = pd.Timedelta(hours=1)


@pytest.mark.parametrize("variant", list(A.VARIANTS))
def test_inputs_have_one_row_per_forecast_hour_and_the_variant_columns(data, variant):
    x = A.inputs(window("validation", "2023-05-01 00:00"), variant)
    assert x.shape == (168, len(A.VARIANTS[variant]))
    cols = dict(zip(A.VARIANTS[variant], x.T))
    assert (cols["lead"] == np.arange(1, 169)).all() and cols["hour"][:3].tolist() == [0, 1, 2]
    assert np.isnan(cols["curve_+3h"][-3:]).all() and not np.isnan(cols["curve_-3h"]).any()


def test_app_variant_reads_no_turbine_and_no_scada():
    assert not {"turbine", *A.HISTORY} & set(A.VARIANTS["app"])
    assert set(A.VARIANTS["full"]) - set(A.VARIANTS["no_history"]) == set(A.HISTORY)


@pytest.mark.parametrize("variant", list(A.VARIANTS))
def test_no_input_depends_on_data_after_the_origin_but_the_forecast(data, variant):
    w = window("validation", "2023-05-01 00:00")
    before = A.inputs(w, variant)
    origin, last = w["origin"][0], w["origin"][0] + 167 * H
    data.table.loc[data.table["time"] >= origin, ["power", "wind_speed", "wind_direction"]] += 1.0
    data.analysis.loc[data.analysis["time"] > last, ["wind_speed_10m", "wind_speed_80m"]] += 2.0
    F._scada.cache_clear()
    F.analysis_table.cache_clear()
    np.testing.assert_array_equal(before, A.inputs(w, variant))


def test_history_inputs_read_the_measured_power_before_the_origin(data):
    w = window("validation", "2023-05-01 00:00")
    cols = dict(zip(A.VARIANTS["full"], A.inputs(w, "full").T))
    p = data.table.set_index("time")["power"]
    origin = w["origin"][0]
    assert cols["last_power"][0] == pytest.approx(p[origin - H] / 2.05, rel=1e-6)
    assert cols["mean_power_24h"][0] == pytest.approx(p[origin - 24 * H:origin - H].mean() / 2.05, rel=1e-6)
    data.table.loc[data.table["time"] == origin - H, "power"] += 1.0
    F._scada.cache_clear()
    assert dict(zip(A.VARIANTS["full"], A.inputs(w, "full").T))["forecast_bias"][0] != cols["forecast_bias"][0]


def frozen_setup(tmp_path, monkeypatch):
    monkeypatch.setattr(A.study, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(A, "MODEL_DIR", tmp_path / "models" / "study" / "A")
    monkeypatch.setattr(A, "REPORT", tmp_path / "design_a.json")
    monkeypatch.setattr(A.predictions, "FROZEN_DIR", tmp_path / "frozen")
    A.MODEL_DIR.mkdir(parents=True)
    names = ["A2.pkl", "A_no_history.pkl", *(f"A_app_without_{f}.pkl" for f in A.study.FARMS)]
    for n in names:
        (A.MODEL_DIR / n).write_bytes(pickle.dumps(n.removesuffix(".pkl")))
    md5 = {f"models/study/A/{n}": A.study.md5(A.MODEL_DIR / n) for n in names}
    report = {"git_dirty": False, "outputs_md5": md5, "choice": {"chosen": "A2"}, "configs": A.CONFIGS,
              "variants": A.VARIANTS, "train_rows": 1, "seed": 0, "sklearn": "1", "command": "c",
              "git_commit": "g", "inputs_md5": {}}
    A.REPORT.write_text(json.dumps(report))
    return report, md5


def test_freeze_lists_the_chosen_models_and_refuses_others(tmp_path, monkeypatch):
    report, md5 = frozen_setup(tmp_path, monkeypatch)
    A.freeze()
    frozen = json.loads((tmp_path / "frozen" / "A.json").read_text())
    assert frozen["model_files_md5"] == md5 and frozen["chosen_configuration"] == "A2"
    assert frozen["methods"]["A"]["model_files"] == ["models/study/A/A2.pkl"]
    assert frozen["methods"]["A_app"]["inputs"] == A.VARIANTS["app"]
    (A.MODEL_DIR / "A2.pkl").write_bytes(b"retrained")
    with pytest.raises(ValueError, match="not the model"):
        A.freeze()
    A.REPORT.write_text(json.dumps({**report, "git_dirty": True}))
    with pytest.raises(ValueError, match="uncommitted"):
        A.freeze()


def test_app_variant_predicts_each_farm_with_the_model_trained_without_it(tmp_path, monkeypatch):
    frozen_setup(tmp_path, monkeypatch)
    farms = list(A.study.FARMS)
    windows = pd.DataFrame({"farm": farms, "turbine": "T", "origin": pd.Timestamp("2024-05-01", tz="UTC")})
    used, stored = {}, {}
    def fake_predict(models, w, variant):
        used.setdefault(variant, []).append((models, list(w["farm"])))
        return np.zeros((len(w), 168, 19)), {}
    monkeypatch.setattr(A.predictions, "scored_windows", lambda split: windows)
    monkeypatch.setattr(A, "predict", fake_predict)
    monkeypatch.setattr(A, "store", lambda name, values, w, files, extra, split: stored.update({name: split}))
    A.predict_split("test")
    assert used["app"] == [(f"A_app_without_{f}", [f]) for f in farms]
    assert used["full"] == [("A2", farms)] and used["no_history"] == [("A_no_history", farms)]
    assert stored == {"A": "test", "A_no_history": "test", "A_app": "test"}
