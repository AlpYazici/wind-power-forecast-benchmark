"""The forecasting study of docs/study_protocol.md: the files it reads, its
farms, turbines and splits, the rule that places forecast origins, where its
generated data live, and the provenance record written next to each of them.

Shared by scripts/download_data.py, fetch_weather.py, build_hourly_tables.py
and build_windows.py, and by the model scripts of later stages.
"""

import hashlib
import json
import shlex
import subprocess
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "study"
WINDOWS_PATH = DATA_DIR / "study" / "processed" / "windows.parquet"
WEATHER_DIR = DATA_DIR / "open_meteo" / "raw"

# ---------------------------------------------------------------------------
# Source files
# ---------------------------------------------------------------------------
ZENODO_RECORDS = {"hill_of_towie": 22662930, "kelmarsh": 16807551, "penmanshiel": 16807304}

# Every file the study reads, as published: (farm, SCADA year or None, file
# name, bytes, md5). Penmanshiel T01-T10 are in the training years only: the
# record has no 2024 file for them, and its 2023 files for them are split into
# February, March, Q2 and Q3-Q4, with no January (docs/study_protocol.md).
FILES = [
    ("hill_of_towie", None, "Hill_of_Towie_AeroUp_install_dates.csv", 629, "6145283b4d93c00b7f614143f6f27972"),
    ("hill_of_towie", None, "Hill_of_Towie_turbine_metadata.csv", 2239, "bb9673e7adb522b7e15a62f3e7ada6c8"),
    ("hill_of_towie", 2017, "2017.zip", 1400540048, "c7cbe0b4d99c69994b95b1c1557ce0a4"),
    ("hill_of_towie", 2018, "2018.zip", 1418462145, "5d3a77aa05c75ea8476cc279a24d48ac"),
    ("hill_of_towie", 2019, "2019.zip", 1430010222, "ca240b179200f5db25a273a1291eb597"),
    ("hill_of_towie", 2020, "2020.zip", 1424021621, "51b9cd3a98469373302722d1ab8094b7"),
    ("hill_of_towie", 2021, "2021.zip", 1393858626, "86d59d93afab4916bf06949a8986e644"),
    ("hill_of_towie", 2022, "2022.zip", 1412250190, "3861de12eb3ba588f48259c918ade242"),
    ("hill_of_towie", 2023, "2023.zip", 1512000259, "45eceb1855af89cf4dc215f2ab97eda1"),
    ("hill_of_towie", 2024, "2024.zip", 1557682397, "89783562792fd71fc7a8543faf93ab18"),
    ("hill_of_towie", 2025, "2025.zip", 1596220683, "d3cd7edb535a45ffca1c7028b397f035"),
    ("kelmarsh", None, "Kelmarsh_WT_static.csv", 807, "af3a038f0f7fddfc1608ad0bfc8cf5ba"),
    ("kelmarsh", 2017, "Kelmarsh_SCADA_2017_3083.zip", 174604722, "c78263ee52ee0e48e2cb4bbaa1ba211a"),
    ("kelmarsh", 2018, "Kelmarsh_SCADA_2018_3084.zip", 262157463, "972e5280172216a5fe76dcab19c741b0"),
    ("kelmarsh", 2019, "Kelmarsh_SCADA_2019_3085.zip", 311269947, "14348a1572b722e1be10e53cd145c39a"),
    ("kelmarsh", 2020, "Kelmarsh_SCADA_2020_3086.zip", 473677799, "e189e02da98f32e74acc72e8559ef0db"),
    ("kelmarsh", 2021, "Kelmarsh_SCADA_2021_4456.zip", 467454435, "4e0ef3d65f067fd3d8f3d30e79ab01ae"),
    ("kelmarsh", 2022, "Kelmarsh_SCADA_2022_4457.zip", 485620228, "b695d2b21cd5a236b2e690e0a43df5ab"),
    ("kelmarsh", 2023, "Kelmarsh_SCADA_2023_5961.zip", 716099870, "685d9589347d1866f6f2cfe45b9af4f4"),
    ("kelmarsh", 2024, "Kelmarsh_SCADA_2024_5962.zip", 704598245, "e9e3318f5b393d8596ff1801f8da0414"),
    ("penmanshiel", None, "Penmanshiel_WT_static.csv", 2029, "c4cd4191234c1a67a391fe5d2978256b"),
    ("penmanshiel", 2017, "Penmanshiel_SCADA_2017_WT01-10_3114.zip", 273531678, "c8279e34a5e33d688e2219aa9abab74e"),
    ("penmanshiel", 2017, "Penmanshiel_SCADA_2017_WT11-15_3115.zip", 152896438, "d41874e3d195e88506949492b5758cf6"),
    ("penmanshiel", 2018, "Penmanshiel_SCADA_2018_WT01-10_3113.zip", 365016408, "6389e5c4ea59d6565f6712db43a504ce"),
    ("penmanshiel", 2018, "Penmanshiel_SCADA_2018_WT11-15_3116.zip", 204798983, "7c40dc00df6d6301427213e15170b927"),
    ("penmanshiel", 2019, "Penmanshiel_SCADA_2019_WT01-10_3112.zip", 473518587, "78389603cb4ae20a6a9b878f5a84bc7b"),
    ("penmanshiel", 2019, "Penmanshiel_SCADA_2019_WT11-15_3117.zip", 265354191, "92747a976716c5f35d9ee6462958fd7a"),
    ("penmanshiel", 2020, "Penmanshiel_SCADA_2020_WT01-10_3109.zip", 694483651, "46f679f2e4ab3d69c04b31c8dc625106"),
    ("penmanshiel", 2020, "Penmanshiel_SCADA_2020_WT11-15_3118.zip", 389300869, "c73323f21451c08247dbdb5d1a1434a9"),
    ("penmanshiel", 2021, "Penmanshiel_SCADA_2021_WT01-10_4460.zip", 749666360, "7a0839cf3cd5e7044d6ab814fef3c43f"),
    ("penmanshiel", 2021, "Penmanshiel_SCADA_2021_WT11-15_4461.zip", 418617876, "f5804b90089ce4d50dc5117fda6f675c"),
    ("penmanshiel", 2022, "Penmanshiel_SCADA_2022_WT01-10_4462.zip", 710776645, "91351469cdeb3ca95be1a0414dcfec8f"),
    ("penmanshiel", 2022, "Penmanshiel_SCADA_2022_WT11-15_4463.zip", 396724464, "5f4743133a9cf65ad33de139b43f96b4"),
    ("penmanshiel", 2023, "Penmanshiel_SCADA_2023_WT_11-15_5964.zip", 633272988, "813ad4635cf50b9d96b253ee53175086"),
    ("penmanshiel", 2024, "Penmanshiel_SCADA_2024_WT_11-15_5966.zip", 653879317, "e0a700cad1d45f4130272feaef244b12"),
]


