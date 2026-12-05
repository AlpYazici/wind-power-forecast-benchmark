"""Tests for the shared hourly step and the Greenbyte loader on small synthetic files
(no downloaded data needed)."""

import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import greenbyte_loader
from src.data.scada import R_D, WINDFM_FEATURES, hourly_means, pressure_from_elevation

UTC = "UTC"


def _records(ends, **values):
    """10-minute records of turbine "A" ending at *ends*; unset features get defaults."""
    n = len(ends)
    data = {"wind_speed": 8.0, "wind_direction": 270.0, "power": 1.0,
            "temperature": 280.0, "pressure": 100000.0, **values}
    return pd.DataFrame({
        "period_end": pd.to_datetime(ends, utc=True),
        "TurbID": "A",
        **{k: np.resize(np.asarray(v, dtype=float), n) for k, v in data.items()},
    })


class TestHourlyMeans:
    def test_columns_match_hill_of_towie_table(self):
        out = hourly_means(_records(["2024-01-01 00:10"]), rated_mw=2.0)
        assert list(out.columns) == ["TurbID", "time", *WINDFM_FEATURES]
        assert str(out["time"].dt.tz) == UTC

    def test_hour_holds_periods_ending_on_the_hour_to_fifty_past(self):
        ends = pd.date_range("2024-01-01 00:10", "2024-01-01 01:00", freq="10min")
        out = hourly_means(_records(ends, power=[1, 1, 1, 1, 1, 2]), rated_mw=3.0)
        assert out["time"].tolist() == [pd.Timestamp("2024-01-01 00:00", tz=UTC),
                                       pd.Timestamp("2024-01-01 01:00", tz=UTC)]
        assert out["power"].tolist() == [1.0, 2.0]

    def test_directions_are_averaged_on_the_circle(self):
        out = hourly_means(_records(["2024-01-01 00:10", "2024-01-01 00:20"],
                                    wind_direction=[350.0, 10.0]), rated_mw=2.0)
        d = out["wind_direction"].iloc[0]
        assert min(d, 360 - d) < 1e-9

    def test_cleaning_matches_hot_loader(self):
        ends = pd.date_range("2024-01-01 00:10", periods=5, freq="10min")
        out = hourly_means(_records(ends, power=[-0.1, 3.0, np.nan, 1.0, 1.0],
                                    wind_speed=[5.0, 5.0, 5.0, 45.0, np.nan]), rated_mw=2.0)
        # -0.1 -> 0 and 3.0 -> 2.0 are kept; missing power, missing and >40 m/s wind dropped
        assert out["power"].tolist() == [1.0]
        assert out["wind_speed"].tolist() == [5.0]

    def test_duplicated_periods_are_dropped(self):
        out = hourly_means(_records(["2024-01-01 00:10", "2024-01-01 00:10", "2024-01-01 00:20"],
                                    power=[0.5, 1.5, 1.0]), rated_mw=2.0)
        assert out["power"].tolist() == [1.0]

    def test_gaps_stay_gaps_and_missing_features_stay_nan(self):
        out = hourly_means(_records(["2024-01-01 00:10", "2024-01-01 03:10"],
                                    temperature=[np.nan, 280.0]), rated_mw=2.0)
        assert len(out) == 2  # hours 01:00 and 02:00 are absent, not filled
        assert np.isnan(out["temperature"].iloc[0]) and np.isnan(out["density"].iloc[0])

    def test_density_from_pressure_and_temperature(self):
        out = hourly_means(_records(["2024-01-01 00:10"], temperature=290.0, pressure=95000.0),
                           rated_mw=2.0)
        assert np.isclose(out["density"].iloc[0], 95000.0 / (R_D * 290.0))

    def test_pressure_from_elevation(self):
        assert np.isclose(pressure_from_elevation(0.0), 101325.0)
        assert 95000 < pressure_from_elevation(400.0) < 97000


