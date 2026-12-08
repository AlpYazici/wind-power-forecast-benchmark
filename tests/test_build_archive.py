"""Tests for scripts/build_archive.py (the archive's parts, from the committed records)."""

import hashlib
import importlib.util
import json
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_archive", ROOT / "scripts" / "build_archive.py")
ba = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ba)

WINDOWS = "data/study/processed/windows.parquet"
PRED = "data/study/processed/predictions/A/test.parquet"


def test_the_parts_of_the_committed_records():
    parts = ba.plan()
    files = [p for part in parts.values() for p in part]
    assert len(files) == len(set(files)), "a file is in two parts"
    core = set(parts["core"])
    assert {WINDOWS, PRED, PRED.replace(".parquet", ".json"),
            "data/hill_of_towie/processed/study_hourly.parquet"} <= core
    assert len(parts["weather"]) == 1488 and all(p.startswith("data/open_meteo/raw/") for p in parts["weather"])
    frozen = {p for d in "ABC" for p in json.loads((ROOT / f"outputs/study/frozen/{d}.json").read_text())["model_files_md5"]}
    assert frozen <= set(parts["models"])
    assert set(parts["models"]) - frozen == {f"models/{m}/{f}" for m in ("windfm", "windfm-tokenizer")
                                              for f in ("README.md", "config.json", "model.safetensors")}
    assert all("_dense." in p for p in parts["dense"])
    assert all(p.endswith(("/validation.parquet", "/validation.json")) for p in parts["validation"])
    assert all("/predictions/S_srv_" in p for p in parts["posthoc"])
    assert parts["posthoc2"] and all("/predictions/S_r2_" in p for p in parts["posthoc2"])


@pytest.fixture
def small(tmp_path, monkeypatch):
    """A records folder that lists two files of a data root."""
    root, records = tmp_path / "root", tmp_path / "records"
    for path, data in ((WINDOWS, b"windows"), (PRED, b"predictions"), (PRED.replace(".parquet", ".json"), b"{}")):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(data)
    records.mkdir()
    md5 = {p: hashlib.md5((root / p).read_bytes()).hexdigest() for p in (WINDOWS, PRED)}
    (records / "windows.json").write_text(json.dumps({"outputs_md5": {WINDOWS: md5[WINDOWS]}}))
    (records / "scores_test.json").write_text(json.dumps({"inputs_md5": {PRED: md5[PRED]}}))
    monkeypatch.setattr(ba, "RECORDS", records)
    return root, tmp_path / "out"


def test_a_part_is_a_deterministic_tar_with_its_checksums(small):
    root, out = small
    ba.build(out, root, ["core"])
    with tarfile.open(out / "wind-power-forecast-benchmark-core.tar") as tar:
        members = tar.getmembers()
        assert [m.name for m in members] == [PRED.replace(".parquet", ".json"), PRED, WINDOWS,
                                             "archive/MD5SUMS-core.txt"]
        assert {(m.mtime, m.uid, m.gid, m.mode) for m in members} == {(0, 0, 0, 0o644)}
        assert tar.extractfile(WINDOWS).read() == b"windows"
    sums = (out / "MD5SUMS-core.txt").read_text()
    assert f"{hashlib.md5(b'windows').hexdigest()}  {WINDOWS}\n" in sums
    first = (out / "SHA256SUMS").read_text()
    ba.build(out, root, ["core"])
    assert (out / "SHA256SUMS").read_text() == first
    assert ba.ARCHIVE_ID in (out / "README.txt").read_text()


def test_a_file_whose_md5_the_records_do_not_give_stops_the_build(small):
    root, out = small
    (root / WINDOWS).write_bytes(b"changed")
    with pytest.raises(SystemExit, match="windows.parquet: MD5"):
        ba.build(out, root, ["core"])


def test_the_manifest_marks_unrecorded_files(small):
    root, _ = small
    text = ba.manifest(root)
    assert "| `core` |" in text and "### Part `core`: 3 files" in text
    assert f"| `{PRED.replace('.parquet', '.json')}` | 2 | `{hashlib.md5(b'{}').hexdigest()}` (not recorded) |" in text
