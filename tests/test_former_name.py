"""The project's former name (that of the web app the repository started as) is in no tracked file."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FORMER_NAME = "Wind" + "Sight"  # split, so that this file does not contain it


def test_the_former_name_is_in_no_tracked_file():
    found = subprocess.run(["git", "grep", "-i", "-n", FORMER_NAME], cwd=ROOT, capture_output=True, text=True)
    if found.returncode not in (0, 1):
        pytest.skip("not a git clone")
    assert found.stdout == ""
