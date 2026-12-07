#!/usr/bin/env python3
"""Round 2's experiment T (docs/supplementary.md, Round 2): published WindFM
and the frozen B2 sampled again with the WindFM paper's settings beside the
study's. Post hoc; nothing is trained and no stored prediction changes.

Settings (SETTINGS), each with torch seeded with 0 at the start of a split,
the windows in the scored order and SAMPLE_BATCH windows per batch, from the
study's inputs (240 h of measured history; B also its forecast input):

  t1    50 samples at temperature 1, top-p 1 (the study's setting): their
        quantiles (method ..._median) and their mean (..._mean)
  mae   20 samples at temperature 0.6, top-p 0.9: their mean (..._mae)
  rmse  20 samples at temperature 0.9, top-p 0.9: their mean (..._rmse)

A mean is stored as a point forecast (all 19 columns equal). Published
WindFM's values are not clipped (the published procedure); B's are clipped
to [0, rated], as B's are. Top-k is off.

The sampler is design B's cached sampler (src/study/windfm_b.py) with every
coarse and fine token drawn by the released sample_from_logits (sample_tp);
at temperature 1 and top-p 1 it draws what windfm_b.sample draws.

--check compares it with the released auto_regressive_inference on the
published weights, before any sampling: the first CHECK_WINDOWS test windows
of each farm in the published run's order (design_b.published_order), one
window per batch, torch seeded with 0 at the start of each farm, in each
setting; a window is reproduced if every sample of the power channel agrees
within 1e-4 MW. If at least GATE of the windows are reproduced in every
setting, published WindFM is sampled with the cached sampler on every window;
otherwise with the released sampler on VALIDATION_SUBSET random validation
windows (numpy default_rng(0)) and on every test and Hill of Towie 2025
window. B is always sampled with the cached sampler. Writes
sampler_check.json in the set's output directory.

--run JOB makes one sampling run (jobs(): <prefix>T_<pub|B2>_<t1|mae|rmse>)
on the validation, primary test and Hill of Towie 2025 windows, stores each
method's predictions in the prediction store and writes a record per method
(model_<method>.json, as scripts/supplementary_train.py's), so that
scripts/supplementary_r2_score.py accepts them only after check_record.

The smoke set (smoke2) runs the same on supplementary.SMOKE_WINDOWS windows
per farm with SMOKE_SAMPLES samples and one check window per farm.

Usage (from the repository root):
    python scripts/supplementary_r2_sample.py --check --set server2 --device cuda
    python scripts/supplementary_r2_sample.py --run S_r2_T_B2_mae --device cuda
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

import study_design_b as design_b  # noqa: E402
import supplementary_train as st  # noqa: E402
from model.windfm import auto_regressive_inference, sample_from_logits  # noqa: E402
from src.data import study  # noqa: E402
from src.study import predictions  # noqa: E402
from src.study import supplementary as sp  # noqa: E402
from src.study import windfm_b as wb  # noqa: E402

SETTINGS = {"t1": {"n_samples": 50, "temperature": 1.0, "top_p": 1.0, "points": ["median", "mean"]},
            "mae": {"n_samples": 20, "temperature": 0.6, "top_p": 0.9, "points": ["mae"]},
            "rmse": {"n_samples": 20, "temperature": 0.9, "top_p": 0.9, "points": ["rmse"]}}
REASONS = {"t1": "the study's setting, sampled again; median and mean of the same samples",
           "mae": "the WindFM paper's setting for MAE (mean of 20 samples, temperature 0.6, top-p 0.9)",
           "rmse": ("the WindFM paper's temperature for RMSE (0.9); top-p 0.9 and 20 samples assumed, as the "
                    "paper gives neither for RMSE")}
MODELS_T = {"pub": "published WindFM, forecast input at zero, not clipped",
            "B2": "the frozen B2 (models/study/B/B2.pt), clipped to [0, rated]"}
T_SPLITS = ("validation", "test", "confirmation")
SAMPLE_BATCH = design_b.SAMPLE_BATCH
SEED = 0
CHECK_WINDOWS = 15  # per farm
CHECK_FARMS = ("kelmarsh", "penmanshiel", "hill_of_towie")
GATE = 41  # of 45 windows reproduced in every setting
REPRODUCED_MW = 1e-4
VALIDATION_SUBSET = 300
SMOKE_SAMPLES = {"t1": 8, "mae": 4, "rmse": 4}
SMOKE_CHECK_WINDOWS = 1
MODEL_FILES = ("config.json", "model.safetensors")


def jobs(s: sp.RunSet) -> dict:
    """The sampling runs of set *s*: job name -> model, setting and the methods it stores."""
    return {f"{s.prefix}T_{m}_{k}": {"model": m, "setting": k,
                                     "methods": [f"{s.prefix}T_{m}_{point}" for point in v["points"]]}
            for m in MODELS_T for k, v in SETTINGS.items()}


def check_path(s: sp.RunSet) -> Path:
    return s.output_dir / "sampler_check.json"


def smoke(s: sp.RunSet) -> bool:
    return s.name in sp.SMOKE_SETS


def n_samples(s: sp.RunSet, setting: str) -> int:
    return SMOKE_SAMPLES[setting] if smoke(s) else SETTINGS[setting]["n_samples"]


def model_files(model: str) -> list[Path]:
    """The files a model of T loads: the published weights and tokenizer, and B2's weights."""
    files = [design_b.PUBLISHED_MODEL / f for f in MODEL_FILES] + [design_b.PUBLISHED_TOKENIZER / f for f in MODEL_FILES]
    return files + ([st.FROZEN_FILE["B"]] if model == "B2" else [])


