"""Tests for the La Haute Borne loader on a small synthetic zip (no downloaded data needed)."""

import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import la_haute_borne_loader
from src.data.scada import pressure_from_elevation

UTC = "UTC"

LHB_STATIC = (
    "\ufeffWind_turbine_name;Wind_turbine_long_name;Manufacturer;Model;Rated power (kW);"
    "Hub height (m);Rotor diameter (m);GPS;Altitude (m);Commissioning date;Department;Region,\n"
    "R1;E01;Senvion;MM82;2050;80;82;48.45,5.59;411;2009-01-15;Meuse;Grand Est\n"
)


def _lhb_csv(rows):
    return ("Date_time,Wind_turbine_name,Q_avg,S_avg,P_avg,Ws_avg\n"
            + "".join(f"{t},R1,0,0,{p},{ws}\n" for t, p, ws in rows))


class TestLaHauteBorneLoader:
    def test_load_year(self):
        # The clock time is UTC; the offset is ignored.
        rows = [
            ("2016-12-31T23:50:00+01:00", 300.0, 6.0),   # previous year
            ("2017-01-01T00:00:00+01:00", 500.0, 8.0),   # starts 00:00, ends 00:10 -> hour 00:00
            ("2017-01-01T00:10:00+01:00", 700.0, 9.0),
            ("2017-03-26T03:00:00+02:00", 100.0, 5.0),   # repeated time: both dropped
            ("2017-03-26T03:00:00+02:00", 900.0, 9.0),
            ("2017-06-01T10:00:00+02:00", 2100.0, 15.0),  # hour 10:00, clipped to 2.05 MW
        ]
        with tempfile.TemporaryDirectory() as tmp:
            zp = Path(tmp) / "lhb.zip"
            with zipfile.ZipFile(zp, "w") as zf:
                zf.writestr("d/static-information.csv", LHB_STATIC)
                zf.writestr("d/Cleaned data/Turbine_data_R1_2013-2018_F99.csv", _lhb_csv(rows))
                zf.writestr("d/Cleaned data/Turbine_data_R1_2013-2018_F95.csv", _lhb_csv(rows[:1]))
            out = la_haute_borne_loader.load_year(zp, 2017)

        assert out["time"].tolist() == [pd.Timestamp("2017-01-01 00:00", tz=UTC),
                                        pd.Timestamp("2017-06-01 10:00", tz=UTC)]
        assert np.allclose(out["power"], [0.6, 2.05])
        assert np.allclose(out["wind_speed"], [8.5, 15.0])
        assert np.allclose(out["pressure"], pressure_from_elevation(411.0))
        for col in ("wind_direction", "temperature", "density"):
            assert out[col].isna().all()
