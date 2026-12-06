#!/usr/bin/env python3
"""Train the post hoc supplementary models of docs/supplementary.md, predict
their windows and record them. Post hoc: run after the 2024 and 2025 windows
were scored once; it changes nothing of the frozen designs.

Every model of MODELS is the chosen configuration of a frozen design (A2,
B2, C1) trained by that design's own code (scripts/study_design_a.py,
study_design_b.py, study_design_c.py, imported and called unchanged), with
one thing changed from outside:

  S_<A2|B2|C1>_seed<k>   the seed (k = 0 is the check that the frozen model
                         comes back; 1 and 2 are S1). A: design_a.SEED (the
                         row draw and random_state); B: design_b.SEED during
                         fine-tuning (torch seed, training order) and the
                         sampling seed; C: tc.fit's seed
  S_A2_no_turbine        S2: A's inputs without the turbine (a variant added to
                         design_a.VARIANTS for the call)
  S_C1_turbine           S2: C1 with a learned turbine embedding
                         (src/study/supplementary.py, TransformerCTurbine,
                         passed to tc.fit as its model builder)
  S_<A2|C1>_issued       S3: trained on the 2024 dense windows with their
                         issued runs only
  S_<A2|C1>_mixed        S3: trained on the 2017-2022 training windows and the
                         2024 dense windows (the leakage guard of
                         supplementary.s3_training_windows)

Those are the laptop's names. The server's run (docs/supplementary.md, Runs
moved to a Linux server) has its own: S_srv_<A2|B2|C1>_seed<k> and
S_srv_A2_no_turbine_seed<k>, k = 0, 1, 2; the smoke run the same with S_smoke_
and k = 0, 1, tiny (SMOKE: A2 with 5 trees per quantile, B2 and C1 one
epoch, B 8 samples per window) and on supplementary.SMOKE_WINDOWS windows per
farm. scripts/supplementary_server.py runs a set end to end.

--model NAME trains one model, saves it to its set's model directory
(models/study/supplementary/, .../server/, .../smoke/), predicts the windows
of its splits into the prediction store (method NAME, which begins with S_)
and writes its record, model_NAME.json in its set's output directory
(outputs/study/supplementary/, .../server/; the smoke run's under its model
directory): configuration, seed, training windows, model and prediction
checksums, command, commit, machine and run times.

--check_prediction_path runs the frozen A2, C1 and B2 model files through
this script's prediction code with seed 0 on the primary test windows and
compares the result with their stored predictions; --compare_seed0 compares
S_<A2|B2|C1>_seed0 with the frozen models (weights, and predictions on the
primary test windows; with --set server or smoke, that set's seed 0 models).
Both write seed0_check.json in the set's output directory and read no measured
power.

A and C run on the CPU with --threads threads (default THREADS; OpenMP, BLAS and
torch are held to it), B on --device (cpu, cuda or mps).

Usage (from the repository root):
    python scripts/supplementary_train.py --check_prediction_path --device mps
    python scripts/supplementary_train.py --model S_srv_B2_seed1 --device cuda --threads 8
    python scripts/supplementary_train.py --compare_seed0 --set server
"""

import argparse
import hashlib
import json
import os
import pickle
import platform
import sys
import time
from contextlib import ExitStack, contextmanager, nullcontext
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from threadpoolctl import threadpool_limits

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_design_a as design_a  # noqa: E402
import study_design_b as design_b  # noqa: E402
import study_design_c as design_c  # noqa: E402
from sklearn import __version__ as sklearn_version  # noqa: E402
from src.data import study  # noqa: E402
from src.study import features, predictions  # noqa: E402
from src.study import supplementary as sp  # noqa: E402
from src.study import transformer_c as tc  # noqa: E402

THREADS = 8
H = study.HORIZON_HOURS
BASE = {"A": "A2", "B": "B2", "C": "C1"}
FROZEN_FILE = {"A": design_a.MODEL_DIR / "A2.pkl", "B": design_b.MODEL_DIR / "B2.pt", "C": design_c.MODEL_DIR / "C1.pt"}
ALL_SPLITS = ("test", "confirmation", "test_dense", "confirmation_dense")
S1_SPLITS = {"A": ALL_SPLITS, "B": ("test", "confirmation"), "C": ALL_SPLITS}
S3_SPLITS = ("confirmation", "confirmation_dense")
A_VARIANTS = {**design_a.VARIANTS, "no_turbine": [c for c in design_a.VARIANTS["full"] if c != "turbine"]}
CHECK = sp.OUTPUT_DIR / "seed0_check.json"