# ---------------------------------------------------------------------------
# Samplers
# ---------------------------------------------------------------------------

@torch.no_grad()
def sample_tp(model: wb.ForecastWindFM, tokenizer, x, stamp, cov, mask, n: int, temperature: float = 1.0,
              top_p: float = 1.0, decode_chunk: int = 200) -> torch.Tensor:
    """windfm_b.sample with WindFM's temperature and top-p (top-k off): each
    coarse and fine token drawn by the released sample_from_logits, as
    auto_regressive_inference draws them. Returns the decoded normalised
    series (windows, n, T - C, 6) of the sampled hours."""
    windows, c, _ = x.shape
    total = stamp.shape[1]
    s1, s2 = wb.tokens(tokenizer, x)
    dec = wb.CachedDecoder(model, s1, s2, stamp, cov, mask, n)
    seq1 = torch.zeros(windows * n, total, dtype=s1.dtype, device=x.device)
    seq2 = torch.zeros_like(seq1)
    seq1[:, :c], seq2[:, :c] = s1.repeat_interleave(n, 0), s2.repeat_interleave(n, 0)
    for p in range(c, total):
        t1 = sample_from_logits(dec.coarse_logits(), temperature, top_k=0, top_p=top_p)[:, 0]
        t2 = sample_from_logits(dec.fine_logits(t1), temperature, top_k=0, top_p=top_p)[:, 0]
        seq1[:, p], seq2[:, p] = t1, t2
        if p < total - 1:
            dec.append(t1, t2)
    z = torch.cat([tokenizer.decode([seq1[i:i + decode_chunk], seq2[i:i + decode_chunk]], half=True)
                   for i in range(0, len(seq1), decode_chunk)])
    return z[:, c:].reshape(windows, n, total - c, -1)


def released_one(model: wb.ForecastWindFM, tokenizer, x, stamp, n: int, temperature: float, top_p: float) -> np.ndarray:
    """The released auto_regressive_inference on one window (x (1, C, 6)
    normalised, stamp (1, L, 5)), the published model only: (1, n, H, 6)."""
    c = x.shape[1]
    z = auto_regressive_inference(tokenizer, model.base, x, stamp[:, :c], stamp[:, c:], 512, design_b.H,
                                  clip=wb.CLIP, T=temperature, top_k=0, top_p=top_p, sample_count=n)
    return z[:, :, -design_b.H:]


