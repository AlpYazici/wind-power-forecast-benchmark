# Supplementary experiments (post hoc)

**Everything on this page is post hoc.** The three experiments below were
designed after the 2024 and 2025 windows had been scored once (the twelve
`outputs/study/scores_<run>.json`, run at commit `1a8075e`) and after those
scores had been read. They are not part of [the protocol](study_protocol.md)
and do not change any of its verdicts: the success criterion, the method the
protocol's question picks and the confirmation rule stand as
[study.md](study.md) reports them. No frozen model, stored prediction or score
file of A, B, C or the baselines is changed, retrained, overwritten or
deleted.

## Plan (6 December 2026)

Written and committed before any supplementary model was trained.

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
    other weight are C1's. 53,587 parameters (C1: 52,275).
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

## Scope reduced (6 December 2026)

Written after part of the plan above had run and before any supplementary
model was scored. The plan above is kept as committed; this note says what
of it is carried out.

**What had run.** The prediction-path check (the frozen A2, B2 and C1 files
through the supplementary prediction code); the seed 0 reruns `S_A2_seed0`,
`S_B2_seed0` and `S_C1_seed0`; and `S_C1_seed1` and `S_C1_seed2`. Each of these
predicted its windows and has its record. Their weights and test predictions
have been compared with the frozen models' (forecasts against forecasts); none
has been scored against measured power.

**Interrupted.** Three runs were stopped during training, at the owner's
request, before any of them saved a model or a prediction: `S_B2_seed1`
(at about step 2,800 of 4,068), `S_C1_turbine` and `S_A2_seed1`. They are not
restarted and left no files.

**The owner reduced the scope.** The only further training is
`S_A2_no_turbine` (A2 without the turbine input, seed 0), as one process on
the CPU with at most 4 threads (the plan said 8) and nothing else running.
Not run, from the plan above:

- S1: A seeds 1 and 2 (`S_A2_seed1`, `S_A2_seed2`) and B seeds 1 and 2
  (`S_B2_seed1`, `S_B2_seed2`). Only C has three seeds (0, 1, 2).
- S2: C with a turbine embedding (`S_C1_turbine`). The code for it stays in
  `src/study/supplementary.py` unused.
- S3: all four models (`S_A2_issued`, `S_A2_mixed`, `S_C1_issued`,
  `S_C1_mixed`). The leakage guard's code stays unused.

**Scoring, revised.** Every trained supplementary model is scored, once, by
one run of `scripts/supplementary_score.py`, with `score()` and the block
bootstrap of `scripts/study_score.py` as planned. One file per set of
windows, `outputs/study/supplementary/scores_<split>.json` for the 253 primary
test windows (`test`), the 194 Hill of Towie 2025 windows (`confirmation`) and
the two dense grids (`test_dense`, `confirmation_dense`), replaces the S1, S2
and S3 files of the plan. Each holds frozen A, B, C and the forecast through
the fitted curve, `S_A2_no_turbine`, the seed 0 reruns that predicted those
windows (B's rerun: `test` and `confirmation` only) and C seeds 1 and 2;
frozen B is included on the dense grids too (its frozen dense predictions
exist). Reported on each set of windows:

- Equal inputs: B and C against `S_A2_no_turbine`, MAE and probabilistic
  score at 24, 48, 72 and 168 h, with the success criterion's intervals
  (97.5% for the 24 h MAE, 95% elsewhere) and its three conditions
  (descriptive); `S_A2_no_turbine` against frozen A and against the forecast
  through the fitted curve (the last comparison is added here); the order of
  the farm-averaged 24 h MAE of (A without turbine, C, B).
- Seeds: C seeds 1 and 2 against frozen A, frozen C and `S_A2_no_turbine`,
  with the success criterion against frozen A and against `S_A2_no_turbine`;
  C's three-seed values and spread of the farm-averaged MAE and probabilistic
  score at 24 h and 168 h, next to the gaps from A, A without turbine and B.
  With one seed for A and B, the spread of A and B is not measured.
- Reruns: each seed 0 rerun against its frozen model.

## S1 restored (6 December 2026)

Written while `S_A2_no_turbine` was training, before any supplementary model
was scored. The two notes above are kept as committed.

**The owner restored S1.** A2 seeds 1 and 2 (`S_A2_seed1`, `S_A2_seed2`) and
B2 seeds 1 and 2 (`S_B2_seed1`, `S_B2_seed2`) are trained as the plan says;
C1 seeds 1 and 2 were already trained. `S_A2_seed1` and `S_B2_seed1` start
again from the beginning (the interrupted runs left no files). Still not run:
C with a turbine embedding (`S_C1_turbine`, the second model of S2) and all
of S3.

**Runs.** At most two processes at any time, one on MPS and one on the CPU:
B on MPS, `S_B2_seed1` then `S_B2_seed2` (primary test and Hill of Towie 2025
windows only, as planned); A on the CPU with 4 threads, `S_A2_no_turbine`,
then `S_A2_seed1`, then `S_A2_seed2` (all four sets of windows).

**Scoring.** As in the note above, one file per set of windows, with A's and
B's seeds added:

- each seed 1 and 2 against its design's frozen model;
- the success criterion for B and for C, seed s, against A, seed s', for
  each of the nine pairings of s and s' in {0, 1, 2} (s = s' = 0 is the
  frozen result), and against `S_A2_no_turbine`;
