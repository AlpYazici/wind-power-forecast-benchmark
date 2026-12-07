# Benchmark: published WindFM against naive baselines and an issued forecast

This page scores WindFM's zero-shot forecasts and four naive forecasts on the
same forecast windows. The first and largest dataset is the Hill of Towie
wind farm (Scotland): all 21 turbines, 216 windows, 2020.
Raw numbers: [`outputs/benchmark/baselines_hot2020/`](../outputs/benchmark/baselines_hot2020/).
The same comparison on two more farms, Kelmarsh and Penmanshiel in 2024, is
in [Two more farms](#two-more-farms-kelmarsh-and-penmanshiel-2024); it does
not confirm WindFM's advantage over persistence. On those two farms an
issued weather forecast put through the power curve beats WindFM on MAE
and RMSE at every horizon
([below](#an-issued-weather-forecast-and-windfm-on-weather-history-at-kelmarsh-and-penmanshiel)).
[All farms pooled](#all-farms-pooled) combines the three farms; a fourth,
La Haute Borne, could not be scored.

*WindFM on a history built from weather* is the forecast of the web app this
repository started as, which charted a turbine's power at any location from
Open-Meteo weather. The app has been removed from the repository; the
forecast's steps stay in `src/benchmark/weather_history.py`, so
[its benchmark](#windfm-on-a-history-built-from-weather) can be rerun. The
result files keep the app's name in their method keys (`windfm_app`,
`windfm_app_clip`, `windfm_app_n30`), and the scripts keep it in three
options (`--app`, `--app_results`, `--app_samples`).

## Result

- **Persistence:** WindFM beats it at every horizon. At 24 h WindFM's MAE is
  **7.2% lower** (95% CI 0.2% to 13.5%). At 168 h it is 17% lower. A second
  sampling seed gives 7.4% at 24 h; pooled over both seeds it is 7.3%
  (95% CI 0.7% to 13.3%). See
  [Sampling noise and bootstrap block length](#sampling-noise-and-bootstrap-block-length).
- **Climatology** (2019 mean): WindFM beats it on MAE from 24 to 72 h and ties
  at 168 h. On RMSE it beats climatology at 24 h, ties at 48 and 72 h and
  **loses at 168 h**.
- **Blend** (Nielsen persistence-to-climatology reference): WindFM **ties on
  MAE at every horizon** (+3% to +5%, with every interval including 0). It
  **loses on RMSE at every horizon**: its RMSE is 7% to 9% higher.
- **Probabilistic:** WindFM's CRPS beats the climatological distribution from
  24 to 72 h and ties at 168 h. Its 5–95% band covers 82.7% (24 h) to 86.0%
  (168 h) of the measured hours. With 50 samples, a perfectly calibrated band
  would cover about 86.5% (see Caveats).

- **WindFM on a history built from weather** (not measured): no
  significant MAE difference from WindFM on measured history (skill +0.02,
  95% CI −0.04 to +0.07 at 24 h), with a power curve fitted to this farm's
  2019 SCADA and archive weather as history. Its 24 h advantage over
  persistence is not robust: pooled over two sampling seeds it is a tie.
  Its bands hold only 71–73% of the measured hours. See
  [WindFM on a history built from weather](#windfm-on-a-history-built-from-weather).

<!-- check_doc_numbers: start -->
- **Two more farms** (Kelmarsh 51 windows, Penmanshiel 45 windows, 2024):
  WindFM **ties persistence** on MAE at Kelmarsh at every horizon, and at
  Penmanshiel at every horizon but 72 h, where the win does not survive a
  second sampling seed. Against the blend it beats on MAE only at Kelmarsh
  at 24 h, narrowly; at Penmanshiel it loses on RMSE at every horizon. Its
  5–95% bands are too narrow at every horizon on both farms (78–81%
  coverage). See
  [Two more farms](#two-more-farms-kelmarsh-and-penmanshiel-2024).

- **Issued weather forecast** (Kelmarsh 39 and Penmanshiel 35 windows, the
  ones with an ECMWF IFS HRES run issued before the origin): its hub-height
  wind through the power curve had a day-ahead MAE of 10.6% to 14.0% of the
  rating, against 15.9% and 20.7% for WindFM on the same windows. WindFM
  **loses to it on MAE and RMSE at every horizon** up to 168 h (24 h MAE
  skill −0.50 and −0.47). On CRPS it ties in 12 of the 16 comparisons
  (two farms, two curves, four horizons) and loses in 4. WindFM on a
  history built from weather had a higher MAE than WindFM on measured
  history at Kelmarsh at every horizon and at Penmanshiel at 72 h. See
  [An issued weather forecast](#an-issued-weather-forecast-and-windfm-on-weather-history-at-kelmarsh-and-penmanshiel).

- **All farms pooled** (312 windows, 69% of them Hill of Towie's): pooled
  by window, WindFM beats persistence on MAE at every horizon. With each
  farm weighted equally it **ties persistence at 24 and 48 h** (24 h skill
  +0.029, 95% CI −0.024 to +0.076) and beats it at 72 and 168 h. In both
  weightings it ties the blend on MAE and **loses to it on RMSE at every
  horizon**. See [All farms pooled](#all-farms-pooled).

So the defensible 24 h sentence for Hill of Towie is: *WindFM cut the mean
absolute error by about 7% relative to persistence (95% CI 1–13% over two
sampling seeds) but was no better than the standard
persistence-to-climatology reference.* On the two other farms the
difference from persistence was not significant, and an issued weather
forecast through the power curve was clearly better than WindFM. Over the
three farms with equal weights, WindFM's day-ahead MAE was not
significantly lower than persistence's.
<!-- check_doc_numbers: end -->

## Setup

**Data.** Hill of Towie open dataset (Zenodo record 22662930, CC-BY-4.0).
It has 21 Siemens SWT-2.3-VS-82 turbines rated at 2.3 MW.
`src/data/hot_loader.py` turns the 10-minute SCADA into hourly means. The
evaluation year is `2020.zip`. The baselines are fitted on `2019.zip`, whose
last hour (2020-01-01 00:00) comes before the first forecast origin
(2020-01-11). `benchmark_measured_history.py` refuses to run if they overlap.

**What WindFM sees.** WindFM gets the turbine's own measured history: 240 h of
wind speed, yaw position (used as a wind-direction proxy), power, air density,
temperature and a constant pressure. These numbers describe WindFM
continuing measured SCADA; a history derived from weather is scored in
[WindFM on a history built from weather](#windfm-on-a-history-built-from-weather).

**Windows.** Each turbine *k* (0 to 20) gets forecast origins at
2020-01-01 00:00 UTC + 240 h + round(*k* × 720 / 21) h + *j* × 720 h.
A window is kept only if all 408 hours (240 of context, 168 of forecast) are
present. Of 245 grid origins, 216 qualified, giving 7 to 12 windows per
turbine. A turbine's windows are 30 days apart and never overlap. Across the
farm the origins are staggered by about 34 h, so all 216 windows start at
different times.

WindFM draws 50 samples (temperature 1, top-p 1, seed 0, Apple MPS) for
168 h once per window. The 24, 48 and 72 h scores use the first hours of that
forecast. WindFM's sampler and tokenizer decoder are both causal, so those
hours have the same distribution as a shorter run.

**Methods.** None of them uses information from the forecast period.

| Method | Forecast for hours 1..h after the origin |
|---|---|
| WindFM | Median of the 50 samples. |
| persistence | Last measured hourly power before the origin, repeated. |
| climatology | The turbine's mean hourly power over all of 2019 (0.47 to 0.82 MW across turbines). |
| climatology (median) | The median of the same 2019 hours. A constant forecast has its lowest MAE at the median. |
| blend | clim + ρ(k) × (p_last − clim), where ρ(k) is the lag-k autocorrelation of the turbine's 2019 hourly power (farm mean ρ(1) = 0.92, ρ(24) = 0.28, ρ(168) = 0.02). Source: Nielsen et al. 1998, *Wind Energy* 1:29–34. |
| climatological distribution | All 2019 hourly values of the turbine (about 8,700), used as an ensemble. Only used for CRPS and the 90% band. |

**Metrics.** MAE and RMSE pool all forecast hours 1..h of all 216 windows.
They are given in MW and as a share of the 2.3 MW rating.

Skill = 1 − error(WindFM) / error(baseline). For example, +0.10 means
WindFM's error is 10% lower than the baseline's. RMSE skill compares RMSEs.

The 95% intervals come from a block bootstrap with 2,000 resamples. Windows
are grouped into 14-day blocks of origin time (25 blocks), so windows with
overlapping weather stay together. The intervals cover the choice of windows
only, not WindFM's sampling noise; a second seed and other block lengths are
in [Sampling noise and bootstrap block length](#sampling-noise-and-bootstrap-block-length).

**Verdict:** *beats* or *loses* means the whole interval lies above or below
0. Anything else is a *tie*.

"Turbines > 0" shows on how many of the 21 turbines WindFM's MAE skill,
computed on that turbine's own windows, is positive. The range of those
per-turbine skills follows in brackets.

## Results

Errors per method, Hill of Towie 2020, 216 windows, 21 turbines.

| Horizon | Method | MAE (MW) | MAE (% of 2.3 MW) | RMSE (MW) | RMSE (% of 2.3 MW) |
|---|---|---|---|---|---|
| 24 h | **WindFM** | **0.445** | **19.3** | **0.636** | **27.7** |
| 24 h | persistence | 0.479 | 20.8 | 0.710 | 30.9 |
| 24 h | climatology | 0.576 | 25.0 | 0.698 | 30.4 |
| 24 h | climatology (median) | 0.546 | 23.7 | 0.758 | 32.9 |
| 24 h | blend | 0.459 | 20.0 | 0.589 | 25.6 |
| 48 h | **WindFM** | **0.485** | **21.1** | **0.683** | **29.7** |
| 48 h | persistence | 0.557 | 24.2 | 0.792 | 34.4 |
| 48 h | climatology | 0.573 | 24.9 | 0.698 | 30.3 |
| 48 h | climatology (median) | 0.546 | 23.7 | 0.760 | 33.0 |
| 48 h | blend | 0.504 | 21.9 | 0.634 | 27.6 |
| 72 h | **WindFM** | **0.503** | **21.9** | **0.703** | **30.6** |
| 72 h | persistence | 0.600 | 26.1 | 0.840 | 36.5 |
| 72 h | climatology | 0.575 | 25.0 | 0.702 | 30.5 |
| 72 h | climatology (median) | 0.551 | 23.9 | 0.766 | 33.3 |
| 72 h | blend | 0.527 | 22.9 | 0.658 | 28.6 |
| 168 h | **WindFM** | **0.534** | **23.2** | **0.738** | **32.1** |
| 168 h | persistence | 0.646 | 28.1 | 0.884 | 38.4 |
| 168 h | climatology | 0.572 | 24.9 | 0.697 | 30.3 |
| 168 h | climatology (median) | 0.542 | 23.6 | 0.755 | 32.8 |
| 168 h | blend | 0.549 | 23.9 | 0.675 | 29.4 |

Skill of WindFM against each baseline, with the 95% block-bootstrap interval.

| Horizon | Baseline | MAE skill [95% CI] | Verdict | RMSE skill [95% CI] | Verdict | Turbines > 0 (range) |
|---|---|---|---|---|---|---|
| 24 h | persistence | +0.072 [+0.002, +0.135] | beats | +0.104 [+0.037, +0.170] | beats | 15/21 (−0.35 to +0.32) |
| 24 h | climatology | +0.227 [+0.165, +0.295] | beats | +0.089 [+0.032, +0.146] | beats | 21/21 (+0.01 to +0.56) |
| 24 h | climatology (median) | +0.185 [+0.108, +0.255] | beats | +0.160 [+0.081, +0.223] | beats | 16/21 (−0.15 to +0.42) |
| 24 h | blend | +0.031 [−0.018, +0.086] | tie | −0.079 [−0.126, −0.029] | loses | 12/21 (−0.31 to +0.38) |
| 48 h | persistence | +0.130 [+0.062, +0.194] | beats | +0.139 [+0.082, +0.194] | beats | 16/21 (−0.19 to +0.32) |
| 48 h | climatology | +0.153 [+0.092, +0.225] | beats | +0.022 [−0.021, +0.071] | tie | 20/21 (−0.01 to +0.40) |
| 48 h | climatology (median) | +0.112 [+0.056, +0.169] | beats | +0.102 [+0.041, +0.154] | beats | 18/21 (−0.14 to +0.41) |
| 48 h | blend | +0.038 [−0.018, +0.102] | tie | −0.076 [−0.110, −0.037] | loses | 14/21 (−0.12 to +0.28) |
| 72 h | persistence | +0.161 [+0.101, +0.219] | beats | +0.163 [+0.115, +0.214] | beats | 17/21 (−0.15 to +0.41) |
| 72 h | climatology | +0.125 [+0.060, +0.201] | beats | −0.002 [−0.049, +0.048] | tie | 20/21 (−0.02 to +0.35) |
| 72 h | climatology (median) | +0.086 [+0.028, +0.147] | beats | +0.082 [+0.017, +0.138] | beats | 16/21 (−0.16 to +0.36) |
| 72 h | blend | +0.046 [−0.015, +0.114] | tie | −0.069 [−0.105, −0.031] | loses | 14/21 (−0.11 to +0.25) |
| 168 h | persistence | +0.174 [+0.114, +0.239] | beats | +0.165 [+0.112, +0.229] | beats | 15/21 (−0.10 to +0.42) |
| 168 h | climatology | +0.067 [−0.005, +0.152] | tie | −0.059 [−0.108, −0.007] | loses | 15/21 (−0.04 to +0.37) |
| 168 h | climatology (median) | +0.016 [−0.038, +0.072] | tie | +0.023 [−0.036, +0.076] | tie | 10/21 (−0.13 to +0.22) |
| 168 h | blend | +0.029 [−0.042, +0.110] | tie | −0.093 [−0.137, −0.047] | loses | 13/21 (−0.10 to +0.32) |

WindFM as a probabilistic forecast. The 5–95% and 25–75% bands are the
percentiles of the 50 samples. The climatological 90% band is the 5th to 95th
percentile of the turbine's 2019 hours.

| Horizon | WindFM CRPS (MW) | Clim. distribution CRPS (MW) | CRPS skill [95% CI] | Verdict | WindFM 90% coverage | WindFM 90% width (MW) | WindFM 50% coverage | WindFM 50% width (MW) | Clim. 90% coverage / width (MW) |
|---|---|---|---|---|---|---|---|---|---|
| 24 h | 0.314 | 0.373 | +0.159 [+0.093, +0.222] | beats | 82.7% | 1.550 | 46.2% | 0.727 | 94.3% / 2.069 |
| 48 h | 0.337 | 0.373 | +0.097 [+0.048, +0.148] | beats | 85.0% | 1.641 | 47.2% | 0.789 | 94.1% / 2.069 |
| 72 h | 0.348 | 0.376 | +0.074 [+0.019, +0.129] | beats | 85.7% | 1.664 | 47.0% | 0.805 | 93.8% / 2.069 |
| 168 h | 0.368 | 0.372 | +0.011 [−0.042, +0.068] | tie | 86.0% | 1.721 | 47.1% | 0.860 | 94.0% / 2.069 |

## Caveats

- **Measured history.** WindFM's input here is measured SCADA. A history
  built from weather is tested in
  [WindFM on a history built from weather](#windfm-on-a-history-built-from-weather).
- **Band coverage with 50 samples.** The bands are `np.percentile` of 50
  samples. Even a perfectly calibrated forecast would show 86.5% coverage
  for the 5–95% band and 48.0% for the 25–75% band: 0.9 × 49/51 and
  0.5 × 49/51 (a 400,000-draw simulation in `provenance.json` agrees).
  Against that reference, WindFM is slightly too narrow at 24 h (82.7%,
  46.2%) and close to calibrated from 48 h on.
- **Point forecast.** WindFM's point forecast is the sample median, which is
  the best choice for MAE but not for RMSE. Using the sample mean, WindFM's
  RMSE would be 0.613, 0.643, 0.655 and 0.684 MW against the blend's 0.589,
  0.634, 0.658 and 0.675 MW. That is close to the blend from 48 h on, but no
  interval was computed for it (`rmse_sample_mean` in the JSON).
- **CRPS estimate.** `metrics.crps` uses the 1/N² estimator, which
  overstates a 50-sample CRPS by E|X − X′| / 100. Estimated from WindFM's band
  widths, that is roughly 0.005 MW, or about 1.5% of its CRPS. With about
  8,700 values, the 2019 distribution is barely affected, so this works
  against WindFM.
- **Scope was reduced to fit about one hour of compute (51.8 min):**
  - one year (2020) and one sampling seed (a second seed was run later, see
    [Sampling noise and bootstrap block length](#sampling-noise-and-bootstrap-block-length));
  - 50 samples;
  - one forecast origin per turbine every 720 h.
  Kelmarsh and Penmanshiel were run later, see
  [Two more farms](#two-more-farms-kelmarsh-and-penmanshiel-2024).
- **2020 was windier than 2019.** The farm-mean hourly power was 0.654 MW in
  2020 against 0.623 MW in 2019. That is normal year-to-year variation, which
  a climatology cannot know about.
- **Environment.** These numbers come from an existing interpreter (Python
  3.12, torch 2.13, pandas 3.0.5), not from a fresh install of
  `requirements.txt`. See `provenance.json`.

## WindFM on a history built from weather

Everything above gives WindFM the turbine's measured history. This forecast
uses no measured power: it takes 10 days of Open-Meteo weather, turns
hub-height wind into power with the turbine's power curve and lets WindFM
continue that synthetic series, as the former web app did.
[`scripts/benchmark_weather_history.py`](../scripts/benchmark_weather_history.py)
runs it for past forecast origins on the same 216 windows and scores it
against the measured output.
Raw numbers: [`outputs/benchmark/weather_history_hot2020/`](../outputs/benchmark/weather_history_hot2020/).

### Result

- **Weather history instead of measured history: no significant difference
  in point accuracy, under conditions that favour the weather history.**
  With the same 50 samples, scored the same way, WindFM's MAE on
  weather-derived history is 0.436 / 0.482 / 0.503 / 0.522 MW at
  24 / 48 / 72 / 168 h. On measured history it is 0.445 / 0.485 / 0.503 /
  0.534 MW. Every MAE and CRPS difference is a tie (MAE skill +0.019,
  95% CI −0.037 to +0.068 at 24 h), which is not the same as showing they are
  equal. RMSE ties up to 72 h and is 3% lower on weather history at 168 h.
  The power curve was fitted to this farm's 2019 SCADA, the history is
  archive (analysis) weather rather than the live forecast API, and the
  measured-history input has a yaw-averaging flaw (see the caveats below).
- **The bands got worse.** On weather history the 5–95% band holds the
  measured output 74–76% of the time. On measured history it holds 83–86%,
  and a calibrated 50-sample band would hold about 86.5%. The band is 0.2 to
  0.3 MW narrower. The 25–75% band holds 39–41%, against about 48% if
  calibrated.
- **The band of the web app's settings is too narrow.** With 30 samples
  and the cut-in/cut-out step, the 5–95% band held 71–73% of measured
  hours. A calibrated 30-sample band would hold about 84%.
- **Against the naive baselines.** This is the clipped forecast, which
  uses no weather of the forecast hours (see Methods):
  - It beats persistence from 48 h on (19% lower MAE at 168 h). At 24 h its
    MAE is 9% lower (95% CI 0% to 16%), but this does not survive a second
    sampling seed: seed 1 gives 8.1%, a tie, and the two seeds pooled give
    8.6% (95% CI −0.2% to 15.7%), also a tie.
  - It beats climatology on MAE at every horizon.
  - Against the persistence-to-climatology blend it beats on MAE at 24 h
    with this seed, but the interval touches 0 (+5% [0%, +11%]); with seed 1
    and with both seeds pooled it is a tie. From 48 h on it ties.
  - **It loses to the blend on RMSE at every horizon**, with an RMSE 6% to 7%
    higher.
- **Weather alone does far better.** Put the archive wind of the forecast
  hours through the same power curve, with no neural network, and MAE is
  0.25 MW at every horizon. That is about half the error of WindFM on
  weather history. This number
  uses analysed weather of the forecast hours, so it is a ceiling, not a
  forecast. It does show where the information is. Apart from zeroing calm
  hours, WindFM on weather history does not use the forecast weather at all. (At Kelmarsh and
  Penmanshiel an issued forecast through the library curve did better than
  the archive wind from 24 to 72 h, so this ceiling is approximate; see
  [below](#an-issued-weather-forecast-and-windfm-on-weather-history-at-kelmarsh-and-penmanshiel).)
- **The cut-in/cut-out step helps, but only with perfect weather.** The web
  app set a sample to 0 where the forecast-hour wind is below cut-in.
  With the archive wind, that lowers MAE by 5–6% (0.436 to 0.414 MW at 24 h,
  0.522 to 0.491 MW at 168 h). That is enough to beat measured-history WindFM
  by 5–8%. The gain comes from knowing the calm hours in advance, so it is
  optimistic: a real forecast only has a forecast of the wind.

So the defensible sentence about this forecast is: *on Hill of Towie 2020,
with a power curve fitted to the farm's 2019 SCADA, archive weather as
history and no weather of the forecast hours, WindFM on a history built from
weather showed no
significant MAE difference from WindFM on measured history (MAE 0.44 MW at
24 h, 19% of rating; skill +0.02, 95% CI −0.04 to +0.07). Its MAE was 19%
lower than persistence at 168 h; at 24 h it was about 9% lower, but the 95%
interval over two sampling seeds includes zero. Its 5–95% band held only
71–73% of measured hours, and it lost to the persistence-to-climatology
reference on RMSE.*

### Setup

**Code path.** For each window the script takes the Open-Meteo weather of the
240 hours before the origin and the 168 hours from it. It then calls the
functions of `src/benchmark/weather_history.py`:
- `weather._hourly_to_windfm`: hub-height wind at 59 m from the 10 m and 80 m
  wind, air density and units;
- `weather_history.prepare_model_inputs`: splits the weather one hour before the
  origin and sets the history's power to the power curve of its wind;
- `weather_history.sample_power`: WindFM, temperature 1, top-p 1;
- `weather_history.constrain_samples`.

Only the weather request and the split time differ from the web app.

**Weather.** The script makes one request to the Open-Meteo Historical
Weather API (archive). It asks for the weather client's variables, for 2020-01-01 to
2021-01-01, at the farm centroid (57.5058 N, 3.0684 W). The response is cached
in `data/open_meteo/raw/`, which is git-ignored.

For this site and year the archive's default model is ECMWF IFS at 9 km
(grid cell 57.469 N, 3.083 W, 308 m). It returned the same values as
`models=ecmwf_ifs`. That archive is assembled from the first hours of
operational runs, so it is close to an analysis. The web app took the past
10 days from the forecast API (`past_days`) instead: similar data, but not
the same.

**No archived forecasts for 2020.** Open-Meteo appears to have none for
this site and year:
- The Historical Forecast API returned only nulls for the probed day
  (2020-06-01) for every named model tried (GFS, ICON, ECMWF IFS 0.25°,
  UKMO, Météo-France). Its default returned the archive values (probed for
  2020-01-01).
- The Previous Runs API also returned nulls for 2020-06-01.

Only these single days were probed, so this is strong evidence, not proof,
that no archived forecasts exist for the whole year. A later, wider probe
found one exception: JMA GSM, a coarse global model that was not tried
here, has 10 m wind forecasts at lead days 1 to 4 on every probed day of
2019 and 2020, but no hub-height wind ([data.md](data.md#archived-weather-forecasts-on-open-meteo)).

The requests and answers are in
[`open_meteo_coverage.json`](../outputs/benchmark/weather_history_hot2020/open_meteo_coverage.json).
This is why the weather-driven baseline below uses archive wind. It was
meant as an upper bound, but that bound is only approximate
([below](#an-issued-weather-forecast-and-windfm-on-weather-history-at-kelmarsh-and-penmanshiel)).

**Turbine and windows.** All 21 turbines are modelled as SWT-2.3-VS-82 at one
grid cell, so they all get the same weather. The windows, origins, reference
year, baselines and block bootstrap are those of `benchmark_measured_history.py`. The script
checks that the 216 windows match the measured-history run and that the
baselines' per-window errors agree (largest difference 3 × 10⁻¹³ MW).

**Samples.** WindFM draws 50 samples per window (seed 0, Apple MPS), as in the
measured-history run. The web app's 30 samples are scored from the first
30 of the same samples.

**Methods.**

| Method | Forecast for hours 1..h after the origin |
|---|---|
| WindFM, measured history | Read from `baselines_hot2020/results_windfm.json`, not re-run. Raw samples. |
| WindFM, weather history (raw) | The samples before clipping, scored exactly like the measured-history run. Comparing these two rows isolates the effect of the history. Key `windfm_weather`. |
| WindFM, weather history (clipped) | The same samples clipped to [0, 2.3 MW]. It uses no weather of the forecast hours, so it is the fair estimate of this forecast. Key `windfm_app_clip`. |
| WindFM, weather history (cut-in/cut-out) | Clipped, and set to 0 where the forecast-hour wind is below cut-in (3 m/s) or above cut-out (25 m/s), as the web app did. Here that wind is the archive wind; a real forecast has only a forecast of it. So this row is optimistic. Key `windfm_app`, and `windfm_app_n30` for its first 30 samples. The archive wind was below cut-in in 10.8% of the 2020 hours, and in those hours the farm's measured power averaged 0.017 MW. |
| persistence, climatology, blend | As above, from measured power. |
| archive wind → power curve | The power curve applied to the archive wind of the forecast hours. This is the calculation that builds the weather history. **Not a forecast:** it uses analysed weather of the forecast hours, which no forecast has, so it was meant as an upper bound for a forecast driven by weather. At Kelmarsh and Penmanshiel an issued forecast through the library curve did better from 24 to 72 h, so the bound is only approximate ([below](#an-issued-weather-forecast-and-windfm-on-weather-history-at-kelmarsh-and-penmanshiel)). |

### Results

MAE in MW (and as a share of the 2.3 MW rating), 216 windows, 21 turbines.

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM, measured history | 0.445 (19.3%) | 0.485 (21.1%) | 0.503 (21.9%) | 0.534 (23.2%) |
| WindFM, weather history (raw) | 0.436 (19.0%) | 0.482 (21.0%) | 0.503 (21.9%) | 0.522 (22.7%) |
| **WindFM, weather history (clipped)** | **0.436 (18.9%)** | **0.482 (20.9%)** | **0.503 (21.9%)** | **0.522 (22.7%)** |
| WindFM, weather history (cut-in/cut-out), optimistic | 0.414 (18.0%) | 0.457 (19.9%) | 0.476 (20.7%) | 0.491 (21.4%) |
| WindFM, weather history (cut-in/cut-out), first 30 samples | 0.412 (17.9%) | 0.458 (19.9%) | 0.478 (20.8%) | 0.495 (21.5%) |
| persistence | 0.479 (20.8%) | 0.557 (24.2%) | 0.600 (26.1%) | 0.646 (28.1%) |
| climatology (2019 mean) | 0.576 (25.0%) | 0.573 (24.9%) | 0.575 (25.0%) | 0.572 (24.9%) |
| climatology (2019 median) | 0.546 (23.7%) | 0.546 (23.7%) | 0.551 (23.9%) | 0.542 (23.6%) |
| blend | 0.459 (20.0%) | 0.504 (21.9%) | 0.527 (22.9%) | 0.549 (23.9%) |
| archive wind → power curve (approximate upper bound, not a forecast) | 0.251 (10.9%) | 0.250 (10.9%) | 0.251 (10.9%) | 0.250 (10.9%) |

RMSE in MW.

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM, measured history | 0.636 | 0.683 | 0.703 | 0.738 |
| WindFM, weather history (raw) | 0.622 | 0.677 | 0.698 | 0.714 |
| **WindFM, weather history (clipped)** | **0.622** | **0.677** | **0.698** | **0.714** |
| WindFM, weather history (cut-in/cut-out), optimistic | 0.610 | 0.665 | 0.686 | 0.701 |
| WindFM, weather history (cut-in/cut-out), first 30 samples | 0.609 | 0.666 | 0.688 | 0.705 |
| persistence | 0.710 | 0.792 | 0.840 | 0.884 |
| climatology (2019 mean) | 0.698 | 0.698 | 0.702 | 0.697 |
| climatology (2019 median) | 0.758 | 0.760 | 0.766 | 0.755 |
| blend | 0.589 | 0.634 | 0.658 | 0.675 |
| archive wind → power curve (approximate upper bound, not a forecast) | 0.392 | 0.386 | 0.387 | 0.389 |

Bands: 5–95% coverage / 25–75% coverage (mean 5–95% width). A calibrated
band would cover about 86.5% / 48% with 50 samples and about 84% / 47% with
30.

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM, measured history | 82.7% / 46.2% (1.55 MW) | 85.0% / 47.2% (1.64 MW) | 85.7% / 47.0% (1.66 MW) | 86.0% / 47.1% (1.72 MW) |
| WindFM, weather history (raw) | 74.3% / 39.5% (1.26 MW) | 76.1% / 40.5% (1.39 MW) | 75.9% / 39.7% (1.44 MW) | 75.6% / 38.7% (1.52 MW) |
| WindFM, weather history (clipped) | 73.9% / 40.0% (1.24 MW) | 75.5% / 40.7% (1.37 MW) | 75.3% / 39.7% (1.42 MW) | 75.0% / 38.6% (1.49 MW) |
| WindFM, weather history (cut-in/cut-out), optimistic | 72.8% / 43.0% (1.14 MW) | 74.6% / 44.2% (1.26 MW) | 74.4% / 43.6% (1.29 MW) | 74.5% / 43.0% (1.35 MW) |
| **WindFM, weather history (cut-in/cut-out), first 30 samples** | **70.6% / 42.9% (1.10 MW)** | **72.8% / 43.3% (1.22 MW)** | **72.5% / 42.6% (1.25 MW)** | **72.4% / 42.1% (1.31 MW)** |

CRPS in MW: measured history 0.314 / 0.337 / 0.348 / 0.368; weather history
(raw) 0.315 / 0.343 / 0.356 / 0.369; cut-in/cut-out 0.298 / 0.325 / 0.336 /
0.346; climatological distribution 0.373 / 0.373 / 0.376 / 0.372.

Skill = 1 − error(model) / error(reference), with the 95% block-bootstrap
interval and the verdict. All comparisons are paired on the same 216 windows.
The JSON has more pairs. Skill of the clipped forecast against
measured-history WindFM is within 0.002 of the raw-sample row.

| Model vs reference | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| Weather history (raw) vs measured history | MAE | +0.019 [−0.037, +0.068] tie | +0.006 [−0.029, +0.039] tie | +0.000 [−0.032, +0.030] tie | +0.022 [−0.003, +0.046] tie |
| Weather history (raw) vs measured history | RMSE | +0.021 [−0.019, +0.061] tie | +0.009 [−0.018, +0.034] tie | +0.007 [−0.016, +0.031] tie | +0.032 [+0.015, +0.052] beats |
| Weather history (raw) vs measured history | CRPS | −0.004 [−0.054, +0.041] tie | −0.017 [−0.052, +0.016] tie | −0.023 [−0.056, +0.007] tie | −0.002 [−0.029, +0.023] tie |
| Weather history (clipped) vs persistence | MAE | +0.091 [+0.002, +0.164] beats | +0.135 [+0.058, +0.203] beats | +0.162 [+0.091, +0.225] beats | +0.192 [+0.124, +0.263] beats |
| Weather history (clipped) vs persistence | RMSE | +0.123 [+0.046, +0.196] beats | +0.146 [+0.084, +0.205] beats | +0.168 [+0.114, +0.223] beats | +0.192 [+0.134, +0.258] beats |
| Weather history (clipped) vs climatology | MAE | +0.243 [+0.189, +0.307] beats | +0.159 [+0.094, +0.237] beats | +0.126 [+0.055, +0.206] beats | +0.087 [+0.014, +0.169] beats |
| Weather history (clipped) vs climatology | RMSE | +0.109 [+0.059, +0.158] beats | +0.030 [−0.014, +0.080] tie | +0.005 [−0.042, +0.054] tie | −0.024 [−0.071, +0.027] tie |
| Weather history (clipped) vs climatological distribution | CRPS | +0.158 [+0.108, +0.206] beats | +0.083 [+0.031, +0.137] beats | +0.054 [−0.003, +0.113] tie | +0.010 [−0.044, +0.068] tie |
| Weather history (clipped) vs climatology (median) | MAE | +0.201 [+0.147, +0.254] beats | +0.118 [+0.065, +0.172] beats | +0.087 [+0.034, +0.145] beats | +0.038 [−0.010, +0.092] tie |
| Weather history (clipped) vs blend | MAE | +0.051 [+0.000, +0.106] beats | +0.044 [−0.016, +0.114] tie | +0.046 [−0.019, +0.119] tie | +0.050 [−0.022, +0.130] tie |
| Weather history (clipped) vs blend | RMSE | −0.056 [−0.100, −0.012] loses | −0.067 [−0.102, −0.029] loses | −0.062 [−0.099, −0.026] loses | −0.057 [−0.101, −0.011] loses |
| Weather history (cut-in/cut-out) vs measured history | MAE | +0.070 [+0.007, +0.127] beats | +0.057 [+0.018, +0.095] beats | +0.054 [+0.019, +0.088] beats | +0.079 [+0.049, +0.110] beats |
| Weather history (cut-in/cut-out) vs measured history | RMSE | +0.041 [−0.009, +0.086] tie | +0.026 [−0.004, +0.056] tie | +0.024 [−0.001, +0.050] tie | +0.050 [+0.030, +0.074] beats |
| Weather history (cut-in/cut-out) vs blend | MAE | +0.099 [+0.043, +0.156] beats | +0.092 [+0.030, +0.168] beats | +0.097 [+0.028, +0.175] beats | +0.106 [+0.027, +0.191] beats |
| Weather history (cut-in/cut-out) vs blend | RMSE | −0.035 [−0.077, +0.008] tie | −0.047 [−0.085, −0.009] loses | −0.043 [−0.084, −0.005] loses | −0.038 [−0.085, +0.011] tie |
| Weather history (cut-in/cut-out) vs archive wind → power curve | MAE | −0.650 [−0.762, −0.551] loses | −0.827 [−0.944, −0.713] loses | −0.896 [−1.021, −0.773] loses | −0.964 [−1.095, −0.841] loses |

Per turbine, weather history beat measured history on MAE for 11 to 16 of the
21 turbines, depending on the horizon. The range was −0.83 to +0.24 at 24 h,
so single turbines can do much worse.

### Reading

- **History.** On these windows the weather-derived history did not cost
  point accuracy. The archive's hub-height wind is close to the turbines'
  measured nacelle wind: the 2020 means are 6.80 and 6.84 m/s, and the hourly
  correlation is 0.91. The power curve was also fitted on these turbines. So
  the synthetic history is close to the measured one in level and shape
  ([`weather_vs_measured.json`](../outputs/benchmark/weather_history_hot2020/weather_vs_measured.json)).
- **Bands.** What weather history loses is spread: the bands are too narrow.
  A likely reason, not tested here: the synthetic history is smoother than
  measured power, because it is model wind through a fixed curve, without
  turbine noise, stops or curtailment. WindFM scales each window by its own
  spread, so it samples narrower futures. CRPS still ties.
- **What WindFM adds.** Without weather of the forecast hours, WindFM only
  continues the recent past. Like WindFM on measured history, it beats
  persistence and climatology, but it does not beat the blend on RMSE. The
  power curve applied to the forecast hours' wind halves the error. The
  obvious next steps:
  - feed the forecast wind into the model, or use it directly;
  - test that on a period for which Open-Meteo has archived forecasts, since
    for this site in 2020 it has only JMA GSM's coarse 10 m forecasts
    (done for the issued forecast alone at Kelmarsh and Penmanshiel 2024,
    [below](#an-issued-weather-forecast-and-windfm-on-weather-history-at-kelmarsh-and-penmanshiel)).

### Caveats for this backtest

- **Favourable to the weather history.** The SWT-2.3-VS-82 curve was fitted
  on 2019 SCADA from these turbines. It is therefore in-sample for the site
  and out-of-sample only in time. At other farms the library has a published
  or a generic curve. Applied to the nacelle wind of the 2020 normal-operation
  10-minute records, the generic cubic curve this repository used before
  gave a mean power 28% below the measured mean
  ([`power_curve_hot/`](../outputs/benchmark/power_curve_hot/)).
- **The measured-history input has a direction flaw.** `hot_loader.py`
  averages the 10-minute yaw position (the wind-direction proxy) into hours
  as plain numbers, so an hour that straddles north (say 350° and 10°)
  becomes about 180°. This most likely hurts the measured-history run, and
  so tilts the comparison of the two histories towards the weather history.
  Its size was not measured.
- **The archive history is slightly better than what was known in real
  time.** The last hours before each origin come from an analysis, which can
  include observations made shortly after those hours.
- **History length.** The backtest uses 240 h, as
  `benchmark_measured_history.py` does. The web app used 240 to 263 h,
  depending on the time of day.
- **The measured-history numbers come from a different environment**:
  torch 2.13 and pandas 3.0.5 there, torch 2.15 and pandas 3.1.2 here. Their
  samples are therefore a different random draw. The comparison is paired by
  window.
- **Timing.** Open-Meteo values are for the hour. The SCADA hourly means cover
  the 10-minute periods ending at :00 to :50. The wind correlation is highest
  with no shift (0.909; 0.908 with the archive one hour later), so nothing was
  shifted.
- **Scope.** One year, one site and one grid cell. The run took 46.3 min on
  MPS. A first, identical run (49.7 min) gave bit-identical per-window
  results. A second sampling seed is covered in the next section.

## Sampling noise and bootstrap block length

The 95% intervals above resample forecast windows only. They leave out the
Monte-Carlo noise of WindFM's own sampling, because each run used one seed.
Both runs were therefore repeated with sampling seed 1 on the same 216
windows ([`seed_check/`](../outputs/benchmark/seed_check/)).
[`scripts/benchmark_robustness.py`](../scripts/benchmark_robustness.py) recomputes
every skill for each seed from the stored per-window error sums, then pools
the two seeds (each window's error sums averaged over the seeds) and
recomputes the 95% intervals with 14-, 28- and 42-day blocks of origins. It
also checks that its per-seed 14-day intervals equal the stored ones (largest
difference 0).

**Result.**
- **WindFM on measured history barely moves between seeds:** its MAE skills
  change by at most 0.002 (MAE 0.445 and 0.444 MW at 24 h). Its 7% advantage
  over persistence at 24 h holds with both seeds and with every block length.
- **WindFM on weather history moves more:** its MAE skills change by up to 0.011
  (MAE 0.436 and 0.441 MW at 24 h). That is enough to turn its marginal 24 h
  wins over persistence and over the blend into ties.
- **Block length** changes few verdicts. Longer blocks make the 24 h
  result of WindFM on weather history against persistence a win again ([+0.022, +0.145] with 28-day
  blocks), and make WindFM's 24 h MAE against the blend a borderline win with
  42-day blocks (lower bound +0.000). Neighbouring blocks share weather,
  which none of these intervals models, so verdicts whose bounds sit near 0
  should be read as ties.

Skill = 1 − error(model) / error(reference). Seed columns: skill and 14-day
verdict of each run. Pooled: both seeds; intervals for three block lengths.

| Comparison | Metric | Horizon | Seed 0 | Seed 1 | Pooled | 14-day blocks | 28-day blocks | 42-day blocks |
|---|---|---|---|---|---|---|---|---|
| WindFM (measured history) vs persistence | MAE | 24 h | +0.072 beats | +0.074 beats | +0.073 | [+0.007, +0.133] beats | [+0.017, +0.119] beats | [+0.010, +0.129] beats |
| WindFM (measured history) vs persistence | MAE | 168 h | +0.174 beats | +0.172 beats | +0.173 | [+0.113, +0.238] beats | [+0.110, +0.242] beats | [+0.108, +0.242] beats |
| WindFM (measured history) vs climatology | MAE | 24 h | +0.227 beats | +0.229 beats | +0.228 | [+0.168, +0.294] beats | [+0.178, +0.297] beats | [+0.194, +0.262] beats |
| WindFM (measured history) vs climatology | MAE | 168 h | +0.067 tie | +0.065 tie | +0.066 | [−0.006, +0.149] tie | [−0.002, +0.135] tie | [−0.016, +0.142] tie |
| WindFM (measured history) vs blend | MAE | 24 h | +0.031 tie | +0.033 tie | +0.032 | [−0.014, +0.083] tie | [−0.004, +0.082] tie | [+0.000, +0.066] beats |
| WindFM (measured history) vs blend | MAE | 168 h | +0.029 tie | +0.027 tie | +0.028 | [−0.042, +0.108] tie | [−0.041, +0.099] tie | [−0.056, +0.107] tie |
| WindFM (measured history) vs blend | RMSE | 24 h | −0.079 loses | −0.078 loses | −0.079 | [−0.122, −0.033] loses | [−0.106, −0.039] loses | [−0.106, −0.047] loses |
| WindFM (measured history) vs blend | RMSE | 168 h | −0.093 loses | −0.094 loses | −0.093 | [−0.138, −0.047] loses | [−0.137, −0.052] loses | [−0.143, −0.053] loses |
| WindFM (measured history) vs climatological distribution | CRPS | 24 h | +0.159 beats | +0.161 beats | +0.160 | [+0.095, +0.220] beats | [+0.090, +0.230] beats | [+0.082, +0.231] beats |
| WindFM (measured history) vs climatological distribution | CRPS | 168 h | +0.011 tie | +0.010 tie | +0.011 | [−0.042, +0.067] tie | [−0.051, +0.078] tie | [−0.056, +0.077] tie |
| Weather history (clipped) vs persistence | MAE | 24 h | +0.091 beats | +0.081 tie | +0.086 | [−0.002, +0.157] tie | [+0.022, +0.145] beats | [+0.007, +0.148] beats |
| Weather history (clipped) vs persistence | MAE | 168 h | +0.192 beats | +0.188 beats | +0.190 | [+0.119, +0.261] beats | [+0.120, +0.258] beats | [+0.113, +0.258] beats |
| Weather history (clipped) vs climatology | MAE | 24 h | +0.243 beats | +0.234 beats | +0.239 | [+0.186, +0.305] beats | [+0.184, +0.312] beats | [+0.188, +0.285] beats |
| Weather history (clipped) vs climatology | MAE | 168 h | +0.087 beats | +0.082 beats | +0.085 | [+0.009, +0.167] beats | [+0.023, +0.150] beats | [+0.012, +0.158] beats |
| Weather history (clipped) vs blend | MAE | 24 h | +0.051 beats | +0.040 tie | +0.045 | [−0.003, +0.100] tie | [−0.001, +0.104] tie | [−0.015, +0.100] tie |
| Weather history (clipped) vs blend | MAE | 168 h | +0.050 tie | +0.044 tie | +0.047 | [−0.028, +0.127] tie | [−0.017, +0.114] tie | [−0.029, +0.124] tie |
| Weather history (clipped) vs blend | RMSE | 24 h | −0.056 loses | −0.068 loses | −0.062 | [−0.101, −0.023] loses | [−0.091, −0.028] loses | [−0.098, −0.030] loses |
| Weather history (clipped) vs blend | RMSE | 168 h | −0.057 loses | −0.064 loses | −0.061 | [−0.104, −0.014] loses | [−0.091, −0.030] loses | [−0.090, −0.035] loses |
| Weather history (raw) vs measured history | MAE | 24 h | +0.019 tie | +0.006 tie | +0.013 | [−0.039, +0.058] tie | [−0.038, +0.053] tie | [−0.032, +0.052] tie |
| Weather history (raw) vs measured history | MAE | 168 h | +0.022 tie | +0.018 tie | +0.020 | [−0.006, +0.044] tie | [−0.004, +0.040] tie | [−0.006, +0.044] tie |

The full set of comparisons and horizons is in
[`skill_robustness.json`](../outputs/benchmark/seed_check/skill_robustness.json).
The seed-1 runs used torch 2.15 and pandas 3.1.2 (seed 0 of the
measured-history run used torch 2.13 and pandas 3.0.5) and took 93 and
94 min, run in parallel. The seed-1 weather-history file's own `windfm_measured` rows
use the seed-0 measured run; the table above pairs seed 1 with seed 1. A
seed-2 run was started as well and stopped after a few
turbines to keep the wall time down; nothing from it is used.

<!-- check_doc_numbers: start -->
## Two more farms: Kelmarsh and Penmanshiel, 2024

Everything above rests on one farm, one year and one turbine model. The same
script, protocol and settings were therefore run on two more open datasets:
Kelmarsh (England, 6 Senvion MM92) and Penmanshiel (Scotland, Senvion MM82,
turbines T11–T15). Their data, years and loaders are described in
[data.md](data.md). The years were fixed there before any model run and were
not changed afterwards.
Raw numbers: [`kelmarsh_2024/`](../outputs/benchmark/kelmarsh_2024/) and
[`penmanshiel_2024/`](../outputs/benchmark/penmanshiel_2024/).
La Haute Borne, the third new dataset, could not be scored
([below](#la-haute-borne-is-not-scored)).

### Result

- **The advantage over persistence does not carry over.** WindFM's 24 h MAE
  skill against persistence is +0.072 [+0.002, +0.135] at Hill of Towie,
  +0.033 [−0.113, +0.152] at Kelmarsh and −0.015 [−0.087, +0.047] at
  Penmanshiel. At Kelmarsh every horizon is a tie, and WindFM's MAE is
  higher than persistence's at 48 and 72 h. At Penmanshiel WindFM beats
  persistence only at 72 h (+0.090 [+0.001, +0.168]), and that win does not
  survive a second sampling seed (both seeds pooled: +0.082
  [−0.009, +0.164]).
- **Climatology** (2023 mean): Kelmarsh looks like Hill of Towie. WindFM
  beats it on MAE from 24 to 72 h and ties at 168 h; at 72 h the lower
  bound is +0.001, and pooled over two seeds it touches 0. At Penmanshiel
  every MAE comparison is a tie (+0.196 [−0.003, +0.387] at 24 h; a win with
  seed 1 alone, a tie with both seeds pooled), and WindFM **loses on RMSE
  at 72 and 168 h**.
- **Blend:** at Kelmarsh WindFM **beats the blend on MAE at 24 h**
  (+0.089 [+0.013, +0.167]; both seeds pooled +0.084 [+0.007, +0.159]),
  the only MAE win over the blend on any of the three farms; from 48 h on it
  ties. Its RMSE ties the blend up to 72 h and loses at 168 h. At
  Penmanshiel the MAE comparisons are ties with negative
  point estimates (−0.015 to −0.038), and WindFM **loses on RMSE at every
  horizon**, by 15% to 18% (7% to 9% at Hill of Towie).
- **Probabilistic:** WindFM's CRPS beats the climatological distribution at
  24 and 48 h at Kelmarsh and ties from 72 h. At Penmanshiel it ties up to
  72 h and **loses at 168 h** (−0.093 [−0.169, −0.015]).
- **The bands are too narrow at every horizon on both farms.** The 5–95% band
  holds 79.7–80.7% of the measured hours at Kelmarsh and 77.6–78.9% at
  Penmanshiel, against about 86.5% for a calibrated 50-sample band (Hill of
  Towie: 82.7–86.0%). The 25–75% band holds 46.0–46.6% and 36.0–39.7%,
  against about 48%.
- **Error level.** WindFM's 24 h MAE is 17.3% of the rating at Kelmarsh and
  22.0% at Penmanshiel (19.3% at Hill of Towie). Every method's error level
  differs between farms (persistence: 17.9%, 21.7% and 20.8%), so the skill
  scores, not the MAEs, are what compares across farms.
- **Sampling seed.** A second seed moved the MAE skills by up to 0.012 at
  Kelmarsh and 0.020 at Penmanshiel (0.002 at Hill of Towie). It turned six
  verdicts with a bound near 0 between *beats* and *tie*, including the two
  above; see [below](#sampling-seed-and-block-length-new-farms).

So the defensible sentence over the three farms is: *on measured history,
WindFM's day-ahead MAE was clearly lower than persistence's only at Hill of
Towie (7% lower); at Kelmarsh (skill +0.03, 95% CI −0.11 to +0.15) and
Penmanshiel (−0.01, CI −0.09 to +0.05) the difference was not significant.
It beat a climatological mean at short horizons at two of the three farms,
matched the persistence-to-climatology blend on MAE except for a narrow
day-ahead win at Kelmarsh, lost to the blend on RMSE at every horizon at
Hill of Towie and Penmanshiel (at 168 h at Kelmarsh), and its bands were
too narrow at all three.*

### What differs from the Hill of Towie run

The protocol is unchanged: `scripts/benchmark_measured_history.py` with 240 h of measured
history, an origin every 720 h per turbine staggered over the turbines,
windows with every hour present, 50 samples (temperature 1, top-p 1, seed 0,
Apple MPS), horizons 24/48/72/168 h from one 168 h forecast, the same four
baselines fitted on the year before, and 95% block-bootstrap intervals
(2,000 resamples, 14-day blocks). What differs:

| | Hill of Towie | Kelmarsh | Penmanshiel |
|---|---|---|---|
| Turbines | 21 Siemens SWT-2.3-VS-82, 2.3 MW | 6 Senvion MM92, 2.05 MW | 5 Senvion MM82 (T11–T15, the only turbines with 2024 data), 2.05 MW |
| Reference / test year | 2019 / 2020 | 2023 / 2024 | 2023 / 2024 |
| Windows (grid origins) | 216 (245) | 51 (70) | 45 (59) |
| Windows per turbine | 7–12 | 7–10 | 8–10 |
| Origins of neighbouring turbines | about 34 h apart | 120 h apart | 144 h apart |
| 14-day blocks with a window | 25 | 21 | 23 |
| Months with a window | all | all | January–November (nacelle temperature gaps in December) |
| Mean power, test year vs reference year | +5% | −4% | +6% |
| Direction given to WindFM | yaw position, averaged into hours as plain numbers | wind direction, averaged on the circle | as Kelmarsh |
| Temperature | ambient | nacelle ambient | as Kelmarsh |
| Pressure | standard atmosphere at 350 m | standard atmosphere at each turbine's elevation | as Kelmarsh |
| Run time, seed 0 | 51.8 min | 10.9 min | 9.6 min |
| Environment, seed 0 | torch 2.13.0, pandas 3.0.5 | torch 2.15.0, pandas 3.1.2 | as Kelmarsh |

The mean-power changes are from
[`coverage.json`](../outputs/benchmark/farm_data/coverage.json) (mean of
the turbines' mean hourly power) and, for Hill of Towie, from the caveats
above. The
input differences come from the loaders
([data.md](data.md#from-10-minute-records-to-hourly-tables)); for the new
farms they are corrections of the Hill of Towie flaws, not settings chosen
after scoring. With about a quarter of Hill of Towie's windows, the
intervals are wider: over all skill comparisons, the median ratio of an
interval's width to Hill of Towie's is 1.9 at Kelmarsh and 1.6 at
Penmanshiel.

### Kelmarsh 2024 (51 windows, 6 turbines)

Errors per method.

| Horizon | Method | MAE (MW) | MAE (% of 2.05 MW) | RMSE (MW) | RMSE (% of 2.05 MW) |
|---|---|---|---|---|---|
| 24 h | **WindFM** | **0.355** | **17.3** | **0.497** | **24.3** |
| 24 h | persistence | 0.367 | 17.9 | 0.529 | 25.8 |
| 24 h | climatology | 0.516 | 25.2 | 0.630 | 30.7 |
| 24 h | climatology (median) | 0.485 | 23.7 | 0.661 | 32.2 |
| 24 h | blend | 0.389 | 19.0 | 0.504 | 24.6 |
| 48 h | **WindFM** | **0.413** | **20.1** | **0.580** | **28.3** |
| 48 h | persistence | 0.390 | 19.0 | 0.544 | 26.5 |
| 48 h | climatology | 0.509 | 24.8 | 0.624 | 30.4 |
| 48 h | climatology (median) | 0.478 | 23.3 | 0.652 | 31.8 |
| 48 h | blend | 0.415 | 20.2 | 0.521 | 25.4 |
| 72 h | **WindFM** | **0.442** | **21.6** | **0.617** | **30.1** |
| 72 h | persistence | 0.432 | 21.1 | 0.599 | 29.2 |
| 72 h | climatology | 0.510 | 24.9 | 0.622 | 30.3 |
| 72 h | climatology (median) | 0.479 | 23.4 | 0.649 | 31.6 |
| 72 h | blend | 0.441 | 21.5 | 0.545 | 26.6 |
| 168 h | **WindFM** | **0.463** | **22.6** | **0.633** | **30.9** |
| 168 h | persistence | 0.508 | 24.8 | 0.692 | 33.8 |
| 168 h | climatology | 0.496 | 24.2 | 0.603 | 29.4 |
| 168 h | climatology (median) | 0.464 | 22.6 | 0.627 | 30.6 |
| 168 h | blend | 0.465 | 22.7 | 0.569 | 27.8 |

Skill of WindFM against each baseline, with the 95% block-bootstrap interval.

| Horizon | Baseline | MAE skill [95% CI] | Verdict | RMSE skill [95% CI] | Verdict | Turbines > 0 (range) |
|---|---|---|---|---|---|---|
| 24 h | persistence | +0.033 [−0.113, +0.152] | tie | +0.060 [−0.090, +0.159] | tie | 3/6 (−0.39 to +0.30) |
| 24 h | climatology | +0.312 [+0.227, +0.398] | beats | +0.211 [+0.113, +0.284] | beats | 6/6 (+0.19 to +0.59) |
| 24 h | climatology (median) | +0.269 [+0.165, +0.353] | beats | +0.247 [+0.122, +0.327] | beats | 6/6 (+0.15 to +0.49) |
| 24 h | blend | +0.089 [+0.013, +0.167] | beats | +0.014 [−0.086, +0.093] | tie | 5/6 (−0.22 to +0.24) |
| 48 h | persistence | −0.058 [−0.216, +0.098] | tie | −0.066 [−0.189, +0.059] | tie | 3/6 (−0.30 to +0.17) |
| 48 h | climatology | +0.188 [+0.062, +0.304] | beats | +0.070 [−0.057, +0.187] | tie | 6/6 (+0.05 to +0.46) |
| 48 h | climatology (median) | +0.136 [+0.017, +0.237] | beats | +0.110 [−0.027, +0.223] | tie | 6/6 (+0.00 to +0.35) |
| 48 h | blend | +0.004 [−0.124, +0.126] | tie | −0.114 [−0.258, +0.016] | tie | 4/6 (−0.18 to +0.17) |
| 72 h | persistence | −0.024 [−0.199, +0.118] | tie | −0.030 [−0.201, +0.112] | tie | 4/6 (−0.39 to +0.23) |
| 72 h | climatology | +0.134 [+0.001, +0.254] | beats | +0.008 [−0.130, +0.136] | tie | 6/6 (+0.00 to +0.35) |
| 72 h | climatology (median) | +0.077 [−0.049, +0.185] | tie | +0.049 [−0.098, +0.175] | tie | 5/6 (−0.08 to +0.19) |
| 72 h | blend | −0.004 [−0.139, +0.118] | tie | −0.132 [−0.290, +0.006] | tie | 3/6 (−0.13 to +0.17) |
| 168 h | persistence | +0.089 [−0.020, +0.194] | tie | +0.085 [−0.023, +0.193] | tie | 5/6 (−0.04 to +0.25) |
| 168 h | climatology | +0.068 [−0.024, +0.170] | tie | −0.051 [−0.126, +0.034] | tie | 4/6 (−0.05 to +0.22) |
| 168 h | climatology (median) | +0.003 [−0.057, +0.060] | tie | −0.011 [−0.090, +0.059] | tie | 4/6 (−0.08 to +0.11) |
| 168 h | blend | +0.005 [−0.090, +0.110] | tie | −0.113 [−0.206, −0.012] | loses | 3/6 (−0.13 to +0.21) |

WindFM as a probabilistic forecast (the climatological 90% band is the 5th to
95th percentile of the turbine's 2023 hours).

| Horizon | WindFM CRPS (MW) | Clim. distribution CRPS (MW) | CRPS skill [95% CI] | Verdict | WindFM 90% coverage | WindFM 90% width (MW) | WindFM 50% coverage | WindFM 50% width (MW) | Clim. 90% coverage / width (MW) |
|---|---|---|---|---|---|---|---|---|---|
| 24 h | 0.254 | 0.340 | +0.251 [+0.150, +0.336] | beats | 80.6% | 1.277 | 46.0% | 0.605 | 93.4% / 1.937 |
| 48 h | 0.292 | 0.335 | +0.129 [+0.021, +0.223] | beats | 80.3% | 1.373 | 46.6% | 0.667 | 93.6% / 1.937 |
| 72 h | 0.314 | 0.335 | +0.063 [−0.058, +0.173] | tie | 79.7% | 1.405 | 46.4% | 0.694 | 93.8% / 1.937 |
| 168 h | 0.324 | 0.324 | −0.002 [−0.063, +0.060] | tie | 80.7% | 1.463 | 46.2% | 0.744 | 94.7% / 1.937 |

### Penmanshiel 2024 (45 windows, turbines T11–T15)

Errors per method.

| Horizon | Method | MAE (MW) | MAE (% of 2.05 MW) | RMSE (MW) | RMSE (% of 2.05 MW) |
|---|---|---|---|---|---|
| 24 h | **WindFM** | **0.451** | **22.0** | **0.643** | **31.3** |
| 24 h | persistence | 0.445 | 21.7 | 0.656 | 32.0 |
| 24 h | climatology | 0.561 | 27.4 | 0.659 | 32.1 |
| 24 h | climatology (median) | 0.511 | 24.9 | 0.689 | 33.6 |
| 24 h | blend | 0.445 | 21.7 | 0.557 | 27.2 |
| 48 h | **WindFM** | **0.537** | **26.2** | **0.739** | **36.1** |
| 48 h | persistence | 0.566 | 27.6 | 0.789 | 38.5 |
| 48 h | climatology | 0.587 | 28.6 | 0.693 | 33.8 |
| 48 h | climatology (median) | 0.560 | 27.3 | 0.749 | 36.6 |
| 48 h | blend | 0.525 | 25.6 | 0.643 | 31.4 |
| 72 h | **WindFM** | **0.552** | **26.9** | **0.755** | **36.8** |
| 72 h | persistence | 0.607 | 29.6 | 0.824 | 40.2 |
| 72 h | climatology | 0.582 | 28.4 | 0.689 | 33.6 |
| 72 h | climatology (median) | 0.563 | 27.5 | 0.751 | 36.7 |
| 72 h | blend | 0.539 | 26.3 | 0.656 | 32.0 |
| 168 h | **WindFM** | **0.551** | **26.9** | **0.745** | **36.3** |
| 168 h | persistence | 0.603 | 29.4 | 0.814 | 39.7 |
| 168 h | climatology | 0.556 | 27.1 | 0.654 | 31.9 |
| 168 h | climatology (median) | 0.522 | 25.5 | 0.699 | 34.1 |
| 168 h | blend | 0.531 | 25.9 | 0.633 | 30.9 |

Skill of WindFM against each baseline, with the 95% block-bootstrap interval.

| Horizon | Baseline | MAE skill [95% CI] | Verdict | RMSE skill [95% CI] | Verdict | Turbines > 0 (range) |
|---|---|---|---|---|---|---|
| 24 h | persistence | −0.015 [−0.087, +0.047] | tie | +0.020 [−0.032, +0.075] | tie | 2/5 (−0.18 to +0.25) |
| 24 h | climatology | +0.196 [−0.003, +0.387] | tie | +0.025 [−0.153, +0.219] | tie | 4/5 (−0.01 to +0.42) |
| 24 h | climatology (median) | +0.116 [−0.091, +0.315] | tie | +0.067 [−0.123, +0.253] | tie | 4/5 (−0.00 to +0.21) |
| 24 h | blend | −0.015 [−0.138, +0.129] | tie | −0.154 [−0.250, −0.035] | loses | 3/5 (−0.13 to +0.29) |
| 48 h | persistence | +0.051 [−0.055, +0.132] | tie | +0.062 [−0.038, +0.141] | tie | 4/5 (−0.30 to +0.19) |
| 48 h | climatology | +0.084 [−0.052, +0.225] | tie | −0.066 [−0.170, +0.051] | tie | 4/5 (−0.08 to +0.20) |
| 48 h | climatology (median) | +0.040 [−0.079, +0.158] | tie | +0.013 [−0.085, +0.111] | tie | 3/5 (−0.04 to +0.13) |
| 48 h | blend | −0.023 [−0.111, +0.079] | tie | −0.150 [−0.204, −0.082] | loses | 2/5 (−0.20 to +0.09) |
| 72 h | persistence | +0.090 [+0.001, +0.168] | beats | +0.083 [−0.013, +0.165] | tie | 4/5 (−0.16 to +0.22) |
| 72 h | climatology | +0.051 [−0.054, +0.163] | tie | −0.095 [−0.173, −0.010] | loses | 3/5 (−0.13 to +0.21) |
| 72 h | climatology (median) | +0.019 [−0.063, +0.102] | tie | −0.005 [−0.074, +0.063] | tie | 3/5 (−0.08 to +0.15) |
| 72 h | blend | −0.024 [−0.103, +0.058] | tie | −0.152 [−0.213, −0.090] | loses | 2/5 (−0.20 to +0.13) |
| 168 h | persistence | +0.087 [−0.005, +0.173] | tie | +0.085 [−0.014, +0.173] | tie | 4/5 (−0.06 to +0.20) |
| 168 h | climatology | +0.008 [−0.090, +0.113] | tie | −0.138 [−0.206, −0.064] | loses | 2/5 (−0.13 to +0.12) |
| 168 h | climatology (median) | −0.055 [−0.124, +0.021] | tie | −0.066 [−0.125, −0.005] | loses | 1/5 (−0.20 to +0.06) |
| 168 h | blend | −0.038 [−0.120, +0.051] | tie | −0.176 [−0.231, −0.115] | loses | 1/5 (−0.15 to +0.06) |

WindFM as a probabilistic forecast (the climatological 90% band is the 5th to
95th percentile of the turbine's 2023 hours).

| Horizon | WindFM CRPS (MW) | Clim. distribution CRPS (MW) | CRPS skill [95% CI] | Verdict | WindFM 90% coverage | WindFM 90% width (MW) | WindFM 50% coverage | WindFM 50% width (MW) | Clim. 90% coverage / width (MW) |
|---|---|---|---|---|---|---|---|---|---|
| 24 h | 0.326 | 0.350 | +0.069 [−0.131, +0.261] | tie | 78.9% | 1.312 | 36.0% | 0.603 | 93.8% / 2.007 |
| 48 h | 0.378 | 0.377 | −0.004 [−0.126, +0.123] | tie | 77.6% | 1.422 | 37.5% | 0.674 | 92.8% / 2.007 |
| 72 h | 0.392 | 0.378 | −0.037 [−0.130, +0.058] | tie | 77.7% | 1.454 | 39.7% | 0.689 | 93.2% / 2.007 |
| 168 h | 0.388 | 0.355 | −0.093 [−0.169, −0.015] | loses | 78.7% | 1.512 | 39.7% | 0.727 | 95.2% / 2.007 |

### Sampling seed and block length, new farms

Both farms were run again with sampling seed 1 on the same windows
(`seed1/` in each folder) and summarised with
[`scripts/benchmark_robustness.py`](../scripts/benchmark_robustness.py) as for Hill
of Towie: [`kelmarsh_2024/skill_robustness.json`](../outputs/benchmark/kelmarsh_2024/skill_robustness.json),
[`penmanshiel_2024/skill_robustness.json`](../outputs/benchmark/penmanshiel_2024/skill_robustness.json).
Its per-seed 14-day intervals equal the stored ones (largest difference 0).

- **Seeds matter more here than at Hill of Towie**, as expected with about a
  quarter of the windows: the MAE skills moved by up to 0.012 at Kelmarsh
  and 0.020 at Penmanshiel, against 0.002. WindFM's MAE moved by up to 0.005 MW
  and 0.010 MW.
- **Penmanshiel's 72 h win over persistence is not robust:** seed 1 gives
  +0.074, a tie, and both seeds pooled give a tie with every block length.
- **Kelmarsh's 24 h MAE win over the blend** is a tie with seed 1 alone
  (+0.080) and a win with both seeds pooled and with every block length.
  Its lower bounds (+0.004 to +0.028) lie close to 0.
- **Other verdicts that change with the seed:** at Kelmarsh, climatology at
  72 h (MAE), climatology (median) at 48 h (MAE) and the climatological
  distribution at 48 h (CRPS) are wins with seed 0 and ties with seed 1;
  at Penmanshiel, climatology at 24 h (MAE) is a tie with seed 0 and a win
  with seed 1.
- **Longer blocks** turn several Penmanshiel MAE ties against climatology
  into wins with 42-day blocks (24 to 72 h). Those intervals rest on 8
  blocks (Kelmarsh: 9), too few for a reliable bootstrap, and neighbouring
  blocks share weather, so 14-day blocks stay the reference and verdicts
  whose bounds sit near 0 should be read as ties.

Skill = 1 − error(WindFM) / error(baseline). Seed columns: skill and 14-day
verdict of each run. Pooled: both seeds; intervals for three block lengths.

| Farm | Baseline | Metric | Horizon | Seed 0 | Seed 1 | Pooled | 14-day blocks | 28-day blocks | 42-day blocks |
|---|---|---|---|---|---|---|---|---|---|
| Kelmarsh | persistence | MAE | 24 h | +0.033 tie | +0.023 tie | +0.028 | [−0.113, +0.145] tie | [−0.110, +0.139] tie | [−0.066, +0.140] tie |
| Kelmarsh | persistence | MAE | 72 h | −0.024 tie | −0.022 tie | −0.023 | [−0.202, +0.123] tie | [−0.192, +0.120] tie | [−0.159, +0.117] tie |
| Kelmarsh | persistence | MAE | 168 h | +0.089 tie | +0.094 tie | +0.091 | [−0.022, +0.199] tie | [−0.015, +0.204] tie | [−0.020, +0.198] tie |
| Kelmarsh | climatology | MAE | 24 h | +0.312 beats | +0.306 beats | +0.309 | [+0.218, +0.394] beats | [+0.240, +0.379] beats | [+0.227, +0.378] beats |
| Kelmarsh | climatology | MAE | 72 h | +0.134 beats | +0.135 tie | +0.134 | [−0.000, +0.255] tie | [+0.034, +0.252] beats | [+0.025, +0.245] beats |
| Kelmarsh | climatology | MAE | 168 h | +0.068 tie | +0.073 tie | +0.070 | [−0.024, +0.175] tie | [−0.021, +0.191] tie | [−0.019, +0.179] tie |
| Kelmarsh | blend | MAE | 24 h | +0.089 beats | +0.080 tie | +0.084 | [+0.007, +0.159] beats | [+0.004, +0.161] beats | [+0.028, +0.155] beats |
| Kelmarsh | blend | MAE | 168 h | +0.005 tie | +0.010 tie | +0.007 | [−0.090, +0.114] tie | [−0.086, +0.124] tie | [−0.068, +0.112] tie |
| Kelmarsh | blend | RMSE | 24 h | +0.014 tie | +0.010 tie | +0.012 | [−0.095, +0.097] tie | [−0.110, +0.104] tie | [−0.044, +0.072] tie |
| Kelmarsh | blend | RMSE | 168 h | −0.113 loses | −0.109 loses | −0.111 | [−0.204, −0.011] loses | [−0.184, −0.015] loses | [−0.152, −0.047] loses |
| Kelmarsh | climatological distribution | CRPS | 24 h | +0.251 beats | +0.246 beats | +0.248 | [+0.142, +0.339] beats | [+0.155, +0.326] beats | [+0.136, +0.347] beats |
| Kelmarsh | climatological distribution | CRPS | 168 h | −0.002 tie | −0.001 tie | −0.001 | [−0.069, +0.064] tie | [−0.058, +0.064] tie | [−0.050, +0.063] tie |
| Penmanshiel | persistence | MAE | 24 h | −0.015 tie | −0.018 tie | −0.016 | [−0.097, +0.052] tie | [−0.103, +0.046] tie | [−0.092, +0.048] tie |
| Penmanshiel | persistence | MAE | 72 h | +0.090 beats | +0.074 tie | +0.082 | [−0.009, +0.164] tie | [−0.017, +0.172] tie | [−0.024, +0.176] tie |
| Penmanshiel | persistence | MAE | 168 h | +0.087 tie | +0.082 tie | +0.084 | [−0.006, +0.169] tie | [−0.001, +0.178] tie | [−0.018, +0.184] tie |
| Penmanshiel | climatology | MAE | 24 h | +0.196 tie | +0.193 beats | +0.195 | [−0.003, +0.376] tie | [−0.033, +0.381] tie | [+0.101, +0.284] beats |
| Penmanshiel | climatology | MAE | 72 h | +0.051 tie | +0.034 tie | +0.043 | [−0.063, +0.156] tie | [−0.070, +0.151] tie | [+0.003, +0.085] beats |
| Penmanshiel | climatology | MAE | 168 h | +0.008 tie | +0.003 tie | +0.006 | [−0.093, +0.113] tie | [−0.085, +0.091] tie | [−0.072, +0.094] tie |
| Penmanshiel | blend | MAE | 24 h | −0.015 tie | −0.018 tie | −0.016 | [−0.135, +0.118] tie | [−0.145, +0.116] tie | [−0.081, +0.047] tie |
| Penmanshiel | blend | MAE | 168 h | −0.038 tie | −0.044 tie | −0.041 | [−0.123, +0.050] tie | [−0.116, +0.027] tie | [−0.115, +0.041] tie |
| Penmanshiel | blend | RMSE | 24 h | −0.154 loses | −0.147 loses | −0.151 | [−0.235, −0.040] loses | [−0.244, −0.041] loses | [−0.204, −0.082] loses |
| Penmanshiel | blend | RMSE | 168 h | −0.176 loses | −0.180 loses | −0.178 | [−0.235, −0.118] loses | [−0.223, −0.130] loses | [−0.219, −0.132] loses |
| Penmanshiel | climatological distribution | CRPS | 24 h | +0.069 tie | +0.076 tie | +0.072 | [−0.119, +0.259] tie | [−0.149, +0.280] tie | [−0.051, +0.200] tie |
| Penmanshiel | climatological distribution | CRPS | 168 h | −0.093 loses | −0.099 loses | −0.096 | [−0.171, −0.018] loses | [−0.155, −0.040] loses | [−0.143, −0.046] loses |

The full set of comparisons and horizons is in the two JSON files. The four
runs took 10.9, 9.6, 10.8 and 9.6 min (Kelmarsh and Penmanshiel, seeds 0
and 1), one after another on MPS.

### La Haute Borne is not scored

The protocol cannot be applied to La Haute Borne (2017), and no looser
protocol was run:

- **No window qualifies.** The published files keep only records with power
  above 0 and within a range of wind speeds, so 16–20% of the hours of 2017
  are missing, mostly calm ones. The longest run of consecutive hours is
  196–231 h, shorter than the 240 h of history alone, and none of the 47 grid
  origins has a complete window
  ([`coverage.json`](../outputs/benchmark/farm_data/coverage.json)).
- **Two of WindFM's six inputs are missing.** The files have no wind
  direction and no outdoor temperature.
- **A looser protocol would not be comparable.** Shorter histories, allowed
  gaps or invented inputs would score WindFM and the baselines on a selection
  of windy hours from which the calm ones were removed.

The details are in [data.md](data.md#la-haute-borne).

### Caveats for the new farms

- **Small samples.** 51 and 45 windows in 21 and 23 blocks give wider
  intervals than Hill of Towie's 216 windows. Many *ties* here mean that the
  data cannot tell, not that the methods are equal: Penmanshiel's 24 h MAE skill
  against climatology is +0.196 with an interval from −0.003 to +0.387.
- **Penmanshiel is only turbines T11–T15**, the ones the publisher released
  2024 data for, and has no window in December, when the nacelle
  temperature has gaps. Such gaps also cost both farms a few windows
  ([data.md](data.md#from-10-minute-records-to-hourly-tables)).
- **Three farms are not a sample of farms.** Site, turbine model, year and
  input processing all differ between Hill of Towie and the new farms, so
  the cause of the differences cannot be separated. Kelmarsh and Penmanshiel
  share the test year and the input processing but differ by site and
  turbine model.
- **Measured output includes stops and curtailment**, as at Hill of Towie;
  the tables are not filtered for availability.
- **Point forecast.** With the sample mean instead of the median, WindFM's
  RMSE would be 0.493, 0.553, 0.586 and 0.595 MW at Kelmarsh (blend: 0.504,
  0.521, 0.545, 0.569) and 0.617, 0.688, 0.699 and 0.690 MW at Penmanshiel
  (blend: 0.557, 0.643, 0.656, 0.633). No interval was computed for these
  (`rmse_sample_mean` in the JSON).
- **CRPS estimate and band reference** as for Hill of Towie: the 1/N²
  estimator slightly overstates WindFM's CRPS, and a calibrated 50-sample
  band would cover about 86.5% (5–95%) and 48.0% (25–75%).

## An issued weather forecast, and WindFM on weather history, at Kelmarsh and Penmanshiel

The usual reference for wind power one to seven days ahead is physical: a
numerical weather prediction (NWP) of hub-height wind put through the
turbine's power curve. [`scripts/benchmark_issued_forecast.py`](../scripts/benchmark_issued_forecast.py)
builds that forecast from ECMWF runs issued before each window's origin and
scores it on the windows of the measured-history runs above. WindFM on a
history built from weather was also run on both farms
(`scripts/benchmark_weather_history.py --dataset kelmarsh` or `penmanshiel`).
Raw numbers: `nwp_baseline/` and `weather_history/` in
[`kelmarsh_2024/`](../outputs/benchmark/kelmarsh_2024/) and
[`penmanshiel_2024/`](../outputs/benchmark/penmanshiel_2024/).
The run selection rule, the curves and the windows were fixed before the
first score was seen. Two things were added after it: the comparison of
forecast and archive wind with the nacelle wind, and the archive rows' new
label (both explained below).

### Result

- **The issued forecast beats WindFM on MAE and RMSE at every horizon on
  both farms.** On the windows that have one (39 of 51 at Kelmarsh, 35 of 45 at
  Penmanshiel), ECMWF IFS HRES wind through the library power curve
  had a day-ahead MAE of 0.217 MW (10.6% of the rating) at Kelmarsh and
  0.288 MW (14.0%) at Penmanshiel. On the same windows WindFM on measured
  history had 0.325 MW (15.9%) and 0.424 MW (20.7%). WindFM's MAE skill
  against the forecast is −0.500 [−0.874, −0.216] and −0.473
  [−0.938, −0.126] at 24 h, and −0.349 and −0.365 at 168 h. It loses on MAE
  and RMSE at every horizon, against both curves, with both sampling seeds.
- **As probabilistic forecasts they are closer.** The CRPS of a point
  forecast is its absolute error. Against that, WindFM's CRPS ties at every
  horizon at Kelmarsh (with seed 1 it loses at 48 h). At Penmanshiel it
  loses at 48 h against the library curve and from 24 to 72 h against the
  empirical curve, and ties elsewhere.
- **The forecast beats persistence and the blend.** With the library curve its
  MAE skill is +0.30 to +0.40 against persistence and +0.26 to +0.45
  against the blend, at every horizon on both farms. It beats both on RMSE
  too, with two exceptions against the blend: at 24 h at Penmanshiel with
  the library curve it ties, and at 168 h (Kelmarsh with both curves,
  Penmanshiel with the library curve) the lower bound lies within 0.006 of
  0, so the verdict changes between the bootstrap draws of seeds 0 and 1.
- **The curve matters where the library has no real one.** At Kelmarsh the
  published MM92 curve and the curve fitted on the 2023 SCADA give almost
  the same error (0.217 and 0.224 MW at 24 h). For the MM82 the library has
  only a generic curve: 0.22 MW at 8 m/s, where Penmanshiel's 2023 SCADA
  gives 0.79 MW. The fitted curve lowers the forecast's MAE by 23% at 24 h
  (0.288 to 0.222 MW) and by 11% at 168 h.
- **WindFM on weather history is worse than on measured history here**,
  unlike at Hill of Towie. At Kelmarsh its MAE is 16% to 24% higher and it
  loses on MAE, RMSE and CRPS at every horizon (24 h MAE skill −0.239
  [−0.443, −0.078]). At Penmanshiel the MAE ties except at 72 h, and RMSE
  and CRPS lose from 48 h. Against the naive baselines it loses to
  persistence on MAE from 24 to 72 h at Kelmarsh and ties it at
  Penmanshiel, and it loses to the blend on RMSE at every horizon on both
  farms. Seed 1 agrees.
- **Its bands.** At Kelmarsh the clipped forecast's 5–95% band holds 79–81% of the
  measured hours, like WindFM on measured history (80–81%). At Penmanshiel
  it holds 64–68% (measured history: 78–79%), and 54–56% with the
  cut-in/cut-out step and its first 30 samples; it is 0.5 to 0.6 MW
  narrower. A likely
  reason, not tested: the generic MM82 curve turns the weather history into
  a low, flat power series.
- **The archive rows are not an upper bound here.** With the library curve,
  the archive (analysed) wind of the forecast hours gave a *higher* MAE
  than the issued forecast from 24 to 72 h on both farms (Kelmarsh: 0.238
  against 0.217 MW at 24 h), although its hourly correlation with the
  measured nacelle wind is higher. Its level is further from the nacelle
  wind (Kelmarsh, day 1: archive 6.74 m/s, forecast 6.55 m/s, nacelle
  5.70 m/s), and through a fixed curve a level error and a curve error can
  cancel or add.
  These rows are therefore labelled as analysed weather, not as an upper
  bound. At Hill of Towie, which has no issued forecast, the archive row
  is labelled an approximate upper bound for this reason.

So the defensible sentence is: *at Kelmarsh and Penmanshiel in 2024, an
ECMWF IFS HRES wind forecast initialised 12 h before each window, put through
the turbine's power curve, had a day-ahead MAE of 10.6% to 14.0% of the
rating, against 15.9% and 20.7% for WindFM on measured history on the same
39 and 35 windows. WindFM lost to it on MAE and RMSE at every horizon up to
7 days, with both curves and both sampling seeds. WindFM on a history built
from weather did no better than WindFM on measured history at Penmanshiel
(its MAE was higher at 72 h) and worse at Kelmarsh.*

### Setup

**Forecast.** Open-Meteo's Single Runs API with `models=ecmwf_ifs`: ECMWF
IFS HRES at 9 km, the only model with whole archived runs in 2024
([data.md](data.md#archived-weather-forecasts-on-open-meteo)). Each run is
requested once at the farm centroid with the weather client's variables and
cached in `data/open_meteo/raw/` (git-ignored), with a pause of 1 s before
each request; an HTTP 429 would stop the script (none came). The grid cell
is the one of the archive weather the weather history is built from: 52.408 N, 1.002 W,
141 m at Kelmarsh; 55.852 N, 2.388 W, 219 m at Penmanshiel.

**Information set.** A window's origin is its first forecast hour. The
script takes the newest run initialised at least 7 h before the origin
that has wind for all 168 hours of the window, stepping back 6 h at a time.
The 7 h are an assumed publication delay. Every window starts at 00 UTC
and uses the 12 UTC run of the day before. Any delay from 7 to 12 h gives
the same runs; with a shorter one the 18 UTC run would be tried first (it
was not probed for 2024; the one 06 UTC run probed was not archived). The
lead time is 12 h at the first forecast hour and 179 h at the last
(12–35 h for the 24 h horizon). No hour comes from a run issued after the
origin. Windows without such a run are left out, not filled: 12 at Kelmarsh
and 10 at Penmanshiel, all with origins on or before 11 March 2024, before
the first archived run (14 March, 00 UTC). For them the script requested
every run back to 72 h before the origin and stored the "not available"
answers. All other methods are scored on the same remaining windows, so
their numbers here differ from the all-window tables above.

**Hub height.** As for the weather history (`weather._hourly_to_windfm`):
v_hub = v_80 · (h / 80)^α with α = ln(v_80 / v_10) / ln 8 for each hour
(1/7 where that is undefined). h is each turbine's hub height from the
dataset's static file: 78.5 m for KWF1, 2, 4 and 5, 68.5 m for KWF3 and 6,
and 59 m at Penmanshiel (`hub_heights_m` in `benchmark_measured_history.py`'s registry).

**Power curves.** Both are reported.
- *Library*: the turbine model's curve in `data/turbine_specs.json`. For the MM92 it is the
  published curve (Open Energy Database, via windpowerlib). For the MM82
  the library has only a generic cubic curve (cut-in 3.5 m/s, rated at
  13 m/s, cut-out 25 m/s; unverified).
- *Empirical*: `fit_power_curve.py`'s method of bins on the hourly SCADA of
  the reference year (2023) of the turbines used: nacelle wind of at least
  0.75 m/s, 0.5 m/s bins with at least 30 hours, linear between bins, zero
  below the first bin with power, the last bin held to cut-out (25 m/s). It
  uses only the reference-year table, which ends at 2024-01-01 00:00,
  before the first forecast origin: 52,024 hours at Kelmarsh (bins up to
  16 m/s) and 43,560 at Penmanshiel (up to 23 m/s). The bins are stored in
  the result file.

Power in MW of each curve:

| Wind speed | 4 m/s | 6 m/s | 8 m/s | 10 m/s | 12 m/s | 14 m/s |
|---|---|---|---|---|---|---|
| MM92, library (published) | 0.093 | 0.388 | 0.991 | 1.780 | 2.048 | 2.055 |
| MM92, Kelmarsh 2023 SCADA | 0.114 | 0.432 | 1.044 | 1.725 | 1.965 | 1.997 |
| MM82, library (generic) | 0.000 | 0.037 | 0.218 | 0.657 | 1.468 | 2.050 |
| MM82, Penmanshiel 2023 SCADA | 0.050 | 0.320 | 0.794 | 1.367 | 1.791 | 1.950 |

**Archive rows.** The same curves applied to the archive (analysed) wind
of the forecast hours, from the request `benchmark_weather_history.py` makes, at each
turbine's hub height. They use weather of the forecast hours, so they are
not forecasts.

**Other rows.** WindFM on measured history and on weather history
(clipped) are read from their result files, not
re-run. The script recomputes the naive baselines from the hourly tables
and stops if their per-window errors differ from the stored ones by more
than 10⁻⁹ MW. The CRPS of the forecast and archive rows is their absolute
error. Skills and intervals are `benchmark_measured_history.py`'s (14-day blocks, 2,000
resamples, bootstrap seed = the run's sampling seed).

**Weather history.** As at Hill of Towie (240 h of archive-weather history,
50 samples, temperature 1, top-p 1, seeds 0 and 1, Apple MPS), on all
windows of the measured-history runs, with the library curve and a single
hub height per model: 78.5 m for all six Kelmarsh turbines, 59 m at
Penmanshiel. The windows matched the measured-history runs and the
baselines' per-window errors agreed exactly. The four runs took 10.0 to
11.3 min, one after another.

### Kelmarsh: 39 windows with an issued forecast

MAE in MW (and as a share of the 2.05 MW rating), then RMSE, then skill =
1 − error(model) / error(reference) with the 95% block-bootstrap interval
and the verdict. Seed 0. The forecast rows are in bold.

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM, measured history | 0.325 (15.9%) | 0.376 (18.3%) | 0.407 (19.9%) | 0.420 (20.5%) |
| WindFM, weather history (clipped) | 0.435 (21.2%) | 0.477 (23.3%) | 0.503 (24.5%) | 0.504 (24.6%) |
| persistence | 0.345 (16.8%) | 0.371 (18.1%) | 0.394 (19.2%) | 0.443 (21.6%) |
| climatology | 0.475 (23.2%) | 0.485 (23.6%) | 0.487 (23.8%) | 0.478 (23.3%) |
| climatology (median) | 0.420 (20.5%) | 0.433 (21.1%) | 0.434 (21.2%) | 0.424 (20.7%) |
| blend | 0.364 (17.8%) | 0.401 (19.5%) | 0.421 (20.5%) | 0.441 (21.5%) |
| **NWP forecast → library curve** | **0.217 (10.6%)** | **0.221 (10.8%)** | **0.236 (11.5%)** | **0.311 (15.2%)** |
| **NWP forecast → empirical curve** | **0.224 (10.9%)** | **0.231 (11.3%)** | **0.246 (12.0%)** | **0.317 (15.5%)** |
| archive wind → library curve (analysed weather, not a forecast) | 0.238 (11.6%) | 0.234 (11.4%) | 0.237 (11.5%) | 0.256 (12.5%) |
| archive wind → empirical curve (analysed weather, not a forecast) | 0.247 (12.1%) | 0.245 (12.0%) | 0.250 (12.2%) | 0.266 (13.0%) |

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM, measured history | 0.457 (22.3%) | 0.542 (26.4%) | 0.589 (28.7%) | 0.591 (28.8%) |
| WindFM, weather history (clipped) | 0.584 (28.5%) | 0.645 (31.5%) | 0.672 (32.8%) | 0.660 (32.2%) |
| persistence | 0.479 (23.4%) | 0.505 (24.6%) | 0.538 (26.2%) | 0.596 (29.1%) |
| climatology | 0.569 (27.8%) | 0.582 (28.4%) | 0.584 (28.5%) | 0.570 (27.8%) |
| climatology (median) | 0.571 (27.9%) | 0.586 (28.6%) | 0.587 (28.6%) | 0.570 (27.8%) |
| blend | 0.461 (22.5%) | 0.493 (24.1%) | 0.514 (25.1%) | 0.531 (25.9%) |
| **NWP forecast → library curve** | **0.330 (16.1%)** | **0.326 (15.9%)** | **0.356 (17.4%)** | **0.465 (22.7%)** |
| **NWP forecast → empirical curve** | **0.335 (16.3%)** | **0.335 (16.3%)** | **0.362 (17.7%)** | **0.464 (22.7%)** |
| archive wind → library curve (analysed weather, not a forecast) | 0.359 (17.5%) | 0.346 (16.9%) | 0.353 (17.2%) | 0.385 (18.8%) |
| archive wind → empirical curve (analysed weather, not a forecast) | 0.364 (17.8%) | 0.354 (17.3%) | 0.362 (17.7%) | 0.390 (19.0%) |

| Model vs reference | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| WindFM, measured history vs NWP forecast → library curve | MAE | −0.500 [−0.874, −0.216] loses | −0.702 [−1.266, −0.344] loses | −0.723 [−1.418, −0.337] loses | −0.349 [−0.612, −0.126] loses |
| WindFM, measured history vs NWP forecast → library curve | RMSE | −0.385 [−0.676, −0.147] loses | −0.660 [−1.192, −0.285] loses | −0.654 [−1.266, −0.259] loses | −0.271 [−0.518, −0.050] loses |
| WindFM, measured history vs NWP forecast → library curve | CRPS | −0.074 [−0.304, +0.107] tie | −0.222 [−0.580, +0.011] tie | −0.242 [−0.704, +0.019] tie | +0.038 [−0.136, +0.188] tie |
| WindFM, measured history vs NWP forecast → empirical curve | MAE | −0.454 [−0.850, −0.162] loses | −0.627 [−1.178, −0.275] loses | −0.657 [−1.318, −0.277] loses | −0.325 [−0.596, −0.100] loses |
| WindFM, measured history vs NWP forecast → empirical curve | RMSE | −0.364 [−0.672, −0.114] loses | −0.616 [−1.141, −0.236] loses | −0.626 [−1.229, −0.237] loses | −0.272 [−0.527, −0.048] loses |
| WindFM, measured history vs NWP forecast → empirical curve | CRPS | −0.041 [−0.290, +0.149] tie | −0.168 [−0.514, +0.064] tie | −0.195 [−0.635, +0.065] tie | +0.055 [−0.120, +0.207] tie |
| WindFM, weather history (clipped) vs NWP forecast → library curve | MAE | −1.006 [−1.470, −0.681] loses | −1.160 [−1.787, −0.722] loses | −1.126 [−1.791, −0.711] loses | −0.618 [−0.882, −0.370] loses |
| WindFM, weather history (clipped) vs NWP forecast → library curve | RMSE | −0.771 [−1.114, −0.529] loses | −0.978 [−1.494, −0.570] loses | −0.888 [−1.368, −0.553] loses | −0.419 [−0.647, −0.191] loses |
| WindFM, weather history (clipped) vs NWP forecast → library curve | CRPS | −0.355 [−0.632, −0.172] loses | −0.446 [−0.791, −0.192] loses | −0.426 [−0.807, −0.179] loses | −0.100 [−0.258, +0.042] tie |
| WindFM, weather history (clipped) vs NWP forecast → empirical curve | MAE | −0.944 [−1.424, −0.611] loses | −1.065 [−1.669, −0.634] loses | −1.045 [−1.673, −0.638] loses | −0.589 [−0.860, −0.338] loses |
| WindFM, weather history (clipped) vs NWP forecast → empirical curve | RMSE | −0.745 [−1.108, −0.482] loses | −0.925 [−1.441, −0.517] loses | −0.856 [−1.328, −0.516] loses | −0.421 [−0.656, −0.190] loses |
| WindFM, weather history (clipped) vs NWP forecast → empirical curve | CRPS | −0.313 [−0.596, −0.120] loses | −0.383 [−0.721, −0.135] loses | −0.371 [−0.729, −0.133] loses | −0.079 [−0.239, +0.067] tie |
| NWP forecast → library curve vs persistence | MAE | +0.371 [+0.169, +0.529] beats | +0.404 [+0.257, +0.529] beats | +0.400 [+0.249, +0.536] beats | +0.298 [+0.173, +0.410] beats |
| NWP forecast → library curve vs persistence | RMSE | +0.311 [+0.121, +0.458] beats | +0.354 [+0.216, +0.472] beats | +0.338 [+0.197, +0.464] beats | +0.219 [+0.082, +0.337] beats |
| NWP forecast → library curve vs blend | MAE | +0.404 [+0.277, +0.525] beats | +0.449 [+0.318, +0.565] beats | +0.438 [+0.330, +0.554] beats | +0.294 [+0.208, +0.385] beats |
| NWP forecast → library curve vs blend | RMSE | +0.285 [+0.149, +0.407] beats | +0.339 [+0.203, +0.449] beats | +0.307 [+0.183, +0.425] beats | +0.124 [+0.003, +0.239] beats |
| NWP forecast → empirical curve vs persistence | MAE | +0.351 [+0.137, +0.517] beats | +0.377 [+0.213, +0.511] beats | +0.376 [+0.216, +0.517] beats | +0.285 [+0.150, +0.401] beats |
| NWP forecast → empirical curve vs persistence | RMSE | +0.301 [+0.098, +0.456] beats | +0.336 [+0.189, +0.460] beats | +0.327 [+0.179, +0.453] beats | +0.220 [+0.084, +0.339] beats |
| NWP forecast → empirical curve vs blend | MAE | +0.385 [+0.244, +0.515] beats | +0.423 [+0.283, +0.543] beats | +0.416 [+0.299, +0.535] beats | +0.281 [+0.193, +0.373] beats |
| NWP forecast → empirical curve vs blend | RMSE | +0.274 [+0.121, +0.406] beats | +0.321 [+0.172, +0.439] beats | +0.295 [+0.166, +0.415] beats | +0.125 [+0.002, +0.242] beats |

### Penmanshiel: 35 windows with an issued forecast

As for Kelmarsh.

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM, measured history | 0.424 (20.7%) | 0.528 (25.7%) | 0.537 (26.2%) | 0.525 (25.6%) |
| WindFM, weather history (clipped) | 0.434 (21.1%) | 0.560 (27.3%) | 0.583 (28.5%) | 0.542 (26.4%) |
| persistence | 0.412 (20.1%) | 0.534 (26.0%) | 0.574 (28.0%) | 0.573 (27.9%) |
| climatology | 0.562 (27.4%) | 0.594 (29.0%) | 0.585 (28.5%) | 0.551 (26.9%) |
| climatology (median) | 0.497 (24.2%) | 0.558 (27.2%) | 0.553 (27.0%) | 0.500 (24.4%) |
| blend | 0.426 (20.8%) | 0.518 (25.3%) | 0.531 (25.9%) | 0.520 (25.4%) |
| **NWP forecast → library curve** | **0.288 (14.0%)** | **0.320 (15.6%)** | **0.352 (17.2%)** | **0.385 (18.8%)** |
| **NWP forecast → empirical curve** | **0.222 (10.8%)** | **0.241 (11.8%)** | **0.260 (12.7%)** | **0.344 (16.8%)** |
| archive wind → library curve (analysed weather, not a forecast) | 0.306 (14.9%) | 0.346 (16.9%) | 0.373 (18.2%) | 0.348 (17.0%) |
| archive wind → empirical curve (analysed weather, not a forecast) | 0.189 (9.2%) | 0.206 (10.1%) | 0.212 (10.4%) | 0.206 (10.1%) |

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM, measured history | 0.624 (30.5%) | 0.741 (36.2%) | 0.752 (36.7%) | 0.727 (35.5%) |
| WindFM, weather history (clipped) | 0.673 (32.8%) | 0.830 (40.5%) | 0.853 (41.6%) | 0.797 (38.9%) |
| persistence | 0.636 (31.0%) | 0.774 (37.7%) | 0.807 (39.4%) | 0.797 (38.9%) |
| climatology | 0.657 (32.0%) | 0.699 (34.1%) | 0.690 (33.7%) | 0.645 (31.5%) |
| climatology (median) | 0.674 (32.9%) | 0.748 (36.5%) | 0.742 (36.2%) | 0.673 (32.8%) |
| blend | 0.542 (26.4%) | 0.640 (31.2%) | 0.650 (31.7%) | 0.621 (30.3%) |
| **NWP forecast → library curve** | **0.465 (22.7%)** | **0.504 (24.6%)** | **0.540 (26.3%)** | **0.594 (29.0%)** |
| **NWP forecast → empirical curve** | **0.337 (16.4%)** | **0.365 (17.8%)** | **0.393 (19.2%)** | **0.516 (25.2%)** |
| archive wind → library curve (analysed weather, not a forecast) | 0.475 (23.2%) | 0.522 (25.4%) | 0.553 (27.0%) | 0.523 (25.5%) |
| archive wind → empirical curve (analysed weather, not a forecast) | 0.293 (14.3%) | 0.326 (15.9%) | 0.333 (16.3%) | 0.323 (15.8%) |

| Model vs reference | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| WindFM, measured history vs NWP forecast → library curve | MAE | −0.473 [−0.938, −0.126] loses | −0.649 [−0.955, −0.413] loses | −0.527 [−0.720, −0.360] loses | −0.365 [−0.466, −0.276] loses |
| WindFM, measured history vs NWP forecast → library curve | RMSE | −0.343 [−0.714, −0.040] loses | −0.472 [−0.727, −0.288] loses | −0.393 [−0.569, −0.244] loses | −0.226 [−0.304, −0.147] loses |
| WindFM, measured history vs NWP forecast → library curve | CRPS | −0.088 [−0.421, +0.176] tie | −0.188 [−0.432, −0.005] loses | −0.107 [−0.254, +0.023] tie | +0.021 [−0.054, +0.089] tie |
| WindFM, measured history vs NWP forecast → empirical curve | MAE | −0.912 [−1.510, −0.463] loses | −1.185 [−1.599, −0.827] loses | −1.063 [−1.367, −0.777] loses | −0.529 [−0.698, −0.386] loses |
| WindFM, measured history vs NWP forecast → empirical curve | RMSE | −0.853 [−1.409, −0.381] loses | −1.031 [−1.384, −0.737] loses | −0.911 [−1.165, −0.670] loses | −0.408 [−0.548, −0.285] loses |
| WindFM, measured history vs NWP forecast → empirical curve | CRPS | −0.412 [−0.838, −0.065] loses | −0.574 [−0.882, −0.306] loses | −0.495 [−0.720, −0.281] loses | −0.096 [−0.213, +0.000] tie |
| WindFM, weather history (clipped) vs NWP forecast → library curve | MAE | −0.508 [−0.950, −0.213] loses | −0.751 [−1.176, −0.454] loses | −0.659 [−0.923, −0.439] loses | −0.408 [−0.523, −0.303] loses |
| WindFM, weather history (clipped) vs NWP forecast → library curve | RMSE | −0.447 [−0.818, −0.182] loses | −0.649 [−0.975, −0.408] loses | −0.582 [−0.802, −0.402] loses | −0.342 [−0.425, −0.263] loses |
| WindFM, weather history (clipped) vs NWP forecast → library curve | CRPS | −0.213 [−0.606, +0.054] tie | −0.419 [−0.779, −0.157] loses | −0.349 [−0.583, −0.159] loses | −0.123 [−0.229, −0.017] loses |
| WindFM, weather history (clipped) vs NWP forecast → empirical curve | MAE | −0.956 [−1.617, −0.438] loses | −1.320 [−1.936, −0.838] loses | −1.241 [−1.630, −0.885] loses | −0.577 [−0.771, −0.407] loses |
| WindFM, weather history (clipped) vs NWP forecast → empirical curve | RMSE | −0.996 [−1.596, −0.491] loses | −1.274 [−1.773, −0.853] loses | −1.169 [−1.484, −0.885] loses | −0.543 [−0.690, −0.410] loses |
| WindFM, weather history (clipped) vs NWP forecast → empirical curve | CRPS | −0.573 [−1.158, −0.119] loses | −0.880 [−1.435, −0.454] loses | −0.822 [−1.175, −0.526] loses | −0.258 [−0.423, −0.105] loses |
| NWP forecast → library curve vs persistence | MAE | +0.301 [+0.105, +0.463] beats | +0.401 [+0.274, +0.510] beats | +0.388 [+0.293, +0.474] beats | +0.328 [+0.262, +0.397] beats |
| NWP forecast → library curve vs persistence | RMSE | +0.269 [+0.061, +0.418] beats | +0.349 [+0.234, +0.451] beats | +0.331 [+0.235, +0.419] beats | +0.255 [+0.183, +0.326] beats |
| NWP forecast → library curve vs blend | MAE | +0.325 [+0.161, +0.475] beats | +0.382 [+0.269, +0.505] beats | +0.337 [+0.259, +0.423] beats | +0.260 [+0.192, +0.341] beats |
| NWP forecast → library curve vs blend | RMSE | +0.142 [−0.024, +0.304] tie | +0.214 [+0.108, +0.333] beats | +0.170 [+0.090, +0.264] beats | +0.045 [−0.000, +0.104] tie |
| NWP forecast → empirical curve vs persistence | MAE | +0.462 [+0.315, +0.580] beats | +0.548 [+0.447, +0.627] beats | +0.547 [+0.466, +0.613] beats | +0.400 [+0.327, +0.469] beats |
| NWP forecast → empirical curve vs persistence | RMSE | +0.470 [+0.304, +0.586] beats | +0.528 [+0.442, +0.590] beats | +0.512 [+0.436, +0.574] beats | +0.352 [+0.276, +0.419] beats |
| NWP forecast → empirical curve vs blend | MAE | +0.480 [+0.347, +0.590] beats | +0.534 [+0.439, +0.613] beats | +0.509 [+0.442, +0.572] beats | +0.340 [+0.289, +0.398] beats |
| NWP forecast → empirical curve vs blend | RMSE | +0.378 [+0.218, +0.503] beats | +0.430 [+0.337, +0.514] beats | +0.395 [+0.319, +0.460] beats | +0.169 [+0.122, +0.225] beats |

### Forecast and archive wind against the nacelle wind

`wind_vs_nacelle` in each `results_nwp.json` compares the hub-height wind of
the issued forecast and of the archive with the turbines' measured nacelle
wind on the scored windows, by forecast day (day 1 = hours 1–24). Means
and mean absolute differences in m/s; correlation of the hourly values.

| Farm | Day | Nacelle mean | Forecast mean | Archive mean | Forecast: abs. difference / correlation | Archive: abs. difference / correlation |
|---|---|---|---|---|---|---|
| Kelmarsh | 1 | 5.70 | 6.55 | 6.74 | 1.16 / 0.90 | 1.29 / 0.91 |
| Kelmarsh | 3 | 5.68 | 6.43 | 6.81 | 1.49 / 0.82 | 1.34 / 0.92 |
| Kelmarsh | 7 | 5.50 | 5.43 | 6.40 | 1.96 / 0.60 | 1.30 / 0.91 |
| Penmanshiel | 1 | 6.65 | 6.56 | 6.25 | 1.45 / 0.88 | 1.30 / 0.90 |
| Penmanshiel | 3 | 7.41 | 7.01 | 6.64 | 1.78 / 0.80 | 1.40 / 0.90 |
| Penmanshiel | 7 | 6.68 | 6.04 | 6.24 | 3.22 / 0.30 | 1.25 / 0.90 |

The forecast loses accuracy with lead time; the archive does not, because
it is not a forecast. At Kelmarsh the archive wind lies above the nacelle
wind on every day shown and the forecast on day 1 and day 3, the archive by
more. Nacelle anemometers sit behind the rotor and
usually read lower than the free wind, so part of that offset is expected.

### Weather history on all windows

Seed 0, 51 windows at Kelmarsh and 45 at Penmanshiel. MAE in MW (and as a
share of the 2.05 MW rating):

| Farm | Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| Kelmarsh | WindFM, measured history | 0.355 (17.3%) | 0.413 (20.1%) | 0.442 (21.6%) | 0.463 (22.6%) |
| Kelmarsh | **WindFM, weather history (clipped)** | **0.439 (21.4%)** | **0.495 (24.1%)** | **0.526 (25.7%)** | **0.539 (26.3%)** |
| Kelmarsh | WindFM, weather history (cut-in/cut-out), first 30 samples (optimistic) | 0.416 (20.3%) | 0.472 (23.0%) | 0.492 (24.0%) | 0.497 (24.3%) |
| Kelmarsh | persistence | 0.367 (17.9%) | 0.390 (19.0%) | 0.432 (21.1%) | 0.508 (24.8%) |
| Kelmarsh | climatology (2023 mean) | 0.516 (25.2%) | 0.509 (24.8%) | 0.510 (24.9%) | 0.496 (24.2%) |
| Kelmarsh | climatology (2023 median) | 0.485 (23.7%) | 0.478 (23.3%) | 0.479 (23.4%) | 0.464 (22.6%) |
| Kelmarsh | blend | 0.389 (19.0%) | 0.415 (20.2%) | 0.441 (21.5%) | 0.465 (22.7%) |
| Kelmarsh | archive wind → library curve (analysed weather, not a forecast) | 0.255 (12.4%) | 0.259 (12.7%) | 0.269 (13.1%) | 0.292 (14.2%) |
| Penmanshiel | WindFM, measured history | 0.451 (22.0%) | 0.537 (26.2%) | 0.552 (26.9%) | 0.551 (26.9%) |
| Penmanshiel | **WindFM, weather history (clipped)** | **0.457 (22.3%)** | **0.577 (28.1%)** | **0.597 (29.1%)** | **0.571 (27.8%)** |
| Penmanshiel | WindFM, weather history (cut-in/cut-out), first 30 samples (optimistic) | 0.437 (21.3%) | 0.553 (27.0%) | 0.577 (28.1%) | 0.539 (26.3%) |
| Penmanshiel | persistence | 0.445 (21.7%) | 0.566 (27.6%) | 0.607 (29.6%) | 0.603 (29.4%) |
| Penmanshiel | climatology (2023 mean) | 0.561 (27.4%) | 0.587 (28.6%) | 0.582 (28.4%) | 0.556 (27.1%) |
| Penmanshiel | climatology (2023 median) | 0.511 (24.9%) | 0.560 (27.3%) | 0.563 (27.5%) | 0.522 (25.5%) |
| Penmanshiel | blend | 0.445 (21.7%) | 0.525 (25.6%) | 0.539 (26.3%) | 0.531 (25.9%) |
| Penmanshiel | archive wind → library curve (analysed weather, not a forecast) | 0.323 (15.7%) | 0.366 (17.9%) | 0.391 (19.0%) | 0.365 (17.8%) |

RMSE in MW (and as a share of the rating):

| Farm | Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| Kelmarsh | WindFM, measured history | 0.497 (24.3%) | 0.580 (28.3%) | 0.617 (30.1%) | 0.633 (30.9%) |
| Kelmarsh | **WindFM, weather history (clipped)** | **0.585 (28.5%)** | **0.656 (32.0%)** | **0.687 (33.5%)** | **0.694 (33.9%)** |
| Kelmarsh | WindFM, weather history (cut-in/cut-out), first 30 samples (optimistic) | 0.568 (27.7%) | 0.648 (31.6%) | 0.667 (32.6%) | 0.671 (32.7%) |
| Kelmarsh | persistence | 0.529 (25.8%) | 0.544 (26.5%) | 0.599 (29.2%) | 0.692 (33.8%) |
| Kelmarsh | climatology (2023 mean) | 0.630 (30.7%) | 0.624 (30.4%) | 0.622 (30.3%) | 0.603 (29.4%) |
| Kelmarsh | climatology (2023 median) | 0.661 (32.2%) | 0.652 (31.8%) | 0.649 (31.6%) | 0.627 (30.6%) |
| Kelmarsh | blend | 0.504 (24.6%) | 0.521 (25.4%) | 0.545 (26.6%) | 0.569 (27.8%) |
| Kelmarsh | archive wind → library curve (analysed weather, not a forecast) | 0.386 (18.8%) | 0.383 (18.7%) | 0.403 (19.7%) | 0.437 (21.3%) |
| Penmanshiel | WindFM, measured history | 0.643 (31.3%) | 0.739 (36.1%) | 0.755 (36.8%) | 0.745 (36.3%) |
| Penmanshiel | **WindFM, weather history (clipped)** | **0.697 (34.0%)** | **0.836 (40.8%)** | **0.853 (41.6%)** | **0.812 (39.6%)** |
| Penmanshiel | WindFM, weather history (cut-in/cut-out), first 30 samples (optimistic) | 0.686 (33.5%) | 0.822 (40.1%) | 0.842 (41.1%) | 0.794 (38.7%) |
| Penmanshiel | persistence | 0.656 (32.0%) | 0.789 (38.5%) | 0.824 (40.2%) | 0.814 (39.7%) |
| Penmanshiel | climatology (2023 mean) | 0.659 (32.1%) | 0.693 (33.8%) | 0.689 (33.6%) | 0.654 (31.9%) |
| Penmanshiel | climatology (2023 median) | 0.689 (33.6%) | 0.749 (36.6%) | 0.751 (36.7%) | 0.699 (34.1%) |
| Penmanshiel | blend | 0.557 (27.2%) | 0.643 (31.4%) | 0.656 (32.0%) | 0.633 (30.9%) |
| Penmanshiel | archive wind → library curve (analysed weather, not a forecast) | 0.492 (24.0%) | 0.545 (26.6%) | 0.572 (27.9%) | 0.539 (26.3%) |

Bands: 5–95% coverage / 25–75% coverage (mean 5–95% width). A calibrated
band would cover about 86.5% / 48% with 50 samples and about 84% / 47% with
30.

| Farm | Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| Kelmarsh | WindFM, measured history | 80.6% / 46.0% (1.28 MW) | 80.3% / 46.6% (1.37 MW) | 79.7% / 46.4% (1.40 MW) | 80.7% / 46.2% (1.46 MW) |
| Kelmarsh | WindFM, weather history (clipped) | 79.0% / 45.7% (1.37 MW) | 81.1% / 46.2% (1.53 MW) | 80.1% / 46.1% (1.58 MW) | 80.5% / 46.2% (1.67 MW) |
| Kelmarsh | WindFM, weather history (cut-in/cut-out), first 30 samples (optimistic) | 76.9% / 46.4% (1.25 MW) | 77.7% / 47.0% (1.37 MW) | 78.0% / 47.8% (1.41 MW) | 79.0% / 49.3% (1.49 MW) |
| Penmanshiel | WindFM, measured history | 78.9% / 36.0% (1.31 MW) | 77.6% / 37.5% (1.42 MW) | 77.7% / 39.7% (1.45 MW) | 78.7% / 39.7% (1.51 MW) |
| Penmanshiel | WindFM, weather history (clipped) | 66.5% / 36.1% (0.77 MW) | 63.6% / 35.4% (0.85 MW) | 63.8% / 34.8% (0.88 MW) | 67.6% / 35.9% (0.95 MW) |
| Penmanshiel | WindFM, weather history (cut-in/cut-out), first 30 samples (optimistic) | 56.2% / 31.8% (0.62 MW) | 54.4% / 31.0% (0.70 MW) | 54.3% / 30.6% (0.73 MW) | 56.5% / 32.3% (0.75 MW) |

CRPS in MW at 24 / 48 / 72 / 168 h: Kelmarsh, measured history 0.254 /
0.292 / 0.314 / 0.324, weather history 0.300 / 0.334 / 0.354 / 0.365, climatological
distribution 0.340 / 0.335 / 0.335 / 0.324; Penmanshiel, measured history
0.326 / 0.378 / 0.392 / 0.388, weather history 0.364 / 0.453 / 0.471 / 0.440,
climatological distribution 0.350 / 0.377 / 0.378 / 0.355.

Skill of WindFM on weather history (clipped). The JSON has more pairs.

| Farm | Model vs reference | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| Kelmarsh | WindFM, weather history (clipped) vs WindFM, measured history | MAE | −0.239 [−0.443, −0.078] loses | −0.198 [−0.336, −0.089] loses | −0.189 [−0.319, −0.083] loses | −0.164 [−0.279, −0.070] loses |
| Kelmarsh | WindFM, weather history (clipped) vs WindFM, measured history | RMSE | −0.177 [−0.328, −0.058] loses | −0.131 [−0.271, −0.039] loses | −0.113 [−0.255, −0.020] loses | −0.096 [−0.212, −0.013] loses |
| Kelmarsh | WindFM, weather history (clipped) vs WindFM, measured history | CRPS | −0.178 [−0.345, −0.051] loses | −0.145 [−0.271, −0.051] loses | −0.129 [−0.250, −0.031] loses | −0.124 [−0.232, −0.033] loses |
| Kelmarsh | WindFM, weather history (clipped) vs persistence | MAE | −0.197 [−0.482, −0.006] loses | −0.267 [−0.492, −0.061] loses | −0.217 [−0.426, −0.036] loses | −0.061 [−0.234, +0.077] tie |
| Kelmarsh | WindFM, weather history (clipped) vs persistence | RMSE | −0.106 [−0.352, +0.058] tie | −0.206 [−0.376, −0.041] loses | −0.146 [−0.337, +0.011] tie | −0.003 [−0.149, +0.117] tie |
| Kelmarsh | WindFM, weather history (clipped) vs climatology | MAE | +0.148 [−0.019, +0.283] tie | +0.028 [−0.108, +0.148] tie | −0.030 [−0.164, +0.099] tie | −0.085 [−0.206, +0.027] tie |
| Kelmarsh | WindFM, weather history (clipped) vs climatology | RMSE | +0.071 [−0.089, +0.201] tie | −0.051 [−0.170, +0.059] tie | −0.104 [−0.224, +0.020] tie | −0.152 [−0.256, −0.064] loses |
| Kelmarsh | WindFM, weather history (clipped) vs climatological distribution | CRPS | +0.117 [−0.065, +0.267] tie | +0.002 [−0.121, +0.108] tie | −0.059 [−0.192, +0.063] tie | −0.125 [−0.239, −0.032] loses |
| Kelmarsh | WindFM, weather history (clipped) vs blend | MAE | −0.129 [−0.323, +0.034] tie | −0.193 [−0.329, −0.051] loses | −0.194 [−0.329, −0.062] loses | −0.159 [−0.290, −0.042] loses |
| Kelmarsh | WindFM, weather history (clipped) vs blend | RMSE | −0.161 [−0.351, −0.009] loses | −0.260 [−0.405, −0.119] loses | −0.260 [−0.405, −0.123] loses | −0.220 [−0.347, −0.108] loses |
| Penmanshiel | WindFM, weather history (clipped) vs WindFM, measured history | MAE | −0.013 [−0.250, +0.194] tie | −0.073 [−0.176, +0.045] tie | −0.081 [−0.145, −0.018] loses | −0.036 [−0.104, +0.026] tie |
| Penmanshiel | WindFM, weather history (clipped) vs WindFM, measured history | RMSE | −0.084 [−0.293, +0.112] tie | −0.131 [−0.201, −0.053] loses | −0.130 [−0.168, −0.093] loses | −0.090 [−0.142, −0.040] loses |
| Penmanshiel | WindFM, weather history (clipped) vs WindFM, measured history | CRPS | −0.116 [−0.355, +0.116] tie | −0.199 [−0.321, −0.069] loses | −0.201 [−0.281, −0.121] loses | −0.135 [−0.215, −0.058] loses |
| Penmanshiel | WindFM, weather history (clipped) vs persistence | MAE | −0.028 [−0.320, +0.195] tie | −0.019 [−0.213, +0.145] tie | +0.016 [−0.098, +0.112] tie | +0.054 [−0.050, +0.139] tie |
| Penmanshiel | WindFM, weather history (clipped) vs persistence | RMSE | −0.062 [−0.279, +0.134] tie | −0.060 [−0.215, +0.070] tie | −0.035 [−0.138, +0.047] tie | +0.002 [−0.094, +0.089] tie |
| Penmanshiel | WindFM, weather history (clipped) vs climatology | MAE | +0.186 [−0.037, +0.374] tie | +0.017 [−0.151, +0.185] tie | −0.026 [−0.152, +0.101] tie | −0.027 [−0.145, +0.094] tie |
| Penmanshiel | WindFM, weather history (clipped) vs climatology | RMSE | −0.057 [−0.229, +0.113] tie | −0.206 [−0.312, −0.091] loses | −0.237 [−0.318, −0.154] loses | −0.241 [−0.310, −0.166] loses |
| Penmanshiel | WindFM, weather history (clipped) vs climatological distribution | CRPS | −0.039 [−0.288, +0.182] tie | −0.203 [−0.385, −0.020] loses | −0.245 [−0.397, −0.105] loses | −0.241 [−0.364, −0.122] loses |
| Penmanshiel | WindFM, weather history (clipped) vs blend | MAE | −0.028 [−0.263, +0.188] tie | −0.098 [−0.253, +0.061] tie | −0.107 [−0.216, +0.006] tie | −0.076 [−0.184, +0.034] tie |
| Penmanshiel | WindFM, weather history (clipped) vs blend | RMSE | −0.251 [−0.404, −0.074] loses | −0.301 [−0.384, −0.205] loses | −0.301 [−0.368, −0.231] loses | −0.282 [−0.350, −0.213] loses |

### Sampling seed

- **Weather history.** Seed 1 (`weather_history/seed1/`, paired with the
  seed-1 measured-history runs) moved its MAE by at most 0.011 MW and
  changed one 14-day verdict: Kelmarsh's 72 h RMSE against persistence is a
  tie with seed 0 and a loss with seed 1 (upper bound −0.002). Pooled over
  both seeds, Penmanshiel's 72 h MAE against the blend becomes a loss with
  an upper bound of −0.000; each seed alone gives a tie
  ([`kelmarsh_2024/weather_history/skill_robustness.json`](../outputs/benchmark/kelmarsh_2024/weather_history/skill_robustness.json),
  [`penmanshiel_2024/weather_history/skill_robustness.json`](../outputs/benchmark/penmanshiel_2024/weather_history/skill_robustness.json)).
- **Against the forecast.** `nwp_baseline/seed1/` repeats the comparison
  against the seed-1 runs. The forecast and archive rows do not depend on
  WindFM's seed. Every MAE and RMSE verdict of WindFM on measured and on
  weather history against the forecast is the same (a loss); the skills moved by at most
  0.059. One CRPS verdict changes: WindFM against the library-curve
  forecast at 48 h at Kelmarsh, −0.222 [−0.580, +0.011] (tie) with seed 0
  and −0.267 [−0.664, −0.019] (loss) with seed 1.

### Hill of Towie and La Haute Borne

- **Hill of Towie 2020.** Open-Meteo's single-run archive does not have
  the ECMWF IFS runs of 1 January, 1 June and 31 December 2020 at Hill of
  Towie
  ([`open_meteo_single_runs_2017_2020.json`](../outputs/benchmark/farm_data/open_meteo_single_runs_2017_2020.json));
  in 2024 the first run it has is that of 14 March. The only archived
  forecast found for 2020 is JMA GSM's 10 m wind at lead
  days 1–4 (Previous Runs API). It has no 80 m wind, so hub height would
  need an assumed shear exponent; it is a coarse global model; and it does
  not reach 168 h. It was not used, and the archive row stays the
  comparison there, labelled an approximate upper bound.
- **La Haute Borne 2017** has no window that qualifies
  ([above](#la-haute-borne-is-not-scored)); the ECMWF IFS run of 1 June
  2017 is not archived either, and the only archived forecast found is
  JMA GSM's 10 m wind at lead days 1–2.

### Caveats for this comparison

- **Fewer windows, none before mid-March.** 39 and 35 windows, from
  mid-March 2024 on. The intervals are wide (−0.874 to
  −0.216 for WindFM's 24 h MAE skill at Kelmarsh), but every MAE and RMSE
  comparison of WindFM with the forecast is still a clear loss.
- **One run per window, uncorrected.** No ensemble and no statistical
  correction of the forecast wind (bias removal or model output
  statistics), which operational forecasters would add. The forecast row
  is therefore a plain, not a best, physical reference.
- **Leads start at 12 h.** With the 7 h delay and the runs that are
  archived, the 24 h horizon covers leads 12–35 h, not 0–23 h.
- **Nacelle wind and the empirical curves.** They map nacelle wind (behind
  the rotor) to power and are applied here to model wind, with no nacelle
  transfer function. This may be why the fitted curve does slightly worse
  than the published one at Kelmarsh.
- **One grid cell per farm**, requested at the centroid of the turbines
  used. The cell Open-Meteo returns lies 4.0 km from that centroid at
  Kelmarsh and 8.7 km at Penmanshiel. The hub heights differ per turbine,
  the wind profile does not.
- **Previous Runs API not used.** It has more models from January and
  February 2024, but only at fixed lead days up to 7, so it cannot supply
  the last hours of a 168 h window from runs issued before the origin, and
  it mixes runs of different ages within a window.
- **The weather history is favoured less than at Hill of Towie**, where its curve was
  fitted on the farm's own SCADA. Here it uses the library curve, which for
  the MM82 is generic, and 78.5 m for all Kelmarsh turbines, including the
  two at 68.5 m.

## All farms pooled

The sections above score each farm on its own.
[`scripts/benchmark_pooled.py`](../scripts/benchmark_pooled.py) reads the
per-window error sums that those runs stored (no model is run) and pools
Hill of Towie 2020, Kelmarsh 2024 and Penmanshiel 2024. La Haute Borne, the
fourth farm, has no scored window
([above](#la-haute-borne-is-not-scored)), so the farm counts below are out
of four with one not scored. Raw numbers:
[`pooled/results_pooled.json`](../outputs/benchmark/pooled/results_pooled.json).
The weightings, the bootstrap and the two checks were fixed in the script
before its first run.

### Result

- **Persistence: the pooled day-ahead win rests on Hill of Towie.** Pooled
  by window, WindFM's MAE is lower than persistence's at every horizon
  (skill +0.053 [+0.001, +0.103] at 24 h, +0.148 [+0.102, +0.200] at 168 h),
  but 69% of those windows are Hill of Towie's. With each farm weighted
  equally, WindFM **ties persistence at 24 and 48 h** (+0.029
  [−0.024, +0.076] and +0.049 [−0.010, +0.107]) and beats it at 72 and
  168 h (+0.083 [+0.024, +0.139] and +0.117 [+0.068, +0.167]). Farm by
  farm, its day-ahead MAE beats persistence at 1 of the 4 farms (Hill of
  Towie) and ties at 2. The 24 h win pooled by window also becomes a tie
  when Kelmarsh and Penmanshiel are resampled by the same 14-day blocks
  ([checks](#checks-of-the-pooled-figures)).
- **Climatology:** WindFM beats the climatological mean on MAE from 24 to
  72 h in both weightings, as it does at 2 of the 3 scored farms. At 168 h
  every farm is a tie; pooled by window that becomes a narrow win (+0.058
  [+0.005, +0.119]), with equal farm weights a tie (+0.046
  [−0.004, +0.103]). On RMSE WindFM **loses to climatology at 168 h** in
  both weightings (−0.071 and −0.084).
- **Blend:** no MAE difference at any horizon in either weighting (+0.033
  [−0.008, +0.078] at 24 h pooled by window). WindFM **loses to the blend on
  RMSE at every horizon** in both weightings: its RMSE is 8% to 11% higher
  pooled by window and 8% to 13% higher with equal farm weights. At 168 h it
  loses at all 3 scored farms.
- **Probabilistic:** WindFM's CRPS beats the climatological distribution at
  24 and 48 h in both weightings. At 72 h it beats it pooled by window and
  ties with equal farm weights, and at 168 h it ties (−0.007 and −0.030),
  where Penmanshiel loses.
- **Issued weather forecast** (Kelmarsh and Penmanshiel, the 74 windows
  that have one): WindFM **loses on MAE and RMSE at every horizon**, at both
  farms and in both weightings. Pooled by window, its day-ahead MAE is
  18.1% of the rating against 12.2% for the forecast through the library
  curve and 10.9% through the curve fitted on the reference year (MAE skill
  −0.485 [−0.775, −0.242]). On CRPS it ties the library-curve forecast at 24
  and 168 h and loses at 48 and 72 h.
- **Error level:** WindFM's pooled MAE is 19.4% of the rating at 24 h and
  23.6% at 168 h by window, and 19.6% and 24.2% with equal farm weights.
  WindFM on weather history (clipped) has a higher pooled MAE than WindFM on
  measured history at every horizon in both weightings (24 h: 19.8% by
  window and 20.9% with equal farm weights); no interval was computed for
  that difference.

So the defensible sentence over the farms is: *on measured history, over
the three farms that could be scored, WindFM's day-ahead MAE was not
significantly lower than persistence's with each farm weighted equally
(skill +0.03, 95% CI −0.02 to +0.08); it was lower at 72 and 168 h. It beat
a climatological mean on MAE up to 72 h but lost to it on RMSE at 168 h; it
did not beat the persistence-to-climatology blend on MAE when pooled (only
at Kelmarsh at 24 h), lost to it on RMSE at every horizon, and at the two
farms with an archived weather forecast lost to that forecast on MAE and
RMSE at every horizon.*

### Method

- **Errors as a share of rated power.** Each window's error sums are
  divided by its farm's rated power (2.3 MW at Hill of Towie, 2.05 MW at
  the other two) before pooling.
- **Two weightings.** *By window*: all forecast hours of all farms count
  once, so Hill of Towie's 216 of 312 windows dominate. *Farm average*: the
  mean of the three farms' error shares, so Penmanshiel's 45 windows weigh
  as much as Hill of Towie's 216; skill = 1 − mean error(WindFM) / mean
  error(reference). RMSE skill compares root mean squared errors as before.
- **Intervals.** 2,000 bootstrap resamples. In each, the 14-day blocks of
  forecast origins of each farm are drawn with replacement, separately for
  each farm (25, 21 and 23 blocks), and both pooled skills are recomputed;
  bootstrap seed 0. *Beats* or *loses* again means the whole 95% interval
  lies above or below 0.
- **Farm counts** use the stored per-farm verdicts (14-day blocks), as in
  the tables above.
- **Issued forecast.** Pooled over the 39 and 35 windows of Kelmarsh and
  Penmanshiel that have an issued forecast, with the same rules.
- **Checks in the script.** It stops if a stored per-farm error or skill
  (with its interval) differs by more than 10⁻⁹ from what it recomputes from
  the per-window sums, if a window set differs between the files of a
  farm, or if the Hill of Towie tables it reads differ from those under
  [Results](#results) and
  [WindFM on a history built from weather](#windfm-on-a-history-built-from-weather).

### Tables

MAE as a share of the rated power, all windows of the measured-history
runs (seed 0; windows in brackets). Persistence, climatology and blend as
above; the climatology is each farm's reference year.

| Horizon | Method | Hill of Towie 2020 (216) | Kelmarsh 2024 (51) | Penmanshiel 2024 (45) | Pooled by window (312) | Farm average |
|---|---|---|---|---|---|---|
| 24 h | WindFM, measured history | 19.3% | 17.3% | 22.0% | 19.4% | 19.6% |
| 24 h | WindFM, weather history (clipped) | 18.9% | 21.4% | 22.3% | 19.8% | 20.9% |
| 24 h | persistence | 20.8% | 17.9% | 21.7% | 20.5% | 20.1% |
| 24 h | climatology | 25.0% | 25.2% | 27.4% | 25.4% | 25.9% |
| 24 h | climatology (median) | 23.7% | 23.7% | 24.9% | 23.9% | 24.1% |
| 24 h | blend | 20.0% | 19.0% | 21.7% | 20.1% | 20.2% |
| 48 h | WindFM, measured history | 21.1% | 20.1% | 26.2% | 21.7% | 22.5% |
| 48 h | WindFM, weather history (clipped) | 20.9% | 24.1% | 28.1% | 22.5% | 24.4% |
| 48 h | persistence | 24.2% | 19.0% | 27.6% | 23.9% | 23.6% |
| 48 h | climatology | 24.9% | 24.8% | 28.6% | 25.4% | 26.1% |
| 48 h | climatology (median) | 23.7% | 23.3% | 27.3% | 24.2% | 24.8% |
| 48 h | blend | 21.9% | 20.2% | 25.6% | 22.2% | 22.6% |
| 72 h | WindFM, measured history | 21.9% | 21.6% | 26.9% | 22.6% | 23.5% |
| 72 h | WindFM, weather history (clipped) | 21.9% | 25.7% | 29.1% | 23.5% | 25.5% |
| 72 h | persistence | 26.1% | 21.1% | 29.6% | 25.8% | 25.6% |
| 72 h | climatology | 25.0% | 24.9% | 28.4% | 25.5% | 26.1% |
| 72 h | climatology (median) | 23.9% | 23.4% | 27.5% | 24.4% | 24.9% |
| 72 h | blend | 22.9% | 21.5% | 26.3% | 23.2% | 23.6% |
| 168 h | WindFM, measured history | 23.2% | 22.6% | 26.9% | 23.6% | 24.2% |
| 168 h | WindFM, weather history (clipped) | 22.7% | 26.3% | 27.8% | 24.0% | 25.6% |
| 168 h | persistence | 28.1% | 24.8% | 29.4% | 27.7% | 27.4% |
| 168 h | climatology | 24.9% | 24.2% | 27.1% | 25.1% | 25.4% |
| 168 h | climatology (median) | 23.6% | 22.6% | 25.5% | 23.7% | 23.9% |
| 168 h | blend | 23.9% | 22.7% | 25.9% | 24.0% | 24.1% |

WindFM's skill against each baseline, with the 95% interval. *Farms*
counts the per-farm verdicts of Hill of Towie, Kelmarsh and Penmanshiel;
La Haute Borne is not scored.

| Reference | Metric | Horizon | Farms: beats / ties / loses | Pooled by window [95% CI] | Verdict | Farm average [95% CI] | Verdict |
|---|---|---|---|---|---|---|---|
| persistence | MAE | 24 h | 1 / 2 / 0 | +0.053 [+0.001, +0.103] | beats | +0.029 [−0.024, +0.076] | tie |
| persistence | MAE | 48 h | 1 / 2 / 0 | +0.092 [+0.040, +0.146] | beats | +0.049 [−0.010, +0.107] | tie |
| persistence | MAE | 72 h | 2 / 1 / 0 | +0.124 [+0.077, +0.175] | beats | +0.083 [+0.024, +0.139] | beats |
| persistence | MAE | 168 h | 1 / 2 / 0 | +0.148 [+0.102, +0.200] | beats | +0.117 [+0.068, +0.167] | beats |
| persistence | RMSE | 24 h | 1 / 2 / 0 | +0.085 [+0.034, +0.136] | beats | +0.061 [+0.013, +0.104] | beats |
| persistence | RMSE | 48 h | 1 / 2 / 0 | +0.102 [+0.056, +0.150] | beats | +0.054 [+0.003, +0.105] | beats |
| persistence | RMSE | 72 h | 1 / 2 / 0 | +0.126 [+0.082, +0.173] | beats | +0.079 [+0.018, +0.137] | beats |
| persistence | RMSE | 168 h | 1 / 2 / 0 | +0.141 [+0.098, +0.192] | beats | +0.112 [+0.061, +0.164] | beats |
| climatology | MAE | 24 h | 2 / 1 / 0 | +0.236 [+0.183, +0.294] | beats | +0.244 [+0.172, +0.320] | beats |
| climatology | MAE | 48 h | 2 / 1 / 0 | +0.148 [+0.098, +0.205] | beats | +0.139 [+0.076, +0.209] | beats |
| climatology | MAE | 72 h | 2 / 1 / 0 | +0.114 [+0.063, +0.172] | beats | +0.101 [+0.042, +0.163] | beats |
| climatology | MAE | 168 h | 0 / 3 / 0 | +0.058 [+0.005, +0.119] | beats | +0.046 [−0.004, +0.103] | tie |
| climatology | RMSE | 24 h | 2 / 1 / 0 | +0.097 [+0.045, +0.152] | beats | +0.107 [+0.035, +0.184] | beats |
| climatology | RMSE | 48 h | 0 / 3 / 0 | +0.013 [−0.026, +0.057] | tie | +0.006 [−0.052, +0.068] | tie |
| climatology | RMSE | 72 h | 0 / 2 / 1 | −0.017 [−0.057, +0.026] | tie | −0.032 [−0.086, +0.024] | tie |
| climatology | RMSE | 168 h | 0 / 1 / 2 | −0.071 [−0.107, −0.030] | loses | −0.084 [−0.121, −0.042] | loses |
| climatological distribution | CRPS | 24 h | 2 / 1 / 0 | +0.161 [+0.103, +0.216] | beats | +0.159 [+0.082, +0.238] | beats |
| climatological distribution | CRPS | 48 h | 2 / 1 / 0 | +0.086 [+0.043, +0.131] | beats | +0.071 [+0.014, +0.131] | beats |
| climatological distribution | CRPS | 72 h | 1 / 2 / 0 | +0.055 [+0.010, +0.101] | beats | +0.031 [−0.024, +0.086] | tie |
| climatological distribution | CRPS | 168 h | 0 / 2 / 1 | −0.007 [−0.048, +0.036] | tie | −0.030 [−0.069, +0.010] | tie |
| climatology (median) | MAE | 24 h | 2 / 1 / 0 | +0.188 [+0.125, +0.247] | beats | +0.189 [+0.110, +0.268] | beats |
| climatology (median) | MAE | 48 h | 2 / 1 / 0 | +0.104 [+0.057, +0.152] | beats | +0.093 [+0.035, +0.153] | beats |
| climatology (median) | MAE | 72 h | 1 / 2 / 0 | +0.074 [+0.028, +0.120] | beats | +0.059 [+0.006, +0.111] | beats |
| climatology (median) | MAE | 168 h | 0 / 3 / 0 | +0.003 [−0.037, +0.047] | tie | −0.013 [−0.050, +0.025] | tie |
| climatology (median) | RMSE | 24 h | 2 / 1 / 0 | +0.158 [+0.092, +0.216] | beats | +0.157 [+0.079, +0.232] | beats |
| climatology (median) | RMSE | 48 h | 1 / 2 / 0 | +0.087 [+0.037, +0.132] | beats | +0.073 [+0.013, +0.128] | beats |
| climatology (median) | RMSE | 72 h | 1 / 2 / 0 | +0.062 [+0.011, +0.108] | beats | +0.040 [−0.016, +0.092] | tie |
| climatology (median) | RMSE | 168 h | 0 / 2 / 1 | +0.004 [−0.041, +0.046] | tie | −0.019 [−0.056, +0.019] | tie |
| blend | MAE | 24 h | 1 / 2 / 0 | +0.033 [−0.008, +0.078] | tie | +0.033 [−0.020, +0.091] | tie |
| blend | MAE | 48 h | 0 / 3 / 0 | +0.023 [−0.022, +0.073] | tie | +0.005 [−0.049, +0.063] | tie |
| blend | MAE | 72 h | 0 / 3 / 0 | +0.027 [−0.019, +0.076] | tie | +0.005 [−0.048, +0.060] | tie |
| blend | MAE | 168 h | 0 / 3 / 0 | +0.015 [−0.038, +0.072] | tie | −0.003 [−0.051, +0.049] | tie |
| blend | RMSE | 24 h | 0 / 1 / 2 | −0.079 [−0.119, −0.034] | loses | −0.076 [−0.127, −0.018] | loses |
| blend | RMSE | 48 h | 0 / 1 / 2 | −0.095 [−0.127, −0.060] | loses | −0.115 [−0.165, −0.061] | loses |
| blend | RMSE | 72 h | 0 / 1 / 2 | −0.093 [−0.130, −0.057] | loses | −0.119 [−0.176, −0.067] | loses |
| blend | RMSE | 168 h | 0 / 0 / 3 | −0.109 [−0.145, −0.072] | loses | −0.128 [−0.168, −0.087] | loses |

The same on the windows with an issued forecast (Kelmarsh and Penmanshiel).
The forecast's CRPS is its absolute error.

| Horizon | Method | Kelmarsh 2024 (39) | Penmanshiel 2024 (35) | Pooled by window (74) | Farm average |
|---|---|---|---|---|---|
| 24 h | WindFM, measured history | 15.9% | 20.7% | 18.1% | 18.3% |
| 24 h | WindFM, weather history (clipped) | 21.2% | 21.1% | 21.2% | 21.2% |
| 24 h | persistence | 16.8% | 20.1% | 18.4% | 18.5% |
| 24 h | blend | 17.8% | 20.8% | 19.2% | 19.3% |
| 24 h | NWP forecast → library curve | 10.6% | 14.0% | 12.2% | 12.3% |
| 24 h | NWP forecast → empirical curve | 10.9% | 10.8% | 10.9% | 10.9% |
| 48 h | WindFM, measured history | 18.3% | 25.7% | 21.8% | 22.0% |
| 48 h | WindFM, weather history (clipped) | 23.3% | 27.3% | 25.2% | 25.3% |
| 48 h | persistence | 18.1% | 26.0% | 21.8% | 22.1% |
| 48 h | blend | 19.5% | 25.3% | 22.2% | 22.4% |
| 48 h | NWP forecast → library curve | 10.8% | 15.6% | 13.1% | 13.2% |
| 48 h | NWP forecast → empirical curve | 11.3% | 11.8% | 11.5% | 11.5% |
| 72 h | WindFM, measured history | 19.9% | 26.2% | 22.9% | 23.0% |
| 72 h | WindFM, weather history (clipped) | 24.5% | 28.5% | 26.4% | 26.5% |
| 72 h | persistence | 19.2% | 28.0% | 23.4% | 23.6% |
| 72 h | blend | 20.5% | 25.9% | 23.1% | 23.2% |
| 72 h | NWP forecast → library curve | 11.5% | 17.2% | 14.2% | 14.3% |
| 72 h | NWP forecast → empirical curve | 12.0% | 12.7% | 12.3% | 12.3% |
| 168 h | WindFM, measured history | 20.5% | 25.6% | 22.9% | 23.1% |
| 168 h | WindFM, weather history (clipped) | 24.6% | 26.4% | 25.5% | 25.5% |
| 168 h | persistence | 21.6% | 27.9% | 24.6% | 24.8% |
| 168 h | blend | 21.5% | 25.4% | 23.3% | 23.4% |
| 168 h | NWP forecast → library curve | 15.2% | 18.8% | 16.9% | 17.0% |
| 168 h | NWP forecast → empirical curve | 15.5% | 16.8% | 16.1% | 16.1% |

| Reference | Metric | Horizon | Farms: beats / ties / loses | Pooled by window [95% CI] | Verdict | Farm average [95% CI] | Verdict |
|---|---|---|---|---|---|---|---|
| NWP forecast → library curve | MAE | 24 h | 0 / 0 / 2 | −0.485 [−0.775, −0.242] | loses | −0.485 [−0.778, −0.238] | loses |
| NWP forecast → library curve | MAE | 48 h | 0 / 0 / 2 | −0.672 [−0.940, −0.457] | loses | −0.671 [−0.937, −0.457] | loses |
| NWP forecast → library curve | MAE | 72 h | 0 / 0 / 2 | −0.611 [−0.893, −0.410] | loses | −0.606 [−0.888, −0.413] | loses |
| NWP forecast → library curve | MAE | 168 h | 0 / 0 / 2 | −0.358 [−0.488, −0.237] | loses | −0.358 [−0.486, −0.244] | loses |
| NWP forecast → library curve | RMSE | 24 h | 0 / 0 / 2 | −0.358 [−0.606, −0.136] | loses | −0.360 [−0.598, −0.143] | loses |
| NWP forecast → library curve | RMSE | 48 h | 0 / 0 / 2 | −0.535 [−0.764, −0.354] | loses | −0.546 [−0.785, −0.355] | loses |
| NWP forecast → library curve | RMSE | 72 h | 0 / 0 / 2 | −0.484 [−0.731, −0.307] | loses | −0.497 [−0.750, −0.311] | loses |
| NWP forecast → library curve | RMSE | 168 h | 0 / 0 / 2 | −0.244 [−0.362, −0.140] | loses | −0.245 [−0.364, −0.135] | loses |
| NWP forecast → library curve | CRPS | 24 h | 0 / 2 / 0 | −0.081 [−0.287, +0.099] | tie | −0.082 [−0.287, +0.103] | tie |
| NWP forecast → library curve | CRPS | 48 h | 0 / 1 / 1 | −0.203 [−0.391, −0.052] | loses | −0.202 [−0.388, −0.051] | loses |
| NWP forecast → library curve | CRPS | 72 h | 0 / 2 / 0 | −0.165 [−0.357, −0.028] | loses | −0.161 [−0.347, −0.028] | loses |
| NWP forecast → library curve | CRPS | 168 h | 0 / 2 / 0 | +0.029 [−0.056, +0.110] | tie | +0.029 [−0.055, +0.105] | tie |
| NWP forecast → empirical curve | MAE | 24 h | 0 / 0 / 2 | −0.669 [−1.015, −0.392] | loses | −0.681 [−1.021, −0.406] | loses |
| NWP forecast → empirical curve | MAE | 48 h | 0 / 0 / 2 | −0.897 [−1.223, −0.631] | loses | −0.912 [−1.231, −0.645] | loses |
| NWP forecast → empirical curve | MAE | 72 h | 0 / 0 / 2 | −0.855 [−1.204, −0.599] | loses | −0.866 [−1.207, −0.616] | loses |
| NWP forecast → empirical curve | MAE | 168 h | 0 / 0 / 2 | −0.426 [−0.578, −0.287] | loses | −0.431 [−0.580, −0.298] | loses |
| NWP forecast → empirical curve | RMSE | 24 h | 0 / 0 / 2 | −0.615 [−0.940, −0.342] | loses | −0.609 [−0.916, −0.342] | loses |
| NWP forecast → empirical curve | RMSE | 48 h | 0 / 0 / 2 | −0.842 [−1.130, −0.596] | loses | −0.832 [−1.128, −0.585] | loses |
| NWP forecast → empirical curve | RMSE | 72 h | 0 / 0 / 2 | −0.778 [−1.076, −0.548] | loses | −0.774 [−1.079, −0.534] | loses |
| NWP forecast → empirical curve | RMSE | 168 h | 0 / 0 / 2 | −0.346 [−0.488, −0.218] | loses | −0.344 [−0.485, −0.214] | loses |
| NWP forecast → empirical curve | CRPS | 24 h | 0 / 1 / 1 | −0.215 [−0.463, −0.020] | loses | −0.225 [−0.466, −0.029] | loses |
| NWP forecast → empirical curve | CRPS | 48 h | 0 / 1 / 1 | −0.364 [−0.587, −0.176] | loses | −0.375 [−0.593, −0.185] | loses |
| NWP forecast → empirical curve | CRPS | 72 h | 0 / 1 / 1 | −0.341 [−0.582, −0.158] | loses | −0.349 [−0.588, −0.171] | loses |
| NWP forecast → empirical curve | CRPS | 168 h | 0 / 2 / 0 | −0.019 [−0.122, +0.074] | tie | −0.023 [−0.123, +0.066] | tie |

### Checks of the pooled figures

- **Sampling seed.** With the seed-1 runs of all three farms, three
  verdicts change, all with equal farm weights and all from *beats* to
  *tie*: RMSE against persistence at 48 h, CRPS at 48 h and MAE against
  climatology (median) at 72 h. Every verdict pooled by window is the same
  (`seeds` and `seed_check` in the JSON).
- **Shared weather of the 2024 farms.** Kelmarsh and Penmanshiel are scored
  on the same weeks of 2024, and their weather is correlated, which the
  separate resampling ignores. Resampling them by the same 14-day blocks
  changes one verdict: WindFM's 24 h MAE against persistence pooled by
  window becomes a tie (+0.053 [−0.001, +0.101]) (`joint_blocks_check`).

### Caveats for the pooled figures

- **Three farms are not a sample of farms.** They differ in site, turbine
  model, year and input processing. The pooled figures summarise these
  three, not wind farms in general.
- **Neither weighting is neutral.** By window, Hill of Towie decides most
  verdicts. With equal farm weights, Kelmarsh's and Penmanshiel's 51 and 45
  windows weigh as much as Hill of Towie's 216, so the result is noisier
  and leans on the per-farm verdicts that depend on the seed (Penmanshiel's
  72 h win over persistence, for example).
- **The intervals leave out** WindFM's sampling noise (see the seed check),
  the shared weather of neighbouring blocks, and any correlation between
  farms apart from the check above.
- **The issued-forecast comparison** covers two farms from mid-March 2024
  only.

<!-- check_doc_numbers: end -->

## Reproduce

```bash
# The Zenodo files in data/<farm>/raw/ (python scripts/download_data.py)
python -m src.data.hot_loader --zips data/hill_of_towie/raw/2020.zip
python -m src.data.hot_loader --zips data/hill_of_towie/raw/2019.zip --out reference.parquet
python scripts/benchmark_measured_history.py --datasets hill_of_towie --n_samples 50 \
    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 0 --device mps \
    --output_dir outputs/benchmark/baselines_hot2020

# WindFM on a history built from weather, same windows. Needs the results above (default
# --measured_results); makes one Open-Meteo archive request, cached in
# data/open_meteo/raw/.
python scripts/benchmark_weather_history.py --output_dir outputs/benchmark/weather_history_hot2020

# Second sampling seed for both, and the seed / block-length summary
python scripts/benchmark_measured_history.py --datasets hill_of_towie --n_samples 50 \
    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 1 --device mps \
    --output_dir outputs/benchmark/seed_check/measured_seed1
python scripts/benchmark_weather_history.py --seed 1 --device mps \
    --output_dir outputs/benchmark/seed_check/weather_history_seed1
python scripts/benchmark_robustness.py \
    --measured outputs/benchmark/baselines_hot2020/results_windfm.json \
               outputs/benchmark/seed_check/measured_seed1/results_windfm.json \
    --app outputs/benchmark/weather_history_hot2020/results_weather_history.json \
          outputs/benchmark/seed_check/weather_history_seed1/results_weather_history.json \
    --output outputs/benchmark/seed_check/skill_robustness.json

# Kelmarsh and Penmanshiel 2024 (hourly tables: data.md#reproduce), about
# 10 min per run; then the same four commands with penmanshiel and
# outputs/benchmark/penmanshiel_2024
python scripts/benchmark_measured_history.py --datasets kelmarsh --n_samples 50 \
    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 0 --device mps \
    --output_dir outputs/benchmark/kelmarsh_2024
python scripts/benchmark_measured_history.py --datasets kelmarsh --n_samples 50 \
    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 1 --device mps \
    --output_dir outputs/benchmark/kelmarsh_2024/seed1
python scripts/benchmark_robustness.py \
    --measured outputs/benchmark/kelmarsh_2024/results_windfm.json \
               outputs/benchmark/kelmarsh_2024/seed1/results_windfm.json \
    --output outputs/benchmark/kelmarsh_2024/skill_robustness.json
python scripts/benchmark_tables.py outputs/benchmark/kelmarsh_2024/results_windfm.json

# WindFM on weather history at Kelmarsh (about 11 min per run; Penmanshiel likewise),
# then the issued-forecast baseline (Open-Meteo Single Runs, cached in
# data/open_meteo/raw/; 171 and 145 requests on a cold cache, one per
# second) and the seed summary
python scripts/benchmark_weather_history.py --dataset kelmarsh \
    --measured_results outputs/benchmark/kelmarsh_2024/results_windfm.json \
    --device mps --output_dir outputs/benchmark/kelmarsh_2024/weather_history
python scripts/benchmark_weather_history.py --dataset kelmarsh \
    --measured_results outputs/benchmark/kelmarsh_2024/seed1/results_windfm.json \
    --seed 1 --device mps --output_dir outputs/benchmark/kelmarsh_2024/weather_history/seed1
python scripts/benchmark_issued_forecast.py --dataset kelmarsh \
    --measured_results outputs/benchmark/kelmarsh_2024/results_windfm.json \
    --app_results outputs/benchmark/kelmarsh_2024/weather_history/results_weather_history.json \
    --output_dir outputs/benchmark/kelmarsh_2024/nwp_baseline
python scripts/benchmark_issued_forecast.py --dataset kelmarsh \
    --measured_results outputs/benchmark/kelmarsh_2024/seed1/results_windfm.json \
    --app_results outputs/benchmark/kelmarsh_2024/weather_history/seed1/results_weather_history.json \
    --output_dir outputs/benchmark/kelmarsh_2024/nwp_baseline/seed1
python scripts/benchmark_robustness.py \
    --measured outputs/benchmark/kelmarsh_2024/results_windfm.json \
               outputs/benchmark/kelmarsh_2024/seed1/results_windfm.json \
    --app outputs/benchmark/kelmarsh_2024/weather_history/results_weather_history.json \
          outputs/benchmark/kelmarsh_2024/weather_history/seed1/results_weather_history.json \
    --output outputs/benchmark/kelmarsh_2024/weather_history/skill_robustness.json

# All farms pooled, from the result files above (seeds 0 and 1; no model run)
python scripts/benchmark_pooled.py --output outputs/benchmark/pooled/results_pooled.json
```

`kelmarsh_2024/provenance.json` and `penmanshiel_2024/provenance.json`
(input checksums, weight hashes, commits, environment, run times) were
assembled by hand after the runs with a helper that is not in the
repository, as their `what` field says; no command regenerates them. The
result files they describe each record the command that wrote them.

The three tables per farm of WindFM against the baselines (Hill of Towie
under [Results](#results), Kelmarsh and Penmanshiel under
[Two more farms](#two-more-farms-kelmarsh-and-penmanshiel-2024)) are the
output of `scripts/benchmark_tables.py`; `tests/test_benchmark_tables.py`
checks that they still match the stored result files. The three tables per
farm against the issued forecast are printed by `scripts/benchmark_issued_forecast.py`,
and `tests/test_benchmark_issued_forecast.py` checks them the same way. The pooled tables
are printed by `scripts/benchmark_pooled.py` and checked by
`tests/test_benchmark_pooled.py`. `scripts/check_doc_numbers.py` (run by
`tests/test_check_doc_numbers.py`) traces every number in the parts of this
file and of README.md about Kelmarsh, Penmanshiel, La Haute Borne and the
pooled results to a stored result file, or to a setting of the protocol
such as a horizon or a block length.
