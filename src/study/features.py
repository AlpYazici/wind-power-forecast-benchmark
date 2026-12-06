"""Inputs of the study's models for any window, from either weather source,
with the leakage guards of docs/study_protocol.md enforced here.

Weather (guards 2 and 3). A window reads the weather of the hours from its
weather start to its last forecast hour, origin + 167 h:
  - training and validation windows read the analysis (study.read_analysis,
    which holds nothing from 2024 on). Their weather start is the latest 00 or
    12 UTC hour at least 7 h before the origin, as if a run had been issued.
  - 2024 and 2025 windows read only their issued run (the window index's
    nwp_init), which must be initialised at least 7 h before the origin. Their
    weather start is that initialisation.
The same function derives every variable from either source (the app's
weather._hourly_to_windfm at the turbine's hub height, and the shear exponent
of weather.wind_shear_exponent). Arrays cover the PRE_HOURS hours before the
origin and the 168 forecast hours; hours before the weather start are NaN.

History (guard 3): measured SCADA of the 240 h before the origin, nothing else.
Target: measured power of the 168 forecast hours, never an input.

Power curves (guard 4): the turbine model's library curve
(data/turbine_specs.json, as in the app) and the fitted curve: the method of
bins of benchmark_issued_forecast.empirical_curve on each farm's 2017-2022 hourly power
against the analysis hub-height wind of the same hour.
"""

import sys
from functools import cache

import numpy as np
import pandas as pd

from src.weather import open_meteo as weather
from src.data import study
from src.data.turbine_db import get_turbine
from src.data.power_curve import generate_synthetic_power

if str(study.PROJECT_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(study.PROJECT_ROOT / "scripts"))
import fit_power_curve as fpc  # noqa: E402

PRE_HOURS = 24  # weather hours before the origin a window may read (from its weather start on)
WEATHER_HOURS = PRE_HOURS + study.HORIZON_HOURS
WEATHER_KEYS = ["wind_speed", "wind_direction", "shear", "density", "temperature", "pressure"]
PUBLICATION_DELAY_HOURS = 7  # a run counts as issued this long after its initialisation
CURVE_FIT_END = study.SPLITS["train"][1]  # the fitted curve sees 2017-2022 only
EPOCH = pd.Timestamp("1970-01-01", tz="UTC")
H = pd.Timedelta(hours=1)


