"""scripts/posthoc_lead_day.py on synthetic windows, forecasts and score file."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.data import study

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_lead_day", ROOT / "scripts" / "posthoc_lead_day.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

FARMS = ["kelmarsh", "penmanshiel"]
N = 40  # windows per farm


def synthetic(tmp_path, monkeypatch, tamper=False):
    rng = np.random.default_rng(5)
    origins = pd.date_range("2024-01-20", periods=N, freq="D", tz="UTC")
    windows = pd.DataFrame({"farm": np.repeat(FARMS, N), "turbine": "T1", "origin": np.tile(origins, 2)})
    target = rng.uniform(0, 2, (2 * N, 168))
    med = {meth: np.clip(target + rng.normal(0.05 * i, 0.3, target.shape), 0, None)
           for i, meth in enumerate(m.METHODS)}
    stored = {}
    for meth in m.METHODS:
        stored[meth] = {}
        for f in FARMS:
            rows = (windows["farm"] == f).to_numpy()
            err = np.abs(target[rows] - med[meth][rows]) / study.FARMS[f]["rated_mw"]
            stored[meth][f] = {str(d): {"mae": 100 * err[:, 24 * (d - 1):24 * d].mean()} for d in range(1, 8)}
        stored[meth]["farm_average"] = {d: {"mae": np.mean([stored[meth][f][d]["mae"] for f in FARMS])}
                                        for d in stored[meth][FARMS[0]]}
    if tamper:
        stored["B"]["kelmarsh"]["3"]["mae"] += 0.01
    (tmp_path / "scores_test.json").write_text(json.dumps({"by_lead_day": stored}))
    monkeypatch.setattr(study, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(m.predictions, "scored_windows", lambda split: windows)
    monkeypatch.setattr(m.posthoc, "medians", lambda methods, split, w: {k: med[k] for k in methods})
    monkeypatch.setattr(m.features, "window_scada", lambda w, part: {"power": target})
    return windows, target, med


def test_lead_days_match_the_stored_values_and_give_the_differences(tmp_path, monkeypatch):
    windows, target, med = synthetic(tmp_path, monkeypatch)
    out, _ = m.lead_days("test")
    assert out["windows"] == {"kelmarsh": N, "penmanshiel": N}
    rated = {f: study.FARMS[f]["rated_mw"] for f in FARMS}
    by_farm = {f: 100 * np.mean(np.abs(target - med["A"])[(windows["farm"] == f).to_numpy(), 96:168]) / rated[f]
               for f in FARMS}
    assert out["mae"]["5-7"]["A"]["farm_average"] == pytest.approx(np.mean(list(by_farm.values())))
    d = out["differences"]["5-7"]["A minus nwp_fitted"]
    assert d["difference"] == pytest.approx(out["mae"]["5-7"]["A"]["farm_average"]
                                            - out["mae"]["5-7"]["nwp_fitted"]["farm_average"])
    assert d["ci95"][0] <= d["difference"] <= d["ci95"][1]
    assert set(out["differences"]["1"]) == {"A minus nwp_fitted", "A minus B"}


def test_lead_days_refuse_a_value_that_differs_from_the_score_file(tmp_path, monkeypatch):
    synthetic(tmp_path, monkeypatch, tamper=True)
    with pytest.raises(ValueError, match="differs from the stored score file"):
        m.lead_days("test")
