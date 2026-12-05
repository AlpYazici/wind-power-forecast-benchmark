"""scripts/build_windows.py on synthetic hourly tables and fake cached runs."""

import importlib.util
import json
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_windows", ROOT / "scripts" / "build_windows.py")
bw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bw)
study = bw.study

H = pd.Timedelta(hours=1)


def test_complete_needs_every_history_and_target_hour():
    hours = np.arange(1000, dtype=np.int64)
    origins = np.array([240, 241, 500, 832, 833])
    assert bw.complete(hours, origins).tolist() == [True, True, True, True, False]  # 833 + 167 > 999
    gappy = np.delete(np.arange(1200, dtype=np.int64), [600])  # hour 600 missing
    assert bw.complete(gappy, np.array([432, 433, 600, 840, 841])).tolist() == [
        True, False, False, False, True]  # 600 is in [o-240, o+167] for o in 433..840


def test_aeroup_state():
    dates = pd.DataFrame({"Turbine": ["T01"], "First date of AeroUp works": ["2022-07-23"],
                          "Last date of AeroUp works": ["2022-08-01"]})
    origins = pd.Series(pd.to_datetime(["2022-07-22 23:00", "2022-07-23 00:00", "2022-08-01 23:00",
                                        "2022-08-02 00:00"], utc=True))
    assert bw.aeroup_state(origins, pd.Series(["T01"] * 4), dates).tolist() == [
        "before", "during", "during", "after"]


def _run_answer(init: pd.Timestamp) -> dict:
    times = pd.date_range(init.tz_localize(None), periods=240, freq="h")
    hourly = {"time": [t.strftime("%Y-%m-%dT%H:%M") for t in times]}
    for v in ("wind_speed_10m", "wind_speed_80m", "wind_direction_10m", "wind_direction_80m"):
        hourly[v] = [5.0] * 240
    hourly.update(temperature_2m=[10.0] * 240, surface_pressure=[1000.0] * 240)
    return {"hourly": hourly}


@pytest.fixture
def synthetic_farm():
    """Kelmarsh's turbines and grids, but a complete table with one gap and
    issued runs held from 14 March 2024 12 UTC on."""
    times = pd.date_range("2017-01-01", "2024-12-31 23:00", freq="h", tz="UTC")
    table = pd.DataFrame([(t, x) for t in study.FARMS["kelmarsh"]["turbines"]["test"] for x in times],
                         columns=["TurbID", "time"])
    gap = pd.Timestamp("2023-06-15 12:00", tz="UTC")
    table = table[~((table["TurbID"] == "KWF1") & (table["time"] == gap))]
    first_run = pd.Timestamp("2024-03-14 12:00", tz="UTC")

    def read_run(farm, init):
        return {"error": True, "reason": "not available"} if init < first_run else _run_answer(init)

    with mock.patch.object(study, "read_hourly", lambda farm: table), \
            mock.patch.object(study, "read_run", read_run):
        yield gap, first_run


def test_farm_windows(synthetic_farm):
    gap, first_run = synthetic_farm
    windows, counts = bw.farm_windows("kelmarsh")
    for split in ("train", "validation", "test"):
        grid = study.grid_origins("kelmarsh", split)
        hit = (grid["turbine"] == "KWF1") & (grid["origin"] - 240 * H <= gap) & (gap < grid["origin"] + 168 * H)
        assert counts[split]["grid_origins"] == len(grid)
        assert counts[split]["complete_windows"] == len(grid) - hit.sum()
    val = windows[(windows["split"] == "validation") & (windows["turbine"] == "KWF1")]
    assert not ((val["origin"] - 240 * H <= gap) & (gap < val["origin"] + 168 * H)).any()
    test = windows[windows["split"] == "test"]
    assert (test.loc[test["nwp_init"].notna(), "origin"] - test["nwp_init"].dropna() == 12 * H).all()
    assert (test.loc[test["nwp_init"].isna(), "origin"] < first_run + 72 * H).all()
    assert windows.loc[~windows["split"].isin(["test", "test_dense"]), "nwp_init"].isna().all()
    dense = windows[windows["split"] == "test_dense"]
    assert counts["test_dense"]["complete_windows"] == len(dense) == 286 * 6
    # 00 UTC origins from 15 March 2024 use the 12 UTC run of the day before
    assert (dense["origin"] - dense["nwp_init"] == 12 * H).all()
    assert windows["aeroup"].isna().all()
    assert list(windows.columns) == ["farm", "turbine", "split", "origin", "nwp_init", "aeroup"]


def test_stored_2024_windows_are_checked():
    """check_against_stored accepts the windows and runs of the stored results and nothing else."""
    rows = []
    for farm, (measured, nwp) in bw.STORED_2024.items():
        runs = {(w["turbine"], w["origin"]): w["run"]
                for w in json.loads((ROOT / nwp).read_text())["forecast"]["windows"]}
        for w in json.loads((ROOT / measured).read_text())["windows"][farm]:
            rows.append((farm, w["turbine"], "test", pd.Timestamp(w["origin"]),
                         pd.Timestamp(runs[(w["turbine"], w["origin"])]) if (w["turbine"], w["origin"]) in runs
                         else pd.NaT))
    windows = pd.DataFrame(rows, columns=["farm", "turbine", "split", "origin", "nwp_init"])
    out = bw.check_against_stored(windows)
    assert out["kelmarsh"]["windows"] == 51 and out["penmanshiel"]["with_issued_run"] == 35
    with pytest.raises(ValueError, match="kelmarsh: 2024 test windows differ"):
        bw.check_against_stored(windows.drop(index=0))
    shifted = windows.copy()
    shifted.loc[shifted["nwp_init"].notna().idxmax(), "nwp_init"] -= 6 * H
    with pytest.raises(ValueError, match="issued runs"):
        bw.check_against_stored(shifted)
