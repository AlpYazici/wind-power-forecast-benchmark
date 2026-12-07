"""Shared code of the post hoc supplementary experiments (docs/supplementary.md).

  swapped            sets a module attribute for one block and restores it: how
                     the supplementary scripts pass a seed, an input variant or a
                     model builder to the frozen designs' code without editing it
  S3 leakage guard   the training windows of S3 (2024 windows with their issued
                     runs, with or without the 2017-2022 training windows): no
                     window may have an hour on or after CUTOFF
  TransformerCTurbine
                     design C's model plus a learned turbine embedding (S2)
  sets of runs       SETS: the laptop's runs (names S_...), the server's
                     (S_srv_...) and the smoke run's (S_smoke_...), each with its
                     own model and record directories; set_of finds a model's set
                     from its name. Round 2 (docs/supplementary.md, Round 2):
                     server2 (S_r2_...) and its smoke run smoke2 (S_smoke2_...),
                     each compared with the fixed-hour models of a round 1 set
                     (ROUND1, fixed_name)
  random start hours round 2's experiment H: a training window index for
                     2017-2022 with one window per turbine and day whose start
                     hour is drawn at random (random_hour_origins,
                     check_random_hours), and Cramér's V of turbine and hour
  the shortcut       round 2's per-turbine day-ahead corrections and their
                     correlations (turbine_corrections, start_hour_owners,
                     shortcut_correlations)
  prediction files   the supplementary models' forecasts go to the study's
                     prediction store under names that begin with PREFIX, in the
                     store's format, never overwriting a file. Their metadata name
                     the design "supplementary", which no frozen configuration
                     lists, so the study's scorer and its freeze guard refuse them
                     on 2024 and 2025 windows; scripts/supplementary_score.py reads
                     them after checking them against their records
                     (check_record).
"""

import json
import subprocess
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from src.data import study
from src.study import predictions
from src.study import transformer_c as tc

PREFIX = "S_"
DESIGN = "supplementary"
MODEL_DIR = study.PROJECT_ROOT / "models" / "study" / "supplementary"
OUTPUT_DIR = study.OUTPUT_DIR / "supplementary"
H = pd.Timedelta(hours=1)
# The 41 turbines of the training windows, in design A's order (its turbine codes)
TURBINES = [f"{f}/{t}" for f in study.FARMS for t in study.FARMS[f]["turbines"]["train"]]


@contextmanager
def swapped(module, name: str, value):
    """*module*.*name* is *value* inside the block and its old value after it."""
    old = getattr(module, name)
    setattr(module, name, value)
    try:
        yield
    finally:
        setattr(module, name, old)


# ---------------------------------------------------------------------------
# S3: training windows from 2024 with their issued runs
# ---------------------------------------------------------------------------

CUTOFF = pd.Timestamp("2025-01-01", tz="UTC")  # no hour of an S3 training window on or after this
S3_ISSUED_SPLIT = "test_dense"  # the 2024 windows S3 trains on


def last_hour(windows: pd.DataFrame) -> pd.Series:
    """The last target hour of each window: origin + 167 h."""
    return windows["origin"] + (study.HORIZON_HOURS - 1) * H


def check_s3_training(windows: pd.DataFrame) -> None:
    """Stop unless every window is a 2017-2022 training window or a 2024 dense
    window with its issued run, and no window has an hour on or after CUTOFF."""
    if not windows["split"].isin(["train", S3_ISSUED_SPLIT]).all():
        raise ValueError(f"S3 trains only on 'train' and '{S3_ISSUED_SPLIT}' windows")
    if (last_hour(windows) >= CUTOFF).any():
        raise ValueError(f"an S3 training window has a target hour on or after {CUTOFF}")
    if windows.loc[windows["split"] == S3_ISSUED_SPLIT, "nwp_init"].isna().any():
        raise ValueError("a 2024 S3 training window has no issued run")


