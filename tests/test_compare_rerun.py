"""Tests for scripts/compare_rerun.py (a rerun's records against the committed ones)."""

import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("compare_rerun", ROOT / "scripts" / "compare_rerun.py")
cr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cr)

RAW = "data/kelmarsh/raw/Kelmarsh_SCADA_2024.zip"
WINDOWS = "data/study/processed/windows.parquet"
WEATHER = "data/open_meteo/raw/ifs_run_kelmarsh_2024031400.json"
MODEL = "models/study/A/A2.pkl"
PRED_A = "data/study/processed/predictions/A/test.parquet"
PRED_BASE = "data/study/processed/predictions/persistence/test.parquet"

STEP = {"command": "python scripts/study_design_a.py", "git_commit": "abc", "git_dirty": False,
        "inputs_md5": {RAW: "r1", WINDOWS: "w2", WEATHER: "t1"},
        "outputs_md5": {MODEL: "m1"}}
SCORES = {"command": "python scripts/study_score_once.py", "git_commit": "abc", "git_dirty": False,
          "inputs_md5": {PRED_A: "pa", PRED_BASE: "pb"}, "outputs_md5": {}, "n_windows": 253,
          "methods": {"A": {"design": "A", "file": PRED_A, "md5": "pa"}},
          "errors_pct_rated": {"mae": {"24": {"A": {"kelmarsh": 7.2, "farm_average": 8.9},
                                              "persistence": {"kelmarsh": 16.8, "farm_average": 18.4}}}},
          "skill": {"A vs persistence": {"mae": {"24": {"kelmarsh": {"skill": 0.57, "verdict": "beats"}}}}},
          "success_criterion": {"B": {"met": False}}}


def _write(folder: Path, step: dict, scores: dict, frozen_windows: str = "w1") -> Path:
    folder.mkdir()
    (folder / "design_a.json").write_text(json.dumps(step))
    (folder / "scores_test.json").write_text(json.dumps(scores))
    (folder / "frozen").mkdir()
    (folder / "frozen" / "A.json").write_text(json.dumps({"training_inputs_md5": {WINDOWS: frozen_windows}}))
    return folder


def _compare(tmp_path, step=STEP, scores=SCORES):
    committed = _write(tmp_path / "committed", STEP, SCORES)
    rerun = _write(tmp_path / "rerun", step, scores, frozen_windows="w2")
    return cr.compare(committed, rerun)


def test_identical_records_pass(tmp_path):
    lines, failed = _compare(tmp_path)
    assert not failed
    assert "Files whose MD5 must match: 3 in both records, 0 in one only, 0 different" in lines
    assert "  scores_test.json: no error changed" in lines


def test_a_file_given_two_md5s_matches_either(tmp_path):
    """The committed records give the window index two MD5s; the rerun's gives one of them."""
    lines, failed = _compare(tmp_path)
    assert not failed and not any(WINDOWS in line for line in lines)


def test_a_different_must_match_file_fails(tmp_path):
    step = copy.deepcopy(STEP)
    step["inputs_md5"][RAW] = "r2"
    lines, failed = _compare(tmp_path, step=step)
    assert failed
    assert f"  different: {RAW} (committed r1; rerun r2)" in lines


def test_weather_answers_and_model_files_are_not_compared(tmp_path):
    step = copy.deepcopy(STEP)
    step["inputs_md5"][WEATHER] = "t2"
    step["outputs_md5"][MODEL] = "m2"
    lines, failed = _compare(tmp_path, step=step)
    assert not failed and not any("different" in line and (WEATHER in line or MODEL in line) for line in lines)


def test_a_different_prediction_of_a_trained_model_is_listed_but_does_not_fail(tmp_path):
    scores = copy.deepcopy(SCORES)
    scores["inputs_md5"][PRED_A] = "pa2"
    scores["methods"]["A"]["md5"] = "pa2"
    scores["errors_pct_rated"]["mae"]["24"]["A"]["farm_average"] = 8.95
    lines, failed = _compare(tmp_path, scores=scores)
    assert not failed
    assert f"  different: {PRED_A} (committed pa; rerun pa2)" in lines
    assert any(line.startswith("  scores_test.json: largest change of an error") and "A 0.050" in line
               for line in lines)


def test_a_changed_verdict_fails(tmp_path):
    scores = copy.deepcopy(SCORES)
    scores["skill"]["A vs persistence"]["mae"]["24"]["kelmarsh"]["verdict"] = "tie"
    scores["success_criterion"]["B"]["met"] = True
    lines, failed = _compare(tmp_path, scores=scores)
    assert failed
    assert "    outcome changed: skill/A vs persistence/mae/24/kelmarsh/verdict: beats -> tie" in lines
    assert "    outcome changed: success_criterion/B/met: False -> True" in lines


def test_the_committed_records_match_themselves():
    lines, failed = cr.compare(ROOT / "outputs" / "study", ROOT / "outputs" / "study")
    assert not failed and lines[-1] == "Every file whose MD5 must match matches, and no outcome changed."
