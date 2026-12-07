"""Shared code of the post hoc analyses (scripts/posthoc_*.py), added after the one scoring.

  write        writes a record under outputs/study/posthoc/, or leaves the file as it is when it
               already holds the same content apart from RUN_KEYS (the command, commit and tree
               state of the run that wrote it) and the run times (keys "seconds"), so that
               rerunning an analysis on unchanged inputs leaves the record and the git tree
               unchanged
  load         stored predictions on given windows through the scorer's loader (matched by
               window): the study's methods with their freeze guard, the supplementary S_ models
               with the record check of scripts/supplementary_score.py
  medians      the median forecast (n windows, 168 hours) of each method, one method at a time
  sums         per-window sums of the absolute and squared errors of a median over chosen hours,
               divided by rated power, as scripts/study_score.py's skill() takes them
  skill        scripts/study_score.py's skill() with another bootstrap seed or number of resamples
  difference   the farm-averaged difference of two MAEs, with the same block bootstrap
"""

import json
import sys
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from src.data import study

if str(study.PROJECT_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(study.PROJECT_ROOT / "scripts"))
import study_score as sc  # noqa: E402

POSTHOC_DIR = study.OUTPUT_DIR / "posthoc"
RUN_KEYS = ("command", "git_commit", "git_dirty")
TIMES = "seconds"  # run times, which differ from run to run
RESAMPLES = 2000  # the study's number of bootstrap resamples (benchmark_measured_history.N_BOOTSTRAP)


def _without_times(x):
    if isinstance(x, dict):
        return {k: _without_times(v) for k, v in x.items() if k != TIMES}
    if isinstance(x, list):
        return [_without_times(v) for v in x]
    return x


def comparable(record: dict) -> dict:
    """A record without RUN_KEYS and run times, as JSON stores it."""
    return _without_times({k: v for k, v in json.loads(json.dumps(record)).items() if k not in RUN_KEYS})


def write(path: Path, payload: dict) -> bool:
    """Write *payload* to *path* (study.write_json) unless the file holds the same content apart
    from RUN_KEYS and run times. Returns whether the file was written. Values are compared as
    JSON stores them, so a payload must not hold NaN (write None instead)."""
    path = Path(path)
    if path.exists() and comparable(json.loads(path.read_text())) == comparable(payload):
        return False
    study.write_json(path, payload)
    return True


def _reader():
    """scripts/supplementary_score.py's read: the study's reader, or the record check for S_ models."""
    import supplementary_score
    return supplementary_score.read


def load(methods: list[str], split: str, windows: pd.DataFrame) -> dict[str, tuple[np.ndarray, dict]]:
    """sc.load of *methods* on *windows*; S_ models are read after their record check."""
    with mock.patch.object(sc, "read", _reader()):
        return sc.load(methods, split, windows)


def medians(methods: list[str], split: str, windows: pd.DataFrame) -> dict[str, np.ndarray]:
    """The median forecast (n, 168) in MW of each method on *windows*, loaded one at a time."""
    return {m: load([m], split, windows)[m][0][:, :, 9].copy() for m in methods}


def sums(median: np.ndarray, target: np.ndarray, rated: float, hours=slice(None)) -> dict[str, np.ndarray]:
    """Per-window sums over *hours* of the absolute ("abs") and squared ("sq") error of *median*
    against *target* (both (n, hours) in MW), divided by *rated* (squared for "sq")."""
    err = target[:, hours] - median[:, hours]
    return {"abs": np.abs(err).sum(axis=1) / rated, "sq": (err ** 2).sum(axis=1) / rated ** 2}


def skill(sums_: dict, block: dict, farms: list[str], x: str, y: str, kind: str, h: int, root: bool,
          seed: int = sc.SEED, resamples: int = RESAMPLES) -> dict:
    """scripts/study_score.py's skill() (per farm and farm average, 95% and 97.5% intervals) with
    bootstrap seed *seed* and *resamples* resamples instead of the study's 0 and 2,000."""
    with mock.patch.object(sc, "SEED", seed), mock.patch.object(sc.pe.ev, "N_BOOTSTRAP", resamples):
        return sc.skill(sums_, block, farms, x, y, kind, h, root)


def difference(sums_: dict, block: dict, farms: list[str], x: str, y: str, h: int, seed: int = sc.SEED) -> dict:
    """Farm-averaged MAE of x minus that of y, in points of rated power, over windows of h hours,
    with a 95% interval from the study's block bootstrap (the draws skill() makes for the same
    farms and seed). sums_[f][m]: per-window sums of absolute errors divided by rated power."""
    cols = {f: np.column_stack([sums_[f][x], sums_[f][y], np.ones(len(block[f]))]) for f in farms}

    def farm_average(s: np.ndarray) -> np.ndarray:
        mae = s[..., :2] / (s[..., 2:] * h)
        return 100 * (mae[..., 0] - mae[..., 1]).mean(axis=-1)

    point = farm_average(np.stack([cols[f].sum(axis=0) for f in farms]))
    boot = farm_average(sc.pe.resampled_sums(cols, {f: block[f] for f in farms}, [[f] for f in farms], seed))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    side = "above 0" if lo > 0 else "below 0" if hi < 0 else "contains 0"
    return {"difference": float(point), "ci95": [float(lo), float(hi)], "interval": side}