def s3_training_windows(index: pd.DataFrame, with_analysis: bool,
                        analysis: pd.DataFrame | None = None) -> tuple[pd.DataFrame, dict]:
    """S3's training windows from the window index: the 2024 dense windows whose
    last target hour lies before CUTOFF (with_analysis: and the 2017-2022
    training windows, those of the index or *analysis*, e.g. round 2's
    random-hour windows), sorted by farm, turbine and origin; and what the guard did."""
    issued = index[index["split"] == S3_ISSUED_SPLIT]
    kept = issued[last_hour(issued) < CUTOFF]
    train = index[index["split"] == "train"] if analysis is None else analysis
    parts = [train, kept] if with_analysis else [kept]
    windows = pd.concat(parts).sort_values(predictions.KEYS).reset_index(drop=True)
    check_s3_training(windows)
    guard = {"cutoff": str(CUTOFF),
             "rule": "the last target hour (origin + 167 h) of every training window lies before the cutoff",
             "issued_windows_in_index": int(len(issued)), "issued_windows_dropped": int(len(issued) - len(kept)),
             "last_target_hour": str(last_hour(windows).max())}
    return windows, guard


# ---------------------------------------------------------------------------
# S2: design C with a turbine embedding
# ---------------------------------------------------------------------------

def turbine_codes(windows: pd.DataFrame) -> np.ndarray:
    """Each window's turbine as its index in TURBINES."""
    return np.array([TURBINES.index(f"{f}/{t}") for f, t in zip(windows["farm"], windows["turbine"])])


def with_turbine(query: np.ndarray, codes: np.ndarray) -> np.ndarray:
    """*query* (n, 168, k), scaled, with each window's turbine code appended as
    channel k (unscaled), float32: how TransformerCTurbine receives the turbine."""
    channel = np.broadcast_to(np.asarray(codes, dtype=np.float32)[:, None, None], (*query.shape[:2], 1))
    return np.concatenate([query.astype(np.float32), channel], axis=2)


