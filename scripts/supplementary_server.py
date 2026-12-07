#!/usr/bin/env python3
"""Run the supplementary experiments of docs/supplementary.md on one machine,
end to end and resumably: the server's run (What was run, and where).

Steps (--steps, all by default, in this order):

  check    the files the run reads are present, the repository is a git
           checkout (the study's freeze guard reads the frozen designs'
           committed configurations), --device works, and the installed
           packages are those of requirements-lock.txt (a difference is
           reported, not refused)
  train    every model of the set (supplementary_train.set_models: A2, B2, C1
           and A2 without the turbine input, each seed), one
           scripts/supplementary_train.py process per model: the B models one
           after another on --device, the A and C models on the CPU,
           --cpu_jobs at a time, alongside; --threads CPU threads per process;
           a log per model in <output dir>/logs/. A model whose record exists
           is skipped; one without a record has its partial files (model file,
           predictions) removed and is trained from the start, so the command
           can be repeated after an interruption. A failed model is reported,
           not retried; the steps after train then do not run.
  seed0    the set's seed 0 models against the frozen models
           (supplementary_train.py --compare_seed0)
  score    scripts/supplementary_score.py, once (skipped if its files exist)
  tables   scripts/supplementary_tables.py --write: tables.md in the output
           directory and the results section of docs/supplementary.md

--smoke runs the same chain on the smoke set: tiny A2, B2, C1 and A2 without
turbine, seeds 0 and 1, trained on 8 windows per farm and predicting 3 per
farm of every split, in a few minutes. It first deletes the previous smoke
run (models/study/supplementary/smoke/, git-ignored, which holds all its
files, and its prediction-store entries S_smoke_*), and leaves
docs/supplementary.md alone (it updates a copy in the smoke directory).

Output directories: models in models/study/supplementary/server/, records,
check, score files, tables and logs in outputs/study/supplementary/server/,
predictions in the store under S_srv_* (data/study/processed/predictions/).

--set server2 runs round 2 (docs/supplementary.md, Round 2) with its own steps
(STEPS2, all by default, in this order):

  check    every input of round 2 is present (round 1's inputs, the 2023
           validation predictions of A2, B2, C1, the fitted curve and
           published WindFM, published WindFM's 2024 and 2025 predictions,
           the frozen B2, and round 1's server models, records and
           predictions), else stops with the full list of what is missing
           (also written to logs/missing_inputs.txt); git checkout, device
           and package versions as above
  index    the random-hour training windows (supplementary_train.py
           --random_hours_index), skipped if their record exists
  train    every round 2 model (supplementary_train.round2_models): H, F and
           the fixed-hour prediction runs of round 1's models
  sample   the sampler check and the sampling runs of T
           (scripts/supplementary_r2_sample.py)
  score    scripts/supplementary_r2_score.py, once (skipped if all its files
           exist; an incomplete set of them is removed and scored again)
  tables   scripts/supplementary_r2_tables.py --write: tables.md and the
           round 2 results section of docs/supplementary.md

train and sample run together: the B models, the sampler check and the
sampling runs one after another on --device (a single queue, which also keeps
the check before the runs that need it), the A and C models and prediction
runs on the CPU, --cpu_jobs at a time, alongside. A job whose records exist
is skipped; an interrupted one has its partial files (model file,
predictions, records of a sampling run that wrote some of them) removed and
is run from the start. Every record states --threads and the processes run
at once. With --smoke (set smoke2: S_smoke2_*, tiny, seeds 0 and 1) the
index step first deletes the previous smoke runs of both rounds, and the
train step first trains round 1's smoke models, which round 2's fixed-hour
runs read. Outputs of server2: models and the random-hour index in
models/study/supplementary/server2/; records, checks, score files, tables and
logs in outputs/study/supplementary/server2/; predictions under S_r2_*.

No step compares commits: records name the commit they ran at, and the
checks compare files by MD5 and tracked files with HEAD only.

Usage (from the repository root):
    python scripts/supplementary_server.py --smoke --device cuda --threads 4 --cpu_jobs 2
    python scripts/supplementary_server.py --device cuda --threads 4 --cpu_jobs 6
    (after an interruption: the same command again)
    python scripts/supplementary_server.py --steps tables
    python scripts/supplementary_server.py --set server2 --smoke --device cuda --threads 4 --cpu_jobs 2
    python scripts/supplementary_server.py --set server2 --device cuda --threads 4 --cpu_jobs 8
    python scripts/supplementary_server.py --set server2 --steps tables
"""