def _spec(experiment: str, design: str, seed: int = 0, variant: str = "full", training: str = "train",
          splits: tuple = ALL_SPLITS) -> dict:
    return {"experiment": experiment, "design": design, "base_configuration": BASE[design], "seed": seed,
            "variant": variant, "training": training, "splits": list(splits)}


def set_models(s: sp.RunSet) -> dict:
    """The default run of a set after the move to the server: A2, B2, C1 and
    A2 without the turbine input, each with every seed of the set."""
    return {**{f"{s.prefix}{BASE[d]}_seed{k}": _spec("S1", d, k, splits=S1_SPLITS[d]) for d in "ABC" for k in s.seeds},
            **{f"{s.prefix}A2_no_turbine_seed{k}": _spec("S2", "A", k, variant="no_turbine") for k in s.seeds}}


MODELS = {
    **{f"S_{BASE[d]}_seed{k}": _spec("seed 0 check" if k == 0 else "S1", d, k, splits=S1_SPLITS[d])
       for d in "ABC" for k in (0, 1, 2)},
    "S_A2_no_turbine": _spec("S2", "A", variant="no_turbine"),
    "S_C1_turbine": _spec("S2", "C", variant="turbine"),
    **{f"S_{BASE[d]}_{t}": _spec("S3", d, training=t, splits=S3_SPLITS) for d in "AC" for t in ("issued", "mixed")},
    **set_models(sp.SETS["server"]),
    **set_models(sp.SETS["smoke"]),
}
SMOKE = {"A2": {"max_iter": 5}, "B2": {"epochs": 1}, "B_samples": 8, "C1": {"epochs": 1}}
TRAINING_SETS = {"train": "the 2017-2022 training windows (analysis weather)",
                 "issued": "the 2024 dense windows of the three farms with their issued runs",
                 "mixed": "the 2017-2022 training windows (analysis) and the 2024 dense windows (issued runs)"}


# ---------------------------------------------------------------------------
# Training windows
# ---------------------------------------------------------------------------

def model_dir(name: str) -> Path:
    """The directory model *name* is saved to (its set's); refuses if a file of
    that model is there already: a supplementary model file is never overwritten."""
    directory = sp.set_of(name).model_dir
    existing = sorted(directory.glob(f"{name}.*"))
    if existing:
        raise FileExistsError(f"{existing[0]} exists; a supplementary model file is never overwritten")
    return directory


def training_windows(training: str, index: pd.DataFrame) -> tuple[pd.DataFrame, dict | None]:
    """The windows a model of training set *training* is trained on, and the S3 guard's report."""
    if training == "train":
        return index[index["split"] == "train"].sort_values(predictions.KEYS).reset_index(drop=True), None
    return sp.s3_training_windows(index, with_analysis=training == "mixed")


def runs_digest(windows: pd.DataFrame) -> dict:
    """The issued-run files that *windows* read, as one checksum of their listing."""
    issued = windows[windows["nwp_init"].notna()]
    paths = sorted({study.run_path(f, i) for f, i in zip(issued["farm"], issued["nwp_init"])})
    listing = "\n".join(f"{p.relative_to(study.PROJECT_ROOT)} {study.md5(p)}" for p in paths)
    return {"files": len(paths), "md5_of_listing": hashlib.md5(listing.encode()).hexdigest(),
            "listing": "'<path> <md5>' of each run file, sorted by path, joined by newlines"}


# ---------------------------------------------------------------------------
# Design A
# ---------------------------------------------------------------------------

def train_a(name: str, spec: dict, windows: pd.DataFrame) -> tuple[list[Path], dict, dict]:
    with sp.swapped(design_a, "SEED", spec["seed"]), sp.swapped(design_a, "VARIANTS", A_VARIANTS):
        models, fit = design_a.fit(windows, spec["variant"], design_a.CONFIGS[spec["base_configuration"]])
    with sp.swapped(design_a, "MODEL_DIR", model_dir(name)):
        path = design_a.save(models, name)
    return [path], fit, {"hyperparameters": design_a.CONFIGS[spec["base_configuration"]],
                         "train_rows": design_a.TRAIN_ROWS, "inputs": A_VARIANTS[spec["variant"]],
                         "sklearn": sklearn_version}


