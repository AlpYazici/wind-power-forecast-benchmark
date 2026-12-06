"""Tests for paper/: the generated numbers, tables and figure data match the result records."""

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
