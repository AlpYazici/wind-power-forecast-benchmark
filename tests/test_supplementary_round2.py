"""Round 2 of the post hoc supplementary experiments (docs/supplementary.md,
Round 2): the random-hour training windows of H and their guards, the
shortcut diagnostic, the sets server2 and smoke2 and their paths (synthetic
data and temporary directories only)."""

import dataclasses
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import torch

from src.data import study
from src.study import supplementary as sp
from tests.test_study_features import Synthetic, data  # noqa: F401  (fixture)
from tests.test_study_features import window as feature_window
from tests.test_study_windfm_b import C as WC, K as WK, T as WT, inputs as windfm_inputs, small_models

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


T = load("supplementary_train")
R = load("supplementary_r2_sample")


def in_tmp(monkeypatch, path):
    """Every set of runs keeps its model files, records and outputs under *path*."""
    monkeypatch.setattr(sp, "SETS", {k: dataclasses.replace(v, model_dir=path / k, output_dir=path / k / "outputs")
                                     for k, v in sp.SETS.items()})
    monkeypatch.setattr(sp, "record_path", lambda m, root=None: sp.set_of(m).output_dir / f"model_{m}.json")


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


# ---------------------------------------------------------------------------
# The training script's round 2 models
# ---------------------------------------------------------------------------

def test_round2_trains_h_with_every_seed_f_with_seed_0_and_reruns_round1_models_on_missing_windows():
    for name, seeds in (("server2", (0, 1, 2)), ("smoke2", (0, 1))):
        s = sp.SETS[name]
        models = T.round2_models(s)
        assert all(sp.set_of(n) is s and T.MODELS[n] == spec for n, spec in models.items())
        h = {n: m for n, m in models.items() if m["experiment"] == "H"}
        assert set(h) == {f"{s.prefix}{c}_seed{k}" for c in ("A2", "A2_no_turbine", "B2", "C1", "C1_turbine")
                          for k in seeds}
        assert all(m["training"] == "random_hours" and m["splits"] == ["validation", *T.ALL_SPLITS]
                   for m in h.values())
        assert {(m["design"], m["variant"]) for m in h.values()} == {
            ("A", "full"), ("A", "no_turbine"), ("B", "full"), ("C", "full"), ("C", "turbine")}
        f = {n: m for n, m in models.items() if m["experiment"] == "F"}
        assert set(f) == {f"{s.prefix}{c}_{t}" for c in ("A2", "B2", "C1") for t in ("issued", "mixed")}
        assert all(m["seed"] == 0 and m["splits"] == ["confirmation", "confirmation_dense"] for m in f.values())
        assert {m["training"] for m in f.values()} == {"issued", "mixed_random_hours"}
        fixed = {n: m for n, m in models.items() if m["training"] == "fixed_hours"}
        assert len(fixed) == 4 * len(seeds) and len(models) == len(h) + len(f) + len(fixed)
        r1 = sp.SETS[sp.ROUND1[name]].prefix
        for n, m in fixed.items():
            configuration = n[len(f"{s.prefix}fixed_"):].rsplit("_seed", 1)[0]
            assert m["trained_model"] == f"{r1}{configuration}_seed{m['seed']}" and m["trained_model"] in T.MODELS
            done = set(T.MODELS[m["trained_model"]]["splits"])
            assert set(m["splits"]) == {"validation", *T.ALL_SPLITS} - done and "validation" in m["splits"]
            assert (m["design"] == "B") == ("test_dense" in m["splits"])


def test_no_round2_name_is_a_round1_name_or_lies_in_a_round1_directory():
    round1 = {n for n in T.MODELS if sp.set_of(n).name in ("laptop", "server", "smoke")}
    round2 = {n for n in T.MODELS if sp.set_of(n).name in ("server2", "smoke2")}
    assert round2 and not round1 & round2
    for n in round2:
        assert sp.set_of(n).model_dir.name in ("server2", "smoke2")
        assert not any(n.startswith(p) for p in ("S_srv_", "S_smoke_"))


ALL_ORIGINS = sp.random_hour_origins()


def origins_subset():
    o = ALL_ORIGINS
    return o[o["turbine"].isin(["KWF1", "KWF2"]) & (o["origin"] < pd.Timestamp("2017-03-01", tz="UTC"))]


