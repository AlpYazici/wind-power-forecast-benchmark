"""The forecast steps of the WindSight app, as backtested by scripts/benchmark_weather_history.py.

The app built a turbine's history from Open-Meteo weather (hub-height wind
through the turbine's power curve), let WindFM sample continuations of it and
clipped each sample to the turbine's limits. The app itself is no longer in
the repository. Its steps stay because the earlier evaluation scores them
(docs/benchmark.md, "The app's own pipeline against measured output") and the
study's protocol builds the history of its app-eligible variants as
prepare_model_inputs does.
"""

from __future__ import annotations

import logging
from typing import Optional

import numpy as np
import pandas as pd

from src.data.scada import WINDFM_FEATURES
from src.models.windfm_wrapper import MAX_CONTEXT
from src.data.power_curve import generate_synthetic_power, apply_physical_constraints

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
FORECAST_HOURS = 168  # 7 days
# Sampled futures per forecast in the app; scripts/benchmark_weather_history.py scores the
# first SAMPLE_COUNT of its samples as the app's forecast.
SAMPLE_COUNT = 30
TEMPERATURE = 1.0
TOP_P = 1.0


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------
def _split_history_forecast(
    df: pd.DataFrame,
    now: Optional[pd.Timestamp] = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a weather DataFrame into history (past) and forecast (future).

    The split point is *now*, by default the current UTC time rounded down to
    the nearest hour.
    """
    if now is None:
        now = pd.Timestamp.now(tz="UTC").floor("h")
    history = df[df["time"] <= now].copy()
    forecast = df[df["time"] > now].copy()
    return history, forecast


def _fill_synthetic_power(
    df: pd.DataFrame,
    turbine_name: str,
) -> pd.DataFrame:
    """Fill the ``power`` column with synthetic power from the turbine curve.

    Power is stored in **MW** to match WindFM conventions.
    """
    df = df.copy()
    power_mw = generate_synthetic_power(df["wind_speed"].values, turbine_name)
    df["power"] = power_mw
    return df


def _prepare_context(
    history: pd.DataFrame,
    max_len: int = MAX_CONTEXT,
) -> pd.DataFrame:
    """Trim history to at most *max_len* most-recent rows."""
    if len(history) > max_len:
        return history.iloc[-max_len:].reset_index(drop=True)
    return history.reset_index(drop=True)


def _generate_forecast_timestamps(
    last_history_time: pd.Timestamp,
    hours: int = FORECAST_HOURS,
) -> pd.DatetimeIndex:
    """Create hourly timestamps starting one hour after *last_history_time*."""
    return pd.date_range(
        start=last_history_time + pd.Timedelta(hours=1),
        periods=hours,
        freq="h",
        tz="UTC",
    )


# ---------------------------------------------------------------------------
# Pipeline steps (scored by scripts/benchmark_weather_history.py)
# ---------------------------------------------------------------------------
def prepare_model_inputs(
    weather_df: pd.DataFrame,
    turbine_model: str,
    now: Optional[pd.Timestamp] = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split weather at *now* (default: the current hour) and derive power.

    Returns ``(history, forecast)``: the weather rows up to *now* with power
    from the turbine's power curve (WindFM's input), and the next
    FORECAST_HOURS rows of weather, whose ``power`` column is the power curve
    applied to the forecast-hour wind. Missing weather is forward- and then
    back-filled.
    """
    # ---- 3. Split into history / forecast -----------------------------------
    history, forecast = _split_history_forecast(weather_df, now)

    if history.empty:
        raise RuntimeError("No historical weather data available. Cannot run inference.")

    # Ensure we have at least some forecast timestamps
    if forecast.empty or len(forecast) < FORECAST_HOURS:
        # Generate the remaining timestamps from the end of history
        last_hist_time = history["time"].iloc[-1]
        needed = FORECAST_HOURS
        all_fc_times = _generate_forecast_timestamps(last_hist_time, needed)
        if not forecast.empty:
            # Keep existing forecast rows, pad the rest
            existing_times = set(forecast["time"])
            missing_times = [t for t in all_fc_times if t not in existing_times]
            if missing_times:
                pad = pd.DataFrame({"time": missing_times})
                for col in WINDFM_FEATURES:
                    pad[col] = np.nan
                forecast = pd.concat([forecast, pad], ignore_index=True)
                forecast = forecast.sort_values("time").reset_index(drop=True)
        else:
            forecast = pd.DataFrame({"time": all_fc_times})
            for col in WINDFM_FEATURES:
                forecast[col] = np.nan

    # Trim forecast to exactly FORECAST_HOURS
    forecast = forecast.iloc[:FORECAST_HOURS].copy()

    # ---- 4 & 5. Synthetic power for history ---------------------------------
    history = _fill_synthetic_power(history, turbine_model)

    # ---- 6. Synthetic power for forecast (initial estimate) -----------------
    # For any NaN weather columns in the forecast, forward-fill from history
    full_df = pd.concat([history, forecast], ignore_index=True)
    full_df[WINDFM_FEATURES] = full_df[WINDFM_FEATURES].ffill()
    full_df[WINDFM_FEATURES] = full_df[WINDFM_FEATURES].bfill()
    forecast = full_df.iloc[len(history):].copy().reset_index(drop=True)
    forecast = _fill_synthetic_power(forecast, turbine_model)

    # Re-split after filling
    history_filled = full_df.iloc[:len(history)].copy()
    history_filled["power"] = history["power"].values

    return history_filled, forecast


def sample_power(
    wrapper,
    history: pd.DataFrame,
    forecast: pd.DataFrame,
    sample_count: int,
    verbose: bool = True,
) -> pd.DataFrame:
    """Draw *sample_count* WindFM continuations of the last MAX_CONTEXT hours
    of *history*, one value per row of *forecast*.

    Returns the wrapper's DataFrame (index = forecast times, one column per
    sample) of raw, unconstrained power in MW.
    """
    context_df = _prepare_context(history, MAX_CONTEXT)
    x_timestamps = pd.Series(pd.to_datetime(context_df["time"])).reset_index(drop=True)
    y_timestamps = pd.Series(pd.to_datetime(forecast["time"])).reset_index(drop=True)

    # Ensure y_timestamps has exactly FORECAST_HOURS entries
    y_timestamps = y_timestamps[:FORECAST_HOURS]

    logger.info(
        "Running inference: context=%d hours, prediction=%d hours, samples=%d",
        len(context_df), len(y_timestamps), sample_count,
    )

    # The predictor expects a DataFrame with the 6 feature columns (no NaNs)
    input_df = context_df[WINDFM_FEATURES].copy()

    # Verify no NaNs remain
    if input_df.isnull().any().any():
        logger.warning("NaN values found in input features; forward-filling.")
        input_df = input_df.ffill().bfill().fillna(0.0)

    return wrapper.predict(
        df=input_df,
        x_timestamp=x_timestamps,
        y_timestamp=y_timestamps,
        pred_len=len(y_timestamps),
        T=TEMPERATURE,
        top_p=TOP_P,
        sample_count=sample_count,
        verbose=verbose,
    )


def constrain_samples(
    samples_kw: np.ndarray,
    forecast_wind: np.ndarray,
    turbine_model: str,
) -> np.ndarray:
    """Apply the physical constraints to every sample (column) of
    *samples_kw*: clip to [0, rated] and set 0 where *forecast_wind* is below
    cut-in or above cut-out. Modifies and returns *samples_kw*."""
    for s in range(samples_kw.shape[1]):
        samples_kw[:, s] = apply_physical_constraints(
            samples_kw[:, s], forecast_wind, turbine_model,
        )
    return samples_kw
