"""Tests for paper/: the generated numbers, tables and figure data match the result records."""

import copy
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper"))
import make_figures  # noqa: E402
import make_numbers  # noqa: E402

GENERATED = ROOT / "paper" / "generated"


def _text_without_comments_and_numbers() -> str:
    text = re.sub(r"(?<!\\)%.*", "", make_numbers.TEX.read_text())
    return re.sub(r"\\R\{[^}]*\}", "", text)


def test_generated_files_are_current():
    """A generated file in git that differs from what the scripts write now is stale. The example week
    is read from the stored forecasts under data/; without them its files are only required to exist."""
    expected = {**make_numbers.build(), **make_figures.build()}
    week = make_figures.week()
    if week is not None:
        expected.update(week)
    stale = [name for name, text in expected.items()
             if not (GENERATED / name).exists() or (GENERATED / name).read_text() != text]
    assert stale == [], f"run python paper/make_numbers.py and paper/make_figures.py: {stale}"
    assert sorted(p.name for p in GENERATED.iterdir()) == sorted({*expected, *make_figures.WEEK_FILES})


def test_every_number_of_the_text_has_a_macro():
    keys = make_numbers.keys_used(make_numbers.TEX.read_text())
    defined = re.findall(r"\\newcommand\\csname R@(.*?)\\endcsname", (GENERATED / "numbers.tex").read_text())
    assert keys and keys == defined


def test_no_result_is_typed_by_hand():
    """Errors (one decimal and a per cent sign) and skills (three decimals) only come from \\R.

    The one setting of that form is the 97.5% interval of the success criterion.
    """
    text = _text_without_comments_and_numbers().replace("97.5\\%", "")
    typed = re.findall(r"\d+\.\d\s*\\%|\d\.\d{3}", text)
    assert typed == []


def test_an_unknown_key_is_refused():
    with pytest.raises(KeyError):
        make_numbers.resolve("t.mae24.nonexistent.avg", {})


def test_a_two_decimal_key_gives_the_skill_and_interval_with_two_decimals():
    s = make_numbers.skill("t", "mae", "24", "B", "A", "avg")
    assert make_numbers.resolve("t.mae24.B-A.avg@2", {}) == f"${s['skill']:+.2f}$"
    low, high = s["ci975"]
    assert make_numbers.resolve("t.mae24.B-A.avg:ci975@2", {}) == f"${low:+.2f}$ to ${high:+.2f}$"


def test_the_supplementary_keys_come_from_the_server_records():
    keys = make_numbers.supplementary()
    groups = make_numbers.supp_run("t")["seeds"]["groups"]
    assert keys["s.models"] == make_numbers.count(len(make_numbers.supp_models())) == "12"
    assert keys["s.pairs"] == "9"
    for group, short in (("A", "A"), ("A_nt", "Ant"), ("B", "B"), ("C", "C")):
        assert keys[f"s.t.spread.{short}"] == f"{groups[group]['mae_24']['spread']:.2f}"


def _patched_run(monkeypatch, key, change):
    """Make supp_run return, for *key*, a copy of the record changed by *change*."""
    real = make_numbers.supp_run

    def patched(k):
        record = real(k)
        if k == key:
            record = copy.deepcopy(record)
            change(record)
        return record

    monkeypatch.setattr(make_numbers, "supp_run", patched)


def test_a_seed_pairing_that_met_the_criterion_contradicts_the_text(monkeypatch):
    _patched_run(monkeypatch, "cd", lambda r: r["seed_verdicts"]["C"]["A"].update(n_pairings_met=1))
    with pytest.raises(ValueError, match="no seed pairing"):
        make_numbers.supplementary()


def test_a_frozen_b_below_a_server_seed_in_2025_contradicts_the_text(monkeypatch):
    def lower(r):
        b = r["seeds"]["groups"]["B"]["mae_24"]
        b["frozen"] = b["min"] - 0.01
    _patched_run(monkeypatch, "c", lower)
    with pytest.raises(ValueError, match="frozen B"):
        make_numbers.supplementary()


