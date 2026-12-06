"""scripts/study_score_once.py: the plan of the one scoring and the protocol's rules, on synthetic results."""

import importlib.util
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("study_score_once", ROOT / "scripts" / "study_score_once.py")
so = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(so)


def test_every_pair_compares_methods_of_its_run():
    for name, run in so.RUNS.items():
        for x, y in run["pairs"]:
            assert x in run["methods"] and y in run["methods"], (name, x, y)


def test_every_required_method_and_split_is_scored_raw_and_recalibrated():
    for m, splits in so.REQUIRED.items():
        for s in splits:
            for recal in (False, True):
                assert any(m in r["methods"] and r["split"] == s and r["recalibrate"] == recal
                           for r in so.RUNS.values()), (m, s, recal)


def test_the_primary_run_holds_the_success_criterion_and_the_app_runs_start_at_the_protocol_origin():
    test = so.RUNS["test"]
    assert test["split"] == "test" and not test["recalibrate"] and test["first_origin"] is None
    assert ["B", "A"] in test["pairs"] and ["C", "A"] in test["pairs"]
    for name in ("app_test", "app_test_dense", "app_test_recalibrated", "app_test_dense_recalibrated"):
        assert so.RUNS[name]["first_origin"] == "2024-03-24T12:00"
    assert len(so.RUNS) == 12


def cell(skill, lo, hi, lo975=None, hi975=None):
    v = so.sc.pe.ev.verdict
    lo975, hi975 = lo if lo975 is None else lo975, hi if hi975 is None else hi975
    return {"farm_average": {"skill": skill, "ci95": [lo, hi], "verdict": v(lo, hi), "ci975": [lo975, hi975],
                             "verdict_975": v(lo975, hi975)}}


def result(pairs: dict) -> dict:
    """A score() result whose skill is cell(*pairs[name]) at every horizon of both metrics, unless overridden."""
    out = {"skill": {}}
    for name, spec in pairs.items():
        base, overrides = spec if isinstance(spec, tuple) and isinstance(spec[1], dict) else (spec, {})
        out["skill"][name] = {m: {h: cell(*overrides.get((m, h), base)) for h in ("24", "48", "72", "168")}
                              for m in ("mae", "prob")}
    return out


def test_success_criterion_needs_all_three_conditions():
    ok = (0.05, 0.02, 0.08, 0.01, 0.09)
    assert so.success_criterion(result({"B vs A": ok}), "B")["beats_gradient_boosting"]
    # the 95% interval is above 0 but the 97.5% one is not: condition 1 fails
    first = so.success_criterion(result({"B vs A": (0.05, 0.01, 0.09, -0.01, 0.10)}), "B")
    assert not first["beats_gradient_boosting"]
    assert not first["conditions"]["1_mae_24h_ci975_above_0"]["met"]
    # losing at 168 h on MAE, or on the probabilistic score at 48 h, fails it too
    for key in (("mae", "168"), ("prob", "48")):
        r = so.success_criterion(result({"B vs A": (ok, {key: (-0.05, -0.08, -0.02)})}), "B")
        assert not r["beats_gradient_boosting"]
    # a tie at the longer horizons does not
    tied = so.success_criterion(result({"B vs A": (ok, {("mae", "168"): (-0.01, -0.05, 0.03)})}), "B")
    assert tied["beats_gradient_boosting"]


def test_question_rule_starts_from_the_fitted_curve():
    tie, win, loss = (0.0, -0.05, 0.05), (0.1, 0.05, 0.15, 0.04, 0.16), (-0.1, -0.15, -0.05)
    r = result({"A vs nwp_fitted": win, "B vs A": loss, "C vs A": win, "B vs C": win})
    crit = {x: so.success_criterion(r, x) for x in ("B", "C")}
    rule = so.question_rule(r, crit)
    assert [s["beats"] for s in rule["steps"]] == [True, True, True]
    assert rule["chosen"] == "B" and rule["replaced"] == "C"
    r = result({"A vs nwp_fitted": tie, "C vs nwp_fitted": tie, "B vs nwp_fitted": loss, "B vs A": loss,
                "C vs A": loss})
    rule = so.question_rule(r, {x: so.success_criterion(r, x) for x in ("B", "C")})
    assert rule["chosen"] == "nwp_fitted" and rule["replaced"] is None
    assert so.confirmation_rule(r, rule)["held"] is None


def test_confirmation_rule_reports_a_loss_against_the_replaced_method():
    rule = {"chosen": "A", "replaced": "nwp_fitted"}
    assert so.confirmation_rule(result({"A vs nwp_fitted": (-0.1, -0.2, -0.01)}), rule)["held"] is False
    assert so.confirmation_rule(result({"A vs nwp_fitted": (0.0, -0.1, 0.1)}), rule)["held"] is True


def test_app_rule_keeps_the_library_curve_unless_a_variant_beats_it():
    win, tie = (0.1, 0.05, 0.15), (0.0, -0.05, 0.05)
    r = result({"A_app vs nwp_library": win, "C_app vs nwp_library": win, "B_app vs nwp_library": tie,
                "C_app vs A_app": tie, "B_app vs A_app": tie, "B_app vs C_app": tie})
    rule = so.app_rule(r)
    assert rule["qualifying"] == ["A_app", "C_app"] and rule["chosen"] == "A_app"
    r = result({p: tie for p in ("A_app vs nwp_library", "C_app vs nwp_library", "B_app vs nwp_library",
                                 "C_app vs A_app", "B_app vs A_app", "B_app vs C_app")})
    assert so.app_rule(r)["chosen"] == "nwp_library"


def test_scoring_refuses_to_run_twice(tmp_path):
    (tmp_path / "scores_test.json").write_text("{}")
    with mock.patch.object(so, "out_path", lambda name: tmp_path / f"scores_{name}.json"):
        with pytest.raises(FileExistsError, match="scored once"):
            so.score_all()
