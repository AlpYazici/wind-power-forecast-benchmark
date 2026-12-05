"""scripts/study_design_a.py: Design A's inputs on synthetic data (no data after the origin but the forecast)."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tests.test_study_features import Synthetic, data, window  # noqa: F401  (fixture)

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("study_design_a", ROOT / "scripts" / "study_design_a.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
F = A.features
H = pd.Timedelta(hours=1)


@pytest.mark.parametrize("variant", list(A.VARIANTS))
def test_inputs_have_one_row_per_forecast_hour_and_the_variant_columns(data, variant):
    x = A.inputs(window("validation", "2023-05-01 00:00"), variant)
    assert x.shape == (168, len(A.VARIANTS[variant]))
    cols = dict(zip(A.VARIANTS[variant], x.T))
    assert (cols["lead"] == np.arange(1, 169)).all() and cols["hour"][:3].tolist() == [0, 1, 2]
    assert np.isnan(cols["curve_+3h"][-3:]).all() and not np.isnan(cols["curve_-3h"]).any()


def test_app_variant_reads_no_turbine_and_no_scada():
    assert not {"turbine", *A.HISTORY} & set(A.VARIANTS["app"])
    assert set(A.VARIANTS["full"]) - set(A.VARIANTS["no_history"]) == set(A.HISTORY)


@pytest.mark.parametrize("variant", list(A.VARIANTS))
def test_no_input_depends_on_data_after_the_origin_but_the_forecast(data, variant):
    w = window("validation", "2023-05-01 00:00")
    before = A.inputs(w, variant)
    origin, last = w["origin"][0], w["origin"][0] + 167 * H
    data.table.loc[data.table["time"] >= origin, ["power", "wind_speed", "wind_direction"]] += 1.0
    data.analysis.loc[data.analysis["time"] > last, ["wind_speed_10m", "wind_speed_80m"]] += 2.0
    F._scada.cache_clear()
    F.analysis_table.cache_clear()
    np.testing.assert_array_equal(before, A.inputs(w, variant))


def test_history_inputs_read_the_measured_power_before_the_origin(data):
    w = window("validation", "2023-05-01 00:00")
    cols = dict(zip(A.VARIANTS["full"], A.inputs(w, "full").T))
    p = data.table.set_index("time")["power"]
    origin = w["origin"][0]
    assert cols["last_power"][0] == pytest.approx(p[origin - H] / 2.05, rel=1e-6)
    assert cols["mean_power_24h"][0] == pytest.approx(p[origin - 24 * H:origin - H].mean() / 2.05, rel=1e-6)
    data.table.loc[data.table["time"] == origin - H, "power"] += 1.0
    F._scada.cache_clear()
    assert dict(zip(A.VARIANTS["full"], A.inputs(w, "full").T))["forecast_bias"][0] != cols["forecast_bias"][0]
