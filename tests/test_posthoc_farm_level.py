"""scripts/posthoc_farm_level.py on synthetic windows with a missing turbine."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_farm_level", ROOT / "scripts" / "posthoc_farm_level.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

TURBINES = ["T1", "T2", "T3"]
DAY = pd.Timedelta(days=1)


def windows_with_a_gap():
    """Three start times; T2 has no window at the second."""
    start = pd.Timestamp("2024-03-15", tz="UTC")
    rows = [(t, start + d * DAY) for d in range(3) for t in TURBINES if not (t == "T2" and d == 1)]
    w = pd.DataFrame(rows, columns=["turbine", "origin"]).sample(frac=1, random_state=0).reset_index(drop=True)
    target = np.stack([np.full(4, 1.0 + TURBINES.index(t)) for t in w["turbine"]])  # 1, 2 or 3 MW
    forecast = target + 0.5
    return w, target, forecast


@pytest.mark.parametrize("rule, starts, counts", [("complete", [0, 2], [3, 3]), ("present", [0, 1, 2], [3, 2, 3])])
def test_farm_totals_sum_the_turbines_present_under_each_rule(rule, starts, counts):
    w, target, forecast = windows_with_a_gap()
    first = pd.Timestamp("2024-03-15", tz="UTC")
    kept, pred, meas, capacity = m.farm_totals(w, {"X": forecast}, target, TURBINES, 2.0, rule)
    assert kept["origin"].tolist() == [first + d * DAY for d in starts]
    assert kept["turbines"].tolist() == counts
    assert capacity.tolist() == [2.0 * c for c in counts]
    full, gap = 6.0, 4.0  # 1 + 2 + 3 MW, and without T2
    expected = [gap if c == 2 else full for c in counts]
    assert meas[:, 0].tolist() == expected
    assert np.allclose(pred["X"] - meas, 0.5 * np.array(counts)[:, None])


def test_farm_totals_refuse_more_windows_than_turbines():
    w, target, forecast = windows_with_a_gap()
    with pytest.raises(ValueError, match="more windows than the farm has turbines"):
        m.farm_totals(w, {"X": forecast}, target, TURBINES[:2], 2.0, "present")


def test_scores_give_mae_order_and_skill_from_farm_sums():
    rng = np.random.default_rng(2)
    n = 60
    farms = ["kelmarsh", "penmanshiel"]
    sums = {h: {f: {meth: {"abs": rng.uniform(0.1, 0.2, n) * h * (1 + 0.2 * i)} for i, meth in enumerate(m.METHODS)}
                for f in farms} for h in m.HORIZONS}
    block = {f: np.arange(n) // 5 for f in farms}
    out = m.scores(sums, block, farms, {f: n for f in farms})
    assert out["order_lowest_first"]["24"] == m.METHODS
    one = out["mae"]["48"]["B"]
    assert one["kelmarsh"] == pytest.approx(100 * sums[48]["kelmarsh"]["B"]["abs"].sum() / (48 * n))
    assert one["farm_average"] == pytest.approx((one["kelmarsh"] + one["penmanshiel"]) / 2)
    s = out["skill"]["A vs nwp_fitted"]["24"]["farm_average"]
    a, fit = out["mae"]["24"]["A"]["farm_average"], out["mae"]["24"]["nwp_fitted"]["farm_average"]
    assert s["skill"] == pytest.approx(1 - a / fit)
