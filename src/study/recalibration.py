"""The rolling recalibration of docs/study_protocol.md (Changes, 5 December
2026, amendment 3), applied identically to every forecast-driven method.

For one method, farm and lead day d (forecast hours 24d - 23 to 24d), a window
with origin O is corrected with the method's own raw forecasts on the
dense-grid windows of the same farm whose 168 target hours all lie in the
TRAILING_DAYS days before O. Each quantile q becomes m' + s (a + b q - m'),
with m' = a + b m the corrected median, a and b from a least-squares fit of the
measured power on the median m over the hours of lead day d of those windows,
and s the factor of SPREAD_FACTORS with the lowest probabilistic score on the
same hours; the result is clipped to [0, rated] and sorted. With fewer than
MIN_ORIGINS distinct origins among those windows, the raw forecast is kept.
"""

import numpy as np
import pandas as pd

from src.data import study
from src.study.predictions import QUANTILES

TRAILING_DAYS = 42
MIN_ORIGINS = 21
SPREAD_FACTORS = np.round(np.arange(0.5, 3.0001, 0.1), 1)
DAYS = study.HORIZON_HOURS // 24


def _apply(values: np.ndarray, a: float, b: float, s: float, rated: float) -> np.ndarray:
    """Corrected quantiles of *values* (..., 19)."""
    median = a + b * values[..., 9:10]
    return np.sort(np.clip(median + s * (a + b * values - median), 0.0, rated), axis=-1)


def _score(values: np.ndarray, y: np.ndarray) -> float:
    """Probabilistic score: twice the mean pinball loss over the 19 levels."""
    diff = y[..., None] - values
    return float(2 * np.maximum(QUANTILES * diff, (QUANTILES - 1) * diff).mean())


def fit(values: np.ndarray, y: np.ndarray, rated: float) -> tuple[float, float, float]:
    """(a, b, s) from the hours of one lead day: *values* (n, 24, 19), *y* (n, 24)."""
    m, obs = values[..., 9].ravel(), y.ravel()
    b, a = np.polyfit(m, obs, 1) if np.ptp(m) > 0 else (0.0, float(obs.mean()))
    scores = [_score(_apply(values, a, b, s, rated), y) for s in SPREAD_FACTORS]
    return float(a), float(b), float(SPREAD_FACTORS[int(np.argmin(scores))])


def recalibrate(windows: pd.DataFrame, values: np.ndarray, dense: pd.DataFrame, dense_values: np.ndarray,
                dense_target: np.ndarray) -> tuple[np.ndarray, pd.DataFrame]:
    """Recalibrated *values* (n, 168, 19; MW) of *windows* (farm, origin), from
    the same method's raw *dense_values* on the *dense* windows (farm, origin)
    and their measured power *dense_target* (n_dense, 168; MW). Returns the
    corrected values and one row per window and lead day with a, b, s and the
    number of origins fitted on (a = NaN where the raw forecast was kept)."""
    out = values.copy()
    log = []
    dense_end = dense["origin"] + pd.Timedelta(hours=study.HORIZON_HOURS)
    fits: dict = {}
    for i, (farm, origin) in enumerate(zip(windows["farm"], windows["origin"])):
        use = ((dense["farm"] == farm) & (dense["origin"] >= origin - pd.Timedelta(days=TRAILING_DAYS))
               & (dense_end <= origin)).to_numpy()
        key = (farm, use.tobytes())
        n_origins = dense.loc[use, "origin"].nunique()
        for d in range(DAYS):
            hours = slice(24 * d, 24 * (d + 1))
            if n_origins < MIN_ORIGINS:
                log.append((farm, origin, d + 1, np.nan, np.nan, np.nan, n_origins))
                continue
            if (key, d) not in fits:
                fits[(key, d)] = fit(dense_values[use, hours], dense_target[use, hours], study.FARMS[farm]["rated_mw"])
            a, b, s = fits[(key, d)]
            out[i, hours] = _apply(values[i, hours], a, b, s, study.FARMS[farm]["rated_mw"])
            log.append((farm, origin, d + 1, a, b, s, n_origins))
    return out, pd.DataFrame(log, columns=["farm", "origin", "lead_day", "a", "b", "s", "n_origins"])