def power_samples(model, tokenizer, hist: np.ndarray, cov: np.ndarray, origins: pd.Series, device: str, n: int,
                  temperature: float, top_p: float, sampler: str = "cached", batch: int = SAMPLE_BATCH,
                  seed: int = SEED) -> np.ndarray:
    """Samples of the power channel (windows, n, 168) in MW, torch seeded
    with *seed* first; *batch* windows per call of the cached sampler, one
    window per call of the released one (the published model only)."""
    mean, std = design_b.scaling(hist)
    x, stamp = design_b.normalise(hist, mean, std), design_b.stamps(origins)
    torch.manual_seed(seed)
    out = np.empty((len(hist), n, design_b.H))
    step = batch if sampler == "cached" else 1
    for i in range(0, len(hist), step):
        sl = slice(i, i + step)
        xs, ss = torch.from_numpy(x[sl]).to(device), torch.from_numpy(stamp[sl]).to(device)
        if sampler == "cached":
            m = len(x[sl])
            z = sample_tp(model, tokenizer, xs, ss, torch.from_numpy(cov[sl]).to(device),
                          torch.from_numpy(design_b.MASK).to(device).expand(m, design_b.L), n, temperature, top_p)
            z = z[..., wb.POWER].cpu().numpy()
        else:
            z = released_one(model, tokenizer, xs, ss, n, temperature, top_p)[..., wb.POWER]
        out[sl] = z * (std[sl, None, None, wb.POWER] + wb.EPS) + mean[sl, None, None, wb.POWER]
    return out


def points(samples: np.ndarray, setting: str) -> dict[str, np.ndarray]:
    """The stored values (windows, 168, 19) of a setting's methods: the 19
    quantiles of the samples, and their mean in every column."""
    out = {}
    for point in SETTINGS[setting]["points"]:
        if point == "median":
            out[point] = np.quantile(samples, predictions.QUANTILES, axis=1).transpose(1, 2, 0)
        else:
            out[point] = np.repeat(samples.mean(axis=1)[:, :, None], len(predictions.QUANTILES), axis=2)
    return out


# ---------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------

def check_windows(s: sp.RunSet, index: pd.DataFrame) -> pd.DataFrame:
    per_farm = SMOKE_CHECK_WINDOWS if smoke(s) else CHECK_WINDOWS
    return pd.concat([design_b.published_order(index, f).head(per_farm) for f in CHECK_FARMS], ignore_index=True)