GREENBYTE_HEADER = (
    "# This file was exported by Greenbyte.\n"
    "#\n"
    "# Time zone: UTC\n"
    "#\n"
    '# Date and time,Wind speed (m/s),"Wind speed, Standard deviation (m/s)",Wind direction (°),'
    "Nacelle position (°),Power (kW),Nacelle ambient temperature (°C),Hub temperature (°C)\n"
)


def _greenbyte_row(start, ws, wd, p, t):
    return f"{start},{ws},0.5,{wd},{wd},{p},{t},20\n"


def _greenbyte_zip(path: Path, files: dict[str, str]) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        for name, text in files.items():
            zf.writestr(name, text)
    return path


def _greenbyte_static() -> pd.DataFrame:
    return pd.DataFrame({
        "Title": ["Farm 1", "Farm 2"],
        "Alternative Title": ["F1", "F2"],
        "Rated power (kW)": [2050, 2050],
        "Elevation (m)": [100.0, 200.0],
    }).set_index("Title")


class TestGreenbyteLoader:
    def test_read_static_skips_empty_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "static.csv"
            path.write_text("\ufeffWind Farm,Title,Alternative Title,Rated power (kW),Elevation (m),\n"
                            "Farm,Farm 1,F1,2050,100,\n,,,,,\n,,,,,\n", encoding="utf-8")
            static = greenbyte_loader.read_static(path)
        assert static.index.tolist() == ["Farm 1"]
        assert static.loc["Farm 1", "Alternative Title"] == "F1"

    def test_load_year(self):
        rows = (
            _greenbyte_row("2023-12-31 23:50:00", 9.0, 90.0, 900.0, 5.0)  # previous year
            + _greenbyte_row("2024-01-01 00:00:00", 6.0, 350.0, 500.0, 7.0)
            + "2024-01-01 00:00:00,NaN,NaN,NaN,NaN,NaN,NaN,NaN\n"  # empty repeat of a timestamp
            + _greenbyte_row("2024-01-01 00:10:00", 8.0, 10.0, 2500.0, 9.0)
            + _greenbyte_row("2024-01-01 00:50:00", 7.0, 0.0, 600.0, 11.0)
            + _greenbyte_row("2024-01-01 02:00:00", 7.0, 0.0, 600.0, "NaN")  # no temperature
        )
        with tempfile.TemporaryDirectory() as tmp:
            zp = _greenbyte_zip(Path(tmp) / "y.zip", {
                "Turbine_Data_Farm_2_2024-01-01_-_2025-01-01_9.csv": GREENBYTE_HEADER + rows,
                "Status_Farm_2_2024-01-01_-_2025-01-01_9.csv": "# status\n",
            })
            out = greenbyte_loader.load_year([zp], _greenbyte_static(), 2024)

        # Start-of-period stamps 00:00, 00:10 and 00:50 end at 00:10 to 01:00: the period
        # ending 01:00 falls in hour 01:00; the 02:00 period has no temperature -> hour dropped.
        assert out["TurbID"].tolist() == ["F2", "F2"]
        assert out["time"].tolist() == [pd.Timestamp("2024-01-01 00:00", tz=UTC),
                                        pd.Timestamp("2024-01-01 01:00", tz=UTC)]
        first = out.iloc[0]
        assert np.isclose(first["power"], (0.5 + 2.05) / 2)  # kW -> MW, clipped to 2.05
        assert np.isclose(first["wind_speed"], 7.0)
        assert min(first["wind_direction"], 360 - first["wind_direction"]) < 1e-9
        assert np.isclose(first["temperature"], 273.15 + 8.0)
        assert np.isclose(first["pressure"], pressure_from_elevation(200.0))

    def test_unknown_turbine_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            zp = _greenbyte_zip(Path(tmp) / "y.zip", {
                "Turbine_Data_Other_1_2024-01-01_-_2025-01-01_1.csv": GREENBYTE_HEADER})
            try:
                greenbyte_loader.load_year([zp], _greenbyte_static(), 2024)
            except ValueError as e:
                assert "Turbine_Data_Other_1" in str(e)
            else:
                raise AssertionError("no error for a turbine missing from the static file")
