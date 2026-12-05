"""scripts/build_hourly_tables.py and the loader steps it uses, on synthetic records and files."""

import importlib.util
import tempfile
import zipfile
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest

from src.data import greenbyte_loader, hot_loader, study
from src.data.scada import hourly_means

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_hourly_tables", ROOT / "scripts" / "build_hourly_tables.py")
bht = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bht)

UTC = "UTC"


def _records(ends, turbine="A", **values):
    n = len(ends)
    data = {"wind_speed": 8.0, "wind_direction": 270.0, "power": 1.0, "temperature": 280.0,
            "pressure": 100000.0, **values}
    return pd.DataFrame({"period_end": pd.to_datetime(ends, utc=True), "TurbID": turbine,
                         **{k: np.resize(np.asarray(v, dtype=float), n) for k, v in data.items()}})


@pytest.fixture
def two_year_farm():
    """A one-turbine farm with years 2023 and 2024: every 10-minute period of
    both years, power 1 MW in 2023 and 2 MW in 2024."""
    cfg = {"rated_mw": 3.0, "years": [2023, 2024]}

    def year_records(farm, year):
        ends = pd.date_range(f"{year}-01-01 00:10", f"{year + 1}-01-01 00:00", freq="10min")
        return _records(ends, power=float(year - 2022))

    with mock.patch.dict(study.FARMS, {"synthetic": cfg}), mock.patch.object(bht, "year_records", year_records):
        yield


def test_hour_at_the_year_boundary_pools_both_years(two_year_farm):
    table, _ = bht.build_farm("synthetic")
    hour = table[table["time"] == pd.Timestamp("2024-01-01 00:00", tz=UTC)]
    # the period ending 00:00 (2023 file, 1 MW) and the five ending 00:10-00:50 (2024 file, 2 MW)
    assert np.isclose(hour["power"].iloc[0], (1 + 5 * 2) / 6)


def test_table_ends_with_the_last_study_year(two_year_farm):
    table, report = bht.build_farm("synthetic")
    assert table["time"].max() == pd.Timestamp("2024-12-31 23:00", tz=UTC)
    assert report["years"]["2024"]["coverage"]["hours_present"] == 8784
    assert report["years"]["2024"]["coverage"]["share_present"] == 1.0


def test_each_turbine_ends_with_its_last_year():
    def year_records(farm, year):
        ends = pd.date_range(f"{year}-01-01 00:10", f"{year + 1}-01-01 00:00", freq="10min")
        turbines = ["A", "B"] if year == 2023 else ["A"]  # B has no 2024 file
        return pd.concat([_records(ends, turbine=t) for t in turbines], ignore_index=True)

    cfg = {"rated_mw": 3.0, "years": [2023, 2024]}
    with mock.patch.dict(study.FARMS, {"synthetic": cfg}), mock.patch.object(bht, "year_records", year_records):
        table, report = bht.build_farm("synthetic")
    last = table.groupby("TurbID")["time"].max()
    assert last["A"] == pd.Timestamp("2024-12-31 23:00", tz=UTC)
    assert last["B"] == pd.Timestamp("2023-12-31 23:00", tz=UTC)  # not the 2024-01-01 00:00 hour of one record
    assert report["years"]["2024"]["coverage"]["turbines"] == 1


def test_exact_repeats_are_kept_once_and_conflicting_ones_dropped():
    ends = ["2024-01-01 00:10", "2024-01-01 00:20", "2024-01-01 00:30"]
    rec = _records(ends, power=[1.0, 1.0, 1.0])
    repeats = pd.concat([rec, rec.iloc[[0]], rec.iloc[[1]].assign(power=1.5)], ignore_index=True)
    cfg = {"rated_mw": 3.0, "years": [2024]}
    with mock.patch.dict(study.FARMS, {"synthetic": cfg}), \
            mock.patch.object(bht, "year_records", lambda farm, year: repeats):
        table, report = bht.build_farm("synthetic")
    assert report["records_10min"]["exact_repeats_removed"] == 1
    assert report["records_10min"]["conflicting_repeats_dropped"] == 2
    assert table["power"].tolist() == [1.0]  # records ending 00:10 and 00:30 remain


def test_hours_missing_a_feature_are_dropped_and_counted():
    ends = pd.date_range("2024-01-01 00:00", periods=18, freq="10min")  # hours 00, 01 and 02
    rec = _records(ends, temperature=[280.0] * 6 + [np.nan] * 6 + [280.0] * 6)
    cfg = {"rated_mw": 3.0, "years": [2024]}
    with mock.patch.dict(study.FARMS, {"synthetic": cfg}), \
            mock.patch.object(bht, "year_records", lambda farm, year: rec):
        table, report = bht.build_farm("synthetic")
    cov = report["years"]["2024"]["coverage"]
    assert cov["hours_with_a_valid_record"] == 3 and cov["hours_dropped_missing_a_feature"] == 1
    assert report["hours_missing_each_feature"] == {"density": 1, "temperature": 1}
    assert len(table) == 2