def test_the_seed_table_has_every_design_with_its_frozen_value_and_three_seeds():
    table = make_numbers.table_seeds()
    for group, name in make_numbers.SEED_GROUPS.items():
        rows = [line for line in table.splitlines() if line.startswith(f"{name} & ")]
        assert len(rows) == 2  # hours 1-24 and 1-168
        for row, metric in zip(rows, ("mae_24", "mae_168")):
            cells = row.removesuffix(" \\\\").split(" & ")[1:]
            for key, start in (("t", 0), ("c", 5)):
                v = make_numbers.seed_values(key, group, metric)
                frozen = "--" if v["frozen"] is None else f"{v['frozen']:.2f}"
                expected = [frozen, *(f"{v[f'seed{k}']:.2f}" for k in make_numbers.SEEDS), f"{v['spread']:.2f}"]
                assert cells[start:start + 5] == expected


def test_a_skill_in_words_and_an_interval_end_come_from_the_record():
    s = make_numbers.skill("t", "mae", "24", "B", "A", "avg")
    assert make_numbers.resolve("t.mae24.B-A.avg:pct", {}) == f"{100 * abs(s['skill']):.0f}\\%"
    assert make_numbers.resolve("t.mae24.B-A.avg:lo", {}) == f"${s['ci95'][0]:+.3f}$"


def test_a_method_that_gives_one_value_is_printed_once():
    """Persistence's probabilistic score equals its MAE; A's does not."""
    rows = {line.split(" & ")[0]: line for line in make_numbers.table_errors("td", ["farm_average"]).splitlines()
            if " & " in line}
    assert " / " not in rows["persistence"]
    assert " / " in rows[make_numbers.NAMES["A"]]


def test_the_tables_name_the_methods_in_words():
    primary = make_numbers.table_primary()
    for m in ("A", "B", "C", "nwp_fitted", "nwp_library"):
        assert make_numbers.NAMES[m] in primary
    timeline = make_numbers.table_timeline()
    assert "Amendment" not in timeline and "Part 1" not in timeline and "Change 1" in timeline


def test_the_post_hoc_checks_give_every_key_the_text_reads():
    keys = make_numbers.posthoc_checks()
    for key in ("sh.share.gap.zero", "sh.share.growth.primary", "ld.t.Afit.567:ci", "fl.td.farm.mae24.A",
                "tok.mae24.avg", "ws.share.t.168", "is.ovl.no"):
        assert key in keys
    assert keys["tok.mae24.avg"] == "2.05\\%" and keys["tok.rmse24.avg"] == "3.56\\%"
    assert keys["sh.share.growth.primary"] == "63\\%" and keys["sh.share.growth.zero"] == "83\\%"


def test_a_start_hour_record_against_the_text_is_refused(monkeypatch):
    real = make_numbers.posthoc_record

    def patched(name):
        record = real(name)
        if name == "start_hour.json":
            record = copy.deepcopy(record)
            record["validation_skill_by_farm"]["skill_C1_vs_A2_mae24"]["kelmarsh"]["verdict"] = "loses"
        return record

    monkeypatch.setattr(make_numbers, "posthoc_record", patched)
    with pytest.raises(ValueError, match="tied with A on validation"):
        make_numbers.posthoc_checks()


def test_the_second_round_keys_come_from_its_records():
    keys = make_numbers.supplementary2()
    assert keys["r2.commit"] == "f194c31" and keys["r2.trained"] == "21" and keys["r2.sampled"] == "6"
    c = make_numbers.r2_errors("t", "random", "C")
    assert keys["r2.t.C.mae"] == make_numbers.span(make_numbers.pct(min(c)), make_numbers.pct(max(c)))
    cut = make_numbers.r2_gap("t", "fixed") - make_numbers.r2_gap("t", "random")
    assert keys["r2.gapcut.t"] == f"{cut:.2f}"


