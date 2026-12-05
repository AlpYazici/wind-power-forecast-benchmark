# Study protocol: turbine power from an issued weather forecast

**Pre-registered.** This file was committed before any model of the study was
trained and before anything was scored on 2024 or 2025. Later changes are
listed under [Changes](#changes) with their date and reason; none may draw on
a 2024 or 2025 result. The data it refers to are built by the commands under
[Reproduce the study](../README.md#reproduce-the-study) and described in
[data.md](data.md#the-forecasting-study).

## Question

WindSight forecasts one turbine's hourly power for the next 168 h. On measured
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

None yet.
