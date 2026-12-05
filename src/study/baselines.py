"""The baselines of docs/study_protocol.md on any windows of the index, as
arrays (n windows, 168 hours, 19 quantiles) in MW, the prediction store's
format. A point forecast fills all 19 quantiles.

  persistence    the last measured hourly power before the origin
  climatology    the turbine's mean power over the year before the window's year
  climatological_distribution
                 the 19 quantiles of that year's hourly power (its median is
                 the climatology_median of docs/evaluation.md)
  blend          climatology + rho(k) x (last power - climatology), rho the
                 lag-k autocorrelation of the same year
  nwp_library    the window's forecast hub-height wind through the library curve
  nwp_fitted     the same wind through the fitted curve (2017-2022)

"The year before" is the hourly table's hours from 00:00 on 1 January to
00:00 on 1 January of the next year, the span of the reference files of
docs/evaluation.md; the statistics are those of
src/evaluation/baselines.py. The forecast wind is that of
src/study/features.py: the analysis for training and validation windows, the
issued run for 2024 and 2025.
"""

from functools import cache

import numpy as np
import pandas as pd

from src.data import study
from src.evaluation import baselines as naive
from src.study import features
from src.study.predictions import QUANTILES

METHODS = ["persistence", "climatology", "climatological_distribution", "blend", "nwp_library", "nwp_fitted"]
FORECAST_DRIVEN = ["nwp_library", "nwp_fitted"]


@cache
def reference(farm: str, year: int) -> dict:
    """src.evaluation.baselines.reference_statistics of *farm*'s hourly power
    in *year*, per turbine, plus the 19 quantiles of each turbine's values."""
    table = study.read_hourly(farm)
    start = pd.Timestamp(f"{year}-01-01", tz="UTC")
    ref = table[(table["time"] >= start) & (table["time"] <= start + pd.DateOffset(years=1))]
    stats = naive.reference_statistics(ref, study.HORIZON_HOURS)
    for s in stats.values():
        s["quantiles"] = np.quantile(s["values"], QUANTILES)
    return stats


def point(x: np.ndarray) -> np.ndarray:
    """(n, 168) point forecasts as (n, 168, 19)."""
    return np.repeat(np.asarray(x, dtype=np.float64)[:, :, None], len(QUANTILES), axis=2)


def forecasts(windows: pd.DataFrame, methods=METHODS) -> dict[str, np.ndarray]:
    """Each baseline in *methods* for *windows* (rows of the window index)."""
    out = {}
    last = features.window_scada(windows, "history")["power"][:, -1]
    stats = [reference(f, o.year - 1)[t] for f, t, o in zip(windows["farm"], windows["turbine"], windows["origin"])]
    clim = np.array([s["mean"] for s in stats])
    horizon = study.HORIZON_HOURS
    if "persistence" in methods:
        out["persistence"] = point(np.stack([naive.persistence_forecast([p], horizon) for p in last]))
    if "climatology" in methods:
        out["climatology"] = point(np.repeat(clim[:, None], horizon, axis=1))
    if "climatological_distribution" in methods:
        out["climatological_distribution"] = np.repeat(np.stack([s["quantiles"] for s in stats])[:, None, :],
                                                       horizon, axis=1)
    if "blend" in methods:
        out["blend"] = point(np.stack([naive.blend_forecast(p, s["mean"], s["rho"][:horizon])
                                       for p, s in zip(last, stats)]))
    if set(FORECAST_DRIVEN) & set(methods):
        wind = features.window_weather(windows)["wind_speed"][:, features.PRE_HOURS:]
        for name, curve in (("nwp_library", features.library_curve), ("nwp_fitted", features.fitted_curve)):
            if name in methods:
                mw = np.empty_like(wind)
                for farm in windows["farm"].unique():
                    rows = (windows["farm"] == farm).to_numpy()
                    mw[rows] = curve(farm)(wind[rows])
                out[name] = point(mw)
    return out