def predict_a(path: Path, windows: pd.DataFrame, variant: str) -> np.ndarray:
    models = pickle.loads(path.read_bytes())
    with sp.swapped(design_a, "VARIANTS", A_VARIANTS):
        return design_a.predict(models, windows, variant)[0]


# ---------------------------------------------------------------------------
# Design C
# ---------------------------------------------------------------------------

def c_training_data(windows: pd.DataFrame, turbine: bool) -> tuple[dict, dict]:
    """design_c.training_data for windows of any split (its residual target
    refuses 2024 windows; S3 trains on them after the S3 guard), with the
    turbine channel appended to the scaled queries if *turbine*."""
    started = time.time()
    query, baseline = design_c.query_inputs(windows, "full")
    history = design_c.history_inputs(windows, "full")
    scaler = design_c.fit_scaler(history, query)
    power = features.window_scada(windows, "target")["power"] / design_c._rated(windows)[:, None]
    query = design_c.scale(query, scaler["query"])
    if turbine:
        query = sp.with_turbine(query, sp.turbine_codes(windows))
    data = {"history": design_c.scale(history, scaler["history"]), "query": query,
            "target": (power - baseline).astype(np.float32)}
    print(f"  inputs of {len(windows)} windows ({time.time() - started:.0f} s)", flush=True)
    return data, scaler


def train_c(name: str, spec: dict, windows: pd.DataFrame) -> tuple[list[Path], dict, dict]:
    turbine = spec["variant"] == "turbine"
    config = {**design_c.setting(spec["base_configuration"]), **({"n_turbines": len(sp.TURBINES)} if turbine else {})}
    data, scaler = c_training_data(windows, turbine)
    with sp.swapped(tc, "build", sp.build_c_turbine) if turbine else nullcontext():
        model, fit, _ = tc.fit(data["history"], data["query"], data["target"], config, spec["seed"])
    del data
    with sp.swapped(design_c, "MODEL_DIR", model_dir(name)):
        path = design_c.save(model.state_dict(), scaler, name, config, spec["variant"])
    extra = {"hyperparameters": config, "history_inputs": design_c.HISTORY,
             "query_inputs": design_c.QUERY + (["turbine (embedding)"] if turbine else []),
             "scaler": scaler, "torch": torch.__version__, "flush_denormal": True}
    return [path], fit, extra


def load_c(path: Path) -> tuple[tc.TransformerC, dict, str]:
    """design_c.load, also for the turbine variant."""
    saved = torch.load(path, map_location="cpu", weights_only=True)
    if saved["history"] != design_c.HISTORY or saved["query"] != design_c.QUERY:
        raise ValueError(f"{path} was trained on other inputs")
    n_h, n_q = len(design_c.HISTORY), len(design_c.QUERY)
    model = (sp.build_c_turbine(n_h, n_q + 1, saved["config"]) if saved["variant"] == "turbine"
             else tc.build(n_h, n_q, saved["config"]))
    model.load_state_dict(saved["state_dict"])
    return model.eval(), saved["scaler"], saved["variant"]


def predict_c(path: Path, windows: pd.DataFrame) -> np.ndarray:
    """design_c.predict, also for the turbine variant."""
    model, scaler, variant = load_c(path)
    history, query, baseline = design_c.model_inputs(windows, "full", scaler)
    if variant == "turbine":
        query = sp.with_turbine(query, sp.turbine_codes(windows))
    return tc.to_power(tc.predict_residuals(model, history, query), baseline, design_c._rated(windows))[0]


# ---------------------------------------------------------------------------
# Design B
# ---------------------------------------------------------------------------

def train_b(name: str, spec: dict, windows: pd.DataFrame, device: str) -> tuple[list[Path], dict, dict]:
    data = design_b.training_data(windows, "full", device)
    with sp.swapped(design_b, "SEED", spec["seed"]):
        model, fit = design_b.fine_tune(data, design_b.CONFIGS[spec["base_configuration"]], device)
    with sp.swapped(design_b, "MODEL_DIR", model_dir(name)):
        path = design_b.save(model, name)
    return [path], fit, {"hyperparameters": {**design_b.CONFIGS[spec["base_configuration"]], **design_b.TRAIN},
                         "forecast_inputs": design_b.FORECAST, "torch": torch.__version__,
                         "sampling": {"n_samples": design_b.N_SAMPLES, "temperature": 1.0, "top_p": 1.0,
                                      "seed": spec["seed"], "windows_per_batch": design_b.SAMPLE_BATCH}}


