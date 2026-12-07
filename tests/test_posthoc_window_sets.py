"""scripts/posthoc_window_sets.py on synthetic window sets and analysis weather."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import study

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_window_sets", ROOT / "scripts" / "posthoc_window_sets.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

T = pd.Timestamp


def test_overlap_matches_turbine_and_origin_and_compares_the_run(monkeypatch):
    utc = lambda s: T(s, tz="UTC")  # noqa: E731
    primary = pd.DataFrame({"farm": ["kelmarsh"] * 3, "turbine": ["KWF1", "KWF2", "KWF3"],
                            "origin": [utc("2024-02-01"), utc("2024-02-02"), utc("2024-02-03 12:00")],
                            "nwp_init": [utc("2024-01-31"), utc("2024-02-01"), utc("2024-02-02")]})
    dense = pd.DataFrame({"farm": ["kelmarsh"] * 3, "turbine": ["KWF1", "KWF2", "KWF3"],
                          "origin": [utc("2024-02-01"), utc("2024-02-02"), utc("2024-02-03")],
                          "nwp_init": [utc("2024-01-31"), utc("2024-01-31 12:00"), utc("2024-02-02")]})
    sets = {"test": primary, "test_dense": dense, "confirmation": primary.iloc[:0], "confirmation_dense": dense.iloc[:0]}
    monkeypatch.setattr(m.predictions, "scored_windows", lambda split, index: sets[split])
    out = m.overlap(None)
    assert out["test"]["kelmarsh"] == {"primary_windows": 3, "also_dense": 2, "also_dense_same_run": 1,
                                       "dense_windows": 3}
    assert out["confirmation"] == {}


def test_analysis_wind_reads_each_forecast_hour_across_years(tmp_path, monkeypatch):
    """Hour numbers as wind: the value read at forecast hour k of a window is its origin's hour + k."""
    def table(farm, year):
        return tmp_path / f"{farm}_{year}.json"

    for year in (2024, 2025):
        table("kelmarsh", year).write_text("{}")

    def derived(answer, hub):
        year = int(answer)
        times = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h", tz="UTC")
        return pd.DataFrame({"wind_speed": m.features.hour_numbers(times).astype(float) + hub}, index=times)

    monkeypatch.setattr(m.study, "analysis_path", table)
    monkeypatch.setattr(m.study, "load_cached", lambda path: path.stem.split("_")[-1])
    monkeypatch.setattr(m.features, "derived", derived)
    origins = [T("2024-12-30 12:00", tz="UTC"), T("2024-06-01", tz="UTC")]
    windows = pd.DataFrame({"farm": "kelmarsh", "turbine": ["KWF1", "KWF3"], "origin": origins})
    wind = m.analysis_wind(windows)
    hubs = [study.FARMS["kelmarsh"]["hub_heights_m"][t] for t in ("KWF1", "KWF3")]
    expected = m.features.hour_numbers(origins)[:, None] + np.arange(168)[None, :] + np.array(hubs)[:, None]
    assert np.array_equal(wind, expected)


def test_analysis_wind_leaves_hours_without_analysis_missing(tmp_path, monkeypatch):
    path = tmp_path / "kelmarsh_2025.json"
    path.write_text("{}")

    def derived(answer, hub):
        times = pd.date_range("2025-01-01", "2025-01-03 23:00", freq="h", tz="UTC")
        return pd.DataFrame({"wind_speed": np.ones(len(times))}, index=times)

    monkeypatch.setattr(m.study, "analysis_path", lambda farm, year: tmp_path / f"{farm}_{year}.json")
    monkeypatch.setattr(m.study, "load_cached", lambda p: None)
    monkeypatch.setattr(m.features, "derived", derived)
    windows = pd.DataFrame({"farm": "kelmarsh", "turbine": ["KWF1"], "origin": [T("2025-01-02", tz="UTC")]})
    wind = m.analysis_wind(windows)
    assert np.all(wind[0, :48] == 1) and np.isnan(wind[0, 48:]).all()
