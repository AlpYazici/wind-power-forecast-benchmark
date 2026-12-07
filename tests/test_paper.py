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
    """A generated file in git that differs from what the scripts write now is stale."""
    expected = {**make_numbers.build(), **make_figures.build()}
    stale = [name for name, text in expected.items()
             if not (GENERATED / name).exists() or (GENERATED / name).read_text() != text]
    assert stale == [], f"run python paper/make_numbers.py and paper/make_figures.py: {stale}"
    assert sorted(p.name for p in GENERATED.iterdir()) == sorted(expected)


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