def hourly_with_gap(farm):
    times = pd.date_range("2017-01-01", "2017-04-01", freq="h", tz="UTC")
    rows = [pd.DataFrame({"TurbID": t, "time": times}) for t in ("KWF1", "KWF2")]
    rows[1] = rows[1][rows[1]["time"] != pd.Timestamp("2017-02-01 05:00", tz="UTC")]  # one missing hour of KWF2
    return pd.concat(rows, ignore_index=True)


@pytest.fixture
def random_index(tmp_path, monkeypatch):
    in_tmp(monkeypatch, tmp_path)
    monkeypatch.setattr(sp, "random_hour_origins", origins_subset)
    monkeypatch.setattr(T.study, "read_hourly", hourly_with_gap)
    index = pd.DataFrame({"farm": ["kelmarsh"], "turbine": ["KWF1"], "split": ["train"],
                          "origin": [pd.Timestamp("2017-01-11", tz="UTC")],
                          "nwp_init": pd.Series([pd.NaT], dtype="datetime64[us, UTC]"), "aeroup": [None]})
    monkeypatch.setattr(T.study, "read_windows", lambda: index)
    monkeypatch.setattr(T.study, "provenance", lambda script, inputs, outputs: {"command": script})
    s = sp.SETS["server2"]
    T.random_hours_index(s)
    return s


def test_the_random_hour_index_keeps_complete_windows_records_them_and_is_built_once(random_index):
    s = random_index
    w = T.read_random_hours(s)
    record = json.loads(sp.random_hours_record(s).read_text())
    gap = pd.Timestamp("2017-02-01 05:00", tz="UTC")
    candidates = origins_subset()
    reaches_gap = ((candidates["turbine"] == "KWF2") & (candidates["origin"] - 240 * sp.H <= gap)
                   & (gap < candidates["origin"] + 168 * sp.H))
    assert len(w) == record["complete_windows"] == int((~reaches_gap).sum()) < len(candidates)
    assert list(w.columns) == T.INDEX_COLUMNS and (w["split"] == "train").all() and w["nwp_init"].isna().all()
    assert record["md5"] == sp.study.md5(sp.random_hours_path(s)) and record["seed"] == 0
    assert 0 <= record["random_hours"]["kelmarsh"]["cramers_v_turbine_start_hour"] <= 1 and "study_index" in record
    with pytest.raises(FileExistsError, match="built once"):
        T.random_hours_index(s)


def test_a_changed_random_hour_index_is_refused(random_index):
    s = random_index
    w = pd.read_parquet(sp.random_hours_path(s))
    w.iloc[:-1].to_parquet(sp.random_hours_path(s), index=False)
    with pytest.raises(ValueError, match="is not the index"):
        T.read_random_hours(s)
    sp.random_hours_record(s).unlink()
    with pytest.raises(FileNotFoundError, match="build the index first"):
        T.read_random_hours(s)


def test_mixed_round2_training_reads_the_random_hour_windows_and_the_2024_dense_windows(random_index, monkeypatch):
    s = random_index
    index = pd.DataFrame({"farm": ["kelmarsh", "kelmarsh"], "turbine": ["KWF1", "KWF1"], "split": ["train", "test_dense"],
                          "origin": pd.to_datetime(["2017-01-11", "2024-03-01"], utc=True),
                          "nwp_init": pd.to_datetime([None, "2024-02-29 12:00"], utc=True), "aeroup": [None, None]})
    windows, guard = T.training_windows("mixed_random_hours", index, s)
    random = T.read_random_hours(s)
    assert len(windows) == len(random) + 1 and guard["issued_windows_dropped"] == 0
    assert (windows["split"] == "train").sum() == len(random) and "2017-01-11" not in set(
        windows.loc[windows["split"] == "train", "origin"].astype(str))
    pd.testing.assert_frame_equal(T.training_windows("random_hours", index, s)[0], random)


