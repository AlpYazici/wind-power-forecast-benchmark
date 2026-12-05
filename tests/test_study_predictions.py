"""src/study/predictions.py: the prediction store and the "score once" guard (synthetic data only)."""

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.study import predictions

H = 168


def windows(n=3):
    return pd.DataFrame({"farm": ["kelmarsh"] * n, "turbine": [f"KWF{i + 1}" for i in range(n)],
                         "origin": pd.date_range("2023-02-01", periods=n, freq="D", tz="UTC")})


def values(n=3):
    return np.sort(np.random.default_rng(0).uniform(0, 2.05, (n, H, 19)), axis=2)


def test_quantile_levels_and_columns():
    assert len(predictions.QUANTILES) == 19 and predictions.QUANTILES[0] == 0.05 and predictions.QUANTILES[-1] == 0.95
    assert predictions.COLUMNS[0] == "q05" and predictions.MEDIAN == "q50" and predictions.COLUMNS[-1] == "q95"


def test_write_then_read_returns_the_same_forecasts():
    with tempfile.TemporaryDirectory() as d:
        w, v = windows(), values()
        predictions.write("m", "validation", w, v, {"design": None, "note": 1}, root=d)
        w2, v2, meta = predictions.read("m", "validation", root=d)
        pd.testing.assert_frame_equal(w2, w)
        np.testing.assert_allclose(v2, v, rtol=1e-6)
        assert meta == {"method": "m", "split": "validation", "design": None, "note": 1}


@pytest.mark.parametrize("bad", ["crossing", "nan", "shape"])
def test_write_refuses_bad_values(bad):
    v = values()
    if bad == "crossing":
        v[0, 5, 3] = v[0, 5, 4] + 0.1
    elif bad == "nan":
        v[1, 0, 0] = np.nan
    else:
        v = v[:, :24]
    with tempfile.TemporaryDirectory() as d, pytest.raises(ValueError):
        predictions.write("m", "validation", windows(), v, {"design": None}, root=d)


def git(repo, *args):
    subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args], cwd=repo, check=True,
                   capture_output=True)


@pytest.fixture
def repo():
    with tempfile.TemporaryDirectory() as d:
        git(d, "init", "-q")
        (Path(d) / "README").write_text("x")
        git(d, "add", "README")
        git(d, "commit", "-q", "-m", "init")
        yield Path(d)


def frozen_file(repo):
    path = repo / "outputs" / "study" / "frozen" / "A.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"model_files_md5": {"models/study/a.pkl": "abc", "models/study/b.pkl": "def"}}))
    return path


def test_require_frozen_refuses_without_a_frozen_file(repo):
    with pytest.raises(PermissionError, match="no committed frozen"):
        predictions.require_frozen("A", {"models/study/a.pkl": "abc"}, root=repo)


def test_require_frozen_refuses_an_uncommitted_or_edited_file(repo):
    path = frozen_file(repo)
    with pytest.raises(PermissionError, match="no committed frozen"):
        predictions.require_frozen("A", {"models/study/a.pkl": "abc"}, root=repo)
    git(repo, "add", str(path))
    git(repo, "commit", "-q", "-m", "freeze")
    path.write_text(path.read_text().replace("abc", "abd"))
    with pytest.raises(PermissionError, match="differs from its committed"):
        predictions.require_frozen("A", {"models/study/a.pkl": "abd"}, root=repo)


def test_require_frozen_checks_the_model_files(repo):
    path = frozen_file(repo)
    git(repo, "add", str(path))
    git(repo, "commit", "-q", "-m", "freeze")
    assert predictions.require_frozen("A", {"models/study/a.pkl": "abc"}, root=repo)
    for md5 in ({"models/study/a.pkl": "zzz"}, {"models/study/c.pkl": "abc"}, {}):
        with pytest.raises(PermissionError, match="not those of its frozen"):
            predictions.require_frozen("A", md5, root=repo)


def test_a_design_cannot_store_test_windows_before_its_freeze():
    with tempfile.TemporaryDirectory() as d:
        with pytest.raises(PermissionError):
            predictions.write("A", "test", windows(), values(), {"design": "A", "model_files_md5": {"x": "y"}},
                              root=d)
        predictions.write("A", "validation", windows(), values(), {"design": "A", "model_files_md5": {"x": "y"}},
                          root=d)
        predictions.write("persistence", "test", windows(), values(), {"design": None}, root=d)
