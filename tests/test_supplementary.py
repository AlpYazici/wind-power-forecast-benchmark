"""The post hoc supplementary experiments (docs/supplementary.md): the seed
wrapper, S3's leakage guard, the turbine embedding of S2, and the prediction
files and records the supplementary scorer accepts (synthetic data only)."""

import importlib.util
import json
import pickle
import subprocess
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest
import torch

from src.study import predictions
from src.study import supplementary as sp
from src.study import transformer_c as tc
from tests.test_study_features import Synthetic, data, window  # noqa: F401  (fixture)

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


T = load("supplementary_train")
S = load("supplementary_score")
TINY = {"d_model": 16, "n_heads": 2, "encoder_layers": 1, "decoder_layers": 1, "ff_dim": 32, "dropout": 0.1,
        "patch_hours": 6, "batch_windows": 4, "epochs": 2, "learning_rate": 1e-3, "warmup_steps": 2,
        "weight_decay": 0.01, "grad_clip_norm": 1.0, "n_turbines": 5}
K_H, K_Q = 9, 10


def random_data(n=8, seed=0, turbines=5):
    rng = np.random.default_rng(seed)
    query = rng.normal(size=(n, 168, K_Q)).astype(np.float32)
    return (rng.normal(size=(n, 240, K_H)).astype(np.float32), sp.with_turbine(query, np.arange(n) % turbines),
            rng.normal(scale=0.2, size=(n, 168)).astype(np.float32))


# ---------------------------------------------------------------------------
# The seed wrapper
# ---------------------------------------------------------------------------

def test_swapped_sets_a_module_attribute_for_the_block_only():
    module = type("M", (), {"SEED": 0})
    with sp.swapped(module, "SEED", 2):
        assert module.SEED == 2
    assert module.SEED == 0
    with pytest.raises(RuntimeError), sp.swapped(module, "SEED", 1):
        raise RuntimeError
    assert module.SEED == 0


class Recorder:
    """Stands in for HistGradientBoostingRegressor: records its seed and rows."""

    def __init__(self, random_state, categorical_features, **kw):
        self.random_state, self.categorical_features = random_state, categorical_features

    def fit(self, x, y):
        self.x = x
        return self


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_a_seed_k_draws_the_rows_of_seed_k_and_passes_it_to_the_model(seed, tmp_path, monkeypatch):
    A = T.design_a
    n, rows = 50, 20
    x = np.arange(n * 3, dtype=np.float32).reshape(n, 3)
    monkeypatch.setattr(A, "inputs", lambda w, v: x)
    monkeypatch.setattr(A, "target", lambda w: np.zeros(n))
    monkeypatch.setattr(A, "HistGradientBoostingRegressor", Recorder)
    monkeypatch.setattr(A, "TRAIN_ROWS", rows)
    monkeypatch.setattr(sp, "MODEL_DIR", tmp_path)
    paths, fit, _ = T.train_a("S_A2_seed_test", {**T.MODELS[f"S_A2_seed{seed}"]}, pd.DataFrame({"farm": []}))
    models = pickle.loads(paths[0].read_bytes())
    drawn = np.sort(np.random.default_rng(seed).choice(n, rows, replace=False))
    assert len(models) == 19 and {m.random_state for m in models} == {seed}
    np.testing.assert_array_equal(models[0].x, x[drawn])
    assert paths[0].parent == tmp_path and A.SEED == 0 and "no_turbine" not in A.VARIANTS


def test_a_without_turbine_drops_only_the_turbine_input(data):
    w = window("validation", "2023-05-01 00:00")
    with sp.swapped(T.design_a, "VARIANTS", T.A_VARIANTS):
        full, without = T.design_a.inputs(w, "full"), T.design_a.inputs(w, "no_turbine")
    assert T.A_VARIANTS["full"][-1] == "turbine" and T.A_VARIANTS["no_turbine"] == T.A_VARIANTS["full"][:-1]
    np.testing.assert_array_equal(without, full[:, :-1])