def check(s: sp.RunSet, device: str) -> None:
    """The cached sampler with temperature and top-p against the released
    one, published weights, each setting; writes sampler_check.json."""
    started = time.time()
    path = check_path(s)
    if path.exists():
        raise FileExistsError(f"{path} exists; the sampler check is made once")
    index = study.read_windows()
    windows = check_windows(s, index)
    hist = design_b.history(windows, "full")
    zero = np.zeros((len(windows), design_b.L, len(design_b.FORECAST)), dtype=np.float32)
    model, tokenizer = design_b.load_model(device), design_b.load_tokenizer(device)
    settings = {}
    for setting, v in SETTINGS.items():
        n = n_samples(s, setting)
        got, seconds = {}, {}
        for sampler in ("cached", "released"):
            got[sampler] = np.empty((len(windows), n, design_b.H))
            t0 = time.time()
            for farm in CHECK_FARMS:  # seeded at the start of each farm, as the published run was
                rows = (windows["farm"] == farm).to_numpy()
                got[sampler][rows] = power_samples(model, tokenizer, hist[rows], zero[rows], windows["origin"][rows],
                                                   device, n, v["temperature"], v["top_p"], sampler, batch=1)
            seconds[sampler] = round((time.time() - t0) / len(windows), 3)
        diff = np.abs(got["cached"] - got["released"]).max(axis=(1, 2))
        settings[setting] = {"n_samples": n, "temperature": v["temperature"], "top_p": v["top_p"],
                             "windows": len(windows), "reproduced": int((diff < REPRODUCED_MW).sum()),
                             "max_abs_diff_mw_by_window": [float(d) for d in diff],
                             "seconds_per_window": seconds}
        print(setting, {k: settings[setting][k] for k in ("reproduced", "windows", "seconds_per_window")}, flush=True)
    gate = GATE if not smoke(s) else len(windows) - 1
    passed = all(v["reproduced"] >= gate for v in settings.values())
    body = {"what": ("the cached sampler with the released sample_from_logits against the released "
                     "auto_regressive_inference, published weights, one window per batch, torch seeded with 0 at "
                     "the start of each farm, windows in the published run's order; histories from the study's "
                     "hourly tables"),
            "device": device, "torch": torch.__version__,
            "rule": f"published WindFM is sampled with the cached sampler if at least {gate} of the "
                    f"{len(windows)} windows are reproduced (every sample within {REPRODUCED_MW} MW) in every setting",
            "gate": gate, "settings": settings, "passed": passed,
            "published_sampler": "cached" if passed else "released",
            "windows": windows[predictions.KEYS].astype(str).to_dict("list"),
            "wall_time_seconds": round(time.time() - started)}
    study.write_json(path, {**study.provenance("scripts/supplementary_r2_sample.py",
                                               [study.WINDOWS_PATH, *model_files("pub")], []), **body})
    print(f"saved {path.name}: published WindFM through the {body['published_sampler']} sampler", flush=True)


def published_sampler(s: sp.RunSet) -> str:
    path = check_path(s)
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing: run --check first")
    return json.loads(path.read_text())["published_sampler"]


def validation_subset(windows: pd.DataFrame) -> pd.DataFrame:
    """VALIDATION_SUBSET of the scored validation windows drawn with numpy's default_rng(0), in scored order."""
    rows = np.sort(np.random.default_rng(SEED).choice(len(windows), min(VALIDATION_SUBSET, len(windows)), replace=False))
    return windows.iloc[rows].reset_index(drop=True)


# ---------------------------------------------------------------------------
# A sampling run
# ---------------------------------------------------------------------------