def raw_path(farm: str, name: str, data_dir: Path = DATA_DIR) -> Path:
    """Where a published file lives: data/<farm>/raw/<name as published>."""
    return Path(data_dir) / farm / "raw" / name


def scada_zips(farm: str, year: int, data_dir: Path = DATA_DIR) -> list[Path]:
    """The SCADA zips of *farm* for *year*."""
    return [raw_path(farm, name, data_dir) for f, y, name, _, _ in FILES if f == farm and y == year]


# ---------------------------------------------------------------------------
# Farms, turbines and splits
# ---------------------------------------------------------------------------
_PENMANSHIEL_ALL = ["T01", "T02", *(f"T{i:02d}" for i in range(4, 16))]
_PENMANSHIEL_11_15 = [f"T{i}" for i in range(11, 16)]

# rated_mw, the turbine model in data/turbine_specs.json, the grid point
# weather is requested for (the centroid of the turbines benchmark_measured_history.py scores, as
# in its DATASET_REGISTRY) and each turbine's hub height (the farms' metadata
# files). turbines: the turbines of each split.
FARMS = {
    "hill_of_towie": {
        "rated_mw": 2.3,
        "turbine_model": "Siemens SWT-2.3-VS-82",
        "site_lat_lon": (57.5058, -3.0684),
        "hub_heights_m": {f"T{i:02d}": 59.0 for i in range(1, 22)},
        "years": list(range(2017, 2026)),
        "turbines": {s: [f"T{i:02d}" for i in range(1, 22)]
                     for s in ("train", "validation", "test", "confirmation")},
    },
    "kelmarsh": {
        "rated_mw": 2.05,
        "turbine_model": "Senvion MM92",
        "site_lat_lon": (52.4015, -0.9431),
        "hub_heights_m": {"KWF1": 78.5, "KWF2": 78.5, "KWF3": 68.5, "KWF4": 78.5, "KWF5": 78.5, "KWF6": 68.5},
        "years": list(range(2017, 2025)),
        "turbines": {s: [f"KWF{i}" for i in range(1, 7)] for s in ("train", "validation", "test")},
    },
    "penmanshiel": {
        "rated_mw": 2.05,
        "turbine_model": "Senvion MM82",
        "site_lat_lon": (55.9048, -2.2836),
        "hub_heights_m": {t: 59.0 for t in _PENMANSHIEL_ALL},
        "years": list(range(2017, 2025)),
        "turbines": {"train": _PENMANSHIEL_ALL, "validation": _PENMANSHIEL_11_15, "test": _PENMANSHIEL_11_15},
    },
}