@pytest.mark.parametrize("seed", [1, 2])
def test_b_seed_k_fine_tunes_and_samples_with_seed_k(seed, tmp_path, monkeypatch):
    B, seen = T.design_b, {}

    def fine_tune(data, config, device):
        seen["fine_tune"] = (B.SEED, config)
        return torch.nn.Linear(1, 1), {}

    def sample_quantiles(*args, seed):
        seen["sample"] = seed
        return np.zeros((1, 168, 19))

    monkeypatch.setattr(B, "training_data", lambda w, v, d: {})
    monkeypatch.setattr(B, "fine_tune", fine_tune)
    monkeypatch.setattr(sp, "MODEL_DIR", tmp_path)
    paths, _, extra = T.train_b("S_B2_seed_test", T.MODELS[f"S_B2_seed{seed}"], None, "cpu")
    assert seen["fine_tune"] == (seed, B.CONFIGS["B2"]) and B.SEED == 0 and paths[0].parent == tmp_path
    assert extra["sampling"]["seed"] == seed
    for name, value in (("load_model", lambda d, p: None), ("load_tokenizer", lambda d: None),
                        ("history", lambda w, v: np.zeros((1, 240, 6))), ("forecast", lambda *a: None),
                        ("sample_quantiles", sample_quantiles)):
        monkeypatch.setattr(B, name, value)
    T.predict_b(paths[0], pd.DataFrame({"farm": ["kelmarsh"], "origin": [pd.Timestamp("2024-06-01", tz="UTC")]}),
                "cpu", seed)
    assert seen["sample"] == seed


def test_c_seed_k_is_tc_fits_seed_k(monkeypatch, tmp_path):
    h, q, y = random_data(4)
    q = q[..., :-1]
    monkeypatch.setattr(T, "c_training_data", lambda w, turbine: ({"history": h, "query": q, "target": y}, {}))
    monkeypatch.setattr(T.design_c, "setting", lambda name: TINY)
    monkeypatch.setattr(sp, "MODEL_DIR", tmp_path)
    states = {}
    for seed in (0, 1):
        path = T.train_c(f"S_C1_seed{seed}", T.MODELS[f"S_C1_seed{seed}"], None)[0][0]
        states[seed] = torch.load(path, weights_only=True)["state_dict"]
        direct = tc.fit(h, q, y, TINY, seed, log=lambda *a: None)[0].state_dict()
        assert all(torch.equal(direct[k], states[seed][k]) for k in direct)
    assert not all(torch.equal(states[0][k], states[1][k]) for k in states[0])


def test_every_planned_model_and_its_windows():
    names = {f"S_{c}_seed{k}" for c in ("A2", "B2", "C1") for k in (0, 1, 2)}
    names |= {"S_A2_no_turbine", "S_C1_turbine", "S_A2_issued", "S_A2_mixed", "S_C1_issued", "S_C1_mixed"}
    assert set(T.MODELS) == names and all(n.startswith(sp.PREFIX) for n in names)
    assert T.MODELS["S_B2_seed1"]["splits"] == ["test", "confirmation"]
    assert T.MODELS["S_C1_seed2"]["splits"] == T.MODELS["S_A2_no_turbine"]["splits"] == list(T.ALL_SPLITS)
    assert all(T.MODELS[n]["splits"] == ["confirmation", "confirmation_dense"] for n in names if "issued" in n
               or "mixed" in n)
    scored = {m for run in S.RUNS.values() for m in run["methods"] if m.startswith(sp.PREFIX)}
    assert scored == names


# ---------------------------------------------------------------------------
# S3's leakage guard
# ---------------------------------------------------------------------------

def index_rows(rows):
    return pd.DataFrame([{"farm": "kelmarsh", "turbine": "KWF1", "split": s, "origin": pd.Timestamp(o, tz="UTC"),
                          "nwp_init": pd.Timestamp(i, tz="UTC") if i else pd.NaT} for s, o, i in rows])


INDEX = index_rows([("train", "2022-06-01", None), ("validation", "2023-06-01", None),
                    ("test", "2024-06-01 08:00", "2024-05-31 12:00"),
                    ("test_dense", "2024-06-01", "2024-05-31 12:00"), ("test_dense", "2024-12-25", "2024-12-24 12:00"),
                    ("test_dense", "2024-12-26", "2024-12-25 12:00"),
                    ("confirmation", "2025-02-01", "2025-01-31 12:00"),
                    ("confirmation_dense", "2025-02-01", "2025-01-31 12:00")])


