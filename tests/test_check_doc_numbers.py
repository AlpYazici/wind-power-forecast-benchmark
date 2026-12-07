"""Tests for scripts/check_doc_numbers.py (numbers in the docs traced to the stored results)."""

import importlib.util
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_doc_numbers", ROOT / "scripts" / "check_doc_numbers.py")
cdn = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cdn)


def test_every_number_in_the_checked_parts_is_traced():
    assert cdn.check() == []


def _check_with(passage: str, replacement: str) -> list[str]:
    """check() on copies of the two files, with *passage* of docs/benchmark.md replaced."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "docs").mkdir()
        for file in cdn.FILES:
            shutil.copy(ROOT / file, root / file)
        doc = root / "docs" / "benchmark.md"
        text = doc.read_text()
        assert text.count(passage) == 1
        doc.write_text(text.replace(passage, replacement))
        return cdn.check(root)


def test_a_changed_number_in_a_sentence_is_reported():
    problems = _check_with("0.288 MW (14.0%) at Penmanshiel", "0.289 MW (14.0%) at Penmanshiel")
    assert any("claim not found" in p for p in problems)
    assert any("0.289 not traced" in p for p in problems)


def test_a_changed_number_in_a_table_is_reported():
    problems = _check_with("| Penmanshiel | blend | 0.557 (27.2%)", "| Penmanshiel | blend | 0.557 (27.3%)")
    assert [p.split(": ", 1)[1] for p in problems] == [
        f"{n} not traced: | Penmanshiel | blend | 0.557 (27.3%) | 0.643 (31.4%) | 0.656 (32.0%) | 0.633 (30.9%) |"
        for n in ("0.557", "27.3%", "0.643", "31.4%", "0.656", "32.0%", "0.633", "30.9%")]


def test_a_new_number_without_a_source_is_reported():
    problems = _check_with("### Caveats for the new farms\n", "### Caveats for the new farms\n\nAbout 12 more.\n")
    assert len(problems) == 1 and "12 not traced: About 12 more." in problems[0]


def test_a_supplementary_record_that_contradicts_a_sentence_is_reported(monkeypatch):
    """A seed pairing that met the success criterion no longer matches 'None of the 9 pairings'."""
    real = cdn.stt.load

    def load(name):
        record = real(name)
        if name == "supplementary/server/scores_confirmation_dense.json":
            record["seed_verdicts"]["C"]["A"]["n_pairings_met"] = 1
        return record

    monkeypatch.setattr(cdn.stt, "load", load)
    problems = [p for p in cdn.check() if "claim not found: NOT none of the 9 pairings" in p]
    assert sorted(p.split(":")[0] for p in problems) == ["README.md", "docs/study.md"]
