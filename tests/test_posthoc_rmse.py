"""scripts/posthoc_rmse.py on a synthetic score file."""

import importlib.util
import json
from pathlib import Path

from src.data import study

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_rmse", ROOT / "scripts" / "posthoc_rmse.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

FARMS = ["kelmarsh", "farm_average"]


def score_file(names: dict) -> dict:
    entry = lambda v: {"skill": v, "ci95": [v - 1, v + 1], "verdict": "tie", "ci975": [v - 2, v + 2],  # noqa: E731
                       "verdict_975": "tie", "extra": 0}
    methods = sorted({n for pair in names.values() for n in pair})
    return {"farms": ["kelmarsh"], "n_windows": {"kelmarsh": 3},
            "errors_pct_rated": {"rmse": {h: {mm: {f: float(len(mm) + int(h)) for f in FARMS} for mm in methods}
                                          for h in m.HORIZONS}},
            "skill": {f"{x} vs {y}": {metric: {h: {f: entry(0.1 * int(h)) for f in FARMS} for h in m.HORIZONS}
                                      for metric in ("mae", "rmse", "prob")} for x, y in names.values()}}


def test_run_summary_copies_the_stored_values_under_the_chosen_names(tmp_path, monkeypatch):
    chosen = {f"{x} vs {y}": (m.CHOSEN.get(x, x), m.CHOSEN.get(y, y)) for x, y in m.PAIRS}
    (tmp_path / "scores_validation.json").write_text(json.dumps(score_file(chosen)))
    monkeypatch.setattr(study, "OUTPUT_DIR", tmp_path)
    out = m.run_summary("validation")
    assert out["file"] == "outputs/study/scores_validation.json"
    assert out["skills"]["B vs A"]["stored_as"] == "B2 vs A2"
    assert out["skills"]["A vs A_no_history"]["stored_as"] == "A2 vs A_no_history"
    s = out["skills"]["C vs A"]["rmse"]["168"]["farm_average"]
    assert s == {"skill": 16.8, "ci95": [15.8, 17.8], "verdict": "tie", "ci975": [14.8, 18.8], "verdict_975": "tie"}
    assert out["rmse"]["A2"]["24"]["kelmarsh"] == 26.0


def test_run_summary_of_a_test_run_reads_the_plain_names(tmp_path, monkeypatch):
    plain = {f"{x} vs {y}": (x, y) for x, y in m.PAIRS}
    (tmp_path / "scores_test.json").write_text(json.dumps(score_file(plain)))
    monkeypatch.setattr(study, "OUTPUT_DIR", tmp_path)
    out = m.run_summary("test")
    assert out["skills"]["A vs nwp_fitted"]["stored_as"] == "A vs nwp_fitted"
    assert set(out["skills"]["A vs nwp_fitted"]) == {"stored_as", "rmse", "mae"}