def predict_b(path: Path, windows: pd.DataFrame, device: str, seed: int) -> np.ndarray:
    """design_b.predict (clipped to [0, rated]) with sampling seed *seed*."""
    model, tokenizer = design_b.load_model(device, path), design_b.load_tokenizer(device)
    hist = design_b.history(windows, "full")
    mean, std = design_b.scaling(hist)
    values = design_b.sample_quantiles(model, tokenizer, hist, design_b.forecast(windows, "full", mean, std),
                                       windows["origin"], device, seed=seed)
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None, None]
    return np.clip(values, 0.0, rated)


# ---------------------------------------------------------------------------
# Modes
# ---------------------------------------------------------------------------

def predict(design: str, path: Path, windows: pd.DataFrame, variant: str, seed: int, device: str) -> np.ndarray:
    if design == "A":
        return predict_a(path, windows, variant)
    if design == "C":
        return predict_c(path, windows)
    return predict_b(path, windows, device, seed)


def training_inputs(design: str) -> list[Path]:
    """The window index, hourly tables, 2017-2023 analysis and turbine curves
    (design_c.training_inputs); for B the published weights instead of the curves."""
    return design_b.training_inputs() if design == "B" else design_c.training_inputs()


@contextmanager
def smoke_settings():
    """The tiny A2, B2 and C1 of the smoke run: their own code with SMOKE's
    fewer trees, epochs and samples."""
    with ExitStack() as stack:
        stack.enter_context(sp.swapped(design_a, "CONFIGS", {**design_a.CONFIGS,
                                                             "A2": {**design_a.CONFIGS["A2"], **SMOKE["A2"]}}))
        stack.enter_context(sp.swapped(design_b, "CONFIGS", {**design_b.CONFIGS,
                                                             "B2": {**design_b.CONFIGS["B2"], **SMOKE["B2"]}}))
        stack.enter_context(sp.swapped(design_b, "N_SAMPLES", SMOKE["B_samples"]))
        stack.enter_context(sp.swapped(design_c, "TRAIN", {**design_c.TRAIN, **SMOKE["C1"]}))
        yield


def hardware(device: str) -> dict:
    """The machine a model was trained on."""
    out = {"system": platform.system(), "machine": platform.machine(), "platform": platform.platform(),
           "cpu_count": os.cpu_count(), "python": platform.python_version(), "torch": torch.__version__}
    if device.startswith("cuda"):
        out.update(cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version(),
                   gpu=torch.cuda.get_device_name(torch.device(device)),
                   matmul_allow_tf32=torch.backends.cuda.matmul.allow_tf32,
                   cudnn_allow_tf32=torch.backends.cudnn.allow_tf32)
    return out


def run_model(name: str, device: str, threads: int = THREADS) -> None:
    smoke = sp.set_of(name).name == "smoke"
    with smoke_settings() if smoke else nullcontext():
        _run_model(name, device, threads, smoke)


