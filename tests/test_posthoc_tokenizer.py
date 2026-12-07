"""scripts/posthoc_tokenizer.py on synthetic series with a stand-in tokenizer (no weights)."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch

from src.data import study

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_tokenizer", ROOT / "scripts" / "posthoc_tokenizer.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

FARMS = ["kelmarsh", "penmanshiel"]


def test_sample_draws_per_farm_without_replacement_and_keeps_the_order():
    w = pd.DataFrame({"farm": ["kelmarsh"] * 10 + ["penmanshiel"] * 3, "i": range(13)})
    s = m.sample(w, 4)
    assert s["farm"].value_counts().to_dict() == {"kelmarsh": 4, "penmanshiel": 3}
    assert s["i"].is_monotonic_increasing and s["i"].is_unique
    assert s.equals(m.sample(w, 4)) and not s.equals(m.sample(w, 4, seed=1))
    assert m.sample(w, None) is w


def test_errors_per_span_and_farm():
    w = pd.DataFrame({"farm": FARMS})
    truth = np.zeros((2, m.C + m.H))
    power = truth.copy()
    power[0, m.C:m.C + 24] = 0.1 * study.FARMS["kelmarsh"]["rated_mw"]  # 10% of rated on day 1 at Kelmarsh
    e = m.errors(power, truth, w)
    assert e["forecast_hours_1_24"]["mae"]["kelmarsh"] == pytest.approx(10.0)
    assert e["forecast_hours_1_24"]["rmse"]["kelmarsh"] == pytest.approx(10.0)
    assert e["forecast_hours_1_168"]["mae"]["kelmarsh"] == pytest.approx(10.0 * 24 / 168)
    assert e["forecast_hours_1_168"]["rmse"]["kelmarsh"] == pytest.approx(10.0 * np.sqrt(24 / 168))
    assert e["history_hours"]["mae"]["farm_average"] == 0
    assert e["forecast_hours_1_24"]["mae"]["farm_average"] == pytest.approx(5.0)


class Identity:
    """A tokenizer whose tokens are the clipped series and whose decoding gives them back."""

    def decode(self, seqs, half):
        assert half
        return seqs[0]


def test_round_trip_with_lossless_tokens_leaves_only_the_clipping(monkeypatch):
    rng = np.random.default_rng(0)
    n = 4
    w = pd.DataFrame({"farm": ["kelmarsh", "kelmarsh", "penmanshiel", "penmanshiel"]})
    rated = np.array([study.FARMS[f]["rated_mw"] for f in w["farm"]])
    # every value within 2 sd of its window's history, so nothing is clipped ...
    hist = rng.uniform(0.5, 1.5, (n, m.C, 6))
    hist[..., m.wb.POWER] *= rated[:, None] / 2
    hist[0, :, m.wb.POWER] = rated[0] * rng.uniform(0.48, 0.52, m.C)
    target = {c: rng.uniform(0.5, 1.5, (n, m.H)) for c in m.wb.FEATURES}
    target["power"] = target["power"] * rated[:, None] / 2
    target["power"][0] = rated[0] * rng.uniform(0.48, 0.52, m.H)
    target["power"][0, 5] = rated[0]  # ... except one hour far above window 0's history: clipped at +5 sd
    monkeypatch.setattr(m.B, "history", lambda windows, variant: hist)
    monkeypatch.setattr(m.features, "window_scada", lambda windows, part, columns: target)
    monkeypatch.setattr(m.B, "load_tokenizer", lambda device: Identity())
    monkeypatch.setattr(m.wb, "tokens", lambda tok, x: (torch.clip(x, -m.wb.CLIP, m.wb.CLIP),) * 2)
    out = m.round_trip(w)
    for span in m.SPANS:
        for k in ("mae", "rmse"):
            assert out["tokens"][span][k] == pytest.approx(out["clipping_only"][span][k])
    assert out["tokens"]["history_hours"]["mae"]["farm_average"] == pytest.approx(0, abs=1e-4)
    assert out["tokens"]["forecast_hours_1_24"]["mae"]["kelmarsh"] > 0.01
    assert out["share_of_forecast_hour_power_beyond_clip"] == pytest.approx(1 / (n * m.H))