@pytest.mark.parametrize("with_analysis", [False, True])
def test_s3_trains_on_2024_dense_windows_that_end_before_2025(with_analysis):
    windows, guard = sp.s3_training_windows(INDEX, with_analysis)
    expected = ["2024-06-01", "2024-12-25"] if not with_analysis else ["2022-06-01", "2024-06-01", "2024-12-25"]
    assert windows["origin"].dt.strftime("%Y-%m-%d").tolist() == expected
    assert guard["issued_windows_dropped"] == 1 and guard["last_target_hour"] == "2024-12-31 23:00:00+00:00"
    assert set(windows["split"]) <= {"train", "test_dense"}


@pytest.mark.parametrize("bad", [("confirmation", "2025-02-01", "2025-01-31 12:00"),
                                 ("test", "2024-06-01", "2024-05-31 12:00"), ("validation", "2023-06-01", None),
                                 ("test_dense", "2024-12-25 01:00", "2024-12-24 12:00"),
                                 ("test_dense", "2024-06-01", None)])
def test_s3_guard_stops_any_other_window(bad):
    ok = index_rows([("train", "2022-06-01", None), ("test_dense", "2024-06-01", "2024-05-31 12:00")])
    sp.check_s3_training(ok)
    with pytest.raises(ValueError):
        sp.check_s3_training(pd.concat([ok, index_rows([bad])], ignore_index=True))


def test_run_model_refuses_s3_windows_that_reach_2025(monkeypatch):
    monkeypatch.setattr(T.study, "read_windows", lambda: INDEX)
    monkeypatch.setattr(T, "training_windows", lambda t, i: (i[i["split"] == "test_dense"], {}))
    monkeypatch.setattr(sp, "record_path", lambda name, root=None: Path("/nonexistent/record.json"))
    with pytest.raises(ValueError, match="on or after"):
        T.run_model("S_A2_issued", "cpu")


def test_c_training_data_is_design_cs_for_analysis_windows_and_reads_2024_power_for_issued_ones(data):
    w = window("validation", "2023-05-01 00:00")
    mine, scaler = T.c_training_data(w, turbine=False)
    theirs, their_scaler = T.design_c.training_data(w, "full")
    assert scaler == their_scaler and all(np.array_equal(mine[k], theirs[k]) for k in theirs)
    issued = window("test_dense", "2024-06-02 00:00", "2024-06-01 12:00")
    got, _ = T.c_training_data(issued, turbine=True)
    query, baseline = T.design_c.query_inputs(issued, "full")
    power = data.table.set_index("time")["power"][issued["origin"][0]:issued["origin"][0] + 167 * sp.H].to_numpy()
    np.testing.assert_allclose(got["target"][0], power / 2.05 - baseline[0], rtol=1e-6)
    assert got["query"].shape == (1, 168, len(T.design_c.QUERY) + 1)
    assert (got["query"][0, :, -1] == sp.TURBINES.index("kelmarsh/KWF1")).all()


# ---------------------------------------------------------------------------
# S2's turbine embedding
# ---------------------------------------------------------------------------

def test_turbines_are_design_as_and_the_code_is_appended_unscaled():
    assert sp.TURBINES == T.design_a.TURBINES and len(sp.TURBINES) == 41
    q = np.ones((2, 168, 3), dtype=np.float32)
    out = sp.with_turbine(q, [7, 40])
    assert out.shape == (2, 168, 4) and (out[0, :, 3] == 7).all() and (out[1, :, 3] == 40).all()
    np.testing.assert_array_equal(out[..., :3], q)


def test_the_untrained_turbine_model_is_c_with_the_same_random_numbers():
    torch.manual_seed(0)
    plain = tc.build(K_H, K_Q, TINY)
    after_plain = torch.get_rng_state()
    torch.manual_seed(0)
    turbine = sp.build_c_turbine(K_H, K_Q + 1, TINY)
    assert torch.equal(torch.get_rng_state(), after_plain)
    state = turbine.state_dict()
    assert set(state) - set(plain.state_dict()) == {"turbine.weight"} and not state["turbine.weight"].any()
    assert all(torch.equal(v, state[k]) for k, v in plain.state_dict().items())
    assert tc.n_parameters(turbine) == tc.n_parameters(plain) + 5 * 16
    for m in (plain, turbine):
        torch.manual_seed(1)
        torch.nn.init.normal_(m.head.weight)
        m.eval()
    h, q, _ = random_data(3)
    np.testing.assert_array_equal(plain(torch.from_numpy(h), torch.from_numpy(q[..., :-1])).detach(),
                                  turbine(torch.from_numpy(h), torch.from_numpy(q)).detach())