def _run_model(name: str, device: str, threads: int, smoke: bool) -> None:
    spec, started = MODELS[name], time.time()
    if sp.record_path(name).exists():
        raise FileExistsError(f"{sp.record_path(name)} exists; each supplementary model is trained once")
    model_dir(name)
    index = study.read_windows()
    windows, guard = training_windows(spec["training"], index)
    if spec["training"] != "train":
        sp.check_s3_training(windows)
    if smoke:
        windows = sp.smoke_subset(windows, sp.SMOKE_WINDOWS["train"])
    print(f"{name}: training on {len(windows)} windows", flush=True)
    design = spec["design"]
    if design == "A":
        paths, fit, extra = train_a(name, spec, windows)
    elif design == "C":
        paths, fit, extra = train_c(name, spec, windows)
    else:
        paths, fit, extra = train_b(name, spec, windows, device)
    trained = time.time()
    preds, predicted = {}, []
    for split in spec["splits"]:
        w = predictions.scored_windows(split, index)
        if smoke:
            w = sp.smoke_subset(w, sp.SMOKE_WINDOWS["scored"])
        t0 = time.time()
        values = predict(design, paths[0], w, spec["variant"], spec["seed"], device)
        out = sp.write_predictions(name, split, w[predictions.KEYS], values,
                                   {"base_design": design, "model_files_md5": md5s(paths), "seed": spec["seed"],
                                    "variant": spec["variant"], "experiment": spec["experiment"]})
        preds[split] = {"file": str(out.relative_to(PROJECT_ROOT)), "md5": study.md5(out), "n_windows": len(w),
                        "seconds": round(time.time() - t0)}
        predicted.append(w)
        print(f"  {split}: {len(w)} windows ({time.time() - t0:.0f} s)", flush=True)
    read = pd.concat([windows, *predicted], ignore_index=True)
    record = {
        **study.provenance("scripts/supplementary_train.py", training_inputs(design),
                           [*paths, *(PROJECT_ROOT / p["file"] for p in preds.values())]),
        "name": name, "set": sp.set_of(name).name, **spec,
        **({"smoke": {**SMOKE, "windows_per_farm": sp.SMOKE_WINDOWS}} if smoke else {}),
        "post_hoc": "docs/supplementary.md: trained after the 2024 and 2025 windows were scored once",
        "training_windows": {"set": spec["training"], "what": TRAINING_SETS[spec["training"]],
                             "n_windows": {f: int(n) for f, n in windows["farm"].value_counts().sort_index().items()},
                             "by_split": {s: int(n) for s, n in windows["split"].value_counts().sort_index().items()},
                             "first_origin": str(windows["origin"].min()),
                             "last_target_hour": str(sp.last_hour(windows).max()), "s3_guard": guard},
        "issued_runs_read": runs_digest(read),
        **extra, "fit": fit, "threads": threads, "device": device if design == "B" else "cpu",
        "hardware": hardware(device if design == "B" else "cpu"),
        "model_files_md5": md5s(paths), "predictions": preds,
        "seconds": {"training": round(trained - started), "predictions": round(time.time() - trained),
                    "total": round(time.time() - started)},
    }
    study.write_json(sp.record_path(name), record)
    print(f"saved {sp.record_path(name).relative_to(PROJECT_ROOT)}", flush=True)


def md5s(paths: list[Path]) -> dict:
    return {str(p.relative_to(PROJECT_ROOT)): study.md5(p) for p in paths}


def write_check(part: str, body: dict, inputs: list[Path], started: float, path: Path = CHECK) -> None:
    report = json.loads(path.read_text()) if path.exists() else {}
    report[part] = {**study.provenance("scripts/supplementary_train.py", inputs, []),
                    "wall_time_seconds": round(time.time() - started), **body}
    study.write_json(path, report)
    print(f"saved {path.relative_to(PROJECT_ROOT)} ({part})")


def difference(a: np.ndarray, b: np.ndarray) -> dict:
    """How far two sets of quantiles (n, 168, 19; MW) are apart."""
    return {"identical": bool(np.array_equal(a, b)), "max_abs_diff_mw": float(np.abs(a - b).max()),
            "mean_abs_diff_mw": float(np.abs(a - b).mean())}


def check_prediction_path(device: str) -> None:
    """The frozen model files through this script's prediction code, seed 0,
    on the primary test windows, against their stored predictions."""
    started = time.time()
    windows = predictions.scored_windows("test")
    body = {"what": ("the frozen model files of A, B and C run through scripts/supplementary_train.py's "
                     "prediction code with seed 0 on the primary test windows, against the stored predictions"),
            "designs": {}}
    for design in "ACB":
        stored_w, stored, _ = predictions.read(design, "test")
        if not stored_w.equals(windows[predictions.KEYS]):
            raise ValueError(f"{design}'s stored test windows are not in the scored order")
        t0 = time.time()
        values = predict(design, FROZEN_FILE[design], windows, "full", 0, device)
        body["designs"][design] = {"model_file": str(FROZEN_FILE[design].relative_to(PROJECT_ROOT)),
                                   "n_windows": len(windows), "seconds": round(time.time() - t0),
                                   **difference(values, stored)}
        print(design, body["designs"][design], flush=True)
    write_check("prediction_path", body, [study.WINDOWS_PATH, *FROZEN_FILE.values(),
                                          *(predictions.path(d, "test") for d in "ABC")], started)


