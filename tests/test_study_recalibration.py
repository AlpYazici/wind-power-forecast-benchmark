"""src/study/recalibration.py: the protocol's rolling recalibration on synthetic forecasts."""

import numpy as np
import pandas as pd
import pytest

from src.study import recalibration as R
from src.study.predictions import QUANTILES

RATED = 2.05  # Kelmarsh


def dense_set(days, start="2024-03-15", seed=0, spread=0.1):
    """One Kelmarsh dense window a day: a median m, quantiles m + spread * z_q, and power 0.2 + 0.5 m + noise."""
    rng = np.random.default_rng(seed)
    origins = pd.date_range(start, periods=days, freq="D", tz="UTC")
    m = rng.uniform(0.2, 1.8, (days, 168))
    z = np.array([-1.645, -1.282, -1.036, -0.842, -0.674, -0.524, -0.385, -0.253, -0.126, 0.0,
                  0.126, 0.253, 0.385, 0.524, 0.674, 0.842, 1.036, 1.282, 1.645])
    values = np.sort(m[:, :, None] + spread * z, axis=2)
    target = 0.2 + 0.5 * m + rng.normal(0, 0.2, m.shape)
    return pd.DataFrame({"farm": "kelmarsh", "origin": origins}), values, target


def test_quantile_levels_and_spread_grid():
    assert len(QUANTILES) == 19 and R.SPREAD_FACTORS[0] == 0.5 and R.SPREAD_FACTORS[-1] == 3.0
    assert len(R.SPREAD_FACTORS) == 26


def test_fit_recovers_the_linear_correction_and_widens_a_too_narrow_band():
    _, values, target = dense_set(200, spread=0.02)
    a, b, s = R.fit(values[:, :24], target[:, :24], RATED)
    assert a == pytest.approx(0.2, abs=0.02) and b == pytest.approx(0.5, abs=0.02)
    assert s == R.SPREAD_FACTORS[-1]  # a band of +-0.03 MW against noise of 0.2 MW needs the widest factor


def test_only_dense_windows_that_ended_within_42_days_before_the_origin_are_used():
    dense, values, target = dense_set(120)
    window = pd.DataFrame({"farm": ["kelmarsh"], "origin": [pd.Timestamp("2024-06-20", tz="UTC")]})
    raw = dense_set(1, start="2024-06-20", seed=9)[1]
    before, log = R.recalibrate(window, raw, dense, values, target)
    ended = dense["origin"] + pd.Timedelta(hours=168)
    used = (dense["origin"] >= window["origin"][0] - pd.Timedelta(days=42)) & (ended <= window["origin"][0])
    assert log["n_origins"].iloc[0] == used.sum() == 36
    changed = target.copy()
    changed[~used.to_numpy()] += 1.0  # windows that end after the origin or start before the 42 days
    after, _ = R.recalibrate(window, raw, dense, values, changed)
    np.testing.assert_array_equal(before, after)
    changed[used.to_numpy()] += 1.0
    assert not np.array_equal(before, R.recalibrate(window, raw, dense, values, changed)[0])


def test_raw_forecast_is_kept_with_fewer_than_21_origins():
    dense, values, target = dense_set(30)
    window = pd.DataFrame({"farm": ["kelmarsh"], "origin": [pd.Timestamp("2024-04-10", tz="UTC")]})
    raw = dense_set(1, start="2024-04-10", seed=9)[1]
    out, log = R.recalibrate(window, raw, dense, values, target)
    assert log["n_origins"].iloc[0] == 20 and log["a"].isna().all()
    np.testing.assert_array_equal(out, raw)


def test_a_point_forecast_stays_a_point_and_is_clipped():
    dense, values, target = dense_set(60)
    point = np.repeat(values[:, :, 9:10], 19, axis=2)
    window = pd.DataFrame({"farm": ["kelmarsh"], "origin": [pd.Timestamp("2024-05-14", tz="UTC")]})
    raw = np.full((1, 168, 19), 1.0)
    raw[0, :24] = 2.04
    out, log = R.recalibrate(window, raw, dense, point, target)
    assert (np.ptp(out, axis=2) == 0).all()
    first = log.iloc[0]
    assert out[0, 0, 0] == pytest.approx(min(first["a"] + first["b"] * 2.04, RATED))
    assert (out >= 0).all() and (out <= RATED).all()