@torch.no_grad()
def test_the_embedding_is_added_to_history_and_queries_and_depends_only_on_the_turbine():
    torch.manual_seed(0)
    m = sp.build_c_turbine(K_H, K_Q + 1, TINY).eval()
    torch.nn.init.normal_(m.head.weight)
    torch.nn.init.normal_(m.turbine.weight)
    seen = {}
    m.encoder.register_forward_pre_hook(lambda mod, args: seen.__setitem__("history", args[0]))
    m.decoder.register_forward_pre_hook(lambda mod, args: seen.__setitem__("query", args[0]))
    h, q, _ = random_data(2)
    q[:, :, -1] = 3
    out3 = m(torch.from_numpy(h), torch.from_numpy(q))
    patches = torch.from_numpy(h).reshape(2, 40, -1)
    emb = m.turbine.weight[3]
    torch.testing.assert_close(seen["history"], m.history_in(patches) + m.history_pos + emb)
    torch.testing.assert_close(seen["query"], m.query_in(torch.from_numpy(q[..., :-1])) + m.query_pos + emb)
    q[:, :, -1] = 4
    assert not torch.allclose(out3, m(torch.from_numpy(h), torch.from_numpy(q)))


def test_tc_fit_trains_the_turbine_model_through_the_swapped_builder():
    h, q, y = random_data(8, turbines=3)
    with sp.swapped(tc, "build", sp.build_c_turbine):
        model, fit, _ = tc.fit(h, q, y, TINY, 0, log=lambda *a: None)
    assert isinstance(model, sp.TransformerCTurbine) and tc.build is not sp.build_c_turbine
    trained = model.turbine.weight.detach()
    assert trained[:3].abs().sum(axis=1).gt(0).all() and not trained[3:].any()  # turbines 3, 4 not in the data


def test_a_saved_turbine_model_predicts_as_trained(tmp_path, monkeypatch):
    h, q, y = random_data(4)
    with sp.swapped(tc, "build", sp.build_c_turbine):
        model, _, _ = tc.fit(h, q, y, TINY, 0, log=lambda *a: None)
    monkeypatch.setattr(T.design_c, "MODEL_DIR", tmp_path)
    path = T.design_c.save(model.state_dict(), {}, "S_C1_turbine", TINY, "turbine")
    loaded, _, variant = T.load_c(path)
    assert variant == "turbine"
    np.testing.assert_array_equal(tc.predict_residuals(loaded, h, q), tc.predict_residuals(model, h, q))


# ---------------------------------------------------------------------------
# Prediction files and records
# ---------------------------------------------------------------------------

WINDOWS = pd.DataFrame({"farm": ["kelmarsh"], "turbine": ["KWF1"], "origin": [pd.Timestamp("2024-06-01", tz="UTC")]})
VALUES = np.sort(np.random.default_rng(0).uniform(0, 2, (1, 168, 19)), axis=2)


def test_supplementary_predictions_are_stored_once_under_s_names_and_the_study_refuses_them(tmp_path):
    with pytest.raises(ValueError, match="begin with"):
        sp.write_predictions("A2_seed1", "test", WINDOWS, VALUES, {}, root=tmp_path)
    sp.write_predictions("S_x", "test", WINDOWS, VALUES, {"design": "A", "model_files_md5": {}}, root=tmp_path)
    w, values, meta = predictions.read("S_x", "test", root=tmp_path)
    np.testing.assert_array_equal(values, VALUES)
    assert meta["design"] == sp.DESIGN and w.equals(WINDOWS)
    with pytest.raises(FileExistsError):
        sp.write_predictions("S_x", "test", WINDOWS, VALUES, {}, root=tmp_path)
    with pytest.raises(PermissionError):  # what the study's scorer calls for a design on 2024 windows
        predictions.require_frozen(meta["design"], {"models/study/supplementary/x.pkl": "0"})


def git(repo, *args):
    subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args], cwd=repo, check=True,
                   capture_output=True)


