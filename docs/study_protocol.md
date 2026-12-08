# Study protocol: turbine power from an issued weather forecast

**Pre-registered.** This file was committed before any model of the study was
trained and before anything was scored on 2024 or 2025. Later changes are
listed under [Changes](#changes) with their date and reason; none may draw on
a 2024 or 2025 result. The data it refers to are built by the commands under
[Reproduce the study](../README.md#reproduce-the-study) and described in
[data.md](data.md#the-forecasting-study).

## Question

The project forecasts one turbine's hourly power for the next 168 h. On measured
history alone, WindFM did not beat a persistence-to-climatology blend at any
horizon, and at the two farms with an archived weather forecast the forecast
through a power curve beat it at every horizon
([evaluation.md](evaluation.md#all-farms-pooled)). The study therefore gives
the models the issued weather forecast.

- **Primary question.** Does a transformer that reads the issued forecast and
  the turbine's measured history (design B or C) have a lower day-ahead error
  than gradient boosting given the same information (design A)?
- **Secondary questions.** Do the designs beat the forecast through a power
  curve and the naive baselines? How do they compare at 48, 72 and 168 h and
  on the probabilistic score? Does the ranking hold at Hill of Towie in 2025?

The app will use the winning method. Candidates, from simplest to most
complex: the forecast through the fitted curve, A, C, B. Starting from the
simplest, a candidate replaces the current choice only if it *beats* it on the
primary metric (below); a tie keeps the simpler one. In the
app, measured history exists only for the turbines of these farms; how a
chosen design runs elsewhere is outside this protocol.

## Data

| Farm | Turbines | Rated | Hub height | SCADA years |
|---|---|---|---|---|
| Hill of Towie | T01–T21, Siemens SWT-2.3-VS-82 | 2.3 MW | 59 m | 2017–2025 |
| Kelmarsh | KWF1–KWF6, Senvion MM92 | 2.05 MW | 78.5 m (KWF3, KWF6: 68.5 m) | 2017–2024 |
| Penmanshiel | T01, T02, T04–T15, Senvion MM82 | 2.05 MW | 59 m | 2017–2022 all, 2023–2024 T11–T15 |

- **SCADA**: the Zenodo records of the three farms, hourly means of the
  10-minute records (`scripts/build_hourly_tables.py`). Hours missing any of
  the seven features are dropped; nothing is filled. Curtailment and stops
  stay in.
- **Weather**: Open-Meteo, ECMWF IFS HRES 9 km only (`models=ecmwf_ifs`), at
  each farm's centroid: wind speed at 10, 80, 100 and 120 m, direction at 10,
  80 and 120 m, 10 m gusts, 2 m temperature and surface pressure.
  - Training and validation: the *analysis* archive, 2017–2023.
  - Test and confirmation: one *issued run* per window, the newest run
    initialised at least 7 h before the origin that covers all 168 forecast
    hours (the run selection of `scripts/evaluate_nwp.py`; in practice the
    00 or 12 UTC run, 7–17 h before the origin). Open-Meteo holds these runs
    from 14 March 2024.

## Splits and windows

A window is one turbine and one forecast origin O (UTC): 240 h of history
before O and 168 h of target from O. Every one of the 408 hours must be in the
hourly table. `scripts/build_windows.py` writes all windows to one index;
nothing outside it is scored or trained on.

| Split | Period | Origins per turbine | Farms and turbines |
|---|---|---|---|
| train | 2017–2022 | every 24 h | all three; Penmanshiel T01, T02, T04–T15 |
| validation | 2023 | every 24 h | all three; Penmanshiel T11–T15 |
| test | 2024 | every 720 h, `evaluate.py`'s grid | all three; Penmanshiel T11–T15 |
| confirmation | 2025 | every 720 h | Hill of Towie only |

Within a split, the first origin is 240 h after its start and the last at
least 168 h before its end, so no window has an hour in two splits; the
origin hour is staggered over the turbines as in `evaluate.py`. On 2024 this
reproduces the windows of [evaluation.md](evaluation.md) exactly
(`build_windows.py` stops if the Kelmarsh and Penmanshiel windows or their
runs differ from the stored ones).

Windows ([`windows.json`](../outputs/study/windows.json)):

| Farm | Train | Validation | Test | Test with a run | Confirmation, all with a run |
|---|---|---|---|---|---|
| Hill of Towie | 34,509 | 6,554 | 215 | 179 | 194 |
| Kelmarsh | 9,590 | 1,697 | 51 | 39 | – |
| Penmanshiel | 20,937 | 1,511 | 45 | 35 | – |

**Primary test set**: the 2024 test windows with an issued run, at all three
farms. **Confirmation set**: the 2025 Hill of Towie windows with an issued
run. Windows without a run (origins before mid-March 2024) are not scored.
The primary test set has 253 windows, the confirmation set 194.

## Leakage guards

1. **Split by time.** Training windows overlap each other; no hour belongs to
   windows of two splits.
2. **Weather.** Training and validation use the analysis; Open-Meteo's
   analysis is never read for 2024 or 2025 (`study.read_analysis` stops at
   the end of 2023). Test and confirmation use only the window's issued run.
3. **History is SCADA only.** Weather enters for the 168 forecast hours, and
   may enter for the hours between the run's initialisation and the origin
   (in training: the analysis of the same hours, counted from the latest
   00 or 12 UTC time at least 7 h before the origin, as the test runs are).
   No other weather
   before the origin is used, because the analysis of a past hour draws on
   observations made after it and no issued run covers the full history.
4. **Fitting.** Curves, scalers, normalisation, model weights and quantile
   calibration are fitted on the training windows only. 2023 is used only to
   choose among a design's configurations and its stopping point; the chosen
   model is not refitted on 2023. The naive climatology and blend are the
   exception: as in evaluation.md they are fitted on the year before the
   scored year, so their 2024 numbers match the stored ones.
5. **No future filters.** A window is kept or dropped only by whether its
   408 hours exist in the hourly table, the same rule for every method.
   Availability or curtailment flags are not used to drop test hours.
6. **The 2024 weather comparison is descriptive.** The comparison of issued
   and analysed weather in `outputs/study/weather.json` uses 2024 weather; no
   model, curve, calibration or configuration may be fitted or chosen with it.
7. **Rolling use of the test period** is allowed only with data from before
   each origin: runs issued and SCADA measured before it. Any such rule is
   fixed before 2024 is scored and applied to every window alike.

## Designs

At the level of detail fixed before any design was built; the rest is fixed
in each design's script before its first validation score is computed.

| | A: gradient boosting | B: WindFM with a forecast input | C: transformer from scratch |
|---|---|---|---|
| Inputs | forecast hub-height wind, direction, shear, density, the forecast through the fitted curve at ±3 h, lead time, hour, month, recent power, recent forecast bias, turbine | 240 h of SCADA tokens; the forecast added to each of the 168 forecast positions through a zero-initialised linear layer (zero before the origin, guard 3) | an encoder of the 240 h history and one query per forecast hour carrying that hour's forecast |
| Target and loss | power / rated; pinball loss | next-token cross-entropy, tokenizer frozen | quantiles of the error left by the forecast through the fitted curve; pinball loss |
| Output | 19 quantiles | 50 samples | 19 quantiles |
| Main risk | analysis in training, issued forecasts in test | coarse power tokens; may learn only a power curve | overfitting |

- **At most three configurations per design**, all listed in its script
  before the first one is validated, chosen by the primary metric on the 2023
  validation windows. Every configuration's validation score is reported.
- **Seeds**: model initialisation, data order and sampling use seed 0. B
  samples with temperature 1 and top-p 1, as the published WindFM run did.
- Validation scores use analysis weather (no issued runs exist for 2023). They
  are optimistic and are used only to rank configurations within a design.

## Baselines

| Baseline | Forecast for hours 1..h | Source |
|---|---|---|
| Persistence | last measured hourly power, repeated | evaluation.md |
| Climatology | the turbine's mean power over the year before the scored year; its hourly values as the climatological distribution | evaluation.md |
| Blend | climatology + ρ(k) × (last power − climatology), ρ from the same year | evaluation.md |
| Forecast through the library curve | the issued forecast's hub-height wind through the turbine model's curve in `data/turbine_specs.json` | `evaluate_nwp.py`, `nwp_library` |
| Forecast through the fitted curve | the same wind through a method-of-bins curve fitted per farm on 2017–2022 hourly power against the analysis hub-height wind of the same hour | `evaluate_nwp.py`'s `empirical_curve`, fit period and wind changed |
| Published WindFM | 50 samples on measured history (seed 0), median as point forecast | `evaluate.py`; the stored Kelmarsh and Penmanshiel 2024 results are reused |

The hub-height wind is that of the app (`weather._hourly_to_windfm`: a power
law through the 10 m and 80 m wind).

## Scoring

- **Errors** are in % of rated power. The point forecast of a probabilistic
  method is its median.
- **MAE and RMSE** over forecast hours 1..h of each window, for h = 24, 48,
  72 and 168, as in evaluation.md.
- **Probabilistic score**: every probabilistic method (A, B, C, published
  WindFM, climatological distribution) is reduced to the quantiles 5%, 10%,
  …, 95% (sample methods by their empirical quantiles). The score is twice the
  mean pinball loss over these 19 levels, an approximation of the CRPS.
- **Primary metric**: MAE over hours 1–24 on the primary test set, as the
  mean of the three farms' MAE (each farm weighted equally). Skill of X
  against Y = 1 − MAE(X) / MAE(Y).
- **Intervals**: block bootstrap with 2,000 resamples; in each, 14-day blocks
  of origins are drawn with replacement separately for each farm; bootstrap
  seed 0 (the method of `scripts/pooled_evaluation.py`). *Beats* or *loses*
  means the whole interval lies above or below 0; anything else is a tie.

## Success criterion

A transformer design (B or C) **beats gradient boosting** if, on the primary
test set:

1. its 24 h MAE skill against A has a **97.5%** interval entirely above 0
   (two transformer designs are tested against A, so each is held to half of
   the 5% error rate);
2. its MAE skill against A does not lose at 48, 72 or 168 h (95% intervals);
3. its probabilistic score does not lose against A at 24, 48, 72 or 168 h
   (95% intervals).

Otherwise the result is reported as not beating gradient boosting, with its
intervals. All comparisons with the baselines are secondary, reported with
95% intervals and no correction. Hill of Towie 2025 is reported separately;
if the winning design's 24 h MAE skill there loses against the method it
replaced, the write-up says that the 2024 result did not hold at Hill of
Towie in 2025.

## Scoring once

The test and confirmation windows are scored once, by one script run, after
every design and configuration is frozen in a commit. Its output is committed
unchanged with the commit it ran on. If a bug is found afterwards, it is
fixed, the run is repeated, and both results are reported.

## Known threats

Found while building the data ([data.md](data.md#the-forecasting-study);
numbers in [`outputs/study/`](../outputs/study/)).

1. **Analysis in training, issued forecasts in test.** On 2024 and 2025
   forecast hours, the issued hub-height wind differs from the analysis by
   −0.41 to +0.32 m/s on average (no consistent sign), but its random error
   grows from 0.6–0.8 m/s MAE on day 1 to 2.4–3.0 m/s on day 7, where the
   correlation falls to 0.43–0.52. A model trained on the analysis has never
   seen forecast error, and the lead time tells it nothing. Validation on the
   analysis therefore says nothing about how a model copes with forecast
   error. A model may trust the weather more than an issued forecast
   deserves, most at long leads, and its bands may be too narrow. Guard 7
   allows a rolling recalibration; whether to use one is decided, and written
   here, before 2024 is scored.
2. **Few test windows.** 253 in the primary test set (179, 39 and 35), in
   about 20 blocks of 14 days per farm, and 194 in the confirmation set. With
   equal farm weights Kelmarsh's 39 and Penmanshiel's 35 windows count as much
   as Hill of Towie's 179. A true difference of a few per cent between two
   designs may well end as a tie. The 2024 grid is kept as it is so that the
   results stay comparable with evaluation.md.
3. **Curtailment at Hill of Towie in 2022 and 2023.** The power set-point was
   below rated in 13–35% of 10-minute records each month from September 2022
   to February 2023 (2–11% before), and power relative to the analysed wind
   fell by about 19% in Q4 2022 and 11% in Q1 2023 before recovering by Q4
   2023. It stays in the target; it weighs on the last training year and the
   validation year at this farm, and on the climatology baseline fitted on
   2023.
4. **The AeroUp retrofit** of the Hill of Towie blades (works from September
   2021 at T13 and from July 2022 to May 2023 at the others) shows no step of
   its own at each turbine's works dates in the yearly and quarterly power
   checks; the curtailment above dominates. Each Hill of Towie window carries
   its turbine's state (before, during, after the works); none is dropped for
   it.
5. **SCADA direction is not true north.** At all three farms it is offset
   from the analysed direction by a turbine-specific angle that can jump
   after a recalibration: T12, T16 and T19 at Hill of Towie (by 22° to 170°,
   T16 in the validation year) and KWF6 at Kelmarsh in 2023. At Hill of Towie
   the direction is the yaw position in every year; the turbines' own wind
   direction, recorded from April 2022, agrees with it within 0.5° on average
   while producing. Designs get the forecast direction (true north) and may
   use the SCADA direction only as recorded.
6. **Penmanshiel T01–T10** appear only in training; validation and test use
   T11–T15, the turbines with 2024 data. Their 2023 files (February to
   December only, split in four) are not used.
7. **Missing temperature** drops whole hours, and with them windows:
   21,155 turbine-hours at Penmanshiel in 2018 (coverage 82%) and 2,295 at
   Kelmarsh in 2021. Training windows are fewest where these gaps are.
8. **The 2024 test year has been looked at before.** Persistence,
   climatology, the blend, published WindFM and the issued forecast through
   power curves were scored on the Kelmarsh and Penmanshiel 2024 windows in
   [evaluation.md](evaluation.md), and that result motivated this study. No
   design was fitted or tuned on them, but the test year is not unseen.
   Hill of Towie 2024, and above all Hill of Towie 2025, have not been scored
   by any method.
9. **Open-Meteo can revise its archives.** The cached answers in
   `data/open_meteo/raw/` are the study's record; a re-fetch may differ.

## Changes

### 5 December 2026: four amendments before any design is trained

Made before any model of the study was trained and before anything was
scored on 2024 or 2025. None draws on a 2024 or 2025 result; the only 2024
and 2025 numbers looked at so far are the weather comparison of guard 6.

**1. Two stage-1 decisions stand.** The two transformer-versus-A tests keep
the 97.5% interval of criterion 1 of the success criterion, and design B
receives the weather only at the 168 forecast positions (zero before the
origin, guard 3). Both were questioned while the data were built; neither is
changed.

**2. A secondary, dense test grid.** The primary test set has about 20
blocks of 14 days per farm, so only large differences can show (threat 2). A
second test set is added; it is secondary, and the primary test set, the
primary metric and the success criterion do not change.

- *Windows.* Every turbine of the test split, at all three farms, gets one
  origin a day at 00 UTC from 15 March to 25 December 2024; every Hill of
  Towie turbine gets one from 11 January to 25 December 2025. 15 March 2024
  is the first 00 UTC origin whose 12 UTC run of the day before Open-Meteo
  holds; the last origin is 168 h before the year ends, the first of 2025
  240 h after it starts, as in the other splits. All turbines of a farm share
  the origins, so a farm needs one run a day. A window is kept by the same
  rules as the primary windows: all 408 hours in the hourly table, and the
  newest run initialised at least 7 h before the origin that covers the 168
  forecast hours (the 12 UTC run of the day before; an earlier 00 or 12 UTC
  run if that one is missing). `build_windows.py` writes them to the index
  as the splits `test_dense` and `confirmation_dense`; `fetch_weather.py`
  fetches their runs.
- *Scoring.* The metrics of [Scoring](#scoring), per farm and with equal
  farm weights; 95% intervals from the same block bootstrap (14-day blocks
  of origins, drawn separately for each farm, 2,000 resamples, seed 0). A
  window's 168 target hours overlap those of the windows of the six days
  before and after it; 14-day blocks keep most overlapping windows together,
  and windows of one farm and day, which share the weather, always.
- *What it is not.* The dense windows cover the period of the primary
  windows and partly the same hours; they are more windows of the same
  year, not an independent year, and Hill of Towie's 21 turbines still share
  one run a day.

**3. Rolling recalibration of forecast-driven methods (guard 7, threat 1).**
Decided now that a rolling recalibration is used, and fixed as follows. For
every forecast-driven method (A, B, C, the forecast through the library
curve and through the fitted curve), every farm and every lead day d (forecast
hours 24d − 23 to 24d), a window with origin O is corrected with the
method's own raw forecasts on the dense-grid windows of the same farm whose
168 target hours all lie in the 42 days before O. Each quantile q of lead day
d becomes m′ + s × (a + b × q − m′), where m′ = a + b × m is the corrected
median, a and b come from a least-squares fit of the measured power on the
median m over the hours of lead day d of those windows, and s is the
factor from 0.5, 0.6, …, 3.0 that gives the lowest probabilistic score on
the same hours; the result is clipped to [0, rated] and sorted. If those
windows have fewer than 21 distinct origins (in 2024, origins before
about 11 April) the raw forecast is kept.

- *Why.* Threat 1 predicts that a method trained on analysed weather trusts
  an issued forecast as if it were perfect: at long leads its median should
  move towards the mean and its band should widen, and nothing in 2023 can
  show by how much. A slope b below 1 moves the median towards the recent
  mean power of that lead day, a removes a level bias, and s widens or
  narrows the band. The correction uses only runs issued and power measured
  before O (guard 7), and it needs the dense grid, because the primary grid
  has too few windows to fit seven lead days. Least squares is used rather
  than the median regression that would suit the MAE, because the fit is
  repeated for every day, method and farm and must stay simple. A point
  method (the two curves) has no band, so only its median changes. 42 days
  is long enough for several weather regimes and short enough to follow the
  season.
- *How it is reported.* Every result is reported raw (primary) and
  recalibrated (secondary), on the primary, dense and confirmation windows.
  The success criterion and the choice of the app's method use the raw
  results. The fits use raw forecasts only, never corrected ones, and the
  same code serves every method; 2025 windows at Hill of Towie may use 2024
  dense windows that end before them.

**4. Transfer to a site without measurements (the app question; secondary).**
The app forecasts for any location and turbine model, where no SCADA exists,
so a design that reads a turbine's identity or measured history cannot run
there as trained. This replaces the sentence of [Question](#question) that
put this outside the protocol.

- *App-eligible variants.* For each design a variant is trained with the
  chosen configuration but without the turbine's identity and without SCADA
  as an input: the forecast through the fitted curve (fitted on SCADA) is
  replaced by the forecast through the turbine model's library curve, and
  where a design reads a history (B, C), the 240 h before the origin are the
  hub-height wind of those hours through the library curve, as in the app
  (`predictor.prepare_model_inputs`). That past weather is the analysis in
  training and validation; in test each past hour is taken from the newest
  12 UTC run initialised at or before it and at least 7 h before the origin
  (the dense grid's runs). Measured power stays the target. A needs no
  history: its variant drops recent power and recent forecast bias.
- *Leave one farm out.* Each variant is trained on the 2017–2022 windows of
  two farms and scored on the third farm's windows, for each of the three
  farms in turn. Validation (2023, analysis weather) is reported. The test
  uses the primary test windows whose 240 h of history the held runs cover
  (origin on or after 24 March 2024 12:00 UTC, 240 h after the 12 UTC run
  of 14 March), the same windows for every variant and for the comparator.
- *Comparator and decision.* The comparator is the forecast through the
  library curve. The app adopts a trained model only if its app-eligible
  variant **beats** the forecast through the library curve on the 24 h MAE
  in this test (95% interval above 0, the three farms weighted equally);
  otherwise the app uses the forecast through the library curve. If more
  than one variant qualifies, the rule of [Question](#question) applies
  among them: from the simplest (A, C, B), a variant replaces the current
  choice only if it beats it in this test.
- *Caveat.* The library curve of the Siemens SWT-2.3-VS-82 is a fit to Hill
  of Towie's 2019 SCADA (README, Available turbines), so at Hill of Towie
  the comparator and every variant that reads it have seen that farm's
  measurements; that fold is not a clean case of a site without
  measurements. Penmanshiel's Senvion MM82 has only a generic placeholder
  curve.

### 6 December 2026: decisions made while building the shared code and design A

Made after design A was trained and validated and before anything was scored
on 2024 or 2025. None draws on a 2024 or 2025 score.

**1. Published WindFM is rerun, not reused.** The stored Kelmarsh and
Penmanshiel 2024 results hold each window's error sums, not the quantiles
the probabilistic score needs. `scripts/study_published_windfm.py` reruns the
published model on every 2024 test window and every 2025 confirmation window
(seed 0, 50 samples, temperature 1, top-p 1) and stores 19 quantiles per
hour. For Kelmarsh and Penmanshiel it reads the tables `evaluate.py` read, and
it stops unless each window's absolute-error sum equals the stored one within
1e-9 MW; the largest difference was 3e-14 MW
([`published_windfm.json`](../outputs/study/published_windfm.json)). The
study's hourly table cannot be used for them: its hour of 00:00 on 1 January
2024 pools the 10-minute records of the 2023 and 2024 files, and the stored
windows saw one file.

**2. Climatology and the blend match the stored 2024 numbers to within
0.0004 percentage points, not exactly.** `study_score.py --check_stored`
([`scorer_check.json`](../outputs/study/scorer_check.json)) re-derives the
stored MAE and RMSE of persistence, the forecast through the library curve
and the climatological median, and the stored skill interval, to within
1e-13 percentage points. Climatology and the blend differ by up to 3.7e-4
(Kelmarsh) and 7.3e-5 (Penmanshiel) percentage points, because of the same
pooled hour, which ends their 2023 reference period. They are kept as the
study builds them.

**3. The dense grids as built.** Every dense origin has the 12 UTC run of the
day before, so no earlier run was needed: 286 runs per farm in 2024 and 349
at Hill of Towie in 2025. Complete windows: 5,397 at Hill of Towie, 1,175 at
Kelmarsh and 1,061 at Penmanshiel in 2024, and 5,804 at Hill of Towie in 2025.
The window index was rebuilt to add them after design A was trained; its
other 75,303 rows are unchanged (compared row by row), so the index MD5 that
A's report and frozen configuration record is that of the earlier file.

**4. What design A is.** Fixed in `scripts/study_design_a.py` before its first
validation score: the inputs of the design table as the script reads them;
one scikit-learn `HistGradientBoostingRegressor` (version 1.9.1) per quantile
level; crossing quantiles sorted, then clipped to [0, rated]; 4,000,000 of
the 10.9 million training (window, hour) rows drawn with seed 0, since each
measured hour is the target of up to seven overlapping training windows; three
configurations. Two more models use the chosen configuration: A without the
measured history (last power, mean power of the last 24 h and recent forecast
bias), which shows what the history adds, and the app-eligible variant of
amendment 4. All three are frozen together in `outputs/study/frozen/A.json`
and all three are scored on the test and confirmation windows; A without
history and the app variant are secondary.

**5. The app test and the recalibration as code.** `study_score.py
--first_origin 2024-03-24T12:00` scores the windows of amendment 4. The
rolling recalibration of amendment 3 is `src/study/recalibration.py`,
written and tested before any test score.

### 6 December 2026: design B's sampler, before any B configuration is validated

Made after design B's three configurations were written into
`scripts/study_design_b.py` and before any of them was trained or validated,
and before anything was scored on 2024 or 2025 (the training speed was
timed on a sixteenth of the training windows, with no validation). None
draws on a 2024 or 2025 score: the checks below compare forecasts with
forecasts.

**1. B samples with a faster sampler that draws from the same
distribution.** The published WindFM code samples hour by hour and
recomputes the whole sequence at each of the 168 steps: 20 s per window on
the study's machine (MPS), so the 9,762 validation windows of one
configuration would take about 2.3 days and the 13,437 dense windows
about 3.1 days. B, and the untouched model that is its reference
point on the validation windows, therefore sample with
`src/study/windfm_b.py`. It keeps the keys and values of every attention
layer, so a step runs only the new hour, and it samples many windows in one
batch. The sampling is the published one (temperature 1, top-p 1, 50
samples; the coarse token, then the fine token given it; the tokenizer
decodes all 408 tokens). It was checked before any B configuration was
trained ([`design_b_sampler.json`](../outputs/study/design_b_sampler.json)):

- *Logits.* On the same token prefix its coarse and fine logits equal those
  of the published `decode_s1` and `decode_s2` at every step: on a small
  random model in `tests/test_study_windfm_b.py`, and with the real weights
  on MPS at seven steps from the first to the last hour (largest difference
  7.6e-6, for logits of about 10).
- *The same draws.* With the forecast input at zero the model is the
  published one. Run one window at a time, with the published run's seed and
  window order, the sampler takes its random numbers as the published one
  did. On the first 15 test windows of each farm's published run, 44 of
  the 45 windows reproduced the stored quantiles to within 1e-4 MW. In the
  other, the draws parted at some step, which a difference in the last digits
  of one logit can cause; its stored quantiles differ by up to 0.17 MW.
- *The same distribution, batched.* With 32 windows per batch the random
  numbers reach different samples, so the draws differ but their
  distribution must not. On the same 45 windows, 19 more sets of 50
  samples were drawn (seeds 1 to 19). For each of the 20 sets, the stored one
  included, the mean absolute difference of its quantiles from the mean of
  the other 19 was computed; if the stored quantiles come from the same
  distribution, the stored set's rank among the 20 is uniform. Its mean rank
  was 9.1 against 10.5 expected (standard error 0.9), and it was
  the farthest set in 3 windows (2.25 expected).

**2. No subset of windows.** The sampler takes 0.20 s per window with 32
windows per batch. The three configurations take about 1.7 h on all
9,762 validation windows and the dense grids about 0.8 h, so every
configuration is validated on every validation window and the frozen
configuration predicts every dense window. The thinning rule prepared for a
slow sampler (a fixed subset of validation origins) is not needed, for B or
for C.

**3. B's samples depend on the batch.** Which random number reaches which
sample depends on the batch, so B's runs are fixed in its script: torch
seeded with 0 at the start of each run, 32 windows per batch, windows in the
order of the prediction store (farm, turbine, origin). The published WindFM
baseline keeps its stored test and confirmation predictions, drawn one window
at a time; its validation run, B's reference point, is batched.

**4. Which windows the app-eligible B predicts.** Its history comes from the
stitched 12 UTC runs, held from 14 March 2024 on (amendment 4). B_app is
therefore predicted on the validation windows, the primary test windows from
24 March 2024 12:00 UTC on, and the dense 2024 windows from the same time on
(for the recalibration of amendment 3); not on the 2025 windows, which
amendment 4 does not use.

### 6 December 2026: what design C is

Recorded after design C was trained, validated and frozen, and before
anything was scored on 2024 or 2025. None draws on a 2024 or 2025 score.

**When and how it was fixed.** Design C was built in parallel with design
B's validation, in a separate line of work on the CPU, and without reading
B's results: the commits that record B's training and validation are not
in C's history up to its freeze, and C's script takes from the other
designs only A's chosen configuration (its reference on the validation
windows) and B's code that builds the 240 h history (measured SCADA, or for
the app-eligible variant the weather of those hours). Everything below
was fixed in `scripts/study_design_c.py` (model code in
`src/study/transformer_c.py`) at commit `f3a4b27`, before any C
configuration was trained or validated; the three configurations, their
validation and the app-eligible models all ran at that commit, and C was
frozen in `outputs/study/frozen/C.json` at commit `f866d33`.

**The model.**

- *History.* An encoder reads the 240 h of SCADA before the origin and
  nothing else (guard 3), as 40 patches of six consecutive hours, one token
  each. Per hour: power as a share of rated, wind speed, the sine and cosine
  of the direction as recorded, density, temperature and pressure (B's six
  channels), and the sine and cosine of the hour of day.
- *Queries.* One per forecast hour (lead 1 to 168, a learned position),
  carrying that hour's weather and nothing from before the origin: the
  forecast through the fitted curve as a share of rated, the hub-height
  wind, the sine and cosine of the direction, the shear exponent and the air
  density (A's weather inputs), and the sine and cosine of the hour of day
  and of the time of year. The queries attend to each other and to the
  encoded history.
- *No turbine identity*, as in B: no turbine or farm input. SCADA pressure
  is constant or nearly so per farm, so the history does reveal the farm.
- *Target and loss.* The 19 quantiles 5%, 10%, …, 95% of the correction to
  the forecast through the fitted curve, (measured power − curve) / rated,
  for each forecast hour; the pinball loss averaged over the 19 levels. The
  forecast is the curve plus these quantiles, sorted where they cross and
  clipped to [0, rated], as A's.
- *Configurations.* A pre-norm transformer encoder and decoder with a
  zero-initialised output layer, trained with AdamW for 10 epochs over the
  65,036 training windows, seed 0, no early stopping (2023 is not read in
  training). Three sizes: C1 (52,275 parameters), C2 (186,451) and C3
  (1,031,827). C1 was chosen by the farm-averaged day-ahead MAE on the 2023
  validation windows: 9.082% against 9.084% for C2 and 9.206% for C3. C1 and
  C2 are as good as equal there; the rule chose the lower value.

**Checks run after the choice**, reported and used to choose nothing: the
chosen model with every validation window's measured history swapped for
that of another window of the same farm (`C_shuffled_history`), the same
with the weather swapped (`C_shuffled_forecast`), and every configuration's
loss after each epoch on the validation windows and on as many training
windows. Unlike A, C has no model trained without history: the shuffled
history shows how much the trained model loses when its history belongs to
another window, not what a model built without history would score. Neither
check is scored on 2024 or 2025.

**The app-eligible C** (amendment 4) follows B_app: no turbine identity and
no SCADA input; its 240 h of history are the weather of those hours as B_app
builds them (power is the hub-height wind through the library curve), and
the library curve replaces the fitted one in the queries and as the curve
that C corrects. One model per farm is trained on the other two farms. In
2024 it predicts the primary and dense test windows from 24 March 2024
12:00 UTC on, as B_app; it does not predict the 2025 windows.

### 6 December 2026: the web app was removed

The owner removed the web app from the repository on 6 December 2026,
before anything was scored on 2024 or 2025: the Next.js frontend, the
FastAPI service, the serving-latency timing, the app's forecast entry point
(`predict` in `src/pipeline/predictor.py`) and the weather client's live
forecast and elevation requests. The study's earlier text is not rewritten;
this is what follows from the removal.

- **No decision about an app hangs on the study any more.** The sentences
  of [Question](#question) on which method "the app will use", and the
  decision rule of amendment 4 (5 December), describe a choice that is no
  longer made. Their rules are still applied as written and their outcome
  reported, as statements about the methods, not as a choice for an app.
- **The app-eligible variants** (`A_app`, `B_app`, `C_app`) are still scored
  exactly as amendment 4 specifies: leave one farm out, on the primary test
  windows with an origin from 24 March 2024 12:00 UTC on, against the
  forecast through the library curve, with the same verdict rule. They are
  reported as a secondary analysis of *transfer to a farm the model has not
  seen, without site measurements*.
- **The deleted code was used by no frozen design.** Of the deleted code,
  the study's code imported only the weather client (`src/api/weather.py`),
  and only two of its functions, both kept unchanged; none of the removed
  functions is referenced by the study's scripts or by `src/study/` and
  `src/data/` at the commits where A, B and C were trained. The frozen files
  record the MD5 of every model file and every training input. Every model
  file and every training input matches them, except A's window index,
  which was rebuilt to add the dense grids before the removal (decision 3 of
  6 December above; its other rows are unchanged).

### 6 December 2026: the plan of the one scoring

Written after A, B and C were frozen and their 2024 and 2025 predictions
stored, and before anything was scored on 2024 or 2025. None draws on a 2024
or 2025 score.

**The check before scoring.** `python scripts/study_score_once.py --check`
([`prescore_check.json`](../outputs/study/prescore_check.json), commit
`229a025`) loads, for every run below, every method's stored predictions as
the scorer will, through the freeze guard of `src/study/predictions.py`, and
for the recalibrated runs the dense predictions each forecast-driven method
is fitted on. It reads no measured power. It found every method's file for
every run, covering the run's windows; every model file of `A.json`,
`B.json` and `C.json` with its frozen MD5; every method of the three frozen
configurations scored on every split it must cover; and no score file of
2024 or 2025. Two changes to the scorer were made before it, both before
any 2024 or 2025 score: the rolling recalibration of amendment 3 and the
breakdown by lead day were added to `scripts/study_score.py` (commit
`5fda01d`); and the check's first run found that published WindFM's 2024
file holds all 311 test windows in `evaluate.py`'s farm order, which the
scorer refused because it required the scored windows' row order. The
scorer now takes each window's row by farm, turbine and origin (commit
`229a025`). The validation scores were recomputed with both changes and are
unchanged.

**The one script run.** [Scoring once](#scoring-once) asks for one script
run. It is `python scripts/study_score_once.py`, made once at the commit
that adds this entry. It makes the twelve runs below, writes nothing unless
all of them complete, and writes `outputs/study/scores_<run>.json` for each;
the twelve files are committed unchanged in the next commit. Every run
reports, per farm and with the farms weighted equally, MAE, RMSE and the
probabilistic score over hours 1 to 24, 48, 72 and 168, and for each
comparison the skill with its 95% and 97.5% intervals (the block bootstrap
of [Scoring](#scoring): 14-day blocks of origins per farm, 2,000 resamples,
seed 0).

| Run | Windows | Methods | Comparisons |
|---|---|---|---|
| `test` (primary) | the 253 primary test windows (179, 39, 35) | persistence, climatology, climatological distribution, blend, the forecast through the library curve and through the fitted curve, published WindFM, A, A without history, B, C | B and C against A (success criterion); A, B and C each against the six baselines; B against C; A against A without history; the fitted curve against the library curve and against persistence; the library curve against persistence; B against published WindFM; published WindFM against persistence, the blend, climatology, the climatological distribution and both curves |
| `confirmation` | the 194 Hill of Towie windows of 2025 | as `test`, and A app-eligible | as `test`, and A app-eligible against the library curve |
| `test_dense` | the 7,633 dense 2024 windows (5,397, 1,175, 1,061) | as `test` without published WindFM | as `test` without those of published WindFM |
| `confirmation_dense` | the 5,804 dense 2025 windows | as `confirmation` without published WindFM | as `confirmation` without those of published WindFM |
| `app_test` | the primary test windows with an origin from 24 March 2024 12:00 UTC: 244 (172, 38, 34) | the library curve; A, C and B app-eligible; for reference, the fitted curve, A, B and C | each app-eligible variant against the library curve; C's and B's against A's; B's against C's |
| `app_test_dense` | the dense windows from the same time: 7,355 (5,190, 1,151, 1,014) | as `app_test` | as `app_test` |
| `<run>_recalibrated`, for each run above | as the run | as the run; every forecast-driven method (the two curves and every design and variant) after the rolling recalibration of amendment 3, the others raw | as the run |

Published WindFM is not scored on the dense windows: it was run, with the
published sampler at about 20 s a window, on the test and confirmation
windows only. The recalibration of a 2024 window is fitted on the method's
own 2024 dense forecasts, that of a 2025 window on its 2024 and 2025 dense
forecasts. A recalibrated app-eligible variant has been fitted on the
farm's measured power, so it is no longer a forecast without site
measurements; it is reported for completeness.

**The rules, applied in code written before any score**
(`scripts/study_score_once.py`) and written into the result files:

- *Success criterion* for B and for C against A, its three conditions on
  the farm average, exactly as in [Success criterion](#success-criterion).
  It decides on the raw `test` run only; on the other runs it is reported
  as a description.
- *The winning method* that the confirmation rule refers to is chosen by
  the rule of [Question](#question) on the raw `test` run: from the fitted
  curve, then A, C and B, a candidate replaces the current choice only if it
  beats it. Question does not say which interval "beats" uses, so it is
  fixed here: against A, the success criterion; against anything else, the
  95% interval of the 24 h MAE skill (the primary metric) above 0.
- *Confirmation*: if that method's 24 h MAE skill against the method it
  replaced loses at Hill of Towie in 2025 (95% interval), the write-up says
  that the 2024 result did not hold. If the fitted curve is kept, there is
  nothing to confirm.
- *App-eligible variants*: amendment 4's rule on `app_test`, reported as a
  statement about the variants; no app decision follows from it.

**What docs/study.md reports from these files**, in this order:

1. The primary table: the 24 h MAE per farm and farm average of every
   method of `test` (also in the README).
2. The success criterion for B and C: each condition's skill, interval and
   verdict, and whether each beats gradient boosting.
3. `test` in full: MAE and probabilistic score per farm and horizon, and
   its comparisons with 95% intervals.
4. The confirmation year (`confirmation`), with the confirmation rule.
5. The dense grids (`test_dense`, `confirmation_dense`).
6. The recalibrated runs, next to the raw ones, with the fitted a, b and s.
7. Transfer to an unseen farm without site measurements (`app_test`,
   `app_test_dense` and their recalibrated runs), with amendment 4's rule.

Then these descriptive breakdowns, all read from the same files: per farm;
per horizon; by lead day (MAE, mean error, probabilistic score and 5–95%
band width); calibration (the share of measured hours at or below each
quantile, by lead day); the gap between validation and test for every
method scored on both (farm-averaged MAE and probabilistic score at 24 h and
168 h, with A, B and C the chosen A2, B2 and C1); and the width of the 24 h
MAE skill intervals as the size of difference the primary test could
detect. Anything reported that is not on this list is labelled post hoc.

### 6 December 2026: files renamed after scoring

Made after the one scoring (run at commit `1a8075e`, its twelve score files
committed in `4f33dcc`); nothing was retrained, predicted or scored again.
The benchmark of published WindFM, which this protocol's earlier text calls
"the evaluation", was given one name, and the weather client left the
removed app's `src/api` package. Files were moved with `git mv` in commits
`f1df2a4` (the weather client) and `afb7739` (everything else):

| Before | After |
|---|---|
| `src/api/weather.py`, `src/api/__init__.py` | `src/weather/open_meteo.py`, `src/weather/__init__.py` |
| `src/pipeline/predictor.py`, `src/pipeline/__init__.py` | `src/benchmark/weather_history.py`, `src/benchmark/__init__.py` |
| `src/pipeline/synthetic_power.py` | `src/data/power_curve.py` |
| `scripts/evaluate.py` | `scripts/benchmark_measured_history.py` |
| `scripts/evaluate_app.py` | `scripts/benchmark_weather_history.py` |
| `scripts/evaluate_nwp.py` | `scripts/benchmark_issued_forecast.py` |
| `scripts/pooled_evaluation.py` | `scripts/benchmark_pooled.py` |
| `scripts/skill_robustness.py` | `scripts/benchmark_robustness.py` |
| `scripts/evaluation_tables.py` | `scripts/benchmark_tables.py` |
| `tests/test_weather_api.py` | `tests/test_open_meteo.py` |
| `tests/test_evaluate_windows.py` | `tests/test_benchmark_measured_history.py` |
| `tests/test_evaluate_app.py` | `tests/test_benchmark_weather_history.py` |
| `tests/test_evaluate_nwp.py` | `tests/test_benchmark_issued_forecast.py` |
| `tests/test_pooled_evaluation.py` | `tests/test_benchmark_pooled.py` |
| `tests/test_skill_robustness.py` | `tests/test_benchmark_robustness.py` |
| `tests/test_evaluation_tables.py` | `tests/test_benchmark_tables.py` |
| `docs/evaluation.md` | `docs/benchmark.md` |
| `outputs/evaluation/` | `outputs/benchmark/`, every file at the same place below it except: |
| `outputs/evaluation/app_pipeline_hot2020/` | `outputs/benchmark/weather_history_hot2020/` |
| `outputs/evaluation/kelmarsh_2024/app_pipeline/`, `outputs/evaluation/penmanshiel_2024/app_pipeline/` | `outputs/benchmark/kelmarsh_2024/weather_history/`, `outputs/benchmark/penmanshiel_2024/weather_history/` |
| `outputs/evaluation/seed_check/app_seed1/` | `outputs/benchmark/seed_check/weather_history_seed1/` |
| `results_app_pipeline.json` (in the three folders above and their `seed1/`) | `results_weather_history.json` |

**No result file's content changed.** Every file under `outputs/` and in
the prediction store (`data/study/processed/predictions/`) has the same
SHA-256 under its new path as before the move. The commands, paths and
commits recorded inside them, and the earlier text of this protocol, keep
the old names; read them through the table. So do the identifiers recorded
in result files and frozen configurations: `A_app`, `B_app`, `C_app`,
`app_test`, the benchmark's method keys `windfm_app`, `windfm_app_clip` and
`windfm_app_n30`, and the options `--app`, `--app_results` and
`--app_samples`. `data/turbine_specs.json` still names
`outputs/evaluation/power_curve_hot/` as the source of the Hill of Towie
curve, because its MD5 is a recorded training input of design C. The two
functions of the weather client the study uses, `_hourly_to_windfm` and
`wind_shear_exponent`, are unchanged.

### 6 December 2026: how "pre-registered" is read, and the post hoc analyses added after scoring

Made after the one scoring (run at commit `1a8075e`, its twelve score files
committed in `4f33dcc`). It changes no rule, design, prediction or score;
nothing was retrained, predicted or scored again.

**"Pre-registered" means pre-specified.** The word, in the first line of this
file and elsewhere in it, means that the file was committed to the project's
own git history (commit `dfefcc6`) before any model of the study was trained.
It was not deposited with an external registry, and the repository was not
public at the time. Commit times are those the committing machine recorded;
git does not check them. The current documents say "pre-specified".

"Before anything was scored on 2024 or 2025", in the first paragraph of this
file and in the opening lines of several entries above, is to be read as
before any design of the study was scored on 2024 or 2025. Two scorings of
2024 windows came earlier. The benchmark of published WindFM
([benchmark.md](benchmark.md), commits `be8ee88` and `0d28449`) had scored
published WindFM, the naive baselines (persistence, climatology, its median
and the blend) and the issued forecast through the library power curve on
the Kelmarsh and Penmanshiel windows of 2024 before this file was committed.
After it was committed, the scorer check (`study_score.py --check_stored`,
commit `d047025`, [`scorer_check.json`](../outputs/study/scorer_check.json))
scored those baselines on the same 74 windows (39 at Kelmarsh, 35 at
Penmanshiel) to compare the scorer with the benchmark's stored numbers. No
trained design (A, B, C or their variants) was scored on 2024 or 2025 before
the one scoring, and no method had been scored on Hill of Towie's 2024
windows or on any 2025 window before it.

**Post hoc analyses added after scoring.** None is on the plan of the one
scoring. Each reads only what already existed (the git history, the window
index, the hourly tables, cached weather, stored predictions, the frozen
models or the published weights) and writes only its own report:

- `scripts/posthoc_origin_hour.py` →
  [`posthoc/origin_hour.json`](../outputs/study/posthoc/origin_hour.json): the
  origin hours of every turbine in every split, and the frozen designs'
  errors by origin hour at Hill of Towie, the only farm whose 2024 and 2025
  primary origins fall on more than one hour of day.
- `scripts/posthoc_timestep.py` →
  [`posthoc/timestep.json`](../outputs/study/posthoc/timestep.json): the time
  step of the issued runs, the share of test hours on each output step by
  lead day, and what a coarser time step costs frozen A, frozen C and the
  forecast through the fitted curve on the 2023 validation windows.
- `scripts/posthoc_windfm_fine_head.py` →
  [`posthoc/windfm_fine_head.json`](../outputs/study/posthoc/windfm_fine_head.json):
  how far the fine-token head of the published WindFM differs between its
  full-sequence forward pass and its sampling path, on the published weights
  and the 2023 validation windows.
- `scripts/posthoc_timeline.py` →
  [`posthoc/timeline.json`](../outputs/study/posthoc/timeline.json): the
  study's dated steps read from the git history, with the commit each record
  stores (HEAD when the record was written) and the run's wall time.

The post hoc readings of existing records, labelled as such in docs/study.md
or the paper, are: the mean error by farm and lead day; A's band width by
farm, with the forecast wind at Kelmarsh; the explanation offered for the
recalibration's effect; the check of published WindFM against the
benchmark's stored numbers; and comparisons of the magnitudes on the primary
and the dense windows.

None of these changes a design, a prediction, a score file or the study's
conclusions under this protocol.

### 7 December 2026: supplementary experiments after scoring

Made after the one scoring. It changes no rule, design, prediction or score
of this protocol.

Twelve further models were trained and scored after the scores had been
read: A2, B2 and C1 with seeds 0, 1 and 2, and A2 without the turbine
feature with the same seeds. Their plan (first committed in `eb3d9b6`, before
any of them was trained), the deviations from it and every result are in
[supplementary.md](supplementary.md); the records are under
`outputs/study/supplementary/`. They are post hoc and outside this protocol:
they do not replace the frozen designs, the one scoring or its verdicts.

### 7 December 2026: commit identifiers after the history was rewritten for publication

Made after the one scoring. It changes no rule, design, prediction or score
of this protocol.

The repository's history was rewritten once before publication: a third-party
PDF was taken out of every commit, the five commits of the web application
made on 12 March 2026 were combined into one, and the author's e-mail address
was made the same in every commit. Apart from the absence of that PDF, no
commit from 4 December 2026 on changed in content, message or date, but every
commit's identifier changed. The identifiers in this file, in the other
documents and in the result records are the original ones.
[commit_map.md](commit_map.md) lists the published identifier of each, and a
tag `original/<identifier>` marks every commit that a document or a record
names: `git show original/dfefcc6` shows the commit this file calls `dfefcc6`.

### 7 December 2026: the project's former name removed from the opening

Made after the one scoring. It changes no rule, design, prediction or score
of this protocol.

The first sentence of [Question](#question) named the project by its former
name, the name of the web app the repository started as; that word was
replaced by "The project". Nothing else in the original text changed.

### 7 December 2026: the paper quotes the primary question word for word

Made after the one scoring. It changes no rule, design, prediction or score
of this protocol.

After the scoring, the paper (`paper/paper.tex`) reworded the primary
question of [Question](#question) and left out "given the same information".
The paper now quotes the question word for word and says plainly that the
designs as built did not receive the same information: only design A is
given the turbine's identity, as the design table above already lists; A
reads three summaries of the measured history where B and C read 240 h of
it; only A reads weather from before the origin (the hours since the run was
initialised); and in training every turbine's windows start at its own hour
of day, a different hour for each turbine of a farm, so a design that reads
the hour of day can infer the turbine from it, which C did
([`posthoc/start_hour.json`](../outputs/study/posthoc/start_hour.json)). The
question answered is therefore narrower than the one written above.

### 8 December 2026: a second round of supplementary experiments

Made after the one scoring. It changes no rule, design, prediction or score
of this protocol.

Twenty-one further models were trained, and both WindFMs sampled again, after
the scores and the results of the first round of supplementary experiments
had been read. Experiment H trained A2, A2 without the turbine feature, B2, C1
and C1 with a learned turbine embedding, with seeds 0, 1 and 2, on 2017–2022
training windows whose start hours were drawn at random, so that the start
hour no longer identifies the turbine; experiment T sampled published WindFM
and the frozen B2 with the WindFM paper's sampling settings beside the
study's; experiment F trained A2, C1 and B2 on the issued forecasts of the
dense 2024 windows, alone and together with the random-hour windows, and
tested them at Hill of Towie in 2025, so it trains on the 2024 test year.
Their plan (first committed in `f71be44`, before any of their code was written
or any of their models was trained), the run (at commit `f194c31`) and every
result are in [supplementary.md](supplementary.md), section "Round 2"; the
records are under `outputs/study/supplementary/server2/`. They are post hoc
and outside this protocol: they do not replace the frozen designs, the one
scoring or its verdicts.