def test_direction_check_compares_yaw_with_the_wind_direction():
    ends = pd.date_range("2024-01-01 00:00", periods=12, freq="10min")  # hours 00 and 01
    rec = _records(ends, power=[2.0] * 6 + [0.0] * 6, wind_direction=355.0)
    rec["actual_wind_direction"] = [5.0] * 6 + [55.0] * 6  # 10 deg off while producing, 60 deg when not
    out = bht.direction_check(rec, rated_mw=2.3)
    assert out["producing"]["n_hours"] == 1 and np.isclose(out["producing"]["mean_abs_deg"], 10.0)
    assert np.isclose(out["not_producing"]["mean_abs_deg"], 60.0)
    assert out["not_producing"]["share_over_30_deg"] == 1.0
    assert bht.direction_check(rec.assign(actual_wind_direction=np.nan), rated_mw=2.3) is None


def test_greenbyte_load_year_is_hourly_means_of_load_records():
    static = pd.DataFrame({"Title": ["Farm 1"], "Alternative Title": ["F1"], "Rated power (kW)": [2050],
                           "Elevation (m)": [100.0]}).set_index("Title")
    header = "# Date and time,Wind speed (m/s),Wind direction (°),Power (kW),Nacelle ambient temperature (°C)\n"
    rows = "".join(f"2024-01-01 0{h}:{m}0:00,7.0,180.0,{500 + 10 * m},10.0\n" for h in range(2) for m in range(6))
    with tempfile.TemporaryDirectory() as d:
        zp = Path(d) / "y.zip"
        with zipfile.ZipFile(zp, "w") as zf:
            zf.writestr("Turbine_Data_Farm_1_2024-01-01_-_2025-01-01_1.csv", header + rows)
        records = greenbyte_loader.load_records([zp], static, 2024)
        year = greenbyte_loader.load_year([zp], static, 2024)
    assert len(records) == 12 and records["period_end"].min() == pd.Timestamp("2024-01-01 00:10", tz=UTC)
    pd.testing.assert_frame_equal(year, hourly_means(records, 2.05).dropna().reset_index(drop=True))


def _hot_zip(path: Path, with_actual_direction: bool) -> None:
    stamps = ["2022-05-01 00:10:00", "2022-05-01 00:20:00"]
    turb = pd.DataFrame({"TimeStamp": stamps, "StationId": 2304510, "wtc_YawPos_mean": [350.0, 10.0],
                         "wtc_PrWindSp_mean": [8.0, 9.0], "wtc_AcWindSp_mean": [8.1, 9.1]})
    if with_actual_direction:
        turb["wtc_ActualWindDirection_mean"] = [352.0, 12.0]
    grid = pd.DataFrame({"TimeStamp": stamps, "StationId": 2304510, "wtc_ActPower_mean": [1000.0, 1200.0]})
    temp = pd.DataFrame({"TimeStamp": stamps, "StationId": 2304510, "wtc_AmbieTmp_mean": [5.0, 6.0]})
    with zipfile.ZipFile(path, "w") as zf:
        for name, df in (("tblSCTurbine", turb), ("tblSCTurGrid", grid), ("tblSCTurTemp", temp)):
            zf.writestr(f"{name}_2022_05.csv", df.to_csv(index=False))


@pytest.mark.parametrize("with_actual_direction", [True, False])
def test_hot_loader_reads_the_wind_direction_where_recorded(with_actual_direction):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "Hill_of_Towie_turbine_metadata.csv").write_text("Turbine Name,Station ID\nT01,2304510\n")
        _hot_zip(Path(d) / "2022.zip", with_actual_direction)
        with mock.patch.object(hot_loader, "RAW_DIR", Path(d)):
            df = hot_loader.load_zip(Path(d) / "2022.zip")
    assert df["TurbID"].tolist() == ["T01", "T01"]
    assert df["wind_direction"].tolist() == [350.0, 10.0]  # yaw position, as before
    assert df["wind_speed"].tolist() == [8.0, 9.0]  # primary anemometer
    expected = [352.0, 12.0] if with_actual_direction else [np.nan, np.nan]
    np.testing.assert_array_equal(df["actual_wind_direction"].to_numpy(), expected)
