#!/usr/bin/env python3
"""Post hoc, added after the one scoring: which power curve the unseen-farm comparison uses at
each farm, as the code and the data have it.

Not part of the protocol's plan of the one scoring. Reads data/turbine_specs.json (through
src/data/turbine_db.py), the stored score files of the unseen-farm test, the stored forecasts
through the two curves and the hourly tables; writes nothing but its own record.

The unseen-farm variants (A_app, B_app, C_app; scripts/study_design_a.py, _b.py, _c.py with
variant "app") read the forecast through the library curve (src/study/features.py
library_curve: the turbine model's curve in data/turbine_specs.json) at every farm, in training
and in the test, and are compared with the forecast through that same curve (nwp_library). Each
farm is predicted by the model trained on the two other farms (models/study/*/
*_app_without_<farm>.*). For every farm the record gives the turbine model, the curve's type and
source as turbine_db reads them, whether the curve was made from the farm's own measurements,
the curves the model that predicts the farm was trained with, how far the library curve lies
from the farm's fitted curve (the forecast through each on the unseen-farm test windows, and
their MAE), and the stored skills of the three variants against the library curve.

Writes outputs/study/posthoc/unseen_farm_curves.json.

Usage (from the repository root):
    python scripts/posthoc_unseen_farm_curves.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import study  # noqa: E402
from src.data.turbine_db import TURBINE_SPECS_PATH, get_turbine  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "unseen_farm_curves.json"
RUNS = {"app_test": "scores_app_test.json", "app_test_dense": "scores_app_test_dense.json"}
VARIANTS = ["A_app", "B_app", "C_app"]
MODEL_FILES = {"A_app": "models/study/A/A_app_without_{}.pkl", "B_app": "models/study/B/B_app_without_{}.pt",
               "C_app": "models/study/C/C_app_without_{}.pt"}
OWN_DATA = {  # what the curve's source says about the farm's own measurements; checked against the type
    "empirical": "yes: fitted to this farm's own SCADA (the source names the year and the record)",
    "published": "no: a published curve of the turbine model",
    "generic": "no: a generic cubic between cut-in and rated speed, not a curve of the turbine model",
}


def curve_of(farm: str) -> dict:
    spec = get_turbine(study.FARMS[farm]["turbine_model"])
    named = [p.rstrip(".;,") for p in spec.power_curve_source.split() if p.startswith("outputs/")]
    return {"turbine_model": spec.full_name, "type": spec.power_curve_type, "source": spec.power_curve_source,
            "made_from_the_farms_own_measurements": OWN_DATA[spec.power_curve_type],
            "cut_in_rated_cut_out_ms": [spec.cut_in_speed_ms, spec.rated_speed_ms, spec.cut_out_speed_ms],
            "records_named_in_source": {p: {"exists": (PROJECT_ROOT / p).exists(),
                                            "files_of_that_name": sorted(str(q.relative_to(PROJECT_ROOT)) for q in
                                                                         (PROJECT_ROOT / "outputs").rglob(Path(p).name))}
                                        for p in named}}


def curve_distance(run: str, index: pd.DataFrame) -> tuple[dict, list[Path]]:
    """Mean absolute difference (% of rated) of the forecasts through the library and the fitted curve
    over hours 1-24 and 1-168 of the run's windows, per farm."""
    score = json.loads((study.OUTPUT_DIR / RUNS[run]).read_text())
    split = score["split"]
    windows = predictions.scored_windows(split, index)
    windows = windows[windows["origin"] >= pd.Timestamp(score["first_origin"])].reset_index(drop=True)
    med = posthoc.medians(["nwp_library", "nwp_fitted"], split, windows)
    out = {}
    for farm in score["farms"]:
        rows = (windows["farm"] == farm).to_numpy()
        diff = np.abs(med["nwp_library"][rows] - med["nwp_fitted"][rows]) / study.FARMS[farm]["rated_mw"]
        out[farm] = {"windows": int(rows.sum()), "hours_1_24": 100 * float(diff[:, :24].mean()),
                     "hours_1_168": 100 * float(diff.mean())}
    return out, [predictions.path(m, split) for m in ("nwp_library", "nwp_fitted")]


def stored(run: str) -> dict:
    score = json.loads((study.OUTPUT_DIR / RUNS[run]).read_text())
    mae = score["errors_pct_rated"]["mae"]["24"]
    keys = [*score["farms"], "farm_average"]
    return {"mae24": {m: {f: mae[m][f] for f in keys} for m in ("nwp_library", "nwp_fitted", *VARIANTS)},
            "skill_mae24_vs_library": {v: {f: {k: score["skill"][f"{v} vs nwp_library"]["mae"]["24"][f][k]
                                               for k in ("skill", "ci95", "verdict")} for f in keys}
                                       for v in VARIANTS},
            "windows": score["n_windows"], "first_origin": score["first_origin"]}


def main() -> None:
    index = study.read_windows()
    farms = list(study.FARMS)
    curves = {f: curve_of(f) for f in farms}
    models = {f: {"trained_on": [g for g in farms if g != f],
                  "curves_read_in_training": {g: curves[g]["type"] for g in farms if g != f},
                  "files": {v: MODEL_FILES[v].format(f) for v in VARIANTS}} for f in farms}
    for f in farms:
        for path in models[f]["files"].values():
            if not (PROJECT_ROOT / path).exists():
                raise FileNotFoundError(path)
    distance, files = {}, []
    for run in RUNS:
        distance[run], read = curve_distance(run, index)
        files += read
    result = {
        **study.provenance("scripts/posthoc_unseen_farm_curves.py",
                           [TURBINE_SPECS_PATH, study.WINDOWS_PATH, *(study.OUTPUT_DIR / f for f in RUNS.values()),
                            *files], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "code_path": ("A_app, B_app and C_app read features.library_curve at every farm (scripts/study_design_a.py "
                      "inputs, scripts/study_design_b.py and scripts/study_design_c.py: curve_fn = "
                      "features.library_curve if variant == 'app'); the comparison is nwp_library "
                      "(src/study/baselines.py), the same curve fed with the issued run's hub-height wind. "
                      "library_curve(farm) = src/data/power_curve.py generate_synthetic_power(wind, turbine model) "
                      "= turbine_db.estimate_power_array on the curve of data/turbine_specs.json (for a published "
                      "curve, the row oedb_turbine_type of data/power_curves/oedb_power_curves.csv)."),
        "curves": curves,
        "models": models,
        "library_minus_fitted_forecast_mean_abs_pct_rated": distance,
        "stored": {run: stored(run) for run in RUNS},
        "units": "% of rated power; skills as stored (1 - MAE(variant) / MAE(library curve))",
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}")
    for f in farms:
        print(f, curves[f]["type"], {r: round(d[f]["hours_1_24"], 2) for r, d in distance.items()},
              curves[f]["records_named_in_source"])


if __name__ == "__main__":
    main()
