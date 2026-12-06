# The forecasting study: where it stands

The study asks whether models that read the issued weather forecast predict
one turbine's hourly power for the next 168 h better than that forecast put
through a power curve. Its rules were committed before any model was
trained: [study_protocol.md](study_protocol.md). This page reports what has
been done so far. Every number in its checked part comes from a file under
[`outputs/study/`](../outputs/study/) (`scripts/check_doc_numbers.py`).

**Nothing on this page is a test result.** No trained model has been scored
on 2024 or 2025. Every model score below is on the 2023 validation windows,
where the models get the *analysed* weather, the best estimate of what the
weather actually was, instead of a forecast issued in advance. That is easier
than real use: these numbers are optimistic, and they cannot show how a model
copes with forecast error ([The analysis is not a
forecast](#the-analysis-is-not-a-forecast)).

## What is compared

Each forecast is for one turbine, from an origin O, for the 168 hours after
it. Errors are in % of the turbine's rated power (2.3 MW at Hill of Towie,
2.05 MW at Kelmarsh and Penmanshiel), averaged over forecast hours 1 to h
for h = 24, 48, 72 and 168 h. The farm average weights the three farms
equally, whatever their number of windows.

- **MAE** is the mean absolute error of the point forecast, which for a
  quantile forecast is its median. **RMSE** is the root mean squared error.
- **Probabilistic score**: twice the mean pinball loss over the 19 quantiles
  5%, 10%, …, 95%. For a single-valued forecast it equals the MAE; a band of
  the right width lowers it.
- **Skill** of X against Y is 1 − error(X) / error(Y): +0.10 means X's error
  is 10% lower than Y's. Its 95% interval comes from a block bootstrap
  (14-day blocks of origins drawn separately for each farm, 2,000 resamples,
  seed 0). *Beats* or *loses* means the whole interval lies above or below 0;
  anything else is a *tie*.

The baselines:

| Name | Forecast |
|---|---|
| persistence | the last measured hourly power, repeated |
| climatology (mean) | the turbine's mean power in the year before |
| climatological distribution | the 19 quantiles of the turbine's hourly power in the year before |
| blend | climatology plus a decaying share of the last power's distance from it |
| weather → library curve | the hub-height wind of the weather through the turbine model's catalogue power curve |
| weather → fitted curve | the same wind through a power curve fitted per farm on 2017–2022 SCADA |

**Design A** is gradient boosting (scikit-learn's
`HistGradientBoostingRegressor`), one model per quantile. For every forecast
hour it reads the weather of that hour (hub-height wind speed, direction,
wind shear, air density), the weather through the fitted curve from 3 h
before to 3 h after that hour, the lead time, hour of day and month, and
three numbers from the measured power before the origin: the last hour's
power, the mean of the last 24 hours, and how far measured power stood above
or below the weather through the fitted curve in the hours just before the
origin. It also knows which turbine it is. Where its 19 quantiles cross, they
are sorted; then they are clipped to [0, rated power].

Two more models use A's chosen configuration:

- **A without history** reads no measured power at all. Comparing A with it
  shows what the measured history adds.
- **A app-eligible** is the variant the app could run at a site with no
  measurements: no turbine identity, no measured power, and the catalogue
  curve instead of the fitted one. It is trained on two farms and scored on
  the third, for each farm in turn (*leave one farm out*), and compared with
  the weather through the library curve.

## Validation results (2023)

**Read these as optimistic.** The models and the two curves were given the
analysed weather of every forecast hour, which no forecaster has in advance.
The validation year was used only to choose among A's three configurations.

<!-- check_doc_numbers: start -->
- **A against the weather through the fitted curve.** A's day-ahead MAE was
  8.8% of rated power (farm average), against 10.8% for the curve: a skill
  of +0.188 (95% interval +0.162 to +0.210). It beat the curve on MAE at
  every horizon and on every farm, and its probabilistic score was 6.6%
  against 10.8%. Its RMSE lead is smaller, and at Hill of Towie at 168 h it
  is a tie (+0.035, −0.004 to +0.098).
- **Lead time made no difference.** A's MAE was 8.8% at 24 h and 8.9% at
  168 h, the fitted curve's 10.8% at both. With analysed weather, day 7 is as
  well known as day 1. With an issued forecast it is not
  ([below](#the-analysis-is-not-a-forecast)), so the test errors should grow
  with lead, and A's margin over the curve may shrink or vanish.
- **The measured history adds little.** Without it, A's day-ahead MAE was
  8.9%. A with history beats A without by +0.014 (+0.006 to +0.023) at 24 h
  and ties at 168 h (+0.001, −0.004 to +0.007). Nearly all of A's gain over
  the curve comes from reading the weather better (direction, shear,
  density, neighbouring hours, the turbine), not from the measured power.
  This may change in the test: there the history is the only input that can
  reveal an error of the issued forecast.
- **The app-eligible variant, leave one farm out**, had a day-ahead MAE of
  12.6% against 14.9% for the weather through the library curve: a skill of
  +0.155 (+0.136 to +0.174) in the farm average. The gain is not everywhere.
  At Hill of Towie, whose library curve is itself a fit to that farm's 2019
  SCADA, it ties (−0.014, −0.045 to +0.010). It beats the library curve at
  Kelmarsh (+0.223) and Penmanshiel (+0.206), where the catalogue curves fit
  badly (Penmanshiel's is a generic placeholder), so much of the gain may be
  a better curve learned from the other two farms rather than skill that
  transfers to any site.
- **A's bands look right at the top and do not widen with lead.** On day 1,
  94.0% of the measured hours lay at or below A's 95% quantile and 75.5% at
  or below its 75% quantile, close to the levels. 31.0% lay at or below its
  25% quantile and 52.8% at or below its median, more than the levels; part
  or all of that excess may come from the hours of zero power, which count
  as at or below a quantile of zero, so the lower half cannot be judged this
  way. The band is as wide on day 7 as on day 1, 43.4% against 43.2% of
  rated power, because nothing in the analysed weather tells the model that
  day 7 is less certain.
- **Curtailment at Hill of Towie.** In the first quarter of 2023, when the
  farm's power set-point was often below rated, A's day-ahead MAE there was
  14.5% and its median was 5.9 percentage points too high on average; in the
  other quarters 7.0% to 8.8%, within 0.5 points. The fitted curve shows the
  same pattern (16.5% and 6.4 points too high in that quarter). The measured
  history corrects little of it: A without history was 6.8 points too high.

### Windows

Complete windows of the window index
([`windows.json`](../outputs/study/windows.json)); for the 2024 primary
test, those with an issued run. Only the training and validation windows
have been used so far.

| Farm | Train 2017–2022 | Validation 2023 | Test 2024, with a run | Dense test 2024 | Confirmation 2025 | Dense confirmation 2025 |
|---|---|---|---|---|---|---|
| Hill of Towie | 34,509 | 6,554 | 179 | 5,397 | 194 | 5,804 |
| Kelmarsh | 9,590 | 1,697 | 39 | 1,175 | – | – |
| Penmanshiel | 20,937 | 1,511 | 35 | 1,061 | – | – |
| All | 65,036 | 9,762 | 253 | 7,633 | 194 | 5,804 |

### Design A's configurations

Listed in `scripts/study_design_a.py` before any was validated
(scikit-learn's names; the other settings are in the script). Each was
trained on 4,000,000 (window, hour) rows of the training windows drawn with
seed 0, one model per quantile level. A2 was chosen: its farm-averaged
day-ahead MAE was 8.75%, against 8.96% for A1 and 9.27% for A3.

| Configuration | `max_iter` | `learning_rate` | `max_leaf_nodes` | `min_samples_leaf` | `l2_regularization` |
|---|---|---|---|---|---|
| A1 | 300 | 0.1 | 31 | 200 | 0 |
| A2 | 600 | 0.05 | 63 | 500 | 1 |
| A3 | 300 | 0.1 | 15 | 2000 | 1 |

### Every method, farm average

MAE and probabilistic score, % of rated power. For the single-valued
forecasts (persistence, climatology, blend, the two curves) the two are
equal.

| Method | MAE 24 h | MAE 168 h | Probabilistic score 24 h | Probabilistic score 168 h |
|---|---|---|---|---|
| persistence | 18.7% | 25.9% | 18.7% | 25.9% |
| climatology (mean) | 23.9% | 23.8% | 23.9% | 23.8% |
| climatological distribution | 21.6% | 21.5% | 15.9% | 15.9% |
| blend | 18.4% | 22.6% | 18.4% | 22.6% |
| weather → library curve | 14.9% | 15.0% | 14.9% | 15.0% |
| weather → fitted curve | 10.8% | 10.8% | 10.8% | 10.8% |
| A1 | 9.0% | 9.1% | 6.8% | 6.9% |
| A2 | 8.8% | 8.9% | 6.6% | 6.7% |
| A3 | 9.3% | 9.4% | 7.0% | 7.0% |
| A without history | 8.9% | 8.9% | 6.8% | 6.8% |
| A app-eligible (leave one farm out) | 12.6% | 12.6% | 9.7% | 9.7% |

### Per farm

MAE / probabilistic score, % of rated power, over the first h forecast hours.

| Method | Farm | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| persistence | Hill of Towie | 18.0 / 18.0 | 20.8 / 20.8 | 22.2 / 22.2 | 23.8 / 23.8 |
| persistence | Kelmarsh | 17.1 / 17.1 | 20.2 / 20.2 | 22.1 / 22.1 | 24.5 / 24.5 |
| persistence | Penmanshiel | 21.0 / 21.0 | 25.4 / 25.4 | 27.3 / 27.3 | 29.4 / 29.4 |
| persistence | farm average | 18.7 / 18.7 | 22.1 / 22.1 | 23.9 / 23.9 | 25.9 / 25.9 |
| climatology (mean) | Hill of Towie | 22.4 / 22.4 | 22.4 / 22.4 | 22.4 / 22.4 | 22.5 / 22.5 |
| climatology (mean) | Kelmarsh | 21.6 / 21.6 | 21.5 / 21.5 | 21.3 / 21.3 | 21.3 / 21.3 |
| climatology (mean) | Penmanshiel | 27.8 / 27.8 | 27.7 / 27.7 | 27.7 / 27.7 | 27.7 / 27.7 |
| climatology (mean) | farm average | 23.9 / 23.9 | 23.9 / 23.9 | 23.8 / 23.8 | 23.8 / 23.8 |
| climatological distribution | Hill of Towie | 19.3 / 14.5 | 19.4 / 14.6 | 19.4 / 14.6 | 19.5 / 14.6 |
| climatological distribution | Kelmarsh | 20.3 / 15.1 | 20.1 / 15.0 | 19.9 / 14.8 | 19.9 / 14.8 |
| climatological distribution | Penmanshiel | 25.4 / 18.2 | 25.3 / 18.2 | 25.2 / 18.1 | 25.3 / 18.1 |
| climatological distribution | farm average | 21.6 / 15.9 | 21.6 / 15.9 | 21.5 / 15.9 | 21.5 / 15.9 |
| blend | Hill of Towie | 17.8 / 17.8 | 19.6 / 19.6 | 20.3 / 20.3 | 21.3 / 21.3 |
| blend | Kelmarsh | 16.3 / 16.3 | 18.3 / 18.3 | 19.2 / 19.2 | 20.2 / 20.2 |
| blend | Penmanshiel | 21.1 / 21.1 | 23.9 / 23.9 | 24.9 / 24.9 | 26.3 / 26.3 |
| blend | farm average | 18.4 / 18.4 | 20.6 / 20.6 | 21.5 / 21.5 | 22.6 / 22.6 |
| weather → library curve | Hill of Towie | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 |
| weather → library curve | Kelmarsh | 14.7 / 14.7 | 14.7 / 14.7 | 14.8 / 14.8 | 14.9 / 14.9 |
| weather → library curve | Penmanshiel | 18.6 / 18.6 | 18.6 / 18.6 | 18.6 / 18.6 | 18.6 / 18.6 |
| weather → library curve | farm average | 14.9 / 14.9 | 14.9 / 14.9 | 14.9 / 14.9 | 15.0 / 15.0 |
| weather → fitted curve | Hill of Towie | 11.7 / 11.7 | 11.7 / 11.7 | 11.7 / 11.7 | 11.7 / 11.7 |
| weather → fitted curve | Kelmarsh | 9.1 / 9.1 | 9.1 / 9.1 | 9.1 / 9.1 | 9.1 / 9.1 |
| weather → fitted curve | Penmanshiel | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 |
| weather → fitted curve | farm average | 10.8 / 10.8 | 10.8 / 10.8 | 10.8 / 10.8 | 10.8 / 10.8 |
| A1 | Hill of Towie | 9.7 / 7.3 | 9.8 / 7.3 | 9.8 / 7.4 | 9.9 / 7.5 |
| A1 | Kelmarsh | 7.9 / 6.0 | 7.9 / 6.0 | 7.9 / 6.0 | 8.0 / 6.1 |
| A1 | Penmanshiel | 9.2 / 7.0 | 9.3 / 7.0 | 9.3 / 7.0 | 9.3 / 7.0 |
| A1 | farm average | 9.0 / 6.8 | 9.0 / 6.8 | 9.0 / 6.8 | 9.1 / 6.9 |
| A2 | Hill of Towie | 9.6 / 7.2 | 9.6 / 7.2 | 9.7 / 7.3 | 9.8 / 7.4 |
| A2 | Kelmarsh | 7.7 / 5.9 | 7.7 / 5.9 | 7.7 / 5.9 | 7.8 / 6.0 |
| A2 | Penmanshiel | 9.0 / 6.9 | 9.0 / 6.9 | 9.0 / 6.9 | 9.0 / 6.9 |
| A2 | farm average | 8.8 / 6.6 | 8.8 / 6.7 | 8.8 / 6.7 | 8.9 / 6.7 |
| A3 | Hill of Towie | 9.9 / 7.5 | 9.9 / 7.5 | 10.0 / 7.5 | 10.0 / 7.5 |
| A3 | Kelmarsh | 8.1 / 6.1 | 8.1 / 6.1 | 8.1 / 6.1 | 8.2 / 6.2 |
| A3 | Penmanshiel | 9.8 / 7.3 | 9.8 / 7.3 | 9.9 / 7.3 | 9.9 / 7.3 |
| A3 | farm average | 9.3 / 7.0 | 9.3 / 7.0 | 9.3 / 7.0 | 9.4 / 7.0 |
| A without history | Hill of Towie | 9.8 / 7.5 | 9.8 / 7.4 | 9.8 / 7.4 | 9.8 / 7.4 |
| A without history | Kelmarsh | 7.8 / 6.0 | 7.8 / 6.0 | 7.8 / 6.0 | 7.9 / 6.0 |
| A without history | Penmanshiel | 9.0 / 6.9 | 9.0 / 6.9 | 9.0 / 6.9 | 9.0 / 6.9 |
| A without history | farm average | 8.9 / 6.8 | 8.9 / 6.8 | 8.9 / 6.8 | 8.9 / 6.8 |
| A app-eligible (leave one farm out) | Hill of Towie | 11.6 / 9.1 | 11.6 / 9.1 | 11.6 / 9.1 | 11.7 / 9.1 |
| A app-eligible (leave one farm out) | Kelmarsh | 11.4 / 8.4 | 11.4 / 8.4 | 11.4 / 8.4 | 11.5 / 8.5 |
| A app-eligible (leave one farm out) | Penmanshiel | 14.8 / 11.4 | 14.7 / 11.4 | 14.7 / 11.4 | 14.7 / 11.4 |
| A app-eligible (leave one farm out) | farm average | 12.6 / 9.7 | 12.6 / 9.7 | 12.6 / 9.7 | 12.6 / 9.7 |

### Skills with 95% intervals

| Comparison | Metric | Farm | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| A1 vs weather → fitted curve | MAE | Hill of Towie | +0.168 [+0.115, +0.216] beats | +0.166 [+0.116, +0.212] beats | +0.164 [+0.114, +0.210] beats | +0.157 [+0.114, +0.204] beats |
| A1 vs weather → fitted curve | MAE | Kelmarsh | +0.130 [+0.109, +0.158] beats | +0.127 [+0.106, +0.154] beats | +0.124 [+0.104, +0.151] beats | +0.115 [+0.096, +0.138] beats |
| A1 vs weather → fitted curve | MAE | Penmanshiel | +0.198 [+0.166, +0.227] beats | +0.196 [+0.163, +0.224] beats | +0.195 [+0.163, +0.223] beats | +0.193 [+0.161, +0.221] beats |
| A1 vs weather → fitted curve | MAE | farm average | +0.168 [+0.142, +0.190] beats | +0.166 [+0.141, +0.186] beats | +0.164 [+0.139, +0.185] beats | +0.158 [+0.137, +0.179] beats |
| A1 vs weather → fitted curve | probabilistic score | Hill of Towie | +0.375 [+0.342, +0.404] beats | +0.373 [+0.344, +0.401] beats | +0.370 [+0.340, +0.399] beats | +0.364 [+0.336, +0.395] beats |
| A1 vs weather → fitted curve | probabilistic score | Kelmarsh | +0.339 [+0.323, +0.361] beats | +0.337 [+0.321, +0.359] beats | +0.335 [+0.320, +0.356] beats | +0.329 [+0.315, +0.348] beats |
| A1 vs weather → fitted curve | probabilistic score | Penmanshiel | +0.391 [+0.368, +0.412] beats | +0.389 [+0.365, +0.410] beats | +0.389 [+0.366, +0.410] beats | +0.388 [+0.364, +0.409] beats |
| A1 vs weather → fitted curve | probabilistic score | farm average | +0.370 [+0.354, +0.385] beats | +0.368 [+0.353, +0.382] beats | +0.367 [+0.351, +0.381] beats | +0.363 [+0.348, +0.377] beats |
| A2 vs weather → fitted curve | MAE | Hill of Towie | +0.181 [+0.127, +0.228] beats | +0.178 [+0.129, +0.223] beats | +0.174 [+0.125, +0.221] beats | +0.168 [+0.123, +0.214] beats |
| A2 vs weather → fitted curve | MAE | Kelmarsh | +0.155 [+0.135, +0.180] beats | +0.150 [+0.131, +0.175] beats | +0.146 [+0.128, +0.170] beats | +0.138 [+0.121, +0.158] beats |
| A2 vs weather → fitted curve | MAE | Penmanshiel | +0.221 [+0.186, +0.251] beats | +0.218 [+0.183, +0.249] beats | +0.217 [+0.183, +0.248] beats | +0.216 [+0.182, +0.247] beats |
| A2 vs weather → fitted curve | MAE | farm average | +0.188 [+0.162, +0.210] beats | +0.184 [+0.160, +0.206] beats | +0.182 [+0.158, +0.204] beats | +0.177 [+0.155, +0.198] beats |
| A2 vs weather → fitted curve | probabilistic score | Hill of Towie | +0.385 [+0.357, +0.411] beats | +0.382 [+0.357, +0.407] beats | +0.378 [+0.350, +0.405] beats | +0.371 [+0.345, +0.400] beats |
| A2 vs weather → fitted curve | probabilistic score | Kelmarsh | +0.355 [+0.338, +0.377] beats | +0.351 [+0.335, +0.373] beats | +0.349 [+0.334, +0.369] beats | +0.343 [+0.329, +0.361] beats |
| A2 vs weather → fitted curve | probabilistic score | Penmanshiel | +0.403 [+0.379, +0.425] beats | +0.402 [+0.377, +0.424] beats | +0.401 [+0.377, +0.423] beats | +0.400 [+0.375, +0.423] beats |
| A2 vs weather → fitted curve | probabilistic score | farm average | +0.383 [+0.368, +0.397] beats | +0.380 [+0.366, +0.394] beats | +0.378 [+0.363, +0.392] beats | +0.374 [+0.359, +0.388] beats |
| A3 vs weather → fitted curve | MAE | Hill of Towie | +0.153 [+0.098, +0.202] beats | +0.152 [+0.099, +0.198] beats | +0.150 [+0.099, +0.197] beats | +0.145 [+0.103, +0.193] beats |
| A3 vs weather → fitted curve | MAE | Kelmarsh | +0.113 [+0.090, +0.141] beats | +0.109 [+0.088, +0.138] beats | +0.107 [+0.086, +0.135] beats | +0.098 [+0.078, +0.122] beats |
| A3 vs weather → fitted curve | MAE | Penmanshiel | +0.147 [+0.121, +0.170] beats | +0.145 [+0.119, +0.167] beats | +0.144 [+0.118, +0.166] beats | +0.141 [+0.116, +0.162] beats |
| A3 vs weather → fitted curve | MAE | farm average | +0.140 [+0.116, +0.160] beats | +0.137 [+0.115, +0.157] beats | +0.136 [+0.113, +0.155] beats | +0.130 [+0.112, +0.149] beats |
| A3 vs weather → fitted curve | probabilistic score | Hill of Towie | +0.362 [+0.326, +0.393] beats | +0.361 [+0.327, +0.390] beats | +0.360 [+0.327, +0.389] beats | +0.357 [+0.329, +0.386] beats |
| A3 vs weather → fitted curve | probabilistic score | Kelmarsh | +0.328 [+0.312, +0.350] beats | +0.326 [+0.310, +0.348] beats | +0.325 [+0.309, +0.346] beats | +0.320 [+0.305, +0.338] beats |
| A3 vs weather → fitted curve | probabilistic score | Penmanshiel | +0.366 [+0.347, +0.384] beats | +0.365 [+0.346, +0.383] beats | +0.365 [+0.346, +0.383] beats | +0.364 [+0.344, +0.381] beats |
| A3 vs weather → fitted curve | probabilistic score | farm average | +0.354 [+0.338, +0.368] beats | +0.353 [+0.337, +0.366] beats | +0.352 [+0.336, +0.365] beats | +0.349 [+0.335, +0.362] beats |
| A2 vs A without history | MAE | Hill of Towie | +0.021 [+0.006, +0.038] beats | +0.016 [+0.002, +0.035] beats | +0.011 [−0.000, +0.026] tie | +0.003 [−0.005, +0.014] tie |
| A2 vs A without history | MAE | Kelmarsh | +0.018 [+0.004, +0.038] beats | +0.013 [+0.001, +0.033] beats | +0.010 [−0.001, +0.029] tie | +0.003 [−0.009, +0.019] tie |
| A2 vs A without history | MAE | Penmanshiel | +0.004 [−0.000, +0.008] tie | −0.000 [−0.004, +0.004] tie | −0.001 [−0.005, +0.003] tie | −0.004 [−0.007, +0.000] tie |
| A2 vs A without history | MAE | farm average | +0.014 [+0.006, +0.023] beats | +0.010 [+0.002, +0.019] beats | +0.007 [−0.000, +0.015] tie | +0.001 [−0.004, +0.007] tie |
| A2 vs A without history | probabilistic score | Hill of Towie | +0.033 [+0.009, +0.061] beats | +0.027 [+0.005, +0.057] beats | +0.020 [+0.002, +0.044] beats | +0.010 [−0.003, +0.027] tie |
| A2 vs A without history | probabilistic score | Kelmarsh | +0.023 [+0.005, +0.051] beats | +0.017 [+0.001, +0.045] beats | +0.014 [+0.000, +0.041] beats | +0.007 [−0.006, +0.028] tie |
| A2 vs A without history | probabilistic score | Penmanshiel | +0.004 [+0.001, +0.007] beats | +0.001 [−0.002, +0.003] tie | −0.000 [−0.002, +0.002] tie | −0.002 [−0.004, −0.000] loses |
| A2 vs A without history | probabilistic score | farm average | +0.020 [+0.008, +0.035] beats | +0.015 [+0.003, +0.030] beats | +0.012 [+0.002, +0.024] beats | +0.005 [−0.003, +0.014] tie |
| A app-eligible (leave one farm out) vs weather → library curve | MAE | Hill of Towie | −0.014 [−0.045, +0.010] tie | −0.015 [−0.046, +0.009] tie | −0.015 [−0.047, +0.009] tie | −0.016 [−0.047, +0.008] tie |
| A app-eligible (leave one farm out) vs weather → library curve | MAE | Kelmarsh | +0.223 [+0.200, +0.246] beats | +0.224 [+0.202, +0.248] beats | +0.225 [+0.203, +0.249] beats | +0.228 [+0.206, +0.252] beats |
| A app-eligible (leave one farm out) vs weather → library curve | MAE | Penmanshiel | +0.206 [+0.175, +0.240] beats | +0.206 [+0.174, +0.241] beats | +0.206 [+0.174, +0.239] beats | +0.207 [+0.173, +0.240] beats |
| A app-eligible (leave one farm out) vs weather → library curve | MAE | farm average | +0.155 [+0.136, +0.174] beats | +0.155 [+0.137, +0.174] beats | +0.156 [+0.137, +0.174] beats | +0.157 [+0.138, +0.175] beats |
| A app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Hill of Towie | +0.207 [+0.180, +0.227] beats | +0.206 [+0.180, +0.227] beats | +0.206 [+0.180, +0.226] beats | +0.205 [+0.179, +0.225] beats |
| A app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Kelmarsh | +0.428 [+0.409, +0.447] beats | +0.429 [+0.410, +0.448] beats | +0.430 [+0.412, +0.448] beats | +0.432 [+0.415, +0.451] beats |
| A app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Penmanshiel | +0.384 [+0.358, +0.413] beats | +0.384 [+0.358, +0.412] beats | +0.384 [+0.359, +0.412] beats | +0.384 [+0.358, +0.412] beats |
| A app-eligible (leave one farm out) vs weather → library curve | probabilistic score | farm average | +0.353 [+0.336, +0.370] beats | +0.353 [+0.337, +0.370] beats | +0.353 [+0.338, +0.369] beats | +0.354 [+0.339, +0.370] beats |

### Calibration of A's quantiles

Share of the measured hours at or below A's quantile, by lead day, farm
average. For a well-calibrated forecast each share equals the quantile's
level. The first column cannot fall to its level: about one validation hour
in eight had zero measured power, and where A's lowest quantile is zero too
such an hour counts as at or below it. The last column is the mean width of
A's 5–95% band, % of rated power.

| Lead day | at or below 5% | at or below 25% | at or below 50% | at or below 75% | at or below 95% | 5–95% width |
|---|---|---|---|---|---|---|
| 1 | 12.6% | 31.0% | 52.8% | 75.5% | 94.0% | 43.2% |
| 2 | 12.6% | 31.1% | 52.7% | 75.4% | 94.0% | 43.0% |
| 3 | 12.7% | 31.2% | 52.9% | 75.4% | 94.0% | 42.9% |
| 4 | 12.7% | 31.2% | 52.9% | 75.4% | 94.0% | 43.0% |
| 5 | 12.7% | 31.1% | 52.8% | 75.4% | 94.0% | 43.1% |
| 6 | 12.7% | 31.1% | 52.8% | 75.4% | 93.9% | 43.2% |
| 7 | 12.6% | 31.1% | 53.0% | 75.5% | 94.0% | 43.4% |

Quantile crossing: A has one model per quantile level, and in most hours at
least one pair of its quantiles is out of order before sorting (table).
Sorting the values of an hour can only lower that hour's probabilistic score
(the sum of pinball losses over the levels is smallest when the quantiles are
in order); it can move the median, and so the MAE, either way. Clipping to
the range from zero to rated power changed 2.2% of the chosen
configuration's quantile values.

| Model | Training windows | Rows | Hours with crossing quantiles | Quantiles below 0 | Quantiles above rated |
|---|---|---|---|---|---|
| A1 | 65,036 | 4,000,000 | 93.1% | 1.6% | 0.6% |
| A2 | 65,036 | 4,000,000 | 85.3% | 1.7% | 0.5% |
| A3 | 65,036 | 4,000,000 | 90.4% | 1.7% | 0.7% |
| A without history | 65,036 | 4,000,000 | 84.5% | 1.7% | 0.5% |
| A app-eligible, trained without Hill of Towie | 30,527 | 4,000,000 | 96.0% | 1.9% | 0.0% |
| A app-eligible, trained without Kelmarsh | 55,446 | 4,000,000 | 74.5% | 0.6% | 0.2% |
| A app-eligible, trained without Penmanshiel | 44,099 | 4,000,000 | 79.3% | 2.8% | 0.2% |

### Hill of Towie by quarter

Validation windows at Hill of Towie by the quarter of their origin (number
of windows in brackets): MAE / mean error over hours 1–24, % of rated power.
The mean error is measured minus forecast: negative means the forecast was
too high.

| Method | Q1 (1582) | Q2 (1785) | Q3 (1526) | Q4 (1661) |
|---|---|---|---|---|
| A2 | 14.5 / −5.9 | 7.0 / −0.5 | 8.4 / −0.5 | 8.8 / +0.2 |
| A without history | 15.2 / −6.8 | 7.1 / −0.6 | 8.5 / −0.6 | 8.9 / +0.3 |
| persistence | 20.9 / +0.6 | 12.4 / +0.4 | 17.3 / +0.9 | 21.8 / +0.3 |
| weather → fitted curve | 16.5 / −6.4 | 8.8 / −2.0 | 10.2 / −1.3 | 11.7 / +1.4 |
<!-- check_doc_numbers: end -->

## The analysis is not a forecast

<!-- check_doc_numbers: start -->
Over the 2024 and 2025 forecast hours, the issued forecast's hub-height wind
differs from the analysis by 0.6–0.8 m/s on day 1 and 2.4–3.0 m/s on day 7
(mean absolute difference), where the correlation between the two falls to
0.43–0.52 ([data.md](data.md#weather-issued-forecast-against-the-analysis)).
The models were trained and validated on the analysis, so they have never
seen a forecast error and treat the lead time as uninformative: A's band
width and calibration are the same on every lead day above. In the test they
are likely to be too confident, most at long leads. The protocol answers
this before any test score: every result is reported raw and also
recalibrated, with a rolling correction fitted on the dense windows that
ended before each origin (the protocol's third amendment).
<!-- check_doc_numbers: end -->

## What is frozen and what comes next

<!-- check_doc_numbers: start -->
- **Design A is frozen** in
  [`outputs/study/frozen/A.json`](../outputs/study/frozen/A.json): the chosen
  configuration A2, the model files of A, A without history and the
  app-eligible variant with their MD5s, the training command and commit, and
  the MD5 of every training input. The prediction store accepts 2024 and 2025
  predictions of A only from those files. Its predictions for the test,
  confirmation and dense windows are stored and have not been scored.
- **Published WindFM** has been run on the 2024 test and 2025 confirmation
  windows (seed 0, 50 samples) and its forecasts stored as quantiles; on
  Kelmarsh and Penmanshiel they reproduce the stored forecasts. They have not
  been scored.
- **The dense grids** are built: one window a day per turbine at 00 UTC, each
  with the issued run of 12 UTC the day before
  ([study_protocol.md, Changes](study_protocol.md#changes)).
- **Next**: designs B and C, each frozen the same way; then one run scores
  every design and baseline on the 2024 and 2025 windows.
<!-- check_doc_numbers: end -->
