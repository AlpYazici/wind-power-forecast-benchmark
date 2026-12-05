"""scripts/download_data.py with the network replaced by a fake (no request leaves the machine)."""

import hashlib
import importlib.util
import tempfile
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("download_data", ROOT / "scripts" / "download_data.py")
dd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dd)

CONTENT = b"0123456789" * 1000
MD5 = hashlib.md5(CONTENT).hexdigest()


class FakeResponse:
    """A streamed response that honours an HTTP Range header like Zenodo does."""

    def __init__(self, body: bytes, headers: dict, honour_range: bool = True):
        start = int(headers["Range"][len("bytes="):-1]) if "Range" in headers and honour_range else 0
        self.status_code = 206 if start else 200
        self._body = body[start:]

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, size):
        for i in range(0, len(self._body), 7):  # small chunks
            yield self._body[i:i + 7]


def _fake_get(body: bytes, calls: list, honour_range: bool = True):
    def get(url, headers=None, stream=None, timeout=None):
        calls.append((url, dict(headers or {})))
        return FakeResponse(body, headers or {}, honour_range)
    return get


@pytest.fixture
def tmp():
    with tempfile.TemporaryDirectory() as d:
        yield Path(d)


def test_present_and_correct_file_is_not_requested(tmp):
    path = tmp / "f.zip"
    path.write_bytes(CONTENT)
    calls = []
    with mock.patch.object(dd.requests, "get", _fake_get(CONTENT, calls)):
        assert dd.fetch(1, path, len(CONTENT), MD5) == "present"
    assert calls == []


def test_missing_file_is_downloaded_checked_and_renamed(tmp):
    path = tmp / "farm" / "raw" / "Some file.zip"
    calls = []
    with mock.patch.object(dd.requests, "get", _fake_get(CONTENT, calls)):
        assert dd.fetch(42, path, len(CONTENT), MD5) == "downloaded"
    assert path.read_bytes() == CONTENT
    assert not path.with_name(path.name + ".part").exists()
    assert calls == [("https://zenodo.org/records/42/files/Some%20file.zip?download=1", {})]


def test_partial_download_is_resumed(tmp):
    path = tmp / "f.zip"
    path.with_name("f.zip.part").write_bytes(CONTENT[:1234])
    calls = []
    with mock.patch.object(dd.requests, "get", _fake_get(CONTENT, calls)):
        assert dd.fetch(1, path, len(CONTENT), MD5) == "downloaded"
    assert calls[0][1] == {"Range": "bytes=1234-"}
    assert path.read_bytes() == CONTENT


def test_server_ignoring_the_range_restarts_the_file(tmp):
    path = tmp / "f.zip"
    path.with_name("f.zip.part").write_bytes(b"stale bytes")
    with mock.patch.object(dd.requests, "get", _fake_get(CONTENT, [], honour_range=False)):
        assert dd.fetch(1, path, len(CONTENT), MD5) == "downloaded"
    assert path.read_bytes() == CONTENT


def test_download_with_wrong_checksum_is_deleted(tmp):
    path = tmp / "f.zip"
    corrupt = b"x" + CONTENT[1:]
    with mock.patch.object(dd.requests, "get", _fake_get(corrupt, [])):
        assert dd.fetch(1, path, len(CONTENT), MD5) == "failed"
    assert not path.exists() and not path.with_name("f.zip.part").exists()


def test_present_but_different_file_is_left_alone(tmp):
    path = tmp / "f.zip"
    path.write_bytes(b"something else")
    calls = []
    with mock.patch.object(dd.requests, "get", _fake_get(CONTENT, calls)):
        assert dd.fetch(1, path, len(CONTENT), MD5) == "differs"
    assert calls == [] and path.read_bytes() == b"something else"


def test_manifest_is_complete_and_unique():
    names = [f[2] for f in dd.study.FILES]
    assert len(names) == len(set(names)) == 35
    for farm, year, name, size, md5 in dd.study.FILES:
        assert farm in dd.study.ZENODO_RECORDS and size > 0 and len(md5) == 32
    years = {farm: sorted({f[1] for f in dd.study.FILES if f[0] == farm and f[1]}) for farm in dd.study.ZENODO_RECORDS}
    assert years["hill_of_towie"] == list(range(2017, 2026))
    assert years["kelmarsh"] == years["penmanshiel"] == list(range(2017, 2025))
    assert len(dd.study.scada_zips("penmanshiel", 2022)) == 2  # T01-T10 and T11-T15