# First and last-plus-one hour of each split (UTC). A window belongs to the
# split its forecast origin lies in.
SPLITS = {
    "train": (pd.Timestamp("2017-01-01", tz="UTC"), pd.Timestamp("2023-01-01", tz="UTC")),
    "validation": (pd.Timestamp("2023-01-01", tz="UTC"), pd.Timestamp("2024-01-01", tz="UTC")),
    "test": (pd.Timestamp("2024-01-01", tz="UTC"), pd.Timestamp("2025-01-01", tz="UTC")),
    "confirmation": (pd.Timestamp("2025-01-01", tz="UTC"), pd.Timestamp("2026-01-01", tz="UTC")),
}

LOOKBACK_HOURS = 240  # measured history before each origin, as in benchmark_measured_history.py
HORIZON_HOURS = 168   # forecast hours from the origin on
EMBARGO_HOURS = 168   # no origin closer than this to a split boundary
# The dense grids of the secondary test set (docs/study_protocol.md, Changes):
# the period and turbines of their parent split, an origin every 24 h at
# 00 UTC shared by all turbines of a farm, none before DENSE_FIRST_ORIGIN (the
# first 00 UTC origin whose 12 UTC run of the day before Open-Meteo holds).
DENSE_SPLITS = {"test_dense": "test", "confirmation_dense": "confirmation"}
DENSE_FIRST_ORIGIN = pd.Timestamp("2024-03-15", tz="UTC")
# Splits whose weather input is an issued run: 2024 and 2025
ISSUED_SPLITS = ("test", "confirmation", *DENSE_SPLITS)
# Hours between one turbine's origins. Test and confirmation use benchmark_measured_history.py's
# 720 h grid, so 2024 windows are those of docs/benchmark.md.
STRIDE_HOURS = {"train": 24, "validation": 24, "test": 720, "confirmation": 720,
                "test_dense": 24, "confirmation_dense": 24}


def base_split(split: str) -> str:
    """The split whose period and turbines *split* has: itself, or a dense split's parent."""
    return DENSE_SPLITS.get(split, split)


def farm_splits(farm: str) -> list[str]:
    """Every split with windows at *farm*, dense grids included."""
    own = list(FARMS[farm]["turbines"])
    return own + [d for d, parent in DENSE_SPLITS.items() if parent in own]


def grid_origins(farm: str, split: str) -> pd.DataFrame:
    """Forecast origins of *split* at *farm*, before any completeness check.

    The rule of benchmark_measured_history.py's grid, applied per split: turbine i of the
    split's n turbines (sorted) has origins at the split's first hour +
    LOOKBACK_HOURS + round(i * stride / n) + k * stride hours, k = 0, 1, ...,
    so the turbines start on different hours or days. The last origin lies
    at least EMBARGO_HOURS before the split ends, so every target hour is in
    the split and no origin is within EMBARGO_HOURS of a split boundary.
    A dense split (DENSE_SPLITS) has its parent's period and turbines, no
    stagger, and no origin before DENSE_FIRST_ORIGIN.

    Returns a frame with columns turbine and origin (UTC), sorted.
    """
    start, end = SPLITS[base_split(split)]
    stride = STRIDE_HOURS[split]
    ids = sorted(FARMS[farm]["turbines"][base_split(split)])
    last = end - pd.Timedelta(hours=EMBARGO_HOURS)
    rows = []
    for i, turbine in enumerate(ids):
        if split in DENSE_SPLITS:
            first = max(start + pd.Timedelta(hours=LOOKBACK_HOURS), DENSE_FIRST_ORIGIN)
        else:
            first = start + pd.Timedelta(hours=LOOKBACK_HOURS + round(i * stride / len(ids)))
        for origin in pd.date_range(first, last, freq=f"{stride}h"):
            rows.append((turbine, origin))
    return pd.DataFrame(rows, columns=["turbine", "origin"])


# ---------------------------------------------------------------------------
# Generated data
# ---------------------------------------------------------------------------