def hour_numbers(times) -> np.ndarray:
    """Hours since the Unix epoch."""
    return ((pd.Series(times) - EPOCH) // H).to_numpy(dtype=np.int64)


def uses_analysis(split: str) -> bool:
    """Whether windows of *split* read the analysis (training and validation)
    rather than an issued run (2024 and 2025)."""
    return study.base_split(split) in ("train", "validation")


def weather_start(windows: pd.DataFrame) -> pd.Series:
    """First hour of weather each window may read."""
    analysis = windows["split"].map(uses_analysis).to_numpy(dtype=bool)
    emulated = (windows["origin"] - PUBLICATION_DELAY_HOURS * H).dt.floor("12h")
    start = windows["nwp_init"].where(~analysis, emulated)
    issued = windows[~analysis]
    if issued["nwp_init"].isna().any():
        raise ValueError("a 2024 or 2025 window without an issued run has no weather")
    if (issued["nwp_init"] > issued["origin"] - PUBLICATION_DELAY_HOURS * H).any():
        raise ValueError(f"a run initialised less than {PUBLICATION_DELAY_HOURS} h before its origin")
    return start


def derived(answer: dict, hub_height: float) -> pd.DataFrame:
    """WEATHER_KEYS of an Open-Meteo answer (dict with "hourly") at *hub_height*, indexed by time."""
    frame = weather._hourly_to_windfm(answer, hub_height).set_index("time")
    frame["shear"] = weather.wind_shear_exponent(answer["hourly"]["wind_speed_10m"],
                                                 answer["hourly"]["wind_speed_80m"])
    return frame[WEATHER_KEYS]


def _as_answer(frame: pd.DataFrame) -> dict:
    return {"hourly": {"time": frame["time"], **{v: frame[v].to_numpy() for v in study.WEATHER_VARIABLES}}}


@cache
def analysis_table(farm: str, hub_height: float) -> pd.DataFrame:
    """Derived analysis weather of every hour of 2017-2023 at *farm* and *hub_height*."""
    frame = derived(_as_answer(study.read_analysis(farm)), hub_height)
    return frame.reindex(pd.date_range(frame.index.min(), frame.index.max(), freq="h"))


def window_weather(windows: pd.DataFrame) -> dict[str, np.ndarray]:
    """WEATHER_KEYS of each window (rows of the window index), each an array
    (n windows, WEATHER_HOURS) for the hours origin - PRE_HOURS .. origin + 167;
    hours before the window's weather start are NaN."""
    start = weather_start(windows)
    out = {k: np.full((len(windows), WEATHER_HOURS), np.nan, dtype=np.float64) for k in WEATHER_KEYS}
    offsets = np.arange(-PRE_HOURS, study.HORIZON_HOURS)
    origins = hour_numbers(windows["origin"])
    hubs = np.array([study.FARMS[f]["hub_heights_m"][t] for f, t in zip(windows["farm"], windows["turbine"])])
    analysis = windows["split"].map(uses_analysis).to_numpy(dtype=bool)
    keys = pd.DataFrame({"farm": windows["farm"].to_numpy(), "hub": hubs, "analysis": analysis,
                         "init": windows["nwp_init"].where(~analysis).to_numpy()})
    for (farm, hub, is_analysis), g in keys.groupby(["farm", "hub", "analysis"]):
        rows = g.index.to_numpy()
        if is_analysis:
            if (windows["origin"].iloc[rows] + study.HORIZON_HOURS * H > study.ANALYSIS_INPUT_END).any():
                raise ValueError("an analysis window reaches past the end of the validation year")
            sources = [(rows, analysis_table(farm, hub))]
        else:
            sources = [(r.index.to_numpy(), derived(study.read_run(farm, init), hub))
                       for init, r in g.groupby("init")]
        for idx, table in sources:
            first = hour_numbers([table.index[0]])[0]
            pos = origins[idx, None] + offsets[None, :] - first
            inside = (pos >= 0) & (pos < len(table))
            values = table.to_numpy(dtype=np.float64)
            for j, k in enumerate(WEATHER_KEYS):
                block = np.full(pos.shape, np.nan, dtype=np.float64)
                block[inside] = values[pos[inside], j]
                out[k][idx] = block
    before = origins[:, None] + offsets[None, :] < hour_numbers(start)[:, None]
    for k in WEATHER_KEYS:
        out[k][before] = np.nan
    return out


@cache
def _scada(farm: str) -> dict:
    """Per turbine: (first hour number, dense hourly frame of the farm's table, NaN where missing)."""
    out = {}
    for turbine, g in study.read_hourly(farm).groupby("TurbID"):
        g = g.set_index("time").sort_index()
        dense = g.reindex(pd.date_range(g.index[0], g.index[-1], freq="h"))
        out[turbine] = (hour_numbers([g.index[0]])[0], dense)
    return out


def window_scada(windows: pd.DataFrame, part: str, columns=("power",)) -> dict[str, np.ndarray]:
    """Measured SCADA *columns* of each window: part="history" for the 240 h
    before the origin, part="target" for the 168 forecast hours. Arrays
    (n windows, hours); every hour must be present."""
    offsets = {"history": np.arange(-study.LOOKBACK_HOURS, 0), "target": np.arange(study.HORIZON_HOURS)}[part]
    out = {c: np.empty((len(windows), len(offsets)), dtype=np.float64) for c in columns}
    origins = hour_numbers(windows["origin"])
    pairs = pd.DataFrame({"farm": windows["farm"].to_numpy(), "turbine": windows["turbine"].to_numpy()})
    for (farm, turbine), g in pairs.groupby(["farm", "turbine"]):
        rows = g.index.to_numpy()
        first, dense = _scada(farm)[turbine]
        pos = origins[rows, None] + offsets[None, :] - first
        if (pos < 0).any() or (pos >= len(dense)).any():
            raise ValueError(f"{farm} {turbine}: a window reaches outside the hourly table")
        for c in columns:
            out[c][rows] = dense[c].to_numpy()[pos]
    if any(np.isnan(v).any() for v in out.values()):
        raise ValueError("a window has a missing hour; only complete windows are in the index")
    return out


def library_curve(farm: str):
    """The turbine model's library curve: wind speed (m/s) -> MW."""
    model = study.FARMS[farm]["turbine_model"]
    return lambda v: generate_synthetic_power(np.asarray(v, dtype=np.float64), model)


@cache
def fitted_bins(farm: str) -> tuple:
    """Method-of-bins points (wind m/s, power kW) of *farm*'s fitted curve:
    2017-2022 hourly power of all its turbines against the analysis
    hub-height wind of the same hour (benchmark_issued_forecast.empirical_curve's method)."""
    frames = []
    for turbine, (_, dense) in _scada(farm).items():
        wind = analysis_table(farm, study.FARMS[farm]["hub_heights_m"][turbine])["wind_speed"]
        power = dense["power"][dense.index < CURVE_FIT_END]
        frames.append(pd.DataFrame({"ws": wind.reindex(power.index).to_numpy(),
                                    "power_kw": 1000.0 * power.to_numpy()}).dropna())
    rec = pd.concat(frames, ignore_index=True)
    return tuple(map(tuple, fpc.app_curve(fpc.bin_curve(rec[rec["ws"] >= fpc.MIN_WS]))))


def fitted_curve(farm: str):
    """*farm*'s fitted curve: wind speed (m/s) -> MW, held to the library cut-out."""
    ws, pw = (np.array(x) for x in fitted_bins(farm))
    f = fpc.interp_curve(ws, pw, get_turbine(study.FARMS[farm]["turbine_model"]).cut_out_speed_ms)
    return lambda v: f(np.asarray(v, dtype=np.float64)) / 1000.0
