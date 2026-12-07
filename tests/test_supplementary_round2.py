"""Round 2 of the post hoc supplementary experiments (docs/supplementary.md,
Round 2): the random-hour training windows of H and their guards, the
shortcut diagnostic, the sets server2 and smoke2 and their paths (synthetic
data and temporary directories only)."""

import numpy as np
import pandas as pd
import pytest

from src.data import study
from src.study import supplementary as sp


# ---------------------------------------------------------------------------
# Sets and names
# ---------------------------------------------------------------------------

def test_round2_sets_keep_their_models_records_and_predictions_apart_from_round1():
    names = {"laptop": "S_A2_seed0", "server": "S_srv_A2_seed0", "smoke": "S_smoke_A2_seed0",
             "server2": "S_r2_A2_seed0", "smoke2": "S_smoke2_A2_seed0"}
    assert {k: sp.set_of(n).name for k, n in names.items()} == {k: k for k in names}
    dirs = [sp.SETS[k].model_dir for k in names] + [sp.SETS[k].output_dir for k in names]
    assert len(set(dirs)) == len(dirs)
    assert len({sp.record_path(n) for n in names.values()}) == len(names)
    # a round 1 name never falls into a round 2 set, nor a round 2 name into round 1's
    assert sp.set_of("S_srv_B2_seed1").name == "server" and sp.set_of("S_r2_fixed_B2_seed1").name == "server2"
    assert sp.set_of("S_smoke_C1_seed1").name == "smoke" and sp.set_of("S_smoke2_C1_seed1").name == "smoke2"
    assert sp.SETS["server2"].output_dir == sp.OUTPUT_DIR / "server2"
    assert sp.SETS["smoke2"].output_dir.is_relative_to(sp.SETS["smoke2"].model_dir)  # git-ignored
    assert sp.random_hours_path(sp.SETS["server2"]).parent == sp.SETS["server2"].model_dir


def test_fixed_hour_references_are_round1_models_where_round1_predicted_and_round2_runs_elsewhere():
    s = sp.SETS["server2"]
    assert sp.fixed_name(s, "C1", 2, "test") == "S_srv_C1_seed2"
    assert sp.fixed_name(s, "C1", 2, "validation") == "S_r2_fixed_C1_seed2"
    assert sp.fixed_name(s, "B2", 0, "confirmation") == "S_srv_B2_seed0"
    assert sp.fixed_name(s, "B2", 0, "test_dense") == "S_r2_fixed_B2_seed0"
    assert sp.fixed_name(sp.SETS["smoke2"], "A2_no_turbine", 1, "validation") == "S_smoke2_fixed_A2_no_turbine_seed1"


# ---------------------------------------------------------------------------
# H: random start hours
# ---------------------------------------------------------------------------

def test_the_random_hour_days_keep_the_studys_guards_for_every_hour_of_the_day():
    days = sp.random_hour_days()
    start, end = study.SPLITS["train"]
    assert days[0] == start + study.LOOKBACK_HOURS * sp.H  # 11 January 2017
    assert days[-1] + 23 * sp.H <= end - study.EMBARGO_HOURS * sp.H < days[-1] + pd.Timedelta(days=1) + 23 * sp.H
    assert (days[1:] - days[:-1] == pd.Timedelta(days=1)).all()


def test_random_hour_origins_are_one_per_turbine_and_day_and_the_same_on_every_run():
    a, b = sp.random_hour_origins(), sp.random_hour_origins()
    pd.testing.assert_frame_equal(a, b)
    assert not a.equals(sp.random_hour_origins(seed=1))
    days = sp.random_hour_days()
    assert len(a) == len(sp.TURBINES) * len(days)
    assert not a.assign(day=a["origin"].dt.floor("D")).duplicated(["farm", "turbine", "day"]).any()
    assert set(a["origin"].dt.floor("D")) == set(days)
    assert (a["origin"].dt.minute == 0).all() and a["origin"].dt.tz is not None
    sp.check_random_hours(a.assign(split="train", nwp_init=pd.NaT))


def test_random_hours_are_not_tied_to_the_turbine_while_the_studys_are():
    a = sp.random_hour_origins()
    for farm, g in a.groupby("farm"):
        hours = g["origin"].dt.hour
        assert sp.cramers_v(g["turbine"], hours) < 0.06
        assert (g.groupby("turbine")["origin"].agg(lambda o: o.dt.hour.nunique()) == 24).all()
        counts = hours.value_counts()
        assert len(counts) == 24 and counts.min() > 0.8 * len(g) / 24
        grid = study.grid_origins(farm, "train")
        assert sp.cramers_v(grid["turbine"], grid["origin"].dt.hour) == pytest.approx(1.0)


def test_cramers_v_is_zero_for_independent_and_one_for_tied_categories():
    turbine = np.repeat(["a", "b", "c"], 24)
    assert sp.cramers_v(turbine, np.tile(np.arange(24), 3)) == pytest.approx(0.0)
    assert sp.cramers_v(turbine, np.repeat([0, 5, 9], 24)) == pytest.approx(1.0)


