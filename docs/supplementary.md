# Supplementary experiments (post hoc)

**Everything on this page is post hoc.** The experiments below were designed
after the 2024 and 2025 windows had been scored once (the twelve
`outputs/study/scores_<run>.json`, run at commit `1a8075e`) and after those
scores had been read. They are not part of [the protocol](study_protocol.md)
and do not change any of its verdicts: the success criterion, the method the
protocol's question picks and the confirmation rule stand as
[study.md](study.md) reports them. No frozen model, stored prediction or score
file of A, B, C or the baselines is changed, retrained, overwritten or
deleted.

## Purpose

The study trained each design once, with one seed, and only A reads the
turbine's identity. The experiments ask, descriptively:

- **Seeds.** How far does a design's error move when it is trained again
  with another seed, next to the gaps between the designs? Would any pairing
  of seeds have changed the success criterion's outcome?
- **Equal inputs.** How much of A's lead comes from the turbine's identity,
  an input B and C do not read?
- **Issued forecasts.** Does training on issued forecasts instead of the
  analysis close the gap between validation and test at long lead times?
  (Planned, not run in this round; round 2 ran it as experiment F.)

The paper reports the results in its post hoc section *Seed variation and
equal inputs (post hoc)* and the appendix of the same name; every table is
in [Results of the server run](#results-of-the-server-run) below.

A second round, planned on 7 December 2026 after the first had been scored,
is described in [Round 2](#round-2-start-hours-sampling-settings-and-issued-forecasts).

## Design, as fixed before running

The plan below was committed at `eb3d9b6` (6 December 2026, 11:53 UTC),
before any supplementary model was trained, and is reproduced as committed.
What was then run differs from it; see [What was run, and
where](#what-was-run-and-where) and [Deviations from the
plan](#deviations-from-the-plan).

### Common rules

- **Code.** New files only: `src/study/supplementary.py`,
  `scripts/supplementary_*.py` and their tests. The frozen designs' code
  (`scripts/study_design_a.py`, `study_design_b.py`, `study_design_c.py`,
  `src/study/`) is imported and called unchanged; where a frozen function
  reads a module constant (A's and B's `SEED`, A's `VARIANTS`, C's
  `transformer_c.build`), the supplementary code sets it for the duration of
  one call and restores it.
- **Storage.** Models under `models/study/supplementary/`; predictions in the
  prediction store under method names that begin with `S_`, in the store's
  format. A supplementary prediction file is never overwritten.
- **Once.** Each supplementary model is trained once, predicts its windows
  once, and is scored once by one run of `scripts/supplementary_score.py`.
  Every number listed under *Reported* below is reported, whatever it shows.
- **Record before scoring.** After a model has predicted its windows, its
  configuration, seed, training windows, model-file MD5, prediction-file
  MD5s, command, commit and run time are written to
  `outputs/study/supplementary/model_<name>.json`, and these records are
  committed before the scoring run. The supplementary scorer refuses an `S_`
  file whose record is not committed or whose model or prediction checksum
  differs from it. Frozen methods are read through the study's freeze guard
  (`scripts/study_score.py`'s `read`), unchanged.
- **Scoring.** `scripts/study_score.py`'s `score()`: MAE, RMSE and the
  probabilistic score over hours 1..h (h = 24, 48, 72, 168), per farm and
  farm-averaged (farms weighted equally), by lead day (MAE, mean error,
  probabilistic score, 5–95% band width) and calibration by lead day; skill
  with the block bootstrap of the protocol (14-day blocks of origins drawn
  separately per farm, 2,000 resamples, seed 0), 95% and 97.5% intervals.
  Where the success criterion is applied it is `study_score_once.py`'s
  `success_criterion()`, as a description: it decides nothing here.
- **Seeds.** "Seed k" sets everything the protocol puts under the seed. A:
  the draw of the 4,000,000 training rows and `HistGradientBoostingRegressor`'s
  `random_state`. B: torch's seed during fine-tuning (dropout and the coarse
  token drawn in the loss), the generator of the training order, and the
  sampling seed. C: torch's seed (initialisation and dropout) and the
  generator of the training order.
- **Machine.** A and C on the CPU with 8 threads (C with denormals flushed to
  zero, as frozen); B on MPS, one process at a time. Frozen A's thread count
  is not recorded.

### Check first: seed 0 through the supplementary code

- **Prediction path.** The frozen model files of A (A2), B (B2) and C (C1)
  are run through the supplementary prediction code with seed 0 on the 253
  primary test windows, and the result is compared with their stored
  predictions (largest absolute difference of any quantile, MW). Nothing is
  written to the store.
- **Training path.** A2, B2 and C1 are retrained with seed 0 through the
  supplementary training code: `S_A2_seed0`, `S_B2_seed0`, `S_C1_seed0`. Each
  is compared with its frozen model: for A every tree's node array and the
  pickled bytes (sklearn's pickle can differ in bytes for an identical
  model); for B and C every weight (largest absolute difference) and the file
  bytes. Each predicts the same windows as the S1 models of its design and is
  scored with them, as a row labelled *seed 0 rerun*; the S1 spread below uses
  the frozen model as seed 0, not the rerun.

### S1: seed variation

- **Models.** `S_A2_seed1`, `S_A2_seed2`, `S_B2_seed1`, `S_B2_seed2`,
  `S_C1_seed1`, `S_C1_seed2`: the chosen configurations A2, B2 and C1 with
  everything as frozen (the 65,036 training windows of 2017–2022 with the
  analysis weather, inputs, hyperparameters, training length and code path)
  except the seed.
- **Windows predicted.** The primary test windows (253: 179, 39, 35) and the
  Hill of Towie 2025 confirmation windows (194); A and C also the dense
  windows of 2024 (7,633) and 2025 (5,804). B is not run on the dense
  windows.
- **Reported.**
  - Per design and seed (0 = frozen, 1, 2), on each set of windows the design
    predicts: farm-averaged MAE and probabilistic score at 24 h and 168 h;
    their spread (largest minus smallest of the three seeds).
  - Whether the gaps between designs exceed that spread: for each pair of
    designs, whether their three-seed ranges of the 24 h and 168 h MAE and
    probabilistic score overlap.
  - Skill of each supplementary model (the seed 0 reruns included) against
    frozen A and against its own frozen design, MAE and probabilistic score at
    24, 48, 72 and 168 h, farm average, 95% intervals (97.5% for the 24 h MAE
    against A).
  - On the primary test windows, the success criterion's three conditions for
    B and C seeds 1 and 2 against frozen A, and against A of the same seed.

### S2: equal inputs

- **Models**, seed 0, trained on the same 65,036 windows:
  - `S_A2_no_turbine`: A2 without the turbine input (the other 18 inputs
    unchanged).
  - `S_C1_turbine`: C1 with a learned turbine embedding: one vector of
    size 32 (C1's model width) for each of the 41 turbines of the training
    windows, added to every one of the 40 history tokens and the 168 queries
    of a window. It starts at zero, so the untrained model is C1, and it draws
    no random numbers, so at seed 0 the initialisation and dropout of every
    other weight are C1's. 53,587 parameters (C1: 52,275). Planned, not run
    ([Deviations](#deviations-from-the-plan), 1); round 2 trained it on
    training windows with random start hours (experiment H).
- **Windows.** As S1 for A and C.
- **Reported.**
  - MAE and probabilistic score at 24, 48, 72 and 168 h, per farm and farm
    average, on each set of windows.
  - On the primary test windows, the order of the farm-averaged 24 h MAE of
    (A without turbine, C, B) and of (A, C with turbine, B), against the
    frozen order A < C < B.
  - The success criterion's three conditions for B and for C against
    `S_A2_no_turbine`, and for `S_C1_turbine` against frozen A and against
    `S_A2_no_turbine`.
  - Skills with 95% intervals: `S_A2_no_turbine` against A; `S_C1_turbine`
    against C; B against `S_C1_turbine`; on every set of windows.

### S3: training on issued forecasts

Planned, not run: no S3 model was trained
([Deviations](#deviations-from-the-plan), 1). The plan is kept as written.
Round 2 ran it, corrected, as experiment F
([Round 2](#round-2-start-hours-sampling-settings-and-issued-forecasts)).

- **Models**, seed 0, A2's and C1's configurations:
  - `S_A2_issued`, `S_C1_issued`: trained on (i) the dense windows of 2024 of
    all three farms (7,633: 5,397 at Hill of Towie, 1,175 at Kelmarsh, 1,061
    at Penmanshiel), each with its issued run (the 12 UTC run of the day
    before), measured power as the target.
  - `S_A2_mixed`, `S_C1_mixed`: trained on (ii) the 65,036 training windows of
    2017–2022 (analysis weather) and the same 7,633 windows of 2024 (issued
    runs).
- **Leakage guard.** A training window's last target hour must lie before
  2025-01-01 00:00 UTC (origin at most 2024-12-25 00:00 for a 168 h target);
  windows of the 2025 splits are refused; every 2024 training window must have
  its issued run. The guard drops the windows that break the first rule and
  the record states how many (the dense grid ends on 25 December, so none are
  expected); the training code stops if any reaches it. The primary 2024 test
  windows are not in the training set.
- **Everything else as frozen.** A2: up to 4,000,000 training rows drawn with
  seed 0, so (i) uses all its 1,282,344 rows and (ii) draws 4,000,000 of
  12,208,392. C1: 10 epochs of 64 windows per step, so (i) trains for 1,200
  steps against C1's 10,170; the input scaler is fitted on the model's own
  training windows. The fitted curve stays the one fitted on 2017–2022.
- **Windows tested.** Hill of Towie 2025 only: the 194 confirmation windows
  and the 5,804 dense windows of 2025.
- **Reported**, on each of the two sets, with frozen A, frozen C and the
  forecast through the fitted curve on the same windows:
  - MAE and probabilistic score at 24, 48, 72 and 168 h;
  - by lead day: MAE, mean error, 5–95% band width, and calibration (the share
    of measured hours at or below the 5%, 25%, 50%, 75% and 95% quantiles);
  - skill of each S3 model against frozen A, frozen C and the fitted curve,
    MAE and probabilistic score at 24, 48, 72 and 168 h, 95% intervals.
- **What it is.** It trains on the 2024 test year, which the protocol keeps
  for testing. Hill of Towie 2025 had already been scored once, and its
  results had been read, before this experiment was designed. It is one farm,
  one year and one weather model.

### Not part of the plan

No configuration search, early stopping or 2023 validation score for any
supplementary model; no recalibrated runs; no B in S2 or S3; nothing is
scored on windows other than those listed.

### Score files

One run of `scripts/supplementary_score.py` writes, with the command, commit
and the MD5 of every input in each:

| File | Windows | Methods |
|---|---|---|
| `scores_S1_test.json` | 253 primary test | A, B, C, the S1 models and seed 0 reruns |
| `scores_S1_confirmation.json` | 194 confirmation | as above |
| `scores_S1_test_dense.json` | 7,633 dense 2024 | A, C and their S1 models and seed 0 reruns |
| `scores_S1_confirmation_dense.json` | 5,804 dense 2025 | as above |
| `scores_S2_<split>.json` | the same four sets | A, B (not dense), C, `S_A2_no_turbine`, `S_C1_turbine` |
| `scores_S3_confirmation.json` | 194 confirmation | A, C, fitted curve, the four S3 models |
| `scores_S3_confirmation_dense.json` | 5,804 dense 2025 | as above |

all under `outputs/study/supplementary/`, with `seed0_check.json` for the
check above.

## What was run, and where

**Models.** Twelve, all trained on one Linux server, each by its frozen
design's own code and chosen configuration on the 65,036 training windows of
2017–2022, with seeds 0, 1 and 2:

- S1, seed variation: A2, B2 and C1 (`S_srv_A2_seed<k>`, `S_srv_B2_seed<k>`,
  `S_srv_C1_seed<k>`);
- S2, equal inputs, its first model only: A2 without the turbine input
  (`S_srv_A2_no_turbine_seed<k>`), the other 18 inputs unchanged.

Seed 0 is retrained so that all seeds of a design come from one machine. The
frozen models were trained on a laptop (Apple silicon; B on MPS, A and C on
the CPU), so the server's seed 0 is reported next to its frozen model as a
comparison of hardware, not as another seed.

**Machine.** Linux x86_64 with 32 CPU cores, 52 GB RAM and an NVIDIA RTX PRO
6000 Blackwell Workstation Edition GPU (96 GB memory). B on the GPU (CUDA),
one model after another; A, A without turbine and C on the CPU, alongside,
with 4 threads per process. Each model's record states its device, threads,
machine, GPU and torch version (Runs table below).

**Windows predicted.** Every model: the 253 primary test windows and the 194
Hill of Towie 2025 windows. A, A without turbine and C also: the dense grids
of 2024 (7,633) and of Hill of Towie 2025 (5,804). B is not run on the dense
grids.

**Scoring.** One run of `scripts/supplementary_score.py --set server`, at
commit `fc5af6a`, after every model record had been checked against its
model and prediction files (MD5). One file per set of windows,
`outputs/study/supplementary/server/scores_<split>.json` (`test`,
`confirmation`, `test_dense`, `confirmation_dense`), each with frozen A, B, C
and the forecast through the fitted curve next to the server's models.
Reported on each set:

- per design, the three seeds' farm-averaged MAE and probabilistic score at
  24 h and 168 h, their spread, and the gaps between designs' seed ranges,
  with the frozen model's value beside them;
- seeds 1 and 2 against seed 0 of their design; the server's seed 0 against
  the frozen model (skills, and weights and predictions in
  `seed0_check.json`);
- B and C, each seed, against A, each seed, and against A without turbine,
  each seed: MAE and probabilistic score at 24, 48, 72 and 168 h, with the
  success criterion's intervals (97.5% for the 24 h MAE, 95% elsewhere) and
  its three conditions, for each of the nine pairings of seeds (descriptive);
- A without turbine against A and against the forecast through the fitted
  curve;
- the order of all methods by farm-averaged 24 h MAE, for the frozen models
  and for each seed.

**Laptop runs, kept and not mixed.** Before the move, seven supplementary
models had been completed on the laptop: `S_A2_seed0`, `S_B2_seed0`,
`S_C1_seed0` (the seed 0 reruns), `S_C1_seed1`, `S_C1_seed2`,
`S_A2_no_turbine` and `S_B2_seed1`. Their records are in
`outputs/study/supplementary/`, with the seed 0 check of the prediction and
training paths (`seed0_check.json`): their weights and test predictions were
compared with the frozen models' (forecasts against forecasts). None was
scored against measured power, and none enters the server's tables except the
laptop's seed 0 check, which the paper reports beside the server's. The
server's models have their own names (`S_srv_`), model directory
(`models/study/supplementary/server/`) and record directory
(`outputs/study/supplementary/server/`), so neither set overwrites the other.

## Deviations from the plan

Dated notes, committed before any supplementary model was scored, recorded
each change as it was made (`e52e1a7`, `60fe7f4`, `7e9efa0`, `fc5af6a`, all on
6 December 2026). In short:

1. **Not run.** C with a learned turbine embedding (`S_C1_turbine`, the second
   model of S2) and all of S3 (`S_A2_issued`, `S_A2_mixed`, `S_C1_issued`,
   `S_C1_mixed`). Their code stays in `src/study/supplementary.py`, outside the
   default run; the leakage guard is unused.
2. **Partial laptop runs, interrupted and never scored.** The scope was first
   reduced to A without turbine only (`e52e1a7`) and then restored to the
   whole of S1 (`60fe7f4`). Stopped during training, leaving no files:
   `S_B2_seed1` once (at about step 2,800 of 4,068; it was later completed),
   `S_C1_turbine`, `S_A2_seed1` twice and `S_B2_seed2`. The seven completed
   laptop models keep their records (see above).
3. **Two laptop model files lost.** A unit test that trains tiny C models saved
   them in `models/study/supplementary/` instead of a temporary directory (its
   redirection no longer applied after a change) and overwrote the laptop's
   `S_C1_seed0.pt` and `S_C1_seed1.pt`. Both files were deleted, so these two
   records can no longer be checked against their model files; their
   predictions are unchanged. `S_C1_seed0`'s weights had equalled the frozen
   C1's (`seed0_check.json`, written before); `S_C1_seed1`'s weights are lost.
   Neither model enters any table. The tests now redirect every set's model
   directory, and the training script refuses to overwrite a supplementary
   model file.
4. **One Linux machine for all seeds** (`7e9efa0`). All training on the
   laptop was stopped; every model was retrained on the server, seed 0
   included, so that a design's seeds share hardware. Consequences:
   - B on CUDA, not MPS; A and C with 4 threads per process, not 8 (the
     laptop's `S_A2_no_turbine` and `S_B2_seed1` also used 4);
   - the seed spread is over the server's seeds 0, 1 and 2, with the frozen
     model shown beside them, not counted as seed 0;
   - A without turbine was trained with three seeds, not one;
   - the seeds are compared with the server's A seeds (the nine pairings,
     under the success criterion) and with their design's server seed 0, not
     with frozen A and their frozen design; only seed 0 is compared with the
     frozen model;
   - the score files are one per set of windows (`scores_<split>.json` under
     `outputs/study/supplementary/server/`), not the plan's S1, S2 and S3
     files; A without turbine against the fitted curve was added to what is
     reported.
5. **Records committed with the scores.** Records could not be committed
   between training and scoring on the server. The scorer checked every
   record against its model and prediction files (MD5) before scoring, the
   score files list each record's MD5, and the records were committed together
   with the score files.
6. **Threads and processes of the command.** The server command written
   before the run (`fc5af6a`) passed `--threads 8 --cpu_jobs 3`. The run was
   started with `--threads 4 --cpu_jobs 6`: six CPU trainings at a time, four
   threads each, beside B on the GPU. The models' records state the 4
   threads; the number of processes run at once is not in any record.

## How to reproduce

From the repository root, on a machine with a CUDA GPU, with the inputs
below in place:

```bash
make supplementary         # python scripts/supplementary_server.py --device cuda --threads 4 --cpu_jobs 6
make supplementary-tables  # python scripts/supplementary_server.py --steps tables
```

`make supplementary` checks its inputs and the installed packages against
`requirements-lock.txt` (Python 3.12; a difference is listed, not refused),
trains the 12 models (B on the GPU one after another; A, A without turbine
and C on the CPU, `--cpu_jobs` at a time), compares seed 0 with
the frozen models, scores, and writes the tables into the results section
below. It is resumable: after an interruption the same command skips every
model whose record exists, and the scoring step is skipped once its files
exist. `make supplementary-tables` rewrites only the results section, from
the stored score files, and reproduces it byte for byte.
`python scripts/supplementary_server.py --smoke --device cuda --threads 4
--cpu_jobs 2` runs the whole chain on tiny models and a handful of windows
in a few minutes.

Training again does not give the same models: the server's seed 0 differs
from the frozen models (*Seed 0 on this machine against the frozen model*
below), and B's fine-tuning differed from the frozen B even on the laptop
that trained it, while A's and C's laptop reruns matched exactly
(`outputs/study/supplementary/seed0_check.json`).

**Inputs.** A git checkout (the study's freeze guard and every record's
provenance read git) with the files of the `WindFM` submodule, and these
git-ignored files at the same paths from the repository root:

- `data/study/processed/windows.parquet`;
- `data/<farm>/processed/study_hourly.parquet` for `hill_of_towie`,
  `kelmarsh` and `penmanshiel`;
- `data/open_meteo/raw/`: the analysis files `ifs_analysis_*_<year>.json` of
  the three farms for 2017 to 2023 (21 files) and the issued runs
  `ifs_run_*.json` of the scored windows (1,265 files); the whole directory
  (53 MB) is simplest;
- `data/study/processed/predictions/<method>/<split>.parquet` and `.json`
  for A, B, C and `nwp_fitted`, splits `test`, `confirmation`, `test_dense`
  and `confirmation_dense`;
- `models/windfm/` and `models/windfm-tokenizer/`;
- if present, `models/study/A/A2.pkl`, `models/study/B/B2.pt` and
  `models/study/C/C1.pt`: seed 0's weights are then compared with the frozen
  models' (without them, only the predictions are).

**Outputs.** Models in `models/study/supplementary/server/`; predictions in
the store under `S_srv_*`; records, `seed0_check.json`, the score files
`scores_<split>.json`, `tables.md` and the logs in
`outputs/study/supplementary/server/`.

## Results of the server run

<!-- results of the server run: begin (written by scripts/supplementary_tables.py --write) -->

Set `server`: models `S_srv_...`, seeds 0, 1, 2. Errors and skills in % of rated power, farm averages; skill = 1 − error / reference error; intervals from the study's block bootstrap.

### Runs

| Model | Training windows | Training (min) | Predictions (min) | Device | Threads | Machine |
|---|---|---|---|---|---|---|
| `S_srv_A2_no_turbine_seed0` | 65,036 | 41 | 6 | cpu | 4 | Linux x86_64 |
| `S_srv_A2_no_turbine_seed1` | 65,036 | 40 | 6 | cpu | 4 | Linux x86_64 |
| `S_srv_A2_no_turbine_seed2` | 65,036 | 30 | 4 | cpu | 4 | Linux x86_64 |
| `S_srv_A2_seed0` | 65,036 | 42 | 4 | cpu | 4 | Linux x86_64 |
| `S_srv_A2_seed1` | 65,036 | 41 | 4 | cpu | 4 | Linux x86_64 |
| `S_srv_A2_seed2` | 65,036 | 31 | 3 | cpu | 4 | Linux x86_64 |
| `S_srv_B2_seed0` | 65,036 | 2 | 0 | cuda | 4 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_srv_B2_seed1` | 65,036 | 2 | 0 | cuda | 4 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_srv_B2_seed2` | 65,036 | 2 | 0 | cuda | 4 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_srv_C1_seed0` | 65,036 | 47 | 0 | cpu | 4 | Linux x86_64 |
| `S_srv_C1_seed1` | 65,036 | 47 | 0 | cpu | 4 | Linux x86_64 |
| `S_srv_C1_seed2` | 65,036 | 36 | 0 | cpu | 4 | Linux x86_64 |

### Seed 0 on this machine against the frozen model (trained on the laptop)

| Design | Weights against the frozen model | Test predictions against the frozen model |
|---|---|---|
| A | 7,450 of 11,400 trees identical | largest difference 0.258 MW, mean 3.3e-03 MW |
| B | 10 of 92 tensors identical, largest difference 7.1e-02 | largest difference 1.481 MW, mean 5.6e-02 MW |
| C | 0 of 72 tensors identical, largest difference 2.0e-01 | largest difference 0.695 MW, mean 1.3e-02 MW |

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| primary test (253) | A seed 0 vs frozen A | MAE | +0.004 [+0.002, +0.005] beats | +0.002 [+0.001, +0.003] beats | +0.002 [+0.001, +0.003] beats | +0.001 [+0.000, +0.001] beats |
| primary test (253) | A seed 0 vs frozen A | probabilistic score | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [+0.000, +0.001] beats | +0.000 [−0.000, +0.000] tie |
| primary test (253) | B seed 0 vs frozen B | MAE | −0.019 [−0.039, −0.003] loses | −0.009 [−0.020, +0.002] tie | −0.009 [−0.019, +0.001] tie | −0.002 [−0.009, +0.004] tie |
| primary test (253) | B seed 0 vs frozen B | probabilistic score | −0.015 [−0.031, −0.001] loses | −0.011 [−0.021, −0.003] loses | −0.011 [−0.021, −0.003] loses | −0.002 [−0.009, +0.003] tie |
| primary test (253) | C seed 0 vs frozen C | MAE | −0.001 [−0.006, +0.006] tie | −0.001 [−0.004, +0.003] tie | −0.001 [−0.004, +0.003] tie | −0.000 [−0.002, +0.002] tie |
| primary test (253) | C seed 0 vs frozen C | probabilistic score | +0.000 [−0.006, +0.007] tie | −0.001 [−0.005, +0.003] tie | −0.001 [−0.004, +0.003] tie | −0.001 [−0.003, +0.002] tie |
| Hill of Towie 2025 (194) | A seed 0 vs frozen A | MAE | +0.001 [−0.001, +0.002] tie | +0.001 [−0.000, +0.002] tie | +0.001 [+0.000, +0.001] beats | +0.000 [−0.000, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 0 vs frozen A | probabilistic score | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [+0.000, +0.001] beats | +0.000 [+0.000, +0.000] beats |
| Hill of Towie 2025 (194) | B seed 0 vs frozen B | MAE | +0.006 [−0.005, +0.018] tie | −0.002 [−0.010, +0.006] tie | +0.001 [−0.006, +0.008] tie | −0.003 [−0.008, +0.002] tie |
| Hill of Towie 2025 (194) | B seed 0 vs frozen B | probabilistic score | +0.004 [−0.009, +0.017] tie | −0.003 [−0.012, +0.007] tie | −0.001 [−0.009, +0.008] tie | −0.003 [−0.008, +0.003] tie |
| Hill of Towie 2025 (194) | C seed 0 vs frozen C | MAE | −0.001 [−0.005, +0.003] tie | +0.001 [−0.002, +0.004] tie | −0.000 [−0.003, +0.003] tie | −0.001 [−0.004, +0.001] tie |
| Hill of Towie 2025 (194) | C seed 0 vs frozen C | probabilistic score | −0.001 [−0.006, +0.004] tie | +0.001 [−0.002, +0.004] tie | −0.000 [−0.003, +0.003] tie | −0.001 [−0.004, +0.002] tie |
| dense 2024 (7,633) | A seed 0 vs frozen A | MAE | +0.002 [+0.002, +0.003] beats | +0.002 [+0.002, +0.003] beats | +0.002 [+0.001, +0.002] beats | +0.001 [+0.000, +0.001] beats |
| dense 2024 (7,633) | A seed 0 vs frozen A | probabilistic score | +0.000 [+0.000, +0.001] beats | +0.000 [+0.000, +0.001] beats | +0.000 [+0.000, +0.000] beats | +0.000 [−0.000, +0.000] tie |
| dense 2024 (7,633) | C seed 0 vs frozen C | MAE | −0.001 [−0.003, +0.002] tie | −0.000 [−0.002, +0.001] tie | +0.000 [−0.001, +0.002] tie | +0.001 [−0.000, +0.002] tie |
| dense 2024 (7,633) | C seed 0 vs frozen C | probabilistic score | −0.001 [−0.003, +0.002] tie | −0.000 [−0.002, +0.001] tie | −0.000 [−0.002, +0.002] tie | +0.001 [−0.001, +0.002] tie |
| dense Hill of Towie 2025 (5,804) | A seed 0 vs frozen A | MAE | +0.001 [+0.001, +0.002] beats | +0.001 [+0.000, +0.001] beats | +0.001 [+0.000, +0.001] beats | +0.000 [−0.000, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A seed 0 vs frozen A | probabilistic score | +0.000 [+0.000, +0.001] beats | +0.000 [+0.000, +0.001] beats | +0.000 [+0.000, +0.001] beats | +0.000 [+0.000, +0.000] beats |
| dense Hill of Towie 2025 (5,804) | C seed 0 vs frozen C | MAE | −0.002 [−0.005, +0.001] tie | −0.003 [−0.006, −0.000] loses | −0.002 [−0.005, +0.000] tie | −0.000 [−0.002, +0.002] tie |
| dense Hill of Towie 2025 (5,804) | C seed 0 vs frozen C | probabilistic score | −0.002 [−0.005, +0.001] tie | −0.002 [−0.006, +0.000] tie | −0.002 [−0.005, +0.001] tie | +0.000 [−0.002, +0.002] tie |

Largest absolute difference between a frozen method's errors in these files and in the study's score files of the same windows: 0 percentage points.

### Seeds: values, spread and gaps between designs

| Windows | Metric | Design | Seed 0 | Seed 1 | Seed 2 | Spread | Frozen |
|---|---|---|---|---|---|---|---|
| primary test (253) | MAE 24 h | A | 8.90 | 8.92 | 8.92 | 0.02 | 8.94 |
| primary test (253) | MAE 24 h | A without turbine | 9.30 | 9.30 | 9.30 | 0.01 | – |
| primary test (253) | MAE 24 h | B | 10.94 | 10.81 | 11.00 | 0.19 | 10.74 |
| primary test (253) | MAE 24 h | C | 10.40 | 10.55 | 10.40 | 0.15 | 10.40 |
| primary test (253) | MAE 168 h | A | 15.03 | 15.03 | 15.04 | 0.01 | 15.04 |
| primary test (253) | MAE 168 h | A without turbine | 15.02 | 15.04 | 15.03 | 0.02 | – |
| primary test (253) | MAE 168 h | B | 15.82 | 15.75 | 15.81 | 0.07 | 15.79 |
| primary test (253) | MAE 168 h | C | 15.70 | 15.92 | 15.73 | 0.22 | 15.70 |
| primary test (253) | prob. score 24 h | A | 6.78 | 6.78 | 6.78 | 0.00 | 6.78 |
| primary test (253) | prob. score 24 h | A without turbine | 7.08 | 7.07 | 7.07 | 0.01 | – |
| primary test (253) | prob. score 24 h | B | 8.38 | 8.34 | 8.45 | 0.11 | 8.26 |
| primary test (253) | prob. score 24 h | C | 7.91 | 8.04 | 7.90 | 0.14 | 7.91 |
| primary test (253) | prob. score 168 h | A | 11.75 | 11.76 | 11.75 | 0.01 | 11.75 |
| primary test (253) | prob. score 168 h | A without turbine | 11.78 | 11.78 | 11.77 | 0.01 | – |
| primary test (253) | prob. score 168 h | B | 12.59 | 12.53 | 12.58 | 0.07 | 12.56 |
| primary test (253) | prob. score 168 h | C | 12.64 | 12.83 | 12.66 | 0.19 | 12.63 |
| Hill of Towie 2025 (194) | MAE 24 h | A | 10.88 | 10.88 | 10.89 | 0.01 | 10.89 |
| Hill of Towie 2025 (194) | MAE 24 h | A without turbine | 11.55 | 11.54 | 11.54 | 0.01 | – |
| Hill of Towie 2025 (194) | MAE 24 h | B | 12.87 | 12.86 | 12.95 | 0.09 | 12.95 |
| Hill of Towie 2025 (194) | MAE 24 h | C | 13.16 | 13.23 | 13.09 | 0.14 | 13.15 |
| Hill of Towie 2025 (194) | MAE 168 h | A | 16.14 | 16.15 | 16.15 | 0.02 | 16.14 |
| Hill of Towie 2025 (194) | MAE 168 h | A without turbine | 16.71 | 16.69 | 16.71 | 0.02 | – |
| Hill of Towie 2025 (194) | MAE 168 h | B | 17.32 | 17.25 | 17.28 | 0.07 | 17.26 |
| Hill of Towie 2025 (194) | MAE 168 h | C | 17.91 | 17.88 | 17.87 | 0.04 | 17.89 |
| Hill of Towie 2025 (194) | prob. score 24 h | A | 8.27 | 8.27 | 8.27 | 0.00 | 8.28 |
| Hill of Towie 2025 (194) | prob. score 24 h | A without turbine | 8.68 | 8.68 | 8.68 | 0.00 | – |
| Hill of Towie 2025 (194) | prob. score 24 h | B | 9.99 | 9.99 | 10.07 | 0.09 | 10.03 |
| Hill of Towie 2025 (194) | prob. score 24 h | C | 10.13 | 10.19 | 10.05 | 0.14 | 10.11 |
| Hill of Towie 2025 (194) | prob. score 168 h | A | 12.55 | 12.55 | 12.56 | 0.01 | 12.55 |
| Hill of Towie 2025 (194) | prob. score 168 h | A without turbine | 12.85 | 12.85 | 12.86 | 0.01 | – |
| Hill of Towie 2025 (194) | prob. score 168 h | B | 13.88 | 13.84 | 13.87 | 0.04 | 13.84 |
| Hill of Towie 2025 (194) | prob. score 168 h | C | 14.34 | 14.35 | 14.31 | 0.04 | 14.33 |
| dense 2024 (7,633) | MAE 24 h | A | 9.39 | 9.39 | 9.40 | 0.01 | 9.42 |
| dense 2024 (7,633) | MAE 24 h | A without turbine | 9.71 | 9.72 | 9.72 | 0.01 | – |
| dense 2024 (7,633) | MAE 24 h | C | 10.31 | 10.33 | 10.19 | 0.14 | 10.31 |
| dense 2024 (7,633) | MAE 168 h | A | 15.30 | 15.31 | 15.31 | 0.01 | 15.31 |
| dense 2024 (7,633) | MAE 168 h | A without turbine | 15.40 | 15.41 | 15.40 | 0.01 | – |
| dense 2024 (7,633) | MAE 168 h | C | 15.80 | 15.95 | 15.79 | 0.16 | 15.81 |
| dense 2024 (7,633) | prob. score 24 h | A | 7.08 | 7.10 | 7.09 | 0.02 | 7.09 |
| dense 2024 (7,633) | prob. score 24 h | A without turbine | 7.35 | 7.35 | 7.35 | 0.01 | – |
| dense 2024 (7,633) | prob. score 24 h | C | 7.82 | 7.83 | 7.72 | 0.11 | 7.82 |
| dense 2024 (7,633) | prob. score 168 h | A | 11.96 | 11.97 | 11.97 | 0.01 | 11.97 |
| dense 2024 (7,633) | prob. score 168 h | A without turbine | 12.04 | 12.04 | 12.04 | 0.00 | – |
| dense 2024 (7,633) | prob. score 168 h | C | 12.70 | 12.85 | 12.70 | 0.15 | 12.71 |
| dense Hill of Towie 2025 (5,804) | MAE 24 h | A | 10.18 | 10.20 | 10.20 | 0.02 | 10.20 |
| dense Hill of Towie 2025 (5,804) | MAE 24 h | A without turbine | 10.87 | 10.88 | 10.87 | 0.01 | – |
| dense Hill of Towie 2025 (5,804) | MAE 24 h | C | 12.01 | 11.98 | 11.99 | 0.03 | 11.99 |
| dense Hill of Towie 2025 (5,804) | MAE 168 h | A | 15.83 | 15.84 | 15.84 | 0.01 | 15.83 |
| dense Hill of Towie 2025 (5,804) | MAE 168 h | A without turbine | 16.34 | 16.35 | 16.34 | 0.01 | – |
| dense Hill of Towie 2025 (5,804) | MAE 168 h | C | 17.06 | 17.03 | 16.98 | 0.09 | 17.06 |
| dense Hill of Towie 2025 (5,804) | prob. score 24 h | A | 7.71 | 7.72 | 7.72 | 0.01 | 7.71 |
| dense Hill of Towie 2025 (5,804) | prob. score 24 h | A without turbine | 8.18 | 8.19 | 8.19 | 0.01 | – |
| dense Hill of Towie 2025 (5,804) | prob. score 24 h | C | 9.15 | 9.16 | 9.12 | 0.04 | 9.13 |
| dense Hill of Towie 2025 (5,804) | prob. score 168 h | A | 12.30 | 12.30 | 12.31 | 0.01 | 12.30 |
| dense Hill of Towie 2025 (5,804) | prob. score 168 h | A without turbine | 12.58 | 12.58 | 12.58 | 0.00 | – |
| dense Hill of Towie 2025 (5,804) | prob. score 168 h | C | 13.59 | 13.61 | 13.50 | 0.10 | 13.59 |

| Windows | Metric | Spread (A / A without turbine / B / C) | Between seed ranges |
|---|---|---|---|
| primary test (253) | MAE 24 h | 0.02 / 0.01 / 0.19 / 0.15 | A / A without turbine: A lower by 0.37; A / B: A lower by 1.88; A / C: A lower by 1.48; A without turbine / B: A without turbine lower by 1.51; A without turbine / C: A without turbine lower by 1.10; B / C: C lower by 0.25 |
| primary test (253) | MAE 168 h | 0.01 / 0.02 / 0.07 / 0.22 | A / A without turbine: overlap; A / B: A lower by 0.71; A / C: A lower by 0.66; A without turbine / B: A without turbine lower by 0.71; A without turbine / C: A without turbine lower by 0.66; B / C: overlap |
| primary test (253) | prob. score 24 h | 0.00 / 0.01 / 0.11 / 0.14 | A / A without turbine: A lower by 0.29; A / B: A lower by 1.56; A / C: A lower by 1.12; A without turbine / B: A without turbine lower by 1.26; A without turbine / C: A without turbine lower by 0.83; B / C: C lower by 0.29 |
| primary test (253) | prob. score 168 h | 0.01 / 0.01 / 0.07 / 0.19 | A / A without turbine: A lower by 0.02; A / B: A lower by 0.77; A / C: A lower by 0.88; A without turbine / B: A without turbine lower by 0.75; A without turbine / C: A without turbine lower by 0.86; B / C: B lower by 0.05 |
| Hill of Towie 2025 (194) | MAE 24 h | 0.01 / 0.01 / 0.09 / 0.14 | A / A without turbine: A lower by 0.65; A / B: A lower by 1.97; A / C: A lower by 2.20; A without turbine / B: A without turbine lower by 1.31; A without turbine / C: A without turbine lower by 1.54; B / C: B lower by 0.14 |
| Hill of Towie 2025 (194) | MAE 168 h | 0.02 / 0.02 / 0.07 / 0.04 | A / A without turbine: A lower by 0.53; A / B: A lower by 1.09; A / C: A lower by 1.72; A without turbine / B: A without turbine lower by 0.54; A without turbine / C: A without turbine lower by 1.16; B / C: B lower by 0.55 |
| Hill of Towie 2025 (194) | prob. score 24 h | 0.00 / 0.00 / 0.09 / 0.14 | A / A without turbine: A lower by 0.41; A / B: A lower by 1.71; A / C: A lower by 1.78; A without turbine / B: A without turbine lower by 1.30; A without turbine / C: A without turbine lower by 1.37; B / C: overlap |
| Hill of Towie 2025 (194) | prob. score 168 h | 0.01 / 0.01 / 0.04 / 0.04 | A / A without turbine: A lower by 0.29; A / B: A lower by 1.28; A / C: A lower by 1.75; A without turbine / B: A without turbine lower by 0.98; A without turbine / C: A without turbine lower by 1.45; B / C: B lower by 0.43 |
| dense 2024 (7,633) | MAE 24 h | 0.01 / 0.01 / – / 0.14 | A / A without turbine: A lower by 0.31; A / C: A lower by 0.79; A without turbine / C: A without turbine lower by 0.47 |
| dense 2024 (7,633) | MAE 168 h | 0.01 / 0.01 / – / 0.16 | A / A without turbine: A lower by 0.09; A / C: A lower by 0.48; A without turbine / C: A without turbine lower by 0.38 |
| dense 2024 (7,633) | prob. score 24 h | 0.02 / 0.01 / – / 0.11 | A / A without turbine: A lower by 0.25; A / C: A lower by 0.62; A without turbine / C: A without turbine lower by 0.37 |
| dense 2024 (7,633) | prob. score 168 h | 0.01 / 0.00 / – / 0.15 | A / A without turbine: A lower by 0.07; A / C: A lower by 0.73; A without turbine / C: A without turbine lower by 0.66 |
| dense Hill of Towie 2025 (5,804) | MAE 24 h | 0.02 / 0.01 / – / 0.03 | A / A without turbine: A lower by 0.67; A / C: A lower by 1.78; A without turbine / C: A without turbine lower by 1.10 |
| dense Hill of Towie 2025 (5,804) | MAE 168 h | 0.01 / 0.01 / – / 0.09 | A / A without turbine: A lower by 0.50; A / C: A lower by 1.14; A without turbine / C: A without turbine lower by 0.63 |
| dense Hill of Towie 2025 (5,804) | prob. score 24 h | 0.01 / 0.01 / – / 0.04 | A / A without turbine: A lower by 0.46; A / C: A lower by 1.40; A without turbine / C: A without turbine lower by 0.93 |
| dense Hill of Towie 2025 (5,804) | prob. score 168 h | 0.01 / 0.00 / – / 0.10 | A / A without turbine: A lower by 0.27; A / C: A lower by 1.19; A without turbine / C: A without turbine lower by 0.92 |

### Each seed against seed 0 of its design

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| primary test (253) | A seed 1 vs A seed 0 | MAE | −0.002 [−0.008, +0.002] tie | −0.000 [−0.003, +0.002] tie | +0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | A seed 1 vs A seed 0 | probabilistic score | −0.000 [−0.003, +0.003] tie | −0.002 [−0.004, +0.000] tie | −0.002 [−0.004, +0.000] tie | −0.001 [−0.002, +0.000] tie |
| primary test (253) | A seed 2 vs A seed 0 | MAE | −0.002 [−0.008, +0.004] tie | −0.004 [−0.008, +0.001] tie | −0.002 [−0.005, +0.002] tie | −0.001 [−0.002, +0.001] tie |
| primary test (253) | A seed 2 vs A seed 0 | probabilistic score | −0.000 [−0.002, +0.002] tie | −0.001 [−0.003, +0.000] tie | −0.001 [−0.002, +0.001] tie | −0.001 [−0.001, +0.000] tie |
| primary test (253) | A without turbine seed 1 vs A without turbine seed 0 | MAE | −0.000 [−0.005, +0.004] tie | −0.001 [−0.003, +0.002] tie | −0.001 [−0.003, +0.000] tie | −0.001 [−0.002, −0.000] loses |
| primary test (253) | A without turbine seed 1 vs A without turbine seed 0 | probabilistic score | +0.001 [−0.001, +0.004] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| primary test (253) | A without turbine seed 2 vs A without turbine seed 0 | MAE | −0.001 [−0.005, +0.004] tie | −0.000 [−0.003, +0.002] tie | −0.001 [−0.003, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| primary test (253) | A without turbine seed 2 vs A without turbine seed 0 | probabilistic score | +0.001 [−0.001, +0.003] tie | −0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.000, +0.001] tie |
| primary test (253) | B seed 1 vs B seed 0 | MAE | +0.012 [−0.006, +0.032] tie | +0.009 [−0.003, +0.021] tie | +0.010 [+0.001, +0.019] beats | +0.004 [−0.001, +0.010] tie |
| primary test (253) | B seed 1 vs B seed 0 | probabilistic score | +0.006 [−0.010, +0.022] tie | +0.008 [−0.001, +0.019] tie | +0.011 [+0.001, +0.021] beats | +0.005 [−0.000, +0.011] tie |
| primary test (253) | B seed 2 vs B seed 0 | MAE | −0.005 [−0.024, +0.013] tie | −0.007 [−0.023, +0.009] tie | −0.003 [−0.018, +0.013] tie | +0.000 [−0.008, +0.009] tie |
| primary test (253) | B seed 2 vs B seed 0 | probabilistic score | −0.008 [−0.025, +0.009] tie | −0.005 [−0.022, +0.010] tie | +0.001 [−0.016, +0.018] tie | +0.001 [−0.007, +0.010] tie |
| primary test (253) | C seed 1 vs C seed 0 | MAE | −0.014 [−0.050, +0.015] tie | −0.009 [−0.042, +0.016] tie | −0.012 [−0.040, +0.009] tie | −0.014 [−0.028, −0.003] loses |
| primary test (253) | C seed 1 vs C seed 0 | probabilistic score | −0.017 [−0.056, +0.015] tie | −0.011 [−0.051, +0.019] tie | −0.014 [−0.045, +0.010] tie | −0.015 [−0.030, −0.003] loses |
| primary test (253) | C seed 2 vs C seed 0 | MAE | +0.000 [−0.029, +0.024] tie | +0.004 [−0.013, +0.018] tie | +0.004 [−0.011, +0.018] tie | −0.002 [−0.011, +0.007] tie |
| primary test (253) | C seed 2 vs C seed 0 | probabilistic score | +0.001 [−0.029, +0.026] tie | +0.001 [−0.018, +0.016] tie | +0.002 [−0.014, +0.017] tie | −0.002 [−0.012, +0.007] tie |
| Hill of Towie 2025 (194) | A seed 1 vs A seed 0 | MAE | +0.000 [−0.004, +0.005] tie | +0.001 [−0.002, +0.004] tie | +0.001 [−0.001, +0.002] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A seed 1 vs A seed 0 | probabilistic score | −0.000 [−0.002, +0.002] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| Hill of Towie 2025 (194) | A seed 2 vs A seed 0 | MAE | −0.000 [−0.004, +0.004] tie | −0.000 [−0.003, +0.003] tie | −0.000 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A seed 2 vs A seed 0 | probabilistic score | +0.000 [−0.001, +0.002] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.001 [−0.001, −0.000] loses |
| Hill of Towie 2025 (194) | A without turbine seed 1 vs A without turbine seed 0 | MAE | +0.001 [−0.002, +0.004] tie | −0.000 [−0.002, +0.002] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.003] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1 vs A without turbine seed 0 | probabilistic score | +0.000 [−0.001, +0.002] tie | +0.000 [−0.001, +0.001] tie | +0.001 [−0.000, +0.003] tie | +0.001 [−0.000, +0.002] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2 vs A without turbine seed 0 | MAE | +0.001 [−0.003, +0.005] tie | +0.000 [−0.003, +0.003] tie | −0.000 [−0.002, +0.002] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2 vs A without turbine seed 0 | probabilistic score | +0.000 [−0.001, +0.002] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| Hill of Towie 2025 (194) | B seed 1 vs B seed 0 | MAE | +0.001 [−0.010, +0.011] tie | +0.008 [−0.002, +0.017] tie | +0.003 [−0.006, +0.012] tie | +0.004 [−0.002, +0.010] tie |
| Hill of Towie 2025 (194) | B seed 1 vs B seed 0 | probabilistic score | +0.001 [−0.010, +0.010] tie | +0.010 [+0.001, +0.018] beats | +0.006 [−0.004, +0.015] tie | +0.003 [−0.002, +0.008] tie |
| Hill of Towie 2025 (194) | B seed 2 vs B seed 0 | MAE | −0.006 [−0.017, +0.006] tie | +0.005 [−0.007, +0.017] tie | −0.001 [−0.010, +0.009] tie | +0.002 [−0.003, +0.007] tie |
| Hill of Towie 2025 (194) | B seed 2 vs B seed 0 | probabilistic score | −0.008 [−0.022, +0.007] tie | +0.005 [−0.006, +0.016] tie | +0.000 [−0.009, +0.010] tie | +0.001 [−0.004, +0.005] tie |
| Hill of Towie 2025 (194) | C seed 1 vs C seed 0 | MAE | −0.005 [−0.019, +0.011] tie | −0.006 [−0.019, +0.007] tie | +0.001 [−0.013, +0.018] tie | +0.002 [−0.008, +0.015] tie |
| Hill of Towie 2025 (194) | C seed 1 vs C seed 0 | probabilistic score | −0.007 [−0.023, +0.011] tie | −0.008 [−0.022, +0.006] tie | −0.001 [−0.016, +0.017] tie | −0.000 [−0.011, +0.012] tie |
| Hill of Towie 2025 (194) | C seed 2 vs C seed 0 | MAE | +0.006 [−0.013, +0.026] tie | +0.003 [−0.010, +0.017] tie | +0.005 [−0.007, +0.018] tie | +0.002 [−0.006, +0.012] tie |
| Hill of Towie 2025 (194) | C seed 2 vs C seed 0 | probabilistic score | +0.007 [−0.011, +0.028] tie | +0.005 [−0.009, +0.018] tie | +0.006 [−0.007, +0.020] tie | +0.002 [−0.005, +0.010] tie |
| dense 2024 (7,633) | A seed 1 vs A seed 0 | MAE | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A seed 1 vs A seed 0 | probabilistic score | −0.002 [−0.004, −0.001] loses | −0.002 [−0.003, −0.001] loses | −0.002 [−0.003, −0.001] loses | −0.001 [−0.001, −0.000] loses |
| dense 2024 (7,633) | A seed 2 vs A seed 0 | MAE | −0.001 [−0.003, +0.001] tie | −0.000 [−0.002, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A seed 2 vs A seed 0 | probabilistic score | −0.001 [−0.002, −0.000] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.001, −0.000] loses | −0.001 [−0.001, −0.000] loses |
| dense 2024 (7,633) | A without turbine seed 1 vs A without turbine seed 0 | MAE | −0.001 [−0.003, −0.000] loses | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, −0.000] loses |
| dense 2024 (7,633) | A without turbine seed 1 vs A without turbine seed 0 | probabilistic score | −0.001 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A without turbine seed 2 vs A without turbine seed 0 | MAE | −0.001 [−0.003, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A without turbine seed 2 vs A without turbine seed 0 | probabilistic score | −0.000 [−0.001, +0.001] tie | −0.000 [−0.000, +0.000] tie | +0.000 [−0.000, +0.000] tie | −0.000 [−0.000, +0.000] tie |
| dense 2024 (7,633) | C seed 1 vs C seed 0 | MAE | −0.001 [−0.027, +0.018] tie | −0.006 [−0.027, +0.011] tie | −0.008 [−0.027, +0.007] tie | −0.010 [−0.019, −0.002] loses |
| dense 2024 (7,633) | C seed 1 vs C seed 0 | probabilistic score | −0.001 [−0.027, +0.020] tie | −0.006 [−0.028, +0.012] tie | −0.008 [−0.028, +0.008] tie | −0.012 [−0.021, −0.004] loses |
| dense 2024 (7,633) | C seed 2 vs C seed 0 | MAE | +0.012 [+0.001, +0.023] beats | +0.007 [−0.001, +0.015] tie | +0.006 [−0.002, +0.013] tie | +0.001 [−0.004, +0.006] tie |
| dense 2024 (7,633) | C seed 2 vs C seed 0 | probabilistic score | +0.013 [+0.003, +0.024] beats | +0.008 [−0.001, +0.017] tie | +0.006 [−0.002, +0.014] tie | +0.000 [−0.005, +0.006] tie |
| dense Hill of Towie 2025 (5,804) | A seed 1 vs A seed 0 | MAE | −0.001 [−0.004, +0.001] tie | −0.001 [−0.002, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.001 [−0.001, −0.000] loses |
| dense Hill of Towie 2025 (5,804) | A seed 1 vs A seed 0 | probabilistic score | −0.001 [−0.003, −0.000] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.001, +0.000] tie | −0.001 [−0.001, −0.000] loses |
| dense Hill of Towie 2025 (5,804) | A seed 2 vs A seed 0 | MAE | −0.002 [−0.004, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A seed 2 vs A seed 0 | probabilistic score | −0.002 [−0.003, −0.001] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.001, −0.001] loses |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1 vs A without turbine seed 0 | MAE | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1 vs A without turbine seed 0 | probabilistic score | −0.000 [−0.001, +0.000] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2 vs A without turbine seed 0 | MAE | +0.000 [−0.002, +0.002] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2 vs A without turbine seed 0 | probabilistic score | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie | −0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | C seed 1 vs C seed 0 | MAE | +0.003 [−0.014, +0.020] tie | +0.001 [−0.010, +0.014] tie | +0.003 [−0.007, +0.013] tie | +0.002 [−0.004, +0.008] tie |
| dense Hill of Towie 2025 (5,804) | C seed 1 vs C seed 0 | probabilistic score | −0.001 [−0.017, +0.018] tie | −0.003 [−0.015, +0.010] tie | −0.001 [−0.012, +0.010] tie | −0.001 [−0.008, +0.006] tie |
| dense Hill of Towie 2025 (5,804) | C seed 2 vs C seed 0 | MAE | +0.002 [−0.015, +0.017] tie | +0.005 [−0.005, +0.014] tie | +0.004 [−0.005, +0.013] tie | +0.005 [−0.001, +0.012] tie |
| dense Hill of Towie 2025 (5,804) | C seed 2 vs C seed 0 | probabilistic score | +0.003 [−0.016, +0.020] tie | +0.005 [−0.005, +0.015] tie | +0.005 [−0.005, +0.014] tie | +0.006 [−0.001, +0.014] tie |

### Seed pairings: B and C against A (24 h MAE skill, 97.5% interval; whole criterion)

| Windows | Design | against A seed 0 | against A seed 1 | against A seed 2 |
|---|---|---|---|---|
| primary test (253) | B seed 0 | −0.229 [−0.375, −0.095], does not meet | −0.226 [−0.373, −0.092], does not meet | −0.226 [−0.372, −0.091], does not meet |
| primary test (253) | B seed 1 | −0.214 [−0.351, −0.079], does not meet | −0.211 [−0.348, −0.079], does not meet | −0.211 [−0.349, −0.076], does not meet |
| primary test (253) | B seed 2 | −0.235 [−0.383, −0.099], does not meet | −0.232 [−0.380, −0.095], does not meet | −0.233 [−0.378, −0.096], does not meet |
| primary test (253) | C seed 0 | −0.169 [−0.231, −0.116], does not meet | −0.166 [−0.230, −0.112], does not meet | −0.166 [−0.231, −0.112], does not meet |
| primary test (253) | C seed 1 | −0.185 [−0.256, −0.128], does not meet | −0.183 [−0.252, −0.126], does not meet | −0.183 [−0.254, −0.126], does not meet |
| primary test (253) | C seed 2 | −0.169 [−0.229, −0.119], does not meet | −0.166 [−0.224, −0.116], does not meet | −0.166 [−0.228, −0.117], does not meet |
| Hill of Towie 2025 (194) | B seed 0 | −0.183 [−0.267, −0.107], does not meet | −0.183 [−0.267, −0.107], does not meet | −0.182 [−0.266, −0.107], does not meet |
| Hill of Towie 2025 (194) | B seed 1 | −0.182 [−0.266, −0.104], does not meet | −0.182 [−0.266, −0.104], does not meet | −0.181 [−0.264, −0.103], does not meet |
| Hill of Towie 2025 (194) | B seed 2 | −0.189 [−0.276, −0.111], does not meet | −0.190 [−0.278, −0.112], does not meet | −0.189 [−0.275, −0.111], does not meet |
| Hill of Towie 2025 (194) | C seed 0 | −0.210 [−0.279, −0.145], does not meet | −0.210 [−0.282, −0.145], does not meet | −0.209 [−0.279, −0.145], does not meet |
| Hill of Towie 2025 (194) | C seed 1 | −0.215 [−0.289, −0.151], does not meet | −0.216 [−0.291, −0.151], does not meet | −0.215 [−0.288, −0.151], does not meet |
| Hill of Towie 2025 (194) | C seed 2 | −0.202 [−0.272, −0.145], does not meet | −0.203 [−0.275, −0.145], does not meet | −0.202 [−0.271, −0.144], does not meet |
| dense 2024 (7,633) | C seed 0 | −0.098 [−0.122, −0.075], does not meet | −0.098 [−0.121, −0.075], does not meet | −0.097 [−0.121, −0.073], does not meet |
| dense 2024 (7,633) | C seed 1 | −0.100 [−0.136, −0.073], does not meet | −0.099 [−0.136, −0.073], does not meet | −0.098 [−0.135, −0.071], does not meet |
| dense 2024 (7,633) | C seed 2 | −0.085 [−0.109, −0.061], does not meet | −0.085 [−0.108, −0.061], does not meet | −0.084 [−0.107, −0.060], does not meet |
| dense Hill of Towie 2025 (5,804) | C seed 0 | −0.180 [−0.227, −0.147], does not meet | −0.178 [−0.226, −0.145], does not meet | −0.178 [−0.226, −0.144], does not meet |
| dense Hill of Towie 2025 (5,804) | C seed 1 | −0.177 [−0.221, −0.142], does not meet | −0.175 [−0.220, −0.139], does not meet | −0.175 [−0.219, −0.140], does not meet |
| dense Hill of Towie 2025 (5,804) | C seed 2 | −0.178 [−0.227, −0.142], does not meet | −0.176 [−0.225, −0.140], does not meet | −0.176 [−0.225, −0.140], does not meet |

### Seed pairings: B and C against A without turbine

| Windows | Design | against A without turbine seed 0 | against A without turbine seed 1 | against A without turbine seed 2 |
|---|---|---|---|---|
| primary test (253) | B seed 0 | −0.177 [−0.311, −0.057], does not meet | −0.177 [−0.309, −0.057], does not meet | −0.176 [−0.309, −0.059], does not meet |
| primary test (253) | B seed 1 | −0.163 [−0.292, −0.044], does not meet | −0.162 [−0.290, −0.045], does not meet | −0.162 [−0.291, −0.044], does not meet |
| primary test (253) | B seed 2 | −0.183 [−0.319, −0.061], does not meet | −0.183 [−0.320, −0.061], does not meet | −0.183 [−0.316, −0.061], does not meet |
| primary test (253) | C seed 0 | −0.119 [−0.188, −0.060], does not meet | −0.119 [−0.188, −0.059], does not meet | −0.119 [−0.188, −0.058], does not meet |
| primary test (253) | C seed 1 | −0.135 [−0.204, −0.071], does not meet | −0.135 [−0.202, −0.071], does not meet | −0.135 [−0.203, −0.071], does not meet |
| primary test (253) | C seed 2 | −0.119 [−0.182, −0.059], does not meet | −0.119 [−0.184, −0.059], does not meet | −0.118 [−0.184, −0.060], does not meet |
| Hill of Towie 2025 (194) | B seed 0 | −0.115 [−0.183, −0.041], does not meet | −0.116 [−0.184, −0.043], does not meet | −0.115 [−0.182, −0.044], does not meet |
| Hill of Towie 2025 (194) | B seed 1 | −0.113 [−0.183, −0.043], does not meet | −0.115 [−0.183, −0.043], does not meet | −0.114 [−0.183, −0.044], does not meet |
| Hill of Towie 2025 (194) | B seed 2 | −0.121 [−0.189, −0.049], does not meet | −0.122 [−0.190, −0.049], does not meet | −0.122 [−0.188, −0.050], does not meet |
| Hill of Towie 2025 (194) | C seed 0 | −0.140 [−0.202, −0.082], does not meet | −0.141 [−0.203, −0.084], does not meet | −0.141 [−0.201, −0.084], does not meet |
| Hill of Towie 2025 (194) | C seed 1 | −0.145 [−0.211, −0.091], does not meet | −0.146 [−0.213, −0.092], does not meet | −0.146 [−0.211, −0.093], does not meet |
| Hill of Towie 2025 (194) | C seed 2 | −0.133 [−0.196, −0.079], does not meet | −0.134 [−0.198, −0.081], does not meet | −0.134 [−0.195, −0.080], does not meet |
| dense 2024 (7,633) | C seed 0 | −0.062 [−0.093, −0.030], does not meet | −0.061 [−0.091, −0.029], does not meet | −0.061 [−0.092, −0.029], does not meet |
| dense 2024 (7,633) | C seed 1 | −0.064 [−0.104, −0.028], does not meet | −0.062 [−0.102, −0.027], does not meet | −0.062 [−0.102, −0.027], does not meet |
| dense 2024 (7,633) | C seed 2 | −0.049 [−0.078, −0.018], does not meet | −0.048 [−0.076, −0.016], does not meet | −0.048 [−0.076, −0.017], does not meet |
| dense Hill of Towie 2025 (5,804) | C seed 0 | −0.105 [−0.154, −0.067], does not meet | −0.104 [−0.152, −0.066], does not meet | −0.105 [−0.154, −0.067], does not meet |
| dense Hill of Towie 2025 (5,804) | C seed 1 | −0.102 [−0.142, −0.071], does not meet | −0.101 [−0.141, −0.070], does not meet | −0.102 [−0.142, −0.071], does not meet |
| dense Hill of Towie 2025 (5,804) | C seed 2 | −0.103 [−0.149, −0.066], does not meet | −0.102 [−0.148, −0.065], does not meet | −0.103 [−0.150, −0.066], does not meet |

### Does any seed change a verdict

| Windows | Design | Against | Reference pairing | Pairings meeting the criterion | Criterion differs from the reference in | Verdicts differ from the reference in |
|---|---|---|---|---|---|---|
| primary test (253) | B | A | frozen B vs frozen A | 0 of 9 | none | none |
| primary test (253) | B | A without turbine | B seed 0 vs A without turbine seed 0 | 0 of 9 | none | none |
| primary test (253) | C | A | frozen C vs frozen A | 0 of 9 | none | none |
| primary test (253) | C | A without turbine | C seed 0 vs A without turbine seed 0 | 0 of 9 | none | none |
| Hill of Towie 2025 (194) | B | A | frozen B vs frozen A | 0 of 9 | none | none |
| Hill of Towie 2025 (194) | B | A without turbine | B seed 0 vs A without turbine seed 0 | 0 of 9 | none | none |
| Hill of Towie 2025 (194) | C | A | frozen C vs frozen A | 0 of 9 | none | none |
| Hill of Towie 2025 (194) | C | A without turbine | C seed 0 vs A without turbine seed 0 | 0 of 9 | none | none |
| dense 2024 (7,633) | C | A | frozen C vs frozen A | 0 of 9 | none | none |
| dense 2024 (7,633) | C | A without turbine | C seed 0 vs A without turbine seed 0 | 0 of 9 | none | none |
| dense Hill of Towie 2025 (5,804) | C | A | frozen C vs frozen A | 0 of 9 | none | none |
| dense Hill of Towie 2025 (5,804) | C | A without turbine | C seed 0 vs A without turbine seed 0 | 0 of 9 | none | none |

### Same seed: B and C against A and against A without turbine, every horizon

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| primary test (253) | B seed 0 vs A seed 0 | MAE | −0.229 [−0.375, −0.095] loses | −0.219 [−0.304, −0.135] loses | −0.202 [−0.270, −0.139] loses | −0.052 [−0.085, −0.022] loses |
| primary test (253) | B seed 0 vs A seed 0 | probabilistic score | −0.237 [−0.375, −0.088] loses | −0.239 [−0.323, −0.155] loses | −0.221 [−0.284, −0.155] loses | −0.072 [−0.103, −0.042] loses |
| primary test (253) | B seed 1 vs A seed 1 | MAE | −0.211 [−0.348, −0.079] loses | −0.207 [−0.291, −0.124] loses | −0.191 [−0.255, −0.128] loses | −0.048 [−0.078, −0.020] loses |
| primary test (253) | B seed 1 vs A seed 1 | probabilistic score | −0.230 [−0.367, −0.083] loses | −0.227 [−0.306, −0.146] loses | −0.206 [−0.265, −0.143] loses | −0.065 [−0.093, −0.039] loses |
| primary test (253) | B seed 2 vs A seed 2 | MAE | −0.233 [−0.378, −0.096] loses | −0.222 [−0.317, −0.132] loses | −0.204 [−0.278, −0.135] loses | −0.051 [−0.081, −0.023] loses |
| primary test (253) | B seed 2 vs A seed 2 | probabilistic score | −0.246 [−0.386, −0.095] loses | −0.244 [−0.334, −0.155] loses | −0.218 [−0.286, −0.148] loses | −0.070 [−0.098, −0.044] loses |
| primary test (253) | B seed 0 vs A without turbine seed 0 | MAE | −0.177 [−0.311, −0.057] loses | −0.186 [−0.266, −0.109] loses | −0.171 [−0.233, −0.113] loses | −0.053 [−0.081, −0.027] loses |
| primary test (253) | B seed 0 vs A without turbine seed 0 | probabilistic score | −0.185 [−0.318, −0.061] loses | −0.205 [−0.285, −0.128] loses | −0.185 [−0.247, −0.124] loses | −0.069 [−0.097, −0.043] loses |
| primary test (253) | B seed 1 vs A without turbine seed 1 | MAE | −0.162 [−0.290, −0.045] loses | −0.174 [−0.250, −0.100] loses | −0.158 [−0.214, −0.103] loses | −0.047 [−0.072, −0.023] loses |
| primary test (253) | B seed 1 vs A without turbine seed 1 | probabilistic score | −0.179 [−0.306, −0.055] loses | −0.194 [−0.268, −0.120] loses | −0.171 [−0.226, −0.116] loses | −0.063 [−0.087, −0.040] loses |
| primary test (253) | B seed 2 vs A without turbine seed 2 | MAE | −0.183 [−0.316, −0.061] loses | −0.193 [−0.279, −0.114] loses | −0.173 [−0.238, −0.113] loses | −0.052 [−0.076, −0.028] loses |
| primary test (253) | B seed 2 vs A without turbine seed 2 | probabilistic score | −0.195 [−0.326, −0.062] loses | −0.211 [−0.295, −0.131] loses | −0.183 [−0.249, −0.119] loses | −0.069 [−0.092, −0.044] loses |
| primary test (253) | C seed 0 vs A seed 0 | MAE | −0.169 [−0.231, −0.116] loses | −0.122 [−0.158, −0.089] loses | −0.099 [−0.129, −0.071] loses | −0.045 [−0.063, −0.027] loses |
| primary test (253) | C seed 0 vs A seed 0 | probabilistic score | −0.167 [−0.228, −0.115] loses | −0.131 [−0.169, −0.097] loses | −0.114 [−0.145, −0.085] loses | −0.076 [−0.093, −0.058] loses |
| primary test (253) | C seed 1 vs A seed 1 | MAE | −0.183 [−0.252, −0.126] loses | −0.131 [−0.185, −0.089] loses | −0.112 [−0.158, −0.076] loses | −0.059 [−0.083, −0.040] loses |
| primary test (253) | C seed 1 vs A seed 1 | probabilistic score | −0.186 [−0.258, −0.126] loses | −0.142 [−0.201, −0.096] loses | −0.128 [−0.175, −0.089] loses | −0.091 [−0.116, −0.070] loses |
| primary test (253) | C seed 2 vs A seed 2 | MAE | −0.166 [−0.228, −0.117] loses | −0.114 [−0.156, −0.079] loses | −0.093 [−0.127, −0.064] loses | −0.046 [−0.064, −0.030] loses |
| primary test (253) | C seed 2 vs A seed 2 | probabilistic score | −0.166 [−0.222, −0.117] loses | −0.129 [−0.169, −0.093] loses | −0.110 [−0.143, −0.082] loses | −0.077 [−0.095, −0.060] loses |
| primary test (253) | C seed 0 vs A without turbine seed 0 | MAE | −0.119 [−0.188, −0.060] loses | −0.092 [−0.134, −0.050] loses | −0.071 [−0.108, −0.034] loses | −0.045 [−0.067, −0.024] loses |
| primary test (253) | C seed 0 vs A without turbine seed 0 | probabilistic score | −0.117 [−0.188, −0.058] loses | −0.100 [−0.142, −0.059] loses | −0.081 [−0.118, −0.046] loses | −0.073 [−0.095, −0.051] loses |
| primary test (253) | C seed 1 vs A without turbine seed 1 | MAE | −0.135 [−0.202, −0.071] loses | −0.100 [−0.151, −0.053] loses | −0.081 [−0.125, −0.040] loses | −0.059 [−0.082, −0.037] loses |
| primary test (253) | C seed 1 vs A without turbine seed 1 | probabilistic score | −0.138 [−0.214, −0.071] loses | −0.111 [−0.166, −0.061] loses | −0.095 [−0.142, −0.053] loses | −0.089 [−0.113, −0.065] loses |
| primary test (253) | C seed 2 vs A without turbine seed 2 | MAE | −0.118 [−0.184, −0.060] loses | −0.087 [−0.132, −0.046] loses | −0.065 [−0.102, −0.029] loses | −0.047 [−0.067, −0.027] loses |
| primary test (253) | C seed 2 vs A without turbine seed 2 | probabilistic score | −0.118 [−0.184, −0.056] loses | −0.098 [−0.145, −0.057] loses | −0.078 [−0.116, −0.043] loses | −0.075 [−0.097, −0.055] loses |
| Hill of Towie 2025 (194) | B seed 0 vs A seed 0 | MAE | −0.183 [−0.267, −0.107] loses | −0.213 [−0.271, −0.165] loses | −0.179 [−0.223, −0.136] loses | −0.073 [−0.103, −0.042] loses |
| Hill of Towie 2025 (194) | B seed 0 vs A seed 0 | probabilistic score | −0.208 [−0.295, −0.124] loses | −0.248 [−0.299, −0.199] loses | −0.212 [−0.250, −0.172] loses | −0.106 [−0.142, −0.073] loses |
| Hill of Towie 2025 (194) | B seed 1 vs A seed 1 | MAE | −0.182 [−0.266, −0.104] loses | −0.205 [−0.259, −0.158] loses | −0.176 [−0.220, −0.134] loses | −0.068 [−0.098, −0.038] loses |
| Hill of Towie 2025 (194) | B seed 1 vs A seed 1 | probabilistic score | −0.207 [−0.294, −0.121] loses | −0.236 [−0.285, −0.190] loses | −0.205 [−0.243, −0.166] loses | −0.103 [−0.136, −0.070] loses |
| Hill of Towie 2025 (194) | B seed 2 vs A seed 2 | MAE | −0.189 [−0.275, −0.111] loses | −0.207 [−0.262, −0.158] loses | −0.179 [−0.220, −0.138] loses | −0.069 [−0.099, −0.040] loses |
| Hill of Towie 2025 (194) | B seed 2 vs A seed 2 | probabilistic score | −0.218 [−0.313, −0.131] loses | −0.241 [−0.292, −0.194] loses | −0.212 [−0.248, −0.174] loses | −0.104 [−0.138, −0.072] loses |
| Hill of Towie 2025 (194) | B seed 0 vs A without turbine seed 0 | MAE | −0.115 [−0.183, −0.041] loses | −0.126 [−0.173, −0.081] loses | −0.095 [−0.130, −0.058] loses | −0.037 [−0.066, −0.008] loses |
| Hill of Towie 2025 (194) | B seed 0 vs A without turbine seed 0 | probabilistic score | −0.151 [−0.225, −0.069] loses | −0.168 [−0.218, −0.120] loses | −0.139 [−0.171, −0.101] loses | −0.080 [−0.113, −0.047] loses |
| Hill of Towie 2025 (194) | B seed 1 vs A without turbine seed 1 | MAE | −0.115 [−0.183, −0.043] loses | −0.118 [−0.162, −0.074] loses | −0.093 [−0.128, −0.055] loses | −0.033 [−0.059, −0.008] loses |
| Hill of Towie 2025 (194) | B seed 1 vs A without turbine seed 1 | probabilistic score | −0.150 [−0.224, −0.068] loses | −0.157 [−0.204, −0.110] loses | −0.133 [−0.166, −0.096] loses | −0.077 [−0.109, −0.047] loses |
| Hill of Towie 2025 (194) | B seed 2 vs A without turbine seed 2 | MAE | −0.122 [−0.188, −0.050] loses | −0.121 [−0.166, −0.077] loses | −0.096 [−0.129, −0.059] loses | −0.034 [−0.063, −0.006] loses |
| Hill of Towie 2025 (194) | B seed 2 vs A without turbine seed 2 | probabilistic score | −0.160 [−0.238, −0.076] loses | −0.163 [−0.208, −0.115] loses | −0.138 [−0.170, −0.101] loses | −0.078 [−0.111, −0.047] loses |
| Hill of Towie 2025 (194) | C seed 0 vs A seed 0 | MAE | −0.210 [−0.279, −0.145] loses | −0.224 [−0.269, −0.185] loses | −0.203 [−0.235, −0.173] loses | −0.110 [−0.129, −0.091] loses |
| Hill of Towie 2025 (194) | C seed 0 vs A seed 0 | probabilistic score | −0.224 [−0.291, −0.158] loses | −0.245 [−0.288, −0.209] loses | −0.226 [−0.255, −0.196] loses | −0.143 [−0.160, −0.126] loses |
| Hill of Towie 2025 (194) | C seed 1 vs A seed 1 | MAE | −0.216 [−0.291, −0.151] loses | −0.232 [−0.285, −0.188] loses | −0.202 [−0.238, −0.170] loses | −0.107 [−0.132, −0.084] loses |
| Hill of Towie 2025 (194) | C seed 1 vs A seed 1 | probabilistic score | −0.232 [−0.299, −0.172] loses | −0.255 [−0.306, −0.214] loses | −0.227 [−0.262, −0.194] loses | −0.143 [−0.168, −0.119] loses |
| Hill of Towie 2025 (194) | C seed 2 vs A seed 2 | MAE | −0.202 [−0.271, −0.144] loses | −0.220 [−0.264, −0.180] loses | −0.196 [−0.228, −0.166] loses | −0.106 [−0.127, −0.086] loses |
| Hill of Towie 2025 (194) | C seed 2 vs A seed 2 | probabilistic score | −0.215 [−0.281, −0.156] loses | −0.239 [−0.283, −0.203] loses | −0.218 [−0.249, −0.187] loses | −0.139 [−0.160, −0.119] loses |
| Hill of Towie 2025 (194) | C seed 0 vs A without turbine seed 0 | MAE | −0.140 [−0.202, −0.082] loses | −0.136 [−0.174, −0.107] loses | −0.118 [−0.149, −0.089] loses | −0.072 [−0.090, −0.053] loses |
| Hill of Towie 2025 (194) | C seed 0 vs A without turbine seed 0 | probabilistic score | −0.166 [−0.227, −0.102] loses | −0.165 [−0.200, −0.132] loses | −0.151 [−0.184, −0.118] loses | −0.116 [−0.134, −0.094] loses |
| Hill of Towie 2025 (194) | C seed 1 vs A without turbine seed 1 | MAE | −0.146 [−0.213, −0.092] loses | −0.143 [−0.186, −0.110] loses | −0.118 [−0.153, −0.088] loses | −0.071 [−0.097, −0.046] loses |
| Hill of Towie 2025 (194) | C seed 1 vs A without turbine seed 1 | probabilistic score | −0.174 [−0.231, −0.118] loses | −0.175 [−0.217, −0.140] loses | −0.153 [−0.186, −0.121] loses | −0.117 [−0.143, −0.089] loses |
| Hill of Towie 2025 (194) | C seed 2 vs A without turbine seed 2 | MAE | −0.134 [−0.195, −0.080] loses | −0.133 [−0.169, −0.103] loses | −0.112 [−0.144, −0.085] loses | −0.069 [−0.092, −0.047] loses |
| Hill of Towie 2025 (194) | C seed 2 vs A without turbine seed 2 | probabilistic score | −0.158 [−0.219, −0.102] loses | −0.160 [−0.199, −0.125] loses | −0.144 [−0.178, −0.112] loses | −0.113 [−0.137, −0.088] loses |

### Same seed: success criterion

| Windows | Design | Against | 1. MAE 24 h, 97.5% | 2. MAE 48, 72, 168 h, 95% | 3. prob. score 24, 48, 72, 168 h, 95% | Met |
|---|---|---|---|---|---|---|
| primary test (253) | B seed 0 | A seed 0 | −0.229 [−0.375, −0.095] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | B seed 1 | A seed 1 | −0.211 [−0.348, −0.079] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | B seed 2 | A seed 2 | −0.233 [−0.378, −0.096] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | B seed 0 | A without turbine seed 0 | −0.177 [−0.311, −0.057] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | B seed 1 | A without turbine seed 1 | −0.162 [−0.290, −0.045] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | B seed 2 | A without turbine seed 2 | −0.183 [−0.316, −0.061] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | C seed 0 | A seed 0 | −0.169 [−0.231, −0.116] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | C seed 1 | A seed 1 | −0.183 [−0.252, −0.126] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | C seed 2 | A seed 2 | −0.166 [−0.228, −0.117] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | C seed 0 | A without turbine seed 0 | −0.119 [−0.188, −0.060] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | C seed 1 | A without turbine seed 1 | −0.135 [−0.202, −0.071] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| primary test (253) | C seed 2 | A without turbine seed 2 | −0.118 [−0.184, −0.060] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | B seed 0 | A seed 0 | −0.183 [−0.267, −0.107] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | B seed 1 | A seed 1 | −0.182 [−0.266, −0.104] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | B seed 2 | A seed 2 | −0.189 [−0.275, −0.111] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | B seed 0 | A without turbine seed 0 | −0.115 [−0.183, −0.041] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | B seed 1 | A without turbine seed 1 | −0.115 [−0.183, −0.043] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | B seed 2 | A without turbine seed 2 | −0.122 [−0.188, −0.050] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | C seed 0 | A seed 0 | −0.210 [−0.279, −0.145] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | C seed 1 | A seed 1 | −0.216 [−0.291, −0.151] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | C seed 2 | A seed 2 | −0.202 [−0.271, −0.144] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | C seed 0 | A without turbine seed 0 | −0.140 [−0.202, −0.082] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | C seed 1 | A without turbine seed 1 | −0.146 [−0.213, −0.092] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| Hill of Towie 2025 (194) | C seed 2 | A without turbine seed 2 | −0.134 [−0.195, −0.080] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense 2024 (7,633) | C seed 0 | A seed 0 | −0.098 [−0.122, −0.075] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense 2024 (7,633) | C seed 1 | A seed 1 | −0.099 [−0.136, −0.073] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense 2024 (7,633) | C seed 2 | A seed 2 | −0.084 [−0.107, −0.060] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense 2024 (7,633) | C seed 0 | A without turbine seed 0 | −0.062 [−0.093, −0.030] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense 2024 (7,633) | C seed 1 | A without turbine seed 1 | −0.062 [−0.102, −0.027] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense 2024 (7,633) | C seed 2 | A without turbine seed 2 | −0.048 [−0.076, −0.017] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense Hill of Towie 2025 (5,804) | C seed 0 | A seed 0 | −0.180 [−0.227, −0.147] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense Hill of Towie 2025 (5,804) | C seed 1 | A seed 1 | −0.175 [−0.220, −0.139] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense Hill of Towie 2025 (5,804) | C seed 2 | A seed 2 | −0.176 [−0.225, −0.140] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense Hill of Towie 2025 (5,804) | C seed 0 | A without turbine seed 0 | −0.105 [−0.154, −0.067] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense Hill of Towie 2025 (5,804) | C seed 1 | A without turbine seed 1 | −0.101 [−0.141, −0.070] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |
| dense Hill of Towie 2025 (5,804) | C seed 2 | A without turbine seed 2 | −0.103 [−0.150, −0.066] not met | loses, loses, loses: not met | loses, loses, loses, loses: not met | no |

### A without turbine against A and against the fitted curve

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| primary test (253) | A without turbine seed 0 vs A seed 0 | MAE | −0.044 [−0.091, +0.000] tie | −0.028 [−0.058, +0.000] tie | −0.027 [−0.052, −0.001] loses | +0.000 [−0.014, +0.016] tie |
| primary test (253) | A without turbine seed 0 vs A seed 0 | probabilistic score | −0.044 [−0.081, −0.008] loses | −0.029 [−0.053, −0.005] loses | −0.031 [−0.050, −0.010] loses | −0.002 [−0.014, +0.009] tie |
| primary test (253) | A without turbine seed 1 vs A seed 1 | MAE | −0.042 [−0.091, +0.002] tie | −0.028 [−0.059, +0.002] tie | −0.028 [−0.055, −0.001] loses | −0.001 [−0.015, +0.015] tie |
| primary test (253) | A without turbine seed 1 vs A seed 1 | probabilistic score | −0.043 [−0.080, −0.008] loses | −0.028 [−0.052, −0.004] loses | −0.030 [−0.050, −0.009] loses | −0.002 [−0.013, +0.010] tie |
| primary test (253) | A without turbine seed 2 vs A seed 2 | MAE | −0.042 [−0.093, +0.003] tie | −0.025 [−0.057, +0.006] tie | −0.027 [−0.054, +0.001] tie | +0.001 [−0.014, +0.016] tie |
| primary test (253) | A without turbine seed 2 vs A seed 2 | probabilistic score | −0.043 [−0.080, −0.007] loses | −0.028 [−0.052, −0.004] loses | −0.030 [−0.050, −0.009] loses | −0.002 [−0.013, +0.010] tie |
| primary test (253) | A without turbine seed 0 vs weather → fitted curve | MAE | +0.145 [+0.098, +0.193] beats | +0.112 [+0.079, +0.147] beats | +0.095 [+0.068, +0.123] beats | +0.028 [+0.013, +0.044] beats |
| primary test (253) | A without turbine seed 0 vs weather → fitted curve | probabilistic score | +0.349 [+0.316, +0.382] beats | +0.327 [+0.304, +0.351] beats | +0.309 [+0.290, +0.328] beats | +0.238 [+0.226, +0.250] beats |
| primary test (253) | A without turbine seed 1 vs weather → fitted curve | MAE | +0.144 [+0.097, +0.194] beats | +0.111 [+0.079, +0.147] beats | +0.094 [+0.066, +0.122] beats | +0.027 [+0.012, +0.043] beats |
| primary test (253) | A without turbine seed 1 vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.383] beats | +0.326 [+0.304, +0.350] beats | +0.308 [+0.290, +0.327] beats | +0.238 [+0.226, +0.250] beats |
| primary test (253) | A without turbine seed 2 vs weather → fitted curve | MAE | +0.144 [+0.098, +0.194] beats | +0.111 [+0.079, +0.146] beats | +0.094 [+0.067, +0.122] beats | +0.027 [+0.013, +0.044] beats |
| primary test (253) | A without turbine seed 2 vs weather → fitted curve | probabilistic score | +0.349 [+0.317, +0.383] beats | +0.326 [+0.304, +0.351] beats | +0.309 [+0.291, +0.328] beats | +0.238 [+0.226, +0.251] beats |
| Hill of Towie 2025 (194) | A without turbine seed 0 vs A seed 0 | MAE | −0.061 [−0.096, −0.028] loses | −0.077 [−0.102, −0.050] loses | −0.076 [−0.099, −0.054] loses | −0.035 [−0.050, −0.021] loses |
| Hill of Towie 2025 (194) | A without turbine seed 0 vs A seed 0 | probabilistic score | −0.050 [−0.076, −0.023] loses | −0.068 [−0.090, −0.044] loses | −0.065 [−0.087, −0.043] loses | −0.024 [−0.036, −0.014] loses |
| Hill of Towie 2025 (194) | A without turbine seed 1 vs A seed 1 | MAE | −0.060 [−0.097, −0.027] loses | −0.078 [−0.103, −0.050] loses | −0.076 [−0.099, −0.054] loses | −0.033 [−0.048, −0.019] loses |
| Hill of Towie 2025 (194) | A without turbine seed 1 vs A seed 1 | probabilistic score | −0.049 [−0.076, −0.022] loses | −0.068 [−0.090, −0.044] loses | −0.064 [−0.087, −0.042] loses | −0.023 [−0.035, −0.013] loses |
| Hill of Towie 2025 (194) | A without turbine seed 2 vs A seed 2 | MAE | −0.060 [−0.094, −0.028] loses | −0.076 [−0.102, −0.049] loses | −0.076 [−0.099, −0.053] loses | −0.034 [−0.049, −0.020] loses |
| Hill of Towie 2025 (194) | A without turbine seed 2 vs A seed 2 | probabilistic score | −0.050 [−0.077, −0.022] loses | −0.068 [−0.090, −0.044] loses | −0.065 [−0.087, −0.043] loses | −0.024 [−0.035, −0.014] loses |
| Hill of Towie 2025 (194) | A without turbine seed 0 vs weather → fitted curve | MAE | +0.092 [+0.050, +0.137] beats | +0.079 [+0.049, +0.110] beats | +0.066 [+0.040, +0.092] beats | +0.022 [+0.006, +0.037] beats |
| Hill of Towie 2025 (194) | A without turbine seed 0 vs weather → fitted curve | probabilistic score | +0.317 [+0.288, +0.348] beats | +0.308 [+0.286, +0.329] beats | +0.298 [+0.280, +0.315] beats | +0.247 [+0.236, +0.260] beats |
| Hill of Towie 2025 (194) | A without turbine seed 1 vs weather → fitted curve | MAE | +0.093 [+0.050, +0.139] beats | +0.079 [+0.049, +0.110] beats | +0.067 [+0.041, +0.092] beats | +0.023 [+0.009, +0.038] beats |
| Hill of Towie 2025 (194) | A without turbine seed 1 vs weather → fitted curve | probabilistic score | +0.317 [+0.288, +0.348] beats | +0.308 [+0.286, +0.329] beats | +0.299 [+0.281, +0.316] beats | +0.248 [+0.236, +0.261] beats |
| Hill of Towie 2025 (194) | A without turbine seed 2 vs weather → fitted curve | MAE | +0.093 [+0.051, +0.138] beats | +0.079 [+0.050, +0.109] beats | +0.066 [+0.040, +0.091] beats | +0.022 [+0.006, +0.037] beats |
| Hill of Towie 2025 (194) | A without turbine seed 2 vs weather → fitted curve | probabilistic score | +0.317 [+0.288, +0.348] beats | +0.308 [+0.286, +0.329] beats | +0.298 [+0.281, +0.315] beats | +0.247 [+0.236, +0.260] beats |
| dense 2024 (7,633) | A without turbine seed 0 vs A seed 0 | MAE | −0.034 [−0.056, −0.013] loses | −0.034 [−0.051, −0.018] loses | −0.028 [−0.043, −0.014] loses | −0.006 [−0.015, +0.003] tie |
| dense 2024 (7,633) | A without turbine seed 0 vs A seed 0 | probabilistic score | −0.037 [−0.054, −0.021] loses | −0.036 [−0.050, −0.023] loses | −0.030 [−0.042, −0.018] loses | −0.006 [−0.014, +0.001] tie |
| dense 2024 (7,633) | A without turbine seed 1 vs A seed 1 | MAE | −0.035 [−0.058, −0.015] loses | −0.034 [−0.053, −0.018] loses | −0.029 [−0.045, −0.015] loses | −0.007 [−0.015, +0.002] tie |
| dense 2024 (7,633) | A without turbine seed 1 vs A seed 1 | probabilistic score | −0.036 [−0.053, −0.019] loses | −0.034 [−0.049, −0.021] loses | −0.029 [−0.041, −0.017] loses | −0.006 [−0.013, +0.002] tie |
| dense 2024 (7,633) | A without turbine seed 2 vs A seed 2 | MAE | −0.034 [−0.057, −0.013] loses | −0.034 [−0.052, −0.017] loses | −0.029 [−0.044, −0.014] loses | −0.006 [−0.015, +0.003] tie |
| dense 2024 (7,633) | A without turbine seed 2 vs A seed 2 | probabilistic score | −0.036 [−0.054, −0.019] loses | −0.035 [−0.049, −0.021] loses | −0.029 [−0.041, −0.017] loses | −0.005 [−0.013, +0.002] tie |
| dense 2024 (7,633) | A without turbine seed 0 vs weather → fitted curve | MAE | +0.114 [+0.095, +0.135] beats | +0.093 [+0.078, +0.111] beats | +0.077 [+0.062, +0.093] beats | +0.024 [+0.013, +0.037] beats |
| dense 2024 (7,633) | A without turbine seed 0 vs weather → fitted curve | probabilistic score | +0.330 [+0.317, +0.343] beats | +0.313 [+0.302, +0.325] beats | +0.298 [+0.287, +0.309] beats | +0.237 [+0.228, +0.247] beats |
| dense 2024 (7,633) | A without turbine seed 1 vs weather → fitted curve | MAE | +0.113 [+0.094, +0.134] beats | +0.092 [+0.077, +0.110] beats | +0.076 [+0.061, +0.093] beats | +0.024 [+0.012, +0.036] beats |
| dense 2024 (7,633) | A without turbine seed 1 vs weather → fitted curve | probabilistic score | +0.329 [+0.317, +0.342] beats | +0.312 [+0.302, +0.324] beats | +0.297 [+0.286, +0.309] beats | +0.237 [+0.228, +0.247] beats |
| dense 2024 (7,633) | A without turbine seed 2 vs weather → fitted curve | MAE | +0.113 [+0.094, +0.134] beats | +0.093 [+0.077, +0.110] beats | +0.076 [+0.061, +0.093] beats | +0.024 [+0.012, +0.037] beats |
| dense 2024 (7,633) | A without turbine seed 2 vs weather → fitted curve | probabilistic score | +0.330 [+0.317, +0.343] beats | +0.313 [+0.302, +0.325] beats | +0.298 [+0.287, +0.309] beats | +0.237 [+0.228, +0.247] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0 vs A seed 0 | MAE | −0.067 [−0.087, −0.043] loses | −0.068 [−0.081, −0.056] loses | −0.063 [−0.074, −0.052] loses | −0.032 [−0.043, −0.023] loses |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0 vs A seed 0 | probabilistic score | −0.062 [−0.077, −0.046] loses | −0.061 [−0.072, −0.052] loses | −0.054 [−0.064, −0.045] loses | −0.023 [−0.031, −0.015] loses |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1 vs A seed 1 | MAE | −0.067 [−0.085, −0.043] loses | −0.069 [−0.081, −0.056] loses | −0.063 [−0.074, −0.052] loses | −0.032 [−0.043, −0.023] loses |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1 vs A seed 1 | probabilistic score | −0.061 [−0.075, −0.045] loses | −0.060 [−0.071, −0.050] loses | −0.053 [−0.063, −0.044] loses | −0.022 [−0.031, −0.015] loses |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2 vs A seed 2 | MAE | −0.066 [−0.085, −0.041] loses | −0.068 [−0.081, −0.055] loses | −0.062 [−0.074, −0.051] loses | −0.032 [−0.043, −0.023] loses |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2 vs A seed 2 | probabilistic score | −0.061 [−0.076, −0.045] loses | −0.061 [−0.072, −0.051] loses | −0.054 [−0.064, −0.044] loses | −0.022 [−0.031, −0.014] loses |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0 vs weather → fitted curve | MAE | +0.116 [+0.089, +0.146] beats | +0.086 [+0.065, +0.108] beats | +0.070 [+0.051, +0.089] beats | +0.020 [+0.010, +0.029] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0 vs weather → fitted curve | probabilistic score | +0.334 [+0.316, +0.356] beats | +0.313 [+0.298, +0.329] beats | +0.301 [+0.287, +0.314] beats | +0.245 [+0.236, +0.255] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1 vs weather → fitted curve | MAE | +0.115 [+0.088, +0.144] beats | +0.085 [+0.064, +0.107] beats | +0.069 [+0.050, +0.089] beats | +0.019 [+0.010, +0.029] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1 vs weather → fitted curve | probabilistic score | +0.334 [+0.316, +0.355] beats | +0.313 [+0.298, +0.329] beats | +0.301 [+0.287, +0.314] beats | +0.245 [+0.236, +0.255] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2 vs weather → fitted curve | MAE | +0.116 [+0.089, +0.145] beats | +0.085 [+0.065, +0.107] beats | +0.069 [+0.050, +0.088] beats | +0.019 [+0.010, +0.029] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2 vs weather → fitted curve | probabilistic score | +0.334 [+0.316, +0.355] beats | +0.313 [+0.298, +0.328] beats | +0.301 [+0.287, +0.314] beats | +0.245 [+0.236, +0.255] beats |

### Frozen designs on the same windows (the study's result, for reference)

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| primary test (253) | frozen B vs frozen A | MAE | −0.202 [−0.342, −0.066] loses | −0.206 [−0.292, −0.122] loses | −0.190 [−0.256, −0.126] loses | −0.050 [−0.082, −0.019] loses |
| primary test (253) | frozen B vs frozen A | probabilistic score | −0.218 [−0.358, −0.074] loses | −0.225 [−0.307, −0.141] loses | −0.207 [−0.269, −0.141] loses | −0.069 [−0.100, −0.040] loses |
| primary test (253) | frozen C vs frozen A | MAE | −0.163 [−0.226, −0.112] loses | −0.118 [−0.153, −0.088] loses | −0.096 [−0.125, −0.070] loses | −0.044 [−0.060, −0.027] loses |
| primary test (253) | frozen C vs frozen A | probabilistic score | −0.166 [−0.227, −0.114] loses | −0.129 [−0.165, −0.095] loses | −0.112 [−0.142, −0.085] loses | −0.075 [−0.092, −0.058] loses |
| primary test (253) | frozen A vs weather → fitted curve | MAE | +0.178 [+0.122, +0.235] beats | +0.134 [+0.095, +0.176] beats | +0.117 [+0.087, +0.149] beats | +0.027 [+0.012, +0.042] beats |
| primary test (253) | frozen A vs weather → fitted curve | probabilistic score | +0.376 [+0.339, +0.415] beats | +0.345 [+0.318, +0.373] beats | +0.329 [+0.308, +0.348] beats | +0.240 [+0.227, +0.252] beats |
| Hill of Towie 2025 (194) | frozen B vs frozen A | MAE | −0.189 [−0.272, −0.114] loses | −0.211 [−0.270, −0.161] loses | −0.179 [−0.224, −0.136] loses | −0.069 [−0.096, −0.042] loses |
| Hill of Towie 2025 (194) | frozen B vs frozen A | probabilistic score | −0.212 [−0.297, −0.130] loses | −0.244 [−0.298, −0.195] loses | −0.211 [−0.250, −0.173] loses | −0.103 [−0.134, −0.071] loses |
| Hill of Towie 2025 (194) | frozen C vs frozen A | MAE | −0.208 [−0.279, −0.141] loses | −0.225 [−0.269, −0.185] loses | −0.201 [−0.234, −0.172] loses | −0.108 [−0.127, −0.090] loses |
| Hill of Towie 2025 (194) | frozen C vs frozen A | probabilistic score | −0.222 [−0.289, −0.156] loses | −0.245 [−0.289, −0.208] loses | −0.225 [−0.254, −0.196] loses | −0.142 [−0.159, −0.125] loses |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | MAE | +0.143 [+0.101, +0.192] beats | +0.144 [+0.112, +0.180] beats | +0.131 [+0.101, +0.161] beats | +0.055 [+0.038, +0.074] beats |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.384] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.321, +0.362] beats | +0.265 [+0.252, +0.281] beats |
| dense 2024 (7,633) | frozen B vs frozen A | MAE | −0.202 [−0.247, −0.158] loses | −0.191 [−0.228, −0.155] loses | −0.161 [−0.197, −0.129] loses | −0.053 [−0.075, −0.030] loses |
| dense 2024 (7,633) | frozen B vs frozen A | probabilistic score | −0.223 [−0.266, −0.184] loses | −0.210 [−0.244, −0.177] loses | −0.178 [−0.209, −0.150] loses | −0.071 [−0.090, −0.053] loses |
| dense 2024 (7,633) | frozen C vs frozen A | MAE | −0.095 [−0.119, −0.072] loses | −0.081 [−0.099, −0.064] loses | −0.068 [−0.082, −0.053] loses | −0.033 [−0.042, −0.022] loses |
| dense 2024 (7,633) | frozen C vs frozen A | probabilistic score | −0.103 [−0.126, −0.081] loses | −0.093 [−0.110, −0.076] loses | −0.085 [−0.100, −0.070] loses | −0.063 [−0.072, −0.052] loses |
| dense 2024 (7,633) | frozen A vs weather → fitted curve | MAE | +0.141 [+0.116, +0.164] beats | +0.121 [+0.100, +0.140] beats | +0.101 [+0.083, +0.119] beats | +0.030 [+0.017, +0.042] beats |
| dense 2024 (7,633) | frozen A vs weather → fitted curve | probabilistic score | +0.353 [+0.338, +0.369] beats | +0.336 [+0.323, +0.350] beats | +0.318 [+0.305, +0.330] beats | +0.242 [+0.233, +0.251] beats |
| dense Hill of Towie 2025 (5,804) | frozen B vs frozen A | MAE | −0.247 [−0.308, −0.188] loses | −0.230 [−0.280, −0.184] loses | −0.197 [−0.239, −0.157] loses | −0.077 [−0.109, −0.042] loses |
| dense Hill of Towie 2025 (5,804) | frozen B vs frozen A | probabilistic score | −0.271 [−0.332, −0.210] loses | −0.254 [−0.300, −0.213] loses | −0.223 [−0.260, −0.190] loses | −0.104 [−0.140, −0.068] loses |
| dense Hill of Towie 2025 (5,804) | frozen C vs frozen A | MAE | −0.176 [−0.221, −0.143] loses | −0.151 [−0.185, −0.123] loses | −0.135 [−0.162, −0.111] loses | −0.078 [−0.091, −0.065] loses |
| dense Hill of Towie 2025 (5,804) | frozen C vs frozen A | probabilistic score | −0.184 [−0.230, −0.148] loses | −0.162 [−0.195, −0.134] loses | −0.151 [−0.177, −0.127] loses | −0.105 [−0.119, −0.091] loses |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | MAE | +0.171 [+0.145, +0.197] beats | +0.144 [+0.120, +0.169] beats | +0.124 [+0.101, +0.146] beats | +0.050 [+0.039, +0.061] beats |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | probabilistic score | +0.373 [+0.355, +0.391] beats | +0.352 [+0.336, +0.370] beats | +0.337 [+0.321, +0.352] beats | +0.262 [+0.252, +0.272] beats |

### Ranking

| Windows | Models | Farm-averaged 24 h MAE, % of rated, lowest first |
|---|---|---|
| primary test (253) | frozen | frozen A 8.94 < frozen C 10.40 < frozen B 10.74 |
| primary test (253) | seed 0 | A seed 0 8.90 < A without turbine seed 0 9.30 < C seed 0 10.40 < B seed 0 10.94 |
| primary test (253) | seed 1 | A seed 1 8.92 < A without turbine seed 1 9.30 < C seed 1 10.55 < B seed 1 10.81 |
| primary test (253) | seed 2 | A seed 2 8.92 < A without turbine seed 2 9.30 < C seed 2 10.40 < B seed 2 11.00 |
| Hill of Towie 2025 (194) | frozen | frozen A 10.89 < frozen B 12.95 < frozen C 13.15 |
| Hill of Towie 2025 (194) | seed 0 | A seed 0 10.88 < A without turbine seed 0 11.55 < B seed 0 12.87 < C seed 0 13.16 |
| Hill of Towie 2025 (194) | seed 1 | A seed 1 10.88 < A without turbine seed 1 11.54 < B seed 1 12.86 < C seed 1 13.23 |
| Hill of Towie 2025 (194) | seed 2 | A seed 2 10.89 < A without turbine seed 2 11.54 < B seed 2 12.95 < C seed 2 13.09 |
| dense 2024 (7,633) | frozen | frozen A 9.42 < frozen C 10.31 < frozen B 11.32 |
| dense 2024 (7,633) | seed 0 | A seed 0 9.39 < A without turbine seed 0 9.71 < C seed 0 10.31 |
| dense 2024 (7,633) | seed 1 | A seed 1 9.39 < A without turbine seed 1 9.72 < C seed 1 10.33 |
| dense 2024 (7,633) | seed 2 | A seed 2 9.40 < A without turbine seed 2 9.72 < C seed 2 10.19 |
| dense Hill of Towie 2025 (5,804) | frozen | frozen A 10.20 < frozen C 11.99 < frozen B 12.71 |
| dense Hill of Towie 2025 (5,804) | seed 0 | A seed 0 10.18 < A without turbine seed 0 10.87 < C seed 0 12.01 |
| dense Hill of Towie 2025 (5,804) | seed 1 | A seed 1 10.20 < A without turbine seed 1 10.88 < C seed 1 11.98 |
| dense Hill of Towie 2025 (5,804) | seed 2 | A seed 2 10.20 < A without turbine seed 2 10.87 < C seed 2 11.99 |

### Errors, primary test (253) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 8.94 / 6.78 | 9.80 / 7.41 | 10.66 / 8.10 | 15.04 / 11.75 |
| frozen B | 10.74 / 8.26 | 11.81 / 9.07 | 12.68 / 9.78 | 15.79 / 12.56 |
| frozen C | 10.40 / 7.91 | 10.96 / 8.37 | 11.69 / 9.01 | 15.70 / 12.63 |
| weather → fitted curve | 10.87 / 10.87 | 11.31 / 11.31 | 12.07 / 12.07 | 15.45 / 15.45 |
| A seed 0 | 8.90 / 6.78 | 9.78 / 7.41 | 10.64 / 8.10 | 15.03 / 11.75 |
| A seed 1 | 8.92 / 6.78 | 9.78 / 7.42 | 10.64 / 8.11 | 15.03 / 11.76 |
| A seed 2 | 8.92 / 6.78 | 9.81 / 7.42 | 10.65 / 8.10 | 15.04 / 11.75 |
| A without turbine seed 0 | 9.30 / 7.08 | 10.05 / 7.62 | 10.92 / 8.35 | 15.02 / 11.78 |
| A without turbine seed 1 | 9.30 / 7.07 | 10.06 / 7.62 | 10.94 / 8.35 | 15.04 / 11.78 |
| A without turbine seed 2 | 9.30 / 7.07 | 10.06 / 7.62 | 10.94 / 8.34 | 15.03 / 11.77 |
| B seed 0 | 10.94 / 8.38 | 11.92 / 9.18 | 12.79 / 9.89 | 15.82 / 12.59 |
| B seed 1 | 10.81 / 8.34 | 11.81 / 9.10 | 12.67 / 9.78 | 15.75 / 12.53 |
| B seed 2 | 11.00 / 8.45 | 12.00 / 9.23 | 12.83 / 9.87 | 15.81 / 12.58 |
| C seed 0 | 10.40 / 7.91 | 10.97 / 8.38 | 11.69 / 9.02 | 15.70 / 12.64 |
| C seed 1 | 10.55 / 8.04 | 11.06 / 8.47 | 11.83 / 9.15 | 15.92 / 12.83 |
| C seed 2 | 10.40 / 7.90 | 10.93 / 8.37 | 11.64 / 9.00 | 15.73 / 12.66 |

### Errors, Hill of Towie 2025 (194) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.89 / 8.28 | 11.46 / 8.68 | 12.05 / 9.14 | 16.14 / 12.55 |
| frozen B | 12.95 / 10.03 | 13.88 / 10.80 | 14.21 / 11.07 | 17.26 / 13.84 |
| frozen C | 13.15 / 10.11 | 14.04 / 10.81 | 14.48 / 11.20 | 17.89 / 14.33 |
| weather → fitted curve | 12.72 / 12.72 | 13.39 / 13.39 | 13.87 / 13.87 | 17.08 / 17.08 |
| A seed 0 | 10.88 / 8.27 | 11.46 / 8.68 | 12.04 / 9.14 | 16.14 / 12.55 |
| A seed 1 | 10.88 / 8.27 | 11.45 / 8.68 | 12.04 / 9.14 | 16.15 / 12.55 |
| A seed 2 | 10.89 / 8.27 | 11.46 / 8.68 | 12.05 / 9.14 | 16.15 / 12.56 |
| A without turbine seed 0 | 11.55 / 8.68 | 12.34 / 9.27 | 12.96 / 9.73 | 16.71 / 12.85 |
| A without turbine seed 1 | 11.54 / 8.68 | 12.34 / 9.27 | 12.95 / 9.72 | 16.69 / 12.85 |
| A without turbine seed 2 | 11.54 / 8.68 | 12.34 / 9.27 | 12.96 / 9.73 | 16.71 / 12.86 |
| B seed 0 | 12.87 / 9.99 | 13.90 / 10.83 | 14.20 / 11.08 | 17.32 / 13.88 |
| B seed 1 | 12.86 / 9.99 | 13.79 / 10.73 | 14.16 / 11.01 | 17.25 / 13.84 |
| B seed 2 | 12.95 / 10.07 | 13.83 / 10.78 | 14.20 / 11.08 | 17.28 / 13.87 |
| C seed 0 | 13.16 / 10.13 | 14.02 / 10.81 | 14.49 / 11.20 | 17.91 / 14.34 |
| C seed 1 | 13.23 / 10.19 | 14.10 / 10.89 | 14.47 / 11.21 | 17.88 / 14.35 |
| C seed 2 | 13.09 / 10.05 | 13.97 / 10.75 | 14.41 / 11.13 | 17.87 / 14.31 |

### Errors, dense 2024 (7,633) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 9.42 / 7.09 | 10.01 / 7.55 | 10.85 / 8.24 | 15.31 / 11.97 |
| frozen B | 11.32 / 8.67 | 11.92 / 9.14 | 12.60 / 9.70 | 16.12 / 12.82 |
| frozen C | 10.31 / 7.82 | 10.82 / 8.26 | 11.59 / 8.94 | 15.81 / 12.71 |
| weather → fitted curve | 10.96 / 10.96 | 11.38 / 11.38 | 12.07 / 12.07 | 15.78 / 15.78 |
| A seed 0 | 9.39 / 7.08 | 9.99 / 7.55 | 10.84 / 8.24 | 15.30 / 11.96 |
| A seed 1 | 9.39 / 7.10 | 9.99 / 7.57 | 10.83 / 8.25 | 15.31 / 11.97 |
| A seed 2 | 9.40 / 7.09 | 9.99 / 7.56 | 10.84 / 8.24 | 15.31 / 11.97 |
| A without turbine seed 0 | 9.71 / 7.35 | 10.32 / 7.82 | 11.14 / 8.48 | 15.40 / 12.04 |
| A without turbine seed 1 | 9.72 / 7.35 | 10.33 / 7.83 | 11.15 / 8.48 | 15.41 / 12.04 |
| A without turbine seed 2 | 9.72 / 7.35 | 10.33 / 7.82 | 11.15 / 8.48 | 15.40 / 12.04 |
| C seed 0 | 10.31 / 7.82 | 10.82 / 8.26 | 11.59 / 8.94 | 15.80 / 12.70 |
| C seed 1 | 10.33 / 7.83 | 10.89 / 8.31 | 11.68 / 9.01 | 15.95 / 12.85 |
| C seed 2 | 10.19 / 7.72 | 10.74 / 8.20 | 11.52 / 8.89 | 15.79 / 12.70 |

### Errors, dense Hill of Towie 2025 (5,804) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.20 / 7.71 | 11.00 / 8.32 | 11.79 / 8.93 | 15.83 / 12.30 |
| frozen B | 12.71 / 9.80 | 13.53 / 10.43 | 14.11 / 10.92 | 17.04 / 13.58 |
| frozen C | 11.99 / 9.13 | 12.66 / 9.67 | 13.38 / 10.27 | 17.06 / 13.59 |
| weather → fitted curve | 12.30 / 12.30 | 12.85 / 12.85 | 13.46 / 13.46 | 16.67 / 16.67 |
| A seed 0 | 10.18 / 7.71 | 10.99 / 8.32 | 11.78 / 8.92 | 15.83 / 12.30 |
| A seed 1 | 10.20 / 7.72 | 11.00 / 8.32 | 11.79 / 8.93 | 15.84 / 12.30 |
| A seed 2 | 10.20 / 7.72 | 11.00 / 8.33 | 11.79 / 8.93 | 15.84 / 12.31 |
| A without turbine seed 0 | 10.87 / 8.18 | 11.75 / 8.83 | 12.52 / 9.41 | 16.34 / 12.58 |
| A without turbine seed 1 | 10.88 / 8.19 | 11.76 / 8.83 | 12.52 / 9.40 | 16.35 / 12.58 |
| A without turbine seed 2 | 10.87 / 8.19 | 11.76 / 8.83 | 12.53 / 9.41 | 16.34 / 12.58 |
| C seed 0 | 12.01 / 9.15 | 12.70 / 9.69 | 13.41 / 10.29 | 17.06 / 13.59 |
| C seed 1 | 11.98 / 9.16 | 12.68 / 9.72 | 13.37 / 10.31 | 17.03 / 13.61 |
| C seed 2 | 11.99 / 9.12 | 12.63 / 9.64 | 13.35 / 10.24 | 16.98 / 13.50 |

<!-- results of the server run: end -->

## Round 2: start hours, sampling settings and issued forecasts

**Post hoc, like round 1.** Planned on 7 December 2026, after the frozen
designs had been scored once and after the results of round 1 (the server
run above) had been read. Nothing in this round changes a rule, verdict,
frozen model, stored prediction or score file of the protocol or of round 1.
This section was committed before any of its code was written or any of its
models was trained.

### Purpose

Three facts were established after round 1:

1. **Start hours reveal the turbine.** In the study's training windows every
   turbine has one fixed start hour (origin hour of day), different for each
   turbine of a farm (`study.grid_origins`; at Kelmarsh 00, 04, ..., 20 UTC).
   The 2023 validation windows keep these hours at Hill of Towie and Kelmarsh
   but not at Penmanshiel. In the 2024 and 2025 windows the link is mostly
   broken: the Hill of Towie turbines start at 7 hours (00, 03, 07, 10, 14, 17
   and 21 UTC), every Kelmarsh and Penmanshiel window and every window of the
   dense grids starts at 00 UTC. The stored forecasts show that design C,
   which is not given the turbine, uses the start hour to tell turbines apart
   (`outputs/study/posthoc/origin_hour.json` lists the hours).
2. **Sampling settings differ from the WindFM paper's.** Published WindFM and
   design B are sampled 50 times at temperature 1 and top-p 1 and reduced to
   the median. The WindFM paper (arXiv 2509.06311, v1, Section IV-A) makes
   its point forecasts from the mean of the samples and uses other settings
   per metric.
3. **Training on issued forecasts was not run.** Experiment S3 of round 1
   was planned and coded but not run.

Round 2 asks, descriptively: how C, and the other designs, perform when the
start hour carries no information about the turbine (experiment H); how
much the point errors of published WindFM and B depend on the sampling
setting (experiment T); and whether training on issued forecasts changes the
errors and the calibration at long lead times (experiment F).

### Common rules

- **Set `server2`.** Model names begin with `S_r2_`; models in
  `models/study/supplementary/server2/`; records, checks, score files, tables
  and logs in `outputs/study/supplementary/server2/`; predictions in the
  prediction store under the `S_r2_` names. No file of round 1, of the frozen
  designs or of the study's scoring is written; round 1's model files and
  predictions are read and checked against the MD5s of their records.
- **Code.** The frozen designs' code is called unchanged, as in round 1
  (module attributes swapped for one call). Each model is trained by its
  design's code with the base configuration's hyperparameters, training
  length and code path; only what a section below names is changed.
- **Machine.** The Linux server of round 1. A and C on the CPU, 4 threads per
  process, 8 processes at a time; B, the sampling of experiment T and the
  sampler check on the GPU, one after another, beside them. Every record
  states the device, threads, processes run at once, hardware, peak memory,
  run times, command and commit.
- **Once.** Each model is trained once and predicts its windows once; each
  sampling run is made once; one run of the scorer scores everything. Every
  number listed under *Reported* is reported, whatever it shows.
- **Records and scoring.** As in round 1: the scorer refuses a prediction
  file unless its record lists it with its current MD5 and the model files
  have the recorded MD5s; frozen methods are read through the study's freeze
  guard. The records are committed together with the score files.
- **Scoring.** `scripts/study_score.py`'s `score()`: MAE, RMSE and the
  probabilistic score over hours 1..h (h = 24, 48, 72, 168), per farm and
  farm-averaged, by lead day, calibration by lead day; skill with the
  protocol's block bootstrap (14-day blocks per farm, 2,000 resamples, seed
  0). Skill intervals are 97.5% for the 24 h MAE and 95% elsewhere, as in
  round 1's tables. The success criterion is `success_criterion()` of
  `scripts/study_score_once.py`, applied as a description; it decides
  nothing here.

### H: start hours not tied to turbines

**Window index.** A training window index for 2017–2022 in which every
window's start hour is drawn at random:

- the study's 41 training turbines; for each turbine one window per calendar
  day, on every day from 11 January 2017 to 24 December 2022 (the days whose
  24 possible start hours all lie at least 240 h after 1 January 2017 and at
  least 168 h before 1 January 2023, the study's lookback and embargo
  guards);
- the start hour of each window drawn uniformly from 00–23 UTC, independently
  of the turbine, the farm and every other window (numpy's `default_rng(0)`,
  one draw per window in farm, turbine and day order), so the index is the
  same on every run;
- a window is kept only if all 408 of its hours are in the farm's hourly
  table, as in the study's index; analysed weather, as for the study's
  training windows.

The index is stored at
`models/study/supplementary/server2/windows_random_hours.parquet`; its record
(`windows_random_hours.json`) gives its MD5, the windows per farm next to the
study's index, the number of distinct start hours per turbine and Cramér's V
of turbine and start hour per farm for both indexes (1 for the study's
index, near 0 for a tie-free one). The validation, test and dense windows are
the study's, unchanged.

**Models**, seeds 0, 1 and 2 each, trained on the random-hour index, 15 in
all: `S_r2_A2_seed<k>`, `S_r2_A2_no_turbine_seed<k>`, `S_r2_B2_seed<k>`,
`S_r2_C1_seed<k>` (as round 1's models of these names, the training windows
excepted) and `S_r2_C1_turbine_seed<k>` (C1 with the learned turbine
embedding of round 1's plan, `S_C1_turbine`: one zero-initialised vector of
size 32 per training turbine, added to every history token and query). "Seed
k" means what it means in round 1.

**Windows predicted** by every H model, B included: the 2023 validation
windows as stored (9,762), the primary test windows (253), the Hill of Towie
2025 windows (194) and the dense grids of 2024 (7,633) and 2025 (5,804). B
is run on the dense grids because its sampler takes about 0.05 s per window
on the GPU (round 1's records).

**Fixed-hour reference.** Round 1's server models of the same design and
seed (`S_srv_<A2|A2_no_turbine|B2|C1>_seed<k>`), trained on the study's index.
Their stored predictions are used where round 1 made them. Round 1 predicted
no validation windows, and no dense windows with B: these are predicted now
from round 1's model files, unchanged and checked against their records'
MD5s, and stored as `S_r2_fixed_<A2|A2_no_turbine|B2|C1>_seed<k>` (12
prediction runs, no training). The frozen A, B and C (on validation their
chosen configurations A2, B2 and C1) and the forecast through the fitted
curve are scored beside them.

**Reported**, on each of the five sets of windows:

- errors of every model (MAE and probabilistic score at 24, 48, 72 and
  168 h; farm average and per farm), the seeds' spread, as in round 1;
- each random-hour model against the fixed-hour model of the same design and
  seed (A, A without turbine, B, C), and C with turbine against fixed-hour C
  and against random-hour C of the same seed: skill and intervals at every
  horizon;
- under random hours, B, C and C with turbine against A and against A
  without turbine, for each of the nine pairings of seeds: the 24 h MAE skill
  with its 97.5% interval and the success criterion's three conditions; and
  beside them the same for the fixed-hour models (round 1's pairings,
  recomputed here and also on the validation windows);
- **the shortcut, model by model**, for the frozen, fixed-hour and
  random-hour models: each turbine's mean day-ahead correction (the median
  minus the forecast through the fitted curve, hours 1–24, % of rated power)
  on each set of windows. At Hill of Towie, on the primary test windows and
  on the 2025 windows, the Pearson correlation over the 21 turbines of the
  test correction with (i) the turbine's own validation correction and (ii)
  the validation correction of the turbine that has the test window's start
  hour in the study's training index (every Hill of Towie turbine has one
  start hour in each test set; its owners are T01 for 00, T04 for 03, T07 for
  07, T10 for 10, T13 for 14, T16 for 17 and T19 for 21 UTC). On every set
  and farm, the spread (largest minus smallest) of the per-turbine
  corrections.

**Reading the outcome** (descriptive; none of it changes a verdict of the
protocol):

- *The index breaks the tie* if Cramér's V of turbine and start hour is near
  0 at every farm and every turbine has windows at (nearly) every hour.
- *A model uses the start hour to tell turbines apart* if its correlation
  (ii) exceeds (i). A model that is given the turbine and does not use the
  hour shows (i) high and (ii) low; a model that can tell turbines apart by
  neither shows a small spread of per-turbine corrections on the dense
  windows, and correlations that are uninformative.
- *How much the shortcut cost C on the test windows* is read from the skill
  of random-hour C against fixed-hour C of the same seed: an interval above 0
  on a test set means C gained from losing the shortcut there; on the
  validation windows at Hill of Towie and Kelmarsh, where the hours were
  those of training, a loss is expected.
- *Whether C's deficit to A remains* is read from the random-hour skills of C
  (and C with turbine) against A and A without turbine, each pairing, beside
  the fixed-hour ones: the number of pairings that meet the success
  criterion, and the 24 h MAE intervals.

### T: sampling settings of published WindFM and B

**Models.** Published WindFM as released (`models/windfm`, with design B's
forecast input at zero, nothing trained) and the frozen B2
(`models/study/B/B2.pt`). No model is trained.

**Settings**, each with torch's seed 0, the windows in the scored order and
32 windows per batch, from the same inputs as the study (240 h of measured
history; B also its forecast input):

| Name | Samples | Temperature | Top-p | Point forecast | Reason |
|---|---|---|---|---|---|
| `median` | 50 | 1 | 1 | median (all 19 quantiles kept) | the study's setting, sampled again |
| `mean` | the same 50 | 1 | 1 | mean | separates mean against median from the temperature |
| `mae` | 20 | 0.6 | 0.9 | mean | the WindFM paper's setting for MAE |
| `rmse` | 20 | 0.9 | 0.9 | mean | the WindFM paper's temperature for RMSE |

The WindFM paper makes its point forecasts from the mean of the sampled
trajectories and states, for MAE, "we use T = 0.6, top-p = 0.9, and 20
samples". For RMSE it states temperature 0.9 but neither top-p nor the number
of samples; here top-p 0.9 and 20 samples are assumed, as for MAE. For its
probabilistic metrics it uses 100 samples at temperature 1 and top-p 1; that
setting is not run (the study's 50 samples at the same temperature and top-p
are). Top-k is off (0), as in the released code's defaults; temperature and
top-p are applied to the coarse and the fine token by the released
`sample_from_logits`, as in the released sampler. The paper's lookback equals
its forecast horizon and its longest hourly test is 72 steps; here the
study's 240 h of history and 168 h of forecast are kept, so only the sampling
changes. Published WindFM's samples are not clipped (the published
procedure); B's quantiles and means are clipped to [0, rated power], as B's
are.

**Sampler.** The cached sampler of `src/study/windfm_b.py` (design B's own,
the only one that reads B's forecast input), extended by the released
`sample_from_logits` for temperature and top-p; at temperature 1 and top-p 1
it draws exactly what the cached sampler draws. Before any sampling, a check
compares it with the released `auto_regressive_inference` on the published
weights: the first 15 primary test windows of each farm in the published
run's order (the windows of `outputs/study/design_b_sampler.json`), one window
per batch, torch's seed 0 at the start of each farm, in each of the three
sampled settings. A window counts as reproduced if every sample of the power
channel agrees within 1e-4 MW (round 1's check of the cached sampler at
temperature 1 had 44 of 45). **Rule:** if at least 41 of the 45 windows are
reproduced in each setting, published WindFM is sampled with the cached
sampler on every window; otherwise it is sampled with the released sampler
on a random subset of 300 validation windows (numpy `default_rng(0)`, drawn
from the 9,762 in scored order) and on every test and Hill of Towie 2025
window, and its validation results are those of the subset. B is always
sampled with the cached sampler.

**Windows:** the 2023 validation windows (9,762), the primary test windows
(253) and the Hill of Towie 2025 windows (194); not the dense grids.

**Reported**, per model and set of windows, farm average and per farm:

- MAE and RMSE at 24, 48, 72 and 168 h of the stored predictions (the
  study's scored numbers), `median`, `mean`, `mae` and `rmse`, and the MAE by
  lead day;
- skills with intervals: for MAE, `mean` against `median` (the point), `mae`
  against `mean` (temperature, top-p and sample count) and `mae` against
  `median` (the whole change); for RMSE the same with `rmse`; and `median`
  against the stored predictions (a check: the same procedure sampled again,
  a tie is expected);
- for B, each setting's MAE skill against A (on validation A2), 24 h interval
  at 97.5%, beside the stored B's.

**No setting is selected.** The study's scored numbers, made with its
setting, stand. The validation windows are the set on which a setting would
be judged; the test numbers are reported beside them and are not used to
choose anything. The study's setting *understated* the point accuracy of a
model if, on the validation windows, `mae` beats `median` on MAE (95%
interval above 0) at a horizon, or `rmse` beats `median` on RMSE; the two
steps say whether the mean or the temperature carries the change. Whether
the test windows show the same sign is reported, not used.

### F: training on issued forecasts

Round 1's S3 (above), with the correction that its "mixed" models use the
random-hour windows of H.

**Models**, seed 0 only (round 1 measured the seed spread: at most 0.02
points of MAE for A, 0.22 for C, 0.19 for B):

- `S_r2_A2_issued`, `S_r2_C1_issued`, `S_r2_B2_issued`: trained on the dense
  2024 windows of the three farms (7,633: 5,397 at Hill of Towie, 1,175 at
  Kelmarsh, 1,061 at Penmanshiel), each with its issued run (the 12 UTC run
  of the day before), measured power as the target;
- `S_r2_A2_mixed`, `S_r2_C1_mixed`, `S_r2_B2_mixed`: trained on H's
  random-hour 2017–2022 windows (analysis weather) and the same 7,633
  windows.

**Leakage guard** (round 1's, in `src/study/supplementary.py`): a training
window's last target hour lies before 2025-01-01 00:00 UTC; only training
windows and dense 2024 windows are accepted; every 2024 window has its
issued run; windows of the 2025 splits are refused. The record states how
many 2024 windows the guard dropped (none expected: the dense grid's last
origin is 25 December 2024).

**Everything else as the base configuration.** A2: up to 4,000,000 rows
drawn with seed 0 (the issued model uses all of its 1,282,344). C1: 10 epochs
of 64 windows per step (the issued model 1,200 steps); its input scaler is
fitted on the model's own training windows. B2: 4 epochs from the published
weights (the issued model 480 steps). The fitted curve stays the one fitted
on 2017–2022. B is included because its training and sampling take minutes
on the GPU.

**Windows tested:** Hill of Towie 2025 only, the 194 windows and the dense
grid of 2025 (5,804).

**Start hours.** The dense 2024 windows all start at 00 UTC. The dense 2025
grid also starts at 00 UTC and is therefore **free of a start-hour mismatch**
for both kinds of model: the main F results are those of the dense 2025
grid. The 194 windows start at 7 hours (00, 03, 07, 10, 14, 17 and 21 UTC; 28
of them at 00 UTC) and are **not** free of it: the issued models saw no other
start hour than 00 UTC in training, and the mixed models saw every hour, but
at hours other than 00 UTC only with analysed weather. They are reported
with this caveat.

**Reported**, on each of the two sets, next to the H models of the same
design and seed 0 (trained on analysed weather, random hours), frozen A, B
and C and the forecast through the fitted curve:

- MAE and probabilistic score at 24, 48, 72 and 168 h;
- by lead day: MAE, mean error, 5–95% band width and the share of measured
  hours at or below the 95% quantile (the other calibration levels are in the
  score file);
- skill against the fitted curve (MAE and probabilistic score, every
  horizon) and skill of each F model against its H model.

**Reading the outcome.** Training on issued forecasts *helps at long lead
times* if an F model's 168 h MAE skill against its H model has a 95% interval
above 0 on the dense 2025 grid; its calibration *improves* if the share of
hours under its 95% quantile on lead day 7 is closer to 95% than the H
model's. It trains on the 2024 test year, which the protocol keeps for
testing; Hill of Towie 2025 had been scored once, and its results read,
before this experiment was planned; it is one farm, one year and one weather
model.

### Not part of round 2

No configuration search, early stopping or recalibrated runs; no model
retrained on the study's fixed-hour index; no F model with other seeds; no
T run on the dense grids or with 100 samples; nothing is scored on windows
other than those listed.

### Counts and files

- **Training:** 21 models (H 15, F 6). **Prediction runs** of round 1's
  models: 12. **Sampling runs:** 6 (published WindFM and B2, each at
  temperature 1 with 50 samples, at the MAE setting and at the RMSE
  setting), after one sampler check.
- **Score files**, one run of the scorer, in
  `outputs/study/supplementary/server2/`: `scores_H_<split>.json` for
  `validation`, `test`, `confirmation`, `test_dense` and
  `confirmation_dense`; `scores_F_<split>.json` for `confirmation` and
  `confirmation_dense`; `scores_T_<pub|B2>_<split>.json` for `validation`,
  `test` and `confirmation`; `shortcut.json` (the per-turbine corrections and
  correlations). Beside them `windows_random_hours.json`,
  `sampler_check.json`, a `model_<name>.json` record per model, prediction
  run and sampled point forecast, `tables.md` and the logs.

### How to run round 2

Written after the plan above, with the code. From the repository root, on
the machine of round 1, after round 1 (its models, records and predictions
in place):

```bash
make supplementary2         # python scripts/supplementary_server.py --set server2 --device cuda --threads 4 --cpu_jobs 6
make supplementary2-tables  # python scripts/supplementary_server.py --set server2 --steps tables
```

The first checks every input and stops with the full list of what is
missing; builds the random-hour index; runs the 21 trainings, the 12
prediction runs of round 1's models, the sampler check and the 6 sampling
runs (B, the check and the sampling one after another on the GPU, A and C
on the CPU alongside, 6 processes of 4 threads; written as 8 when this
section was committed, see below); scores; and writes the
tables below. It is resumable: after an interruption the same command skips
every job whose records exist and runs the others from the start. The
second rewrites only the round 2 results from the stored files; round 1's
results section is left as it is. `python scripts/supplementary_server.py
--set server2 --smoke --device cuda --threads 4 --cpu_jobs 2` runs the whole
chain on tiny models and a handful of windows (set `smoke2`, which first
trains round 1's smoke models).

**Inputs** beyond round 1's: the 2023 validation predictions of `A2`, `B2`,
`C1`, `nwp_fitted` and `published_windfm`, and `published_windfm`'s `test`
and `confirmation` predictions (`data/study/processed/predictions/<method>/<split>.parquet`
and `.json`), and `models/study/B/B2.pt`.

**Details not fixed by the plan.** The random-hour index leaves the `aeroup`
column empty (no design reads it). The sampler check reads the histories
from the study's hourly tables, as the sampling runs do. In the smoke run the
sampler check passes with all but one of its three windows.

### What was run, and where (round 2)

**One run** of `python scripts/supplementary_server.py --set server2
--device cuda --threads 4 --cpu_jobs 6`, on the machine of round 1 (Linux
x86_64, 32 CPU cores, 52 GB RAM, NVIDIA RTX PRO 6000 Blackwell Workstation
Edition), at commit `f194c31` with no tracked file changed (every record
says so), on 7 December 2026 from 17:05 to 20:37 UTC (211 minutes). All 40
jobs finished at the first attempt: the 21 trainings, the 12 prediction runs
of round 1's models, the sampler check and the 6 sampling runs; then one run
of the scorer and one of the tables. No job was repeated.

**One deviation.** The plan ([Common rules](#common-rules-1): "8 processes
at a time") and `make supplementary2` at `f194c31` (`--cpu_jobs 8`) ran
eight CPU processes at once; the run was started with six, the number round
1 had run with. Each process still used 4 threads, as every record states
(`cpu_jobs` 6, `threads` 4); the change sets how many models trained side by
side, not what any of them computed. The Makefile and the command above were
changed to 6 afterwards (`e21cf89`).

**Sampler check.** Passed in every setting (43, 45 and 44 of 45 windows; the
rule asks for 41), so published WindFM was sampled with the cached sampler on
all 9,762 validation windows.

**Copied and checked.** The records, score files, tables and logs (101
files), the 21 models and the random-hour index (22 files) and the
predictions (258) were copied from the server, with the server's SHA-256 of
each file (`outputs/study/supplementary/server2_sha256.txt`).
`scripts/supplementary_r2_recheck.py`, run on the copy on a laptop (Apple
silicon, macOS), found every file equal to that list and every input of the
score files equal to the MD5 its record gives; it computed every score file
and `shortcut.json` again with the scorer's own functions from the copied
predictions, and of their 269,177 numbers 269,101 are identical: the other
76, all in `shortcut.json`, differ by at most 4.4 × 10⁻¹⁶ (rounding). The
tables rendered again equal `tables.md`. Its record is
`outputs/study/supplementary/server2_recheck.json`.

### Results of round 2

<!-- results of round 2: begin (written by scripts/supplementary_r2_tables.py --write) -->

Set `server2`: models `S_r2_...`, seeds 0, 1, 2. Errors and skills in % of rated power, farm averages; skill = 1 − error / reference error; intervals from the study's block bootstrap.

### Runs

| Run | Experiment | Training windows | Training (min) | Predictions (min) | Device | Threads | Jobs at once (CPU / device) | Peak memory (MB) | Machine |
|---|---|---|---|---|---|---|---|---|---|
| `S_r2_A2_issued` | F | 7,633 | 18 | 3 | cpu | 4 | 6 / 1 | 1779 | Linux x86_64 |
| `S_r2_A2_mixed` | F | 72,681 | 78 | 3 | cpu | 4 | 6 / 1 | 4147 | Linux x86_64 |
| `S_r2_A2_no_turbine_seed0` | H | 65,048 | 74 | 22 | cpu | 4 | 6 / 1 | 3727 | Linux x86_64 |
| `S_r2_A2_no_turbine_seed1` | H | 65,048 | 82 | 16 | cpu | 4 | 6 / 1 | 3720 | Linux x86_64 |
| `S_r2_A2_no_turbine_seed2` | H | 65,048 | 77 | 11 | cpu | 4 | 6 / 1 | 3716 | Linux x86_64 |
| `S_r2_A2_seed0` | H | 65,048 | 76 | 13 | cpu | 4 | 6 / 1 | 3811 | Linux x86_64 |
| `S_r2_A2_seed1` | H | 65,048 | 83 | 10 | cpu | 4 | 6 / 1 | 3813 | Linux x86_64 |
| `S_r2_A2_seed2` | H | 65,048 | 78 | 8 | cpu | 4 | 6 / 1 | 3805 | Linux x86_64 |
| `S_r2_B2_issued` | F | 7,633 | 0 | 5 | cuda | 4 | 6 / 1 | 2890 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_mixed` | F | 72,681 | 3 | 5 | cuda | 4 | 6 / 1 | 6547 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_seed0` | H | 65,048 | 3 | 18 | cuda | 4 | 6 / 1 | 6094 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_seed1` | H | 65,048 | 3 | 18 | cuda | 4 | 6 / 1 | 6129 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_seed2` | H | 65,048 | 3 | 19 | cuda | 4 | 6 / 1 | 6149 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_C1_issued` | F | 7,633 | 5 | 0 | cpu | 4 | 6 / 1 | 2217 | Linux x86_64 |
| `S_r2_C1_mixed` | F | 72,681 | 78 | 0 | cpu | 4 | 6 / 1 | 4519 | Linux x86_64 |
| `S_r2_C1_seed0` | H | 65,048 | 74 | 1 | cpu | 4 | 6 / 1 | 4151 | Linux x86_64 |
| `S_r2_C1_seed1` | H | 65,048 | 72 | 1 | cpu | 4 | 6 / 1 | 4158 | Linux x86_64 |
| `S_r2_C1_seed2` | H | 65,048 | 48 | 0 | cpu | 4 | 6 / 1 | 4148 | Linux x86_64 |
| `S_r2_C1_turbine_seed0` | H | 65,048 | 76 | 1 | cpu | 4 | 6 / 1 | 4152 | Linux x86_64 |
| `S_r2_C1_turbine_seed1` | H | 65,048 | 75 | 1 | cpu | 4 | 6 / 1 | 4146 | Linux x86_64 |
| `S_r2_C1_turbine_seed2` | H | 65,048 | 43 | 0 | cpu | 4 | 6 / 1 | 4157 | Linux x86_64 |
| `S_r2_T_B2_mae` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3591 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_B2_mean` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4907 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_B2_median` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4907 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_B2_rmse` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3586 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_mae` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3363 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_mean` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4954 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_median` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4954 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_rmse` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3365 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_A2_no_turbine_seed0` | H, fixed-hour reference | – | 0 | 5 | cpu | 4 | 6 / 1 | 2262 | Linux x86_64 |
| `S_r2_fixed_A2_no_turbine_seed1` | H, fixed-hour reference | – | 0 | 4 | cpu | 4 | 6 / 1 | 2235 | Linux x86_64 |
| `S_r2_fixed_A2_no_turbine_seed2` | H, fixed-hour reference | – | 0 | 4 | cpu | 4 | 6 / 1 | 2276 | Linux x86_64 |
| `S_r2_fixed_A2_seed0` | H, fixed-hour reference | – | 0 | 3 | cpu | 4 | 6 / 1 | 2297 | Linux x86_64 |
| `S_r2_fixed_A2_seed1` | H, fixed-hour reference | – | 0 | 3 | cpu | 4 | 6 / 1 | 2255 | Linux x86_64 |
| `S_r2_fixed_A2_seed2` | H, fixed-hour reference | – | 0 | 3 | cpu | 4 | 6 / 1 | 2299 | Linux x86_64 |
| `S_r2_fixed_B2_seed0` | H, fixed-hour reference | – | 0 | 18 | cuda | 4 | 6 / 1 | 2998 / 7909 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_B2_seed1` | H, fixed-hour reference | – | 0 | 18 | cuda | 4 | 6 / 1 | 3000 / 7909 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_B2_seed2` | H, fixed-hour reference | – | 0 | 18 | cuda | 4 | 6 / 1 | 3000 / 7909 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_C1_seed0` | H, fixed-hour reference | – | 0 | 0 | cpu | 4 | 6 / 1 | 2208 | Linux x86_64 |
| `S_r2_fixed_C1_seed1` | H, fixed-hour reference | – | 0 | 0 | cpu | 4 | 6 / 1 | 2263 | Linux x86_64 |
| `S_r2_fixed_C1_seed2` | H, fixed-hour reference | – | 0 | 0 | cpu | 4 | 6 / 1 | 2203 | Linux x86_64 |

### H: training windows with random start hours

Days 2017-01-11 to 2022-12-24 (2,174), seed 0; 65,048 of 89,134 drawn windows complete.

| Farm | Windows, random hours | Windows, study's index | Cramér's V, random hours | Cramér's V, study's index | Start hours per turbine, random hours | Start hours per turbine, study's index |
|---|---|---|---|---|---|---|
| Hill of Towie | 34,490 | 34,509 | 0.025 | 1.000 | 24–24 | 1–1 |
| Kelmarsh | 9,578 | 9,590 | 0.051 | 1.000 | 24–24 | 1–1 |
| Penmanshiel | 20,980 | 20,937 | 0.035 | 1.000 | 24–24 | 1–1 |

### T: the sampler against the released sampler

| Setting | Samples | Temperature | Top-p | Windows reproduced | Seconds per window, cached / released |
|---|---|---|---|---|---|
| t1 | 50 | 1.0 | 1.0 | 43 of 45 | 0.443 / 1.582 |
| mae | 20 | 0.6 | 0.9 | 45 of 45 | 0.408 / 0.729 |
| rmse | 20 | 0.9 | 0.9 | 44 of 45 | 0.424 / 0.751 |

Rule: at least 41 of 45 windows in every setting; met: published WindFM was sampled with the cached sampler (device cuda).

Largest absolute difference between a frozen or stored method's errors in these files and in the study's score files of the same windows: 0 percentage points.

### H: day-ahead MAE of each seed and spread

| Windows | Hours | Design | Seed 0 | Seed 1 | Seed 2 | Spread |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | random | A | 8.76 | 8.73 | 8.75 | 0.02 |
| validation 2023 (9,762) | random | A without turbine | 9.47 | 9.44 | 9.45 | 0.03 |
| validation 2023 (9,762) | random | B | 11.00 | 11.02 | 10.99 | 0.03 |
| validation 2023 (9,762) | random | C | 9.22 | 9.17 | 9.27 | 0.09 |
| validation 2023 (9,762) | random | C with turbine | 8.88 | 8.93 | 8.83 | 0.10 |
| validation 2023 (9,762) | fixed | A | 8.72 | 8.73 | 8.73 | 0.01 |
| validation 2023 (9,762) | fixed | A without turbine | 9.47 | 9.49 | 9.48 | 0.02 |
| validation 2023 (9,762) | fixed | B | 11.00 | 11.00 | 10.99 | 0.01 |
| validation 2023 (9,762) | fixed | C | 9.08 | 9.07 | 9.03 | 0.05 |
| primary test (253) | random | A | 8.96 | 8.92 | 8.94 | 0.04 |
| primary test (253) | random | A without turbine | 9.30 | 9.28 | 9.31 | 0.04 |
| primary test (253) | random | B | 10.84 | 10.75 | 10.92 | 0.17 |
| primary test (253) | random | C | 9.91 | 9.94 | 10.03 | 0.13 |
| primary test (253) | random | C with turbine | 9.20 | 9.34 | 9.35 | 0.15 |
| primary test (253) | fixed | A | 8.90 | 8.92 | 8.92 | 0.02 |
| primary test (253) | fixed | A without turbine | 9.30 | 9.30 | 9.30 | 0.01 |
| primary test (253) | fixed | B | 10.94 | 10.81 | 11.00 | 0.19 |
| primary test (253) | fixed | C | 10.40 | 10.55 | 10.40 | 0.15 |
| Hill of Towie 2025 (194) | random | A | 10.94 | 10.93 | 10.91 | 0.03 |
| Hill of Towie 2025 (194) | random | A without turbine | 11.52 | 11.51 | 11.52 | 0.01 |
| Hill of Towie 2025 (194) | random | B | 12.86 | 12.86 | 12.81 | 0.05 |
| Hill of Towie 2025 (194) | random | C | 12.25 | 12.38 | 12.34 | 0.13 |
| Hill of Towie 2025 (194) | random | C with turbine | 11.41 | 11.49 | 11.41 | 0.08 |
| Hill of Towie 2025 (194) | fixed | A | 10.88 | 10.88 | 10.89 | 0.01 |
| Hill of Towie 2025 (194) | fixed | A without turbine | 11.55 | 11.54 | 11.54 | 0.01 |
| Hill of Towie 2025 (194) | fixed | B | 12.87 | 12.86 | 12.95 | 0.09 |
| Hill of Towie 2025 (194) | fixed | C | 13.16 | 13.23 | 13.09 | 0.14 |
| dense 2024 (7,633) | random | A | 9.43 | 9.41 | 9.41 | 0.02 |
| dense 2024 (7,633) | random | A without turbine | 9.71 | 9.67 | 9.70 | 0.04 |
| dense 2024 (7,633) | random | B | 11.28 | 11.28 | 11.30 | 0.02 |
| dense 2024 (7,633) | random | C | 10.02 | 9.99 | 10.17 | 0.18 |
| dense 2024 (7,633) | random | C with turbine | 9.62 | 9.64 | 9.58 | 0.07 |
| dense 2024 (7,633) | fixed | A | 9.39 | 9.39 | 9.40 | 0.01 |
| dense 2024 (7,633) | fixed | A without turbine | 9.71 | 9.72 | 9.72 | 0.01 |
| dense 2024 (7,633) | fixed | B | 11.34 | 11.33 | 11.36 | 0.04 |
| dense 2024 (7,633) | fixed | C | 10.31 | 10.33 | 10.19 | 0.14 |
| dense Hill of Towie 2025 (5,804) | random | A | 10.22 | 10.21 | 10.21 | 0.01 |
| dense Hill of Towie 2025 (5,804) | random | A without turbine | 10.88 | 10.84 | 10.87 | 0.04 |
| dense Hill of Towie 2025 (5,804) | random | B | 12.66 | 12.70 | 12.66 | 0.04 |
| dense Hill of Towie 2025 (5,804) | random | C | 11.56 | 11.71 | 11.82 | 0.26 |
| dense Hill of Towie 2025 (5,804) | random | C with turbine | 10.77 | 10.87 | 10.99 | 0.22 |
| dense Hill of Towie 2025 (5,804) | fixed | A | 10.18 | 10.20 | 10.20 | 0.02 |
| dense Hill of Towie 2025 (5,804) | fixed | A without turbine | 10.87 | 10.88 | 10.87 | 0.01 |
| dense Hill of Towie 2025 (5,804) | fixed | B | 12.74 | 12.71 | 12.72 | 0.02 |
| dense Hill of Towie 2025 (5,804) | fixed | C | 12.01 | 11.98 | 11.99 | 0.03 |

### H: random hours against fixed hours, same configuration and seed

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.004 [−0.006, −0.002] loses | −0.003 [−0.005, −0.001] loses | −0.003 [−0.004, −0.001] loses | −0.002 [−0.004, −0.001] loses |
| validation 2023 (9,762) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.003 [−0.005, −0.002] loses | −0.002 [−0.004, −0.001] loses | −0.002 [−0.003, −0.001] loses | −0.001 [−0.002, −0.000] loses |
| validation 2023 (9,762) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.001 [−0.003, +0.002] tie | +0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.002] tie | +0.001 [−0.001, +0.002] tie |
| validation 2023 (9,762) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | +0.001 [+0.000, +0.002] beats | +0.002 [+0.001, +0.002] beats | +0.002 [+0.001, +0.003] beats | +0.002 [+0.001, +0.003] beats |
| validation 2023 (9,762) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.001 [−0.004, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.003, +0.000] tie |
| validation 2023 (9,762) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.000 [−0.002, +0.001] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie |
| validation 2023 (9,762) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | +0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.002] tie | +0.001 [−0.001, +0.002] tie | +0.001 [−0.001, +0.002] tie |
| validation 2023 (9,762) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| validation 2023 (9,762) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.005 [+0.002, +0.008] beats | +0.003 [+0.001, +0.005] beats | +0.002 [−0.000, +0.004] tie | +0.000 [−0.002, +0.002] tie |
| validation 2023 (9,762) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.001 [−0.000, +0.002] tie | +0.000 [−0.000, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| validation 2023 (9,762) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.003 [+0.001, +0.006] beats | +0.003 [+0.001, +0.005] beats | +0.002 [+0.001, +0.004] beats | +0.002 [+0.000, +0.003] beats |
| validation 2023 (9,762) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.001 [−0.000, +0.003] tie | +0.001 [−0.000, +0.002] tie | +0.001 [−0.000, +0.002] tie | +0.001 [+0.000, +0.001] beats |
| validation 2023 (9,762) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.000 [−0.002, +0.003] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.003, +0.004] tie |
| validation 2023 (9,762) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | −0.001 [−0.003, +0.002] tie | +0.001 [−0.002, +0.003] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.003, +0.004] tie |
| validation 2023 (9,762) | B seed 1, random hours vs B seed 1, fixed hours | MAE | −0.002 [−0.005, +0.001] tie | −0.002 [−0.005, +0.000] tie | −0.001 [−0.004, +0.001] tie | +0.000 [−0.002, +0.002] tie |
| validation 2023 (9,762) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | −0.002 [−0.005, +0.001] tie | −0.001 [−0.004, +0.001] tie | −0.000 [−0.003, +0.002] tie | +0.001 [−0.001, +0.003] tie |
| validation 2023 (9,762) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.000 [−0.002, +0.003] tie | +0.001 [−0.002, +0.003] tie | +0.001 [−0.002, +0.003] tie | −0.001 [−0.004, +0.002] tie |
| validation 2023 (9,762) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.004] tie | −0.000 [−0.004, +0.003] tie |
| validation 2023 (9,762) | C seed 0, random hours vs C seed 0, fixed hours | MAE | −0.015 [−0.035, +0.007] tie | −0.018 [−0.035, −0.002] loses | −0.022 [−0.038, −0.007] loses | −0.022 [−0.039, −0.007] loses |
| validation 2023 (9,762) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | −0.009 [−0.031, +0.017] tie | −0.012 [−0.030, +0.007] tie | −0.016 [−0.034, +0.000] tie | −0.017 [−0.035, −0.002] loses |
| validation 2023 (9,762) | C seed 1, random hours vs C seed 1, fixed hours | MAE | −0.011 [−0.036, +0.018] tie | −0.014 [−0.034, +0.007] tie | −0.015 [−0.034, +0.005] tie | −0.016 [−0.033, +0.003] tie |
| validation 2023 (9,762) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | −0.005 [−0.033, +0.030] tie | −0.008 [−0.030, +0.017] tie | −0.009 [−0.030, +0.014] tie | −0.010 [−0.029, +0.012] tie |
| validation 2023 (9,762) | C seed 2, random hours vs C seed 2, fixed hours | MAE | −0.026 [−0.057, +0.008] tie | −0.030 [−0.056, −0.002] loses | −0.033 [−0.058, −0.008] loses | −0.036 [−0.057, −0.016] loses |
| validation 2023 (9,762) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | −0.016 [−0.049, +0.020] tie | −0.021 [−0.049, +0.009] tie | −0.024 [−0.050, +0.002] tie | −0.029 [−0.051, −0.008] loses |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.023 [+0.013, +0.032] beats | +0.022 [+0.013, +0.032] beats | +0.020 [+0.011, +0.029] beats | +0.019 [+0.010, +0.029] beats |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.023 [+0.013, +0.033] beats | +0.022 [+0.013, +0.032] beats | +0.019 [+0.010, +0.029] beats | +0.017 [+0.008, +0.027] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.015 [+0.002, +0.030] beats | +0.014 [+0.003, +0.026] beats | +0.014 [+0.002, +0.026] beats | +0.014 [+0.002, +0.026] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.016 [+0.001, +0.033] beats | +0.015 [+0.002, +0.030] beats | +0.015 [+0.002, +0.029] beats | +0.015 [+0.002, +0.028] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.022 [−0.001, +0.041] tie | +0.021 [+0.002, +0.038] beats | +0.019 [+0.001, +0.035] beats | +0.018 [+0.005, +0.030] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.024 [−0.000, +0.044] tie | +0.022 [+0.002, +0.040] beats | +0.020 [+0.001, +0.037] beats | +0.018 [+0.004, +0.030] beats |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.037 [+0.016, +0.055] beats | +0.040 [+0.023, +0.055] beats | +0.041 [+0.027, +0.055] beats | +0.040 [+0.027, +0.053] beats |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.031 [+0.003, +0.053] beats | +0.034 [+0.013, +0.052] beats | +0.035 [+0.017, +0.052] beats | +0.034 [+0.018, +0.050] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.026 [+0.006, +0.044] beats | +0.028 [+0.013, +0.042] beats | +0.029 [+0.015, +0.041] beats | +0.029 [+0.016, +0.041] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.021 [−0.001, +0.040] tie | +0.023 [+0.007, +0.038] beats | +0.024 [+0.010, +0.038] beats | +0.024 [+0.010, +0.037] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.047 [+0.009, +0.076] beats | +0.049 [+0.016, +0.076] beats | +0.050 [+0.018, +0.076] beats | +0.052 [+0.028, +0.074] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.039 [−0.002, +0.071] tie | +0.042 [+0.005, +0.071] beats | +0.043 [+0.008, +0.071] beats | +0.045 [+0.020, +0.069] beats |
| primary test (253) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.006 [−0.012, −0.001] loses | −0.005 [−0.009, −0.002] loses | −0.004 [−0.006, −0.002] loses | −0.001 [−0.002, −0.000] loses |
| primary test (253) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.002 [−0.005, +0.001] tie | −0.002 [−0.005, −0.000] loses | −0.002 [−0.004, −0.001] loses | −0.001 [−0.001, +0.001] tie |
| primary test (253) | A seed 1, random hours vs A seed 1, fixed hours | MAE | +0.000 [−0.006, +0.007] tie | −0.000 [−0.004, +0.003] tie | −0.002 [−0.005, +0.001] tie | −0.000 [−0.002, +0.002] tie |
| primary test (253) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | −0.000 [−0.003, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.000 [−0.001, +0.001] tie | +0.000 [−0.000, +0.001] tie |
| primary test (253) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.002 [−0.007, +0.003] tie | +0.001 [−0.002, +0.004] tie | −0.001 [−0.004, +0.002] tie | −0.001 [−0.002, +0.001] tie |
| primary test (253) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.002 [−0.006, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie |
| primary test (253) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | −0.001 [−0.006, +0.004] tie | −0.000 [−0.005, +0.004] tie | −0.001 [−0.005, +0.002] tie | +0.000 [−0.001, +0.002] tie |
| primary test (253) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | −0.002 [−0.005, +0.002] tie | −0.002 [−0.005, +0.001] tie | −0.002 [−0.004, +0.000] tie | −0.000 [−0.001, +0.001] tie |
| primary test (253) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.002 [−0.004, +0.009] tie | +0.003 [−0.002, +0.008] tie | +0.003 [−0.000, +0.006] tie | +0.003 [+0.002, +0.004] beats |
| primary test (253) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | −0.000 [−0.004, +0.003] tie | −0.000 [−0.002, +0.003] tie | +0.000 [−0.001, +0.002] tie | +0.001 [+0.000, +0.002] beats |
| primary test (253) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | −0.001 [−0.006, +0.004] tie | +0.003 [−0.001, +0.006] tie | +0.003 [+0.000, +0.005] beats | +0.002 [+0.001, +0.003] beats |
| primary test (253) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | −0.001 [−0.005, +0.002] tie | +0.001 [−0.002, +0.003] tie | −0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.010 [+0.001, +0.018] beats | +0.002 [−0.006, +0.010] tie | +0.005 [−0.002, +0.012] tie | +0.004 [−0.001, +0.008] tie |
| primary test (253) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.007 [−0.001, +0.015] tie | +0.004 [−0.004, +0.011] tie | +0.007 [−0.001, +0.014] tie | +0.005 [+0.001, +0.009] beats |
| primary test (253) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.005 [−0.009, +0.023] tie | +0.009 [−0.003, +0.021] tie | +0.008 [+0.000, +0.017] beats | +0.002 [−0.002, +0.005] tie |
| primary test (253) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | +0.008 [−0.006, +0.023] tie | +0.007 [−0.003, +0.017] tie | +0.007 [+0.001, +0.014] beats | +0.002 [−0.002, +0.006] tie |
| primary test (253) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.007 [−0.001, +0.015] tie | +0.004 [−0.006, +0.013] tie | +0.004 [−0.004, +0.011] tie | +0.004 [−0.001, +0.009] tie |
| primary test (253) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.006 [−0.003, +0.014] tie | +0.005 [−0.005, +0.013] tie | +0.003 [−0.004, +0.011] tie | +0.005 [−0.001, +0.010] tie |
| primary test (253) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.048 [+0.006, +0.087] beats | +0.047 [+0.017, +0.074] beats | +0.038 [+0.008, +0.062] beats | +0.021 [+0.001, +0.037] beats |
| primary test (253) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.059 [+0.016, +0.100] beats | +0.058 [+0.026, +0.086] beats | +0.047 [+0.016, +0.072] beats | +0.028 [+0.007, +0.045] beats |
| primary test (253) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.058 [+0.009, +0.105] beats | +0.052 [+0.016, +0.091] beats | +0.050 [+0.018, +0.082] beats | +0.033 [+0.014, +0.051] beats |
| primary test (253) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.065 [+0.012, +0.117] beats | +0.059 [+0.020, +0.103] beats | +0.056 [+0.022, +0.092] beats | +0.039 [+0.019, +0.058] beats |
| primary test (253) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.036 [−0.003, +0.073] tie | +0.031 [+0.003, +0.059] beats | +0.026 [−0.002, +0.052] tie | +0.013 [−0.007, +0.028] tie |
| primary test (253) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.042 [+0.004, +0.078] beats | +0.041 [+0.012, +0.070] beats | +0.035 [+0.005, +0.063] beats | +0.019 [−0.001, +0.035] tie |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.116 [+0.080, +0.153] beats | +0.078 [+0.047, +0.110] beats | +0.070 [+0.042, +0.100] beats | +0.037 [+0.019, +0.055] beats |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.119 [+0.084, +0.156] beats | +0.081 [+0.049, +0.112] beats | +0.073 [+0.043, +0.104] beats | +0.038 [+0.021, +0.056] beats |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.115 [+0.076, +0.152] beats | +0.078 [+0.043, +0.109] beats | +0.070 [+0.040, +0.100] beats | +0.041 [+0.025, +0.059] beats |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.119 [+0.082, +0.155] beats | +0.082 [+0.045, +0.114] beats | +0.073 [+0.041, +0.104] beats | +0.040 [+0.023, +0.059] beats |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.101 [+0.063, +0.140] beats | +0.064 [+0.027, +0.099] beats | +0.056 [+0.023, +0.088] beats | +0.038 [+0.020, +0.056] beats |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.103 [+0.066, +0.139] beats | +0.069 [+0.032, +0.103] beats | +0.059 [+0.026, +0.092] beats | +0.038 [+0.020, +0.056] beats |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.071 [+0.044, +0.098] beats | +0.032 [+0.005, +0.059] beats | +0.034 [+0.007, +0.062] beats | +0.017 [−0.001, +0.036] tie |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.064 [+0.037, +0.091] beats | +0.025 [−0.004, +0.053] tie | +0.028 [−0.000, +0.057] tie | +0.011 [−0.007, +0.032] tie |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.060 [+0.026, +0.089] beats | +0.027 [−0.001, +0.054] tie | +0.021 [−0.001, +0.043] tie | +0.009 [−0.005, +0.023] tie |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.057 [+0.022, +0.088] beats | +0.024 [−0.007, +0.052] tie | +0.018 [−0.006, +0.041] tie | +0.002 [−0.012, +0.017] tie |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.068 [+0.028, +0.105] beats | +0.033 [−0.009, +0.070] tie | +0.030 [−0.007, +0.068] tie | +0.025 [+0.004, +0.052] beats |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.063 [+0.020, +0.103] beats | +0.029 [−0.015, +0.067] tie | +0.025 [−0.015, +0.065] tie | +0.019 [−0.004, +0.048] tie |
| Hill of Towie 2025 (194) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.005 [−0.010, −0.001] loses | −0.003 [−0.006, −0.000] loses | −0.002 [−0.004, −0.000] loses | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.001 [−0.003, +0.002] tie | −0.001 [−0.002, +0.001] tie | −0.000 [−0.002, +0.001] tie | −0.001 [−0.001, −0.000] loses |
| Hill of Towie 2025 (194) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.005 [−0.009, −0.002] loses | −0.004 [−0.005, −0.002] loses | −0.002 [−0.004, −0.001] loses | +0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.003 [−0.007, +0.001] tie | −0.002 [−0.004, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.000 [−0.002, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.001 [−0.003, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.001 [−0.001, +0.000] tie | +0.000 [−0.000, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | +0.002 [−0.002, +0.006] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.000 [−0.002, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | +0.001 [−0.001, +0.003] tie | −0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.002 [−0.002, +0.006] tie | +0.001 [−0.002, +0.004] tie | −0.001 [−0.006, +0.002] tie | −0.002 [−0.006, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.002, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.001 [−0.003, +0.002] tie | −0.001 [−0.003, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.001 [−0.002, +0.005] tie | +0.001 [−0.002, +0.004] tie | −0.000 [−0.003, +0.003] tie | −0.001 [−0.003, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.001 [−0.001, +0.003] tie | +0.000 [−0.001, +0.002] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.000 [−0.007, +0.008] tie | +0.003 [−0.005, +0.011] tie | +0.002 [−0.004, +0.008] tie | +0.003 [−0.003, +0.009] tie |
| Hill of Towie 2025 (194) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.002 [−0.005, +0.009] tie | +0.003 [−0.004, +0.011] tie | +0.003 [−0.003, +0.008] tie | +0.003 [−0.003, +0.008] tie |
| Hill of Towie 2025 (194) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.000 [−0.005, +0.006] tie | +0.002 [−0.003, +0.009] tie | +0.002 [−0.005, +0.009] tie | +0.001 [−0.003, +0.004] tie |
| Hill of Towie 2025 (194) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | −0.002 [−0.011, +0.007] tie | +0.001 [−0.006, +0.009] tie | +0.002 [−0.005, +0.009] tie | +0.001 [−0.002, +0.005] tie |
| Hill of Towie 2025 (194) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.010 [+0.001, +0.020] beats | +0.002 [−0.007, +0.012] tie | +0.003 [−0.004, +0.010] tie | +0.001 [−0.003, +0.004] tie |
| Hill of Towie 2025 (194) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.012 [+0.001, +0.024] beats | +0.003 [−0.006, +0.012] tie | +0.004 [−0.003, +0.011] tie | +0.000 [−0.003, +0.004] tie |
| Hill of Towie 2025 (194) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.070 [+0.017, +0.121] beats | +0.076 [+0.042, +0.114] beats | +0.072 [+0.046, +0.098] beats | +0.046 [+0.025, +0.066] beats |
| Hill of Towie 2025 (194) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.076 [+0.023, +0.129] beats | +0.085 [+0.047, +0.125] beats | +0.081 [+0.054, +0.109] beats | +0.057 [+0.034, +0.079] beats |
| Hill of Towie 2025 (194) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.064 [+0.018, +0.114] beats | +0.088 [+0.056, +0.125] beats | +0.076 [+0.050, +0.104] beats | +0.053 [+0.027, +0.077] beats |
| Hill of Towie 2025 (194) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.076 [+0.029, +0.127] beats | +0.101 [+0.064, +0.140] beats | +0.089 [+0.060, +0.119] beats | +0.066 [+0.036, +0.093] beats |
| Hill of Towie 2025 (194) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.057 [+0.008, +0.105] beats | +0.072 [+0.043, +0.104] beats | +0.060 [+0.033, +0.086] beats | +0.039 [+0.017, +0.060] beats |
| Hill of Towie 2025 (194) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.058 [+0.010, +0.106] beats | +0.076 [+0.046, +0.109] beats | +0.064 [+0.037, +0.092] beats | +0.050 [+0.025, +0.074] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.133 [+0.091, +0.172] beats | +0.140 [+0.116, +0.166] beats | +0.136 [+0.110, +0.160] beats | +0.081 [+0.063, +0.098] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.135 [+0.091, +0.178] beats | +0.145 [+0.119, +0.175] beats | +0.139 [+0.112, +0.165] beats | +0.082 [+0.064, +0.100] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.132 [+0.096, +0.165] beats | +0.143 [+0.122, +0.166] beats | +0.130 [+0.105, +0.153] beats | +0.075 [+0.054, +0.094] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.134 [+0.096, +0.172] beats | +0.147 [+0.124, +0.174] beats | +0.134 [+0.107, +0.160] beats | +0.077 [+0.054, +0.099] beats |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.128 [+0.089, +0.168] beats | +0.133 [+0.110, +0.159] beats | +0.130 [+0.106, +0.153] beats | +0.079 [+0.063, +0.093] beats |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.130 [+0.088, +0.174] beats | +0.137 [+0.111, +0.166] beats | +0.135 [+0.110, +0.159] beats | +0.083 [+0.066, +0.100] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.068 [+0.030, +0.105] beats | +0.069 [+0.033, +0.101] beats | +0.069 [+0.038, +0.096] beats | +0.038 [+0.014, +0.062] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.064 [+0.027, +0.098] beats | +0.066 [+0.029, +0.098] beats | +0.063 [+0.032, +0.092] beats | +0.027 [+0.001, +0.053] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.072 [+0.035, +0.109] beats | +0.060 [+0.024, +0.091] beats | +0.058 [+0.028, +0.083] beats | +0.023 [+0.002, +0.043] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.062 [+0.020, +0.103] beats | +0.052 [+0.012, +0.086] beats | +0.049 [+0.017, +0.078] beats | +0.012 [−0.011, +0.034] tie |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.075 [+0.036, +0.110] beats | +0.066 [+0.035, +0.099] beats | +0.075 [+0.045, +0.103] beats | +0.041 [+0.018, +0.065] beats |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.076 [+0.037, +0.114] beats | +0.066 [+0.035, +0.098] beats | +0.075 [+0.046, +0.102] beats | +0.035 [+0.010, +0.060] beats |
| dense 2024 (7,633) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.004 [−0.005, −0.003] loses | −0.003 [−0.004, −0.002] loses | −0.002 [−0.004, −0.001] loses | −0.001 [−0.002, −0.001] loses |
| dense 2024 (7,633) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.003 [−0.004, −0.001] loses | −0.002 [−0.003, −0.001] loses | −0.002 [−0.002, −0.001] loses | −0.001 [−0.001, −0.000] loses |
| dense 2024 (7,633) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.002 [−0.004, −0.000] loses | −0.001 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | −0.000 [−0.001, +0.001] tie | +0.001 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | −0.000 [−0.000, +0.000] tie |
| dense 2024 (7,633) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.001 [−0.002, −0.000] loses | −0.001 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | −0.000 [−0.002, +0.002] tie | +0.001 [−0.000, +0.002] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| dense 2024 (7,633) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | −0.001 [−0.003, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.005 [+0.004, +0.007] beats | +0.004 [+0.002, +0.005] beats | +0.003 [+0.002, +0.004] beats | +0.002 [+0.001, +0.002] beats |
| dense 2024 (7,633) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.001 [+0.000, +0.001] beats | +0.001 [+0.000, +0.001] beats | +0.000 [+0.000, +0.001] beats |
| dense 2024 (7,633) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.002 [+0.000, +0.004] beats | +0.001 [+0.000, +0.003] beats | +0.001 [−0.000, +0.002] tie | +0.001 [+0.000, +0.001] beats |
| dense 2024 (7,633) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie |
| dense 2024 (7,633) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.006 [+0.002, +0.009] beats | +0.003 [+0.000, +0.005] beats | +0.002 [−0.000, +0.005] tie | +0.003 [+0.001, +0.005] beats |
| dense 2024 (7,633) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.005 [+0.002, +0.008] beats | +0.002 [−0.000, +0.005] tie | +0.002 [−0.001, +0.004] tie | +0.002 [−0.000, +0.005] tie |
| dense 2024 (7,633) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.004 [+0.001, +0.007] beats | +0.003 [+0.000, +0.006] beats | +0.002 [−0.000, +0.005] tie | +0.001 [−0.001, +0.003] tie |
| dense 2024 (7,633) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | +0.005 [+0.002, +0.008] beats | +0.003 [+0.000, +0.006] beats | +0.002 [−0.000, +0.005] tie | +0.001 [−0.001, +0.003] tie |
| dense 2024 (7,633) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.005 [+0.002, +0.009] beats | +0.003 [+0.001, +0.006] beats | +0.002 [+0.000, +0.005] beats | +0.002 [−0.000, +0.004] tie |
| dense 2024 (7,633) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.005 [+0.002, +0.009] beats | +0.004 [+0.001, +0.006] beats | +0.003 [−0.000, +0.005] tie | +0.002 [−0.000, +0.004] tie |
| dense 2024 (7,633) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.029 [+0.005, +0.050] beats | +0.027 [+0.007, +0.044] beats | +0.022 [+0.003, +0.039] beats | +0.009 [−0.005, +0.021] tie |
| dense 2024 (7,633) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.036 [+0.012, +0.058] beats | +0.033 [+0.012, +0.051] beats | +0.027 [+0.008, +0.045] beats | +0.015 [−0.000, +0.027] tie |
| dense 2024 (7,633) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.033 [+0.009, +0.057] beats | +0.029 [+0.009, +0.050] beats | +0.026 [+0.008, +0.045] beats | +0.016 [+0.005, +0.027] beats |
| dense 2024 (7,633) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.036 [+0.011, +0.062] beats | +0.032 [+0.011, +0.054] beats | +0.029 [+0.010, +0.050] beats | +0.022 [+0.010, +0.033] beats |
| dense 2024 (7,633) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.003 [−0.024, +0.024] tie | +0.004 [−0.016, +0.021] tie | +0.002 [−0.016, +0.018] tie | −0.002 [−0.016, +0.009] tie |
| dense 2024 (7,633) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.007 [−0.019, +0.030] tie | +0.009 [−0.012, +0.027] tie | +0.007 [−0.013, +0.023] tie | +0.004 [−0.011, +0.015] tie |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.068 [+0.052, +0.085] beats | +0.061 [+0.047, +0.076] beats | +0.052 [+0.040, +0.066] beats | +0.030 [+0.022, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.070 [+0.054, +0.087] beats | +0.062 [+0.048, +0.076] beats | +0.053 [+0.039, +0.067] beats | +0.030 [+0.021, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.066 [+0.049, +0.083] beats | +0.059 [+0.044, +0.072] beats | +0.051 [+0.038, +0.063] beats | +0.031 [+0.022, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.068 [+0.051, +0.085] beats | +0.059 [+0.044, +0.073] beats | +0.051 [+0.037, +0.064] beats | +0.030 [+0.022, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.060 [+0.040, +0.077] beats | +0.051 [+0.033, +0.066] beats | +0.044 [+0.029, +0.058] beats | +0.029 [+0.020, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.061 [+0.040, +0.079] beats | +0.051 [+0.033, +0.066] beats | +0.044 [+0.028, +0.058] beats | +0.029 [+0.020, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.040 [+0.018, +0.063] beats | +0.035 [+0.017, +0.054] beats | +0.031 [+0.015, +0.048] beats | +0.021 [+0.011, +0.034] beats |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.036 [+0.013, +0.060] beats | +0.030 [+0.012, +0.050] beats | +0.026 [+0.010, +0.044] beats | +0.015 [+0.004, +0.029] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.034 [+0.015, +0.055] beats | +0.031 [+0.014, +0.047] beats | +0.026 [+0.012, +0.039] beats | +0.015 [+0.007, +0.024] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.033 [+0.014, +0.053] beats | +0.028 [+0.011, +0.044] beats | +0.022 [+0.008, +0.036] beats | +0.009 [+0.000, +0.017] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.058 [+0.029, +0.087] beats | +0.047 [+0.023, +0.069] beats | +0.042 [+0.021, +0.063] beats | +0.031 [+0.018, +0.046] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.054 [+0.024, +0.084] beats | +0.042 [+0.018, +0.066] beats | +0.037 [+0.016, +0.059] beats | +0.025 [+0.012, +0.041] beats |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.004 [−0.007, −0.001] loses | −0.002 [−0.004, −0.000] loses | −0.001 [−0.003, −0.000] loses | −0.001 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.002 [−0.003, −0.001] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.001, −0.000] loses |
| dense Hill of Towie 2025 (5,804) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.001 [−0.003, −0.000] loses | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | +0.000 [−0.000, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.000] tie | −0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | −0.000 [−0.003, +0.001] tie | −0.001 [−0.002, +0.001] tie | −0.000 [−0.002, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | +0.000 [−0.001, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.001 [+0.000, +0.001] beats | +0.001 [+0.000, +0.001] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.004 [+0.002, +0.006] beats | +0.002 [+0.000, +0.004] beats | +0.001 [+0.000, +0.003] beats | +0.000 [−0.000, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.000 [−0.002, +0.002] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.002] tie | −0.000 [−0.001, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.001 [−0.000, +0.001] tie | +0.001 [−0.000, +0.002] tie | +0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.006 [+0.002, +0.010] beats | +0.004 [+0.001, +0.008] beats | +0.003 [−0.001, +0.006] tie | +0.002 [−0.001, +0.005] tie |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.005 [+0.001, +0.009] beats | +0.003 [−0.000, +0.007] tie | +0.002 [−0.002, +0.005] tie | +0.001 [−0.002, +0.004] tie |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.001 [−0.004, +0.006] tie | −0.001 [−0.005, +0.004] tie | −0.002 [−0.006, +0.002] tie | +0.000 [−0.003, +0.003] tie |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | +0.002 [−0.003, +0.007] tie | +0.000 [−0.004, +0.005] tie | −0.001 [−0.005, +0.003] tie | +0.000 [−0.002, +0.003] tie |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.004 [−0.001, +0.010] tie | +0.003 [−0.001, +0.007] tie | +0.002 [−0.002, +0.006] tie | +0.001 [−0.002, +0.003] tie |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.005 [−0.000, +0.010] tie | +0.003 [−0.001, +0.007] tie | +0.002 [−0.002, +0.005] tie | −0.000 [−0.003, +0.002] tie |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.038 [+0.006, +0.077] beats | +0.034 [+0.008, +0.062] beats | +0.029 [+0.004, +0.054] beats | +0.024 [+0.003, +0.043] beats |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.041 [+0.010, +0.077] beats | +0.039 [+0.014, +0.065] beats | +0.035 [+0.011, +0.059] beats | +0.032 [+0.012, +0.051] beats |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.023 [−0.015, +0.051] tie | +0.026 [−0.003, +0.051] tie | +0.025 [−0.002, +0.049] tie | +0.032 [+0.009, +0.052] beats |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.031 [−0.005, +0.060] tie | +0.034 [+0.006, +0.060] beats | +0.036 [+0.008, +0.060] beats | +0.043 [+0.020, +0.062] beats |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.014 [−0.020, +0.053] tie | +0.015 [−0.009, +0.042] tie | +0.017 [−0.004, +0.037] tie | +0.018 [−0.002, +0.034] tie |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.015 [−0.019, +0.055] tie | +0.017 [−0.006, +0.044] tie | +0.021 [+0.002, +0.041] beats | +0.025 [+0.005, +0.041] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.104 [+0.083, +0.128] beats | +0.095 [+0.077, +0.115] beats | +0.086 [+0.070, +0.104] beats | +0.057 [+0.048, +0.068] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.102 [+0.082, +0.125] beats | +0.093 [+0.075, +0.114] beats | +0.085 [+0.069, +0.104] beats | +0.055 [+0.045, +0.065] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.093 [+0.071, +0.113] beats | +0.086 [+0.068, +0.103] beats | +0.075 [+0.059, +0.091] beats | +0.048 [+0.039, +0.056] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.098 [+0.075, +0.119] beats | +0.090 [+0.071, +0.109] beats | +0.078 [+0.061, +0.096] beats | +0.048 [+0.039, +0.057] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.084 [+0.059, +0.106] beats | +0.076 [+0.059, +0.091] beats | +0.071 [+0.056, +0.084] beats | +0.046 [+0.036, +0.056] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.084 [+0.058, +0.108] beats | +0.077 [+0.060, +0.093] beats | +0.072 [+0.057, +0.086] beats | +0.046 [+0.035, +0.056] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.069 [+0.040, +0.096] beats | +0.063 [+0.037, +0.089] beats | +0.059 [+0.034, +0.084] beats | +0.034 [+0.013, +0.055] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.063 [+0.033, +0.092] beats | +0.057 [+0.029, +0.084] beats | +0.052 [+0.025, +0.078] beats | +0.023 [+0.002, +0.045] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.072 [+0.038, +0.105] beats | +0.062 [+0.034, +0.089] beats | +0.051 [+0.022, +0.077] beats | +0.016 [−0.007, +0.040] tie |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.069 [+0.032, +0.102] beats | +0.058 [+0.027, +0.086] beats | +0.044 [+0.011, +0.072] beats | +0.005 [−0.018, +0.031] tie |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.071 [+0.031, +0.106] beats | +0.062 [+0.034, +0.088] beats | +0.055 [+0.033, +0.077] beats | +0.029 [+0.009, +0.049] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.069 [+0.030, +0.105] beats | +0.061 [+0.033, +0.086] beats | +0.053 [+0.030, +0.074] beats | +0.022 [+0.001, +0.042] beats |

### H: success criterion over seed pairings

| Windows | Hours | Design | Against | Pairings meeting the criterion | 24 h MAE skill, range over pairings | 24 h MAE verdicts (97.5%) |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | random | B | A | 0 of 9 | −0.262 to −0.255 | 9 loses |
| validation 2023 (9,762) | random | B | A without turbine | 0 of 9 | −0.167 to −0.161 | 9 loses |
| validation 2023 (9,762) | random | C | A | 0 of 9 | −0.061 to −0.047 | 6 loses |
| validation 2023 (9,762) | random | C | A without turbine | 1 of 9 | +0.019 to +0.032 | 1 beats |
| validation 2023 (9,762) | random | C with turbine | A | 0 of 9 | −0.023 to −0.009 |  |
| validation 2023 (9,762) | random | C with turbine | A without turbine | 9 of 9 | +0.054 to +0.067 | 9 beats |
| validation 2023 (9,762) | fixed | B | A | 0 of 9 | −0.261 to −0.259 | 9 loses |
| validation 2023 (9,762) | fixed | B | A without turbine | 0 of 9 | −0.161 to −0.159 | 9 loses |
| validation 2023 (9,762) | fixed | C | A | 0 of 9 | −0.041 to −0.034 | 9 loses |
| validation 2023 (9,762) | fixed | C | A without turbine | 9 of 9 | +0.041 to +0.048 | 9 beats |
| primary test (253) | random | B | A | 0 of 9 | −0.224 to −0.200 | 9 loses |
| primary test (253) | random | B | A without turbine | 0 of 9 | −0.177 to −0.154 | 9 loses |
| primary test (253) | random | C | A | 0 of 9 | −0.125 to −0.106 | 9 loses |
| primary test (253) | random | C | A without turbine | 0 of 9 | −0.082 to −0.064 | 9 loses |
| primary test (253) | random | C with turbine | A | 0 of 9 | −0.048 to −0.027 | 4 loses |
| primary test (253) | random | C with turbine | A without turbine | 0 of 9 | −0.008 to +0.012 |  |
| primary test (253) | fixed | B | A | 0 of 9 | −0.235 to −0.211 | 9 loses |
| primary test (253) | fixed | B | A without turbine | 0 of 9 | −0.183 to −0.162 | 9 loses |
| primary test (253) | fixed | C | A | 0 of 9 | −0.185 to −0.166 | 9 loses |
| primary test (253) | fixed | C | A without turbine | 0 of 9 | −0.135 to −0.118 | 9 loses |
| Hill of Towie 2025 (194) | random | B | A | 0 of 9 | −0.179 to −0.171 | 9 loses |
| Hill of Towie 2025 (194) | random | B | A without turbine | 0 of 9 | −0.117 to −0.112 | 9 loses |
| Hill of Towie 2025 (194) | random | C | A | 0 of 9 | −0.134 to −0.120 | 9 loses |
| Hill of Towie 2025 (194) | random | C | A without turbine | 0 of 9 | −0.075 to −0.063 | 9 loses |
| Hill of Towie 2025 (194) | random | C with turbine | A | 0 of 9 | −0.052 to −0.043 | 9 loses |
| Hill of Towie 2025 (194) | random | C with turbine | A without turbine | 0 of 9 | +0.002 to +0.010 |  |
| Hill of Towie 2025 (194) | fixed | B | A | 0 of 9 | −0.190 to −0.181 | 9 loses |
| Hill of Towie 2025 (194) | fixed | B | A without turbine | 0 of 9 | −0.122 to −0.113 | 9 loses |
| Hill of Towie 2025 (194) | fixed | C | A | 0 of 9 | −0.216 to −0.202 | 9 loses |
| Hill of Towie 2025 (194) | fixed | C | A without turbine | 0 of 9 | −0.146 to −0.133 | 9 loses |
| dense 2024 (7,633) | random | B | A | 0 of 9 | −0.201 to −0.196 | 9 loses |
| dense 2024 (7,633) | random | B | A without turbine | 0 of 9 | −0.169 to −0.161 | 9 loses |
| dense 2024 (7,633) | random | C | A | 0 of 9 | −0.080 to −0.059 | 9 loses |
| dense 2024 (7,633) | random | C | A without turbine | 0 of 9 | −0.051 to −0.029 | 8 loses |
| dense 2024 (7,633) | random | C with turbine | A | 0 of 9 | −0.025 to −0.016 | 5 loses |
| dense 2024 (7,633) | random | C with turbine | A without turbine | 0 of 9 | +0.003 to +0.014 |  |
| dense 2024 (7,633) | fixed | B | A | 0 of 9 | −0.210 to −0.204 | 9 loses |
| dense 2024 (7,633) | fixed | B | A without turbine | 0 of 9 | −0.170 to −0.165 | 9 loses |
| dense 2024 (7,633) | fixed | C | A | 0 of 9 | −0.100 to −0.084 | 9 loses |
| dense 2024 (7,633) | fixed | C | A without turbine | 0 of 9 | −0.064 to −0.048 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | B | A | 0 of 9 | −0.244 to −0.239 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | B | A without turbine | 0 of 9 | −0.172 to −0.164 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C | A | 0 of 9 | −0.158 to −0.131 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C | A without turbine | 0 of 9 | −0.090 to −0.063 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C with turbine | A | 0 of 9 | −0.076 to −0.053 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C with turbine | A without turbine | 0 of 9 | −0.013 to +0.010 |  |
| dense Hill of Towie 2025 (5,804) | fixed | B | A | 0 of 9 | −0.250 to −0.246 | 9 loses |
| dense Hill of Towie 2025 (5,804) | fixed | B | A without turbine | 0 of 9 | −0.171 to −0.168 | 9 loses |
| dense Hill of Towie 2025 (5,804) | fixed | C | A | 0 of 9 | −0.180 to −0.175 | 9 loses |
| dense Hill of Towie 2025 (5,804) | fixed | C | A without turbine | 0 of 9 | −0.105 to −0.101 | 9 loses |

### H: random hours, B, C and C with turbine against A (24 h MAE skill, 97.5% interval; criterion)

| Windows | Model | against A seed 0 | against A seed 1 | against A seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, random hours | −0.256 [−0.324, −0.176], not met (1, 2, 3) | −0.259 [−0.329, −0.177], not met (1, 2, 3) | −0.257 [−0.326, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, random hours | −0.259 [−0.326, −0.180], not met (1, 2, 3) | −0.262 [−0.331, −0.182], not met (1, 2, 3) | −0.260 [−0.328, −0.181], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, random hours | −0.255 [−0.324, −0.175], not met (1, 2, 3) | −0.259 [−0.328, −0.177], not met (1, 2, 3) | −0.257 [−0.327, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, random hours | −0.053 [−0.084, −0.013], not met (1, 2, 3) | −0.056 [−0.088, −0.014], not met (1, 2, 3) | −0.054 [−0.086, −0.014], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 1, random hours | −0.047 [−0.086, +0.002], not met (1, 2, 3) | −0.050 [−0.090, +0.001], not met (1, 2, 3) | −0.049 [−0.087, +0.001], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 2, random hours | −0.058 [−0.101, −0.002], not met (1, 2, 3) | −0.061 [−0.104, −0.004], not met (1, 2, 3) | −0.059 [−0.102, −0.004], not met (1, 2, 3) |
| validation 2023 (9,762) | C with turbine seed 0, random hours | −0.014 [−0.034, +0.009], not met (1) | −0.017 [−0.037, +0.007], not met (1) | −0.015 [−0.035, +0.008], not met (1) |
| validation 2023 (9,762) | C with turbine seed 1, random hours | −0.020 [−0.048, +0.013], not met (1) | −0.023 [−0.051, +0.011], not met (1) | −0.021 [−0.049, +0.012], not met (1) |
| validation 2023 (9,762) | C with turbine seed 2, random hours | −0.009 [−0.038, +0.017], not met (1) | −0.011 [−0.041, +0.015], not met (1) | −0.010 [−0.039, +0.016], not met (1) |
| primary test (253) | B seed 0, random hours | −0.210 [−0.350, −0.076], not met (1, 2, 3) | −0.215 [−0.358, −0.079], not met (1, 2, 3) | −0.213 [−0.354, −0.078], not met (1, 2, 3) |
| primary test (253) | B seed 1, random hours | −0.200 [−0.330, −0.069], not met (1, 2, 3) | −0.205 [−0.337, −0.072], not met (1, 2, 3) | −0.203 [−0.337, −0.071], not met (1, 2, 3) |
| primary test (253) | B seed 2, random hours | −0.219 [−0.359, −0.087], not met (1, 2, 3) | −0.224 [−0.370, −0.088], not met (1, 2, 3) | −0.222 [−0.364, −0.088], not met (1, 2, 3) |
| primary test (253) | C seed 0, random hours | −0.106 [−0.155, −0.064], not met (1, 2, 3) | −0.110 [−0.160, −0.067], not met (1, 2, 3) | −0.108 [−0.158, −0.064], not met (1, 2, 3) |
| primary test (253) | C seed 1, random hours | −0.109 [−0.160, −0.064], not met (1, 2, 3) | −0.114 [−0.167, −0.068], not met (1, 2, 3) | −0.112 [−0.164, −0.066], not met (1, 2, 3) |
| primary test (253) | C seed 2, random hours | −0.120 [−0.172, −0.073], not met (1, 2, 3) | −0.125 [−0.178, −0.077], not met (1, 2, 3) | −0.123 [−0.176, −0.076], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 0, random hours | −0.027 [−0.074, +0.013], not met (1, 3) | −0.031 [−0.080, +0.010], not met (1, 2, 3) | −0.029 [−0.076, +0.011], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 1, random hours | −0.043 [−0.096, +0.001], not met (1, 2, 3) | −0.047 [−0.103, −0.001], not met (1, 2, 3) | −0.045 [−0.100, +0.000], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 2, random hours | −0.044 [−0.091, −0.006], not met (1, 2, 3) | −0.048 [−0.098, −0.010], not met (1, 2, 3) | −0.046 [−0.094, −0.009], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 0, random hours | −0.176 [−0.258, −0.103], not met (1, 2, 3) | −0.177 [−0.257, −0.105], not met (1, 2, 3) | −0.179 [−0.261, −0.106], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, random hours | −0.175 [−0.259, −0.097], not met (1, 2, 3) | −0.176 [−0.259, −0.099], not met (1, 2, 3) | −0.178 [−0.261, −0.099], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, random hours | −0.171 [−0.254, −0.093], not met (1, 2, 3) | −0.172 [−0.252, −0.095], not met (1, 2, 3) | −0.174 [−0.257, −0.095], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, random hours | −0.120 [−0.156, −0.086], not met (1, 2, 3) | −0.120 [−0.158, −0.085], not met (1, 2, 3) | −0.122 [−0.161, −0.088], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, random hours | −0.131 [−0.173, −0.092], not met (1, 2, 3) | −0.132 [−0.175, −0.092], not met (1, 2, 3) | −0.134 [−0.177, −0.094], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, random hours | −0.128 [−0.174, −0.089], not met (1, 2, 3) | −0.129 [−0.176, −0.088], not met (1, 2, 3) | −0.131 [−0.179, −0.091], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours | −0.043 [−0.083, −0.009], not met (1, 2, 3) | −0.044 [−0.084, −0.010], not met (1, 2, 3) | −0.046 [−0.084, −0.013], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours | −0.050 [−0.094, −0.013], not met (1, 2, 3) | −0.051 [−0.095, −0.012], not met (1, 2, 3) | −0.052 [−0.094, −0.017], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours | −0.043 [−0.078, −0.013], not met (1, 2, 3) | −0.044 [−0.079, −0.014], not met (1, 2, 3) | −0.045 [−0.079, −0.017], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 0, random hours | −0.196 [−0.241, −0.153], not met (1, 2, 3) | −0.198 [−0.244, −0.154], not met (1, 2, 3) | −0.198 [−0.243, −0.154], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, random hours | −0.196 [−0.241, −0.153], not met (1, 2, 3) | −0.199 [−0.244, −0.154], not met (1, 2, 3) | −0.198 [−0.243, −0.154], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, random hours | −0.199 [−0.244, −0.155], not met (1, 2, 3) | −0.201 [−0.246, −0.157], not met (1, 2, 3) | −0.201 [−0.246, −0.157], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, random hours | −0.062 [−0.086, −0.038], not met (1, 2, 3) | −0.064 [−0.087, −0.039], not met (1, 2, 3) | −0.064 [−0.088, −0.039], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, random hours | −0.059 [−0.084, −0.033], not met (1, 2, 3) | −0.061 [−0.086, −0.035], not met (1, 2, 3) | −0.061 [−0.086, −0.035], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, random hours | −0.078 [−0.106, −0.049], not met (1, 2, 3) | −0.080 [−0.108, −0.051], not met (1, 2, 3) | −0.080 [−0.108, −0.051], not met (1, 2, 3) |
| dense 2024 (7,633) | C with turbine seed 0, random hours | −0.020 [−0.043, +0.000], not met (1, 3) | −0.022 [−0.044, −0.002], not met (1, 3) | −0.022 [−0.044, −0.002], not met (1, 3) |
| dense 2024 (7,633) | C with turbine seed 1, random hours | −0.023 [−0.050, −0.000], not met (1, 2, 3) | −0.025 [−0.052, −0.002], not met (1, 2, 3) | −0.024 [−0.051, −0.002], not met (1, 2, 3) |
| dense 2024 (7,633) | C with turbine seed 2, random hours | −0.016 [−0.047, +0.011], not met (1, 3) | −0.018 [−0.049, +0.009], not met (1, 3) | −0.017 [−0.050, +0.009], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours | −0.239 [−0.301, −0.177], not met (1, 2, 3) | −0.240 [−0.301, −0.179], not met (1, 2, 3) | −0.240 [−0.301, −0.180], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours | −0.243 [−0.307, −0.180], not met (1, 2, 3) | −0.244 [−0.309, −0.182], not met (1, 2, 3) | −0.244 [−0.308, −0.183], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours | −0.239 [−0.302, −0.177], not met (1, 2, 3) | −0.241 [−0.303, −0.178], not met (1, 2, 3) | −0.240 [−0.303, −0.179], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours | −0.131 [−0.170, −0.096], not met (1, 2, 3) | −0.133 [−0.172, −0.097], not met (1, 2, 3) | −0.132 [−0.171, −0.097], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours | −0.146 [−0.196, −0.103], not met (1, 2, 3) | −0.147 [−0.198, −0.104], not met (1, 2, 3) | −0.147 [−0.197, −0.104], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours | −0.157 [−0.195, −0.119], not met (1, 2, 3) | −0.158 [−0.196, −0.121], not met (1, 2, 3) | −0.157 [−0.196, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours | −0.053 [−0.082, −0.030], not met (1, 2, 3) | −0.055 [−0.083, −0.030], not met (1, 2, 3) | −0.054 [−0.082, −0.031], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours | −0.063 [−0.088, −0.043], not met (1, 2, 3) | −0.065 [−0.090, −0.044], not met (1, 2, 3) | −0.064 [−0.089, −0.044], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours | −0.075 [−0.116, −0.048], not met (1, 2, 3) | −0.076 [−0.117, −0.049], not met (1, 2, 3) | −0.076 [−0.116, −0.049], not met (1, 2, 3) |

### H: random hours, against A without turbine

| Windows | Model | against A without turbine seed 0 | against A without turbine seed 1 | against A without turbine seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, random hours | −0.161 [−0.214, −0.103], not met (1, 2, 3) | −0.164 [−0.217, −0.106], not met (1, 2, 3) | −0.163 [−0.215, −0.106], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, random hours | −0.164 [−0.216, −0.105], not met (1, 2, 3) | −0.167 [−0.219, −0.109], not met (1, 2, 3) | −0.166 [−0.218, −0.109], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, random hours | −0.161 [−0.212, −0.102], not met (1, 2, 3) | −0.164 [−0.216, −0.105], not met (1, 2, 3) | −0.163 [−0.215, −0.106], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, random hours | +0.027 [+0.001, +0.051], meets | +0.024 [−0.002, +0.049], not met (1) | +0.025 [−0.001, +0.049], not met (1) |
| validation 2023 (9,762) | C seed 1, random hours | +0.032 [−0.001, +0.066], not met (1) | +0.029 [−0.005, +0.063], not met (1) | +0.030 [−0.003, +0.063], not met (1) |
| validation 2023 (9,762) | C seed 2, random hours | +0.022 [−0.014, +0.059], not met (1) | +0.019 [−0.017, +0.057], not met (1) | +0.020 [−0.016, +0.056], not met (1) |
| validation 2023 (9,762) | C with turbine seed 0, random hours | +0.063 [+0.042, +0.081], meets | +0.060 [+0.040, +0.079], meets | +0.061 [+0.041, +0.079], meets |
| validation 2023 (9,762) | C with turbine seed 1, random hours | +0.057 [+0.030, +0.082], meets | +0.054 [+0.026, +0.079], meets | +0.055 [+0.027, +0.079], meets |
| validation 2023 (9,762) | C with turbine seed 2, random hours | +0.067 [+0.041, +0.089], meets | +0.065 [+0.038, +0.087], meets | +0.066 [+0.039, +0.087], meets |
| primary test (253) | B seed 0, random hours | −0.165 [−0.297, −0.045], not met (1, 2, 3) | −0.168 [−0.299, −0.050], not met (1, 2, 3) | −0.164 [−0.294, −0.045], not met (1, 2, 3) |
| primary test (253) | B seed 1, random hours | −0.155 [−0.287, −0.040], not met (1, 2, 3) | −0.159 [−0.291, −0.044], not met (1, 2, 3) | −0.154 [−0.285, −0.040], not met (1, 2, 3) |
| primary test (253) | B seed 2, random hours | −0.174 [−0.306, −0.055], not met (1, 2, 3) | −0.177 [−0.307, −0.059], not met (1, 2, 3) | −0.173 [−0.300, −0.054], not met (1, 2, 3) |
| primary test (253) | C seed 0, random hours | −0.065 [−0.120, −0.017], not met (1, 2, 3) | −0.068 [−0.123, −0.020], not met (1, 2, 3) | −0.064 [−0.120, −0.015], not met (1, 2, 3) |
| primary test (253) | C seed 1, random hours | −0.068 [−0.129, −0.012], not met (1, 2, 3) | −0.072 [−0.133, −0.015], not met (1, 2, 3) | −0.067 [−0.129, −0.012], not met (1, 2, 3) |
| primary test (253) | C seed 2, random hours | −0.078 [−0.144, −0.018], not met (1, 2, 3) | −0.082 [−0.149, −0.021], not met (1, 2, 3) | −0.078 [−0.143, −0.017], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 0, random hours | +0.011 [−0.037, +0.055], not met (1, 3) | +0.008 [−0.042, +0.051], not met (1, 3) | +0.012 [−0.037, +0.055], not met (1, 3) |
| primary test (253) | C with turbine seed 1, random hours | −0.004 [−0.058, +0.044], not met (1, 2, 3) | −0.007 [−0.061, +0.041], not met (1, 2, 3) | −0.003 [−0.057, +0.045], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 2, random hours | −0.005 [−0.061, +0.046], not met (1, 3) | −0.008 [−0.063, +0.043], not met (1, 3) | −0.004 [−0.058, +0.046], not met (1, 3) |
| Hill of Towie 2025 (194) | B seed 0, random hours | −0.117 [−0.182, −0.046], not met (1, 2, 3) | −0.117 [−0.181, −0.049], not met (1, 2, 3) | −0.117 [−0.180, −0.048], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, random hours | −0.116 [−0.184, −0.044], not met (1, 2, 3) | −0.117 [−0.183, −0.046], not met (1, 2, 3) | −0.116 [−0.182, −0.043], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, random hours | −0.112 [−0.179, −0.040], not met (1, 2, 3) | −0.113 [−0.179, −0.043], not met (1, 2, 3) | −0.112 [−0.177, −0.041], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, random hours | −0.063 [−0.105, −0.023], not met (1, 2, 3) | −0.064 [−0.106, −0.024], not met (1, 2, 3) | −0.063 [−0.106, −0.024], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, random hours | −0.074 [−0.121, −0.033], not met (1, 2, 3) | −0.075 [−0.120, −0.035], not met (1, 2, 3) | −0.074 [−0.120, −0.034], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, random hours | −0.071 [−0.123, −0.030], not met (1, 2, 3) | −0.072 [−0.122, −0.030], not met (1, 2, 3) | −0.071 [−0.121, −0.031], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours | +0.009 [−0.022, +0.038], not met (1, 3) | +0.009 [−0.023, +0.037], not met (1, 3) | +0.010 [−0.023, +0.038], not met (1, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours | +0.003 [−0.036, +0.036], not met (1, 3) | +0.002 [−0.036, +0.035], not met (1, 3) | +0.003 [−0.036, +0.036], not met (1, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours | +0.010 [−0.025, +0.041], not met (1, 3) | +0.009 [−0.025, +0.039], not met (1, 3) | +0.010 [−0.024, +0.041], not met (1, 3) |
| dense 2024 (7,633) | B seed 0, random hours | −0.161 [−0.196, −0.126], not met (1, 2, 3) | −0.166 [−0.202, −0.131], not met (1, 2, 3) | −0.162 [−0.198, −0.127], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, random hours | −0.162 [−0.197, −0.126], not met (1, 2, 3) | −0.167 [−0.203, −0.131], not met (1, 2, 3) | −0.163 [−0.198, −0.127], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, random hours | −0.164 [−0.200, −0.127], not met (1, 2, 3) | −0.169 [−0.205, −0.133], not met (1, 2, 3) | −0.165 [−0.201, −0.129], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, random hours | −0.031 [−0.061, −0.001], not met (1, 2, 3) | −0.036 [−0.066, −0.006], not met (1, 2, 3) | −0.032 [−0.062, −0.002], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, random hours | −0.029 [−0.055, +0.000], not met (1, 2, 3) | −0.033 [−0.059, −0.004], not met (1, 2, 3) | −0.029 [−0.055, −0.001], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, random hours | −0.047 [−0.080, −0.012], not met (1, 2, 3) | −0.051 [−0.084, −0.017], not met (1, 2, 3) | −0.048 [−0.081, −0.013], not met (1, 2, 3) |
| dense 2024 (7,633) | C with turbine seed 0, random hours | +0.010 [−0.018, +0.036], not met (1, 3) | +0.006 [−0.021, +0.032], not met (1, 3) | +0.009 [−0.018, +0.035], not met (1, 3) |
| dense 2024 (7,633) | C with turbine seed 1, random hours | +0.007 [−0.021, +0.034], not met (1, 3) | +0.003 [−0.026, +0.030], not met (1, 3) | +0.006 [−0.023, +0.034], not met (1, 3) |
| dense 2024 (7,633) | C with turbine seed 2, random hours | +0.014 [−0.018, +0.042], not met (1, 3) | +0.010 [−0.022, +0.037], not met (1, 3) | +0.013 [−0.019, +0.041], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours | −0.164 [−0.211, −0.117], not met (1, 2, 3) | −0.168 [−0.215, −0.120], not met (1, 2, 3) | −0.165 [−0.211, −0.118], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours | −0.168 [−0.216, −0.119], not met (1, 2, 3) | −0.172 [−0.221, −0.122], not met (1, 2, 3) | −0.169 [−0.217, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours | −0.164 [−0.212, −0.116], not met (1, 2, 3) | −0.168 [−0.216, −0.119], not met (1, 2, 3) | −0.165 [−0.212, −0.117], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours | −0.063 [−0.104, −0.029], not met (1, 2, 3) | −0.066 [−0.108, −0.032], not met (1, 2, 3) | −0.064 [−0.105, −0.030], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours | −0.077 [−0.119, −0.040], not met (1, 2, 3) | −0.080 [−0.123, −0.045], not met (1, 2, 3) | −0.077 [−0.120, −0.042], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours | −0.087 [−0.132, −0.045], not met (1, 2, 3) | −0.090 [−0.137, −0.048], not met (1, 2, 3) | −0.087 [−0.133, −0.046], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours | +0.010 [−0.018, +0.036], not met (1, 3) | +0.007 [−0.021, +0.033], not met (1, 3) | +0.010 [−0.018, +0.036], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours | +0.001 [−0.024, +0.023], not met (1, 3) | −0.003 [−0.027, +0.020], not met (1, 3) | +0.000 [−0.024, +0.022], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours | −0.010 [−0.047, +0.017], not met (1, 3) | −0.013 [−0.050, +0.015], not met (1, 3) | −0.011 [−0.047, +0.017], not met (1, 3) |

### H: fixed hours, B and C against A

| Windows | Model | against A seed 0 | against A seed 1 | against A seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, fixed hours | −0.261 [−0.329, −0.180], not met (1, 2, 3) | −0.260 [−0.328, −0.179], not met (1, 2, 3) | −0.259 [−0.328, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, fixed hours | −0.261 [−0.328, −0.181], not met (1, 2, 3) | −0.261 [−0.328, −0.181], not met (1, 2, 3) | −0.259 [−0.327, −0.178], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, fixed hours | −0.260 [−0.329, −0.180], not met (1, 2, 3) | −0.260 [−0.328, −0.179], not met (1, 2, 3) | −0.259 [−0.328, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, fixed hours | −0.041 [−0.064, −0.018], not met (1, 2, 3) | −0.041 [−0.063, −0.017], not met (1, 2, 3) | −0.040 [−0.063, −0.015], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 1, fixed hours | −0.040 [−0.065, −0.014], not met (1, 2, 3) | −0.039 [−0.064, −0.014], not met (1, 2, 3) | −0.038 [−0.064, −0.012], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 2, fixed hours | −0.035 [−0.059, −0.009], not met (1, 2, 3) | −0.035 [−0.059, −0.008], not met (1, 2, 3) | −0.034 [−0.058, −0.007], not met (1, 2, 3) |
| primary test (253) | B seed 0, fixed hours | −0.229 [−0.375, −0.095], not met (1, 2, 3) | −0.226 [−0.373, −0.092], not met (1, 2, 3) | −0.226 [−0.372, −0.091], not met (1, 2, 3) |
| primary test (253) | B seed 1, fixed hours | −0.214 [−0.351, −0.079], not met (1, 2, 3) | −0.211 [−0.348, −0.079], not met (1, 2, 3) | −0.211 [−0.349, −0.076], not met (1, 2, 3) |
| primary test (253) | B seed 2, fixed hours | −0.235 [−0.383, −0.099], not met (1, 2, 3) | −0.232 [−0.380, −0.095], not met (1, 2, 3) | −0.233 [−0.378, −0.096], not met (1, 2, 3) |
| primary test (253) | C seed 0, fixed hours | −0.169 [−0.231, −0.116], not met (1, 2, 3) | −0.166 [−0.230, −0.112], not met (1, 2, 3) | −0.166 [−0.231, −0.112], not met (1, 2, 3) |
| primary test (253) | C seed 1, fixed hours | −0.185 [−0.256, −0.128], not met (1, 2, 3) | −0.183 [−0.252, −0.126], not met (1, 2, 3) | −0.183 [−0.254, −0.126], not met (1, 2, 3) |
| primary test (253) | C seed 2, fixed hours | −0.169 [−0.229, −0.119], not met (1, 2, 3) | −0.166 [−0.224, −0.116], not met (1, 2, 3) | −0.166 [−0.228, −0.117], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 0, fixed hours | −0.183 [−0.267, −0.107], not met (1, 2, 3) | −0.183 [−0.267, −0.107], not met (1, 2, 3) | −0.182 [−0.266, −0.107], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, fixed hours | −0.182 [−0.266, −0.104], not met (1, 2, 3) | −0.182 [−0.266, −0.104], not met (1, 2, 3) | −0.181 [−0.264, −0.103], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, fixed hours | −0.189 [−0.276, −0.111], not met (1, 2, 3) | −0.190 [−0.278, −0.112], not met (1, 2, 3) | −0.189 [−0.275, −0.111], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, fixed hours | −0.210 [−0.279, −0.145], not met (1, 2, 3) | −0.210 [−0.282, −0.145], not met (1, 2, 3) | −0.209 [−0.279, −0.145], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, fixed hours | −0.215 [−0.289, −0.151], not met (1, 2, 3) | −0.216 [−0.291, −0.151], not met (1, 2, 3) | −0.215 [−0.288, −0.151], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, fixed hours | −0.202 [−0.272, −0.145], not met (1, 2, 3) | −0.203 [−0.275, −0.145], not met (1, 2, 3) | −0.202 [−0.271, −0.144], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 0, fixed hours | −0.208 [−0.252, −0.165], not met (1, 2, 3) | −0.207 [−0.253, −0.164], not met (1, 2, 3) | −0.206 [−0.252, −0.162], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, fixed hours | −0.206 [−0.251, −0.163], not met (1, 2, 3) | −0.206 [−0.251, −0.162], not met (1, 2, 3) | −0.204 [−0.250, −0.159], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, fixed hours | −0.210 [−0.254, −0.166], not met (1, 2, 3) | −0.210 [−0.255, −0.165], not met (1, 2, 3) | −0.208 [−0.254, −0.163], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, fixed hours | −0.098 [−0.122, −0.075], not met (1, 2, 3) | −0.098 [−0.121, −0.075], not met (1, 2, 3) | −0.097 [−0.121, −0.073], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, fixed hours | −0.100 [−0.136, −0.073], not met (1, 2, 3) | −0.099 [−0.136, −0.073], not met (1, 2, 3) | −0.098 [−0.135, −0.071], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, fixed hours | −0.085 [−0.109, −0.061], not met (1, 2, 3) | −0.085 [−0.108, −0.061], not met (1, 2, 3) | −0.084 [−0.107, −0.060], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, fixed hours | −0.250 [−0.312, −0.191], not met (1, 2, 3) | −0.249 [−0.311, −0.188], not met (1, 2, 3) | −0.249 [−0.311, −0.189], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, fixed hours | −0.248 [−0.311, −0.189], not met (1, 2, 3) | −0.247 [−0.310, −0.186], not met (1, 2, 3) | −0.246 [−0.309, −0.186], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, fixed hours | −0.249 [−0.310, −0.189], not met (1, 2, 3) | −0.247 [−0.309, −0.187], not met (1, 2, 3) | −0.247 [−0.308, −0.187], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, fixed hours | −0.180 [−0.227, −0.147], not met (1, 2, 3) | −0.178 [−0.226, −0.145], not met (1, 2, 3) | −0.178 [−0.226, −0.144], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, fixed hours | −0.177 [−0.221, −0.142], not met (1, 2, 3) | −0.175 [−0.220, −0.139], not met (1, 2, 3) | −0.175 [−0.219, −0.140], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, fixed hours | −0.178 [−0.227, −0.142], not met (1, 2, 3) | −0.176 [−0.225, −0.140], not met (1, 2, 3) | −0.176 [−0.225, −0.140], not met (1, 2, 3) |

### H: fixed hours, against A without turbine

| Windows | Model | against A without turbine seed 0 | against A without turbine seed 1 | against A without turbine seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, fixed hours | −0.161 [−0.212, −0.105], not met (1, 2, 3) | −0.159 [−0.210, −0.102], not met (1, 2, 3) | −0.160 [−0.212, −0.101], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, fixed hours | −0.161 [−0.212, −0.105], not met (1, 2, 3) | −0.159 [−0.210, −0.101], not met (1, 2, 3) | −0.160 [−0.212, −0.101], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, fixed hours | −0.161 [−0.211, −0.105], not met (1, 2, 3) | −0.159 [−0.210, −0.101], not met (1, 2, 3) | −0.159 [−0.211, −0.101], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, fixed hours | +0.041 [+0.020, +0.061], meets | +0.043 [+0.021, +0.063], meets | +0.042 [+0.020, +0.063], meets |
| validation 2023 (9,762) | C seed 1, fixed hours | +0.043 [+0.019, +0.065], meets | +0.044 [+0.020, +0.068], meets | +0.044 [+0.019, +0.067], meets |
| validation 2023 (9,762) | C seed 2, fixed hours | +0.047 [+0.021, +0.068], meets | +0.048 [+0.023, +0.070], meets | +0.048 [+0.022, +0.070], meets |
| primary test (253) | B seed 0, fixed hours | −0.177 [−0.311, −0.057], not met (1, 2, 3) | −0.177 [−0.309, −0.057], not met (1, 2, 3) | −0.176 [−0.309, −0.059], not met (1, 2, 3) |
| primary test (253) | B seed 1, fixed hours | −0.163 [−0.292, −0.044], not met (1, 2, 3) | −0.162 [−0.290, −0.045], not met (1, 2, 3) | −0.162 [−0.291, −0.044], not met (1, 2, 3) |
| primary test (253) | B seed 2, fixed hours | −0.183 [−0.319, −0.061], not met (1, 2, 3) | −0.183 [−0.320, −0.061], not met (1, 2, 3) | −0.183 [−0.316, −0.061], not met (1, 2, 3) |
| primary test (253) | C seed 0, fixed hours | −0.119 [−0.188, −0.060], not met (1, 2, 3) | −0.119 [−0.188, −0.059], not met (1, 2, 3) | −0.119 [−0.188, −0.058], not met (1, 2, 3) |
| primary test (253) | C seed 1, fixed hours | −0.135 [−0.204, −0.071], not met (1, 2, 3) | −0.135 [−0.202, −0.071], not met (1, 2, 3) | −0.135 [−0.203, −0.071], not met (1, 2, 3) |
| primary test (253) | C seed 2, fixed hours | −0.119 [−0.182, −0.059], not met (1, 2, 3) | −0.119 [−0.184, −0.059], not met (1, 2, 3) | −0.118 [−0.184, −0.060], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 0, fixed hours | −0.115 [−0.183, −0.041], not met (1, 2, 3) | −0.116 [−0.184, −0.043], not met (1, 2, 3) | −0.115 [−0.182, −0.044], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, fixed hours | −0.113 [−0.183, −0.043], not met (1, 2, 3) | −0.115 [−0.183, −0.043], not met (1, 2, 3) | −0.114 [−0.183, −0.044], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, fixed hours | −0.121 [−0.189, −0.049], not met (1, 2, 3) | −0.122 [−0.190, −0.049], not met (1, 2, 3) | −0.122 [−0.188, −0.050], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, fixed hours | −0.140 [−0.202, −0.082], not met (1, 2, 3) | −0.141 [−0.203, −0.084], not met (1, 2, 3) | −0.141 [−0.201, −0.084], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, fixed hours | −0.145 [−0.211, −0.091], not met (1, 2, 3) | −0.146 [−0.213, −0.092], not met (1, 2, 3) | −0.146 [−0.211, −0.093], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, fixed hours | −0.133 [−0.196, −0.079], not met (1, 2, 3) | −0.134 [−0.198, −0.081], not met (1, 2, 3) | −0.134 [−0.195, −0.080], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 0, fixed hours | −0.168 [−0.203, −0.132], not met (1, 2, 3) | −0.166 [−0.201, −0.131], not met (1, 2, 3) | −0.166 [−0.201, −0.131], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, fixed hours | −0.166 [−0.202, −0.130], not met (1, 2, 3) | −0.165 [−0.201, −0.128], not met (1, 2, 3) | −0.165 [−0.201, −0.128], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, fixed hours | −0.170 [−0.207, −0.134], not met (1, 2, 3) | −0.169 [−0.205, −0.132], not met (1, 2, 3) | −0.169 [−0.205, −0.132], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, fixed hours | −0.062 [−0.093, −0.030], not met (1, 2, 3) | −0.061 [−0.091, −0.029], not met (1, 2, 3) | −0.061 [−0.092, −0.029], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, fixed hours | −0.064 [−0.104, −0.028], not met (1, 2, 3) | −0.062 [−0.102, −0.027], not met (1, 2, 3) | −0.062 [−0.102, −0.027], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, fixed hours | −0.049 [−0.078, −0.018], not met (1, 2, 3) | −0.048 [−0.076, −0.016], not met (1, 2, 3) | −0.048 [−0.076, −0.017], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, fixed hours | −0.171 [−0.220, −0.123], not met (1, 2, 3) | −0.170 [−0.220, −0.121], not met (1, 2, 3) | −0.171 [−0.222, −0.123], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, fixed hours | −0.169 [−0.218, −0.120], not met (1, 2, 3) | −0.168 [−0.218, −0.119], not met (1, 2, 3) | −0.169 [−0.219, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, fixed hours | −0.170 [−0.218, −0.120], not met (1, 2, 3) | −0.169 [−0.218, −0.119], not met (1, 2, 3) | −0.170 [−0.218, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, fixed hours | −0.105 [−0.154, −0.067], not met (1, 2, 3) | −0.104 [−0.152, −0.066], not met (1, 2, 3) | −0.105 [−0.154, −0.067], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, fixed hours | −0.102 [−0.142, −0.071], not met (1, 2, 3) | −0.101 [−0.141, −0.070], not met (1, 2, 3) | −0.102 [−0.142, −0.071], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, fixed hours | −0.103 [−0.149, −0.066], not met (1, 2, 3) | −0.102 [−0.148, −0.065], not met (1, 2, 3) | −0.103 [−0.150, −0.066], not met (1, 2, 3) |

### H: each seed against seed 0

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| primary test (253) | A seed 1, random hours vs A seed 0, random hours | MAE | +0.004 [−0.001, +0.010] tie | +0.004 [+0.001, +0.008] beats | +0.003 [−0.001, +0.006] tie | +0.001 [−0.000, +0.002] tie |
| primary test (253) | A seed 2, random hours vs A seed 0, random hours | MAE | +0.002 [−0.002, +0.007] tie | +0.003 [+0.000, +0.006] beats | +0.002 [−0.001, +0.004] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | A without turbine seed 1, random hours vs A without turbine seed 0, random hours | MAE | +0.003 [−0.001, +0.007] tie | +0.002 [−0.000, +0.005] tie | +0.003 [+0.000, +0.005] beats | +0.001 [+0.000, +0.002] beats |
| primary test (253) | A without turbine seed 2, random hours vs A without turbine seed 0, random hours | MAE | −0.001 [−0.005, +0.003] tie | +0.003 [+0.000, +0.005] beats | +0.003 [+0.001, +0.005] beats | +0.001 [−0.000, +0.002] tie |
| primary test (253) | B seed 1, random hours vs B seed 0, random hours | MAE | +0.008 [−0.012, +0.037] tie | +0.016 [+0.001, +0.035] beats | +0.013 [+0.003, +0.025] beats | +0.002 [−0.003, +0.008] tie |
| primary test (253) | B seed 2, random hours vs B seed 0, random hours | MAE | −0.008 [−0.024, +0.007] tie | −0.004 [−0.015, +0.006] tie | −0.004 [−0.014, +0.006] tie | +0.001 [−0.005, +0.007] tie |
| primary test (253) | C seed 1, random hours vs C seed 0, random hours | MAE | −0.003 [−0.024, +0.019] tie | −0.003 [−0.016, +0.010] tie | +0.001 [−0.009, +0.012] tie | −0.002 [−0.009, +0.007] tie |
| primary test (253) | C seed 2, random hours vs C seed 0, random hours | MAE | −0.013 [−0.036, +0.011] tie | −0.013 [−0.030, +0.003] tie | −0.008 [−0.023, +0.008] tie | −0.010 [−0.020, −0.000] loses |
| primary test (253) | C with turbine seed 1, random hours vs C with turbine seed 0, random hours | MAE | −0.015 [−0.040, +0.010] tie | −0.009 [−0.028, +0.010] tie | −0.011 [−0.028, +0.005] tie | −0.010 [−0.018, −0.002] loses |
| primary test (253) | C with turbine seed 2, random hours vs C with turbine seed 0, random hours | MAE | −0.016 [−0.049, +0.011] tie | −0.012 [−0.036, +0.009] tie | −0.011 [−0.032, +0.008] tie | −0.002 [−0.013, +0.011] tie |
| primary test (253) | A seed 1, fixed hours vs A seed 0, fixed hours | MAE | −0.002 [−0.008, +0.002] tie | −0.000 [−0.003, +0.002] tie | +0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | A seed 2, fixed hours vs A seed 0, fixed hours | MAE | −0.002 [−0.008, +0.004] tie | −0.004 [−0.008, +0.001] tie | −0.002 [−0.005, +0.002] tie | −0.001 [−0.002, +0.001] tie |
| primary test (253) | A without turbine seed 1, fixed hours vs A without turbine seed 0, fixed hours | MAE | −0.000 [−0.005, +0.004] tie | −0.001 [−0.003, +0.002] tie | −0.001 [−0.003, +0.000] tie | −0.001 [−0.002, −0.000] loses |
| primary test (253) | A without turbine seed 2, fixed hours vs A without turbine seed 0, fixed hours | MAE | −0.001 [−0.005, +0.004] tie | −0.000 [−0.003, +0.002] tie | −0.001 [−0.003, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| primary test (253) | B seed 1, fixed hours vs B seed 0, fixed hours | MAE | +0.012 [−0.006, +0.032] tie | +0.009 [−0.003, +0.021] tie | +0.010 [+0.001, +0.019] beats | +0.004 [−0.001, +0.010] tie |
| primary test (253) | B seed 2, fixed hours vs B seed 0, fixed hours | MAE | −0.005 [−0.024, +0.013] tie | −0.007 [−0.023, +0.009] tie | −0.003 [−0.018, +0.013] tie | +0.000 [−0.008, +0.009] tie |
| primary test (253) | C seed 1, fixed hours vs C seed 0, fixed hours | MAE | −0.014 [−0.050, +0.015] tie | −0.009 [−0.042, +0.016] tie | −0.012 [−0.040, +0.009] tie | −0.014 [−0.028, −0.003] loses |
| primary test (253) | C seed 2, fixed hours vs C seed 0, fixed hours | MAE | +0.000 [−0.029, +0.024] tie | +0.004 [−0.013, +0.018] tie | +0.004 [−0.011, +0.018] tie | −0.002 [−0.011, +0.007] tie |
| Hill of Towie 2025 (194) | A seed 1, random hours vs A seed 0, random hours | MAE | +0.001 [−0.003, +0.004] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.002, +0.003] tie | +0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 2, random hours vs A seed 0, random hours | MAE | +0.002 [−0.002, +0.006] tie | +0.001 [−0.001, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, random hours vs A without turbine seed 0, random hours | MAE | +0.001 [−0.002, +0.004] tie | +0.001 [−0.001, +0.003] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, random hours vs A without turbine seed 0, random hours | MAE | −0.000 [−0.003, +0.004] tie | +0.001 [−0.001, +0.003] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.001] tie |
| Hill of Towie 2025 (194) | B seed 1, random hours vs B seed 0, random hours | MAE | +0.000 [−0.012, +0.012] tie | +0.007 [−0.004, +0.018] tie | +0.003 [−0.007, +0.012] tie | +0.001 [−0.005, +0.007] tie |
| Hill of Towie 2025 (194) | B seed 2, random hours vs B seed 0, random hours | MAE | +0.004 [−0.006, +0.016] tie | +0.004 [−0.005, +0.014] tie | +0.001 [−0.006, +0.008] tie | −0.000 [−0.005, +0.005] tie |
| Hill of Towie 2025 (194) | C seed 1, random hours vs C seed 0, random hours | MAE | −0.011 [−0.032, +0.006] tie | +0.007 [−0.012, +0.025] tie | +0.006 [−0.012, +0.022] tie | +0.010 [−0.001, +0.022] tie |
| Hill of Towie 2025 (194) | C seed 2, random hours vs C seed 0, random hours | MAE | −0.008 [−0.041, +0.028] tie | −0.001 [−0.028, +0.025] tie | −0.008 [−0.034, +0.018] tie | −0.005 [−0.019, +0.009] tie |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C with turbine seed 0, random hours | MAE | −0.006 [−0.032, +0.017] tie | −0.003 [−0.019, +0.014] tie | −0.006 [−0.018, +0.005] tie | −0.005 [−0.013, +0.001] tie |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C with turbine seed 0, random hours | MAE | +0.000 [−0.022, +0.021] tie | −0.004 [−0.019, +0.009] tie | −0.002 [−0.014, +0.008] tie | −0.001 [−0.009, +0.006] tie |
| Hill of Towie 2025 (194) | A seed 1, fixed hours vs A seed 0, fixed hours | MAE | +0.000 [−0.004, +0.005] tie | +0.001 [−0.002, +0.004] tie | +0.001 [−0.001, +0.002] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A seed 2, fixed hours vs A seed 0, fixed hours | MAE | −0.000 [−0.004, +0.004] tie | −0.000 [−0.003, +0.003] tie | −0.000 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, fixed hours vs A without turbine seed 0, fixed hours | MAE | +0.001 [−0.002, +0.004] tie | −0.000 [−0.002, +0.002] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.003] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, fixed hours vs A without turbine seed 0, fixed hours | MAE | +0.001 [−0.003, +0.005] tie | +0.000 [−0.003, +0.003] tie | −0.000 [−0.002, +0.002] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | B seed 1, fixed hours vs B seed 0, fixed hours | MAE | +0.001 [−0.010, +0.011] tie | +0.008 [−0.002, +0.017] tie | +0.003 [−0.006, +0.012] tie | +0.004 [−0.002, +0.010] tie |
| Hill of Towie 2025 (194) | B seed 2, fixed hours vs B seed 0, fixed hours | MAE | −0.006 [−0.017, +0.006] tie | +0.005 [−0.007, +0.017] tie | −0.001 [−0.010, +0.009] tie | +0.002 [−0.003, +0.007] tie |
| Hill of Towie 2025 (194) | C seed 1, fixed hours vs C seed 0, fixed hours | MAE | −0.005 [−0.019, +0.011] tie | −0.006 [−0.019, +0.007] tie | +0.001 [−0.013, +0.018] tie | +0.002 [−0.008, +0.015] tie |
| Hill of Towie 2025 (194) | C seed 2, fixed hours vs C seed 0, fixed hours | MAE | +0.006 [−0.013, +0.026] tie | +0.003 [−0.010, +0.017] tie | +0.005 [−0.007, +0.018] tie | +0.002 [−0.006, +0.012] tie |

### H: frozen designs on the same windows

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | frozen B vs frozen A | MAE | −0.259 [−0.327, −0.178] loses | −0.294 [−0.361, −0.220] loses | −0.314 [−0.385, −0.237] loses | −0.354 [−0.430, −0.279] loses |
| validation 2023 (9,762) | frozen B vs frozen A | probabilistic score | −0.267 [−0.329, −0.196] loses | −0.301 [−0.363, −0.234] loses | −0.319 [−0.386, −0.249] loses | −0.358 [−0.432, −0.286] loses |
| validation 2023 (9,762) | frozen C vs frozen A | MAE | −0.038 [−0.059, −0.015] loses | −0.035 [−0.053, −0.017] loses | −0.034 [−0.052, −0.015] loses | −0.032 [−0.050, −0.014] loses |
| validation 2023 (9,762) | frozen C vs frozen A | probabilistic score | −0.036 [−0.054, −0.018] loses | −0.034 [−0.049, −0.018] loses | −0.032 [−0.047, −0.016] loses | −0.030 [−0.045, −0.014] loses |
| validation 2023 (9,762) | frozen A vs weather → fitted curve | MAE | +0.188 [+0.157, +0.213] beats | +0.184 [+0.160, +0.206] beats | +0.182 [+0.158, +0.204] beats | +0.177 [+0.155, +0.198] beats |
| validation 2023 (9,762) | frozen A vs weather → fitted curve | probabilistic score | +0.383 [+0.365, +0.399] beats | +0.380 [+0.366, +0.394] beats | +0.378 [+0.363, +0.392] beats | +0.374 [+0.359, +0.388] beats |
| primary test (253) | frozen B vs frozen A | MAE | −0.202 [−0.342, −0.066] loses | −0.206 [−0.292, −0.122] loses | −0.190 [−0.256, −0.126] loses | −0.050 [−0.082, −0.019] loses |
| primary test (253) | frozen B vs frozen A | probabilistic score | −0.218 [−0.358, −0.074] loses | −0.225 [−0.307, −0.141] loses | −0.207 [−0.269, −0.141] loses | −0.069 [−0.100, −0.040] loses |
| primary test (253) | frozen C vs frozen A | MAE | −0.163 [−0.226, −0.112] loses | −0.118 [−0.153, −0.088] loses | −0.096 [−0.125, −0.070] loses | −0.044 [−0.060, −0.027] loses |
| primary test (253) | frozen C vs frozen A | probabilistic score | −0.166 [−0.227, −0.114] loses | −0.129 [−0.165, −0.095] loses | −0.112 [−0.142, −0.085] loses | −0.075 [−0.092, −0.058] loses |
| primary test (253) | frozen A vs weather → fitted curve | MAE | +0.178 [+0.122, +0.235] beats | +0.134 [+0.095, +0.176] beats | +0.117 [+0.087, +0.149] beats | +0.027 [+0.012, +0.042] beats |
| primary test (253) | frozen A vs weather → fitted curve | probabilistic score | +0.376 [+0.339, +0.415] beats | +0.345 [+0.318, +0.373] beats | +0.329 [+0.308, +0.348] beats | +0.240 [+0.227, +0.252] beats |
| Hill of Towie 2025 (194) | frozen B vs frozen A | MAE | −0.189 [−0.272, −0.114] loses | −0.211 [−0.270, −0.161] loses | −0.179 [−0.224, −0.136] loses | −0.069 [−0.096, −0.042] loses |
| Hill of Towie 2025 (194) | frozen B vs frozen A | probabilistic score | −0.212 [−0.297, −0.130] loses | −0.244 [−0.298, −0.195] loses | −0.211 [−0.250, −0.173] loses | −0.103 [−0.134, −0.071] loses |
| Hill of Towie 2025 (194) | frozen C vs frozen A | MAE | −0.208 [−0.279, −0.141] loses | −0.225 [−0.269, −0.185] loses | −0.201 [−0.234, −0.172] loses | −0.108 [−0.127, −0.090] loses |
| Hill of Towie 2025 (194) | frozen C vs frozen A | probabilistic score | −0.222 [−0.289, −0.156] loses | −0.245 [−0.289, −0.208] loses | −0.225 [−0.254, −0.196] loses | −0.142 [−0.159, −0.125] loses |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | MAE | +0.143 [+0.101, +0.192] beats | +0.144 [+0.112, +0.180] beats | +0.131 [+0.101, +0.161] beats | +0.055 [+0.038, +0.074] beats |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.384] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.321, +0.362] beats | +0.265 [+0.252, +0.281] beats |
| dense 2024 (7,633) | frozen B vs frozen A | MAE | −0.202 [−0.247, −0.158] loses | −0.191 [−0.228, −0.155] loses | −0.161 [−0.197, −0.129] loses | −0.053 [−0.075, −0.030] loses |
| dense 2024 (7,633) | frozen B vs frozen A | probabilistic score | −0.223 [−0.266, −0.184] loses | −0.210 [−0.244, −0.177] loses | −0.178 [−0.209, −0.150] loses | −0.071 [−0.090, −0.053] loses |
| dense 2024 (7,633) | frozen C vs frozen A | MAE | −0.095 [−0.119, −0.072] loses | −0.081 [−0.099, −0.064] loses | −0.068 [−0.082, −0.053] loses | −0.033 [−0.042, −0.022] loses |
| dense 2024 (7,633) | frozen C vs frozen A | probabilistic score | −0.103 [−0.126, −0.081] loses | −0.093 [−0.110, −0.076] loses | −0.085 [−0.100, −0.070] loses | −0.063 [−0.072, −0.052] loses |
| dense 2024 (7,633) | frozen A vs weather → fitted curve | MAE | +0.141 [+0.116, +0.164] beats | +0.121 [+0.100, +0.140] beats | +0.101 [+0.083, +0.119] beats | +0.030 [+0.017, +0.042] beats |
| dense 2024 (7,633) | frozen A vs weather → fitted curve | probabilistic score | +0.353 [+0.338, +0.369] beats | +0.336 [+0.323, +0.350] beats | +0.318 [+0.305, +0.330] beats | +0.242 [+0.233, +0.251] beats |
| dense Hill of Towie 2025 (5,804) | frozen B vs frozen A | MAE | −0.247 [−0.308, −0.188] loses | −0.230 [−0.280, −0.184] loses | −0.197 [−0.239, −0.157] loses | −0.077 [−0.109, −0.042] loses |
| dense Hill of Towie 2025 (5,804) | frozen B vs frozen A | probabilistic score | −0.271 [−0.332, −0.210] loses | −0.254 [−0.300, −0.213] loses | −0.223 [−0.260, −0.190] loses | −0.104 [−0.140, −0.068] loses |
| dense Hill of Towie 2025 (5,804) | frozen C vs frozen A | MAE | −0.176 [−0.221, −0.143] loses | −0.151 [−0.185, −0.123] loses | −0.135 [−0.162, −0.111] loses | −0.078 [−0.091, −0.065] loses |
| dense Hill of Towie 2025 (5,804) | frozen C vs frozen A | probabilistic score | −0.184 [−0.230, −0.148] loses | −0.162 [−0.195, −0.134] loses | −0.151 [−0.177, −0.127] loses | −0.105 [−0.119, −0.091] loses |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | MAE | +0.171 [+0.145, +0.197] beats | +0.144 [+0.120, +0.169] beats | +0.124 [+0.101, +0.146] beats | +0.050 [+0.039, +0.061] beats |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | probabilistic score | +0.373 [+0.355, +0.391] beats | +0.352 [+0.336, +0.370] beats | +0.337 [+0.321, +0.352] beats | +0.262 [+0.252, +0.272] beats |

### H: the shortcut (correlation of each turbine's day-ahead correction with its own validation correction and with that of the owner of its start hour; spread of the corrections, points)

Owners of the Hill of Towie test start hours in the study's training index: 0 UTC: T01; 3 UTC: T04; 7 UTC: T07; 10 UTC: T10; 14 UTC: T13; 17 UTC: T16; 21 UTC: T19.

| Model | Primary test: own | Primary test: owner of start hour | Hill of Towie 2025: own | Hill of Towie 2025: owner of start hour | Spread, dense 2024, Hill of Towie | Spread, dense 2024, Kelmarsh | Spread, dense 2024, Penmanshiel | Spread, dense Hill of Towie 2025 |
|---|---|---|---|---|---|---|---|---|
| frozen A | 0.93 | 0.21 | 0.95 | 0.21 | 14.55 | 6.82 | 2.98 | 17.08 |
| frozen B | 0.31 | 0.02 | 0.48 | 0.24 | 8.84 | 3.66 | 2.75 | 8.92 |
| frozen C | 0.22 | 0.89 | 0.11 | 0.91 | 6.47 | 1.30 | 0.97 | 1.96 |
| fixed A seed0 | 0.93 | 0.21 | 0.94 | 0.21 | 14.56 | 6.83 | 3.02 | 17.11 |
| fixed A_nt seed0 | 0.19 | 0.13 | 0.60 | 0.27 | 6.66 | 2.43 | 0.87 | 5.30 |
| fixed B seed0 | 0.26 | -0.01 | 0.47 | 0.15 | 8.65 | 3.67 | 2.71 | 8.77 |
| fixed C seed0 | 0.19 | 0.88 | 0.10 | 0.91 | 6.74 | 1.14 | 1.11 | 1.88 |
| random A seed0 | 0.93 | 0.21 | 0.94 | 0.23 | 14.44 | 6.68 | 3.12 | 16.80 |
| random A_nt seed0 | 0.21 | 0.12 | 0.61 | 0.26 | 6.53 | 2.41 | 0.81 | 5.25 |
| random B seed0 | 0.23 | -0.03 | 0.48 | 0.14 | 8.63 | 3.61 | 2.56 | 8.95 |
| random C seed0 | 0.81 | -0.11 | 0.74 | 0.08 | 11.95 | 5.68 | 2.56 | 12.74 |
| random C_t seed0 | 0.85 | 0.20 | 0.83 | 0.25 | 14.86 | 6.83 | 3.12 | 18.82 |
| fixed A seed1 | 0.93 | 0.22 | 0.95 | 0.22 | 14.56 | 6.71 | 3.15 | 16.94 |
| fixed A_nt seed1 | 0.19 | 0.13 | 0.59 | 0.26 | 6.45 | 2.35 | 0.82 | 5.19 |
| fixed B seed1 | 0.32 | 0.07 | 0.52 | 0.22 | 8.66 | 3.66 | 2.80 | 9.11 |
| fixed C seed1 | 0.23 | 0.87 | 0.14 | 0.91 | 4.84 | 0.30 | 1.23 | 2.07 |
| random A seed1 | 0.93 | 0.20 | 0.94 | 0.22 | 14.44 | 6.69 | 3.11 | 16.74 |
| random A_nt seed1 | 0.22 | 0.12 | 0.63 | 0.25 | 6.69 | 2.37 | 0.83 | 5.43 |
| random B seed1 | 0.32 | 0.06 | 0.47 | 0.23 | 8.63 | 3.69 | 2.66 | 9.04 |
| random C seed1 | 0.81 | -0.09 | 0.80 | 0.06 | 11.02 | 5.29 | 2.60 | 12.76 |
| random C_t seed1 | 0.86 | 0.12 | 0.85 | 0.26 | 15.55 | 6.75 | 2.90 | 18.56 |
| fixed A seed2 | 0.93 | 0.21 | 0.94 | 0.22 | 14.45 | 6.72 | 3.09 | 16.90 |
| fixed A_nt seed2 | 0.21 | 0.13 | 0.59 | 0.25 | 6.65 | 2.47 | 0.85 | 5.29 |
| fixed B seed2 | 0.24 | -0.04 | 0.49 | 0.24 | 8.87 | 3.43 | 2.79 | 8.89 |
| fixed C seed2 | 0.24 | 0.89 | 0.17 | 0.92 | 6.28 | 1.06 | 1.02 | 1.90 |
| random A seed2 | 0.92 | 0.21 | 0.94 | 0.22 | 14.46 | 6.71 | 3.10 | 16.96 |
| random A_nt seed2 | 0.19 | 0.12 | 0.62 | 0.25 | 6.61 | 2.37 | 0.80 | 5.37 |
| random B seed2 | 0.19 | -0.11 | 0.50 | 0.22 | 8.73 | 3.42 | 2.81 | 8.95 |
| random C seed2 | 0.86 | 0.03 | 0.70 | 0.13 | 11.02 | 5.33 | 2.58 | 12.27 |
| random C_t seed2 | 0.88 | 0.12 | 0.82 | 0.17 | 14.89 | 6.52 | 2.95 | 18.57 |

### H: errors, validation 2023 (9,762) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 8.75 / 6.65 | 8.78 / 6.67 | 8.80 / 6.69 | 8.87 / 6.75 |
| frozen B | 11.02 / 8.42 | 11.36 / 8.68 | 11.57 / 8.83 | 12.01 / 9.16 |
| frozen C | 9.08 / 6.89 | 9.09 / 6.90 | 9.10 / 6.91 | 9.15 / 6.95 |
| weather → fitted curve | 10.77 / 10.77 | 10.76 / 10.76 | 10.76 / 10.76 | 10.78 / 10.78 |
| A seed 0, random hours | 8.76 / 6.66 | 8.78 / 6.68 | 8.80 / 6.70 | 8.86 / 6.75 |
| A seed 1, random hours | 8.73 / 6.65 | 8.76 / 6.67 | 8.78 / 6.69 | 8.84 / 6.74 |
| A seed 2, random hours | 8.75 / 6.65 | 8.77 / 6.67 | 8.79 / 6.69 | 8.85 / 6.74 |
| A without turbine seed 0, random hours | 9.47 / 7.17 | 9.60 / 7.26 | 9.66 / 7.30 | 9.82 / 7.41 |
| A without turbine seed 1, random hours | 9.44 / 7.17 | 9.59 / 7.26 | 9.65 / 7.30 | 9.81 / 7.41 |
| A without turbine seed 2, random hours | 9.45 / 7.16 | 9.58 / 7.25 | 9.65 / 7.30 | 9.81 / 7.40 |
| B seed 0, random hours | 11.00 / 8.42 | 11.34 / 8.66 | 11.54 / 8.81 | 11.98 / 9.14 |
| B seed 1, random hours | 11.02 / 8.43 | 11.36 / 8.67 | 11.55 / 8.81 | 11.97 / 9.13 |
| B seed 2, random hours | 10.99 / 8.41 | 11.34 / 8.67 | 11.56 / 8.82 | 12.01 / 9.16 |
| C seed 0, random hours | 9.22 / 6.94 | 9.26 / 6.98 | 9.31 / 7.02 | 9.37 / 7.08 |
| C seed 1, random hours | 9.17 / 6.92 | 9.21 / 6.95 | 9.25 / 6.98 | 9.32 / 7.05 |
| C seed 2, random hours | 9.27 / 6.97 | 9.29 / 7.00 | 9.33 / 7.03 | 9.40 / 7.10 |
| C with turbine seed 0, random hours | 8.88 / 6.73 | 8.89 / 6.75 | 8.93 / 6.78 | 8.99 / 6.84 |
| C with turbine seed 1, random hours | 8.93 / 6.77 | 8.95 / 6.79 | 8.98 / 6.81 | 9.05 / 6.88 |
| C with turbine seed 2, random hours | 8.83 / 6.70 | 8.84 / 6.71 | 8.86 / 6.73 | 8.92 / 6.78 |
| A seed 0, fixed hours | 8.72 / 6.64 | 8.75 / 6.67 | 8.78 / 6.69 | 8.85 / 6.74 |
| A seed 1, fixed hours | 8.73 / 6.66 | 8.76 / 6.68 | 8.78 / 6.70 | 8.84 / 6.76 |
| A seed 2, fixed hours | 8.73 / 6.65 | 8.76 / 6.67 | 8.78 / 6.69 | 8.84 / 6.75 |
| A without turbine seed 0, fixed hours | 9.47 / 7.17 | 9.60 / 7.26 | 9.67 / 7.30 | 9.83 / 7.41 |
| A without turbine seed 1, fixed hours | 9.49 / 7.17 | 9.61 / 7.26 | 9.67 / 7.31 | 9.82 / 7.41 |
| A without turbine seed 2, fixed hours | 9.48 / 7.17 | 9.61 / 7.26 | 9.67 / 7.30 | 9.82 / 7.41 |
| B seed 0, fixed hours | 11.00 / 8.41 | 11.35 / 8.67 | 11.55 / 8.81 | 11.99 / 9.14 |
| B seed 1, fixed hours | 11.00 / 8.41 | 11.34 / 8.66 | 11.54 / 8.81 | 11.98 / 9.14 |
| B seed 2, fixed hours | 10.99 / 8.42 | 11.35 / 8.68 | 11.56 / 8.83 | 12.00 / 9.16 |
| C seed 0, fixed hours | 9.08 / 6.89 | 9.10 / 6.90 | 9.11 / 6.91 | 9.17 / 6.96 |
| C seed 1, fixed hours | 9.07 / 6.88 | 9.08 / 6.89 | 9.11 / 6.92 | 9.17 / 6.98 |
| C seed 2, fixed hours | 9.03 / 6.86 | 9.03 / 6.86 | 9.03 / 6.86 | 9.08 / 6.91 |

### H: errors, primary test (253) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 8.94 / 6.78 | 9.80 / 7.41 | 10.66 / 8.10 | 15.04 / 11.75 |
| frozen B | 10.74 / 8.26 | 11.81 / 9.07 | 12.68 / 9.78 | 15.79 / 12.56 |
| frozen C | 10.40 / 7.91 | 10.96 / 8.37 | 11.69 / 9.01 | 15.70 / 12.63 |
| weather → fitted curve | 10.87 / 10.87 | 11.31 / 11.31 | 12.07 / 12.07 | 15.45 / 15.45 |
| A seed 0, random hours | 8.96 / 6.79 | 9.83 / 7.42 | 10.68 / 8.11 | 15.05 / 11.75 |
| A seed 1, random hours | 8.92 / 6.78 | 9.79 / 7.42 | 10.66 / 8.11 | 15.03 / 11.75 |
| A seed 2, random hours | 8.94 / 6.79 | 9.80 / 7.42 | 10.66 / 8.11 | 15.05 / 11.76 |
| A without turbine seed 0, random hours | 9.30 / 7.09 | 10.06 / 7.63 | 10.94 / 8.36 | 15.02 / 11.78 |
| A without turbine seed 1, random hours | 9.28 / 7.07 | 10.03 / 7.62 | 10.91 / 8.35 | 15.00 / 11.77 |
| A without turbine seed 2, random hours | 9.31 / 7.08 | 10.03 / 7.62 | 10.91 / 8.35 | 15.00 / 11.77 |
| B seed 0, random hours | 10.84 / 8.32 | 11.89 / 9.14 | 12.73 / 9.82 | 15.76 / 12.53 |
| B seed 1, random hours | 10.75 / 8.27 | 11.71 / 9.04 | 12.56 / 9.71 | 15.73 / 12.50 |
| B seed 2, random hours | 10.92 / 8.40 | 11.94 / 9.19 | 12.78 / 9.84 | 15.75 / 12.52 |
| C seed 0, random hours | 9.91 / 7.44 | 10.45 / 7.89 | 11.25 / 8.60 | 15.38 / 12.29 |
| C seed 1, random hours | 9.94 / 7.52 | 10.49 / 7.97 | 11.24 / 8.63 | 15.40 / 12.33 |
| C seed 2, random hours | 10.03 / 7.57 | 10.59 / 8.03 | 11.34 / 8.68 | 15.53 / 12.42 |
| C with turbine seed 0, random hours | 9.20 / 6.97 | 10.11 / 7.70 | 10.87 / 8.36 | 15.12 / 12.15 |
| C with turbine seed 1, random hours | 9.34 / 7.09 | 10.20 / 7.78 | 11.00 / 8.48 | 15.27 / 12.31 |
| C with turbine seed 2, random hours | 9.35 / 7.09 | 10.23 / 7.80 | 11.00 / 8.47 | 15.14 / 12.18 |
| A seed 0, fixed hours | 8.90 / 6.78 | 9.78 / 7.41 | 10.64 / 8.10 | 15.03 / 11.75 |
| A seed 1, fixed hours | 8.92 / 6.78 | 9.78 / 7.42 | 10.64 / 8.11 | 15.03 / 11.76 |
| A seed 2, fixed hours | 8.92 / 6.78 | 9.81 / 7.42 | 10.65 / 8.10 | 15.04 / 11.75 |
| A without turbine seed 0, fixed hours | 9.30 / 7.08 | 10.05 / 7.62 | 10.92 / 8.35 | 15.02 / 11.78 |
| A without turbine seed 1, fixed hours | 9.30 / 7.07 | 10.06 / 7.62 | 10.94 / 8.35 | 15.04 / 11.78 |
| A without turbine seed 2, fixed hours | 9.30 / 7.07 | 10.06 / 7.62 | 10.94 / 8.34 | 15.03 / 11.77 |
| B seed 0, fixed hours | 10.94 / 8.38 | 11.92 / 9.18 | 12.79 / 9.89 | 15.82 / 12.59 |
| B seed 1, fixed hours | 10.81 / 8.34 | 11.81 / 9.10 | 12.67 / 9.78 | 15.75 / 12.53 |
| B seed 2, fixed hours | 11.00 / 8.45 | 12.00 / 9.23 | 12.83 / 9.87 | 15.81 / 12.58 |
| C seed 0, fixed hours | 10.40 / 7.91 | 10.97 / 8.38 | 11.69 / 9.02 | 15.70 / 12.64 |
| C seed 1, fixed hours | 10.55 / 8.04 | 11.06 / 8.47 | 11.83 / 9.15 | 15.92 / 12.83 |
| C seed 2, fixed hours | 10.40 / 7.90 | 10.93 / 8.37 | 11.64 / 9.00 | 15.73 / 12.66 |

### H: errors, Hill of Towie 2025 (194) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.89 / 8.28 | 11.46 / 8.68 | 12.05 / 9.14 | 16.14 / 12.55 |
| frozen B | 12.95 / 10.03 | 13.88 / 10.80 | 14.21 / 11.07 | 17.26 / 13.84 |
| frozen C | 13.15 / 10.11 | 14.04 / 10.81 | 14.48 / 11.20 | 17.89 / 14.33 |
| weather → fitted curve | 12.72 / 12.72 | 13.39 / 13.39 | 13.87 / 13.87 | 17.08 / 17.08 |
| A seed 0, random hours | 10.94 / 8.28 | 11.49 / 8.69 | 12.07 / 9.14 | 16.15 / 12.56 |
| A seed 1, random hours | 10.93 / 8.28 | 11.49 / 8.69 | 12.06 / 9.14 | 16.15 / 12.55 |
| A seed 2, random hours | 10.91 / 8.28 | 11.48 / 8.69 | 12.07 / 9.15 | 16.16 / 12.56 |
| A without turbine seed 0, random hours | 11.52 / 8.67 | 12.33 / 9.27 | 12.95 / 9.73 | 16.71 / 12.85 |
| A without turbine seed 1, random hours | 11.51 / 8.67 | 12.32 / 9.27 | 12.96 / 9.73 | 16.73 / 12.86 |
| A without turbine seed 2, random hours | 11.52 / 8.67 | 12.32 / 9.27 | 12.97 / 9.73 | 16.73 / 12.86 |
| B seed 0, random hours | 12.86 / 9.97 | 13.86 / 10.80 | 14.17 / 11.05 | 17.26 / 13.84 |
| B seed 1, random hours | 12.86 / 10.00 | 13.76 / 10.72 | 14.13 / 10.99 | 17.24 / 13.82 |
| B seed 2, random hours | 12.81 / 9.95 | 13.80 / 10.75 | 14.16 / 11.03 | 17.27 / 13.86 |
| C seed 0, random hours | 12.25 / 9.35 | 12.95 / 9.89 | 13.45 / 10.29 | 17.10 / 13.53 |
| C seed 1, random hours | 12.38 / 9.41 | 12.86 / 9.79 | 13.37 / 10.21 | 16.93 / 13.40 |
| C seed 2, random hours | 12.34 / 9.46 | 12.96 / 9.94 | 13.56 / 10.42 | 17.18 / 13.59 |
| C with turbine seed 0, random hours | 11.41 / 8.75 | 12.06 / 9.23 | 12.52 / 9.64 | 16.45 / 13.16 |
| C with turbine seed 1, random hours | 11.49 / 8.83 | 12.09 / 9.28 | 12.59 / 9.71 | 16.54 / 13.24 |
| C with turbine seed 2, random hours | 11.41 / 8.75 | 12.11 / 9.28 | 12.54 / 9.63 | 16.47 / 13.12 |
| A seed 0, fixed hours | 10.88 / 8.27 | 11.46 / 8.68 | 12.04 / 9.14 | 16.14 / 12.55 |
| A seed 1, fixed hours | 10.88 / 8.27 | 11.45 / 8.68 | 12.04 / 9.14 | 16.15 / 12.55 |
| A seed 2, fixed hours | 10.89 / 8.27 | 11.46 / 8.68 | 12.05 / 9.14 | 16.15 / 12.56 |
| A without turbine seed 0, fixed hours | 11.55 / 8.68 | 12.34 / 9.27 | 12.96 / 9.73 | 16.71 / 12.85 |
| A without turbine seed 1, fixed hours | 11.54 / 8.68 | 12.34 / 9.27 | 12.95 / 9.72 | 16.69 / 12.85 |
| A without turbine seed 2, fixed hours | 11.54 / 8.68 | 12.34 / 9.27 | 12.96 / 9.73 | 16.71 / 12.86 |
| B seed 0, fixed hours | 12.87 / 9.99 | 13.90 / 10.83 | 14.20 / 11.08 | 17.32 / 13.88 |
| B seed 1, fixed hours | 12.86 / 9.99 | 13.79 / 10.73 | 14.16 / 11.01 | 17.25 / 13.84 |
| B seed 2, fixed hours | 12.95 / 10.07 | 13.83 / 10.78 | 14.20 / 11.08 | 17.28 / 13.87 |
| C seed 0, fixed hours | 13.16 / 10.13 | 14.02 / 10.81 | 14.49 / 11.20 | 17.91 / 14.34 |
| C seed 1, fixed hours | 13.23 / 10.19 | 14.10 / 10.89 | 14.47 / 11.21 | 17.88 / 14.35 |
| C seed 2, fixed hours | 13.09 / 10.05 | 13.97 / 10.75 | 14.41 / 11.13 | 17.87 / 14.31 |

### H: errors, dense 2024 (7,633) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 9.42 / 7.09 | 10.01 / 7.55 | 10.85 / 8.24 | 15.31 / 11.97 |
| frozen B | 11.32 / 8.67 | 11.92 / 9.14 | 12.60 / 9.70 | 16.12 / 12.82 |
| frozen C | 10.31 / 7.82 | 10.82 / 8.26 | 11.59 / 8.94 | 15.81 / 12.71 |
| weather → fitted curve | 10.96 / 10.96 | 11.38 / 11.38 | 12.07 / 12.07 | 15.78 / 15.78 |
| A seed 0, random hours | 9.43 / 7.10 | 10.02 / 7.57 | 10.86 / 8.25 | 15.32 / 11.97 |
| A seed 1, random hours | 9.41 / 7.10 | 10.00 / 7.56 | 10.84 / 8.25 | 15.32 / 11.97 |
| A seed 2, random hours | 9.41 / 7.10 | 10.00 / 7.56 | 10.85 / 8.25 | 15.32 / 11.98 |
| A without turbine seed 0, random hours | 9.71 / 7.36 | 10.32 / 7.83 | 11.14 / 8.48 | 15.40 / 12.04 |
| A without turbine seed 1, random hours | 9.67 / 7.35 | 10.29 / 7.82 | 11.12 / 8.48 | 15.38 / 12.04 |
| A without turbine seed 2, random hours | 9.70 / 7.34 | 10.31 / 7.82 | 11.14 / 8.48 | 15.39 / 12.04 |
| B seed 0, random hours | 11.28 / 8.64 | 11.88 / 9.12 | 12.57 / 9.69 | 16.09 / 12.80 |
| B seed 1, random hours | 11.28 / 8.64 | 11.87 / 9.11 | 12.56 / 9.67 | 16.09 / 12.79 |
| B seed 2, random hours | 11.30 / 8.65 | 11.89 / 9.12 | 12.58 / 9.69 | 16.09 / 12.79 |
| C seed 0, random hours | 10.02 / 7.54 | 10.53 / 7.99 | 11.33 / 8.70 | 15.65 / 12.52 |
| C seed 1, random hours | 9.99 / 7.55 | 10.57 / 8.04 | 11.38 / 8.75 | 15.70 / 12.57 |
| C seed 2, random hours | 10.17 / 7.66 | 10.69 / 8.12 | 11.50 / 8.83 | 15.82 / 12.66 |
| C with turbine seed 0, random hours | 9.62 / 7.28 | 10.16 / 7.75 | 10.98 / 8.47 | 15.32 / 12.33 |
| C with turbine seed 1, random hours | 9.64 / 7.30 | 10.25 / 7.82 | 11.09 / 8.56 | 15.46 / 12.46 |
| C with turbine seed 2, random hours | 9.58 / 7.25 | 10.20 / 7.78 | 11.02 / 8.50 | 15.33 / 12.33 |
| A seed 0, fixed hours | 9.39 / 7.08 | 9.99 / 7.55 | 10.84 / 8.24 | 15.30 / 11.96 |
| A seed 1, fixed hours | 9.39 / 7.10 | 9.99 / 7.57 | 10.83 / 8.25 | 15.31 / 11.97 |
| A seed 2, fixed hours | 9.40 / 7.09 | 9.99 / 7.56 | 10.84 / 8.24 | 15.31 / 11.97 |
| A without turbine seed 0, fixed hours | 9.71 / 7.35 | 10.32 / 7.82 | 11.14 / 8.48 | 15.40 / 12.04 |
| A without turbine seed 1, fixed hours | 9.72 / 7.35 | 10.33 / 7.83 | 11.15 / 8.48 | 15.41 / 12.04 |
| A without turbine seed 2, fixed hours | 9.72 / 7.35 | 10.33 / 7.82 | 11.15 / 8.48 | 15.40 / 12.04 |
| B seed 0, fixed hours | 11.34 / 8.69 | 11.91 / 9.14 | 12.60 / 9.70 | 16.14 / 12.83 |
| B seed 1, fixed hours | 11.33 / 8.68 | 11.90 / 9.14 | 12.58 / 9.69 | 16.10 / 12.80 |
| B seed 2, fixed hours | 11.36 / 8.70 | 11.93 / 9.15 | 12.61 / 9.71 | 16.12 / 12.82 |
| C seed 0, fixed hours | 10.31 / 7.82 | 10.82 / 8.26 | 11.59 / 8.94 | 15.80 / 12.70 |
| C seed 1, fixed hours | 10.33 / 7.83 | 10.89 / 8.31 | 11.68 / 9.01 | 15.95 / 12.85 |
| C seed 2, fixed hours | 10.19 / 7.72 | 10.74 / 8.20 | 11.52 / 8.89 | 15.79 / 12.70 |

### H: errors, dense Hill of Towie 2025 (5,804) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.20 / 7.71 | 11.00 / 8.32 | 11.79 / 8.93 | 15.83 / 12.30 |
| frozen B | 12.71 / 9.80 | 13.53 / 10.43 | 14.11 / 10.92 | 17.04 / 13.58 |
| frozen C | 11.99 / 9.13 | 12.66 / 9.67 | 13.38 / 10.27 | 17.06 / 13.59 |
| weather → fitted curve | 12.30 / 12.30 | 12.85 / 12.85 | 13.46 / 13.46 | 16.67 / 16.67 |
| A seed 0, random hours | 10.22 / 7.72 | 11.01 / 8.33 | 11.80 / 8.93 | 15.84 / 12.30 |
| A seed 1, random hours | 10.21 / 7.72 | 11.01 / 8.32 | 11.80 / 8.93 | 15.84 / 12.30 |
| A seed 2, random hours | 10.21 / 7.72 | 11.01 / 8.32 | 11.80 / 8.93 | 15.84 / 12.31 |
| A without turbine seed 0, random hours | 10.88 / 8.18 | 11.75 / 8.82 | 12.53 / 9.40 | 16.34 / 12.57 |
| A without turbine seed 1, random hours | 10.84 / 8.18 | 11.73 / 8.82 | 12.51 / 9.40 | 16.34 / 12.57 |
| A without turbine seed 2, random hours | 10.87 / 8.18 | 11.74 / 8.82 | 12.52 / 9.40 | 16.35 / 12.58 |
| B seed 0, random hours | 12.66 / 9.77 | 13.49 / 10.41 | 14.08 / 10.90 | 17.02 / 13.57 |
| B seed 1, random hours | 12.70 / 9.78 | 13.53 / 10.43 | 14.12 / 10.92 | 17.06 / 13.59 |
| B seed 2, random hours | 12.66 / 9.76 | 13.49 / 10.41 | 14.08 / 10.90 | 17.03 / 13.58 |
| C seed 0, random hours | 11.56 / 8.77 | 12.27 / 9.32 | 13.02 / 9.93 | 16.66 / 13.15 |
| C seed 1, random hours | 11.71 / 8.87 | 12.36 / 9.39 | 13.04 / 9.94 | 16.48 / 13.03 |
| C seed 2, random hours | 11.82 / 8.98 | 12.44 / 9.47 | 13.13 / 10.03 | 16.68 / 13.17 |
| C with turbine seed 0, random hours | 10.77 / 8.22 | 11.50 / 8.79 | 12.25 / 9.41 | 16.09 / 12.84 |
| C with turbine seed 1, random hours | 10.87 / 8.27 | 11.58 / 8.85 | 12.37 / 9.50 | 16.22 / 12.96 |
| C with turbine seed 2, random hours | 10.99 / 8.36 | 11.67 / 8.90 | 12.40 / 9.50 | 16.19 / 12.88 |
| A seed 0, fixed hours | 10.18 / 7.71 | 10.99 / 8.32 | 11.78 / 8.92 | 15.83 / 12.30 |
| A seed 1, fixed hours | 10.20 / 7.72 | 11.00 / 8.32 | 11.79 / 8.93 | 15.84 / 12.30 |
| A seed 2, fixed hours | 10.20 / 7.72 | 11.00 / 8.33 | 11.79 / 8.93 | 15.84 / 12.31 |
| A without turbine seed 0, fixed hours | 10.87 / 8.18 | 11.75 / 8.83 | 12.52 / 9.41 | 16.34 / 12.58 |
| A without turbine seed 1, fixed hours | 10.88 / 8.19 | 11.76 / 8.83 | 12.52 / 9.40 | 16.35 / 12.58 |
| A without turbine seed 2, fixed hours | 10.87 / 8.19 | 11.76 / 8.83 | 12.53 / 9.41 | 16.34 / 12.58 |
| B seed 0, fixed hours | 12.74 / 9.81 | 13.55 / 10.44 | 14.13 / 10.92 | 17.05 / 13.58 |
| B seed 1, fixed hours | 12.71 / 9.80 | 13.52 / 10.43 | 14.10 / 10.91 | 17.06 / 13.59 |
| B seed 2, fixed hours | 12.72 / 9.81 | 13.53 / 10.44 | 14.12 / 10.92 | 17.04 / 13.58 |
| C seed 0, fixed hours | 12.01 / 9.15 | 12.70 / 9.69 | 13.41 / 10.29 | 17.06 / 13.59 |
| C seed 1, fixed hours | 11.98 / 9.16 | 12.68 / 9.72 | 13.37 / 10.31 | 17.03 / 13.61 |
| C seed 2, fixed hours | 11.99 / 9.12 | 12.63 / 9.64 | 13.35 / 10.24 | 16.98 / 13.50 |

### F: errors, Hill of Towie 2025 (194) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.89 / 8.28 | 11.46 / 8.68 | 12.05 / 9.14 | 16.14 / 12.55 |
| frozen B | 12.95 / 10.03 | 13.88 / 10.80 | 14.21 / 11.07 | 17.26 / 13.84 |
| frozen C | 13.15 / 10.11 | 14.04 / 10.81 | 14.48 / 11.20 | 17.89 / 14.33 |
| weather → fitted curve | 12.72 / 12.72 | 13.39 / 13.39 | 13.87 / 13.87 | 17.08 / 17.08 |
| A seed 0, random hours | 10.94 / 8.28 | 11.49 / 8.69 | 12.07 / 9.14 | 16.15 / 12.56 |
| C seed 0, random hours | 12.25 / 9.35 | 12.95 / 9.89 | 13.45 / 10.29 | 17.10 / 13.53 |
| B seed 0, random hours | 12.86 / 9.97 | 13.86 / 10.80 | 14.17 / 11.05 | 17.26 / 13.84 |
| A issued | 12.15 / 9.02 | 12.40 / 9.21 | 12.93 / 9.58 | 15.92 / 11.74 |
| A mixed | 10.88 / 8.20 | 11.42 / 8.59 | 11.99 / 9.03 | 16.03 / 12.28 |
| C issued | 13.36 / 10.23 | 14.07 / 10.75 | 14.50 / 11.02 | 17.24 / 13.21 |
| C mixed | 12.06 / 9.22 | 12.80 / 9.76 | 13.39 / 10.24 | 16.88 / 13.26 |
| B issued | 18.82 / 14.13 | 20.02 / 14.95 | 20.38 / 15.21 | 21.31 / 15.92 |
| B mixed | 13.21 / 10.10 | 14.00 / 10.76 | 14.31 / 11.01 | 17.15 / 13.51 |

### F: by lead day, Hill of Towie 2025 (194) (MAE / mean error / 5–95% band width / share of hours at or below the 95% quantile)

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen A | 10.89 / −1.25 / 45.5 / 92% | 12.03 / −1.15 / 46.3 / 90% | 13.23 / −1.75 / 45.9 / 87% | 16.31 / −1.76 / 45.7 / 82% | 17.74 / +0.40 / 42.6 / 77% | 20.04 / +2.04 / 40.5 / 72% | 22.77 / −0.09 / 43.3 / 71% |
| frozen B | 12.95 / −0.16 / 33.4 / 89% | 14.80 / +2.47 / 35.7 / 84% | 14.88 / +2.37 / 36.2 / 83% | 17.70 / +1.98 / 36.2 / 79% | 18.10 / +3.83 / 34.5 / 77% | 20.42 / +5.44 / 32.7 / 73% | 21.98 / +5.22 / 33.8 / 70% |
| frozen C | 13.15 / −1.68 / 35.9 / 91% | 14.92 / −1.89 / 36.9 / 87% | 15.37 / −2.21 / 36.4 / 86% | 18.14 / −2.07 / 35.7 / 83% | 18.36 / +0.31 / 33.9 / 80% | 20.91 / +1.62 / 33.7 / 74% | 24.38 / −0.79 / 34.6 / 72% |
| weather → fitted curve | 12.72 / −1.37 / 0.0 / 60% | 14.06 / −1.38 / 0.0 / 58% | 14.83 / −1.86 / 0.0 / 58% | 17.17 / −1.85 / 0.0 / 56% | 18.18 / +0.18 / 0.0 / 55% | 20.03 / +1.66 / 0.0 / 53% | 22.56 / +0.19 / 0.0 / 55% |
| A seed 0, random hours | 10.94 / −1.28 / 45.5 / 93% | 12.05 / −1.09 / 46.4 / 90% | 13.22 / −1.78 / 46.0 / 87% | 16.29 / −1.81 / 45.8 / 82% | 17.77 / +0.36 / 42.7 / 77% | 20.03 / +1.99 / 40.5 / 72% | 22.77 / −0.15 / 43.3 / 70% |
| C seed 0, random hours | 12.25 / −1.38 / 38.9 / 93% | 13.65 / −1.19 / 39.1 / 90% | 14.44 / −2.10 / 38.3 / 89% | 17.07 / −2.21 / 38.8 / 85% | 18.16 / −0.01 / 36.7 / 81% | 19.97 / +1.58 / 36.1 / 76% | 24.15 / −1.10 / 37.5 / 74% |
| B seed 0, random hours | 12.86 / −0.16 / 33.2 / 89% | 14.85 / +2.54 / 35.5 / 84% | 14.79 / +2.32 / 36.4 / 84% | 17.71 / +1.93 / 36.7 / 79% | 18.12 / +3.79 / 34.8 / 77% | 20.50 / +5.50 / 32.9 / 72% | 22.00 / +5.10 / 34.1 / 70% |
| A issued | 12.15 / +1.60 / 44.5 / 90% | 12.65 / +2.19 / 46.9 / 88% | 14.00 / +2.08 / 50.0 / 90% | 16.50 / +2.48 / 53.4 / 90% | 17.34 / +4.89 / 55.4 / 88% | 19.08 / +4.64 / 55.7 / 86% | 19.72 / +3.92 / 59.6 / 87% |
| A mixed | 10.88 / −1.00 / 46.2 / 93% | 11.96 / −0.80 / 47.1 / 91% | 13.14 / −1.42 / 47.2 / 89% | 16.22 / −1.49 / 47.5 / 85% | 17.62 / +0.72 / 45.1 / 82% | 19.89 / +2.28 / 43.8 / 78% | 22.53 / +0.18 / 47.3 / 78% |
| C issued | 13.36 / +3.12 / 41.8 / 90% | 14.78 / +4.36 / 43.3 / 88% | 15.35 / +4.51 / 46.1 / 89% | 17.19 / +5.66 / 48.5 / 88% | 18.53 / +8.31 / 48.1 / 85% | 20.26 / +8.00 / 48.4 / 84% | 21.18 / +7.92 / 49.9 / 83% |
| C mixed | 12.06 / −1.22 / 39.1 / 94% | 13.54 / −0.91 / 40.1 / 91% | 14.56 / −1.26 / 39.7 / 89% | 16.70 / −1.56 / 40.5 / 87% | 18.03 / +0.74 / 38.9 / 83% | 19.94 / +2.32 / 38.8 / 78% | 23.32 / +0.70 / 40.1 / 76% |
| B issued | 18.82 / +0.43 / 54.0 / 90% | 21.22 / +3.99 / 65.1 / 91% | 21.11 / +4.13 / 66.3 / 91% | 21.32 / +4.47 / 66.3 / 90% | 21.70 / +4.13 / 66.4 / 89% | 22.07 / +4.05 / 66.3 / 88% | 22.92 / +5.15 / 66.6 / 88% |
| B mixed | 13.21 / −0.14 / 36.8 / 90% | 14.79 / +2.35 / 40.7 / 87% | 14.94 / +2.41 / 42.2 / 87% | 17.66 / +2.53 / 41.9 / 83% | 18.12 / +3.89 / 40.7 / 80% | 19.94 / +5.34 / 39.3 / 78% | 21.42 / +5.48 / 40.1 / 75% |

### F: errors, dense Hill of Towie 2025 (5,804) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.20 / 7.71 | 11.00 / 8.32 | 11.79 / 8.93 | 15.83 / 12.30 |
| frozen B | 12.71 / 9.80 | 13.53 / 10.43 | 14.11 / 10.92 | 17.04 / 13.58 |
| frozen C | 11.99 / 9.13 | 12.66 / 9.67 | 13.38 / 10.27 | 17.06 / 13.59 |
| weather → fitted curve | 12.30 / 12.30 | 12.85 / 12.85 | 13.46 / 13.46 | 16.67 / 16.67 |
| A seed 0, random hours | 10.22 / 7.72 | 11.01 / 8.33 | 11.80 / 8.93 | 15.84 / 12.30 |
| C seed 0, random hours | 11.56 / 8.77 | 12.27 / 9.32 | 13.02 / 9.93 | 16.66 / 13.15 |
| B seed 0, random hours | 12.66 / 9.77 | 13.49 / 10.41 | 14.08 / 10.90 | 17.02 / 13.57 |
| A issued | 11.06 / 8.30 | 11.73 / 8.77 | 12.43 / 9.25 | 15.53 / 11.47 |
| A mixed | 10.15 / 7.67 | 10.94 / 8.24 | 11.71 / 8.82 | 15.70 / 11.97 |
| C issued | 12.73 / 9.67 | 13.36 / 10.16 | 14.03 / 10.66 | 17.06 / 13.05 |
| C mixed | 11.76 / 8.86 | 12.38 / 9.33 | 13.10 / 9.87 | 16.47 / 12.65 |
| B issued | 18.76 / 14.00 | 20.33 / 15.02 | 20.70 / 15.33 | 21.23 / 15.71 |
| B mixed | 12.89 / 9.86 | 13.72 / 10.47 | 14.27 / 10.90 | 16.97 / 13.24 |

### F: by lead day, dense Hill of Towie 2025 (5,804) (MAE / mean error / 5–95% band width / share of hours at or below the 95% quantile)

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen A | 10.20 / −1.41 / 45.3 / 93% | 11.81 / −1.13 / 45.2 / 89% | 13.37 / −1.38 / 45.5 / 86% | 15.18 / −1.26 / 44.6 / 82% | 17.90 / −0.62 / 44.2 / 78% | 20.05 / +0.72 / 41.6 / 73% | 22.30 / +0.70 / 41.5 / 70% |
| frozen B | 12.71 / −0.41 / 34.1 / 88% | 14.34 / +2.01 / 36.3 / 85% | 15.27 / +2.81 / 36.5 / 82% | 16.41 / +3.33 / 36.0 / 80% | 18.48 / +3.15 / 36.5 / 77% | 20.30 / +4.24 / 34.3 / 73% | 21.80 / +5.10 / 33.5 / 70% |
| frozen C | 11.99 / −1.70 / 36.7 / 93% | 13.33 / −1.58 / 36.5 / 90% | 14.82 / −1.86 / 36.7 / 87% | 16.26 / −1.65 / 36.0 / 84% | 19.01 / −1.12 / 35.9 / 80% | 20.80 / +0.14 / 34.2 / 76% | 23.20 / −0.31 / 34.2 / 73% |
| weather → fitted curve | 12.30 / −1.63 / 0.0 / 60% | 13.40 / −1.25 / 0.0 / 59% | 14.67 / −1.42 / 0.0 / 58% | 15.95 / −1.15 / 0.0 / 56% | 18.40 / −0.91 / 0.0 / 56% | 20.03 / +0.45 / 0.0 / 54% | 21.91 / +0.47 / 0.0 / 53% |
| A seed 0, random hours | 10.22 / −1.44 / 45.4 / 93% | 11.81 / −1.17 / 45.2 / 90% | 13.37 / −1.41 / 45.5 / 86% | 15.19 / −1.27 / 44.7 / 82% | 17.89 / −0.63 / 44.2 / 78% | 20.08 / +0.69 / 41.6 / 73% | 22.29 / +0.69 / 41.5 / 70% |
| C seed 0, random hours | 11.56 / −1.33 / 38.5 / 94% | 12.98 / −0.91 / 38.2 / 91% | 14.53 / −1.15 / 38.4 / 88% | 15.78 / −0.72 / 37.9 / 85% | 18.52 / −0.52 / 37.4 / 81% | 20.35 / +0.70 / 35.9 / 77% | 22.90 / +0.33 / 35.9 / 73% |
| B seed 0, random hours | 12.66 / −0.18 / 34.0 / 88% | 14.31 / +2.28 / 36.1 / 85% | 15.28 / +3.03 / 36.2 / 82% | 16.43 / +3.46 / 35.7 / 79% | 18.45 / +3.23 / 36.2 / 77% | 20.24 / +4.36 / 34.2 / 73% | 21.76 / +5.17 / 33.4 / 70% |
| A issued | 11.06 / +1.51 / 44.2 / 91% | 12.39 / +1.99 / 46.0 / 89% | 13.83 / +2.31 / 49.3 / 89% | 15.57 / +2.89 / 52.5 / 89% | 17.33 / +4.48 / 56.3 / 88% | 18.62 / +4.63 / 56.6 / 87% | 19.92 / +3.78 / 59.9 / 88% |
| A mixed | 10.15 / −1.12 / 45.9 / 94% | 11.73 / −0.82 / 45.9 / 91% | 13.26 / −1.04 / 46.7 / 88% | 15.09 / −0.91 / 46.8 / 86% | 17.71 / −0.27 / 47.5 / 83% | 19.87 / +1.06 / 46.9 / 81% | 22.06 / +1.05 / 50.2 / 82% |
| C issued | 12.73 / +3.15 / 42.2 / 91% | 13.99 / +3.93 / 43.4 / 89% | 15.36 / +4.95 / 45.7 / 88% | 16.67 / +6.15 / 47.9 / 87% | 18.46 / +7.55 / 49.7 / 86% | 20.54 / +7.58 / 50.2 / 84% | 21.65 / +6.74 / 50.8 / 83% |
| C mixed | 11.76 / −0.18 / 43.3 / 95% | 13.00 / +0.32 / 43.9 / 93% | 14.53 / +0.30 / 45.2 / 92% | 15.57 / +0.50 / 45.1 / 90% | 18.31 / +1.77 / 45.8 / 86% | 20.17 / +2.83 / 45.4 / 83% | 21.93 / +3.39 / 45.2 / 80% |
| B issued | 18.76 / +0.27 / 53.8 / 90% | 21.90 / +2.27 / 66.6 / 91% | 21.44 / +4.19 / 67.0 / 90% | 21.25 / +4.48 / 67.4 / 90% | 21.75 / +4.15 / 68.2 / 90% | 21.65 / +3.73 / 68.1 / 90% | 21.90 / +3.39 / 68.3 / 90% |
| B mixed | 12.89 / −0.20 / 37.4 / 90% | 14.55 / +2.37 / 40.9 / 87% | 15.38 / +3.21 / 41.5 / 85% | 16.52 / +3.69 / 41.4 / 83% | 18.35 / +3.42 / 42.3 / 81% | 19.83 / +4.34 / 40.5 / 78% | 21.27 / +5.03 / 40.0 / 76% |

### F: against the fitted curve

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| Hill of Towie 2025 (194) | A issued vs weather → fitted curve | MAE | +0.044 [−0.059, +0.125] tie | +0.074 [+0.018, +0.123] beats | +0.068 [+0.006, +0.117] beats | +0.068 [+0.022, +0.105] beats |
| Hill of Towie 2025 (194) | A issued vs weather → fitted curve | probabilistic score | +0.291 [+0.222, +0.347] beats | +0.312 [+0.277, +0.346] beats | +0.309 [+0.270, +0.343] beats | +0.313 [+0.279, +0.339] beats |
| Hill of Towie 2025 (194) | A mixed vs weather → fitted curve | MAE | +0.144 [+0.102, +0.193] beats | +0.147 [+0.115, +0.183] beats | +0.135 [+0.105, +0.166] beats | +0.061 [+0.044, +0.080] beats |
| Hill of Towie 2025 (194) | A mixed vs weather → fitted curve | probabilistic score | +0.355 [+0.324, +0.389] beats | +0.358 [+0.336, +0.382] beats | +0.349 [+0.329, +0.369] beats | +0.281 [+0.267, +0.296] beats |
| Hill of Towie 2025 (194) | C issued vs weather → fitted curve | MAE | −0.051 [−0.127, +0.016] tie | −0.051 [−0.100, −0.001] loses | −0.045 [−0.090, +0.006] tie | −0.009 [−0.051, +0.029] tie |
| Hill of Towie 2025 (194) | C issued vs weather → fitted curve | probabilistic score | +0.196 [+0.133, +0.251] beats | +0.197 [+0.155, +0.238] beats | +0.206 [+0.167, +0.247] beats | +0.226 [+0.190, +0.260] beats |
| Hill of Towie 2025 (194) | C mixed vs weather → fitted curve | MAE | +0.051 [−0.002, +0.109] tie | +0.044 [+0.007, +0.086] beats | +0.035 [−0.007, +0.075] tie | +0.012 [−0.012, +0.038] tie |
| Hill of Towie 2025 (194) | C mixed vs weather → fitted curve | probabilistic score | +0.275 [+0.233, +0.323] beats | +0.271 [+0.240, +0.305] beats | +0.262 [+0.229, +0.295] beats | +0.223 [+0.203, +0.246] beats |
| Hill of Towie 2025 (194) | B issued vs weather → fitted curve | MAE | −0.480 [−0.646, −0.334] loses | −0.495 [−0.617, −0.369] loses | −0.470 [−0.589, −0.352] loses | −0.248 [−0.320, −0.179] loses |
| Hill of Towie 2025 (194) | B issued vs weather → fitted curve | probabilistic score | −0.111 [−0.229, −0.006] loses | −0.116 [−0.208, −0.026] loses | −0.096 [−0.184, −0.010] loses | +0.068 [+0.014, +0.119] beats |
| Hill of Towie 2025 (194) | B mixed vs weather → fitted curve | MAE | −0.039 [−0.111, +0.032] tie | −0.046 [−0.089, −0.000] loses | −0.032 [−0.064, +0.004] tie | −0.004 [−0.035, +0.030] tie |
| Hill of Towie 2025 (194) | B mixed vs weather → fitted curve | probabilistic score | +0.206 [+0.147, +0.265] beats | +0.196 [+0.162, +0.236] beats | +0.206 [+0.181, +0.239] beats | +0.209 [+0.180, +0.240] beats |
| Hill of Towie 2025 (194) | A seed 0, random hours vs weather → fitted curve | MAE | +0.140 [+0.097, +0.189] beats | +0.142 [+0.109, +0.178] beats | +0.130 [+0.100, +0.160] beats | +0.054 [+0.037, +0.073] beats |
| Hill of Towie 2025 (194) | A seed 0, random hours vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.383] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.320, +0.362] beats | +0.265 [+0.252, +0.280] beats |
| Hill of Towie 2025 (194) | C seed 0, random hours vs weather → fitted curve | MAE | +0.037 [−0.018, +0.095] tie | +0.033 [−0.002, +0.074] tie | +0.031 [−0.003, +0.069] tie | −0.001 [−0.026, +0.025] tie |
| Hill of Towie 2025 (194) | C seed 0, random hours vs weather → fitted curve | probabilistic score | +0.265 [+0.220, +0.313] beats | +0.262 [+0.231, +0.297] beats | +0.258 [+0.231, +0.288] beats | +0.208 [+0.187, +0.230] beats |
| Hill of Towie 2025 (194) | B seed 0, random hours vs weather → fitted curve | MAE | −0.012 [−0.075, +0.050] tie | −0.035 [−0.071, +0.005] tie | −0.021 [−0.048, +0.011] tie | −0.011 [−0.041, +0.021] tie |
| Hill of Towie 2025 (194) | B seed 0, random hours vs weather → fitted curve | probabilistic score | +0.216 [+0.162, +0.273] beats | +0.194 [+0.162, +0.231] beats | +0.203 [+0.181, +0.233] beats | +0.189 [+0.161, +0.220] beats |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | MAE | +0.143 [+0.101, +0.192] beats | +0.144 [+0.112, +0.180] beats | +0.131 [+0.101, +0.161] beats | +0.055 [+0.038, +0.074] beats |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.384] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.321, +0.362] beats | +0.265 [+0.252, +0.281] beats |
| dense Hill of Towie 2025 (5,804) | A issued vs weather → fitted curve | MAE | +0.100 [+0.044, +0.140] beats | +0.087 [+0.041, +0.120] beats | +0.076 [+0.031, +0.110] beats | +0.068 [+0.025, +0.104] beats |
| dense Hill of Towie 2025 (5,804) | A issued vs weather → fitted curve | probabilistic score | +0.325 [+0.288, +0.354] beats | +0.317 [+0.287, +0.341] beats | +0.312 [+0.282, +0.335] beats | +0.312 [+0.281, +0.338] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs weather → fitted curve | MAE | +0.175 [+0.150, +0.199] beats | +0.149 [+0.126, +0.172] beats | +0.129 [+0.108, +0.151] beats | +0.058 [+0.048, +0.068] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs weather → fitted curve | probabilistic score | +0.376 [+0.359, +0.395] beats | +0.359 [+0.344, +0.375] beats | +0.345 [+0.331, +0.358] beats | +0.282 [+0.272, +0.291] beats |
| dense Hill of Towie 2025 (5,804) | C issued vs weather → fitted curve | MAE | −0.035 [−0.084, +0.006] tie | −0.040 [−0.078, −0.004] loses | −0.043 [−0.083, −0.005] loses | −0.023 [−0.067, +0.019] tie |
| dense Hill of Towie 2025 (5,804) | C issued vs weather → fitted curve | probabilistic score | +0.214 [+0.176, +0.247] beats | +0.209 [+0.177, +0.238] beats | +0.208 [+0.173, +0.240] beats | +0.217 [+0.178, +0.254] beats |
| dense Hill of Towie 2025 (5,804) | C mixed vs weather → fitted curve | MAE | +0.044 [+0.001, +0.085] beats | +0.037 [−0.002, +0.075] tie | +0.027 [−0.014, +0.064] tie | +0.012 [−0.028, +0.045] tie |
| dense Hill of Towie 2025 (5,804) | C mixed vs weather → fitted curve | probabilistic score | +0.279 [+0.246, +0.310] beats | +0.274 [+0.243, +0.304] beats | +0.266 [+0.234, +0.296] beats | +0.241 [+0.206, +0.267] beats |
| dense Hill of Towie 2025 (5,804) | B issued vs weather → fitted curve | MAE | −0.526 [−0.639, −0.410] loses | −0.582 [−0.692, −0.475] loses | −0.538 [−0.639, −0.436] loses | −0.274 [−0.353, −0.201] loses |
| dense Hill of Towie 2025 (5,804) | B issued vs weather → fitted curve | probabilistic score | −0.139 [−0.221, −0.057] loses | −0.169 [−0.243, −0.094] loses | −0.139 [−0.209, −0.069] loses | +0.057 [+0.004, +0.107] beats |
| dense Hill of Towie 2025 (5,804) | B mixed vs weather → fitted curve | MAE | −0.048 [−0.100, +0.007] tie | −0.068 [−0.106, −0.030] loses | −0.061 [−0.092, −0.028] loses | −0.018 [−0.046, +0.014] tie |
| dense Hill of Towie 2025 (5,804) | B mixed vs weather → fitted curve | probabilistic score | +0.198 [+0.152, +0.243] beats | +0.185 [+0.154, +0.215] beats | +0.190 [+0.164, +0.217] beats | +0.206 [+0.180, +0.232] beats |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs weather → fitted curve | MAE | +0.169 [+0.143, +0.195] beats | +0.143 [+0.119, +0.167] beats | +0.123 [+0.100, +0.145] beats | +0.050 [+0.039, +0.060] beats |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs weather → fitted curve | probabilistic score | +0.372 [+0.354, +0.391] beats | +0.352 [+0.336, +0.370] beats | +0.336 [+0.321, +0.352] beats | +0.262 [+0.252, +0.271] beats |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs weather → fitted curve | MAE | +0.060 [+0.026, +0.096] beats | +0.045 [+0.013, +0.079] beats | +0.032 [+0.003, +0.064] beats | +0.000 [−0.021, +0.023] tie |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs weather → fitted curve | probabilistic score | +0.287 [+0.259, +0.316] beats | +0.275 [+0.250, +0.302] beats | +0.262 [+0.241, +0.287] beats | +0.211 [+0.195, +0.229] beats |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs weather → fitted curve | MAE | −0.030 [−0.077, +0.023] tie | −0.050 [−0.083, −0.014] loses | −0.047 [−0.075, −0.017] loses | −0.021 [−0.048, +0.009] tie |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs weather → fitted curve | probabilistic score | +0.206 [+0.164, +0.249] beats | +0.190 [+0.162, +0.219] beats | +0.190 [+0.166, +0.215] beats | +0.186 [+0.163, +0.211] beats |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | MAE | +0.171 [+0.145, +0.197] beats | +0.144 [+0.120, +0.169] beats | +0.124 [+0.101, +0.146] beats | +0.050 [+0.039, +0.061] beats |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | probabilistic score | +0.373 [+0.355, +0.391] beats | +0.352 [+0.336, +0.370] beats | +0.337 [+0.321, +0.352] beats | +0.262 [+0.252, +0.272] beats |

### F: against the random-hour model of the same design (seed 0)

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| Hill of Towie 2025 (194) | A issued vs A seed 0, random hours | MAE | −0.111 [−0.242, −0.025] loses | −0.079 [−0.148, −0.029] loses | −0.072 [−0.137, −0.020] loses | +0.014 [−0.032, +0.052] tie |
| Hill of Towie 2025 (194) | A issued vs A seed 0, random hours | probabilistic score | −0.090 [−0.201, −0.015] loses | −0.060 [−0.122, −0.012] loses | −0.048 [−0.105, +0.000] tie | +0.065 [+0.023, +0.100] beats |
| Hill of Towie 2025 (194) | A mixed vs A seed 0, random hours | MAE | +0.005 [−0.002, +0.012] tie | +0.006 [+0.002, +0.011] beats | +0.006 [+0.002, +0.011] beats | +0.007 [+0.004, +0.011] beats |
| Hill of Towie 2025 (194) | A mixed vs A seed 0, random hours | probabilistic score | +0.009 [+0.002, +0.016] beats | +0.011 [+0.005, +0.017] beats | +0.012 [+0.007, +0.018] beats | +0.022 [+0.016, +0.028] beats |
| Hill of Towie 2025 (194) | C issued vs C seed 0, random hours | MAE | −0.091 [−0.168, −0.032] loses | −0.087 [−0.139, −0.044] loses | −0.078 [−0.134, −0.029] loses | −0.008 [−0.054, +0.034] tie |
| Hill of Towie 2025 (194) | C issued vs C seed 0, random hours | probabilistic score | −0.093 [−0.172, −0.033] loses | −0.088 [−0.147, −0.039] loses | −0.071 [−0.129, −0.022] loses | +0.023 [−0.026, +0.066] tie |
| Hill of Towie 2025 (194) | C mixed vs C seed 0, random hours | MAE | +0.015 [−0.017, +0.044] tie | +0.011 [−0.012, +0.034] tie | +0.004 [−0.019, +0.026] tie | +0.013 [−0.007, +0.033] tie |
| Hill of Towie 2025 (194) | C mixed vs C seed 0, random hours | probabilistic score | +0.014 [−0.015, +0.042] tie | +0.013 [−0.011, +0.036] tie | +0.006 [−0.020, +0.029] tie | +0.019 [−0.001, +0.040] tie |
| Hill of Towie 2025 (194) | B issued vs B seed 0, random hours | MAE | −0.463 [−0.580, −0.357] loses | −0.445 [−0.540, −0.351] loses | −0.439 [−0.538, −0.349] loses | −0.235 [−0.318, −0.162] loses |
| Hill of Towie 2025 (194) | B issued vs B seed 0, random hours | probabilistic score | −0.417 [−0.536, −0.318] loses | −0.385 [−0.478, −0.301] loses | −0.376 [−0.471, −0.289] loses | −0.150 [−0.228, −0.079] loses |
| Hill of Towie 2025 (194) | B mixed vs B seed 0, random hours | MAE | −0.027 [−0.048, −0.003] loses | −0.010 [−0.028, +0.008] tie | −0.010 [−0.025, +0.003] tie | +0.006 [−0.005, +0.019] tie |
| Hill of Towie 2025 (194) | B mixed vs B seed 0, random hours | probabilistic score | −0.013 [−0.035, +0.013] tie | +0.003 [−0.013, +0.022] tie | +0.004 [−0.011, +0.017] tie | +0.024 [+0.013, +0.038] beats |
| dense Hill of Towie 2025 (5,804) | A issued vs A seed 0, random hours | MAE | −0.082 [−0.155, −0.032] loses | −0.065 [−0.123, −0.020] loses | −0.053 [−0.108, −0.010] loses | +0.019 [−0.028, +0.061] tie |
| dense Hill of Towie 2025 (5,804) | A issued vs A seed 0, random hours | probabilistic score | −0.075 [−0.135, −0.026] loses | −0.053 [−0.104, −0.009] loses | −0.036 [−0.084, +0.006] tie | +0.068 [+0.022, +0.106] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs A seed 0, random hours | MAE | +0.007 [+0.003, +0.011] beats | +0.007 [+0.003, +0.011] beats | +0.007 [+0.004, +0.011] beats | +0.009 [+0.006, +0.012] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs A seed 0, random hours | probabilistic score | +0.007 [+0.002, +0.014] beats | +0.010 [+0.004, +0.016] beats | +0.013 [+0.007, +0.019] beats | +0.027 [+0.021, +0.033] beats |
| dense Hill of Towie 2025 (5,804) | C issued vs C seed 0, random hours | MAE | −0.101 [−0.161, −0.051] loses | −0.089 [−0.139, −0.044] loses | −0.077 [−0.130, −0.031] loses | −0.024 [−0.073, +0.020] tie |
| dense Hill of Towie 2025 (5,804) | C issued vs C seed 0, random hours | probabilistic score | −0.102 [−0.163, −0.048] loses | −0.091 [−0.146, −0.042] loses | −0.073 [−0.130, −0.024] loses | +0.008 [−0.044, +0.054] tie |
| dense Hill of Towie 2025 (5,804) | C mixed vs C seed 0, random hours | MAE | −0.017 [−0.054, +0.015] tie | −0.009 [−0.044, +0.019] tie | −0.006 [−0.043, +0.022] tie | +0.012 [−0.028, +0.042] tie |
| dense Hill of Towie 2025 (5,804) | C mixed vs C seed 0, random hours | probabilistic score | −0.011 [−0.046, +0.020] tie | −0.001 [−0.036, +0.027] tie | +0.006 [−0.033, +0.034] tie | +0.038 [−0.003, +0.069] tie |
| dense Hill of Towie 2025 (5,804) | B issued vs B seed 0, random hours | MAE | −0.482 [−0.599, −0.366] loses | −0.507 [−0.607, −0.410] loses | −0.470 [−0.564, −0.378] loses | −0.248 [−0.324, −0.178] loses |
| dense Hill of Towie 2025 (5,804) | B issued vs B seed 0, random hours | probabilistic score | −0.434 [−0.550, −0.325] loses | −0.444 [−0.538, −0.350] loses | −0.406 [−0.490, −0.318] loses | −0.158 [−0.226, −0.098] loses |
| dense Hill of Towie 2025 (5,804) | B mixed vs B seed 0, random hours | MAE | −0.018 [−0.033, −0.002] loses | −0.017 [−0.029, −0.005] loses | −0.013 [−0.023, −0.004] loses | +0.003 [−0.005, +0.011] tie |
| dense Hill of Towie 2025 (5,804) | B mixed vs B seed 0, random hours | probabilistic score | −0.010 [−0.024, +0.006] tie | −0.006 [−0.017, +0.004] tie | +0.000 [−0.008, +0.009] tie | +0.024 [+0.015, +0.035] beats |

### T: published WindFM, validation 2023 (9,762) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| published WindFM | 17.98 / 26.10 | 19.99 / 28.75 | 20.69 / 29.70 | 21.71 / 30.85 |
| published WindFM, median of 50, T 1 | 17.93 / 26.04 | 19.98 / 28.74 | 20.68 / 29.68 | 21.73 / 30.88 |
| published WindFM, mean of 50, T 1 | 18.24 / 24.66 | 20.08 / 26.86 | 20.73 / 27.63 | 21.81 / 28.65 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.64 / 26.04 | 19.80 / 29.44 | 20.79 / 31.10 | 21.99 / 32.89 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 17.58 / 25.17 | 19.46 / 27.97 | 20.17 / 29.12 | 21.11 / 30.29 |

### T: published WindFM, validation 2023 (9,762), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| published WindFM | 17.98 | 22.01 | 22.10 | 22.11 | 22.29 | 22.58 | 22.93 |
| published WindFM, median of 50, T 1 | 17.93 | 22.03 | 22.09 | 22.18 | 22.37 | 22.55 | 22.98 |
| published WindFM, mean of 50, T 1 | 18.24 | 21.92 | 22.02 | 22.20 | 22.44 | 22.70 | 23.14 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.64 | 21.96 | 22.78 | 23.17 | 22.99 | 22.80 | 22.58 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 17.58 | 21.34 | 21.60 | 21.62 | 21.63 | 21.88 | 22.11 |

### T: published WindFM, primary test (253) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| published WindFM | 18.14 / 26.26 | 21.16 / 30.18 | 22.00 / 31.37 | 22.43 / 31.52 |
| published WindFM, median of 50, T 1 | 18.28 / 26.91 | 21.72 / 31.04 | 22.60 / 32.22 | 22.74 / 31.92 |
| published WindFM, mean of 50, T 1 | 18.67 / 25.63 | 21.74 / 29.01 | 22.52 / 29.96 | 22.97 / 29.91 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.77 / 26.84 | 21.46 / 31.95 | 22.61 / 33.63 | 22.60 / 33.40 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.05 / 26.30 | 21.20 / 30.52 | 22.08 / 31.78 | 22.11 / 31.36 |

### T: published WindFM, primary test (253), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| published WindFM | 18.14 | 24.18 | 23.69 | 22.16 | 23.16 | 21.90 | 23.75 |
| published WindFM, median of 50, T 1 | 18.28 | 25.15 | 24.38 | 22.45 | 22.88 | 22.19 | 23.82 |
| published WindFM, mean of 50, T 1 | 18.67 | 24.80 | 24.07 | 22.56 | 22.75 | 22.89 | 25.06 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.77 | 25.15 | 24.90 | 23.66 | 22.75 | 21.21 | 22.79 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.05 | 24.35 | 23.83 | 22.19 | 22.54 | 21.14 | 22.69 |

### T: published WindFM, Hill of Towie 2025 (194) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| published WindFM | 19.33 / 27.23 | 20.84 / 29.00 | 21.70 / 30.34 | 22.64 / 31.62 |
| published WindFM, median of 50, T 1 | 18.99 / 27.79 | 21.47 / 30.95 | 22.27 / 32.02 | 22.76 / 32.35 |
| published WindFM, mean of 50, T 1 | 19.15 / 25.98 | 21.23 / 28.41 | 22.09 / 29.45 | 23.08 / 30.18 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 18.49 / 27.39 | 21.14 / 31.25 | 21.97 / 32.78 | 22.50 / 33.77 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.51 / 26.54 | 20.72 / 29.56 | 21.55 / 30.86 | 22.06 / 31.44 |

### T: published WindFM, Hill of Towie 2025 (194), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| published WindFM | 19.33 | 22.35 | 23.42 | 23.24 | 23.28 | 23.71 | 23.16 |
| published WindFM, median of 50, T 1 | 18.99 | 23.95 | 23.85 | 23.24 | 23.29 | 22.91 | 23.09 |
| published WindFM, mean of 50, T 1 | 19.15 | 23.31 | 23.81 | 23.27 | 23.61 | 24.23 | 24.14 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 18.49 | 23.78 | 23.63 | 23.55 | 23.24 | 22.59 | 22.19 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.51 | 22.94 | 23.20 | 22.69 | 22.52 | 22.35 | 22.19 |

### T: published WindFM, MAE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | MAE | −0.017 [−0.032, −0.003] loses | −0.005 [−0.021, +0.010] tie | −0.002 [−0.020, +0.014] tie | −0.003 [−0.027, +0.018] tie |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, mean of 50, T 1 | MAE | +0.033 [+0.007, +0.059] beats | +0.014 [−0.016, +0.045] tie | −0.003 [−0.038, +0.033] tie | −0.008 [−0.053, +0.036] tie |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, median of 50, T 1 | MAE | +0.016 [−0.005, +0.038] tie | +0.009 [−0.016, +0.035] tie | −0.005 [−0.032, +0.024] tie | −0.012 [−0.044, +0.022] tie |
| validation 2023 (9,762) | published WindFM, median of 50, T 1 vs published WindFM | MAE | +0.003 [−0.001, +0.007] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.002, +0.003] tie | −0.001 [−0.003, +0.001] tie |
| primary test (253) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | MAE | −0.021 [−0.062, +0.014] tie | −0.001 [−0.035, +0.030] tie | +0.004 [−0.028, +0.033] tie | −0.010 [−0.042, +0.020] tie |
| primary test (253) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, mean of 50, T 1 | MAE | +0.048 [−0.019, +0.116] tie | +0.013 [−0.043, +0.069] tie | −0.004 [−0.058, +0.050] tie | +0.016 [−0.042, +0.069] tie |
| primary test (253) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, median of 50, T 1 | MAE | +0.028 [−0.029, +0.078] tie | +0.012 [−0.032, +0.053] tie | −0.000 [−0.044, +0.041] tie | +0.006 [−0.030, +0.040] tie |
| primary test (253) | published WindFM, median of 50, T 1 vs published WindFM | MAE | −0.008 [−0.062, +0.039] tie | −0.026 [−0.059, +0.001] tie | −0.027 [−0.052, −0.002] loses | −0.014 [−0.029, +0.003] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | MAE | −0.008 [−0.049, +0.029] tie | +0.011 [−0.023, +0.044] tie | +0.008 [−0.028, +0.041] tie | −0.014 [−0.042, +0.014] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, mean of 50, T 1 | MAE | +0.035 [−0.012, +0.078] tie | +0.005 [−0.044, +0.052] tie | +0.006 [−0.045, +0.057] tie | +0.025 [−0.036, +0.092] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, median of 50, T 1 | MAE | +0.027 [−0.009, +0.058] tie | +0.016 [−0.013, +0.045] tie | +0.013 [−0.020, +0.049] tie | +0.012 [−0.033, +0.064] tie |
| Hill of Towie 2025 (194) | published WindFM, median of 50, T 1 vs published WindFM | MAE | +0.017 [−0.038, +0.076] tie | −0.031 [−0.065, +0.004] tie | −0.026 [−0.055, +0.001] tie | −0.005 [−0.025, +0.015] tie |

### T: published WindFM, RMSE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | RMSE | +0.053 [+0.044, +0.062] beats | +0.065 [+0.055, +0.074] beats | +0.069 [+0.059, +0.078] beats | +0.072 [+0.059, +0.084] beats |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, mean of 50, T 1 | RMSE | −0.021 [−0.034, −0.007] loses | −0.041 [−0.057, −0.025] loses | −0.054 [−0.072, −0.035] loses | −0.057 [−0.080, −0.035] loses |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, median of 50, T 1 | RMSE | +0.033 [+0.021, +0.046] beats | +0.027 [+0.013, +0.043] beats | +0.019 [+0.004, +0.036] beats | +0.019 [+0.002, +0.039] beats |
| primary test (253) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | RMSE | +0.048 [+0.022, +0.072] beats | +0.065 [+0.044, +0.083] beats | +0.070 [+0.049, +0.088] beats | +0.063 [+0.044, +0.079] beats |
| primary test (253) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, mean of 50, T 1 | RMSE | −0.026 [−0.067, +0.011] tie | −0.052 [−0.089, −0.020] loses | −0.061 [−0.096, −0.027] loses | −0.048 [−0.075, −0.019] loses |
| primary test (253) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, median of 50, T 1 | RMSE | +0.023 [−0.019, +0.056] tie | +0.017 [−0.021, +0.046] tie | +0.014 [−0.023, +0.044] tie | +0.018 [−0.001, +0.036] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | RMSE | +0.065 [+0.041, +0.086] beats | +0.082 [+0.064, +0.098] beats | +0.080 [+0.062, +0.095] beats | +0.067 [+0.051, +0.081] beats |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, mean of 50, T 1 | RMSE | −0.022 [−0.047, −0.001] loses | −0.040 [−0.063, −0.019] loses | −0.048 [−0.077, −0.019] loses | −0.042 [−0.074, −0.007] loses |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, median of 50, T 1 | RMSE | +0.045 [+0.021, +0.067] beats | +0.045 [+0.025, +0.066] beats | +0.036 [+0.012, +0.060] beats | +0.028 [+0.006, +0.053] beats |

### T: B, validation 2023 (9,762) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen B | 11.02 / 17.30 | 11.36 / 17.76 | 11.57 / 18.05 | 12.01 / 18.74 |
| B, median of 50, T 1 | 10.99 / 17.27 | 11.35 / 17.74 | 11.56 / 18.04 | 12.01 / 18.73 |
| B, mean of 50, T 1 | 11.07 / 16.80 | 11.39 / 17.21 | 11.57 / 17.47 | 11.94 / 18.06 |
| B, mean of 20, T 0.6, top-p 0.9 | 11.26 / 17.56 | 11.84 / 18.35 | 12.19 / 18.85 | 12.97 / 19.97 |
| B, mean of 20, T 0.9, top-p 0.9 | 11.13 / 17.17 | 11.54 / 17.74 | 11.79 / 18.11 | 12.31 / 18.90 |

### T: B, validation 2023 (9,762), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen B | 11.02 | 11.71 | 11.98 | 12.12 | 12.27 | 12.39 | 12.60 |
| B, median of 50, T 1 | 10.99 | 11.71 | 11.98 | 12.14 | 12.25 | 12.40 | 12.58 |
| B, mean of 50, T 1 | 11.07 | 11.71 | 11.92 | 12.04 | 12.12 | 12.26 | 12.43 |
| B, mean of 20, T 0.6, top-p 0.9 | 11.26 | 12.42 | 12.89 | 13.21 | 13.46 | 13.64 | 13.89 |
| B, mean of 20, T 0.9, top-p 0.9 | 11.13 | 11.95 | 12.30 | 12.46 | 12.63 | 12.76 | 12.97 |

### T: B, primary test (253) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen B | 10.74 / 16.55 | 11.81 / 18.26 | 12.68 / 19.60 | 15.79 / 23.80 |
| B, median of 50, T 1 | 10.83 / 16.64 | 11.88 / 18.34 | 12.72 / 19.61 | 15.81 / 23.81 |
| B, mean of 50, T 1 | 11.00 / 16.40 | 12.02 / 17.93 | 12.83 / 19.13 | 15.77 / 23.18 |
| B, mean of 20, T 0.6, top-p 0.9 | 10.68 / 16.48 | 12.05 / 18.50 | 13.07 / 19.94 | 15.74 / 23.69 |
| B, mean of 20, T 0.9, top-p 0.9 | 10.71 / 16.32 | 11.94 / 18.20 | 12.84 / 19.50 | 15.64 / 23.37 |

### T: B, primary test (253), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen B | 10.74 | 12.89 | 14.42 | 15.88 | 17.41 | 18.67 | 20.52 |
| B, median of 50, T 1 | 10.83 | 12.93 | 14.41 | 15.87 | 17.45 | 18.71 | 20.43 |
| B, mean of 50, T 1 | 11.00 | 13.03 | 14.46 | 15.74 | 17.33 | 18.62 | 20.23 |
| B, mean of 20, T 0.6, top-p 0.9 | 10.68 | 13.42 | 15.12 | 15.84 | 17.15 | 17.65 | 20.35 |
| B, mean of 20, T 0.9, top-p 0.9 | 10.71 | 13.17 | 14.62 | 15.58 | 17.05 | 18.25 | 20.11 |

### T: B, Hill of Towie 2025 (194) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen B | 12.95 / 21.06 | 13.88 / 21.91 | 14.21 / 22.10 | 17.26 / 26.05 |
| B, median of 50, T 1 | 12.86 / 20.98 | 13.85 / 21.91 | 14.18 / 22.13 | 17.28 / 26.10 |
| B, mean of 50, T 1 | 12.78 / 20.33 | 13.71 / 21.17 | 14.10 / 21.43 | 17.17 / 25.39 |
| B, mean of 20, T 0.6, top-p 0.9 | 12.83 / 20.79 | 13.85 / 21.64 | 14.29 / 21.93 | 17.08 / 25.57 |
| B, mean of 20, T 0.9, top-p 0.9 | 12.81 / 20.52 | 13.77 / 21.42 | 14.19 / 21.71 | 17.10 / 25.52 |

### T: B, Hill of Towie 2025 (194), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen B | 12.95 | 14.80 | 14.88 | 17.70 | 18.10 | 20.42 | 21.98 |
| B, median of 50, T 1 | 12.86 | 14.85 | 14.84 | 17.77 | 18.14 | 20.48 | 22.00 |
| B, mean of 50, T 1 | 12.78 | 14.65 | 14.87 | 17.56 | 18.04 | 20.32 | 21.94 |
| B, mean of 20, T 0.6, top-p 0.9 | 12.83 | 14.88 | 15.16 | 17.62 | 17.69 | 20.21 | 21.17 |
| B, mean of 20, T 0.9, top-p 0.9 | 12.81 | 14.74 | 15.02 | 17.52 | 17.86 | 20.27 | 21.45 |

### T: B, MAE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | B, mean of 50, T 1 vs B, median of 50, T 1 | MAE | −0.007 [−0.014, −0.000] loses | −0.003 [−0.010, +0.003] tie | −0.000 [−0.008, +0.007] tie | +0.006 [−0.002, +0.014] tie |
| validation 2023 (9,762) | B, mean of 20, T 0.6, top-p 0.9 vs B, mean of 50, T 1 | MAE | −0.017 [−0.028, −0.006] loses | −0.039 [−0.050, −0.027] loses | −0.054 [−0.066, −0.041] loses | −0.086 [−0.103, −0.069] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.6, top-p 0.9 vs B, median of 50, T 1 | MAE | −0.024 [−0.034, −0.015] loses | −0.043 [−0.053, −0.033] loses | −0.054 [−0.065, −0.044] loses | −0.080 [−0.094, −0.065] loses |
| validation 2023 (9,762) | B, median of 50, T 1 vs frozen B | MAE | +0.002 [−0.001, +0.005] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | B, mean of 50, T 1 vs B, median of 50, T 1 | MAE | −0.016 [−0.036, +0.002] tie | −0.012 [−0.026, +0.001] tie | −0.008 [−0.021, +0.004] tie | +0.002 [−0.005, +0.009] tie |
| primary test (253) | B, mean of 20, T 0.6, top-p 0.9 vs B, mean of 50, T 1 | MAE | +0.030 [−0.001, +0.059] tie | −0.003 [−0.030, +0.022] tie | −0.019 [−0.046, +0.007] tie | +0.002 [−0.018, +0.020] tie |
| primary test (253) | B, mean of 20, T 0.6, top-p 0.9 vs B, median of 50, T 1 | MAE | +0.014 [−0.012, +0.038] tie | −0.014 [−0.045, +0.009] tie | −0.028 [−0.057, −0.002] loses | +0.004 [−0.014, +0.019] tie |
| primary test (253) | B, median of 50, T 1 vs frozen B | MAE | −0.008 [−0.023, +0.005] tie | −0.006 [−0.018, +0.006] tie | −0.003 [−0.012, +0.005] tie | −0.001 [−0.007, +0.004] tie |
| Hill of Towie 2025 (194) | B, mean of 50, T 1 vs B, median of 50, T 1 | MAE | +0.006 [−0.006, +0.015] tie | +0.010 [+0.000, +0.018] beats | +0.006 [−0.003, +0.014] tie | +0.006 [+0.001, +0.012] beats |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.6, top-p 0.9 vs B, mean of 50, T 1 | MAE | −0.004 [−0.023, +0.015] tie | −0.010 [−0.029, +0.006] tie | −0.014 [−0.035, +0.006] tie | +0.005 [−0.013, +0.023] tie |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.6, top-p 0.9 vs B, median of 50, T 1 | MAE | +0.002 [−0.019, +0.023] tie | −0.000 [−0.020, +0.016] tie | −0.008 [−0.028, +0.011] tie | +0.011 [−0.004, +0.027] tie |
| Hill of Towie 2025 (194) | B, median of 50, T 1 vs frozen B | MAE | +0.007 [−0.006, +0.020] tie | +0.002 [−0.006, +0.009] tie | +0.002 [−0.004, +0.008] tie | −0.001 [−0.004, +0.003] tie |

### T: B, RMSE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | B, mean of 50, T 1 vs B, median of 50, T 1 | RMSE | +0.027 [+0.022, +0.033] beats | +0.030 [+0.024, +0.035] beats | +0.032 [+0.026, +0.037] beats | +0.036 [+0.030, +0.041] beats |
| validation 2023 (9,762) | B, mean of 20, T 0.9, top-p 0.9 vs B, mean of 50, T 1 | RMSE | −0.022 [−0.027, −0.017] loses | −0.030 [−0.036, −0.025] loses | −0.036 [−0.043, −0.030] loses | −0.046 [−0.055, −0.038] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.9, top-p 0.9 vs B, median of 50, T 1 | RMSE | +0.006 [+0.000, +0.011] beats | +0.000 [−0.006, +0.006] tie | −0.004 [−0.011, +0.003] tie | −0.009 [−0.017, −0.001] loses |
| primary test (253) | B, mean of 50, T 1 vs B, median of 50, T 1 | RMSE | +0.014 [−0.001, +0.028] tie | +0.022 [+0.012, +0.032] beats | +0.024 [+0.015, +0.033] beats | +0.026 [+0.022, +0.031] beats |
| primary test (253) | B, mean of 20, T 0.9, top-p 0.9 vs B, mean of 50, T 1 | RMSE | +0.005 [−0.018, +0.029] tie | −0.015 [−0.031, −0.000] loses | −0.019 [−0.035, −0.004] loses | −0.008 [−0.016, −0.001] loses |
| primary test (253) | B, mean of 20, T 0.9, top-p 0.9 vs B, median of 50, T 1 | RMSE | +0.019 [−0.003, +0.044] tie | +0.008 [−0.011, +0.023] tie | +0.006 [−0.012, +0.021] tie | +0.018 [+0.011, +0.025] beats |
| Hill of Towie 2025 (194) | B, mean of 50, T 1 vs B, median of 50, T 1 | RMSE | +0.031 [+0.023, +0.039] beats | +0.034 [+0.028, +0.040] beats | +0.032 [+0.026, +0.038] beats | +0.027 [+0.023, +0.031] beats |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.9, top-p 0.9 vs B, mean of 50, T 1 | RMSE | −0.010 [−0.021, −0.000] loses | −0.012 [−0.024, −0.001] loses | −0.013 [−0.026, −0.002] loses | −0.005 [−0.013, +0.003] tie |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.9, top-p 0.9 vs B, median of 50, T 1 | RMSE | +0.022 [+0.009, +0.032] beats | +0.022 [+0.010, +0.033] beats | +0.019 [+0.006, +0.030] beats | +0.022 [+0.014, +0.031] beats |

### T: B in each setting against A

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | frozen B vs frozen A | MAE | −0.259 [−0.327, −0.178] loses | −0.294 [−0.361, −0.220] loses | −0.314 [−0.385, −0.237] loses | −0.354 [−0.430, −0.279] loses |
| validation 2023 (9,762) | B, median of 50, T 1 vs frozen A | MAE | −0.256 [−0.324, −0.176] loses | −0.293 [−0.360, −0.218] loses | −0.313 [−0.384, −0.236] loses | −0.353 [−0.430, −0.278] loses |
| validation 2023 (9,762) | B, mean of 50, T 1 vs frozen A | MAE | −0.265 [−0.333, −0.184] loses | −0.297 [−0.363, −0.224] loses | −0.314 [−0.384, −0.239] loses | −0.345 [−0.419, −0.274] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.6, top-p 0.9 vs frozen A | MAE | −0.287 [−0.361, −0.198] loses | −0.348 [−0.424, −0.263] loses | −0.384 [−0.466, −0.298] loses | −0.462 [−0.551, −0.377] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.9, top-p 0.9 vs frozen A | MAE | −0.271 [−0.341, −0.189] loses | −0.314 [−0.384, −0.236] loses | −0.339 [−0.414, −0.259] loses | −0.388 [−0.468, −0.312] loses |
| primary test (253) | frozen B vs frozen A | MAE | −0.202 [−0.342, −0.066] loses | −0.206 [−0.292, −0.122] loses | −0.190 [−0.256, −0.126] loses | −0.050 [−0.082, −0.019] loses |
| primary test (253) | B, median of 50, T 1 vs frozen A | MAE | −0.212 [−0.353, −0.078] loses | −0.212 [−0.299, −0.128] loses | −0.194 [−0.260, −0.131] loses | −0.051 [−0.084, −0.020] loses |
| primary test (253) | B, mean of 50, T 1 vs frozen A | MAE | −0.232 [−0.376, −0.087] loses | −0.226 [−0.317, −0.135] loses | −0.204 [−0.273, −0.137] loses | −0.049 [−0.080, −0.019] loses |
| primary test (253) | B, mean of 20, T 0.6, top-p 0.9 vs frozen A | MAE | −0.195 [−0.342, −0.058] loses | −0.230 [−0.323, −0.138] loses | −0.227 [−0.302, −0.154] loses | −0.047 [−0.088, −0.011] loses |
| primary test (253) | B, mean of 20, T 0.9, top-p 0.9 vs frozen A | MAE | −0.199 [−0.333, −0.069] loses | −0.219 [−0.305, −0.131] loses | −0.204 [−0.277, −0.137] loses | −0.040 [−0.072, −0.010] loses |
| Hill of Towie 2025 (194) | frozen B vs frozen A | MAE | −0.189 [−0.272, −0.114] loses | −0.211 [−0.270, −0.161] loses | −0.179 [−0.224, −0.136] loses | −0.069 [−0.096, −0.042] loses |
| Hill of Towie 2025 (194) | B, median of 50, T 1 vs frozen A | MAE | −0.180 [−0.269, −0.100] loses | −0.208 [−0.265, −0.161] loses | −0.177 [−0.221, −0.132] loses | −0.070 [−0.099, −0.041] loses |
| Hill of Towie 2025 (194) | B, mean of 50, T 1 vs frozen A | MAE | −0.173 [−0.262, −0.093] loses | −0.196 [−0.256, −0.146] loses | −0.170 [−0.217, −0.122] loses | −0.063 [−0.090, −0.034] loses |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.6, top-p 0.9 vs frozen A | MAE | −0.178 [−0.272, −0.092] loses | −0.209 [−0.275, −0.155] loses | −0.186 [−0.240, −0.135] loses | −0.058 [−0.092, −0.024] loses |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.9, top-p 0.9 vs frozen A | MAE | −0.176 [−0.263, −0.097] loses | −0.201 [−0.259, −0.152] loses | −0.177 [−0.225, −0.131] loses | −0.059 [−0.088, −0.028] loses |

<!-- results of round 2: end -->
