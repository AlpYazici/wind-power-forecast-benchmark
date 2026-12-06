"""src/data/study.py: splits, origin grids, weather cache readers and provenance (synthetic data only)."""

import importlib.util
import json
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest

from src.data import study

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("benchmark_measured_history",
                                               ROOT / "scripts" / "benchmark_measured_history.py")
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)

H = pd.Timedelta(hours=1)


def test_farm_settings_match_evaluate_registry():
    for farm in ("kelmarsh", "penmanshiel", "hill_of_towie"):
        reg = ev.DATASET_REGISTRY[farm]
        assert study.FARMS[farm]["rated_mw"] == reg["rated_mw"]
        assert study.FARMS[farm]["site_lat_lon"] == reg["site_lat_lon"]
        assert study.FARMS[farm]["turbine_model"] == reg["turbine_model"]
        for turbine, hub in reg.get("hub_heights_m", {}).items():
            assert study.FARMS[farm]["hub_heights_m"][turbine] == hub


def test_splits_follow_each_other():
    bounds = list(study.SPLITS.values())
    assert all(a[1] == b[0] for a, b in zip(bounds, bounds[1:]))
    assert bounds[0][0] == pd.Timestamp("2017-01-01", tz="UTC")


def test_penmanshiel_t01_t10_only_in_training():
    t = study.FARMS["penmanshiel"]["turbines"]
    assert len(t["train"]) == 14 and "T03" not in t["train"]
    assert t["validation"] == t["test"] == ["T11", "T12", "T13", "T14", "T15"]
    assert "confirmation" not in t
    assert "confirmation" in study.FARMS["hill_of_towie"]["turbines"]


@pytest.mark.parametrize("farm,split", [(f, s) for f, c in study.FARMS.items() for s in c["turbines"]])
def test_every_window_lies_inside_its_split_away_from_the_boundaries(farm, split):
    start, end = study.SPLITS[split]
    grid = study.grid_origins(farm, split)
    assert (grid["origin"] >= start + study.EMBARGO_HOURS * H).all()
    assert (grid["origin"] - study.LOOKBACK_HOURS * H >= start).all()
    assert (grid["origin"] + (study.HORIZON_HOURS - 1) * H < end - 0 * H).all()
    assert (grid["origin"] <= end - study.EMBARGO_HOURS * H).all()
    step = grid.groupby("turbine")["origin"].diff().dropna()
    assert (step == study.STRIDE_HOURS[split] * H).all()


def test_dense_grid_staggers_the_hour_of_day():
    grid = study.grid_origins("hill_of_towie", "train")
    first = grid.groupby("turbine")["origin"].min()
    assert first.dt.hour.nunique() == 21  # one origin hour per turbine
    assert (grid.groupby("turbine").size() >= 2170).all()  # six years less 10 + 7 days


@pytest.mark.parametrize("farm", ["kelmarsh", "penmanshiel", "hill_of_towie"])
def test_test_grid_is_evaluate_py_grid(farm):
    """On a complete 2024 table, the test windows are exactly benchmark_measured_history.py's windows."""
    ids = study.FARMS[farm]["turbines"]["test"]
    times = pd.date_range("2024-01-01", "2025-01-01", freq="h", tz="UTC")[:-1]  # the 2024 hours
    df = pd.DataFrame([(t, x) for t in ids for x in times], columns=["TurbID", "time"])
    t0 = df["time"].min()
    expected = []
    for turb, turb_df, _, positions, _ in ev.turbine_windows(df, sorted(ids), t0, 240, 168, 720):
        expected += [(turb, turb_df["time"].iloc[p + 240]) for p in positions]
    grid = study.grid_origins(farm, "test")
    assert sorted(expected) == sorted(zip(grid["turbine"], grid["origin"]))


@pytest.mark.parametrize("farm,split,first,days", [
    ("kelmarsh", "test_dense", "2024-03-15", 286), ("penmanshiel", "test_dense", "2024-03-15", 286),
    ("hill_of_towie", "test_dense", "2024-03-15", 286), ("hill_of_towie", "confirmation_dense", "2025-01-11", 349)])
