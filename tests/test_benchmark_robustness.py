"""Tests for scripts/benchmark_robustness.py (skill across seeds and block lengths)."""

import importlib.util
import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tests.stored_paths import current

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("benchmark_robustness", ROOT / "scripts" / "benchmark_robustness.py")
sr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sr)

HOT_MEASURED = [
    "outputs/benchmark/baselines_hot2020/results_windfm.json",
    "outputs/benchmark/seed_check/measured_seed1/results_windfm.json",
]
HOT_APP = [
    "outputs/benchmark/weather_history_hot2020/results_weather_history.json",
    "outputs/benchmark/seed_check/weather_history_seed1/results_weather_history.json",
]


def test_reproduces_the_stored_hill_of_towie_file():
    stored = json.loads((ROOT / "outputs/benchmark/seed_check/skill_robustness.json").read_text())
    stored.pop("command")
    assert sr.robustness(HOT_MEASURED, HOT_APP) == current(stored)


def _results_file(folder: Path, seed: int, datasets=("farm",)) -> str:
    """A small benchmark_measured_history.py result file: 3 turbines, 12 windows, random error sums."""
    rng = np.random.default_rng(seed)
    t0 = pd.Timestamp("2024-01-01", tz="UTC")
    windows = []
    for i in range(12):
        origin = t0 + pd.Timedelta(hours=240 + 100 * i)
        record = {"turbine": f"T{i % 3}", "origin": origin.isoformat(), "block": (240 + 100 * i) // 336}
        for h in ("24", "168"):
            methods = ["windfm", *sr.ev.BASELINES]
            record[h] = {
                "abs_err_sum": {m: float(rng.uniform(5, 20)) for m in methods},
                "sq_err_sum": {m: float(rng.uniform(5, 20)) for m in methods},
                "crps_sum": {m: float(rng.uniform(3, 15)) for m in ("windfm", "climatology")},
            }
        windows.append(record)
    payload = {
        "seed": seed,
        "pred_horizons": [24, 168],
        "results": {d: {"24": {"skill": {}}, "168": {"skill": {}}} for d in datasets},
        "protocol": {d: {"t0": t0.isoformat()} for d in datasets},
        "windows": {d: windows for d in datasets},
    }
    path = folder / f"seed{seed}_{len(datasets)}.json"
    path.write_text(json.dumps(payload))
    return str(path)


def test_measured_files_alone_give_the_measured_comparisons():
    with tempfile.TemporaryDirectory() as tmp:
        files = [_results_file(Path(tmp), seed) for seed in (0, 1)]
        out = sr.robustness(files, [])
    assert out["seeds"] == [0, 1]
    assert out["files"] == {"measured": files, "app": []}
    assert list(out["errors_mw"]) == ["windfm_measured"]
    assert all(label.startswith("windfm_measured vs ") for label in out["skill"])
    assert len(out["skill"]) == len(sr.ev.BASELINES) + 1
    pooled = out["skill"]["windfm_measured vs blend"]["168"]["mae"]["pooled_over_seeds"]
    assert "per_turbine_n_positive_of_3" in pooled
    assert "app_clip" not in out["what"]


def test_file_with_two_datasets_is_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        files = [_results_file(Path(tmp), seed, datasets=("a", "b")) for seed in (0, 1)]
        with pytest.raises(ValueError, match="2 datasets"):
            sr.robustness(files, [])
