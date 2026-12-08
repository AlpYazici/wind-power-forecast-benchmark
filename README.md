# Wind power forecast benchmark: a wind turbine's hourly power from an issued weather forecast

<!-- check_doc_numbers: start -->
This study asked whether a transformer, a type of neural network, forecasts a
wind turbine's hourly power for the next day more accurately than gradient
boosting, a widely used machine-learning method, when each reads a weather
forecast issued in advance and the turbine's recent measurements; only
gradient boosting is also told which turbine it forecasts. Neither of the two
transformers tried beat it: on the primary test set, 253 forecasts made in
2024 at three wind farms in Great Britain, gradient boosting had a mean
absolute error of 8.9% of the turbine's rated power over the first 24 h (the
three farms weighted equally), against 10.4% for a small transformer, 10.7%
for the fine-tuned WindFM and 10.9% for the weather forecast put through a
fitted power curve. Gradient boosting also came first on the second-year test
set (Hill of Towie in 2025) and on the daily test sets, and the rules of the
comparison were committed to the project's version history before any model
was trained. A check made after scoring found that part of the small
transformer's gap is an artefact of the test layout: in training it had
learned to recognise each turbine from the fixed hour at which its forecasts
started, and the test used other hours. Retrained after scoring with start
hours that do not identify the turbine, it lost less, but still lost
([the second round of post hoc models](docs/supplementary.md#round-2-start-hours-sampling-settings-and-issued-forecasts)).
<!-- check_doc_numbers: end -->

The paper is [paper/paper.pdf](paper/paper.pdf) (source:
[paper/paper.tex](paper/paper.tex)). Every result table of the study is in
[docs/study.md](docs/study.md), its rules in
[docs/study_protocol.md](docs/study_protocol.md). The sections below give the
result, the methods, how to check the work and rerun it, and the earlier
benchmark of published WindFM that led to the study.

## Results

<!-- check_doc_numbers: start -->
The methods were scored on the 2024 and 2025 windows once, by one script,
executed once after every method was frozen, which scored the baselines with
them; its output is committed unchanged ([docs/study.md](docs/study.md), from
the files under [`outputs/study/`](outputs/study/)). The naive baselines, the
library power curve and published WindFM had been scored before
on the 74 Kelmarsh and Penmanshiel windows of 2024, by the benchmark and, for
the baselines, by a check of the study's scorer. Day-ahead MAE on the 253
primary test windows of 2024, % of rated power; the farm average weights the
farms equally. The library and fitted power curves put the issued forecast's
hub-height wind through the turbine model's catalogue curve or through a curve
fitted to each farm ([Questions, data and methods](#questions-data-and-methods)):

| Method | Hill of Towie | Kelmarsh | Penmanshiel | Farm average |
|---|---|---|---|---|
| persistence | 18.2% | 16.8% | 20.1% | 18.4% |
| climatology (mean) | 21.9% | 23.2% | 27.4% | 24.2% |
| climatological distribution | 21.2% | 20.5% | 24.2% | 22.0% |
| blend | 17.2% | 17.8% | 20.8% | 18.6% |
| library power curve | 12.5% | 10.6% | 14.0% | 12.4% |
| fitted power curve | 12.7% | 8.9% | 11.0% | 10.9% |
| published WindFM | 17.9% | 15.9% | 20.7% | 18.1% |
| gradient boosting (A) | 10.7% | 7.2% | 8.9% | 8.9% |
| gradient boosting without history | 10.9% | 7.5% | 8.9% | 9.1% |
| fine-tuned WindFM (B) | 12.8% | 8.6% | 10.7% | 10.7% |
| small transformer (C) | 12.6% | 8.4% | 10.2% | 10.4% |

**Neither transformer beats gradient boosting.** The fine-tuned WindFM's 24 h
MAE skill against gradient boosting is −0.202 (97.5% interval −0.342 to
−0.066) and the small transformer's −0.163 (−0.226 to −0.112); both also lose
to it at 48, 72 and 168 h and on the probabilistic score at every horizon. For
the small transformer the size of the loss is partly an artefact of the start
hours (below). Gradient boosting beats the fitted power curve by +0.178 (95% interval
+0.129 to +0.228) over the first 24 h, and the result held at Hill of Towie
in 2025 (+0.143, +0.106 to +0.186); by forecast day its lead is a short-range
one (below). Without site measurements, only gradient boosting's variant beats
the library power curve on a farm it was not trained on (+0.131, +0.091 to
+0.170), but only Kelmarsh is a clean test of this: at Hill of Towie the
library curve is fitted to that farm's own data, and at Penmanshiel it is a
generic placeholder. The pre-specified rolling recalibration made the
forecasts worse. Every table, the verdicts with their intervals, and what the
results do and do not show are in [docs/study.md](docs/study.md).

**Checks added after scoring (post hoc).** None was in the plan of the
scoring; they describe the planned results and do not replace them
([docs/study.md](docs/study.md#checks-added-after-scoring-post-hoc)).

- *Start hours.* Each turbine always started its forecasts at the same hour
  of the day, and in training these hours told the turbines of a farm apart;
  the test mostly used other hours. The small transformer, which is not told
  the turbine, had learned to recognise it from the hour. Run again on the
  2023 validation turbines with the daily test sets' start hour (00 UTC), its
  day-ahead MAE rose from 9.08% to 9.59%, while gradient boosting's stayed
  between 8.78% and 8.82%. If that effect carries over to 2024, which is an
  assumption, it is about half of the small transformer's day-ahead gap to
  gradient boosting (52% of 0.89 points on the daily 2024 set, 49% of 1.46 on
  the primary set). Retrained after scoring with random start hours
  ([second round](docs/supplementary.md#round-2-start-hours-sampling-settings-and-issued-forecasts)),
  the small transformer's day-ahead MAE on the primary set was 9.9% to 10.0%
  over three seeds, and its gap to gradient boosting shrank by a quarter to a
  third (0.52 of 1.54 points; 0.24 of 0.88 on the daily 2024 set), less than
  that estimate; also given the turbine (9.2% to 9.4%), it met the success
  criterion in no pairing of seeds on any test set.
- *Seeds and the turbine's identity.* Each method was retrained on another
  machine with three seeds, and gradient boosting also without the turbine's
  identity ([docs/supplementary.md](docs/supplementary.md)). Each retrained
  transformer was paired with each retrained gradient boosting, 9 pairings per
  transformer, and again with each one without the turbine; no pairing met the
  success criterion. Gradient boosting without the turbine's identity
  (day-ahead MAE 9.3%) still came before both transformers in every seed;
  without it gradient boosting lost 18% to 33% of its day-ahead lead over them,
  and what the fine-tuned WindFM would gain from being given the identity was
  not tested (the small transformer: above). The original fine-tuned WindFM's
  day-ahead MAE, 10.7%, was below that of each retrained one (10.8% to 11.0%)
  on the primary windows.
- *WindFM's sampling settings.* Sampled again after scoring with the WindFM
  paper's settings (the mean of 20 samples at temperature 0.6 for the MAE and
  temperature 0.9 for the RMSE, top-p 0.9) beside the median of 50 samples at
  temperature 1 drawn again, neither WindFM's MAE fell by more than 3.5% at
  any horizon (4.3% against the forecasts the study scored); on the validation
  windows the mean of the samples lowered their RMSE by 3% to 7%, and the
  fine-tuned WindFM still lost to gradient boosting on the MAE in every
  setting.
- *Training on issued forecasts.* Trained after scoring, with one seed, on the
  issued forecasts of the 7,633 daily windows of 2024, the test year, and
  tested on the daily 2025 set at Hill of Towie, gradient boosting had a higher
  MAE than when trained on the analysis on days 1 to 4 and a lower one on days 5 to 7
  (day 7: 19.9% against 22.3%), and 88% of its day-7 hours lay at or below its
  95% quantile, against 70%. Trained this way or on both kinds of weather, it
  had a lower MAE than both transformers trained the same way.
- *Late forecast days and RMSE.* Over forecast days 5 to 7 together, gradient
  boosting's MAE was higher than the fitted power curve's by +0.49 points on
  the primary test set (95% interval +0.12 to +0.87), but not at Hill of Towie
  in 2025 (−0.07; −0.53 to +0.32); on those days it and the fine-tuned WindFM
  cannot be told apart (+0.44; −0.37 to +1.16). These intervals are not
  corrected for looking at seven days. On the RMSE, which the protocol also
  names but the planned write-up did not report, gradient boosting lost to the
  fitted power curve over 168 h (−0.024; −0.036 to −0.012).
- *Whole farms.* Summed over the turbines of a farm, the errors were lower
  and the order of the three methods the same: on the daily 2024 set the
  farm's day-ahead MAE was 8.3% for gradient boosting, 9.0% for the small
  transformer and 9.9% for the fine-tuned WindFM.
<!-- check_doc_numbers: end -->

## Questions, data and methods

The benchmark of published WindFM ([docs/benchmark.md](docs/benchmark.md),
summarised [below](#what-was-measured-before-the-study)) gave WindFM a
turbine's measured history and nothing else. WindFM did not beat a
persistence-to-climatology blend, and at the two farms with an archived
weather forecast, that forecast put through a power curve beat WindFM at
every horizon. The study therefore gives its models the issued forecast. Its
rules are in [docs/study_protocol.md](docs/study_protocol.md).

- **Primary question**, in the protocol's words: "Does a transformer that
  reads the issued forecast and the turbine's measured history (design B or C)
  have a lower day-ahead error than gradient boosting given the same
  information (design A)?" Design A is gradient boosting, B the fine-tuned
  WindFM and C the small transformer. As built, they did not get the same
  information: only gradient boosting is told which turbine it forecasts, it
  reads three summaries of the measured history where the transformers read
  all 240 hours, and only it reads weather from before the forecast start. In
  training, the small transformer could also work out the turbine from the
  hour at which its forecasts started (post hoc finding, above).
- **Secondary questions.** Do these models beat the forecast through a power
  curve and the naive baselines? How do they compare at 48, 72 and 168 h and
  on a probabilistic score? Does the ranking hold at Hill of Towie in 2025?
  Can a variant without the turbine's identity and measured history, trained
  on two farms, beat the forecast through the turbine model's catalogue power
  curve at the third?

**Data.** Hourly means of the 10-minute SCADA records (the turbines' own
logs of power, wind speed, direction and temperature) of Hill of Towie (21
Siemens SWT-2.3-VS-82, 2017–2025), Kelmarsh (6 Senvion MM92, 2017–2024) and
Penmanshiel (Senvion MM82; 14 turbines to 2022, T11–T15 from 2023), all open
Zenodo records. Weather comes from Open-Meteo: ECMWF IFS HRES 9 km, the
high-resolution global model of the European Centre for Medium-Range Weather
Forecasts, at each farm's centroid. Training and validation use its analysis
(its best estimate of the weather that happened); each test window uses the
newest run of the model issued at least 7 h before the window's origin that
covers all 168 forecast hours.

**Windows and test sets.** A window is one forecast: one turbine and one
forecast origin (the hour the forecast is made), with 240 h of history and
168 h of target. Training is 2017–2022 and validation 2023, with an origin
every 24 h. The primary test set is the 2024 windows of all three farms that
have an issued run (253 windows); the second-year test set (the protocol's
confirmation set) is Hill of Towie in 2025 (194 windows). The daily test sets
(the protocol's dense grids), one window a day per turbine starting at
00 UTC, are secondary; they hold every Kelmarsh and
Penmanshiel primary window and some of Hill of Towie's, so they are not
independent of the primary set. Each turbine's training and validation
windows start at a fixed hour of the day, which differs between the turbines
of a farm; in the test most turbines start at other hours (post hoc finding,
[above](#results)).
The window counts and rules are in
[docs/data.md](docs/data.md#window-index) and the protocol.

**Methods compared.**

| Method | Reads | Output |
|---|---|---|
| gradient boosting (A) | the forecast's hub-height wind, direction, shear and density; the forecast through the fitted curve from 3 h before to 3 h after the hour; lead time, hour, month; recent power and recent forecast bias; the turbine's identity (only gradient boosting is told it) | 19 quantiles |
| fine-tuned WindFM (B): published WindFM with a forecast input | 240 h of SCADA; the forecast added at each of the 168 forecast positions through a zero-initialised linear layer | 50 samples |
| small transformer (C), trained from scratch | an encoder of the 240 h of history and one query per forecast hour carrying that hour's forecast; not told the turbine, but in training it could infer it from the start hour, and did (post hoc finding) | 19 quantiles of the error left by the forecast through the fitted curve |
| Baselines | persistence (the last measured power, repeated); the turbine's mean power over the year before (climatology) and its distribution; the persistence-to-climatology blend; the issued forecast's hub-height wind through the turbine model's catalogue curve (the library power curve) and through a curve fitted per farm on 2017–2022 (the fitted power curve); published WindFM on measured history | |

Each design has at most three configurations, listed in its script before
the first is validated and chosen on the 2023 validation windows. Each also
has a variant for a farm the model has not seen, without site
measurements, trained on two farms and scored on the third.

**Scoring.** Errors are in % of rated power, as MAE (mean absolute error) and
RMSE (root mean squared error) over forecast hours 1 to h for h = 24, 48, 72
and 168, and as a probabilistic score (twice the mean pinball loss over the
quantiles 5%, 10%, …, 95%), which rewards a band of the right width. The
primary metric is the MAE over hours 1–24 on the primary test set, the three
farms weighted equally. The skill of X against Y is 1 − error(X) / error(Y):
positive when X's error is lower, and −0.202 means 20.2% higher. Intervals
come from a block bootstrap of 14-day blocks of origins. B or C *beats* A
only if its day-ahead MAE skill against A has a 97.5% interval above 0 and it
loses neither at longer horizons nor on the probabilistic score. Every result
is reported raw, which decides, and after a rolling recalibration that uses
only data from before each origin. The exact rules, the leakage guards and
the dated amendments are in the protocol.

## How to check this work

- **The protocol came first.** `git log --follow docs/study_protocol.md`
  shows the commit that added it. It was committed to the project's own git
  history before any model of the study was trained; it was not deposited
  with an external registry, the repository was not public at the time, and
  git does not check the times that commits record. Design A's frozen
  configuration records as `trained_at_commit` the commit that was HEAD when
  its training ended, a descendant of the protocol's commit. That commit was
  made during the training, so it dates the end of training, not its start.
  Every later change to the protocol is listed under its
  [Changes](docs/study_protocol.md#changes), with its date and reason.
- **Commit identifiers.** Before publication the history was rewritten once
  (a third-party PDF removed from every commit, five early commits combined,
  the author's address unified): every commit's identifier changed, but apart
  from that PDF no commit of the study changed in content, message or date.
  The documents and records name commits by their original identifiers;
  [docs/commit_map.md](docs/commit_map.md) gives the published identifier of
  each, and `git show original/<identifier>` shows it.
- **What had been scored before.** No design of the study has a recorded
  score on 2024 or 2025 from before the one scoring. The benchmark had already
  scored published WindFM, the naive baselines and the library power curve on the Kelmarsh and Penmanshiel windows of 2024, and a check
  of the study's scorer scored those baselines on them again.
- **Frozen configurations.** A design is frozen by committing
  `outputs/study/frozen/<design>.json`: the chosen configuration, its
  hyperparameters, the MD5 of every model file and every training input, and
  the training command and commit. `git log` on that file shows when the
  freeze happened.
- **The score-once guard.** The prediction store
  (`src/study/predictions.py`, `require_frozen`) refuses 2024 and 2025
  predictions of a trained design unless its frozen file is committed,
  unchanged since that commit, and lists exactly the model files used;
  `tests/test_study_predictions.py` checks the refusals. That the 2024 and
  2025 windows are scored only once rests on a simpler check:
  `scripts/study_score_once.py` refuses to start if any of its twelve score
  files exists. `scripts/study_score.py --split test` has no such check,
  though it applies the freeze guard to the designs.
- **Provenance.** Every report under `outputs/study/` records the command,
  the git commit and the MD5 of every input and output of its step. A rebuilt
  wind-farm file, hourly table, window index or prediction file can be
  checked against the one the study used by its MD5; a weather answer or a
  trained model file cannot, because its bytes differ even when its content
  is the same; for the weather, a checksum of the hourly values alone is
  recorded (post hoc; [Did my rerun match?](#did-my-rerun-match)). Each result file
  of the benchmark records the command that produced it.
- **Names in the result files and in the protocol are those of their date.**
  A result file records its command and, for the study, its commit, with the
  script, module and folder names of that time, and the protocol's original
  text uses the names of its date. Several were renamed in later commits
  (`outputs/evaluation/` became `outputs/benchmark/`, and the protocol's
  `evaluation.md` became [docs/benchmark.md](docs/benchmark.md), for
  example); no result file's content changed. The old → new map is the
  protocol's Changes entry [6 December 2026: files renamed after
  scoring](docs/study_protocol.md#6-december-2026-files-renamed-after-scoring).
- **Numbers traced.** `make check` (`scripts/check_doc_numbers.py`) rebuilds
  the numbers in the checked parts of this README, docs/benchmark.md and
  docs/study.md from the stored result files, or matches them to a setting of
  the protocol, and checks that the result tables of docs/supplementary.md
  are those rebuilt from the post hoc score files. The numbers of the post hoc
  checks are computed by the paper's own script (`paper/make_numbers.py`)
  from the same records, so the documents and the paper quote the same
  values. It exits with status 1 if a number cannot be traced.
- **Tests.** `make test` (`python -m pytest`) runs the test suite on
  synthetic data and fakes: no network, no model weights and no downloaded
  data are needed. It covers the loaders, the window rules and leakage
  guards, the baselines, the scorer, the prediction store and its guard, and
  the document checks above.

## Quick start

**What it takes.**

- Python 3.12 or newer, tested with 3.12.13. The exact versions in
  `requirements-lock.txt` do not install on Python 3.11 (numpy 2.5.5 needs
  3.12).
- About 2 GB of disk for the Python packages and the WindFM weights. The
  full study needs about 34 GB more: 23.1 GB of wind-farm files, 9.8 GB of
  stored forecasts, 1.2 GB of trained models, and about 0.2 GB of weather
  answers, hourly tables and window index. The second post hoc round
  ([docs/supplementary.md](docs/supplementary.md)) adds 14.0 GB of forecasts
  and 0.7 GB of models.
- Time: the durations recorded under `outputs/study/` for the model steps add
  up to about 13 hours (gradient boosting 2.1 h, published WindFM 2.0 h, the
  fine-tuned WindFM 6.9 h with its sampler check, the small transformer
  2.2 h). The 23.1 GB download and the weather requests (at least 1,488, one
  second apart) come on top and were not timed.
- Hardware: the study ran on an Apple M5 Pro laptop (18 CPU cores, 48 GB of
  memory), with published WindFM and the fine-tuned WindFM on its graphics
  processor (`--device mps`); peak memory use was not recorded. Those scripts
  also take `--device cpu` or `--device cuda` (`make DEVICE=cuda ...`; the
  Makefile's default is `mps`), but samples drawn on another device come from
  another random stream. The
  post hoc retraining (`make supplementary`, `make supplementary2`) was run on
  a Linux machine with an NVIDIA graphics card (CUDA).
- `make paper` also needs a LaTeX installation with `latexmk`.

### 1. Get the code

```bash
git clone --recurse-submodules https://github.com/AlpYazici/wind-power-forecast-benchmark
cd wind-power-forecast-benchmark
```

The WindFM model code is the git submodule `WindFM/` (WindFM's own
repository at commit `f0fc5ec`). If that folder is empty, as in a download
made without git, run `git submodule update --init` in a clone, or put
WindFM's code at that commit there: the tests and the number check need it.

### 2. Install the Python packages

In a separate environment, for example:

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-lock.txt   # the exact versions the study used
pip install -r requirements-dev.txt    # pytest, for the tests
```

`requirements.txt` lists the same packages with looser versions, for use
beyond reproducing the study.

### 3. Check the stored results (no data needed)

```bash
make test    # the test suite on synthetic data and fakes
make check   # every number of the checked passages traced to a stored result
```

`make check` takes seconds and `make test` a minute or two; neither needs
data, weights or a network connection. `make test` shows that the loaders, window rules, leakage guards,
baselines, scorer and prediction store behave as the documents say;
`make check` shows that the numbers quoted in this README, docs/benchmark.md,
docs/study.md and the result tables of docs/supplementary.md are those of
the committed result files. `make` runs `python`; `make test PYTHON=python3.12`
chooses another interpreter.

### 4. Download the model weights

The WindFM weights are not in the repository and are needed only to run
WindFM. Download them from Hugging Face with the `hf` command, which the
packages of step 2 install (older versions of `huggingface_hub` name it
`huggingface-cli`):

```bash
mkdir -p models/windfm models/windfm-tokenizer

# Model (~16 MB)
hf download NeoQuasar/WindFM --local-dir models/windfm

# Tokenizer (~15 MB)
hf download NeoQuasar/WindFM-Tokenizer --local-dir models/windfm-tokenizer

# The study's scripts record the MD5 of every entry of these folders;
# remove the download cache that newer versions of hf leave in them
rm -rf models/windfm/.cache models/windfm-tokenizer/.cache
```

The revision the study used was not recorded, so the command cannot pin one.
[`outputs/study/published_windfm.json`](outputs/study/published_windfm.json)
records the MD5 of every weight file the study used (`inputs_md5`);
`md5sum models/windfm*/*` (`md5 -r` on macOS) shows whether a download
matches, and `hf download` takes `--revision <commit>` to fetch a given
revision.

### 5. The data and the full rerun

[Reproduce the study](#reproduce-the-study) lists every step, from the
download of the wind-farm files to the tables, and
[Did my rerun match?](#did-my-rerun-match) says how to compare a rerun with
the committed results.

## Did my rerun match?

A rerun writes over the committed records. Every step of
[Reproduce the study](#reproduce-the-study) writes its report to
`outputs/study/` (the scripts take no other output folder), its predictions
to `data/study/processed/predictions/` and its models to `models/study/`. To
keep the committed records for comparison, rerun in a second clone of the
repository, into which the git-ignored `data/` and `models/` folders can be
copied or linked, and then, from the first clone:

```bash
python scripts/compare_rerun.py ../second-clone/outputs/study
```

It scores nothing. It compares the MD5s that the two sets of records give
for the same files, and the errors and verdicts of score files of the same
name, prints what differs, and exits with status 1 if a file that should
match does not or a verdict changed. If you rerun in this clone instead,
`git status` lists the records that changed; copy `outputs/study/` elsewhere
to compare it, and `git restore outputs/` brings back the committed files.
The one scoring (`make score`) refuses to start while any of its twelve score
files exists, so delete them in the second clone first
(`rm outputs/study/scores_{test,confirmation,app_test}*.json`); a retrained
design must also be frozen again there, by committing its new frozen file,
before the prediction store accepts its 2024 and 2025 predictions.

<!-- check_doc_numbers: start -->
**Must match exactly, by MD5.**

- The wind-farm files: `scripts/download_data.py` checks each against the
  MD5 that Zenodo publishes.
- The hourly tables and the window index (`hourly_tables.json`,
  `windows.json`), built with the package versions of
  `requirements-lock.txt`.
- The published WindFM weights (`published_windfm.json`).
- The prediction files of the baselines, and those of any design predicted
  from its frozen model files (from the archive of
  [docs/archive.md](docs/archive.md), for example).
- Every number of a score file computed from the same prediction files.
  Scored again on the Linux server of the post hoc experiments, the frozen
  designs' stored predictions gave the study's errors exactly (`frozen_as_scored` in
  `outputs/study/supplementary/server/scores_<set>.json`).

Some retrainings also reproduced their forecasts exactly: on the laptop that
trained the frozen models, A and C retrained with seed 0 gave prediction
files with the same MD5 as the frozen A and C, and A without the turbine's
identity, trained with seed 0 on the laptop and on the Linux server, gave the
same model file and the same prediction files on both
([`seed0_check.json`](outputs/study/supplementary/seed0_check.json) and the
models' records under
[`outputs/study/supplementary/`](outputs/study/supplementary/)).

**Cannot match by MD5; compare their content instead.**

- Weather answers (`data/open_meteo/raw/`). Each answer states how long
  Open-Meteo took to compute it (`generationtime_ms`), which differs on every
  request, so a fresh download never has the MD5 recorded in `weather.json`,
  even when every weather value is the same. A checksum of the hourly values
  alone is recorded instead (post hoc,
  `outputs/study/posthoc/weather_values.json`), and
  `python scripts/posthoc_weather_values.py --compare DIR` compares a fresh
  download with it; the archive holds the answers the study used. Open-Meteo
  may also have revised its archive since.
- Trained model files. A pickled gradient-boosting file differs in its bytes
  even when its model is the same: A retrained with seed 0 on the laptop had
  all 11,400 trees identical to the frozen model and a different MD5. The small transformer's saved files differ in the same way. Compare their
  prediction files.

**Matches only approximately: models trained again.** Training again does
not give the same models. When the three frozen models, trained on the
laptop, were trained again with seed 0 on the Linux server
([docs/supplementary.md](docs/supplementary.md)), the day-ahead MAE, farm
average, moved by up to 0.03 percentage points of rated power for gradient
boosting (A), 0.03 for the small transformer (C) and 0.20 for the fine-tuned
WindFM (B), over the primary, second-year and daily test sets; any
farm-averaged error at any horizon moved by up to 0.05, 0.06 and 0.26
points. Single forecast values on the primary test set moved by up to
0.26 MW (A), 0.69 MW (C) and 1.48 MW (B). No verdict of the success criterion
changed. The fine-tuned WindFM also differed when trained again on the
laptop itself, by up to 0.42 MW in single forecast values. These are the
differences observed in one retraining on one other machine, not bounds.
<!-- check_doc_numbers: end -->

## Reproduce the study

The forecasting study of [docs/study_protocol.md](docs/study_protocol.md)
(models that use the issued weather forecast) is built from public sources
only, in this order, from the repository root (Quick start, steps 1, 2 and 4
first):

```bash
pip install -r requirements-lock.txt     # the exact versions the data were built with

python scripts/download_data.py          # 35 Zenodo files, 23.1 GB, MD5-checked; present files are kept
python scripts/fetch_weather.py          # Open-Meteo ECMWF IFS analysis and issued runs, cached
python scripts/build_hourly_tables.py    # one hourly SCADA table per farm, 2017-2024/2025
python scripts/build_windows.py          # the window index: every training, validation and test example
python scripts/check_study_data.py       # power and direction against the analysed weather, 2017-2023
```

Raw files, the weather cache, the tables and the window index stay under
`data/` (git-ignored). Each step writes a small JSON under
[`outputs/study/`](outputs/study/) with the command, the git commit and the
MD5 of every input and output; the rebuilt files can be compared with the
study's as [Did my rerun match?](#did-my-rerun-match) explains. Nothing in
these steps is random; the seeds of the later stages are fixed in the
protocol. What the files contain is described in
[docs/data.md](docs/data.md#the-forecasting-study).

Then the models and their scores ([docs/study.md](docs/study.md) reports
them). Validation scores use the analysed weather and are optimistic; the
designs were scored on the 2024 and 2025 windows once, after every design was
frozen. The times are those recorded on the laptop.

```bash
for s in validation test test_dense confirmation confirmation_dense; do
    python scripts/study_baselines.py --split $s          # the six baselines, into the prediction store
done
python scripts/study_design_a.py                         # gradient boosting (A): 3 configurations, the no-history and unseen-farm variants (2 h 8 min on 18 CPU cores)
python scripts/study_design_a.py --freeze                # outputs/study/frozen/A.json; committing it freezes A
for s in test confirmation test_dense confirmation_dense; do
    python scripts/study_design_a.py --predict $s         # the frozen models' predictions (not scored)
done
python scripts/study_published_windfm.py --device mps    # published WindFM on the test and confirmation windows (about 2 h)
python scripts/study_design_b.py --check_sampler         # the fine-tuned WindFM's (B) cached sampler against the published one (about 6 min on MPS)
python scripts/study_design_b.py --train                 # B1-B3 fine-tuned from the published weights (about 1 h on MPS)
python scripts/study_design_b.py --validate              # 2023 validation, choice, untouched and shuffled-forecast checks (about 3 h)
python scripts/study_design_b.py --app                   # the variant for an unseen farm, leave one farm out (about 1.5 h)
python scripts/study_design_b.py --freeze                # outputs/study/frozen/B.json; committing it freezes B
for s in test confirmation test_dense confirmation_dense; do
    python scripts/study_design_b.py --predict $s         # the frozen models' predictions (not scored; about 1.3 h in all)
done
python scripts/study_design_c.py --train                 # the small transformer (C): C1-C3 trained from scratch (about 1.5 h on 8 CPU threads)
python scripts/study_design_c.py --validate              # 2023 validation, choice, shuffled-history and shuffled-forecast checks, loss by epoch
python scripts/study_design_c.py --app                   # the variant for an unseen farm, leave one farm out (about 30 min)
python scripts/study_design_c.py --freeze                # outputs/study/frozen/C.json; committing it freezes C
for s in test confirmation test_dense confirmation_dense; do
    python scripts/study_design_c.py --predict $s         # the frozen models' predictions (not scored)
done
python scripts/study_score.py --split validation \
    --methods persistence,climatology,climatological_distribution,blend,nwp_library,nwp_fitted,A1,A2,A3,A_no_history,A_app,published_windfm,B1,B2,B3,B_shuffled_forecast,B_app,C1,C2,C3,C_shuffled_history,C_shuffled_forecast,C_app \
    --skill A1:nwp_fitted,A2:nwp_fitted,A3:nwp_fitted,A2:A_no_history,A_app:nwp_library,B2:nwp_fitted,B2:published_windfm,B2:A2,B2:B_shuffled_forecast,B_app:nwp_library,B_app:A_app,C1:nwp_fitted,C1:A2,C1:C_shuffled_history,C1:C_shuffled_forecast,B2:C1,C_app:nwp_library,C_app:A_app,B_app:C_app \
    --out outputs/study/scores_validation.json
python scripts/study_score.py --check_stored --out outputs/study/scorer_check.json
python scripts/study_score_once.py --check               # every stored prediction the one scoring reads (outputs/study/prescore_check.json)
python scripts/study_score_once.py                       # the one scoring of 2024 and 2025: twelve outputs/study/scores_<set>.json
python scripts/study_tables.py                           # the tables of docs/study.md
python scripts/check_doc_numbers.py                      # every number of docs/study.md traced to outputs/study/
```

Predictions are stored per method and split under
`data/study/processed/predictions/` (19 quantiles per window and hour) and
models under `models/study/`, both git-ignored; their MD5s are in the JSON
files under `outputs/study/`. Every script uses seed 0. The fine-tuned
WindFM's steps use MPS (`--device`; one MPS process at a time); the small
transformer runs on the CPU. The [`Makefile`](Makefile) has these steps as
targets, from `download` to `tables`; `make score` refuses to start unless
`outputs/study/frozen/A.json`, `B.json` and `C.json` exist.

A rerun can differ from the study's in these respects. Published WindFM and
the fine-tuned WindFM take any torch device in `--device` (default `mps`;
`make DEVICE=cuda ...` passes another), such as `cpu` or `cuda`, but samples drawn on
another device come from another random stream. The weights are read from
the local folders of [step 4](#4-download-the-model-weights), whose revision
the study did not record. Training again does not reproduce the trained
models exactly: retrained on another machine, all three designs differed from
their frozen models, and the fine-tuned WindFM differed even on the machine
that trained it ([Did my rerun match?](#did-my-rerun-match)). The trained
models and stored predictions are not yet published; the archive prepared
for them, which lets every number be recomputed without retraining, is
described in [docs/archive.md](docs/archive.md). `make score` refuses to run
while any of the twelve score files exists, so scoring again means deleting
them (and, for a retrained design, committing a new frozen file).
Open-Meteo may revise its archive, so a re-fetch of the weather can differ
from the cached answers the study used.

### Post hoc analyses

Thirteen scripts, added after the scoring and outside the protocol's plan of
the one scoring, read files that already existed and each write one report to
[`outputs/study/posthoc/`](outputs/study/posthoc/); none trains or scores a
model again. `make posthoc` reruns all but the timeline (which reads commits
by their original identifiers, see [docs/commit_map.md](docs/commit_map.md)).
The four below came first and are listed under the protocol's Changes; the
other nine each answer one question about the results (the start hour as a
stand-in for the turbine, errors by lead day, RMSE, bootstrap seeds for
verdicts near zero, farm-level errors, WindFM's tokenizer alone, checksums of
the weather values, overlap of the window sets, and which power curve the
unseen-farm comparison uses). How long they took was not recorded.

```bash
python scripts/posthoc_timeline.py          # the study's dated steps, from the git history (a clone with the full history; no data)
python scripts/posthoc_origin_hour.py       # origin hours per turbine and split; the frozen designs' errors by origin hour at Hill of Towie (window index, hourly tables, stored predictions)
python scripts/posthoc_timestep.py          # the time step of the issued runs, and what a coarser one costs the frozen A and C on 2023 (cached weather, window index, hourly tables, models A2 and C1; CPU)
python scripts/posthoc_windfm_fine_head.py  # published WindFM's fine-token head: full-sequence forward pass against sampling path (published weights, window index, hourly tables; CPU)
```

### Supplementary experiments (post hoc)

The post hoc models of [docs/supplementary.md](docs/supplementary.md) (each
design retrained with three seeds, and A without the turbine's identity) come
from one resumable command, executed on a Linux machine with a CUDA GPU with
the study's data, predictions and WindFM weights in place:

```bash
make supplementary          # train, compare seed 0 with the frozen models, score, tabulate
make supplementary-tables   # the results section of docs/supplementary.md, from the stored score files
```

Records, score files and tables go to
[`outputs/study/supplementary/server/`](outputs/study/supplementary/server/);
the inputs, the deviations from the plan and every table are in
[docs/supplementary.md](docs/supplementary.md). Its second round (random start
hours, the WindFM paper's sampling settings, training on issued forecasts)
runs after the first, in the same way, into
[`outputs/study/supplementary/server2/`](outputs/study/supplementary/server2/):

```bash
make supplementary2         # the random-hour index, the second round's models and sampling runs, scoring, tables
make supplementary2-tables  # the second round's results section of docs/supplementary.md, from its stored score files
```

## What was measured before the study

<!-- check_doc_numbers: start -->
WindFM was used as published, with no further training ("zero-shot"): it
continues a turbine's recent hourly series for 168 hours and reads no weather
forecast. It was scored against measured output from three wind farms: Hill
of Towie (Scotland, 21 turbines, 2020), Kelmarsh (England, 6 turbines, 2024)
and Penmanshiel (Scotland, 5 turbines, 2024). A fourth open dataset, La Haute
Borne, could not be scored. In short:

- **Against persistence** (the last measured value, repeated): one day ahead,
  WindFM's mean absolute error was significantly lower only at Hill of
  Towie; with the three farms weighted equally, it was significantly lower
  only 3 and 7 days ahead.
- **Against climatology** (the turbine's average over the year before):
  WindFM beat climatology on MAE up to 3 days ahead but lost to it on RMSE 7
  days ahead.
- **Against the standard blend of the two** (persistence relaxing towards
  climatology): a tie on MAE and a loss on RMSE at every horizon.
- **Against a real weather forecast**: at Kelmarsh and Penmanshiel, an ECMWF
  weather forecast issued before each window, with its hub-height wind put
  through the power curve, beat WindFM on MAE and RMSE at every horizon up to
  7 days.
- **WindFM given a history built from weather** instead of the measured one
  had no significantly lower MAE than WindFM on measured history at any farm,
  a significantly higher one at Kelmarsh at every horizon and at Penmanshiel
  3 days ahead, and its bands are too narrow.

**Three farms.** The measured-history benchmark of Hill of Towie 2020 was
repeated, with the same script and protocol, on Kelmarsh (6 Senvion MM92,
2.05 MW) and Penmanshiel (Senvion MM82, turbines T11–T15) in 2024, with 2023
as the reference year. WindFM on measured history: MAE in MW (share of the
rating), MAE skill against each baseline (seed 0; the 95% block-bootstrap
interval decides the verdict) and 5–95% band coverage:

| Farm, test year (windows) | WindFM MAE, 24 h / 168 h | vs persistence, 24 h / 168 h | vs climatology, 24 h / 168 h | vs blend, 24 h / 168 h | 5–95% band coverage |
|---|---|---|---|---|---|
| Hill of Towie 2020 (216) | 0.445 (19.3%) / 0.534 (23.2%) | +0.072 beats / +0.174 beats | +0.227 beats / +0.067 tie | +0.031 tie / +0.029 tie | 82.7–86.0% |
| Kelmarsh 2024 (51) | 0.355 (17.3%) / 0.463 (22.6%) | +0.033 tie / +0.089 tie | +0.312 beats / +0.068 tie | +0.089 beats / +0.005 tie | 79.7–80.7% |
| Penmanshiel 2024 (45) | 0.451 (22.0%) / 0.551 (26.9%) | −0.015 tie / +0.087 tie | +0.196 tie / +0.008 tie | −0.015 tie / −0.038 tie | 77.6–78.9% |

- **Persistence:** the Hill of Towie advantage did not carry over. WindFM
  ties persistence at every horizon at Kelmarsh; at Penmanshiel it beats
  persistence only at 72 h with seed 0, a tie with a second seed.
- With 51 and 45 windows the intervals are wider than at Hill of Towie, so
  many of these ties mean the data cannot tell. La Haute Borne could not be
  scored: its published files have calm hours removed and no wind direction
  or temperature.

**Against an issued weather forecast.** For 2024 Open-Meteo keeps whole
ECMWF IFS HRES runs from 14 March on, so Kelmarsh (39 windows) and
Penmanshiel (35) could also be scored against the usual physical reference:
the run initialised 12 h before each window's origin (leads 12–179 h), its wind
brought to each turbine's hub height and put through a power curve
(`scripts/benchmark_issued_forecast.py`). MAE in MW (share of the 2.05 MW rating) on
those windows:

| Farm (windows) | Forecast → library curve, 24 h / 168 h | Forecast → curve fitted on 2023 SCADA, 24 h / 168 h | WindFM on measured history, 24 h / 168 h | WindFM's MAE skill against the forecast (library curve), 24 h / 168 h |
|---|---|---|---|---|
| Kelmarsh (39) | 0.217 (10.6%) / 0.311 (15.2%) | 0.224 (10.9%) / 0.317 (15.5%) | 0.325 (15.9%) / 0.420 (20.5%) | −0.500 loses / −0.349 loses |
| Penmanshiel (35) | 0.288 (14.0%) / 0.385 (18.8%) | 0.222 (10.8%) / 0.344 (16.8%) | 0.424 (20.7%) / 0.525 (25.6%) | −0.473 loses / −0.365 loses |

- WindFM loses to the forecast on MAE and RMSE at every horizon on both
  farms, with both curves and two sampling seeds. On the CRPS (continuous
  ranked probability score, which scores the whole forecast distribution)
  it ties in 12 of 16 comparisons and loses in 4.
- The forecast beats persistence and the blend on MAE at every horizon. For
  the MM82 the library has only a generic curve; a curve fitted on
  Penmanshiel's 2023 SCADA lowered the forecast's day-ahead MAE by 23%.

**All three farms pooled.** `scripts/benchmark_pooled.py` pools the stored
per-window errors of the three farms (312 windows), each as a share of its
farm's rated power. It pools them two ways: by window, where Hill of Towie's
216 windows dominate, and as a farm average, where each farm counts once.
Skill of WindFM on measured history (seed 0; the verdict comes from a 95%
interval that resamples the 14-day blocks of each farm; the farm counts are
the per-farm verdicts, out of the farms with a result). "NWP forecast" is
the issued numerical weather prediction, the ECMWF forecast above:

| WindFM on measured history vs | Metric | Horizon | Farms: beats / ties / loses | Pooled by window | Farm average |
|---|---|---|---|---|---|
| persistence | MAE | 24 h | 1 / 2 / 0 | +0.053 beats | +0.029 tie |
| persistence | MAE | 168 h | 1 / 2 / 0 | +0.148 beats | +0.117 beats |
| climatology | MAE | 24 h | 2 / 1 / 0 | +0.236 beats | +0.244 beats |
| climatology | MAE | 168 h | 0 / 3 / 0 | +0.058 beats | +0.046 tie |
| blend | MAE | 24 h | 1 / 2 / 0 | +0.033 tie | +0.033 tie |
| blend | MAE | 168 h | 0 / 3 / 0 | +0.015 tie | −0.003 tie |
| blend | RMSE | 24 h | 0 / 1 / 2 | −0.079 loses | −0.076 loses |
| blend | RMSE | 168 h | 0 / 0 / 3 | −0.109 loses | −0.128 loses |
| NWP forecast → library curve | MAE | 24 h | 0 / 0 / 2 | −0.485 loses | −0.485 loses |
| NWP forecast → library curve | MAE | 168 h | 0 / 0 / 2 | −0.358 loses | −0.358 loses |

- **Persistence:** pooled by window WindFM beats it at every horizon, but
  that is mostly Hill of Towie. With the farms weighted equally the
  day-ahead and 48 h differences are not significant (24 h: +0.029, 95% CI
  −0.024 to +0.076); WindFM is ahead from 72 h on.
- **Error level:** WindFM's pooled day-ahead MAE is 19.4% of the rating by
  window and 19.6% as a farm average, against 20.5% and 20.1% for
  persistence and 20.1% and 20.2% for the blend.

<!-- check_doc_numbers: end -->

The method, every table, the second sampling seed, WindFM on a history
built from weather and the caveats are in [docs/benchmark.md](docs/benchmark.md); the data, their
coverage and the archived forecasts in [docs/data.md](docs/data.md).

## Reproduce the benchmark

`python scripts/download_data.py` puts the wind-farm files from Zenodo in
`data/<farm>/raw/` under their published names (git-ignored).

```bash
python -m src.data.hot_loader --zips data/hill_of_towie/raw/2020.zip
python -m src.data.hot_loader --zips data/hill_of_towie/raw/2019.zip --out reference.parquet

# WindFM on measured history, 216 windows (about 50 min on an M5 Pro)
python scripts/benchmark_measured_history.py --datasets hill_of_towie --n_samples 50 \
    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 0 --device mps \
    --output_dir outputs/benchmark/baselines_hot2020

# WindFM on a history built from weather, same windows (one Open-Meteo archive request, cached)
python scripts/benchmark_weather_history.py --output_dir outputs/benchmark/weather_history_hot2020
```

Each result file stores the command that produced it. The Hill of Towie
WindFM results in `outputs/benchmark/baselines_hot2020/` were produced through
a helper that fed `benchmark_measured_history.py` the same hourly tables from
pickles; its `provenance.json` records how. The full list, including the
seed repeats, the Kelmarsh and Penmanshiel computations (about 10 min each),
the issued-forecast baseline and the pooled results, is in
[docs/benchmark.md](docs/benchmark.md#reproduce); `make benchmark` runs it
(`make -n benchmark` prints it).
`python scripts/check_doc_numbers.py` checks that every number this README
and docs/benchmark.md quote for the new farms and the pooled results
comes from a stored result file or is a setting of the protocol.

## Repository map

Two pieces of work share one data pipeline: the benchmark of published WindFM
([docs/benchmark.md](docs/benchmark.md)) and the pre-specified study of
designs A, B and C ([docs/study_protocol.md](docs/study_protocol.md),
[docs/study.md](docs/study.md)). The [`Makefile`](Makefile) has the commands
of [Reproduce the benchmark](#reproduce-the-benchmark) and
[Reproduce the study](#reproduce-the-study), with the supplementary
experiments, as targets; `make -n <target>` prints a target's commands
without running them.

### Benchmark of published WindFM

```
wind-power-forecast-benchmark/
├── docs/benchmark.md                   # Method, every result table, caveats
├── docs/evaluation.md                  # Pointer: the benchmark's former name, as the protocol's original text links it
├── scripts/
│   ├── benchmark_measured_history.py   # WindFM on measured history against naive baselines
│   ├── benchmark_weather_history.py    # WindFM on a history built from weather
│   ├── benchmark_issued_forecast.py    # Issued weather forecast through the power curve
│   ├── benchmark_robustness.py         # Skill across sampling seeds and bootstrap block lengths
│   ├── benchmark_pooled.py             # All scored farms pooled: errors, skill, farm counts
│   └── benchmark_tables.py             # Result tables of docs/benchmark.md from a measured-history file
├── src/benchmark/weather_history.py    # The removed web app's forecast steps, run by benchmark_weather_history.py
└── outputs/benchmark/                  # Result files, each with the command that made it
```

### The study

```
wind-power-forecast-benchmark/
├── docs/
│   ├── study_protocol.md         # Pre-specified protocol, with its dated amendments and changes
│   ├── study.md                  # The study's results: question and answer, what they show, test, breakdowns, validation
│   ├── supplementary.md          # Post hoc: plan, what was trained, deviations and tables of the retrained seeds and A without turbine, and of the second round
│   └── archive.md                # The archive prepared for the stored forecasts, models and inputs: parts, files, sizes, MD5s
├── scripts/
│   ├── study_baselines.py        # The study's baselines into the prediction store
│   ├── study_design_a.py         # Gradient boosting (A): training, choice, freeze, predictions
│   ├── study_design_b.py         # Fine-tuned WindFM (B): sampler check, fine-tuning, choice, freeze, predictions
│   ├── study_design_c.py         # Small transformer (C): training from scratch, choice, checks, freeze, predictions
│   ├── study_published_windfm.py # Published WindFM on the study's test and confirmation windows
│   ├── study_score.py            # The study's scorer: errors, skill, block bootstrap, calibration, recalibration
│   ├── study_score_once.py       # The one scoring of the 2024 and 2025 windows, its plan and the protocol's rules
│   ├── study_tables.py           # Tables of docs/study.md from outputs/study/
│   ├── posthoc_*.py              # Post hoc reports added after the scoring, one record each under outputs/study/posthoc/
│   ├── supplementary_*.py        # Post hoc models: train, score, tables; supplementary_server.py runs them end to end
│   ├── compare_rerun.py          # A rerun's records and score files against the committed ones; scores nothing
│   └── build_archive.py          # The archive's parts as tar files, checked against the records (docs/archive.md); uploads nothing
├── src/study/                    # Study inputs with leakage guards, baselines, prediction store and score-once guard, recalibration, design B's model and cached sampler (windfm_b.py), design C's transformer (transformer_c.py), the post hoc models' shared code (supplementary.py, with the turbine-embedding and issued-forecast variants that the second round ran)
├── outputs/study/                # Reports and provenance of the study's steps; frozen/<design>.json; scores_<set>.json; posthoc/ (the four post hoc reports); supplementary/ (post hoc: laptop records, server/ and server2/ records, scores and tables)
└── paper/                        # The paper (paper.tex, paper.pdf); make_numbers.py and make_figures.py write its numbers, tables and figure data to generated/ from outputs/ (make paper)
```

### Data pipeline and shared code

```
wind-power-forecast-benchmark/
├── docs/data.md                  # Wind-farm data, weather, hourly tables, window index, storage layout
├── scripts/
│   ├── download_data.py          # The wind-farm files from Zenodo, MD5-checked
│   ├── fetch_weather.py          # Open-Meteo ECMWF IFS analysis and issued runs for the study, cached
│   ├── build_hourly_tables.py    # Multi-year hourly SCADA tables per farm
│   ├── build_windows.py          # Window index of the study (farm, turbine, origin, split, issued run)
│   ├── check_study_data.py       # Power and direction against the analysed weather
│   ├── fit_power_curve.py        # Method-of-bins curve fit (Hill of Towie; the new farms via benchmark_issued_forecast.py)
│   ├── farm_data_coverage.py     # Hours present and benchmark windows per farm
│   ├── probe_forecast_archive.py # Archived weather forecasts on Open-Meteo per farm
│   ├── check_la_haute_borne.py   # Timestamp and gap checks of the La Haute Borne files
│   └── check_doc_numbers.py      # Numbers of the checked doc passages traced to the stored results
├── src/
│   ├── data/study.py             # The study's files, farms, splits, origin rule, data paths and provenance records
│   ├── data/*_loader.py, scada.py  # SCADA loaders (Hill of Towie, Kelmarsh and Penmanshiel, La Haute Borne), 10-minute records to hours
│   ├── data/turbine_db.py        # Turbine specs and power-curve lookup
│   ├── data/power_curve.py       # Wind through a turbine's power curve, physical limits
│   ├── weather/open_meteo.py     # Open-Meteo answers to hub-height wind, direction, air density
│   ├── evaluation/               # Metrics, block bootstrap, naive baselines (benchmark and study)
│   └── models/windfm_wrapper.py  # Loading and sampling the published WindFM, device choice
├── data/turbine_specs.json       # 13 turbine specs, curve type and source per turbine
├── data/power_curves/            # Vendored oedb curves (ODbL-1.0) and source notes
├── tests/                        # Test suite on synthetic data and fakes
├── WindFM/                       # WindFM model code (git submodule)
├── Makefile                      # The reproduce commands as make targets; make test, make check
├── requirements.txt              # Python dependencies; requirements-lock.txt pins the study's versions
└── requirements-dev.txt          # Test dependency (pytest)
```

The git-ignored directories under `data/` and `models/` are described next.

## Data and storage layout

Only code, documents, small reference tables and result files are in git.
Everything downloaded or generated from the downloads stays in git-ignored
directories:

| What | Where | In git | Made by |
|---|---|---|---|
| Wind-farm SCADA files, as published | `data/<farm>/raw/` | no | `scripts/download_data.py` (Zenodo, MD5-checked); La Haute Borne by hand ([docs/data.md](docs/data.md#sources-versions-licences-and-checksums)) |
| Hourly tables of the benchmark | `data/<farm>/processed/eval.parquet`, `reference.parquet` | no | the loaders in `src/data/` |
| Hourly tables of the study | `data/<farm>/processed/study_hourly.parquet` | no | `scripts/build_hourly_tables.py` |
| Weather cache: every Open-Meteo answer | `data/open_meteo/raw/` | no | `scripts/fetch_weather.py`, `benchmark_weather_history.py`, `benchmark_issued_forecast.py` |
| Window index | `data/study/processed/windows.parquet` | no | `scripts/build_windows.py` |
| Stored predictions, 19 quantiles per window and hour | `data/study/processed/predictions/<method>/<split>.parquet` and `.json` | no | the study's baseline and design scripts |
| Published WindFM weights | `models/windfm/`, `models/windfm-tokenizer/` | no | Hugging Face ([Quick start](#4-download-the-model-weights)) |
| Trained models of the study | `models/study/<design>/` | no | `scripts/study_design_a.py`, `scripts/study_design_b.py`, `scripts/study_design_c.py` |
| Turbine specs and power curves | `data/turbine_specs.json`, `data/power_curves/` | yes | written here; oedb curves vendored |
| Reports, scores and frozen configurations of the study | `outputs/study/` | yes | the study's scripts |
| Results of the benchmark | `outputs/benchmark/` | yes | `scripts/benchmark_*.py`, `fit_power_curve.py` and the farm-data checks |

The files in git under `outputs/` record the MD5 of the git-ignored files
they were made from or describe, so a rebuilt wind-farm file, table or
prediction file can be checked against the one used; weather answers and
trained model files are compared by their content instead, the weather
answers through the recorded checksum of their hourly values
([Did my rerun match?](#did-my-rerun-match)). The cached weather answers are
the study's record of the weather: Open-Meteo may revise its archives, and a
re-fetch can differ. The full layout, with what each file holds, is in
[docs/data.md](docs/data.md#storage-layout); the archive prepared for the
stored forecasts, models and inputs is described in
[docs/archive.md](docs/archive.md).

## Data sources

| Dataset | Turbines | Location | Source | Used here |
|---------|----------|----------|--------|-----------|
| Hill of Towie | 21 × Siemens SWT-2.3-VS-82 | Scotland | Zenodo record 22662930, version 2.1.0 (CC-BY-4.0) | Benchmark (2020), baselines and power-curve fit (2019); study 2017–2025 |
| Kelmarsh | 6 × Senvion MM92 | England | Zenodo record 16807551 (CC-BY-4.0) | Benchmark of WindFM on measured history (2024), baselines (2023); study 2017–2024 |
| Penmanshiel | 14 × Senvion MM82 | Scotland | Zenodo record 16807304 (CC-BY-4.0) | As Kelmarsh, turbines T11–T15 only (the only ones with 2024 data); study 2017–2024, T01–T10 in training only |
| La Haute Borne | 4 × Senvion MM82 | France | Mendeley Data vmyg4yp3s8 v2 (CC-BY-4.0) | Loader only: the published files are filtered and lack direction and temperature, so no benchmark window qualifies |

None of these datasets is included in the repository. Versions, checksums,
years and coverage are in [docs/data.md](docs/data.md).

- **Weather**: [Open-Meteo](https://open-meteo.com/), no API key. The
  Historical Weather API (archive and ECMWF IFS analysis) and the Single Runs
  API (issued ECMWF IFS HRES runs); the probes of docs/data.md also query its
  Historical Forecast and Previous Runs APIs.
- **Power curves**: 6 published curves from the Open Energy Database turbine
  library (ODbL-1.0), 1 curve fitted here to Hill of Towie SCADA, 6 generic
  placeholders ([Available turbines](#available-turbines)).
- **Forecasting model**: [WindFM](#windfm), code as a git submodule, weights
  from Hugging Face.

## WindFM

[WindFM](https://github.com/shiyu-coder/WindFM) (Fan et al., 2025) is an
8.1M-parameter model for wind power: a BSQ tokenizer (3.96M parameters) and
an autoregressive transformer (4.1M parameters). It takes six features per
hour (wind speed in m/s, wind direction in degrees, power in MW, air density
in kg/m³, temperature in K, pressure in Pa), normalises each input window by
its own mean and spread, accepts up to 512 hours of context and generates the
future token by token. The benchmark and the study sample it with
temperature 1 and top-p 1 and take the median of the samples as the point
forecast, as WindFM's example script does. The WindFM paper takes its point
forecasts as the mean of 20 samples at temperature 0.6 and top-p 0.9 for the
MAE (at temperature 0.9 for the RMSE), tests up to 72 hourly steps ahead and
uses no persistence or weather-forecast baseline; how the study's two WindFMs
would score with those settings was not measured. Its code is the `WindFM/` git submodule; the
weights are downloaded from Hugging Face (`NeoQuasar/WindFM`,
`NeoQuasar/WindFM-Tokenizer`) and used as published, except where the fine-tuned WindFM (design B)
trains them further.

Hang Fan, Yu Shi, Zongliang Fu, Shuo Chen, Wei Wei, Wei Xu and Jian Li
(2025). WindFM: An Open-Source Foundation Model for Zero-Shot Wind Power
Forecasting. arXiv:2509.06311.

## Licence

- **This repository's own files**: the code and the documents are under the
  MIT licence in [LICENSE](LICENSE), and so are `paper/make_numbers.py` and
  `paper/make_figures.py`; the paper (the rest of `paper/`) and the result
  files under `outputs/` are under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The files listed
  below keep their own terms.
- **WindFM**: the model code is the `WindFM/` git submodule under its own MIT
  licence. The weights are not in this repository; the model cards of their
  Hugging Face repositories (`NeoQuasar/WindFM`, `NeoQuasar/WindFM-Tokenizer`)
  declare the MIT licence. Design B's fine-tuned models are derived from
  them.
- **Power curves**: `data/power_curves/oedb_power_curves.csv` and
  `data/power_curves/oedb_turbine_data.csv` are ODbL-1.0, not MIT:
  "Wind Turbine Library" (c) Reiner Lemoine Institut, as redistributed by
  windpowerlib; see `data/power_curves/README.md`.
- **Wind-farm data**, all CC BY 4.0 and not redistributed in this
  repository: Hill of Towie, released by RES on behalf of TRIG (Zenodo record
  22662930, version 2.1.0); Kelmarsh and Penmanshiel, published by Charlie
  Plumley and Roberta Takeuchi (Zenodo records 16807551 and 16807304); La
  Haute Borne (Mendeley Data vmyg4yp3s8, version 2). Their sources are under
  [Data sources](#data-sources).
- **Weather**: Open-Meteo's data are CC BY 4.0; the study's weather is
  ECMWF's IFS model, through Open-Meteo. The cached answers are not in this
  repository.
- **The archive** of stored forecasts, trained models and inputs
  ([docs/archive.md](docs/archive.md)), once published, is to be under CC BY
  4.0, with the credits above; the WindFM weights and design B's models in it
  also keep WindFM's MIT notice.

## The removed web app

The repository started as a web app that charted a turbine's
expected power at any location with WindFM, a published pretrained model for
wind power. The app has been removed. Two things remain from it. Its forecast
steps (`src/benchmark/weather_history.py`) stay because the benchmark scores
them as "WindFM on a history built from weather". And the protocol calls the
study's variants for a farm the model has not seen, without site
measurements, *app-eligible*: they read no turbine identity and no measured
power. Their identifiers (`A_app`, `B_app`, `C_app`) take the suffix `_app`
from that word, and the benchmark's result files name the weather-history
forecast `windfm_app` after the app.

## Available turbines

13 turbine models, of which the study's three farms use the Siemens SWT-2.3-VS-82
(Hill of Towie), the Senvion MM92 (Kelmarsh) and the Senvion MM82
(Penmanshiel). Their curves are the "library curve" of the forecast-driven
baseline and of the variants for an unseen farm. Each power curve is labelled with
where it comes from (`power_curve_type` in `data/turbine_specs.json`):

| Manufacturer | Model | Rated Power | Rotor | Hub Height | Power curve |
|-------------|-------|-------------|-------|------------|-------------|
| Enercon | E-126 EP4 | 4,200 kW | 127 m | 135 m | Published (oedb) |
| GE | 1.5sle | 1,500 kW | 77 m | 80 m | Generic placeholder |
| GE | 2.5-120 | 2,500 kW | 120 m | 85 m | Published (oedb) |
| Goldwind | GW121/2500 | 2,500 kW | 121 m | 90 m | Generic placeholder |
| Nordex | N100/2500 | 2,500 kW | 100 m | 75 m | Published (oedb) |
| Senvion | MM82 | 2,050 kW | 82 m | 59 m | Generic placeholder |
| Senvion | MM92 | 2,050 kW | 92.5 m | 78.5 m | Published (oedb) |
| Siemens | SWT-2.3-93 | 2,300 kW | 93 m | 80 m | Generic placeholder |
| Siemens | SWT-2.3-VS-82 | 2,300 kW | 82 m | 59 m | Empirical (Hill of Towie SCADA) |
| Sinovel | SL1500/82 | 1,500 kW | 82 m | 70 m | Generic placeholder |
| Vestas | V90-2.0 | 2,000 kW | 90 m | 80 m | Published (oedb) |
| Vestas | V110-2.0 | 2,000 kW | 110 m | 80 m | Generic placeholder |
| Vestas | V126-3.45 | 3,450 kW | 126 m | 87 m | Published (oedb) |

- **Published (oedb)**: curves from the Open Energy Database wind turbine
  library (compiled from manufacturer and third-party data sheets), as
  redistributed by windpowerlib. The six rows used are vendored in
  `data/power_curves/` under their own licence, ODbL-1.0 ((c) Reiner Lemoine
  Institut).
- **Empirical**: method-of-bins fit to the 2019 10-minute SCADA of the 21 Hill
  of Towie turbines (CC-BY-4.0), made with `scripts/fit_power_curve.py`. Its
  wind speed is the nacelle anemometer, so the curve is site- and
  sensor-specific. On the 2020 normal-operation 10-minute records (nacelle
  wind), its mean power is within +0.4% of the measured mean; a published
  SWT-2.3-82 curve (renewables.ninja VWF, used for comparison only because it
  may not be redistributed) is 2.7% low, and the generic cubic this repository
  used before is 28% low
  (`outputs/benchmark/power_curve_hot/fit_swt23vs82.json`).
- **Generic placeholder**: no public, redistributable curve was found. These
  are `rated × ((v − cut-in) / (rated speed − cut-in))³` up to rated speed and
  flat to cut-out; they are not manufacturer curves, and their cut-in, rated
  and cut-out speeds are unverified.

Power is zero below cut-in and above cut-out. Sources, licences, retrieval
dates and the rules used to set cut-in and rated speeds are in
`data/power_curves/README.md`.