def _patched_r2_run(monkeypatch, kind, key, change):
    """Make r2_run return, for (*kind*, *key*), a copy of the score file changed by *change*."""
    real = make_numbers.r2_run

    def patched(k, s):
        record = real(k, s)
        if (k, s) == (kind, key):
            record = copy.deepcopy(record)
            change(record)
        return record

    monkeypatch.setattr(make_numbers, "r2_run", patched)


def test_a_second_round_pairing_that_met_the_criterion_contradicts_the_text(monkeypatch):
    _patched_r2_run(monkeypatch, "H", "cd",
                    lambda r: r["pairings"]["random_hours"]["C_t"]["A"].update(n_met=1))
    with pytest.raises(ValueError, match="no pairing met"):
        make_numbers.supplementary2()


def test_a_random_hour_transformer_that_follows_the_hour_contradicts_the_text(monkeypatch):
    real = make_numbers.r2_shortcut

    def patched(group, hours):
        models = real(group, hours)
        if (group, hours) == ("C", "random"):
            models = copy.deepcopy(models)
            models[0]["correlations"]["test"]["owner_of_start_hour"] = 0.99
        return models

    monkeypatch.setattr(make_numbers, "r2_shortcut", patched)
    with pytest.raises(ValueError, match="not the hour's owner"):
        make_numbers.supplementary2()


def test_issued_training_better_on_day_one_contradicts_the_text(monkeypatch):
    def better(r):
        r["by_lead_day"]["S_r2_A2_issued"]["hill_of_towie"]["1"]["mae"] = 0.0
    _patched_r2_run(monkeypatch, "F", "cd", better)
    with pytest.raises(ValueError, match="worse on days 1 to 4"):
        make_numbers.supplementary2()


def test_the_sampling_gain_against_the_scored_forecasts_comes_from_the_errors():
    keys = make_numbers.supplementary2()
    e = make_numbers.r2_run("T_pub", "c")["errors_pct_rated"]["mae"]["24"]
    drop = 1 - e["S_r2_T_pub_mae"]["farm_average"] / e["published_windfm"]["farm_average"]
    assert keys["r2.T.maxgain.stored"] == make_numbers.pct(100 * drop) == "4.3\\%"
    assert keys["r2.T.maxgain"] == "3.5\\%" and keys["r2.T.maxgain.both"] == keys["r2.T.maxgain.stored"]


def test_a_fine_tuned_windfm_tie_at_97_5_contradicts_the_text(monkeypatch):
    _patched_r2_run(monkeypatch, "T_B2", "t",
                    lambda r: r["skill"]["S_r2_T_B2_mae vs A"]["mae"]["24"]["farm_average"].update(verdict_975="tie"))
    with pytest.raises(ValueError, match="lost to A on the MAE in every setting"):
        make_numbers.supplementary2()


def test_a_recheck_that_found_a_difference_contradicts_the_text(monkeypatch):
    real = make_numbers.study

    def patched(name):
        record = real(name)
        if name == "supplementary/server2_recheck.json":
            record = copy.deepcopy(record)
            record["copy_sha256"]["equal"] -= 1
        return record

    monkeypatch.setattr(make_numbers, "study", patched)
    with pytest.raises(ValueError, match="every copied file matched"):
        make_numbers.supplementary2()


def test_the_second_round_seed_table_gives_each_seed_range():
    table = make_numbers.table_r2_seeds()
    rows = [line.removesuffix(" \\\\").split(" & ") for line in table.splitlines() if line.startswith("C with turbine & ")]
    assert len(rows) == 1  # random hours only
    for cell, key in zip(rows[0][1:], make_numbers.R2_RUNS):
        e = make_numbers.r2_errors(key, "random", "C_t")
        assert cell == f"{min(e):.2f}--{max(e):.2f}"


def test_the_example_week_has_168_hours_where_the_data_are_present():
    week = make_figures.week()
    if week is None:
        pytest.skip("the stored forecasts and hourly tables are not present")
    rows = [line for line in week["fig_week.dat"].splitlines()[2:] if line]
    assert [int(r.split()[0]) for r in rows] == list(range(1, 169))