def test_b_trained_on_issued_windows_reads_their_targets_through_s3s_guard(data, tmp_path, monkeypatch):
    B, seen = T.design_b, {}
    issued = feature_window("test_dense", "2024-06-02 00:00", pd.Timestamp("2024-06-01 12:00", tz="UTC"))

    def training_data(w, variant, device):
        seen["targets"] = B.target_series(w, variant)
        return {}

    monkeypatch.setattr(B, "training_data", training_data)
    monkeypatch.setattr(B, "fine_tune", lambda d, c, dev: (torch.nn.Linear(1, 1), {}))
    in_tmp(monkeypatch, tmp_path)
    T.train_b("S_r2_B2_issued", T.MODELS["S_r2_B2_issued"], issued, "cpu")
    target = T.features.window_scada(issued, "target", B.wb.FEATURES)
    np.testing.assert_array_equal(seen["targets"][..., B.wb.POWER], target["power"])
    assert B.target_series is not T.s3_target_series
    with pytest.raises(ValueError, match="training windows only"):  # B's own reader, outside F
        T.train_b("S_r2_B2_seed0", T.MODELS["S_r2_B2_seed0"], issued, "cpu")
    late = feature_window("test_dense", "2024-12-26 00:00", pd.Timestamp("2024-12-25 12:00", tz="UTC"))
    with pytest.raises(ValueError, match="on or after"):
        T.train_b("S_r2_B2_mixed", T.MODELS["S_r2_B2_mixed"], late, "cpu")


@pytest.fixture
def round1_model(tmp_path, monkeypatch):
    """Round 1's smoke model S_smoke_C1_seed1: a model file and its record, under *tmp_path*."""
    in_tmp(monkeypatch, tmp_path)
    monkeypatch.setattr(T, "PROJECT_ROOT", tmp_path)
    model = tmp_path / "smoke" / "S_smoke_C1_seed1.pt"
    model.parent.mkdir(parents=True)
    model.write_bytes(b"round 1 model")
    record = sp.record_path("S_smoke_C1_seed1")
    record.parent.mkdir(parents=True)
    record.write_text(json.dumps({"model_files_md5": {"smoke/S_smoke_C1_seed1.pt": sp.study.md5(model)}}))
    store = tmp_path / "store"
    write = sp.write_predictions
    monkeypatch.setattr(sp, "write_predictions", lambda *a, **k: write(*a, **k, root=store))
    scored = pd.DataFrame({"farm": ["kelmarsh"] * 4, "turbine": ["KWF1"] * 4,
                           "origin": pd.date_range("2023-03-01", periods=4, freq="D", tz="UTC"),
                           "nwp_init": pd.Series([pd.NaT] * 4, dtype="datetime64[us, UTC]")})
    monkeypatch.setattr(T.study, "read_windows", lambda: scored)
    monkeypatch.setattr(T.predictions, "scored_windows", lambda split, index: scored)
    monkeypatch.setattr(T.study, "provenance", lambda script, inputs, outputs: {"inputs": sorted(map(str, inputs))})
    calls = []
    monkeypatch.setattr(T, "predict", lambda design, path, w, variant, seed, device: calls.append(
        (design, path, len(w), variant, seed)) or np.ones((len(w), 168, 19)))
    return model, store, calls


def test_a_fixed_hour_run_predicts_round1s_model_file_on_the_missing_windows_once(round1_model):
    model, store, calls = round1_model
    T.run_model("S_smoke2_fixed_C1_seed1", "cpu", 1, {"cpu_jobs": 2, "gpu_jobs": 1})
    assert calls == [("C", model, 3, "full", 1)]  # smoke: 3 windows per farm, validation only
    record = json.loads(sp.record_path("S_smoke2_fixed_C1_seed1").read_text())
    assert list(record["predictions"]) == ["validation"] and record["trained_model"] == "S_smoke_C1_seed1"
    assert record["model_files_md5"] == {"smoke/S_smoke_C1_seed1.pt": sp.study.md5(model)}
    assert record["jobs_at_once"] == {"cpu_jobs": 2, "gpu_jobs": 1} and record["threads"] == 1
    assert record["peak_memory_mb"]["cpu_max_rss_mb"] > 0
    assert (store / "S_smoke2_fixed_C1_seed1" / "validation.parquet").exists()
    with pytest.raises(FileExistsError, match="made once"):
        T.run_model("S_smoke2_fixed_C1_seed1", "cpu", 1)