def compare_a(frozen: Path, rerun: Path) -> dict:
    f, r = pickle.loads(frozen.read_bytes()), pickle.loads(rerun.read_bytes())
    trees = [np.array_equal(pf[0].nodes, pr[0].nodes) for mf, mr in zip(f, r)
             for pf, pr in zip(mf._predictors, mr._predictors)]
    thresholds = all(np.array_equal(a, b) for mf, mr in zip(f, r)
                     for a, b in zip(mf._bin_mapper.bin_thresholds_, mr._bin_mapper.bin_thresholds_))
    baseline = all(np.array_equal(mf._baseline_prediction, mr._baseline_prediction) for mf, mr in zip(f, r))
    return {"quantile_models": len(f), "trees": len(trees), "trees_with_identical_nodes": int(sum(trees)),
            "bin_thresholds_identical": thresholds, "baseline_predictions_identical": baseline}


def compare_torch(frozen: Path, rerun: Path, key: str | None) -> dict:
    f = torch.load(frozen, map_location="cpu", weights_only=True)
    r = torch.load(rerun, map_location="cpu", weights_only=True)
    f, r = (f[key], r[key]) if key else (f, r)
    diffs = {k: float((f[k].double() - r[k].double()).abs().max()) for k in f}
    return {"tensors": len(f), "same_keys": set(f) == set(r), "tensors_identical": sum(d == 0 for d in diffs.values()),
            "max_abs_weight_diff": max(diffs.values())}


def compare_seed0(s: sp.RunSet = sp.SETS["laptop"]) -> None:
    """The set's seed 0 models of A2, B2 and C1 against the frozen models:
    weights (if the frozen model file is present) and primary test predictions."""
    started = time.time()
    body = {"what": ("each seed 0 rerun against its frozen model: A every tree's node array, bin thresholds and "
                     "baseline; B and C every weight; all three the file bytes and the primary test predictions"),
            "set": s.name, "designs": {}}
    inputs = []
    for design in "ACB":
        name = f"{s.prefix}{BASE[design]}_seed0"
        rerun = s.model_dir / f"{name}{FROZEN_FILE[design].suffix}"
        frozen = FROZEN_FILE[design] if FROZEN_FILE[design].exists() else None
        weights = (None if frozen is None else compare_a(frozen, rerun) if design == "A"
                   else compare_torch(frozen, rerun, "state_dict" if design == "C" else None))
        stored_w, stored, _ = predictions.read(design, "test")
        again_w, again, _ = predictions.read(name, "test")
        pos = pd.MultiIndex.from_frame(stored_w).get_indexer(pd.MultiIndex.from_frame(again_w))
        body["designs"][design] = {"frozen": str(FROZEN_FILE[design].relative_to(PROJECT_ROOT)),
                                   "rerun": str(rerun.relative_to(PROJECT_ROOT)),
                                   "file_bytes_identical": frozen is not None and study.md5(frozen) == study.md5(rerun),
                                   "weights": weights, "test_windows": len(again_w),
                                   "test_predictions": difference(again, stored[pos])}
        print(design, body["designs"][design], flush=True)
        inputs += [*([frozen] if frozen else []), rerun, predictions.path(design, "test"),
                   predictions.path(name, "test")]
    write_check("training_path", body, inputs, started, s.output_dir / CHECK.name)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--device", default="cpu", help="device of design B: cpu, cuda or mps")
    p.add_argument("--threads", type=int, default=THREADS, help="CPU threads (OpenMP, BLAS, torch)")
    p.add_argument("--set", default="laptop", choices=list(sp.SETS), help="the set --compare_seed0 checks")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--model", choices=list(MODELS))
    mode.add_argument("--check_prediction_path", action="store_true")
    mode.add_argument("--compare_seed0", action="store_true")
    args = p.parse_args()
    if args.device.startswith("cuda") and not torch.cuda.is_available():
        raise SystemExit(f"--device {args.device}: torch {torch.__version__} sees no CUDA device")
    torch.set_num_threads(args.threads)
    torch.set_flush_denormal(True)
    with threadpool_limits(args.threads):
        if args.model:
            run_model(args.model, args.device, args.threads)
        elif args.check_prediction_path:
            check_prediction_path(args.device)
        else:
            compare_seed0(sp.SETS[args.set])


if __name__ == "__main__":
    main()
