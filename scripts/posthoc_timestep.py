#!/usr/bin/env python3
"""Post hoc, added after the one scoring: the time step of the issued runs,
and what a coarser time step costs the frozen designs on 2023 validation
windows.

Not part of the protocol's plan of the one scoring; reads only cached
weather, the window index, the hourly SCADA of 2023 and the frozen models of
A (A2) and C (C1), on the CPU. No prediction is stored and no 2024 or 2025
window is predicted.

1. Native time step in the cache. Open-Meteo returns every run hour by hour.
   ECMWF's operational high-resolution forecast is output hourly to step
   90, 3-hourly to 144 and 6-hourly after that, so the hours in between are
   interpolated. For every run read by a 2024 or 2025 window, the mean
   absolute second difference of the 80 m wind (m/s) is computed by run
   hour range, at and between the 3-hourly (6-hourly) steps, against the
   2023 analysis at the same farms. A run hour range that is interpolated
   shows a smaller second difference, concentrated at the steps.
2. Lead times. With the run initialised 7 to 17 h before the origin, run
   hour k is lead time k - (origin - init) + 1. Per lead day: the share of
   primary test hours (2024, all farms) whose run hour is hourly (k <= 90),
   3-hourly (90 < k <= 144) or 6-hourly (k > 144).
3. Degraded validation. Every 2023 validation window is given the analysis
   of a run initialised at the time the test rule would choose (the 00 or
   12 UTC run at least 7 h before the origin), first unchanged and then kept
   only at the run hours that are output steps (every hour to 90, every
   third to 144, every sixth after) and interpolated in between: linearly
   (main) and by a cubic spline (sensitivity); Open-Meteo's own
   interpolation between the steps was not identified. The raw Open-Meteo
   variables are degraded (directions through their sine and cosine), then
   derived as in the study (hub-height wind, shear, density). The unchanged run must give exactly the study's analysis
   weather, and the frozen models on it the stored validation scores; both
   are checked. Frozen A, frozen C and the forecast through the fitted curve
   are scored by lead day (MAE, mean error, 5-95% band, shares at or below
   the 5% and 95% quantiles) and over hours 1-24 and 1-168.

Writes outputs/study/posthoc/timestep.json.

Usage (from the repository root):
    python scripts/posthoc_timestep.py
"""

import json
import pickle
import sys
import time
from functools import cache
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT, PROJECT_ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_design_a as A  # noqa: E402
import study_design_c as C  # noqa: E402
import study_score as sc  # noqa: E402
from src.data import study  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402

OUT = study.OUTPUT_DIR / "posthoc" / "timestep.json"
HOURLY_TO, THREE_HOURLY_TO = 90, 144  # ECMWF output steps of the operational high-resolution run
RUN_HOURS = 240
ISSUED = ["test", "confirmation", "test_dense", "confirmation_dense"]
RANGES = {"hourly": (1, HOURLY_TO - 1), "3-hourly": (HOURLY_TO + 1, THREE_HOURLY_TO - 1),
          "6-hourly": (THREE_HOURLY_TO + 1, RUN_HOURS - 2)}
CHOSEN = {"A": "A2", "C": "C1"}


def step(k: np.ndarray) -> np.ndarray:
    """Output step (h) at run hour k."""
    return np.where(k > THREE_HOURLY_TO, 6, np.where(k > HOURLY_TO, 3, 1))


def is_node(k: np.ndarray) -> np.ndarray:
    """Whether run hour k is an output step."""
    return k % step(k) == 0


def second_differences(x: np.ndarray) -> dict:
    """Mean |second difference| of x (runs, run hours) by run hour range, at and between the steps."""
    d2 = np.abs(x[:, 2:] - 2 * x[:, 1:-1] + x[:, :-2])
    k = np.arange(1, x.shape[1] - 1)
    out = {}
    for name, (lo, hi) in RANGES.items():
        inside = (k >= lo) & (k <= hi)
        entry = {"run_hours": [lo, hi], "all": float(np.nanmean(d2[:, inside]))}
        if name != "hourly":
            entry["at_steps"] = float(np.nanmean(d2[:, inside & is_node(k)]))
            entry["between_steps"] = float(np.nanmean(d2[:, inside & ~is_node(k)]))
        else:
            entry["by_run_hour_mod_3"] = {str(r): float(np.nanmean(d2[:, inside & (k % 3 == r)])) for r in range(3)}
        out[name] = entry
    return out