def test_a_fixed_hour_run_refuses_a_round1_model_file_that_is_not_its_records(round1_model):
    model, store, calls = round1_model
    model.write_bytes(b"another model")
    with pytest.raises(ValueError, match="is not the model file"):
        T.run_model("S_smoke2_fixed_C1_seed1", "cpu", 1)
    with pytest.raises(FileNotFoundError, match="round 1 must be complete"):
        T.run_model("S_smoke2_fixed_C1_seed0", "cpu", 1)
    assert calls == [] and not store.exists()


# ---------------------------------------------------------------------------
# T: sampling settings
# ---------------------------------------------------------------------------

def test_sample_tp_at_temperature_1_and_top_p_1_draws_what_design_bs_sampler_draws():
    base, tok = small_models()
    model = R.wb.ForecastWindFM(base, WK).eval()
    _, _, stamp, cov, mask = windfm_inputs(n=2)
    x = torch.randn(2, WC, 6, generator=torch.Generator().manual_seed(3))
    torch.manual_seed(5)
    want = R.wb.sample(model, tok, x, stamp, cov, mask, n_samples=6)
    torch.manual_seed(5)
    got = R.sample_tp(model, tok, x, stamp, cov, mask, 6, temperature=1.0, top_p=1.0)
    assert torch.equal(got, want)


@pytest.mark.parametrize("temperature, top_p", [(0.6, 0.9), (0.9, 0.9)])
def test_sample_tp_draws_what_the_released_sampler_draws_at_the_papers_settings(temperature, top_p):
    base, tok = small_models()
    model = R.wb.ForecastWindFM(base, WK).eval()
    _, _, stamp, cov, mask = windfm_inputs(n=1)
    x = torch.randn(1, WC, 6, generator=torch.Generator().manual_seed(3))
    torch.manual_seed(7)
    want = R.auto_regressive_inference(tok, base, x, stamp[:, :WC], stamp[:, WC:], 512, WT - WC, clip=5,
                                       T=temperature, top_k=0, top_p=top_p, sample_count=30)[:, :, WC:]
    torch.manual_seed(7)
    got = R.sample_tp(model, tok, x, stamp, torch.zeros_like(cov), mask, 30, temperature, top_p)
    torch.testing.assert_close(got, torch.from_numpy(want), rtol=1e-4, atol=1e-4)
    torch.manual_seed(7)
    other = R.sample_tp(model, tok, x, stamp, torch.zeros_like(cov), mask, 30, 1.0, 1.0)
    assert not torch.equal(got, other)


def test_the_settings_are_the_studys_and_the_papers():
    assert R.SETTINGS["t1"] == {"n_samples": 50, "temperature": 1.0, "top_p": 1.0, "points": ["median", "mean"]}
    assert R.SETTINGS["mae"] == {"n_samples": 20, "temperature": 0.6, "top_p": 0.9, "points": ["mae"]}
    assert R.SETTINGS["rmse"] == {"n_samples": 20, "temperature": 0.9, "top_p": 0.9, "points": ["rmse"]}
    assert R.SAMPLE_BATCH == 32 and R.SEED == 0 and R.T_SPLITS == ("validation", "test", "confirmation")


def test_a_median_keeps_the_quantiles_and_a_mean_fills_every_column():
    samples = np.random.default_rng(0).normal(size=(3, 50, 168))
    out = R.points(samples, "t1")
    np.testing.assert_allclose(out["median"][:, :, 9], np.median(samples, axis=1))
    assert (np.diff(out["median"], axis=2) >= 0).all()
    np.testing.assert_allclose(out["mean"], np.repeat(samples.mean(axis=1)[:, :, None], 19, axis=2))
    assert list(R.points(samples[:, :20], "mae")) == ["mae"]


def test_sampling_runs_store_methods_of_their_own_set_apart_from_every_model():
    for name in ("server2", "smoke2"):
        s = sp.SETS[name]
        jobs = R.jobs(s)
        assert len(jobs) == 6 and all(sp.set_of(j) is s for j in jobs)
        methods = [m for j in jobs.values() for m in j["methods"]]
        assert len(methods) == len(set(methods)) == 8 and not set(methods) & set(T.MODELS)
        assert jobs[f"{s.prefix}T_pub_t1"]["methods"] == [f"{s.prefix}T_pub_median", f"{s.prefix}T_pub_mean"]
    assert R.n_samples(sp.SETS["server2"], "mae") == 20 and R.n_samples(sp.SETS["smoke2"], "t1") == 8