def test_dense_grids_have_one_00_utc_origin_a_day_shared_by_the_turbines(farm, split, first, days):
    grid = study.grid_origins(farm, split)
    parent = study.base_split(split)
    assert sorted(grid["turbine"].unique()) == sorted(study.FARMS[farm]["turbines"][parent])
    assert (grid["origin"].dt.hour == 0).all()
    per_turbine = grid.groupby("turbine")["origin"]
    assert (per_turbine.min() == pd.Timestamp(first, tz="UTC")).all() and (per_turbine.size() == days).all()
    assert (per_turbine.max() == study.SPLITS[parent][1] - study.EMBARGO_HOURS * H).all()
    assert (grid["origin"] - study.LOOKBACK_HOURS * H >= study.SPLITS[parent][0]).all()


def test_dense_splits_belong_to_the_farms_with_their_parent_split():
    assert study.farm_splits("kelmarsh") == ["train", "validation", "test", "test_dense"]
    assert study.farm_splits("hill_of_towie")[-2:] == ["test_dense", "confirmation_dense"]
    assert set(study.ISSUED_SPLITS) == {"test", "confirmation", "test_dense", "confirmation_dense"}


def test_kelmarsh_test_origins_are_those_of_docs_evaluation():
    grid = study.grid_origins("kelmarsh", "test")
    first = grid.groupby("turbine")["origin"].min()
    assert first["KWF1"] == pd.Timestamp("2024-01-11", tz="UTC")
    assert first["KWF2"] == pd.Timestamp("2024-01-16", tz="UTC")  # offset 120 h
    assert len(grid) == 70  # grid origins of outputs/benchmark/kelmarsh_2024


def _answer(times, **values):
    return {"hourly": {"time": [t.strftime("%Y-%m-%dT%H:%M") for t in times],
                       **{v: list(values.get(v, np.ones(len(times)))) for v in study.WEATHER_VARIABLES}}}


def test_read_analysis_stops_before_the_test_year():
    with tempfile.TemporaryDirectory() as d, mock.patch.object(study, "WEATHER_DIR", Path(d)):
        for year in study.FARMS["kelmarsh"]["years"]:
            times = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
            study.analysis_path("kelmarsh", year).write_text(json.dumps(_answer(times)))
        frame = study.read_analysis("kelmarsh")
    assert frame["time"].min() == pd.Timestamp("2017-01-01", tz="UTC")
    assert frame["time"].max() == pd.Timestamp("2023-12-31 23:00", tz="UTC")
    assert list(frame.columns) == ["time", *study.WEATHER_VARIABLES]


def test_weather_frame_turns_nulls_into_nan():
    times = pd.date_range("2024-03-14", periods=3, freq="h")
    frame = study.weather_frame(_answer(times, wind_gusts_10m=[None, 2.0, 3.0]))
    assert np.isnan(frame["wind_gusts_10m"].iloc[0]) and frame["wind_gusts_10m"].iloc[1] == 2.0
    assert str(frame["time"].dt.tz) == "UTC"


def test_missing_cache_file_names_the_script():
    with tempfile.TemporaryDirectory() as d, mock.patch.object(study, "WEATHER_DIR", Path(d)):
        with pytest.raises(FileNotFoundError, match="fetch_weather.py"):
            study.read_run("kelmarsh", pd.Timestamp("2024-06-01 12:00", tz="UTC"))


def test_provenance_records_command_commit_and_checksums():
    with tempfile.NamedTemporaryFile(dir=ROOT / "tests", suffix=".tmp") as f:
        f.write(b"abc")
        f.flush()
        with mock.patch("sys.argv", ["x.py", "--flag"]):
            p = study.provenance("scripts/x.py", [Path(f.name)], [])
    assert p["command"] == "python scripts/x.py --flag"
    assert len(p["git_commit"]) == 40
    assert p["inputs_md5"] == {f"tests/{Path(f.name).name}": "900150983cd24fb0d6963f7d28e17f72"}
