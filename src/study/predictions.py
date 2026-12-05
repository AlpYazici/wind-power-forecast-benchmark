"""The prediction store of the forecasting study and its "score once" guard.

Every method, baseline or trained design, writes its forecasts for the windows
of one split to data/study/processed/predictions/<method>/<split>.parquet
(git-ignored): one row per window and forecast hour, with the columns

  farm, turbine, origin   the window, as in the window index (origin in UTC)
  lead                    forecast hour, 1..168; lead 1 is the origin hour
  q05, q10, ..., q95      power in MW at the 19 quantile levels 5%, 10%, ..., 95%

A point forecast fills all 19 columns with the same value; a sample method its
empirical quantiles. The quantiles of every row are non-decreasing. Next to the
file, <split>.json holds the method's metadata: "design" (A, B or C for a
trained design or one of its variants, None for a baseline), "model_files_md5"
for a design, and the provenance of the run.

Test and confirmation windows of a trained design may be predicted and scored
only once the design's frozen configuration, outputs/study/frozen/<design>.json,
is committed unchanged, and only with the model files it lists
(require_frozen). The protocol's "score once" rule is enforced here.
"""

import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import study

QUANTILES = np.round(np.arange(1, 20) * 0.05, 2)
COLUMNS = [f"q{round(100 * q):02d}" for q in QUANTILES]
MEDIAN = COLUMNS[9]
PREDICTIONS_DIR = study.DATA_DIR / "study" / "processed" / "predictions"
FROZEN_DIR = study.OUTPUT_DIR / "frozen"
# Splits scored once, after every design is frozen: those of 2024 and 2025
SCORE_ONCE_SPLITS = study.ISSUED_SPLITS
KEYS = ["farm", "turbine", "origin"]


def scored_windows(split: str, index: pd.DataFrame | None = None) -> pd.DataFrame:
    """The windows of *split* that are predicted and scored: all of them for
    training and validation, those with an issued run for 2024 and 2025."""
    index = study.read_windows() if index is None else index
    windows = index[index["split"] == split]
    if split in study.ISSUED_SPLITS:
        windows = windows[windows["nwp_init"].notna()]
    return windows.sort_values(KEYS).reset_index(drop=True)


def path(method: str, split: str, root: Path = PREDICTIONS_DIR) -> Path:
    """The prediction file of *method* for the windows of *split*."""
    return Path(root) / method / f"{split}.parquet"


def write(method: str, split: str, windows: pd.DataFrame, values: np.ndarray, meta: dict,
          root: Path = PREDICTIONS_DIR) -> Path:
    """Store *values* (n windows, 168 hours, 19 quantiles; MW) for the
    *windows* (columns farm, turbine, origin) and the metadata *meta*."""
    values = np.asarray(values, dtype=np.float64)
    if values.shape != (len(windows), study.HORIZON_HOURS, len(QUANTILES)):
        raise ValueError(f"values have shape {values.shape}, expected ({len(windows)}, "
                         f"{study.HORIZON_HOURS}, {len(QUANTILES)})")
    if not np.isfinite(values).all():
        raise ValueError("values must be finite")
    if (np.diff(values, axis=2) < 0).any():
        raise ValueError("quantiles must be non-decreasing; sort them before storing")
    if "design" not in meta:
        raise ValueError('meta needs "design" (None for a baseline)')
    if meta["design"] is not None and split in SCORE_ONCE_SPLITS:
        require_frozen(meta["design"], meta["model_files_md5"])
    n = len(windows)
    frame = pd.DataFrame({
        "farm": np.repeat(windows["farm"].to_numpy(), study.HORIZON_HOURS),
        "turbine": np.repeat(windows["turbine"].to_numpy(), study.HORIZON_HOURS),
        "origin": np.repeat(windows["origin"].to_numpy(), study.HORIZON_HOURS),
        "lead": np.tile(np.arange(1, study.HORIZON_HOURS + 1, dtype=np.int16), n),
    })
    frame[COLUMNS] = values.reshape(n * study.HORIZON_HOURS, len(QUANTILES))
    out = path(method, split, root)
    out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(out, index=False)
    out.with_suffix(".json").write_text(json.dumps({"method": method, "split": split, **meta}, indent=1) + "\n")
    return out


def read(method: str, split: str, root: Path = PREDICTIONS_DIR) -> tuple[pd.DataFrame, np.ndarray, dict]:
    """(windows, values (n, 168, 19) in MW, metadata) of a stored prediction file."""
    p = path(method, split, root)
    frame = pd.read_parquet(p)
    n = len(frame) // study.HORIZON_HOURS
    if len(frame) != n * study.HORIZON_HOURS or not (
            frame["lead"].to_numpy().reshape(n, -1) == np.arange(1, study.HORIZON_HOURS + 1)).all():
        raise ValueError(f"{p}: rows are not 168 consecutive leads per window")
    windows = frame.iloc[::study.HORIZON_HOURS][KEYS].reset_index(drop=True)
    values = frame[COLUMNS].to_numpy(dtype=np.float64).reshape(n, study.HORIZON_HOURS, len(QUANTILES))
    return windows, values, json.loads(p.with_suffix(".json").read_text())


def require_frozen(design: str, model_files_md5: dict, root: Path = study.PROJECT_ROOT) -> dict:
    """The frozen configuration of *design*; raises unless it is committed,
    unchanged since the commit, and lists exactly *model_files_md5*."""
    frozen = Path(root) / FROZEN_DIR.relative_to(study.PROJECT_ROOT) / f"{design}.json"

    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)

    if not frozen.exists() or git("ls-files", "--error-unmatch", str(frozen)).returncode != 0:
        raise PermissionError(f"design {design} has no committed frozen configuration ({frozen.name}); "
                              "test and confirmation windows are scored only after the freeze")
    if git("diff", "--quiet", "HEAD", "--", str(frozen)).returncode != 0:
        raise PermissionError(f"{frozen} differs from its committed version")
    config = json.loads(frozen.read_text())
    listed = {k: v for k, v in config["model_files_md5"].items() if k in model_files_md5}
    if not model_files_md5 or listed != model_files_md5:
        raise PermissionError(f"the model files of design {design} are not those of its frozen configuration")
    return config