def test_the_validation_subset_is_fixed_sorted_and_no_larger_than_the_windows():
    w = pd.DataFrame({"origin": np.arange(1000)})
    a, b = R.validation_subset(w), R.validation_subset(w)
    assert a.equals(b) and len(a) == R.VALIDATION_SUBSET and a["origin"].is_monotonic_increasing
    assert len(R.validation_subset(w.head(9))) == 9


@pytest.fixture
def sampling(tmp_path, monkeypatch):
    """A sampling run's surroundings under *tmp_path*: no model, made-up samples, 4 windows per split."""
    in_tmp(monkeypatch, tmp_path)
    monkeypatch.setattr(R, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(T, "PROJECT_ROOT", tmp_path)
    store = tmp_path / "store"
    write = sp.write_predictions
    monkeypatch.setattr(sp, "write_predictions", lambda *a, **k: write(*a, **k, root=store))
    w = pd.DataFrame({"farm": ["kelmarsh"] * 4, "turbine": ["KWF1"] * 4,
                      "origin": pd.date_range("2023-03-01", periods=4, freq="D", tz="UTC")})
    monkeypatch.setattr(R.study, "read_windows", lambda: w)
    monkeypatch.setattr(R.predictions, "scored_windows", lambda split, index: w)
    monkeypatch.setattr(R.study, "provenance", lambda script, inputs, outputs: {})
    monkeypatch.setattr(R, "model_files", lambda m: [])
    for name, value in (("load_model", lambda d, p=None: None), ("load_tokenizer", lambda d: None),
                        ("history", lambda w, v: np.ones((len(w), 240, 6))), ("forecast", lambda *a: None)):
        monkeypatch.setattr(R.design_b, name, value)
    calls = []

    def power_samples(model, tok, hist, cov, origins, device, n, temperature, top_p, sampler="cached", **kw):
        calls.append((len(hist), n, temperature, top_p, sampler))
        return np.random.default_rng(len(calls)).uniform(-4, 0.5, (len(hist), n, 168))

    monkeypatch.setattr(R, "power_samples", power_samples)
    return store, calls


def test_a_sampling_run_stores_its_methods_once_and_clips_only_b(sampling):
    store, calls = sampling
    R.run("S_r2_T_B2_t1", "cpu", 2, {"cpu_jobs": 8, "gpu_jobs": 1})
    assert calls == [(4, 50, 1.0, 1.0, "cached")] * 3
    for m in ("S_r2_T_B2_median", "S_r2_T_B2_mean"):
        record = json.loads(sp.record_path(m).read_text())
        assert list(record["predictions"]) == ["validation", "test", "confirmation"]
        assert record["sampling"]["n_samples"] == 50 and record["jobs_at_once"] == {"cpu_jobs": 8, "gpu_jobs": 1}
        _, values, _ = R.predictions.read(m, "test", root=store)
        assert values.min() >= 0 and values.max() <= study.FARMS["kelmarsh"]["rated_mw"]
    with pytest.raises(FileExistsError, match="made once"):
        R.run("S_r2_T_B2_t1", "cpu", 2)


def test_published_windfm_waits_for_the_check_and_follows_its_sampler(sampling, monkeypatch):
    store, calls = sampling
    with pytest.raises(FileNotFoundError, match="--check first"):
        R.run("S_r2_T_pub_mae", "cpu", 2)
    R.check_path(sp.SETS["server2"]).parent.mkdir(parents=True, exist_ok=True)
    R.check_path(sp.SETS["server2"]).write_text(json.dumps({"published_sampler": "released"}))
    monkeypatch.setattr(R, "validation_subset", lambda w: w.head(2))
    R.run("S_r2_T_pub_mae", "cpu", 2)
    assert calls == [(2, 20, 0.6, 0.9, "released"), (4, 20, 0.6, 0.9, "released"), (4, 20, 0.6, 0.9, "released")]
    record = json.loads(sp.record_path("S_r2_T_pub_mae").read_text())
    assert record["sampling"]["sampler"] == "released" and record["predictions"]["validation"]["n_windows"] == 2
    _, values, _ = R.predictions.read("S_r2_T_pub_mae", "test", root=store)
    assert values.min() < 0  # published WindFM is not clipped


# ---------------------------------------------------------------------------
# Scoring and tables
# ---------------------------------------------------------------------------

E = load("supplementary_server")
S2 = load("supplementary_r2_score")
TB1 = load("supplementary_tables")
TB2 = load("supplementary_r2_tables")


def test_round1s_results_section_is_still_rendered_byte_for_byte_from_its_files():
    text = TB1.Tables(sp.SETS["server"]).tables()
    doc = TB1.DOC.read_text()
    assert doc.split(TB1.BEGIN, 1)[1].split(TB1.END, 1)[0] == "\n\n" + text + "\n"
    assert TB2.BEGIN in doc and TB2.END in doc and doc.index(TB1.END) < doc.index(TB2.BEGIN)


def test_each_round_writes_only_between_its_own_markers(tmp_path):
    doc = tmp_path / "doc.md"
    doc.write_text(f"# Doc\n\n{TB1.BEGIN}\n\nround 1\n{TB1.END}\n\n## Round 2\n\n{TB2.BEGIN}\n\nNot run yet.\n\n{TB2.END}\n")
    TB2.write_section(doc, "round 2 tables\n")
    TB1.write_section(doc, "round 1 again\n")
    text = doc.read_text()
    assert "round 2 tables" in text and "Not run yet" not in text and "round 1 again" in text
    assert text.count(TB1.BEGIN) == text.count(TB2.BEGIN) == 1 and text.endswith(TB2.END + "\n")


def test_h_scores_every_pairing_of_seeds_with_random_and_with_fixed_hours():
    s = sp.SETS["server2"]
    run = S2.h_run(s, "test")
    assert len(run["criteria"]["random_hours"]) == 3 * 3 * 6 and len(run["criteria"]["fixed_hours"]) == 2 * 3 * 6 + 2
    assert ("S_r2_C1_turbine_seed2", "S_r2_A2_no_turbine_seed0") in run["criteria"]["random_hours"]
    assert ("S_srv_C1_seed1", "S_srv_A2_seed2") in run["criteria"]["fixed_hours"] and ("C", "A") in run["pairs"]
    assert {("S_r2_B2_seed1", "S_srv_B2_seed1"), ("S_r2_C1_turbine_seed0", "S_srv_C1_seed0"),
            ("S_r2_C1_turbine_seed0", "S_r2_C1_seed0"), ("S_r2_A2_seed2", "S_r2_A2_seed0")} <= set(run["pairs"])
    assert set(run["methods"]) == {m for p in run["pairs"] for m in p}
    valid = S2.h_run(s, "validation")
    assert {"A2", "B2", "C1", "S_r2_fixed_C1_seed0", "S_r2_fixed_B2_seed2"} <= set(valid["methods"])
    assert not any(m.startswith("S_srv_") for m in valid["methods"])
    dense = S2.h_run(s, "test_dense")
    assert "S_r2_fixed_B2_seed0" in dense["methods"] and "S_srv_C1_seed0" in dense["methods"]
    for split in S2.H_SPLITS:  # every method scored is predicted on that split by its run
        for m in S2.h_run(s, split)["methods"]:
            if m.startswith(sp.PREFIX):
                assert split in T.MODELS[m]["splits"], (m, split)


def test_f_and_t_compare_what_the_plan_names():
    s = sp.SETS["server2"]
    f = S2.f_run(s, "confirmation_dense")
    assert set(f["models"].values()) == {f"S_r2_{c}_{t}" for c in ("A2", "B2", "C1") for t in ("issued", "mixed")}
    assert ("S_r2_C1_mixed", "S_r2_C1_seed0") in f["pairs"] and ("S_r2_B2_issued", "nwp_fitted") in f["pairs"]
    t = S2.t_run(s, "B2", "validation")
    assert t["stored"] == "B2" and ("S_r2_T_B2_mae", "S_r2_T_B2_median") in t["pairs"]
    assert ("S_r2_T_B2_rmse", "A2") in t["pairs"] and ("S_r2_T_B2_median", "B2") in t["pairs"]
    pub = S2.t_run(s, "pub", "test")
    assert pub["stored"] == "published_windfm" and "A" not in pub["methods"]
    assert set(S2.runs_of(s)) == {*(f"H_{x}" for x in S2.H_SPLITS), "F_confirmation", "F_confirmation_dense",
                                  *(f"T_{m}_{x}" for m in ("pub", "B2") for x in S2.T_SPLITS)}


def test_published_windfm_sampled_on_a_validation_subset_is_scored_on_that_subset(tmp_path, monkeypatch):
    in_tmp(monkeypatch, tmp_path)
    s = sp.SETS["server2"]
    run = S2.t_run(s, "pub", "validation")
    full = pd.DataFrame({"farm": ["kelmarsh"] * 5, "turbine": ["KWF1"] * 5,
                         "origin": pd.date_range("2023-03-01", periods=5, freq="D", tz="UTC")})
    monkeypatch.setattr(S2.s1, "STUDY_SCORED_WINDOWS", lambda split, index=None: full)
    record = sp.record_path(run["sampled"]["median"])
    record.parent.mkdir(parents=True)
    record.write_text(json.dumps({"sampling": {"sampler": "cached"}}))
    assert S2.windows_of(run)("validation") is full
    record.write_text(json.dumps({"sampling": {"sampler": "released"}}))
    monkeypatch.setattr(S2.predictions, "read", lambda m, split: (full.iloc[[1, 3]], None, None))
    assert S2.windows_of(run)("validation")["origin"].dt.day.tolist() == [2, 4]


# ---------------------------------------------------------------------------
# The entry point
# ---------------------------------------------------------------------------

def test_round2_runs_b_and_sampling_in_one_device_queue_and_the_rest_on_the_cpu():
    s = sp.SETS["server2"]
    device, cpu = E.round2_jobs(s, E.STEPS2)
    assert device[0] == E.SAMPLER_CHECK and device[1:7] == list(R.jobs(s))
    models = T.round2_models(s)
    assert set(device[7:]) == {n for n, m in models.items() if m["design"] == "B"}
    assert set(cpu) == {n for n, m in models.items() if m["design"] != "B"}
    first_fixed = min(i for i, n in enumerate(cpu) if T.MODELS[n]["training"] == "fixed_hours")
    assert all(T.MODELS[n]["training"] == "fixed_hours" for n in cpu[first_fixed:])  # trainings start first
    assert E.round2_jobs(s, ["sample"]) == ([E.SAMPLER_CHECK, *R.jobs(s)], [])
    assert E.round2_jobs(s, ["train"])[0] == device[7:]


def test_round2_skips_done_jobs_and_passes_threads_and_jobs_at_once(tmp_path, monkeypatch):
    in_tmp(monkeypatch, tmp_path)
    s = sp.SETS["smoke2"]
    done = {"S_smoke2_A2_seed0", E.SAMPLER_CHECK}
    monkeypatch.setattr(E, "job_done", lambda n, s: n in done)
    calls = []
    monkeypatch.setattr(E, "run_job", lambda n, s, d, t, logs, jobs: calls.append((n, d, t, jobs))
                        or (n, int(n == "S_smoke2_C1_seed1"), 0.0))
    assert E.run_round2(s, E.STEPS2, "cuda", 4, 3) == ["S_smoke2_C1_seed1"]
    device, cpu = E.round2_jobs(s, E.STEPS2)
    assert [c[0] for c in calls if c[1] == "cuda"] == [n for n in device if n not in done]
    assert sorted(c[0] for c in calls if c[1] == "cpu") == sorted(n for n in cpu if n not in done)
    assert {(c[2], tuple(c[3].items())) for c in calls} == {(4, (("cpu_jobs", 3), ("gpu_jobs", 1)))}


def test_a_job_is_done_only_when_every_record_is_complete(tmp_path, monkeypatch):
    in_tmp(monkeypatch, tmp_path)
    s = sp.SETS["server2"]
    median, mean = (sp.record_path(m) for m in R.jobs(s)["S_r2_T_B2_t1"]["methods"])
    median.parent.mkdir(parents=True)
    assert not E.job_done("S_r2_T_B2_t1", s)
    median.write_text("{}")
    assert not E.job_done("S_r2_T_B2_t1", s)  # the mean's record is missing
    mean.write_text('{"name": ')
    assert not E.job_done("S_r2_T_B2_t1", s)
    mean.write_text("{}")
    assert E.job_done("S_r2_T_B2_t1", s)
    assert E.job_records(E.SAMPLER_CHECK, s) == [R.check_path(s)]


def test_an_interrupted_round2_job_loses_its_partial_files_and_nothing_else(tmp_path, monkeypatch):
    in_tmp(monkeypatch, tmp_path)
    store, logs = tmp_path / "store", tmp_path / "logs"
    monkeypatch.setattr(E.predictions, "PREDICTIONS_DIR", store)
    s = sp.SETS["server2"]
    for d in (s.model_dir, s.output_dir, logs, sp.SETS["server"].model_dir):
        d.mkdir(parents=True, exist_ok=True)
    keep = [sp.SETS["server"].model_dir / "S_srv_C1_seed1.pt", s.model_dir / "S_r2_C1_seed10.pt",
            store / "S_srv_C1_seed1" / "validation.parquet", store / "S_r2_T_B2_mae" / "test.parquet"]
    partial = [s.model_dir / "S_r2_C1_seed1.pt", store / "S_r2_C1_seed1" / "test.parquet",
               store / "S_r2_T_B2_median" / "test.parquet", sp.record_path("S_r2_T_B2_median")]
    for p in [*keep, *partial]:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x")
    calls = []
    monkeypatch.setattr(E.subprocess, "run", lambda args, **kw: calls.append(args) or SimpleNamespace(returncode=0))
    jobs = {"cpu_jobs": 8, "gpu_jobs": 1}
    assert E.run_job("S_r2_C1_seed1", s, "cpu", 4, logs, jobs)[1] == 0
    assert E.run_job("S_r2_T_B2_t1", s, "cuda", 4, logs, jobs)[1] == 0
    assert not any(p.exists() for p in partial) and all(p.exists() for p in keep)
    assert calls[0][2:] == ["scripts/supplementary_train.py", "--model", "S_r2_C1_seed1", "--device", "cpu",
                            "--threads", "4", "--cpu_jobs", "8", "--gpu_jobs", "1"]
    assert calls[1][2:5] == ["scripts/supplementary_r2_sample.py", "--run", "S_r2_T_B2_t1"]


def test_the_check_lists_every_missing_input_of_round2(tmp_path, monkeypatch):
    in_tmp(monkeypatch, tmp_path)
    missing = [tmp_path / f"missing_{i}" for i in range(60)]
    monkeypatch.setattr(E, "required_paths", lambda: missing[:30])
    monkeypatch.setattr(E, "required_paths2", lambda s: missing[30:])
    monkeypatch.setattr(E, "issued_runs", lambda: [])
    s = sp.SETS["server2"]
    with pytest.raises(SystemExit, match="60 input files are missing"):
        E.check("cpu", s)
    listing = (s.output_dir / "logs" / "missing_inputs.txt").read_text().splitlines()
    assert listing == [str(p) for p in missing]


def test_round2_needs_round1s_records_models_and_predictions_and_the_frozen_b2(monkeypatch):
    paths = {str(p.relative_to(sp.study.PROJECT_ROOT)) for p in E.required_paths2(sp.SETS["server2"])}
    assert "models/study/B/B2.pt" in paths
    assert "data/study/processed/predictions/published_windfm/validation.parquet" in paths
    assert "data/study/processed/predictions/C1/validation.json" in paths
    assert "outputs/study/supplementary/server/model_S_srv_C1_seed2.json" in paths
    assert "models/study/supplementary/server/S_srv_C1_seed2.pt" in paths
    assert "data/study/processed/predictions/S_srv_A2_no_turbine_seed1/test_dense.parquet" in paths
    smoke = {str(p.relative_to(sp.study.PROJECT_ROOT)) for p in E.required_paths2(sp.SETS["smoke2"])}
    assert not any("S_smoke_" in p for p in smoke)


def test_the_round1_entry_point_is_unchanged_by_round2():
    assert E.STEPS == ["check", "train", "seed0", "score", "tables"]
    assert E.STEPS2 == ["check", "index", "train", "sample", "score", "tables"]