import argparse
import importlib.metadata
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from src.data import study  # noqa: E402
from src.study import predictions  # noqa: E402
from src.study import supplementary as sp  # noqa: E402

STEPS = ["check", "train", "seed0", "score", "tables"]
STEPS2 = ["check", "index", "train", "sample", "score", "tables"]
SPLITS = ["test", "confirmation", "test_dense", "confirmation_dense"]
FROZEN_PREDICTIONS = ["A", "B", "C", "nwp_fitted"]
FROZEN_MODELS = ["models/study/A/A2.pkl", "models/study/B/B2.pt", "models/study/C/C1.pt"]  # for the weights only
THREAD_VARIABLES = ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"]
LOCK = PROJECT_ROOT / "requirements-lock.txt"
_print_lock = threading.Lock()


def rel(path: Path) -> Path:
    """*path* from the repository root, when it lies inside it."""
    return path.relative_to(PROJECT_ROOT) if path.is_relative_to(PROJECT_ROOT) else path


def say(message: str) -> None:
    with _print_lock:
        print(f"{time.strftime('%H:%M:%S')} {message}", flush=True)


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------

def required_paths() -> list[Path]:
    """The files and directories the run reads, beyond the repository's tracked files."""
    root = study.PROJECT_ROOT
    paths = [root / "WindFM" / "model", root / "models" / "windfm", root / "models" / "windfm-tokenizer",
             study.WINDOWS_PATH, *(study.hourly_path(f) for f in study.FARMS),
             *(study.analysis_path(f, y) for f in study.FARMS for y in study.FARMS[f]["years"]
               if y < study.ANALYSIS_INPUT_END.year)]
    for m in FROZEN_PREDICTIONS:
        for split in SPLITS:
            paths += [predictions.path(m, split), predictions.path(m, split).with_suffix(".json")]
    return paths


def issued_runs() -> list[Path]:
    """The issued weather runs of every window the run predicts or scores."""
    index = study.read_windows()
    w = index[index["split"].isin(SPLITS) & index["nwp_init"].notna()]
    return sorted({study.run_path(f, i) for f, i in zip(w["farm"], w["nwp_init"])})


def versions() -> list[str]:
    """Differences between the installed packages and requirements-lock.txt."""
    out = []
    for line in LOCK.read_text().splitlines():
        line = line.split("#")[0].strip()
        if "==" not in line:
            continue
        name, wanted = line.split("==")
        try:
            have = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            have = "not installed"
        if have.split("+")[0] != wanted:
            out.append(f"{name}: {have} (requirements-lock.txt: {wanted})")
    return out


def required_paths2(s: sp.RunSet) -> list[Path]:
    """What round 2 reads beyond round 1's inputs: the 2023 validation
    predictions it scores beside its models, published WindFM's 2024 and 2025
    predictions, the frozen B2 (sampled by T), and (server2) round 1's model
    files, records and predictions."""
    import supplementary_train as st
    paths = []
    for m, splits in {**{m: ["validation"] for m in ("A2", "B2", "C1", "nwp_fitted")},
                      "published_windfm": ["validation", "test", "confirmation"]}.items():
        for split in splits:
            paths += [predictions.path(m, split), predictions.path(m, split).with_suffix(".json")]
    paths.append(st.FROZEN_FILE["B"])
    if s.name in sp.SMOKE_SETS:  # round 1's smoke models are trained by the smoke run itself
        return paths
    for name, spec in st.round2_models(s).items():
        if spec["training"] != "fixed_hours":
            continue
        source = spec["trained_model"]
        record = sp.record_path(source)
        paths.append(record)
        if record.exists():
            paths += [PROJECT_ROOT / f for f in json.loads(record.read_text())["model_files_md5"]]
        paths += [predictions.path(source, split) for split in st.MODELS[source]["splits"]]
    return paths