@pytest.fixture
def recorded(tmp_path):
    """A repository with a model file, its stored predictions and a record of both."""
    repo, store = tmp_path / "repo", tmp_path / "store"
    (repo / "models").mkdir(parents=True)
    git(repo, "init", "-q")
    model = repo / "models" / "m.pkl"
    model.write_bytes(b"model")
    md5 = {"models/m.pkl": sp.study.md5(model)}
    out = sp.write_predictions("S_x", "test", WINDOWS, VALUES, {"model_files_md5": md5}, root=store)
    record = sp.record_path("S_x", repo)
    record.parent.mkdir(parents=True)
    record.write_text(json.dumps({"model_files_md5": md5, "predictions": {"test": {"md5": sp.study.md5(out)}}}))
    return repo, store, record, md5


def test_check_record_accepts_a_committed_record_of_the_same_files(recorded):
    repo, store, record, md5 = recorded
    with pytest.raises(PermissionError, match="no committed record"):
        sp.check_record("S_x", "test", {"model_files_md5": md5}, repo, store)
    git(repo, "add", str(record))
    git(repo, "commit", "-q", "-m", "record")
    assert sp.check_record("S_x", "test", {"model_files_md5": md5}, repo, store)["model_files_md5"] == md5
    with pytest.raises(PermissionError, match="other model files"):
        sp.check_record("S_x", "test", {"model_files_md5": {"models/m.pkl": "0"}}, repo, store)
    with pytest.raises(PermissionError, match="not those of its record"):
        sp.check_record("S_x", "confirmation", {"model_files_md5": md5}, repo, store)


@pytest.mark.parametrize("change", ["record", "predictions", "model"])
def test_check_record_refuses_a_changed_record_prediction_or_model(recorded, change):
    repo, store, record, md5 = recorded
    git(repo, "add", str(record))
    git(repo, "commit", "-q", "-m", "record")
    if change == "record":
        record.write_text(record.read_text() + " ")
    elif change == "predictions":
        frame = pd.read_parquet(predictions.path("S_x", "test", store))
        frame.loc[0, "q50"] += 0.1
        frame.to_parquet(predictions.path("S_x", "test", store), index=False)
    else:
        (repo / "models" / "m.pkl").write_bytes(b"other")
    with pytest.raises(PermissionError):
        sp.check_record("S_x", "test", {"model_files_md5": md5}, repo, store)


def test_the_supplementary_scorer_reads_frozen_methods_through_the_studys_guard(monkeypatch):
    calls = []
    assert S.STUDY_READ is S.sc.read  # the study's reader, freeze guard included
    monkeypatch.setattr(S, "STUDY_READ", lambda m, s: calls.append(("study", m, s)) or "frozen")
    monkeypatch.setattr(S.predictions, "read", lambda m, s: (None, None, {"design": sp.DESIGN}))
    monkeypatch.setattr(S.sp, "check_record", lambda m, s, meta: calls.append(("record", m, s)))
    assert S.read("A", "test") == "frozen"
    with sp.swapped(S.sc, "read", S.read):  # as score_run calls the study's score()
        assert S.read("A", "test") == "frozen"
        S.read("S_A2_seed1", "test")
    assert calls == [("study", "A", "test"), ("study", "A", "test"), ("record", "S_A2_seed1", "test")]


def test_seed_summary_spread_and_overlap():
    def errors(values):
        return {k: {h: {m: {"farm_average": v} for m, v in values.items()} for h in ("24", "168")}
                for k in ("mae", "prob")}

    body = {"errors_pct_rated": errors({"A": 9.0, "S_A2_seed1": 9.2, "S_A2_seed2": 8.9, "S_A2_seed0": 9.0,
                                        "C": 10.4, "S_C1_seed1": 9.1, "S_C1_seed2": 10.0, "S_C1_seed0": 10.4})}
    out = S.seeds_summary(body, ["A", "C"])
    a = out["designs"]["A"]["mae_24"]
    assert a["spread"] == pytest.approx(0.3) and (a["min"], a["max"]) == (8.9, 9.2)
    assert out["overlap"]["A vs C"]["mae_24"] == {"overlap": True, "gap_between_ranges": 0.0}
    body["errors_pct_rated"]["mae"]["24"]["S_C1_seed1"]["farm_average"] = 9.5
    assert S.seeds_summary(body, ["A", "C"])["overlap"]["A vs C"]["mae_24"]["gap_between_ranges"] == pytest.approx(0.3)
