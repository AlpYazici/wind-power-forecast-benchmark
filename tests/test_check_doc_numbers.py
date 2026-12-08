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


def _check_with(passage: str, replacement: str, file: str = "docs/benchmark.md") -> list[str]:
    """check() on copies of the checked files, with *passage* of *file* replaced."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "docs").mkdir()
        for name in [*cdn.FILES, cdn.SUPPLEMENTARY]:
            shutil.copy(ROOT / name, root / name)
        doc = root / file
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
    """A seed pairing that met the success criterion no longer matches 'no pairing met the success criterion'."""
    real = cdn.stt.load

    def load(name):
        record = real(name)
        if name == "supplementary/server/scores_confirmation_dense.json":
            record["seed_verdicts"]["C"]["A"]["n_pairings_met"] = 1
        return record

    monkeypatch.setattr(cdn.stt, "load", load)
    problems = [p for p in cdn.check() if "claim not found: 9 pairings per transformer" in p
                and "NOT no pairing met" in p]
    assert sorted(p.split(":")[0] for p in problems) == ["README.md", "docs/study.md"]


def test_a_changed_number_in_the_readme_summary_is_reported():
    problems = _check_with("against 10.4% for a small", "against 10.5% for a small", "README.md")
    assert any(p.startswith("README.md: claim not found: against 10.4% for a small") for p in problems)
    assert any("10.5% not traced" in p for p in problems)


def test_a_changed_number_in_the_supplementary_tables_is_reported():
    row = "| primary test (253) | MAE 24 h | A | 8.90 | 8.92 | 8.92 | 0.02 | 8.94 |"
    problems = _check_with(row, row.replace("8.94", "8.95"), cdn.SUPPLEMENTARY)
    line_no = (ROOT / cdn.SUPPLEMENTARY).read_text().splitlines().index(row) + 1
    assert problems == [f"{cdn.SUPPLEMENTARY}:{line_no}: differs from the tables rendered from the server's "
                        f"records: {row.replace('8.94', '8.95')}"]


def test_a_rerun_record_that_contradicts_a_sentence_is_reported(monkeypatch):
    """A seed pairing whose verdict differs no longer matches 'No verdict of the success criterion changed'."""
    real = cdn.stt.load

    def load(name):
        record = real(name)
        if name == "supplementary/server/scores_test.json":
            record["seed_verdicts"]["B"]["A"]["any_change"] = True
        return record

    monkeypatch.setattr(cdn.stt, "load", load)
    assert any(p == "README.md: claim not found: NOT no verdict of the success criterion changed"
               for p in cdn.check())


def test_a_changed_post_hoc_number_is_reported():
    problems = _check_with("rose from 9.08% to 9.59%", "rose from 9.08% to 9.60%", "README.md")
    assert any(p.startswith("README.md: claim not found: day-ahead MAE rose from 9.08% to 9.59%") for p in problems)
    assert any("9.60% not traced" in p for p in problems)


def test_a_changed_second_round_number_is_reported():
    problems = _check_with("shrank by 0.52 of 1.54 points (34%)", "shrank by 0.53 of 1.54 points (34%)",
                           "docs/study.md")
    assert any(p.startswith("docs/study.md: claim not found: MAE on the primary windows was") for p in problems)
    assert any("0.53 not traced" in p for p in problems)


def test_a_post_hoc_interval_that_no_longer_supports_a_verdict_is_reported(monkeypatch):
    """If the 2025 late-day interval no longer contained zero, 'but not at Hill of Towie in 2025' would be wrong."""
    real = cdn.P
    monkeypatch.setattr(cdn, "P", lambda key: "+0.10 to +0.50" if key == "ld.c.Afit.567:ci" else real(key))
    problems = cdn.check()
    assert any("claim not found:" in p and "NOT but not at Hill of Towie in 2025" in p for p in problems)