def window(**kw):
    base = {"farm": "kelmarsh", "turbine": "KWF1", "split": "train",
            "origin": pd.Timestamp("2020-05-05 13:00", tz="UTC"), "nwp_init": pd.NaT}
    return pd.DataFrame([{**base, **kw}])


@pytest.mark.parametrize("bad", [
    {"split": "validation"},
    {"split": "test_dense", "nwp_init": pd.Timestamp("2020-05-04 12:00", tz="UTC")},
    {"turbine": "KWF7"},
    {"farm": "penmanshiel", "turbine": "WTG01"},
    {"origin": pd.Timestamp("2017-01-10 23:00", tz="UTC")},  # within 240 h of 2017
    {"origin": pd.Timestamp("2022-12-25 01:00", tz="UTC")},  # within the embargo
    {"origin": pd.Timestamp("2023-03-01 00:00", tz="UTC")},
])
def test_the_random_hour_guard_stops_any_window_outside_the_training_rules(bad):
    sp.check_random_hours(window())
    with pytest.raises(ValueError):
        sp.check_random_hours(window(**bad))


def test_the_random_hour_guard_stops_two_windows_of_one_turbine_on_one_day():
    two = pd.concat([window(), window(origin=pd.Timestamp("2020-05-05 20:00", tz="UTC"))], ignore_index=True)
    with pytest.raises(ValueError, match="one day"):
        sp.check_random_hours(two)
    sp.check_random_hours(pd.concat([window(), window(turbine="KWF2")], ignore_index=True))


def test_mixed_training_takes_its_analysis_windows_from_the_random_hour_index():
    index = pd.concat([window(), window(split="test_dense", origin=pd.Timestamp("2024-03-01", tz="UTC"),
                                        nwp_init=pd.Timestamp("2024-02-29 12:00", tz="UTC"))], ignore_index=True)
    random = window(turbine="KWF3", origin=pd.Timestamp("2019-02-02 07:00", tz="UTC"))
    windows, guard = sp.s3_training_windows(index, True, analysis=random)
    assert list(windows["turbine"]) == ["KWF1", "KWF3"] and list(windows["split"]) == ["test_dense", "train"]
    assert windows.loc[windows["split"] == "train", "origin"].iloc[0].hour == 7
    alone, _ = sp.s3_training_windows(index, False, analysis=random)
    assert list(alone["split"]) == ["test_dense"]


# ---------------------------------------------------------------------------
# H: the shortcut
# ---------------------------------------------------------------------------

def test_turbine_corrections_average_the_day_ahead_median_minus_the_curve_in_percent_of_rated():
    rated = study.FARMS["kelmarsh"]["rated_mw"]
    w = pd.DataFrame({"farm": ["kelmarsh"] * 3, "turbine": ["KWF1", "KWF1", "KWF2"]})
    curve = np.ones((3, 168, 19))
    values = curve.copy()
    values[0, :24] += 0.1 * rated
    values[1, :24] += 0.3 * rated
    values[2, 24:] += 1.0  # after day one: not counted
    out = sp.turbine_corrections(w, values, curve)
    assert out[("kelmarsh", "KWF1")] == pytest.approx(20.0) and out[("kelmarsh", "KWF2")] == pytest.approx(0.0)


def test_each_hill_of_towie_test_hour_has_one_training_owner():
    owners = sp.start_hour_owners("hill_of_towie")
    assert {h: owners[h] for h in (0, 3, 7, 10, 14, 17, 21)} == {
        0: "T01", 3: "T04", 7: "T07", 10: "T10", 14: "T13", 17: "T16", 21: "T19"}
    assert len(owners) == len(study.FARMS["hill_of_towie"]["turbines"]["train"])


def test_the_shortcut_correlations_separate_own_turbine_from_owner_of_the_start_hour():
    turbines = ["T1", "T2", "T3", "T4"]
    owners = {0: "T1", 1: "T2", 2: "T3", 3: "T4"}
    validation = pd.Series([1.0, 2.0, 3.0, 4.0], index=turbines)
    test_hour = pd.Series([1, 0, 3, 2], index=turbines)  # each turbine starts at another's hour
    follows_owner = pd.Series([2.0, 1.0, 4.0, 3.0], index=turbines)
    out = sp.shortcut_correlations(follows_owner, validation, test_hour, owners)
    assert out["owner_of_start_hour"] == pytest.approx(1.0) and out["own"] < 0.7
    assert out["n_turbines"] == 4 and out["turbines_owning_their_test_hour"] == 0
    out = sp.shortcut_correlations(validation, validation, test_hour, owners)
    assert out["own"] == pytest.approx(1.0)
    flat = sp.shortcut_correlations(pd.Series(1.0, index=turbines), validation, test_hour, owners)
    assert flat["own"] is None and flat["owner_of_start_hour"] is None
