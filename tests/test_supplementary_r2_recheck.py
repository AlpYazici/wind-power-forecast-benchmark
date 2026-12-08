"""Tests for scripts/supplementary_r2_recheck.py's comparison of stored and recomputed results."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("supplementary_r2_recheck",
                                               ROOT / "scripts" / "supplementary_r2_recheck.py")
rc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rc)


def test_identical_results():
    a = {"x": [1.0, 2, float("nan")], "y": {"z": 0.5, "t": "tie"}}
    c = rc.compare(a, {"x": [1.0, 2, float("nan")], "y": {"z": 0.5, "t": "tie"}})
    assert c == {"numbers": 4, "identical": 4, "largest_difference": 0.0, "other_differences": []}


def test_rounding_differences_are_counted_and_measured():
    c = rc.compare({"x": [1.0, 2.0]}, {"x": [1.0 + 4e-16, 2.0]})
    assert (c["numbers"], c["identical"], c["other_differences"]) == (2, 1, [])
    assert 0 < c["largest_difference"] < 1e-15


def test_other_differences_are_listed():
    c = rc.compare({"a": "loses", "b": [1], "c": 1}, {"a": "tie", "b": [1, 2], "d": 1})
    assert c["other_differences"] == [": keys differ", "/a: differs", "/b: lengths differ"]
