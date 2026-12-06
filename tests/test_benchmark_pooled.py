"""Tests for scripts/benchmark_pooled.py (the evaluation pooled over the wind farms)."""

import importlib.util
import json
from pathlib import Path

import numpy as np

from src.evaluation.metrics import block_bootstrap
from tests.stored_paths import current

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("benchmark_pooled", ROOT / "scripts" / "benchmark_pooled.py")
pe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pe)

STORED = ROOT / "outputs" / "benchmark" / "pooled" / "results_pooled.json"


def test_reproduces_the_stored_file():
    stored = json.loads(STORED.read_text())
    stored.pop("command")
    assert json.loads(json.dumps(pe.pooled())) == current(stored)


def test_docs_tables_match_the_stored_results():
    stored = json.loads(STORED.read_text())
    doc = (ROOT / "docs" / "benchmark.md").read_text()
    for table in pe.markdown_tables(stored):
        assert table in doc, f"table not in docs/benchmark.md:\n{table}"
    assert pe.readme_table(stored) in (ROOT / "README.md").read_text()


def _windows(abs_err: list[tuple[float, float]], blocks: list[int]) -> list[dict]:
    """Windows of a 24 h horizon with given absolute-error sums of WindFM and persistence,
    the error being the same in every hour."""
    return [{"turbine": "T1", "block": b,
             "24": {"abs_err_sum": {"windfm": m, "persistence": r},
                    "sq_err_sum": {"windfm": m ** 2 / 24, "persistence": r ** 2 / 24}}}
            for (m, r), b in zip(abs_err, blocks)]


def test_by_window_and_farm_average_weight_the_farms_differently():
    # Farm A (rated 2 MW, 3 windows): WindFM MAE 0.25 of rated, persistence 0.5.
    # Farm B (rated 1 MW, 1 window): WindFM 0.5 of rated, persistence 0.25.
    farms = {
        "a": {"rated_mw": 2.0, "windows": _windows([(12.0, 24.0)] * 3, [0, 1, 2])},
        "b": {"rated_mw": 1.0, "windows": _windows([(12.0, 6.0)], [0])},
    }
    s = pe.pooled_skill(farms, "windows", "24", "persistence", "mae", [["a"], ["b"]], seed=0)
    by_window = 1 - (3 * 6 + 12) / (3 * 12 + 6)  # errors in units of rated power, summed over windows
    farm_average = 1 - (0.25 + 0.5) / (0.5 + 0.25)
    assert np.isclose(s["by_window"]["skill"], by_window)
    assert np.isclose(s["farm_average"]["skill"], farm_average)
    errors = pe.error_table(farms, "windows", ["windfm", "persistence"], ["24"])["mae"]["24"]
    assert np.isclose(errors["windfm"]["a"], 25.0) and np.isclose(errors["windfm"]["b"], 50.0)
    assert np.isclose(errors["windfm"]["by_window"], 100 * 30 / 96)
    assert np.isclose(errors["windfm"]["farm_average"], 37.5)
    rmse = pe.error_table(farms, "windows", ["windfm"], ["24"])["rmse"]["24"]["windfm"]
    assert np.isclose(rmse["by_window"], 100 * np.sqrt((3 * 0.25 ** 2 + 0.5 ** 2) / 4))
    assert np.isclose(rmse["farm_average"], 37.5)


def test_one_farm_is_resampled_like_evaluate():
    rng = np.random.default_rng(1)
    sums = rng.random((10, 3))
    blocks = np.array([0, 0, 1, 2, 2, 2, 4, 5, 5, 7])
    resampled = pe.resampled_sums({"a": sums}, {"a": blocks}, [["a"]], seed=3)
    for col in range(3):
        expected = block_bootstrap(sums, blocks, lambda s: s[col], pe.ev.N_BOOTSTRAP, 3)
        np.testing.assert_allclose(resampled[:, 0, col], expected)


def test_farms_in_one_stratum_share_their_blocks():
    sums = np.arange(8.0).reshape(4, 2)
    blocks = np.array([0, 1, 1, 3])
    joint = pe.resampled_sums({"a": sums, "b": sums.copy()}, {"a": blocks, "b": blocks}, [["a", "b"]], seed=0)
    np.testing.assert_array_equal(joint[:, 0], joint[:, 1])
    separate = pe.resampled_sums({"a": sums, "b": sums.copy()}, {"a": blocks, "b": blocks}, [["a"], ["b"]], seed=0)
    assert not np.array_equal(separate[:, 0], separate[:, 1])


def test_tally_counts_the_farms_and_names_those_without_a_result():
    farms = {f: {"name": f.upper(), "skill": {"blend": {"mae": {"verdict": v}}}}
             for f, v in (("a", "beats"), ("b", "tie"), ("c", "tie"))}
    t = pe.tally(farms, lambda d: d["skill"], "blend", "mae", ("not scored", ["D"]))
    assert (t["beats"], t["ties"], t["loses"]) == (1, 2, 0)
    assert t["statement"] == "beats at 1 of 4 farms (A), ties at 2 (B, C), loses at 0; not scored at 1 (D)"
