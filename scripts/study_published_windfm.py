#!/usr/bin/env python3
"""Published WindFM on measured history, on the study's test and confirmation
windows: the baseline "Published WindFM" of docs/study_protocol.md.

The procedure of scripts/benchmark_measured_history.py, run on the study's hourly tables: the
240 h of SCADA before each origin, 50 samples, temperature 1, top-p 1. For each
farm and split, torch is seeded with --seed, the model is loaded, and every
complete window of the split (with or without an issued run) is forecast in
benchmark_measured_history.py's order (turbines sorted, then origins), so the sampling sequence is
that of a benchmark_measured_history.py run on the same windows. The scorer uses the windows
with a run.

Kelmarsh and Penmanshiel 2024: their stored benchmark_measured_history.py runs
(outputs/benchmark/<farm>_2024/results_windfm.json) are the same procedure on
the same windows but kept only per-window error sums, no quantiles. They are
rerun first, on the table benchmark_measured_history.py read (data/<farm>/processed/eval.parquet,
which differs from the study's table only in the hour of 00:00 on 1 January,
an hour of their first windows' history), and the script stops unless the
absolute error sum of every new median equals the stored one within 1e-9 MW:
the stored forecasts are reproduced, now with their quantiles.

Writes predictions/published_windfm/<split>.parquet (src/study/predictions.py)
and outputs/study/published_windfm.json (provenance, windows per farm and
split, run time, reproduction check).

Usage (from the repository root; about two hours on MPS):
    python scripts/study_published_windfm.py --device mps
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import benchmark_measured_history as ev  # noqa: E402
from model.windfm import WindFMPredictor  # noqa: E402
from src.data import study  # noqa: E402
from src.models.windfm_wrapper import CLIP, MAX_CONTEXT  # noqa: E402
from src.study import predictions  # noqa: E402

METHOD = "published_windfm"
RUNS = [("kelmarsh", "test"), ("penmanshiel", "test"), ("hill_of_towie", "test"), ("hill_of_towie", "confirmation")]
N_SAMPLES, TEMPERATURE, TOP_P = 50, 1.0, 1.0
STORED = {farm: f"outputs/benchmark/{farm}_2024/results_windfm.json" for farm in ("kelmarsh", "penmanshiel")}
TOLERANCE_MW = 1e-9


def table_path(farm: str) -> Path:
    """The hourly table WindFM reads: benchmark_measured_history.py's for the stored farms, else the study's."""
    return ev.DATASET_REGISTRY[farm]["path"] if farm in STORED else study.hourly_path(farm)


def forecast_run(farm: str, split: str, windows: pd.DataFrame, args) -> tuple[np.ndarray, list[float]]:
    """Quantiles (n, 168, 19) in MW of every window of one farm and split, and seconds per window."""
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    model, tokenizer = ev.load_model_and_tokenizer(args.model_path, args.tokenizer_path, args.device)
    predictor = WindFMPredictor(model=model, tokenizer=tokenizer, device=args.device,
                                max_context=MAX_CONTEXT, clip=CLIP)
    hourly = {t: g.set_index("time").sort_index() for t, g in pd.read_parquet(table_path(farm)).groupby("TurbID")}
    out, seconds = [], []
    for turbine, origin in zip(windows["turbine"], windows["origin"]):
        start = time.time()
        rows = hourly[turbine].loc[origin - pd.Timedelta(hours=study.LOOKBACK_HOURS):
                                   origin + pd.Timedelta(hours=study.HORIZON_HOURS - 1)].reset_index()
        if len(rows) != study.LOOKBACK_HOURS + study.HORIZON_HOURS:
            raise ValueError(f"{farm} {turbine} {origin}: window is not complete")
        ctx, gt = rows.iloc[:study.LOOKBACK_HOURS], rows.iloc[study.LOOKBACK_HOURS:]
        _, samples = ev.predict_window(predictor, ctx, gt, study.HORIZON_HOURS, N_SAMPLES, TEMPERATURE, TOP_P)
        out.append(np.quantile(samples, predictions.QUANTILES, axis=1).T)
        seconds.append(time.time() - start)
        print(f"  {farm} {split} {turbine} {origin:%Y-%m-%d %H:%M}: {seconds[-1]:.1f} s", flush=True)
    return np.stack(out), seconds


def reproduction_check(farm: str, windows: pd.DataFrame, values: np.ndarray) -> dict:
    """Largest difference between the absolute error sums (MW, hours 1..h) of
    these medians and those stored by benchmark_measured_history.py, per horizon."""
    stored = {(w["turbine"], pd.Timestamp(w["origin"])): w
              for w in json.loads((PROJECT_ROOT / STORED[farm]).read_text())["windows"][farm]}
    power = {t: g.set_index("time")["power"] for t, g in study.read_hourly(farm).groupby("TurbID")}
    diff = {}
    for (turbine, origin), v in zip(zip(windows["turbine"], windows["origin"]), values):
        y = power[turbine].reindex(pd.date_range(origin, periods=study.HORIZON_HOURS, freq="h")).to_numpy()
        for h in ("24", "48", "72", "168"):
            new = float(np.abs(y[:int(h)] - v[:int(h), 9]).sum())
            diff[h] = max(diff.get(h, 0.0), abs(new - stored[(turbine, origin)][h]["abs_err_sum"]["windfm"]))
    if max(diff.values()) > TOLERANCE_MW:
        raise ValueError(f"{farm}: the stored benchmark_measured_history.py forecasts are not reproduced: {diff}")
    return {"stored": STORED[farm], "n_windows": len(windows), "max_abs_diff_of_abs_err_sum_mw": diff}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--device", default="mps")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--model_path", default=str(PROJECT_ROOT / "models" / "windfm"))
    p.add_argument("--tokenizer_path", default=str(PROJECT_ROOT / "models" / "windfm-tokenizer"))
    args = p.parse_args()

    index = study.read_windows()
    by_split, report, started = {}, {"runs": {}}, time.time()
    for farm, split in RUNS:
        windows = index[(index["farm"] == farm) & (index["split"] == split)].sort_values(["turbine", "origin"])
        values, seconds = forecast_run(farm, split, windows, args)
        report["runs"][f"{farm}/{split}"] = {
            "n_windows": len(windows), "n_windows_with_issued_run": int(windows["nwp_init"].notna().sum()),
            "seconds_per_window_median": round(float(np.median(seconds)), 2),
            "seconds_total": round(float(np.sum(seconds)), 1)}
        if farm in STORED:
            report["runs"][f"{farm}/{split}"]["reproduction_check"] = reproduction_check(farm, windows, values)
        by_split.setdefault(split, []).append((windows, values))

    model_files = sorted(Path(args.model_path).glob("*")) + sorted(Path(args.tokenizer_path).glob("*"))
    outputs = []
    for split, parts in by_split.items():
        windows = pd.concat([w for w, _ in parts], ignore_index=True)[predictions.KEYS]
        meta = {"design": None, "n_samples": N_SAMPLES, "temperature": TEMPERATURE, "top_p": TOP_P,
                "seed": args.seed, "device": args.device}
        outputs.append(predictions.write(METHOD, split, windows, np.concatenate([v for _, v in parts]), meta))
    report = {**study.provenance("scripts/study_published_windfm.py",
                                 [study.WINDOWS_PATH, *(table_path(f) for f in study.FARMS), *model_files],
                                 outputs),
              "method": METHOD, "n_samples": N_SAMPLES, "temperature": TEMPERATURE, "top_p": TOP_P,
              "seed": args.seed, "device": args.device, "torch": torch.__version__,
              "wall_time_seconds": round(time.time() - started, 1), **report}
    study.write_json(study.OUTPUT_DIR / "published_windfm.json", report)
    print("saved outputs/study/published_windfm.json")


if __name__ == "__main__":
    main()