class TransformerCTurbine(tc.TransformerC):
    """Design C's model with a learned embedding of the turbine, one vector of
    size d_model per turbine, added to every history token and every query.

    The embedding starts at zero and draws no random numbers, so with the same
    seed every other weight starts as in TransformerC and the untrained model
    is C's. The turbine's code arrives as the last channel of the queries
    (with_turbine), so that tc.fit and tc.predict_residuals, which pass
    (history, query), train and run this model unchanged."""

    def __init__(self, n_history: int, n_query: int, n_turbines: int, d_model: int, n_heads: int,
                 encoder_layers: int, decoder_layers: int, ff_dim: int, dropout: float,
                 patch_hours: int = tc.PATCH_HOURS):
        super().__init__(n_history, n_query, d_model, n_heads, encoder_layers, decoder_layers, ff_dim, dropout,
                         patch_hours)
        self.turbine = nn.Embedding(n_turbines, d_model, _weight=torch.zeros(n_turbines, d_model))

    def forward(self, history: torch.Tensor, query: torch.Tensor) -> torch.Tensor:
        """history (b, 240, k_h) and query (b, 168, k_q + 1; last channel the turbine code)."""
        emb = self.turbine(query[:, 0, -1].round().long())[:, None, :]
        query = query[..., :-1]
        b, hours, k = history.shape
        patches = history.reshape(b, hours // self.patch_hours, self.patch_hours * k)
        memory = self.encoder(self.history_in(patches) + self.history_pos + emb)
        return self.head(self.decoder(self.query_in(query) + self.query_pos + emb, memory))


def build_c_turbine(n_history: int, n_query: int, config: dict) -> TransformerCTurbine:
    """tc.build's signature for TransformerCTurbine; *n_query* counts the turbine channel."""
    return TransformerCTurbine(n_history, n_query - 1, config["n_turbines"], config["d_model"], config["n_heads"],
                               config["encoder_layers"], config["decoder_layers"], config["ff_dim"],
                               config["dropout"], config["patch_hours"])


# ---------------------------------------------------------------------------
# Sets of runs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RunSet:
    """One set of supplementary runs, told apart by the prefix of its model names."""
    name: str
    prefix: str               # every model name of the set begins with it (and with PREFIX)
    model_dir: Path
    output_dir: Path          # records, seed 0 check, score files, tables, logs
    seeds: tuple[int, ...]    # the seeds of its default run
    committed_records: bool   # scored only once its records are committed; else on their MD5s alone


SETS = {
    "laptop": RunSet("laptop", "S_", MODEL_DIR, OUTPUT_DIR, (0, 1, 2), True),
    "server": RunSet("server", "S_srv_", MODEL_DIR / "server", OUTPUT_DIR / "server", (0, 1, 2), False),
    "smoke": RunSet("smoke", "S_smoke_", MODEL_DIR / "smoke", MODEL_DIR / "smoke" / "outputs", (0, 1), False),
    "server2": RunSet("server2", "S_r2_", MODEL_DIR / "server2", OUTPUT_DIR / "server2", (0, 1, 2), False),
    "smoke2": RunSet("smoke2", "S_smoke2_", MODEL_DIR / "smoke2", MODEL_DIR / "smoke2" / "outputs", (0, 1), False),
}
SMOKE_WINDOWS = {"train": 8, "scored": 3}  # windows per farm of the smoke runs
SMOKE_SETS = ("smoke", "smoke2")
# Round 2: the round 1 set whose fixed-hour models a round 2 set is compared with
ROUND1 = {"server2": "server", "smoke2": "smoke"}
# The splits round 1 predicted with each configuration (round 2 predicts the others with its models)
ROUND1_SPLITS = {**{c: ("test", "confirmation", "test_dense", "confirmation_dense")
                    for c in ("A2", "A2_no_turbine", "C1")},
                 "B2": ("test", "confirmation")}


def set_of(method: str) -> RunSet:
    """The set of supplementary model *method*: the set with the longest prefix of its name."""
    found = [s for s in SETS.values() if method.startswith(s.prefix)]
    if not found:
        raise ValueError(f"{method} is not a supplementary model name")
    return max(found, key=lambda s: len(s.prefix))


def smoke_subset(windows: pd.DataFrame, per_farm: int) -> pd.DataFrame:
    """The first *per_farm* windows of each farm in (farm, turbine, origin) order: the smoke run's windows."""
    return (windows.sort_values(predictions.KEYS).groupby("farm", sort=False).head(per_farm)
            .reset_index(drop=True))


def fixed_name(s: RunSet, configuration: str, seed: int, split: str) -> str:
    """Round 2 set *s*'s fixed-hour reference of *configuration* and *seed* on
    *split*: round 1's model (set ROUND1[s]) where round 1 predicted *split*
    with it, else *s*'s prediction run of that model (<prefix>fixed_...)."""
    if split in ROUND1_SPLITS[configuration]:
        return f"{SETS[ROUND1[s.name]].prefix}{configuration}_seed{seed}"
    return f"{s.prefix}fixed_{configuration}_seed{seed}"


# ---------------------------------------------------------------------------
# Round 2, H: training windows with random start hours
# ---------------------------------------------------------------------------

RANDOM_HOURS_SEED = 0


def random_hours_path(s: RunSet) -> Path:
    """Round 2 set *s*'s training window index with random start hours (git-ignored, beside its models)."""
    return s.model_dir / "windows_random_hours.parquet"


def random_hours_record(s: RunSet) -> Path:
    """The record of random_hours_path(s): its MD5, counts and checks."""
    return s.output_dir / "windows_random_hours.json"


def random_hour_days() -> pd.DatetimeIndex:
    """The days on which every start hour 00-23 UTC keeps the study's guards
    for training windows (study.grid_origins): at least LOOKBACK_HOURS after
    the split's start and at most EMBARGO_HOURS before its end."""
    start, end = study.SPLITS["train"]
    first, last = start + study.LOOKBACK_HOURS * H, end - study.EMBARGO_HOURS * H
    return pd.date_range(first.ceil("D"), (last - 23 * H).floor("D"), freq="D")


def random_hour_origins(seed: int = RANDOM_HOURS_SEED) -> pd.DataFrame:
    """farm, turbine and origin of one window per training turbine and day of
    random_hour_days, its start hour drawn uniformly from 0..23 (UTC), one
    draw per window with numpy's default_rng(seed) in farm, turbine and day
    order: independent of the turbine, the farm and every other window."""
    days = random_hour_days()
    pairs = [(f, t) for f in study.FARMS for t in sorted(study.FARMS[f]["turbines"]["train"])]
    hours = np.random.default_rng(seed).integers(0, 24, size=len(pairs) * len(days))
    naive = np.tile(days.tz_convert(None).to_numpy(dtype="datetime64[us]"), len(pairs)) + hours.astype("timedelta64[h]")
    return pd.DataFrame({"farm": np.repeat([f for f, _ in pairs], len(days)),
                         "turbine": np.repeat([t for _, t in pairs], len(days)),
                         "origin": pd.DatetimeIndex(naive).tz_localize("UTC")})


def check_random_hours(windows: pd.DataFrame) -> None:
    """Stop unless every window is a training window of a training turbine,
    at most one per turbine and day, its origin on a day of random_hour_days
    (so within the study's guards for training windows), without an issued run."""
    if not (windows["split"] == "train").all() or windows["nwp_init"].notna().any():
        raise ValueError("the random-hour index holds training windows with analysis weather only")
    allowed = {(f, t) for f in study.FARMS for t in study.FARMS[f]["turbines"]["train"]}
    if not set(zip(windows["farm"], windows["turbine"])) <= allowed:
        raise ValueError("a window of the random-hour index is not of a training turbine")
    days = windows["origin"].dt.floor("D")
    if not days.isin(random_hour_days()).all():
        raise ValueError("a window of the random-hour index starts outside the study's guards for training windows")
    if pd.DataFrame({"farm": windows["farm"], "turbine": windows["turbine"], "day": days}).duplicated().any():
        raise ValueError("the random-hour index has two windows of one turbine on one day")


def cramers_v(a, b) -> float:
    """Cramér's V of two categorical series: 0 if independent in the sample, 1 if one determines the other."""
    table = pd.crosstab(pd.Series(np.asarray(a)), pd.Series(np.asarray(b))).to_numpy(dtype=np.float64)
    k = min(table.shape) - 1
    if k == 0:
        return float("nan")
    n = table.sum()
    expected = np.outer(table.sum(axis=1), table.sum(axis=0)) / n
    return float(np.sqrt(((table - expected) ** 2 / expected).sum() / (n * k)))


# ---------------------------------------------------------------------------
# Round 2, H: the shortcut
# ---------------------------------------------------------------------------

def turbine_corrections(windows: pd.DataFrame, values: np.ndarray, curve: np.ndarray, hours: int = 24) -> pd.Series:
    """Each turbine's mean correction of the forecast through the fitted
    curve over hours 1..*hours*: the median of *values* minus the median of
    *curve* (both (n, 168, 19), MW), % of rated power, averaged over its
    windows; indexed by (farm, turbine)."""
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()
    per_window = 100 * (values[:, :hours, 9] - curve[:, :hours, 9]).mean(axis=1) / rated
    return pd.Series(per_window).groupby([windows["farm"].to_numpy(), windows["turbine"].to_numpy()]).mean()


def start_hour_owners(farm: str) -> dict[int, str]:
    """The turbine whose training windows start at each hour of day in the
    study's index (study.grid_origins; one start hour per turbine)."""
    grid = study.grid_origins(farm, "train")
    hours = grid.groupby("turbine")["origin"].agg(lambda o: sorted(set(o.dt.hour)))
    if (hours.map(len) != 1).any():
        raise ValueError(f"{farm}: a training turbine has more than one start hour")
    return {h[0]: t for t, h in hours.items()}


def shortcut_correlations(test: pd.Series, validation: pd.Series, test_hour: pd.Series, owners: dict) -> dict:
    """Over the turbines of one farm (Series indexed by turbine): the Pearson
    correlation of each turbine's *test* correction with (i) its own
    *validation* correction and (ii) the validation correction of the turbine
    that owns its test start hour in training (*owners*; *test_hour* is each
    turbine's single test start hour). None where a correlation is undefined
    (fewer than 3 turbines or no spread)."""
    turbines = [t for t in test.index if t in validation.index and owners.get(int(test_hour[t])) in validation.index]

    def r(x, y) -> float | None:
        x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
        if len(x) < 3 or x.std() == 0 or y.std() == 0:
            return None
        return float(np.corrcoef(x, y)[0, 1])

    t = test[turbines]
    return {"n_turbines": len(turbines), "own": r(t, validation[turbines]),
            "owner_of_start_hour": r(t, validation[[owners[int(test_hour[x])] for x in turbines]]),
            "turbines_owning_their_test_hour": int(sum(owners[int(test_hour[x])] == x for x in turbines))}


# ---------------------------------------------------------------------------
# Prediction files and their records
# ---------------------------------------------------------------------------

def record_path(method: str, root: Path = study.PROJECT_ROOT) -> Path:
    """The record of supplementary model *method*: its configuration, seed,
    training windows, model and prediction checksums and provenance."""
    return Path(root) / set_of(method).output_dir.relative_to(study.PROJECT_ROOT) / f"model_{method}.json"


def write_predictions(method: str, split: str, windows: pd.DataFrame, values: np.ndarray, meta: dict,
                      root: Path = predictions.PREDICTIONS_DIR) -> Path:
    """Store *values* (n, 168, 19; MW) of supplementary model *method* for
    *windows* in the prediction store's format; refuses names without PREFIX
    and existing files."""
    if not method.startswith(PREFIX):
        raise ValueError(f"supplementary predictions are stored under names that begin with {PREFIX}")
    out = predictions.path(method, split, root)
    if out.exists():
        raise FileExistsError(f"{out} exists; a supplementary model predicts its windows once")
    values = np.asarray(values, dtype=np.float64)
    if values.shape != (len(windows), study.HORIZON_HOURS, len(predictions.QUANTILES)):
        raise ValueError(f"values have shape {values.shape}")
    if not np.isfinite(values).all() or (np.diff(values, axis=2) < 0).any():
        raise ValueError("values must be finite with non-decreasing quantiles")
    n = len(windows)
    frame = pd.DataFrame({
        "farm": np.repeat(windows["farm"].to_numpy(), study.HORIZON_HOURS),
        "turbine": np.repeat(windows["turbine"].to_numpy(), study.HORIZON_HOURS),
        "origin": np.repeat(windows["origin"].to_numpy(), study.HORIZON_HOURS),
        "lead": np.tile(np.arange(1, study.HORIZON_HOURS + 1, dtype=np.int16), n),
    })
    frame[predictions.COLUMNS] = values.reshape(n * study.HORIZON_HOURS, len(predictions.QUANTILES))
    out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(out, index=False)
    out.with_suffix(".json").write_text(json.dumps({"method": method, "split": split, **meta, "design": DESIGN},
                                                   indent=1) + "\n")
    return out


def check_record(method: str, split: str, meta: dict, root: Path = study.PROJECT_ROOT,
                 store: Path = predictions.PREDICTIONS_DIR) -> dict:
    """The record of *method*; raises unless it lists *split*'s prediction
    file with the file's current MD5 and its model files have the recorded
    MD5s, which *meta* (the prediction file's metadata) names too; and, for a
    set with committed_records, unless it is committed and unchanged. (The
    server's records cannot be committed between its training and its scoring;
    the score files list their MD5s.)"""
    path = record_path(method, root)

    def git(*args: str) -> int:
        return subprocess.run(["git", *args], cwd=root, capture_output=True).returncode

    if not path.exists():
        raise PermissionError(f"{method} has no record ({path.name}); it is scored only after it")
    if set_of(method).committed_records:
        if git("ls-files", "--error-unmatch", str(path)) != 0:
            raise PermissionError(f"{method} has no committed record ({path.name}); it is scored only after it")
        if git("diff", "--quiet", "HEAD", "--", str(path)) != 0:
            raise PermissionError(f"{path.name} differs from its committed version")
    record = json.loads(path.read_text())
    listed = record["predictions"].get(split)
    if listed is None or study.md5(predictions.path(method, split, store)) != listed["md5"]:
        raise PermissionError(f"{method}'s {split} predictions are not those of its record")
    if meta.get("model_files_md5") != record["model_files_md5"]:
        raise PermissionError(f"{method}'s {split} predictions name other model files than its record")
    for f, md5 in record["model_files_md5"].items():
        if study.md5(Path(root) / f) != md5:
            raise PermissionError(f"{f} has changed since {method} was recorded")
    return record