def check(device: str, s: sp.RunSet | None = None) -> None:
    runs = issued_runs()
    missing = [p for p in [*required_paths(), *(required_paths2(s) if s else []), *runs] if not p.exists()]
    if missing and s is not None:
        listing = s.output_dir / "logs" / "missing_inputs.txt"
        listing.parent.mkdir(parents=True, exist_ok=True)
        listing.write_text("".join(f"{rel(p)}\n" for p in missing))
        shown = "\n  ".join(str(rel(p)) for p in missing[:50])
        raise SystemExit(f"{len(missing)} input files are missing:\n  {shown}"
                         + (f"\n  ... (all {len(missing)} in {rel(listing)})" if len(missing) > 50 else ""))
    if missing:
        listing = "\n  ".join(str(rel(p)) for p in missing[:20])
        raise SystemExit(f"{len(missing)} input files are missing, for example:\n  {listing}")
    git = subprocess.run(["git", "ls-files", "--error-unmatch", "outputs/study/frozen/A.json"], cwd=PROJECT_ROOT,
                         capture_output=True)
    if git.returncode != 0:
        raise SystemExit("not a git checkout of the repository: the study's freeze guard needs git and the "
                         "committed outputs/study/frozen/*.json")
    import torch
    if device.startswith("cuda") and not torch.cuda.is_available():
        raise SystemExit(f"--device {device}: torch {torch.__version__} sees no CUDA device")
    if device == "mps" and not torch.backends.mps.is_available():
        raise SystemExit("--device mps: not available")
    absent = [m for m in FROZEN_MODELS if not (PROJECT_ROOT / m).exists()]
    for line in versions():
        say(f"version differs: {line}")
    say(f"check: inputs present ({len(runs)} issued runs), git checkout, device {device}"
        + (f" ({torch.cuda.get_device_name(torch.device(device))})" if device.startswith("cuda") else "")
        + (f"; frozen model files absent, weights not compared: {absent}" if absent else ""))


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------

def partial_files(name: str) -> list[Path]:
    """What an interrupted training of *name* may have left: its model file and prediction directory."""
    s = sp.set_of(name)
    return [*s.model_dir.glob(f"{name}.*"), predictions.PREDICTIONS_DIR / name]