def cache_check(index: pd.DataFrame) -> dict:
    runs = index[index["split"].isin(ISSUED) & index["nwp_init"].notna()][["farm", "nwp_init"]].drop_duplicates()
    wind = []
    for farm, init in runs.itertuples(index=False):
        x = study.weather_frame(study.read_run(farm, init))["wind_speed_80m"].to_numpy(np.float64)
        if len(x) != RUN_HOURS:
            raise ValueError(f"run {farm} {init} has {len(x)} hours")
        wind.append(x)
    analysis = []
    for farm in study.FARMS:
        a = study.read_analysis(farm)
        x = a.loc[a["time"] >= pd.Timestamp("2023-01-01", tz="UTC"), "wind_speed_80m"].to_numpy(np.float64)
        analysis.append(x[: len(x) // RUN_HOURS * RUN_HOURS].reshape(-1, RUN_HOURS))
    a2 = np.abs(np.diff(np.concatenate(analysis), n=2, axis=1))
    return {"runs": int(len(runs)), "runs_by_farm": runs["farm"].value_counts().to_dict(),
            "wind_speed_80m_mean_abs_second_difference_m_s": second_differences(np.stack(wind)),
            "analysis_2023_wind_speed_80m_mean_abs_second_difference_m_s": float(np.nanmean(a2))}


def lead_shares(index: pd.DataFrame) -> dict:
    w = predictions.scored_windows("test", index)
    age = ((w["origin"] - w["nwp_init"]) / pd.Timedelta(hours=1)).to_numpy(int)
    k = age[:, None] + np.arange(study.HORIZON_HOURS)[None, :]  # lead 1 is the origin hour
    s = step(k)
    out = {"run_age_hours": [int(age.min()), int(age.max())],
           "first_lead_3_hourly": [int(HOURLY_TO + 2 - age.max()), int(HOURLY_TO + 2 - age.min())],
           "first_lead_6_hourly": [int(THREE_HOURLY_TO + 2 - age.max()), int(THREE_HOURLY_TO + 2 - age.min())],
           "share_by_lead_day": {}}
    for d in range(7):
        hours = s[:, 24 * d: 24 * (d + 1)]
        out["share_by_lead_day"][str(d + 1)] = {name: float((hours == st).mean())
                                                for name, st in (("hourly", 1), ("3-hourly", 3), ("6-hourly", 6))}
    return out


# --- Degraded validation -----------------------------------------------------

@cache
def analysis_frame(farm: str) -> pd.DataFrame:
    return study.read_analysis(farm).set_index("time")


def degraded(values: np.ndarray, kind: str) -> np.ndarray:
    """values (run hours, variables) kept at the output steps and interpolated between them. The
    analysis ends with 2023, so a run of late December has no steps after that; its hours after the
    last step the analysis covers are left as they are."""
    k = np.arange(len(values))
    nodes = k[is_node(k) & np.isfinite(values).all(axis=1)]
    inside = k <= nodes.max()
    out = values.copy()
    if kind == "linear":
        out[inside] = np.column_stack([np.interp(k[inside], nodes, values[nodes, j]) for j in range(values.shape[1])])
    else:
        out[inside] = CubicSpline(nodes, values[nodes], axis=0)(k[inside])
    return out


def pseudo_run(kind: str):
    """A stand-in for study.read_run: the analysis of the run's 240 hours, unchanged (kind None) or degraded."""
    @cache
    def read_run(farm: str, init: pd.Timestamp) -> dict:
        frame = analysis_frame(farm).reindex(pd.date_range(init, periods=RUN_HOURS, freq="h"))
        frame = frame[study.WEATHER_VARIABLES]
        if kind is not None:
            values = frame.to_numpy(np.float64)
            directions = [i for i, v in enumerate(study.WEATHER_VARIABLES) if v.startswith("wind_direction")]
            other = [i for i in range(values.shape[1]) if i not in directions]
            out = np.empty_like(values)
            out[:, other] = degraded(values[:, other], kind)
            rad = np.radians(values[:, directions])
            sin, cos = degraded(np.sin(rad), kind), degraded(np.cos(rad), kind)
            out[:, directions] = np.degrees(np.arctan2(sin, cos)) % 360.0
            frame = pd.DataFrame(out, index=frame.index, columns=frame.columns)
        return {"hourly": {"time": pd.Series(frame.index), **{v: frame[v].to_numpy() for v in frame.columns}}}
    return read_run


def as_runs(windows: pd.DataFrame) -> pd.DataFrame:
    """The windows with the run the test rule would choose (00 or 12 UTC, at least 7 h before the origin)."""
    return windows.assign(nwp_init=(windows["origin"] - features.PUBLICATION_DELAY_HOURS * features.H).dt.floor("12h"))


def predicted(windows: pd.DataFrame, models: list) -> dict[str, np.ndarray]:
    """Frozen A, frozen C and the fitted curve on *windows*, with the weather features.window_weather gives now."""
    a, _ = A.predict(models, windows, A.TEST_METHODS["A"])
    c, _ = C.predict(C.MODEL_DIR / f"{CHOSEN['C']}.pt", windows)
    wind = features.window_weather(windows)["wind_speed"][:, features.PRE_HOURS:]
    curve = np.empty_like(wind)
    for farm in windows["farm"].unique():
        rows = (windows["farm"] == farm).to_numpy()
        curve[rows] = features.fitted_curve(farm)(wind[rows])
    return {"A": a, "C": c, "nwp_fitted": np.repeat(curve[:, :, None], len(predictions.QUANTILES), axis=2)}


def scores(windows: pd.DataFrame, values: dict, target: np.ndarray) -> dict:
    farms = list(study.FARMS)
    rows = {f: (windows["farm"] == f).to_numpy() for f in farms}
    out = {}
    for m, v in values.items():
        per_farm = {}
        for f in farms:
            rated = study.FARMS[f]["rated_mw"]
            y, q = target[rows[f]], v[rows[f]]
            entry = {"by_lead_day": sc.by_lead_day(q, y, rated)}
            for d in range(7):
                hours = slice(24 * d, 24 * (d + 1))
                entry["by_lead_day"][str(d + 1)].update(
                    le5=100 * float((y[:, hours] <= q[:, hours, 0]).mean()),
                    le95=100 * float((y[:, hours] <= q[:, hours, -1]).mean()))
            for h in (24, 168):
                s = sc.window_sums(q, y, h)
                entry[f"mae{h}"] = 100 * float(s["abs"].sum()) / (h * len(y)) / rated
            per_farm[f] = entry
        avg = {key: float(np.mean([per_farm[f][key] for f in farms])) for key in ("mae24", "mae168")}
        avg["by_lead_day"] = {d: {k: float(np.mean([per_farm[f]["by_lead_day"][d][k] for f in farms]))
                                  for k in per_farm[farms[0]]["by_lead_day"][d]} for d in per_farm[farms[0]]["by_lead_day"]}
        out[m] = {"farm_average": avg, **per_farm}
    return out


def validation_check(index: pd.DataFrame) -> dict:
    windows = predictions.scored_windows("validation", index)
    runs = as_runs(windows)
    target = features.window_scada(windows, "target")["power"]
    models = pickle.loads((A.MODEL_DIR / f"{CHOSEN['A']}.pkl").read_bytes())
    original = features.window_weather
    analysis_weather = original(windows)
    out, timing = {}, {}

    started = time.time()
    hourly = predicted(windows, models)
    out["analysis"] = scores(windows, hourly, target)
    timing["analysis"] = round(time.time() - started)
    stored = json.loads((study.OUTPUT_DIR / "scores_validation.json").read_text())["errors_pct_rated"]["mae"]
    for m, name in (("A", CHOSEN["A"]), ("C", CHOSEN["C"]), ("nwp_fitted", "nwp_fitted")):
        for h in ("24", "168"):
            if abs(out["analysis"][m]["farm_average"][f"mae{h}"] - stored[h][name]["farm_average"]) > 1e-9:
                raise ValueError(f"{m} on the analysis does not reproduce the stored validation MAE at {h} h")

    for kind in (None, "linear", "cubic"):
        with mock.patch.object(study, "read_run", pseudo_run(kind)), \
                mock.patch.object(features, "uses_analysis", lambda split: False), \
                mock.patch.object(features, "window_weather", lambda w: original(as_runs(w))):
            if kind is None:  # the unchanged run is the analysis, hour for hour
                same = original(runs)
                diff = max(float(np.nanmax(np.abs(same[k] - analysis_weather[k]))) for k in features.WEATHER_KEYS)
                if diff != 0.0 or any((np.isnan(same[k]) != np.isnan(analysis_weather[k])).any()
                                      for k in features.WEATHER_KEYS):
                    raise ValueError("the unchanged run is not the analysis")
                continue
            started = time.time()
            out[f"steps_{kind}"] = scores(windows, predicted(windows, models), target)
            timing[f"steps_{kind}"] = round(time.time() - started)
    return {"windows": int(len(windows)), "windows_by_farm": windows["farm"].value_counts().to_dict(),
            "checks": "unchanged run equals the analysis weather exactly; A2, C1 and the fitted curve on the "
                      "analysis reproduce the stored validation MAE at 24 and 168 h",
            "seconds": timing, "scores": out}


def main() -> None:
    index = study.read_windows()
    result = {
        **study.provenance("scripts/posthoc_timestep.py",
                           [study.WINDOWS_PATH, A.MODEL_DIR / f"{CHOSEN['A']}.pkl", C.MODEL_DIR / f"{CHOSEN['C']}.pt"],
                           []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "output_steps": {"hourly_to_run_hour": HOURLY_TO, "three_hourly_to_run_hour": THREE_HOURLY_TO,
                         "then": "6-hourly"},
        "cache": cache_check(index),
        "test_lead_times": lead_shares(index),
        "validation_degraded": validation_check(index),
        "units": "MAE, mean error (measured minus median) and band in % of rated power; shares in % of hours; "
                 "second differences in m/s",
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    s = result["validation_degraded"]["scores"]
    for m in ("nwp_fitted", "A", "C"):
        for kind in s:
            print(m, kind, [round(s[kind][m]["farm_average"]["by_lead_day"][str(d)]["mae"], 2) for d in range(1, 8)],
                  round(s[kind][m]["farm_average"]["mae24"], 3), round(s[kind][m]["farm_average"]["mae168"], 3))


if __name__ == "__main__":
    main()