def run(job: str, device: str, threads: int, jobs_at_once: dict | None = None) -> None:
    started = time.time()
    s = sp.set_of(job)
    spec = jobs(s)[job]
    model_name, setting, methods = spec["model"], spec["setting"], spec["methods"]
    for m in methods:
        if sp.record_path(m).exists():
            raise FileExistsError(f"{sp.record_path(m)} exists; each sampling run is made once")
    sampler = published_sampler(s) if model_name == "pub" else "cached"
    v, n = SETTINGS[setting], n_samples(s, setting)
    model = design_b.load_model(device, st.FROZEN_FILE["B"] if model_name == "B2" else None)
    tokenizer = design_b.load_tokenizer(device)
    files = model_files(model_name)
    index = study.read_windows()
    preds = {m: {} for m in methods}
    facts = {}
    for split in T_SPLITS:
        w = predictions.scored_windows(split, index)
        if smoke(s):
            w = sp.smoke_subset(w, sp.SMOKE_WINDOWS["scored"])
        if sampler == "released" and split == "validation":
            w = validation_subset(w)
        t0 = time.time()
        hist = design_b.history(w, "full")
        mean, std = design_b.scaling(hist)
        cov = (design_b.forecast(w, "full", mean, std) if model_name == "B2"
               else np.zeros((len(w), design_b.L, len(design_b.FORECAST)), dtype=np.float32))
        samples = power_samples(model, tokenizer, hist, cov, w["origin"], device, n, v["temperature"], v["top_p"],
                                sampler)
        rated = w["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None, None]
        facts[split] = {"n_windows": len(w), "seconds": round(time.time() - t0),
                        "samples_below_0": float((samples < 0).mean()),
                        "samples_above_rated": float((samples > rated).mean())}
        for point, values in points(samples, setting).items():
            m = f"{s.prefix}T_{model_name}_{point}"
            if model_name == "B2":
                values = np.clip(values, 0.0, rated)
            out = sp.write_predictions(m, split, w[predictions.KEYS], values,
                                       {"base_design": "B", "model_files_md5": st.md5s(files), "seed": SEED,
                                        "variant": "full", "experiment": "T"})
            preds[m][split] = {"file": str(out.relative_to(PROJECT_ROOT)), "md5": study.md5(out), "n_windows": len(w),
                               "seconds": facts[split]["seconds"]}
        print(f"  {split}: {len(w)} windows ({time.time() - t0:.0f} s)", flush=True)
    for point, m in zip(v["points"], methods):
        record = {
            **study.provenance("scripts/supplementary_r2_sample.py",
                               [study.WINDOWS_PATH, *files, *([check_path(s)] if model_name == "pub" else [])],
                               [PROJECT_ROOT / p["file"] for p in preds[m].values()]),
            "name": m, "set": s.name, "job": job, "experiment": "T", "design": "B", "model": model_name,
            "what": MODELS_T[model_name],
            "post_hoc": "docs/supplementary.md, Round 2: sampled after the 2024 and 2025 windows were scored once",
            "sampling": {"setting": setting, "reason": REASONS[setting], "n_samples": n,
                         "temperature": v["temperature"], "top_p": v["top_p"], "top_k": 0, "seed": SEED,
                         "windows_per_batch": SAMPLE_BATCH if sampler == "cached" else 1, "sampler": sampler,
                         "point": "the 19 quantiles of the samples" if point == "median" else
                         "the mean of the samples, in all 19 columns",
                         "clipped_to_0_rated": model_name == "B2"},
            **({"smoke": {"samples": SMOKE_SAMPLES, "windows_per_farm": sp.SMOKE_WINDOWS}} if smoke(s) else {}),
            "validation_windows": ("all scored" if sampler == "cached" else
                                   f"{VALIDATION_SUBSET} drawn with numpy default_rng({SEED}) from the scored windows"),
            "runs": facts, "threads": threads, "device": device, "hardware": st.hardware(device),
            "jobs_at_once": jobs_at_once, "peak_memory_mb": st.peak_memory(device),
            "model_files_md5": st.md5s(files), "predictions": preds[m],
            "seconds": {"total": round(time.time() - started)},
        }
        study.write_json(sp.record_path(m), record)
        print(f"saved {sp.record_path(m).name}", flush=True)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--device", default="cpu", help="cpu, cuda or mps")
    p.add_argument("--threads", type=int, default=st.THREADS, help="CPU threads (OpenMP, BLAS, torch)")
    p.add_argument("--set", default="server2", choices=["server2", "smoke2"], help="the set --check works for")
    p.add_argument("--cpu_jobs", type=int, help="CPU processes run at once (recorded)")
    p.add_argument("--gpu_jobs", type=int, help="GPU processes run at once (recorded)")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--run", choices=[j for name in ("server2", "smoke2") for j in jobs(sp.SETS[name])])
    args = p.parse_args()
    if args.device.startswith("cuda") and not torch.cuda.is_available():
        raise SystemExit(f"--device {args.device}: torch {torch.__version__} sees no CUDA device")
    torch.set_num_threads(args.threads)
    torch.set_flush_denormal(True)
    with st.threadpool_limits(args.threads):
        if args.check:
            check(sp.SETS[args.set], args.device)
        else:
            run(args.run, args.device, args.threads, {"cpu_jobs": args.cpu_jobs, "gpu_jobs": args.gpu_jobs})


if __name__ == "__main__":
    main()