def remove(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def train_one(name: str, device: str, threads: int, logs: Path) -> tuple[str, int, float]:
    """One supplementary_train.py process for model *name*; (name, exit code, minutes)."""
    for p in partial_files(name):
        if p.exists():
            say(f"{name}: removing partial {rel(p)}")
            remove(p)
    env = {**os.environ, **{v: str(threads) for v in THREAD_VARIABLES}, "PYTHONDONTWRITEBYTECODE": "1"}
    log = logs / f"{name}.log"
    say(f"start {name} (device {device}, {threads} threads; log {rel(log)})")
    started = time.time()
    with log.open("w") as out:
        code = subprocess.run([sys.executable, "-B", "scripts/supplementary_train.py", "--model", name,
                               "--device", device, "--threads", str(threads)],
                              cwd=PROJECT_ROOT, env=env, stdout=out, stderr=subprocess.STDOUT).returncode
    minutes = (time.time() - started) / 60
    say(f"{'done' if code == 0 else f'FAILED (exit {code})'} {name} after {minutes:.0f} min")
    return name, code, minutes


def recorded(name: str) -> bool:
    """Whether *name* has a complete record (one cut short while being written is removed)."""
    path = sp.record_path(name)
    if not path.exists():
        return False
    try:
        json.loads(path.read_text())
        return True
    except json.JSONDecodeError:
        say(f"{name}: removing its incomplete record")
        path.unlink()
        return False


def train(s: sp.RunSet, device: str, threads: int, cpu_jobs: int) -> list[str]:
    """Train every model of the set without a record; the names that failed. The B models run one after
    another on *device*, alongside the CPU pool; with device cpu they join the pool."""
    import supplementary_train as st
    todo = [n for n in st.set_models(s) if not recorded(n)]
    done = [n for n in st.set_models(s) if n not in todo]
    if done:
        say(f"recorded already, skipped: {', '.join(done)}")
    gpu = [n for n in todo if st.MODELS[n]["design"] == "B" and device != "cpu"]
    cpu = sorted((n for n in todo if n not in gpu), key=lambda n: (st.MODELS[n]["seed"], n))
    logs = s.output_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    failed = []

    def gpu_queue() -> None:
        for n in gpu:
            if train_one(n, device, threads, logs)[1] != 0:
                failed.append(n)

    queue = threading.Thread(target=gpu_queue)
    queue.start()
    with ThreadPoolExecutor(cpu_jobs) as pool:
        for n, code, _ in pool.map(lambda n: train_one(n, "cpu", threads, logs), cpu):
            if code != 0:
                failed.append(n)
    queue.join()
    return failed


# ---------------------------------------------------------------------------
# After training
# ---------------------------------------------------------------------------

def run(args: list[str], threads: int, log: Path) -> None:
    env = {**os.environ, **{v: str(threads) for v in THREAD_VARIABLES}, "PYTHONDONTWRITEBYTECODE": "1"}
    say(f"run {' '.join(args)} (log {rel(log)})")
    with log.open("w") as out:
        code = subprocess.run([sys.executable, "-B", *args], cwd=PROJECT_ROOT, env=env, stdout=out,
                              stderr=subprocess.STDOUT).returncode
    if code != 0:
        raise SystemExit(f"{args[0]} failed (exit {code}); see {rel(log)}")


def clean_smoke(names: tuple = ("smoke",)) -> None:
    for name in names:
        s = sp.SETS[name]
        for p in [s.model_dir, *predictions.PREDICTIONS_DIR.glob(f"{s.prefix}*")]:
            if p.exists():
                say(f"smoke: removing the previous {rel(p)}")
                remove(p)


# ---------------------------------------------------------------------------
# Round 2
# ---------------------------------------------------------------------------

SAMPLER_CHECK = "sampler_check"


def job_kind(name: str, s: sp.RunSet) -> str:
    import supplementary_r2_sample as r2s
    return "check" if name == SAMPLER_CHECK else "sample" if name in r2s.jobs(s) else "model"


def job_records(name: str, s: sp.RunSet) -> list[Path]:
    """The files whose presence means job *name* is done."""
    import supplementary_r2_sample as r2s
    kind = job_kind(name, s)
    if kind == "check":
        return [r2s.check_path(s)]
    if kind == "sample":
        return [sp.record_path(m) for m in r2s.jobs(s)[name]["methods"]]
    return [sp.record_path(name)]


def job_done(name: str, s: sp.RunSet) -> bool:
    """Whether every record of job *name* exists and is complete JSON."""
    for path in job_records(name, s):
        if not path.exists():
            return False
        try:
            json.loads(path.read_text())
        except json.JSONDecodeError:
            return False
    return True


def job_partial(name: str, s: sp.RunSet) -> list[Path]:
    """What an interrupted job *name* may have left: its records, model file and predictions."""
    import supplementary_r2_sample as r2s
    kind = job_kind(name, s)
    if kind == "sample":
        methods = r2s.jobs(s)[name]["methods"]
        return [*job_records(name, s), *(predictions.PREDICTIONS_DIR / m for m in methods)]
    if kind == "model":
        return [*job_records(name, s), *partial_files(name)]
    return job_records(name, s)


def job_command(name: str, s: sp.RunSet) -> list[str]:
    kind = job_kind(name, s)
    if kind == "check":
        return ["scripts/supplementary_r2_sample.py", "--check", "--set", s.name]
    if kind == "sample":
        return ["scripts/supplementary_r2_sample.py", "--run", name]
    return ["scripts/supplementary_train.py", "--model", name]


def run_job(name: str, s: sp.RunSet, device: str, threads: int, logs: Path, jobs: dict) -> tuple[str, int, float]:
    """One process for round 2 job *name* after removing what an interrupted run of it left; (name, exit, minutes)."""
    for p in job_partial(name, s):
        if p.exists():
            say(f"{name}: removing partial {rel(p)}")
            remove(p)
    env = {**os.environ, **{v: str(threads) for v in THREAD_VARIABLES}, "PYTHONDONTWRITEBYTECODE": "1"}
    log = logs / f"{name}.log"
    say(f"start {name} (device {device}, {threads} threads; log {rel(log)})")
    started = time.time()
    with log.open("w") as out:
        code = subprocess.run([sys.executable, "-B", *job_command(name, s), "--device", device, "--threads",
                               str(threads), "--cpu_jobs", str(jobs["cpu_jobs"]), "--gpu_jobs", str(jobs["gpu_jobs"])],
                              cwd=PROJECT_ROOT, env=env, stdout=out, stderr=subprocess.STDOUT).returncode
    minutes = (time.time() - started) / 60
    say(f"{'done' if code == 0 else f'FAILED (exit {code})'} {name} after {minutes:.0f} min")
    return name, code, minutes


def round2_jobs(s: sp.RunSet, steps: list[str]) -> tuple[list[str], list[str]]:
    """The jobs of *steps* in the order they run: (on --device one after another, on the CPU pool)."""
    import supplementary_r2_sample as r2s
    import supplementary_train as st
    models = st.round2_models(s)
    device, cpu = [], []
    if "sample" in steps:
        device += [SAMPLER_CHECK, *r2s.jobs(s)]
    if "train" in steps:
        device += [n for n, m in models.items() if m["design"] == "B"]
        cpu += sorted((n for n, m in models.items() if m["design"] != "B"),
                      key=lambda n: (models[n]["training"] == "fixed_hours", models[n]["seed"], n))
    return device, cpu


def run_round2(s: sp.RunSet, steps: list[str], device: str, threads: int, cpu_jobs: int) -> list[str]:
    """Run the train and sample jobs not yet done; the names that failed."""
    on_device, on_cpu = round2_jobs(s, steps)
    done = [n for n in [*on_device, *on_cpu] if job_done(n, s)]
    if done:
        say(f"recorded already, skipped: {', '.join(done)}")
    on_device, on_cpu = [n for n in on_device if n not in done], [n for n in on_cpu if n not in done]
    jobs = {"cpu_jobs": cpu_jobs, "gpu_jobs": 1}
    logs = s.output_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    failed = []

    def device_queue() -> None:
        for n in on_device:
            if run_job(n, s, device, threads, logs, jobs)[1] != 0:
                failed.append(n)

    queue = threading.Thread(target=device_queue)
    queue.start()
    with ThreadPoolExecutor(cpu_jobs) as pool:
        for n, code, _ in pool.map(lambda n: run_job(n, s, "cpu", threads, logs, jobs), on_cpu):
            if code != 0:
                failed.append(n)
    queue.join()
    return failed


def index_step(s: sp.RunSet, threads: int, logs: Path) -> None:
    record, path = sp.random_hours_record(s), sp.random_hours_path(s)
    if record.exists():
        try:
            json.loads(record.read_text())
            say(f"index: {rel(record)} exists, not built again")
            return
        except json.JSONDecodeError:
            say(f"index: removing its incomplete record {rel(record)}")
            record.unlink()
    remove(path)
    run(["scripts/supplementary_train.py", "--random_hours_index", "--set", s.name, "--threads", str(threads)],
        threads, logs / "index.log")


def score2_paths(s: sp.RunSet) -> list[Path]:
    import supplementary_r2_score as r2
    return [r2.out_path(s, name) for name in r2.runs_of(s)] + [r2.shortcut_path(s)]


def main2(args, s: sp.RunSet, steps: list[str]) -> None:
    started = time.time()
    say(f"set {s.name}: {s.prefix}* models, seeds {s.seeds}, steps {','.join(steps)}")
    if "check" in steps:
        check(args.device, s)
    if args.smoke and "index" in steps:
        clean_smoke((sp.ROUND1[s.name], s.name))
    s.output_dir.mkdir(parents=True, exist_ok=True)
    logs = s.output_dir / "logs"
    logs.mkdir(exist_ok=True)
    if "index" in steps:
        index_step(s, args.threads, logs)
    if args.smoke and "train" in steps:
        failed = train(sp.SETS[sp.ROUND1[s.name]], args.device, args.threads, args.cpu_jobs)
        if failed:
            raise SystemExit(f"round 1's smoke models failed: {', '.join(failed)}")
    if {"train", "sample"} & set(steps):
        failed = run_round2(s, steps, args.device, args.threads, args.cpu_jobs)
        if failed:
            raise SystemExit(f"failed: {', '.join(failed)} (logs in {rel(logs)}); "
                             "repeat the command to run them again")
    if "score" in steps:
        paths = score2_paths(s)
        present = [p for p in paths if p.exists()]
        if len(present) == len(paths):
            say("score: score files exist, not scored again")
        else:
            for p in present:
                say(f"score: removing {rel(p)} of an incomplete scoring")
                p.unlink()
            run(["scripts/supplementary_r2_score.py", "--set", s.name], args.threads * args.cpu_jobs,
                logs / "score.log")
    if "tables" in steps:
        run(["scripts/supplementary_r2_tables.py", "--set", s.name, "--write"], 1, logs / "tables.log")
    say(f"finished in {(time.time() - started) / 60:.0f} min; outputs in {rel(s.output_dir)}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--device", default="cuda", help="device of design B (cuda; cpu or mps also work)")
    p.add_argument("--threads", type=int, default=8, help="CPU threads of each training process")
    p.add_argument("--cpu_jobs", type=int, default=3, help="A and C trainings that may run at once")
    p.add_argument("--smoke", action="store_true", help="the tiny smoke run instead of the server's")
    p.add_argument("--set", default="server", choices=["server", "server2"], help="round 1 (server) or round 2")
    p.add_argument("--steps", help=f"comma-separated subset of {','.join(STEPS)} (server) or "
                                   f"{','.join(STEPS2)} (server2); all by default")
    args = p.parse_args()
    known = STEPS2 if args.set == "server2" else STEPS
    steps = (args.steps or ",".join(known)).split(",")
    if set(steps) - set(known):
        raise SystemExit(f"--steps: unknown {sorted(set(steps) - set(known))}")
    if args.set == "server2":
        return main2(args, sp.SETS["smoke2" if args.smoke else "server2"], steps)
    s = sp.SETS["smoke" if args.smoke else "server"]
    started = time.time()
    say(f"set {s.name}: {s.prefix}* models, seeds {s.seeds}, steps {','.join(steps)}")
    if "check" in steps:
        check(args.device)
    if args.smoke and "train" in steps:
        clean_smoke()
    s.output_dir.mkdir(parents=True, exist_ok=True)
    logs = s.output_dir / "logs"
    logs.mkdir(exist_ok=True)
    if "train" in steps:
        failed = train(s, args.device, args.threads, args.cpu_jobs)
        if failed:
            raise SystemExit(f"failed: {', '.join(failed)} (logs in {rel(logs)}); "
                             "repeat the command to train them again")
    if "seed0" in steps:
        run(["scripts/supplementary_train.py", "--compare_seed0", "--set", s.name, "--threads", str(args.threads)],
            args.threads, logs / "seed0.log")
    if "score" in steps:
        present = [split for split in SPLITS if (s.output_dir / f"scores_{split}.json").exists()]
        if len(present) == len(SPLITS):
            say("score: score files exist, not scored again")
        else:
            run(["scripts/supplementary_score.py", "--set", s.name], args.threads * args.cpu_jobs, logs / "score.log")
    if "tables" in steps:
        run(["scripts/supplementary_tables.py", "--set", s.name, "--write"], 1, logs / "tables.log")
    say(f"finished in {(time.time() - started) / 60:.0f} min; outputs in {rel(s.output_dir)}")


if __name__ == "__main__":
    main()