def hourly_path(farm: str) -> Path:
    """The study's hourly SCADA table of *farm* (scripts/build_hourly_tables.py)."""
    return DATA_DIR / farm / "processed" / "study_hourly.parquet"


def read_hourly(farm: str) -> pd.DataFrame:
    """Hourly SCADA of *farm*, every year of the study, in hot_loader.py's columns."""
    return pd.read_parquet(hourly_path(farm))


def read_windows() -> pd.DataFrame:
    """The window index (scripts/build_windows.py): one row per example."""
    return pd.read_parquet(WINDOWS_PATH)


# ---------------------------------------------------------------------------
# Weather (scripts/fetch_weather.py fills the cache)
# ---------------------------------------------------------------------------
WEATHER_MODEL = "ecmwf_ifs"  # ECMWF IFS HRES 9 km, pinned: best_match switches models
# Hourly variables of both sources; ten, so each request counts once against
# Open-Meteo's limits. The 10 and 80 m pairs are what weather._hourly_to_windfm
# uses for the app's hub-height wind.
WEATHER_VARIABLES = [
    "wind_speed_10m", "wind_speed_80m", "wind_speed_100m", "wind_speed_120m",
    "wind_direction_10m", "wind_direction_80m", "wind_direction_120m",
    "wind_gusts_10m", "temperature_2m", "surface_pressure",
]
# Analysis weather is a model input only before this hour (training and
# validation). For later hours it exists in the cache only to measure how it
# differs from the issued forecasts.
ANALYSIS_INPUT_END = SPLITS["validation"][1]


def analysis_path(farm: str, year: int) -> Path:
    """Cache file of the Historical Weather API answer for *farm* and *year*."""
    lat, lon = FARMS[farm]["site_lat_lon"]
    return WEATHER_DIR / f"ifs_analysis_{lat}_{lon}_{year}.json"


def run_path(farm: str, init: pd.Timestamp) -> Path:
    """Cache file of the Single Runs API answer for the run initialised at *init*."""
    lat, lon = FARMS[farm]["site_lat_lon"]
    return WEATHER_DIR / f"ifs_run_{lat}_{lon}_{init:%Y-%m-%dT%H%M}.json"


def load_cached(path: Path) -> dict:
    """An Open-Meteo answer from the cache."""
    if not path.exists():
        raise FileNotFoundError(f"{path} is not cached; run scripts/fetch_weather.py")
    return json.loads(path.read_text())


def weather_frame(data: dict) -> pd.DataFrame:
    """Hourly frame of an Open-Meteo answer: time (UTC) and WEATHER_VARIABLES."""
    hourly = data["hourly"]
    return pd.DataFrame({"time": pd.to_datetime(hourly["time"], utc=True),
                         **{v: pd.to_numeric(pd.Series(hourly[v]), errors="coerce") for v in WEATHER_VARIABLES}})


def read_analysis(farm: str) -> pd.DataFrame:
    """Analysis weather at *farm* for the training and validation years
    (hours before ANALYSIS_INPUT_END), the model input of those windows."""
    years = [y for y in FARMS[farm]["years"] if pd.Timestamp(f"{y}-01-01", tz="UTC") < ANALYSIS_INPUT_END]
    frame = pd.concat([weather_frame(load_cached(analysis_path(farm, y))) for y in years], ignore_index=True)
    return frame[frame["time"] < ANALYSIS_INPUT_END].reset_index(drop=True)


def read_run(farm: str, init: pd.Timestamp) -> dict:
    """The issued run initialised at *init* (Open-Meteo's answer; an error
    answer if Open-Meteo does not hold the run)."""
    return load_cached(run_path(farm, init))


def md5(path: Path) -> str:
    """Hex MD5 of a file (the checksum Zenodo publishes)."""
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def provenance(script: str, inputs: list[Path], outputs: list[Path]) -> dict:
    """The command that ran (*script* with this process's arguments), the git
    commit it ran at, whether tracked files differed from it, and the MD5 of
    every input and output file, keyed by its path from the repository root."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True, text=True).stdout.strip()

    def rel(p: Path) -> str:
        return str(Path(p).relative_to(PROJECT_ROOT)) if Path(p).is_relative_to(PROJECT_ROOT) else str(p)

    return {
        "command": shlex.join(["python", script, *sys.argv[1:]]),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
        "inputs_md5": {rel(p): md5(p) for p in inputs},
        "outputs_md5": {rel(p): md5(p) for p in outputs},
    }


def write_json(path: Path, payload: dict) -> None:
    """Write a provenance or report file under outputs/study/."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=1) + "\n")
