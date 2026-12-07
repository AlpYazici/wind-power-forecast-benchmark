"""scripts/posthoc_unseen_farm_curves.py on a synthetic turbine spec, windows and score file."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.data import study

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_unseen_farm_curves",
                                               ROOT / "scripts" / "posthoc_unseen_farm_curves.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def fake_spec(kind, source):
    return SimpleNamespace(full_name="Maker M1", power_curve_type=kind, power_curve_source=source,
                           cut_in_speed_ms=3.0, rated_speed_ms=12.0, cut_out_speed_ms=25.0)


def test_curve_of_reports_type_own_data_and_named_records(monkeypatch):
    source = "Fitted to this farm's 2019 SCADA; result in outputs/nowhere/fit.json."
    monkeypatch.setattr(m, "get_turbine", lambda model: fake_spec("empirical", source))
    out = m.curve_of("kelmarsh")
    assert out["type"] == "empirical" and out["made_from_the_farms_own_measurements"].startswith("yes")
    assert out["records_named_in_source"] == {"outputs/nowhere/fit.json": {"exists": False, "files_of_that_name": []}}
    for kind, answer in (("published", "no"), ("generic", "no")):
        monkeypatch.setattr(m, "get_turbine", lambda model, k=kind: fake_spec(k, "A curve."))
        assert m.curve_of("kelmarsh")["made_from_the_farms_own_measurements"].startswith(answer)
    monkeypatch.setattr(m, "get_turbine", lambda model: fake_spec("unknown", ""))
    with pytest.raises(KeyError):
        m.curve_of("kelmarsh")


def test_curve_distance_uses_the_runs_windows_from_its_first_origin(tmp_path, monkeypatch):
    origins = pd.date_range("2024-03-20", periods=10, freq="D", tz="UTC")
    windows = pd.DataFrame({"farm": "kelmarsh", "turbine": "T1", "origin": origins})
    library = np.full((10, 168), 1.0)
    fitted = np.full((10, 168), 1.0)
    fitted[:, :24] = 1.5
    seen = {}

    def medians(methods, split, w):
        seen["origins"] = w["origin"].tolist()
        rows = windows["origin"].isin(w["origin"]).to_numpy()
        return {"nwp_library": library[rows], "nwp_fitted": fitted[rows]}

    (tmp_path / m.RUNS["app_test"]).write_text(json.dumps({"split": "test", "farms": ["kelmarsh"],
                                                           "first_origin": "2024-03-24 12:00:00+00:00"}))
    monkeypatch.setattr(study, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(m.predictions, "scored_windows", lambda split, index: windows)
    monkeypatch.setattr(m.posthoc, "medians", medians)
    out, _ = m.curve_distance("app_test", None)
    assert seen["origins"] == origins[5:].tolist()
    rated = study.FARMS["kelmarsh"]["rated_mw"]
    assert out["kelmarsh"]["windows"] == 5
    assert out["kelmarsh"]["hours_1_24"] == pytest.approx(100 * 0.5 / rated)
    assert out["kelmarsh"]["hours_1_168"] == pytest.approx(100 * 0.5 / rated * 24 / 168)
