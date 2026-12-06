"""Tests for scripts/benchmark_tables.py: the result tables in docs/benchmark.md
must be exactly what the stored result files contain."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("benchmark_tables", ROOT / "scripts" / "benchmark_tables.py")
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

RESULT_FILES = {
    "hill_of_towie": "outputs/benchmark/baselines_hot2020/results_windfm.json",
    "kelmarsh": "outputs/benchmark/kelmarsh_2024/results_windfm.json",
    "penmanshiel": "outputs/benchmark/penmanshiel_2024/results_windfm.json",
}


def test_docs_tables_match_the_stored_results():
    doc = (ROOT / "docs" / "benchmark.md").read_text()
    for dataset, path in RESULT_FILES.items():
        d = json.loads((ROOT / path).read_text())
        for table in bt.tables(d["results"][dataset], d["protocol"][dataset]["rated_mw"]):
            assert table in doc, f"{path}: table not in docs/benchmark.md:\n{table}"


def test_signed_uses_a_typographic_minus():
    assert bt.signed(-0.0794) == "−0.079"
    assert bt.signed(0.3114, 2) == "+0.31"