- per design, the three seeds' farm-averaged MAE and probabilistic score at
  24 h and 168 h, their spread, and the gaps between designs' seed ranges.

On the two dense grids only A and C have seeds 1 and 2.

## Runs moved to a Linux server (6 December 2026)

Written after the laptop runs were stopped, before any supplementary model
was scored. The notes above are kept as committed.

**No more training on the laptop.** The owner stopped all training on the
laptop (Apple silicon, MPS) for good; `S_A2_seed1` and `S_B2_seed2` were
stopped during training and left no files. The supplementary models are
trained on a Linux server with an NVIDIA GPU (32 CPU cores, 52 GB RAM, 96 GB
GPU memory), which the owner runs by hand from one entry point,
`scripts/supplementary_server.py`.

**Retrained on the server**, each by its frozen design's own code and chosen
configuration, with seeds 0, 1 and 2 (12 trainings):

- S1: A2, B2 and C1 (`S_srv_A2_seed<k>`, `S_srv_B2_seed<k>`,
  `S_srv_C1_seed<k>`); B on the GPU (CUDA), A and C on the CPU.
- S2a: A2 without the turbine input (`S_srv_A2_no_turbine_seed<k>`).

Seed 0 is retrained so that all seeds of a design come from one machine. The
frozen models were trained on the laptop; the server's seed 0 is reported
next to its frozen model as a comparison of hardware, not as another seed.
Not run: C with a turbine embedding and all of S3 (their code stays, outside
the default run).

**Laptop runs kept, not mixed.** The laptop's completed supplementary models
(`S_A2_seed0`, `S_B2_seed0`, `S_C1_seed0`, `S_C1_seed1`, `S_C1_seed2`,
`S_A2_no_turbine`, `S_B2_seed1`) keep their records in
`outputs/study/supplementary/`, labelled as laptop runs, with the seed 0
check (`seed0_check.json`). They are not scored and do not enter the server's
tables. The server's models have their own names (`S_srv_`), model directory
(`models/study/supplementary/server/`) and record directory
(`outputs/study/supplementary/server/`), so neither set overwrites the other.

**Scoring** as in the notes above, on the server's models only: B and C, each
seed, against A, each seed, and against A without turbine, each seed, under
the success criterion (97.5% interval for the 24 h MAE, 95% elsewhere); each
design's seed spread next to the gaps between designs; the server's seed 0
against the frozen model. Every model on the primary test and Hill of Towie
2025 windows, A and C also on the two dense grids. Before scoring, every
record is checked against its model and prediction files (MD5). Records
cannot be committed between training and scoring on the server; they come
back with the score files, which list each record's MD5, and are committed
here together.

## The server run: inputs, commands, outputs (6 December 2026)

Written with the code, before the server run.

**Inputs.** A git clone of branch `study-supplementary` (the study's freeze
guard and every record's provenance read git) with the files of the `WindFM`
submodule, and these git-ignored files at the same paths from the
repository root:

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

Packages: `requirements-lock.txt` (Python 3.12). The first step lists any
installed version that differs.

**Commands**, from the repository root:

```bash
# a few minutes: the whole chain on tiny models and a handful of windows
python scripts/supplementary_server.py --smoke --device cuda --threads 4 --cpu_jobs 2
# the run; repeated as it is after an interruption
python scripts/supplementary_server.py --device cuda --threads 8 --cpu_jobs 3
```

The run checks its inputs, trains the 12 models (B on the GPU one after
another; A, A without turbine and C on the CPU three at a time, alongside;
8 threads each), compares seed 0 with the frozen models, scores, and writes
the tables into the results section below. A model whose record exists is
not trained again.

**Outputs.** Models in `models/study/supplementary/server/`; predictions in
the store under `S_srv_*`; records, `seed0_check.json`, the score files
`scores_<split>.json`, `tables.md` and the logs in
`outputs/study/supplementary/server/`.

**A test overwrote two laptop models.** While this code was written, a unit
test that trains tiny C models saved them in `models/study/supplementary/`
instead of a temporary directory (its redirection no longer applied after a
change) and overwrote the laptop's `S_C1_seed0.pt` and `S_C1_seed1.pt`. Both
files were deleted; their records and predictions are unchanged.
`S_C1_seed0`'s weights equalled the frozen C1's (`seed0_check.json`, written
before); `S_C1_seed1`'s weights are lost. Neither model enters any table. The
tests now redirect every set's model directory, and the training script
refuses to overwrite a supplementary model file.
