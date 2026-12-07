"""scripts/posthoc_interval_seeds.py on synthetic score files and a stand-in bootstrap."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_interval_seeds", ROOT / "scripts" / "posthoc_interval_seeds.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def test_near_zero_reads_either_end():
    assert m.near_zero([0.004, 0.2]) and m.near_zero([-0.3, -0.005]) and m.near_zero([-0.001, 0.001])
    assert not m.near_zero([0.0051, 0.2]) and not m.near_zero([-0.3, -0.0051])


def test_interval_of_and_pair_names():
    s = {"ci95": [1, 2], "verdict": "beats", "ci975": [0, 3], "verdict_975": "tie"}
    assert m.interval_of(s, "ci95") == ([1, 2], "beats") and m.interval_of(s, "ci975") == ([0, 3], "tie")
    assert m.pair_name("v", "B vs A") == "B2 vs A2" and m.pair_name("v", "A vs A_no_history") == "A2 vs A_no_history"
    assert m.pair_name("t", "B vs A") == "B vs A"


def test_entries_list_each_verdict_once_with_the_criterion_pairings(monkeypatch):
    monkeypatch.setattr(m, "VERDICTS", [
        ("Here", "says", ["t", "v"], ["B vs A"], ["mae"], ["24"], ["kelmarsh", "farm_average"], "ci95"),
        ("There", "again", ["t"], ["B vs A"], ["mae"], ["24"], ["farm_average"], "ci95")])
    seed_verdicts = {"B": {"A": {"pairings": ["S1 vs S2"]}}}
    files = {"t": {"farms": ["kelmarsh"]}, "v": {"farms": ["hill_of_towie"]},
             **{r: {"seed_verdicts": seed_verdicts} for r in ("st", "sc", "std", "scd")}}
    out = m.entries(files)
    listed = [e for e in out if e[0] != m.CRITERION]
    assert listed == [("Here: says", "t", "B vs A", "mae", "24", "kelmarsh", "ci95"),
                      ("Here: says", "t", "B vs A", "mae", "24", "farm_average", "ci95"),
                      ("Here: says", "v", "B2 vs A2", "mae", "24", "farm_average", "ci95"),
                      ("There: again", "t", "B vs A", "mae", "24", "farm_average", "ci95")]
    criterion = [e for e in out if e[0] == m.CRITERION]
    assert len(criterion) == 4 * 8  # four runs, the 97.5% interval at 24 h and seven 95% intervals
    assert ("st", "S1 vs S2", "mae", "24", "farm_average", "ci975") in [e[1:] for e in criterion]


def test_robustness_checks_seed_0_and_counts_the_other_seeds(monkeypatch):
    monkeypatch.setattr(m, "OTHER_SEEDS", range(1, 5))
    monkeypatch.setattr(m, "LARGE", 50)
    calls = []

    def compute(seed, n):
        calls.append((seed, n))
        if seed == 0:
            return ([0.001, 0.02] if n == m.posthoc.RESAMPLES else [-0.0005, 0.021]), ("beats" if n == m.posthoc.RESAMPLES
                                                                                    else "tie")
        return [0.001 * (seed - 2), 0.02], "beats" if seed > 2 else "tie"

    out = m.robustness(compute, [0.001, 0.02], "beats")
    assert calls[0] == (0, m.posthoc.RESAMPLES) and calls[-1] == (0, 50) and len(calls) == 6
    assert out["other_seeds"]["n"] == 4 and out["other_seeds"]["same_verdict"] == 2
    assert out["other_seeds"]["verdicts"] == {"beats": 2, "tie": 2, "loses": 0}
    assert out["other_seeds"]["lower_end"] == {"min": -0.001, "median": pytest.approx(0.0005), "max": 0.002}
    assert out["resamples_200000"] == {"ci": [-0.0005, 0.021], "verdict": "tie", "same_verdict": False}
    with pytest.raises(ValueError, match="seed 0 gives"):
        m.robustness(compute, [0.0011, 0.02], "beats")
