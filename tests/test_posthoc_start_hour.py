"""scripts/posthoc_start_hour.py on synthetic window indexes, hourly tables and score files."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.data import study

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_start_hour", ROOT / "scripts" / "posthoc_start_hour.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def index_rows(split, farm, turbine, hour, days=3, start="2023-01-11"):
    origins = pd.date_range(f"{start} {hour:02d}:00", periods=days, freq="D", tz="UTC")
    return [(farm, turbine, split, o) for o in origins]


def synthetic_index():
    rows = []
    for t, h in (("K1", 0), ("K2", 8), ("K3", 16)):
        rows += index_rows("train", "kelmarsh", t, h, start="2019-01-11")
    rows += index_rows("validation", "kelmarsh", "K1", 0) + index_rows("validation", "kelmarsh", "K2", 8)
    rows += index_rows("test", "kelmarsh", "K1", 16, start="2024-01-11")  # K3's training hour
    rows += index_rows("test", "kelmarsh", "K2", 5, start="2024-01-11")  # an hour no turbine had
    return pd.DataFrame(rows, columns=["farm", "turbine", "split", "origin"])


def test_owners_map_each_training_hour_to_its_turbine():
    assert m.owners({"kelmarsh": {"K1": [0], "K2": [8]}}) == {"kelmarsh": {0: "K1", 8: "K2"}}
    with pytest.raises(ValueError, match="2 training start hours"):
        m.owners({"kelmarsh": {"K1": [0, 8]}})
    with pytest.raises(ValueError, match="two training turbines start at 0 UTC"):
        m.owners({"kelmarsh": {"K1": [0], "K2": [0]}})


def test_start_hours_report_kept_hours_and_owners():
    report, single = m.start_hours(synthetic_index())
    assert report["training_hour_owner"] == {"kelmarsh": {0: "K1", 8: "K2", 16: "K3"}}
    test = report["kept"]["test"]["kelmarsh"]
    assert test["turbines"] == 2 and test["with_training_hour"] == 0 and test["distinct_hours"] == 2
    assert test["by_turbine"]["K1"] == {"hour": 16, "training_hour": 0, "kept": False, "owner_of_hour": "K3"}
    assert single["test"]["kelmarsh"]["K2"] == (5, None)
    assert report["kept"]["validation"]["kelmarsh"]["with_training_hour"] == 2
    assert report["kept"]["confirmation"] == {}


def test_correlation_needs_three_pairs_and_variation():
    a = pd.Series({"K1": 1.0, "K2": 2.0, "K3": 3.0, "K4": 4.0})
    assert m.correlation(a, 2 * a + 1) == pytest.approx(1.0)
    assert m.correlation(a, -a) == pytest.approx(-1.0)
    assert m.correlation(a.iloc[:2], a.iloc[:2]) is None
    assert m.correlation(a, pd.Series(1.0, index=a.index)) is None
    assert m.correlation(a, pd.Series(0.1 + 0.2, index=a.index)) is None  # one value, however it sums
    assert m.correlation(a, pd.Series({"K1": 5.0, "K2": 1.0, "X": 0.0})) is None  # two common turbines


def test_owner_reference_reads_the_owners_value():
    hours = {"K1": (16, "K3"), "K2": (5, None), "K4": (8, "K9")}
    ref = pd.Series({"K3": 2.5, "K1": -1.0})
    out = m.owner_reference(["K1", "K2", "K4"], hours, ref)
    assert out["K1"] == 2.5 and np.isnan(out["K2"]) and np.isnan(out["K4"])


def test_daily_windows_follow_the_grid_and_drop_incomplete_windows(monkeypatch):
    start, end = study.SPLITS["validation"]
    times = pd.Series(pd.date_range(start - pd.Timedelta(days=30), end, freq="h", inclusive="left"))
    gap = pd.Timestamp("2023-06-01 12:00", tz="UTC")
    hourly = pd.DataFrame({"TurbID": "KWF1", "time": times[times != gap]})
    monkeypatch.setattr(m.study, "read_hourly", lambda farm: hourly)
    w = m.daily_windows([("kelmarsh", "KWF1", 7)])
    assert list(w.columns) == ["farm", "turbine", "split", "origin", "nwp_init"]
    assert (w["origin"].dt.hour == 7).all() and w["nwp_init"].isna().all() and (w["split"] == "validation").all()
    first = start + pd.Timedelta(hours=study.LOOKBACK_HOURS + 7)
    last = end - pd.Timedelta(hours=study.EMBARGO_HOURS)
    grid = pd.date_range(first, last, freq="24h")
    touches = (grid - pd.Timedelta(hours=study.LOOKBACK_HOURS) <= gap) & (grid + pd.Timedelta(hours=167) >= gap)
    assert w["origin"].tolist() == list(grid[~touches])
    assert touches.sum() == 17  # the 408 h around an origin span 17 days


def test_effects_of_an_additive_table():
    turbine = pd.Series([0.0, 1.0, 2.0], index=["K1", "K2", "K3"])
    hour = pd.Series([0.0, 0.5], index=[0, 12])
    cells = pd.DataFrame(turbine.values[:, None] + hour.values[None, :], index=turbine.index, columns=hour.index)
    e = m.effects(cells)
    assert e["sd_of_turbine_means"] == pytest.approx(1.0)
    assert e["sd_of_hour_means"] == pytest.approx(np.std([-0.25, 0.25], ddof=1))
    assert e["sd_of_residual"] == pytest.approx(0.0)


def test_shares_show_the_arithmetic(tmp_path, monkeypatch):
    for run, (c, a) in {"validation": (9.0, 8.8), "test": (10.4, 8.9), "test_dense": (10.3, 9.4)}.items():
        names = ("C1", "A2") if run == "validation" else ("C", "A")
        mae = {names[0]: {"farm_average": c}, names[1]: {"farm_average": a}}
        (tmp_path / f"scores_{run}.json").write_text(json.dumps({"errors_pct_rated": {"mae": {"24": mae}}}))
    monkeypatch.setattr(study, "OUTPUT_DIR", tmp_path)
    direct = {"stored_validation_windows": {"gap_C_minus_A_median_model_points": 0.3},
              "primary_test_start_hour": {"gap_C_minus_A_median_model_points": 0.6},
              "all_starts_00_utc": {"gap_C_minus_A_median_model_points": 0.5}}
    out = m.shares(direct)
    case = out["cases"]["primary_test_start_hour"]
    assert case["hour_effect"] == pytest.approx(0.3)
    assert case["share_of_test_gap"] == pytest.approx(0.3 / 1.5)
    assert case["share_of_growth_from_validation"] == pytest.approx(0.3 / 1.3)
    assert case["arithmetic"]["hour_effect"] == "0.600 - 0.300 = 0.300"
    assert out["cases"]["all_starts_00_utc"]["compared_with"] == "test_dense"
