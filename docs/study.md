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

**Design B** is the published WindFM with one addition: a linear layer that
adds the weather of the next hour to each of WindFM's inputs from the last
hour before the origin on, the way WindFM adds the time of day. The layer
starts at zero, so before fine-tuning B is the published model. B reads the
240 h of measured SCADA before the origin as WindFM does and, for every
forecast hour, seven numbers from the weather of that hour: the weather
through the fitted curve (in the window's own power scale and as a share of
rated power), the hub-height wind speed (in the window's wind-speed scale),
the sine and cosine of the direction, the shear exponent and the air density.
Fine-tuning trains every weight except the tokenizer's to predict the tokens
of the 168 forecast hours. Each hour is two tokens, a coarse one and a fine
one given the coarse; as in the WindFM paper, the fine token is trained
given a coarse token drawn from the model, and through the computation the
sampler uses (the published training code computes it differently; see
`src/study/windfm_b.py`). B draws 50 paths of the next 168 hours, hour by
hour; their 19 quantiles, clipped to [0, rated power], are its forecast.
Three more runs use B's chosen configuration:

- **published WindFM** is the untouched model (forecast input at zero,
  quantiles not clipped, as published) on the validation windows: the
  reference for what fine-tuning with the weather added.
- **B with shuffled forecast** gets, for every window, the weather of another
  window of the same farm, with its own measured history: if B ignored the
  weather, its score would hardly move.
- **B app-eligible** is B without SCADA, like A's app-eligible variant: its
  240 h of history are the weather of those hours, with the power the app
  derives from it (the wind through the library curve), and the library
  curve replaces the fitted one. Leave one farm out, as for A.

**A finding about the published WindFM code.** Building B showed that the
published code computes the fine token one way when it samples and another
way when it trains. When it samples (`decode_s2`), the layer that conditions
the fine token on the coarse one attends over every position so far through
a cross-attention whose rotary position embedding is built for a single
query, so nothing is rotated. In the published training path
(`WindFM.forward` in training mode) the same layer rotates queries and keys
by position and masks causally. Unless the published weights were trained
with other code, their fine-token head is sampled with a computation it was
not trained with. B is fine-tuned through the computation its sampler uses
(`src/study/windfm_b.py`); published WindFM is run as published. What the
mismatch costs the published model was not measured.

**Design C** is a small transformer trained from scratch: the control that
shows whether what B gains comes from WindFM's pretraining or from using a
transformer at all. An encoder reads the 240 h of measured SCADA before the
origin in patches of six hours (power, wind speed, direction, density,
temperature, pressure and the hour of day). Each of the 168 forecast hours
is one query carrying the weather of that hour (A's weather inputs: the
weather through the fitted curve, hub-height wind, direction, shear and
density, plus the hour of day and the time of year); the queries attend to
each other and to the encoded history. Like B, C does not know which
turbine it is. It forecasts a correction to the weather through the fitted
curve: 19 quantiles of measured power minus the curve, added to the curve,
sorted where they cross and clipped to [0, rated power]. It is trained with
the pinball loss for a fixed number of epochs from a random start, in three
sizes. Three more runs use C's chosen configuration:

- **C with shuffled history** gets, for every window, the measured history
  of another window of the same farm, with its own weather: what the trained
  model loses when its history is wrong. There is no C trained without
  history, so this is not the same question as A without history.
- **C with shuffled forecast** gets the weather of another window of the
  same farm (and with it the curve it corrects), with its own history.
- **C app-eligible** is C without SCADA, built like B's: its history is the
  weather of the 240 h before the origin with the library curve's power, and
  it corrects the library curve instead of the fitted one. Leave one farm
  out.

## Validation results (2023)

**Read these as optimistic.** The models and the two curves were given the
analysed weather of every forecast hour, which no forecaster has in advance.
The validation year was used only to choose among each design's three
configurations.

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
- **B against the fitted curve and A.** B's day-ahead MAE was 11.0% of rated power
  (farm average), against 10.8% for the weather through the fitted curve and
  8.8% for A: a tie with the curve (−0.023, −0.059 to +0.013) and a loss
  to A (−0.259, −0.319 to −0.189). At Kelmarsh it lost to the curve
  (−0.088). Its probabilistic score, 8.4%, beat the curve's
  10.8% but not A's 6.6%. Even with the analysed weather, B does not beat
  the fitted curve on the primary metric.
- **B's error grows with lead time**, from 11.0% at 24 h to 12.0% at
  168 h, although with the analysed weather day 7 is as well known as day 1
  and the errors of A and the curve stay flat. At 168 h B loses to the curve
  (−0.115, −0.162 to −0.070). B draws each hour from the hours it has drawn
  before, so its errors may build up along the path; this was not tested.
- **Fine-tuning with the weather is what made B.** The untouched published WindFM had a
  day-ahead MAE of 18.0% on these windows; B beats it by
  +0.387 (+0.357 to +0.416).
- **B uses the forecast.** Given the weather of another window of its farm,
  B's day-ahead MAE rose to 25.5%, worse than
  climatology's 23.9%: B follows the weather it is given rather than the
  measured history.
- **B's bands are too narrow, more so with lead.** On day 1, 89.5% of the measured
  hours lay at or below B's 95% quantile and 71.4% at or below its 75%
  quantile; on day 7, 86.5% and 65.6%. Its 5–95% band widened from 31.9% to
  34.5% of rated power, not enough to keep up with its error. The lower
  quantiles cannot be judged this way, for the reason given for A.
- **Curtailment at Hill of Towie.** In the first quarter of 2023 B's day-ahead MAE there
  was 15.6%, above A's 14.5%, but its median was on average
  0.3 points too low, where A's and the curve's were too high (table below).
  In the third and fourth quarters its median was 2.2 and
  1.4 points too low.
- **The app-eligible variant**, leave one farm out, had a
  day-ahead MAE of 15.8% against 14.9% for the weather through the library
  curve: it loses (−0.055, −0.085 to −0.030), at Hill of Towie and Kelmarsh,
  and ties at Penmanshiel. Its probabilistic score,
  13.5%, beats the library curve's 14.9%. It loses to A's app-eligible
  variant (−0.250, −0.295 to −0.209).
- **C against the fitted curve and A.** C's day-ahead MAE was 9.1% of rated
  power (farm average), against 10.8% for the weather through the fitted
  curve and 8.8% for A: it beats the curve (+0.157, +0.137 to +0.178) and
  loses to A (−0.038, −0.057 to −0.018). By farm it loses to A at Penmanshiel
  (−0.065) and ties at Hill of Towie (−0.029) and Kelmarsh (−0.016). Its
  probabilistic score, 6.9%, beats the curve's 10.8% and loses to A's 6.6%
  (−0.036, −0.051 to −0.020).
- **C beats B.** B's day-ahead MAE skill against C is −0.213 (−0.265 to
  −0.161), and B loses to C at every horizon, on MAE and on the
  probabilistic score. On these windows the pretrained WindFM, fine-tuned,
  did worse than a transformer of 52,275 parameters trained from scratch on
  much the same information.
- **C's error does not grow with lead time**: 9.1% at 24 h and 9.2% at
  168 h, flat like A's.
- **C follows the forecast, and its history helps a little.** Given the
  weather of another window, C's day-ahead MAE rose to 30.3%; given the
  history of another window, to 9.4%, a skill of +0.032 (+0.019 to +0.047)
  for C with its own history.
- **The largest C overfits.** C3's loss on the validation windows was lowest
  after its first epoch and rose over the next nine while its training loss
  kept falling (table below). C1's and C2's validation losses moved little
  after the first epochs. Every configuration was trained for its fixed 10
  epochs; 2023 chose only among the three.
- **C's bands are close to their levels at the top, narrower than A's, and
  do not widen with lead.** On day 1, 93.8% of the measured hours lay at or
  below C's 95% quantile and 72.9% at or below its 75% quantile. Its 5–95%
  band was 32.5% of rated power wide on day 1 and 32.7% on day 7, against
  A's 43.2%.
- **Curtailment at Hill of Towie.** In the first quarter of 2023 C's
  day-ahead MAE there was 14.7%, close to A's 14.5%, and its median was on
  average 3.4 points too high, against A's 5.9. Given the history of another
  window it was 5.0 points too high: C's own history corrects part of the
  curtailment's bias.
- **The app-eligible variant**, leave one farm out, had a day-ahead MAE of
  15.3% against 14.9% for the weather through the library curve: a tie
  (−0.024, −0.055 to +0.006). It beats the library curve at Kelmarsh
  (+0.080) and Penmanshiel (+0.031) and loses at Hill of Towie (−0.246),
  whose library curve is a fit to that farm's SCADA. Its probabilistic
  score, 12.1%, beats the library curve's 14.9%. It loses to A's
  app-eligible variant (−0.212, −0.257 to −0.169) and ties with B's (B's
  against C's: −0.031, −0.066 to +0.004).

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

### Design B's configurations

Listed in `scripts/study_design_b.py` before any was validated; the other
settings are in the script. Each starts from the published weights and is
fine-tuned on all the training windows.
B2 was chosen: its farm-averaged day-ahead MAE was
11.02%, against 11.41% for B3 and 12.53% for B1. The training loss is the
mean cross-entropy of the coarse and fine tokens on the training windows;
the lowest, B3's, did not give the lowest validation error.

| Configuration | Peak learning rate | Epochs | Steps | Training time | Training loss, last 200 steps | MAE 24 h |
|---|---|---|---|---|---|---|
| B1 | 0.0001 | 1 | 1,017 | 6 min | 3.43 | 12.53% |
| B2 | 0.0001 | 4 | 4,068 | 26 min | 3.17 | 11.02% |
| B3 | 0.0003 | 4 | 4,068 | 28 min | 2.84 | 11.41% |

### Design C's configurations

Listed in `scripts/study_design_c.py` before any was validated; the other
settings are in the script. Each was trained from a random start for 10
epochs on all the training windows, on the CPU. C1 was chosen: its
farm-averaged day-ahead MAE was 9.082%, against 9.084% for C2 and 9.206%
for C3. C1 and C2 are as good as equal there; the rule picks the lower value.

| Configuration | Width | Heads | Encoder layers | Decoder layers | Feed-forward width | Parameters | Steps | Training time | MAE 24 h |
|---|---|---|---|---|---|---|---|---|---|
| C1 | 32 | 4 | 2 | 2 | 64 | 52,275 | 10,170 | 15 min | 9.08% |
| C2 | 64 | 4 | 2 | 2 | 128 | 186,451 | 10,170 | 18 min | 9.08% |
| C3 | 128 | 8 | 3 | 3 | 256 | 1,031,827 | 10,170 | 62 min | 9.21% |

C's loss after each epoch: the mean pinball loss over the 19 levels, % of
rated power, on the validation windows and on as many training windows drawn
with seed 0. It is the loss C is trained with, before the quantiles are
sorted and clipped.

| Configuration | Windows | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | training | 3.45 | 3.34 | 3.28 | 3.21 | 3.17 | 3.15 | 3.12 | 3.11 | 3.10 | 3.10 |
| C1 | validation | 3.76 | 3.78 | 3.75 | 3.70 | 3.67 | 3.65 | 3.69 | 3.68 | 3.68 | 3.68 |
| C2 | training | 3.39 | 3.20 | 3.12 | 3.00 | 2.95 | 2.89 | 2.85 | 2.82 | 2.81 | 2.80 |
| C2 | validation | 3.71 | 3.66 | 3.75 | 3.69 | 3.70 | 3.69 | 3.72 | 3.70 | 3.72 | 3.72 |
| C3 | training | 3.29 | 3.04 | 2.83 | 2.64 | 2.55 | 2.41 | 2.34 | 2.28 | 2.26 | 2.25 |
| C3 | validation | 3.69 | 3.73 | 3.78 | 3.79 | 3.85 | 3.87 | 3.87 | 3.86 | 3.87 | 3.87 |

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
| published WindFM | 18.0% | 21.7% | 13.3% | 16.0% |
| B1 | 12.5% | 13.7% | 9.4% | 10.3% |
| B2 | 11.0% | 12.0% | 8.4% | 9.2% |
| B3 | 11.4% | 12.3% | 8.9% | 9.6% |
| B with shuffled forecast | 25.5% | 27.1% | 21.3% | 22.9% |
| B app-eligible (leave one farm out) | 15.8% | 15.8% | 13.5% | 13.3% |
| C1 | 9.1% | 9.2% | 6.9% | 6.9% |
| C2 | 9.1% | 9.1% | 7.0% | 7.0% |
| C3 | 9.2% | 9.3% | 7.2% | 7.2% |
| C with shuffled history | 9.4% | 9.4% | 7.1% | 7.2% |
| C with shuffled forecast | 30.3% | 30.0% | 26.3% | 25.9% |
| C app-eligible (leave one farm out) | 15.3% | 15.4% | 12.1% | 12.3% |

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
| published WindFM | Hill of Towie | 16.4 / 12.3 | 17.9 / 13.4 | 18.4 / 13.8 | 19.1 / 14.4 |
| published WindFM | Kelmarsh | 17.2 / 12.7 | 19.4 / 14.3 | 20.2 / 14.9 | 21.8 / 16.0 |
| published WindFM | Penmanshiel | 20.4 / 14.8 | 22.7 / 16.5 | 23.4 / 17.0 | 24.2 / 17.5 |
| published WindFM | farm average | 18.0 / 13.3 | 20.0 / 14.7 | 20.7 / 15.3 | 21.7 / 16.0 |
| B1 | Hill of Towie | 12.6 / 9.5 | 13.3 / 10.0 | 13.6 / 10.2 | 14.2 / 10.7 |
| B1 | Kelmarsh | 11.4 / 8.5 | 11.7 / 8.7 | 11.8 / 8.8 | 12.2 / 9.1 |
| B1 | Penmanshiel | 13.6 / 10.2 | 14.2 / 10.6 | 14.4 / 10.8 | 14.8 / 11.1 |
| B1 | farm average | 12.5 / 9.4 | 13.0 / 9.8 | 13.3 / 9.9 | 13.7 / 10.3 |
| B2 | Hill of Towie | 11.5 / 8.9 | 12.1 / 9.3 | 12.4 / 9.5 | 12.9 / 9.8 |
| B2 | Kelmarsh | 9.9 / 7.5 | 9.9 / 7.5 | 10.0 / 7.6 | 10.3 / 7.9 |
| B2 | Penmanshiel | 11.6 / 8.9 | 12.1 / 9.2 | 12.4 / 9.4 | 12.8 / 9.8 |
| B2 | farm average | 11.0 / 8.4 | 11.4 / 8.7 | 11.6 / 8.8 | 12.0 / 9.2 |
| B3 | Hill of Towie | 12.0 / 9.5 | 12.6 / 9.9 | 12.8 / 10.1 | 13.1 / 10.3 |
| B3 | Kelmarsh | 10.2 / 7.9 | 10.4 / 8.0 | 10.6 / 8.1 | 10.8 / 8.4 |
| B3 | Penmanshiel | 12.0 / 9.4 | 12.4 / 9.7 | 12.5 / 9.9 | 12.9 / 10.2 |
| B3 | farm average | 11.4 / 8.9 | 11.8 / 9.2 | 11.9 / 9.4 | 12.3 / 9.6 |
| B with shuffled forecast | Hill of Towie | 23.0 / 19.2 | 23.9 / 20.0 | 24.2 / 20.3 | 24.7 / 20.8 |
| B with shuffled forecast | Kelmarsh | 24.9 / 20.7 | 25.5 / 21.4 | 25.7 / 21.5 | 26.0 / 21.8 |
| B with shuffled forecast | Penmanshiel | 28.5 / 24.1 | 29.9 / 25.4 | 30.3 / 25.7 | 30.6 / 26.1 |
| B with shuffled forecast | farm average | 25.5 / 21.3 | 26.5 / 22.2 | 26.7 / 22.5 | 27.1 / 22.9 |
| B app-eligible (leave one farm out) | Hill of Towie | 12.9 / 11.0 | 13.1 / 11.0 | 13.1 / 11.0 | 13.2 / 10.9 |
| B app-eligible (leave one farm out) | Kelmarsh | 15.9 / 12.7 | 15.4 / 12.2 | 15.2 / 12.0 | 15.2 / 11.9 |
| B app-eligible (leave one farm out) | Penmanshiel | 18.5 / 16.7 | 18.6 / 16.8 | 18.7 / 16.8 | 19.0 / 17.0 |
| B app-eligible (leave one farm out) | farm average | 15.8 / 13.5 | 15.7 / 13.3 | 15.7 / 13.3 | 15.8 / 13.3 |
| C1 | Hill of Towie | 9.9 / 7.6 | 9.9 / 7.7 | 9.9 / 7.7 | 10.0 / 7.7 |
| C1 | Kelmarsh | 7.8 / 5.9 | 7.8 / 5.9 | 7.8 / 5.9 | 7.9 / 5.9 |
| C1 | Penmanshiel | 9.6 / 7.2 | 9.6 / 7.2 | 9.5 / 7.2 | 9.6 / 7.2 |
| C1 | farm average | 9.1 / 6.9 | 9.1 / 6.9 | 9.1 / 6.9 | 9.2 / 6.9 |
| C2 | Hill of Towie | 9.9 / 7.8 | 9.9 / 7.8 | 9.9 / 7.8 | 10.0 / 7.9 |
| C2 | Kelmarsh | 7.6 / 5.7 | 7.6 / 5.7 | 7.6 / 5.7 | 7.7 / 5.8 |
| C2 | Penmanshiel | 9.7 / 7.4 | 9.7 / 7.3 | 9.7 / 7.3 | 9.6 / 7.3 |
| C2 | farm average | 9.1 / 7.0 | 9.1 / 6.9 | 9.1 / 6.9 | 9.1 / 7.0 |
| C3 | Hill of Towie | 10.2 / 8.2 | 10.2 / 8.2 | 10.2 / 8.2 | 10.2 / 8.2 |
| C3 | Kelmarsh | 7.6 / 5.8 | 7.6 / 5.7 | 7.6 / 5.8 | 7.7 / 5.8 |
| C3 | Penmanshiel | 9.8 / 7.6 | 9.8 / 7.6 | 9.9 / 7.7 | 9.9 / 7.7 |
| C3 | farm average | 9.2 / 7.2 | 9.2 / 7.2 | 9.2 / 7.2 | 9.3 / 7.2 |
| C with shuffled history | Hill of Towie | 10.4 / 8.1 | 10.4 / 8.1 | 10.4 / 8.1 | 10.4 / 8.1 |
| C with shuffled history | Kelmarsh | 8.1 / 6.1 | 8.1 / 6.1 | 8.1 / 6.1 | 8.1 / 6.1 |
| C with shuffled history | Penmanshiel | 9.6 / 7.2 | 9.6 / 7.2 | 9.6 / 7.2 | 9.7 / 7.3 |
| C with shuffled history | farm average | 9.4 / 7.1 | 9.4 / 7.1 | 9.4 / 7.1 | 9.4 / 7.2 |
| C with shuffled forecast | Hill of Towie | 28.3 / 24.3 | 28.2 / 24.3 | 28.2 / 24.3 | 28.3 / 24.4 |
| C with shuffled forecast | Kelmarsh | 28.8 / 24.8 | 28.3 / 24.4 | 28.2 / 24.2 | 28.0 / 24.0 |
| C with shuffled forecast | Penmanshiel | 33.9 / 29.6 | 34.0 / 29.7 | 33.9 / 29.6 | 33.7 / 29.4 |
| C with shuffled forecast | farm average | 30.3 / 26.3 | 30.2 / 26.1 | 30.1 / 26.0 | 30.0 / 25.9 |
| C app-eligible (leave one farm out) | Hill of Towie | 14.3 / 11.4 | 14.3 / 11.4 | 14.3 / 11.5 | 14.5 / 11.6 |
| C app-eligible (leave one farm out) | Kelmarsh | 13.5 / 10.3 | 13.5 / 10.3 | 13.6 / 10.4 | 13.7 / 10.5 |
| C app-eligible (leave one farm out) | Penmanshiel | 18.0 / 14.6 | 18.0 / 14.6 | 18.0 / 14.6 | 18.0 / 14.7 |
| C app-eligible (leave one farm out) | farm average | 15.3 / 12.1 | 15.3 / 12.1 | 15.3 / 12.1 | 15.4 / 12.3 |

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
| B2 vs weather → fitted curve | MAE | Hill of Towie | +0.015 [−0.057, +0.086] tie | −0.030 [−0.117, +0.058] tie | −0.055 [−0.148, +0.038] tie | −0.098 [−0.194, −0.009] loses |
| B2 vs weather → fitted curve | MAE | Kelmarsh | −0.088 [−0.141, −0.029] loses | −0.093 [−0.148, −0.029] loses | −0.101 [−0.160, −0.034] loses | −0.135 [−0.212, −0.058] loses |
| B2 vs weather → fitted curve | MAE | Penmanshiel | −0.009 [−0.052, +0.030] tie | −0.052 [−0.098, −0.011] loses | −0.075 [−0.125, −0.030] loses | −0.116 [−0.182, −0.054] loses |
| B2 vs weather → fitted curve | MAE | farm average | −0.023 [−0.059, +0.013] tie | −0.056 [−0.095, −0.015] loses | −0.075 [−0.117, −0.032] loses | −0.115 [−0.162, −0.070] loses |
| B2 vs weather → fitted curve | probabilistic score | Hill of Towie | +0.242 [+0.189, +0.297] beats | +0.209 [+0.143, +0.277] beats | +0.191 [+0.119, +0.263] beats | +0.161 [+0.087, +0.229] beats |
| B2 vs weather → fitted curve | probabilistic score | Kelmarsh | +0.174 [+0.132, +0.220] beats | +0.170 [+0.126, +0.219] beats | +0.164 [+0.115, +0.217] beats | +0.136 [+0.074, +0.198] beats |
| B2 vs weather → fitted curve | probabilistic score | Penmanshiel | +0.228 [+0.192, +0.262] beats | +0.197 [+0.159, +0.232] beats | +0.181 [+0.139, +0.221] beats | +0.149 [+0.095, +0.201] beats |
| B2 vs weather → fitted curve | probabilistic score | farm average | +0.218 [+0.190, +0.246] beats | +0.194 [+0.163, +0.226] beats | +0.180 [+0.146, +0.214] beats | +0.150 [+0.112, +0.186] beats |
| B2 vs published WindFM | MAE | Hill of Towie | +0.294 [+0.221, +0.360] beats | +0.326 [+0.249, +0.398] beats | +0.329 [+0.248, +0.402] beats | +0.326 [+0.240, +0.401] beats |
| B2 vs published WindFM | MAE | Kelmarsh | +0.424 [+0.382, +0.462] beats | +0.488 [+0.444, +0.526] beats | +0.507 [+0.462, +0.547] beats | +0.527 [+0.474, +0.573] beats |
| B2 vs published WindFM | MAE | Penmanshiel | +0.431 [+0.392, +0.467] beats | +0.466 [+0.417, +0.512] beats | +0.472 [+0.420, +0.518] beats | +0.470 [+0.415, +0.518] beats |
| B2 vs published WindFM | MAE | farm average | +0.387 [+0.357, +0.416] beats | +0.432 [+0.398, +0.462] beats | +0.441 [+0.407, +0.472] beats | +0.447 [+0.410, +0.480] beats |
| B2 vs published WindFM | probabilistic score | Hill of Towie | +0.277 [+0.200, +0.346] beats | +0.310 [+0.229, +0.385] beats | +0.316 [+0.231, +0.394] beats | +0.316 [+0.223, +0.395] beats |
| B2 vs published WindFM | probabilistic score | Kelmarsh | +0.407 [+0.366, +0.443] beats | +0.472 [+0.430, +0.508] beats | +0.491 [+0.449, +0.528] beats | +0.510 [+0.461, +0.554] beats |
| B2 vs published WindFM | probabilistic score | Penmanshiel | +0.401 [+0.361, +0.439] beats | +0.439 [+0.386, +0.486] beats | +0.446 [+0.390, +0.495] beats | +0.439 [+0.378, +0.492] beats |
| B2 vs published WindFM | probabilistic score | farm average | +0.365 [+0.334, +0.394] beats | +0.410 [+0.376, +0.442] beats | +0.421 [+0.386, +0.454] beats | +0.426 [+0.387, +0.462] beats |
| B2 vs A2 | MAE | Hill of Towie | −0.203 [−0.352, −0.055] loses | −0.253 [−0.414, −0.089] loses | −0.278 [−0.448, −0.108] loses | −0.319 [−0.497, −0.160] loses |
| B2 vs A2 | MAE | Kelmarsh | −0.287 [−0.354, −0.226] loses | −0.286 [−0.357, −0.223] loses | −0.290 [−0.367, −0.220] loses | −0.317 [−0.406, −0.233] loses |
| B2 vs A2 | MAE | Penmanshiel | −0.294 [−0.347, −0.242] loses | −0.346 [−0.408, −0.287] loses | −0.373 [−0.443, −0.306] loses | −0.424 [−0.526, −0.336] loses |
| B2 vs A2 | MAE | farm average | −0.259 [−0.319, −0.189] loses | −0.294 [−0.361, −0.220] loses | −0.314 [−0.385, −0.237] loses | −0.354 [−0.430, −0.279] loses |
| B2 vs A2 | probabilistic score | Hill of Towie | −0.232 [−0.360, −0.097] loses | −0.279 [−0.428, −0.130] loses | −0.300 [−0.459, −0.140] loses | −0.334 [−0.501, −0.189] loses |
| B2 vs A2 | probabilistic score | Kelmarsh | −0.281 [−0.350, −0.217] loses | −0.280 [−0.353, −0.216] loses | −0.285 [−0.365, −0.214] loses | −0.315 [−0.409, −0.227] loses |
| B2 vs A2 | probabilistic score | Penmanshiel | −0.293 [−0.347, −0.239] loses | −0.342 [−0.404, −0.282] loses | −0.368 [−0.439, −0.303] loses | −0.420 [−0.525, −0.329] loses |
| B2 vs A2 | probabilistic score | farm average | −0.267 [−0.324, −0.205] loses | −0.301 [−0.363, −0.234] loses | −0.319 [−0.386, −0.249] loses | −0.358 [−0.432, −0.286] loses |
| B2 vs B with shuffled forecast | MAE | Hill of Towie | +0.499 [+0.420, +0.558] beats | +0.495 [+0.426, +0.553] beats | +0.490 [+0.422, +0.547] beats | +0.479 [+0.412, +0.536] beats |
| B2 vs B with shuffled forecast | MAE | Kelmarsh | +0.602 [+0.578, +0.630] beats | +0.612 [+0.587, +0.638] beats | +0.612 [+0.585, +0.638] beats | +0.604 [+0.570, +0.632] beats |
| B2 vs B with shuffled forecast | MAE | Penmanshiel | +0.592 [+0.560, +0.625] beats | +0.595 [+0.562, +0.628] beats | +0.592 [+0.556, +0.625] beats | +0.580 [+0.543, +0.615] beats |
| B2 vs B with shuffled forecast | MAE | farm average | +0.567 [+0.540, +0.590] beats | +0.571 [+0.546, +0.593] beats | +0.567 [+0.543, +0.591] beats | +0.557 [+0.531, +0.581] beats |
| B2 vs B with shuffled forecast | probabilistic score | Hill of Towie | +0.537 [+0.462, +0.592] beats | +0.536 [+0.469, +0.588] beats | +0.533 [+0.468, +0.586] beats | +0.526 [+0.464, +0.579] beats |
| B2 vs B with shuffled forecast | probabilistic score | Kelmarsh | +0.637 [+0.613, +0.663] beats | +0.647 [+0.624, +0.672] beats | +0.648 [+0.623, +0.672] beats | +0.640 [+0.607, +0.668] beats |
| B2 vs B with shuffled forecast | probabilistic score | Penmanshiel | +0.631 [+0.600, +0.661] beats | +0.636 [+0.605, +0.666] beats | +0.634 [+0.601, +0.664] beats | +0.624 [+0.591, +0.656] beats |
| B2 vs B with shuffled forecast | probabilistic score | farm average | +0.605 [+0.580, +0.626] beats | +0.610 [+0.587, +0.631] beats | +0.608 [+0.585, +0.630] beats | +0.599 [+0.575, +0.621] beats |
| B app-eligible (leave one farm out) vs weather → library curve | MAE | Hill of Towie | −0.127 [−0.207, −0.067] loses | −0.139 [−0.232, −0.070] loses | −0.145 [−0.241, −0.072] loses | −0.147 [−0.226, −0.081] loses |
| B app-eligible (leave one farm out) vs weather → library curve | MAE | Kelmarsh | −0.076 [−0.141, −0.016] loses | −0.044 [−0.109, +0.018] tie | −0.028 [−0.091, +0.036] tie | −0.020 [−0.093, +0.049] tie |
| B app-eligible (leave one farm out) vs weather → library curve | MAE | Penmanshiel | +0.005 [−0.016, +0.026] tie | −0.004 [−0.029, +0.020] tie | −0.009 [−0.038, +0.017] tie | −0.023 [−0.062, +0.012] tie |
| B app-eligible (leave one farm out) vs weather → library curve | MAE | farm average | −0.055 [−0.085, −0.030] loses | −0.052 [−0.084, −0.023] loses | −0.050 [−0.083, −0.020] loses | −0.054 [−0.088, −0.022] loses |
| B app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Hill of Towie | +0.045 [−0.011, +0.087] tie | +0.043 [−0.023, +0.093] tie | +0.042 [−0.030, +0.096] tie | +0.048 [−0.010, +0.097] tie |
| B app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Kelmarsh | +0.136 [+0.082, +0.186] beats | +0.171 [+0.117, +0.224] beats | +0.188 [+0.136, +0.242] beats | +0.200 [+0.139, +0.257] beats |
| B app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Penmanshiel | +0.103 [+0.074, +0.130] beats | +0.098 [+0.067, +0.126] beats | +0.094 [+0.060, +0.126] beats | +0.084 [+0.042, +0.123] beats |
| B app-eligible (leave one farm out) vs weather → library curve | probabilistic score | farm average | +0.099 [+0.075, +0.122] beats | +0.108 [+0.082, +0.133] beats | +0.112 [+0.085, +0.139] beats | +0.113 [+0.084, +0.141] beats |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | Hill of Towie | −0.112 [−0.192, −0.050] loses | −0.123 [−0.208, −0.054] loses | −0.128 [−0.217, −0.057] loses | −0.128 [−0.205, −0.065] loses |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | Kelmarsh | −0.385 [−0.476, −0.310] loses | −0.345 [−0.432, −0.266] loses | −0.327 [−0.411, −0.247] loses | −0.321 [−0.417, −0.234] loses |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | Penmanshiel | −0.253 [−0.325, −0.200] loses | −0.265 [−0.338, −0.208] loses | −0.271 [−0.343, −0.213] loses | −0.289 [−0.364, −0.234] loses |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | farm average | −0.250 [−0.295, −0.209] loses | −0.245 [−0.292, −0.204] loses | −0.244 [−0.291, −0.201] loses | −0.250 [−0.296, −0.206] loses |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | Hill of Towie | −0.204 [−0.284, −0.138] loses | −0.205 [−0.295, −0.135] loses | −0.206 [−0.298, −0.132] loses | −0.197 [−0.276, −0.133] loses |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | Kelmarsh | −0.510 [−0.613, −0.421] loses | −0.452 [−0.549, −0.364] loses | −0.424 [−0.517, −0.336] loses | −0.408 [−0.510, −0.311] loses |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | Penmanshiel | −0.457 [−0.547, −0.384] loses | −0.465 [−0.561, −0.386] loses | −0.470 [−0.568, −0.392] loses | −0.487 [−0.597, −0.407] loses |
| B app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | farm average | −0.393 [−0.447, −0.346] loses | −0.379 [−0.435, −0.331] loses | −0.374 [−0.430, −0.325] loses | −0.373 [−0.427, −0.323] loses |
| C1 vs weather → fitted curve | MAE | Hill of Towie | +0.157 [+0.131, +0.188] beats | +0.154 [+0.127, +0.185] beats | +0.151 [+0.123, +0.184] beats | +0.147 [+0.118, +0.180] beats |
| C1 vs weather → fitted curve | MAE | Kelmarsh | +0.141 [+0.119, +0.167] beats | +0.139 [+0.118, +0.164] beats | +0.136 [+0.116, +0.161] beats | +0.131 [+0.111, +0.156] beats |
| C1 vs weather → fitted curve | MAE | Penmanshiel | +0.170 [+0.124, +0.213] beats | +0.170 [+0.127, +0.211] beats | +0.171 [+0.128, +0.210] beats | +0.170 [+0.122, +0.214] beats |
| C1 vs weather → fitted curve | MAE | farm average | +0.157 [+0.137, +0.178] beats | +0.155 [+0.136, +0.176] beats | +0.154 [+0.134, +0.175] beats | +0.151 [+0.129, +0.172] beats |
| C1 vs weather → fitted curve | probabilistic score | Hill of Towie | +0.350 [+0.318, +0.382] beats | +0.346 [+0.315, +0.379] beats | +0.344 [+0.312, +0.379] beats | +0.340 [+0.308, +0.375] beats |
| C1 vs weather → fitted curve | probabilistic score | Kelmarsh | +0.355 [+0.339, +0.376] beats | +0.354 [+0.338, +0.373] beats | +0.352 [+0.337, +0.371] beats | +0.348 [+0.333, +0.366] beats |
| C1 vs weather → fitted curve | probabilistic score | Penmanshiel | +0.376 [+0.342, +0.409] beats | +0.377 [+0.344, +0.409] beats | +0.377 [+0.345, +0.408] beats | +0.376 [+0.340, +0.409] beats |
| C1 vs weather → fitted curve | probabilistic score | farm average | +0.361 [+0.342, +0.379] beats | +0.359 [+0.341, +0.378] beats | +0.358 [+0.340, +0.377] beats | +0.355 [+0.337, +0.373] beats |
| C1 vs A2 | MAE | Hill of Towie | −0.029 [−0.068, +0.008] tie | −0.029 [−0.064, +0.004] tie | −0.028 [−0.065, +0.007] tie | −0.025 [−0.061, +0.008] tie |
| C1 vs A2 | MAE | Kelmarsh | −0.016 [−0.041, +0.005] tie | −0.013 [−0.038, +0.009] tie | −0.012 [−0.036, +0.010] tie | −0.008 [−0.028, +0.014] tie |
| C1 vs A2 | MAE | Penmanshiel | −0.065 [−0.098, −0.031] loses | −0.061 [−0.093, −0.027] loses | −0.059 [−0.091, −0.027] loses | −0.060 [−0.091, −0.028] loses |
| C1 vs A2 | MAE | farm average | −0.038 [−0.057, −0.018] loses | −0.035 [−0.053, −0.017] loses | −0.034 [−0.052, −0.015] loses | −0.032 [−0.050, −0.014] loses |
| C1 vs A2 | probabilistic score | Hill of Towie | −0.058 [−0.078, −0.037] loses | −0.057 [−0.077, −0.036] loses | −0.054 [−0.075, −0.033] loses | −0.050 [−0.073, −0.029] loses |
| C1 vs A2 | probabilistic score | Kelmarsh | +0.001 [−0.025, +0.024] tie | +0.004 [−0.023, +0.028] tie | +0.005 [−0.023, +0.029] tie | +0.008 [−0.017, +0.031] tie |
| C1 vs A2 | probabilistic score | Penmanshiel | −0.045 [−0.077, −0.013] loses | −0.041 [−0.073, −0.010] loses | −0.040 [−0.071, −0.009] loses | −0.040 [−0.071, −0.008] loses |
| C1 vs A2 | probabilistic score | farm average | −0.036 [−0.051, −0.020] loses | −0.034 [−0.049, −0.018] loses | −0.032 [−0.047, −0.016] loses | −0.030 [−0.045, −0.014] loses |
| C1 vs C with shuffled history | MAE | Hill of Towie | +0.049 [+0.019, +0.080] beats | +0.048 [+0.018, +0.076] beats | +0.046 [+0.017, +0.074] beats | +0.041 [+0.015, +0.068] beats |
| C1 vs C with shuffled history | MAE | Kelmarsh | +0.037 [+0.024, +0.053] beats | +0.032 [+0.020, +0.047] beats | +0.030 [+0.020, +0.043] beats | +0.025 [+0.016, +0.034] beats |
| C1 vs C with shuffled history | MAE | Penmanshiel | +0.009 [+0.002, +0.015] beats | +0.009 [+0.004, +0.014] beats | +0.011 [+0.005, +0.016] beats | +0.013 [+0.004, +0.021] beats |
| C1 vs C with shuffled history | MAE | farm average | +0.032 [+0.019, +0.047] beats | +0.030 [+0.018, +0.044] beats | +0.029 [+0.018, +0.042] beats | +0.027 [+0.016, +0.037] beats |
| C1 vs C with shuffled history | probabilistic score | Hill of Towie | +0.057 [+0.019, +0.098] beats | +0.055 [+0.019, +0.093] beats | +0.052 [+0.016, +0.088] beats | +0.045 [+0.014, +0.079] beats |
| C1 vs C with shuffled history | probabilistic score | Kelmarsh | +0.038 [+0.023, +0.058] beats | +0.034 [+0.020, +0.053] beats | +0.032 [+0.020, +0.048] beats | +0.027 [+0.016, +0.038] beats |
| C1 vs C with shuffled history | probabilistic score | Penmanshiel | +0.009 [+0.002, +0.016] beats | +0.010 [+0.004, +0.016] beats | +0.011 [+0.005, +0.017] beats | +0.013 [+0.004, +0.021] beats |
| C1 vs C with shuffled history | probabilistic score | farm average | +0.035 [+0.019, +0.056] beats | +0.034 [+0.019, +0.053] beats | +0.033 [+0.018, +0.050] beats | +0.029 [+0.016, +0.044] beats |
| C1 vs C with shuffled forecast | MAE | Hill of Towie | +0.650 [+0.556, +0.718] beats | +0.648 [+0.556, +0.715] beats | +0.647 [+0.558, +0.713] beats | +0.647 [+0.570, +0.710] beats |
| C1 vs C with shuffled forecast | MAE | Kelmarsh | +0.729 [+0.707, +0.755] beats | +0.724 [+0.701, +0.750] beats | +0.722 [+0.699, +0.746] beats | +0.718 [+0.696, +0.741] beats |
| C1 vs C with shuffled forecast | MAE | Penmanshiel | +0.718 [+0.693, +0.744] beats | +0.719 [+0.694, +0.744] beats | +0.719 [+0.694, +0.744] beats | +0.717 [+0.695, +0.742] beats |
| C1 vs C with shuffled forecast | MAE | farm average | +0.701 [+0.670, +0.727] beats | +0.699 [+0.669, +0.723] beats | +0.697 [+0.669, +0.722] beats | +0.695 [+0.668, +0.719] beats |
| C1 vs C with shuffled forecast | probabilistic score | Hill of Towie | +0.687 [+0.594, +0.751] beats | +0.684 [+0.595, +0.748] beats | +0.683 [+0.596, +0.746] beats | +0.683 [+0.609, +0.743] beats |
| C1 vs C with shuffled forecast | probabilistic score | Kelmarsh | +0.764 [+0.745, +0.786] beats | +0.760 [+0.738, +0.782] beats | +0.758 [+0.737, +0.778] beats | +0.753 [+0.733, +0.773] beats |
| C1 vs C with shuffled forecast | probabilistic score | Penmanshiel | +0.757 [+0.736, +0.780] beats | +0.758 [+0.737, +0.780] beats | +0.758 [+0.737, +0.780] beats | +0.756 [+0.737, +0.777] beats |
| C1 vs C with shuffled forecast | probabilistic score | farm average | +0.738 [+0.709, +0.761] beats | +0.736 [+0.707, +0.759] beats | +0.735 [+0.707, +0.758] beats | +0.732 [+0.707, +0.754] beats |
| B2 vs C1 | MAE | Hill of Towie | −0.169 [−0.279, −0.057] loses | −0.217 [−0.342, −0.089] loses | −0.243 [−0.372, −0.112] loses | −0.286 [−0.425, −0.167] loses |
| B2 vs C1 | MAE | Kelmarsh | −0.266 [−0.341, −0.195] loses | −0.269 [−0.343, −0.196] loses | −0.275 [−0.355, −0.196] loses | −0.307 [−0.402, −0.215] loses |
| B2 vs C1 | MAE | Penmanshiel | −0.215 [−0.265, −0.163] loses | −0.269 [−0.324, −0.212] loses | −0.296 [−0.359, −0.233] loses | −0.344 [−0.446, −0.259] loses |
| B2 vs C1 | MAE | farm average | −0.213 [−0.265, −0.161] loses | −0.250 [−0.307, −0.193] loses | −0.271 [−0.331, −0.212] loses | −0.312 [−0.379, −0.251] loses |
| B2 vs C1 | probabilistic score | Hill of Towie | −0.165 [−0.293, −0.039] loses | −0.210 [−0.353, −0.067] loses | −0.233 [−0.380, −0.086] loses | −0.270 [−0.425, −0.141] loses |
| B2 vs C1 | probabilistic score | Kelmarsh | −0.282 [−0.363, −0.206] loses | −0.285 [−0.367, −0.205] loses | −0.291 [−0.379, −0.206] loses | −0.325 [−0.430, −0.222] loses |
| B2 vs C1 | probabilistic score | Penmanshiel | −0.237 [−0.289, −0.183] loses | −0.288 [−0.342, −0.233] loses | −0.315 [−0.376, −0.252] loses | −0.365 [−0.470, −0.275] loses |
| B2 vs C1 | probabilistic score | farm average | −0.223 [−0.282, −0.161] loses | −0.258 [−0.324, −0.192] loses | −0.278 [−0.347, −0.210] loses | −0.318 [−0.394, −0.252] loses |
| C app-eligible (leave one farm out) vs weather → library curve | MAE | Hill of Towie | −0.246 [−0.374, −0.151] loses | −0.248 [−0.372, −0.156] loses | −0.251 [−0.367, −0.161] loses | −0.268 [−0.378, −0.178] loses |
| C app-eligible (leave one farm out) vs weather → library curve | MAE | Kelmarsh | +0.080 [+0.024, +0.136] beats | +0.081 [+0.024, +0.137] beats | +0.081 [+0.024, +0.138] beats | +0.082 [+0.021, +0.138] beats |
| C app-eligible (leave one farm out) vs weather → library curve | MAE | Penmanshiel | +0.031 [+0.003, +0.060] beats | +0.031 [+0.003, +0.060] beats | +0.031 [+0.004, +0.058] beats | +0.030 [+0.008, +0.052] beats |
| C app-eligible (leave one farm out) vs weather → library curve | MAE | farm average | −0.024 [−0.055, +0.006] tie | −0.024 [−0.055, +0.005] tie | −0.025 [−0.055, +0.004] tie | −0.029 [−0.057, −0.002] loses |
| C app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Hill of Towie | +0.005 [−0.097, +0.078] tie | +0.003 [−0.092, +0.073] tie | +0.001 [−0.090, +0.068] tie | −0.014 [−0.099, +0.054] tie |
| C app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Kelmarsh | +0.298 [+0.252, +0.343] beats | +0.297 [+0.250, +0.344] beats | +0.298 [+0.250, +0.344] beats | +0.298 [+0.248, +0.344] beats |
| C app-eligible (leave one farm out) vs weather → library curve | probabilistic score | Penmanshiel | +0.213 [+0.184, +0.245] beats | +0.212 [+0.184, +0.244] beats | +0.212 [+0.184, +0.242] beats | +0.210 [+0.185, +0.235] beats |
| C app-eligible (leave one farm out) vs weather → library curve | probabilistic score | farm average | +0.188 [+0.161, +0.213] beats | +0.187 [+0.161, +0.212] beats | +0.186 [+0.161, +0.210] beats | +0.182 [+0.158, +0.204] beats |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | Hill of Towie | −0.228 [−0.358, −0.134] loses | −0.230 [−0.354, −0.139] loses | −0.232 [−0.350, −0.144] loses | −0.247 [−0.356, −0.158] loses |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | Kelmarsh | −0.184 [−0.235, −0.132] loses | −0.184 [−0.236, −0.133] loses | −0.185 [−0.238, −0.137] loses | −0.189 [−0.242, −0.143] loses |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | Penmanshiel | −0.221 [−0.284, −0.159] loses | −0.221 [−0.282, −0.158] loses | −0.221 [−0.281, −0.159] loses | −0.223 [−0.280, −0.162] loses |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | MAE | farm average | −0.212 [−0.257, −0.169] loses | −0.213 [−0.258, −0.171] loses | −0.214 [−0.258, −0.172] loses | −0.220 [−0.262, −0.181] loses |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | Hill of Towie | −0.254 [−0.391, −0.154] loses | −0.256 [−0.389, −0.159] loses | −0.258 [−0.384, −0.162] loses | −0.275 [−0.391, −0.182] loses |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | Kelmarsh | −0.228 [−0.288, −0.168] loses | −0.230 [−0.291, −0.171] loses | −0.232 [−0.293, −0.174] loses | −0.237 [−0.301, −0.185] loses |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | Penmanshiel | −0.278 [−0.333, −0.220] loses | −0.279 [−0.332, −0.221] loses | −0.279 [−0.332, −0.223] loses | −0.282 [−0.333, −0.229] loses |
| C app-eligible (leave one farm out) vs A app-eligible (leave one farm out) | probabilistic score | farm average | −0.256 [−0.304, −0.212] loses | −0.257 [−0.304, −0.214] loses | −0.259 [−0.305, −0.217] loses | −0.267 [−0.310, −0.227] loses |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | MAE | Hill of Towie | +0.095 [+0.034, +0.165] beats | +0.087 [+0.022, +0.156] beats | +0.085 [+0.019, +0.154] beats | +0.096 [+0.038, +0.162] beats |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | MAE | Kelmarsh | −0.170 [−0.270, −0.085] loses | −0.136 [−0.230, −0.054] loses | −0.119 [−0.209, −0.041] loses | −0.111 [−0.206, −0.030] loses |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | MAE | Penmanshiel | −0.027 [−0.068, +0.009] tie | −0.036 [−0.081, +0.001] tie | −0.041 [−0.086, −0.003] loses | −0.054 [−0.103, −0.012] loses |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | MAE | farm average | −0.031 [−0.066, +0.004] tie | −0.027 [−0.064, +0.008] tie | −0.025 [−0.060, +0.009] tie | −0.024 [−0.060, +0.011] tie |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | probabilistic score | Hill of Towie | +0.040 [−0.029, +0.118] tie | +0.040 [−0.031, +0.117] tie | +0.041 [−0.030, +0.118] tie | +0.061 [−0.002, +0.134] tie |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | probabilistic score | Kelmarsh | −0.230 [−0.341, −0.134] loses | −0.180 [−0.285, −0.089] loses | −0.156 [−0.256, −0.069] loses | −0.139 [−0.241, −0.050] loses |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | probabilistic score | Penmanshiel | −0.140 [−0.209, −0.085] loses | −0.146 [−0.219, −0.086] loses | −0.149 [−0.223, −0.088] loses | −0.159 [−0.233, −0.096] loses |
| B app-eligible (leave one farm out) vs C app-eligible (leave one farm out) | probabilistic score | farm average | −0.109 [−0.153, −0.067] loses | −0.097 [−0.140, −0.054] loses | −0.091 [−0.133, −0.051] loses | −0.084 [−0.127, −0.043] loses |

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

### Calibration of B's quantiles

As for A: the share of the measured hours at or below B's quantile, by lead
day, farm average, and the mean width of B's 5–95% band, % of rated power.
B's quantiles are those of its 50 samples.

| Lead day | at or below 5% | at or below 25% | at or below 50% | at or below 75% | at or below 95% | 5–95% width |
|---|---|---|---|---|---|---|
| 1 | 22.7% | 37.9% | 54.0% | 71.4% | 89.5% | 31.9% |
| 2 | 19.6% | 33.0% | 49.4% | 68.4% | 88.5% | 34.6% |
| 3 | 19.1% | 32.4% | 48.7% | 67.3% | 87.9% | 34.8% |
| 4 | 19.0% | 32.0% | 48.4% | 67.0% | 87.7% | 34.9% |
| 5 | 19.1% | 31.9% | 48.0% | 66.6% | 87.3% | 34.8% |
| 6 | 19.2% | 31.9% | 47.8% | 66.3% | 87.0% | 34.8% |
| 7 | 19.3% | 31.9% | 47.6% | 65.6% | 86.5% | 34.5% |

### Calibration of C's quantiles

As for A: the share of the measured hours at or below C's quantile, by lead
day, farm average, and the mean width of C's 5–95% band, % of rated power.
The lower quantiles cannot be judged this way, for the reason given for A.

| Lead day | at or below 5% | at or below 25% | at or below 50% | at or below 75% | at or below 95% | 5–95% width |
|---|---|---|---|---|---|---|
| 1 | 16.2% | 30.6% | 50.8% | 72.9% | 93.8% | 32.5% |
| 2 | 16.2% | 30.6% | 50.7% | 72.8% | 93.7% | 32.4% |
| 3 | 16.3% | 30.8% | 50.7% | 72.8% | 93.7% | 32.4% |
| 4 | 16.4% | 30.7% | 50.6% | 72.6% | 93.7% | 32.4% |
| 5 | 16.3% | 30.5% | 50.5% | 72.7% | 93.8% | 32.4% |
| 6 | 16.3% | 30.6% | 50.7% | 72.9% | 93.8% | 32.6% |
| 7 | 16.4% | 30.7% | 50.8% | 73.1% | 93.8% | 32.7% |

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

The same for B, next to the untouched published WindFM:

| Method | Q1 (1582) | Q2 (1785) | Q3 (1526) | Q4 (1661) |
|---|---|---|---|---|
| B2 | 15.6 / +0.3 | 8.2 / +0.1 | 10.6 / +2.2 | 12.2 / +1.4 |
| published WindFM | 18.3 / +1.9 | 11.0 / +4.0 | 14.8 / +6.6 | 21.7 / +7.6 |
| persistence | 20.9 / +0.6 | 12.4 / +0.4 | 17.3 / +0.9 | 21.8 / +0.3 |
| weather → fitted curve | 16.5 / −6.4 | 8.8 / −2.0 | 10.2 / −1.3 | 11.7 / +1.4 |

The same for C, next to C with the history of another window:

| Method | Q1 (1582) | Q2 (1785) | Q3 (1526) | Q4 (1661) |
|---|---|---|---|---|
| C1 | 14.7 / −3.4 | 6.9 / −0.6 | 8.8 / +0.8 | 9.6 / +0.4 |
| C with shuffled history | 15.7 / −5.0 | 7.0 / −0.1 | 8.9 / +0.6 | 10.4 / +1.9 |
| A2 | 14.5 / −5.9 | 7.0 / −0.5 | 8.4 / −0.5 | 8.8 / +0.2 |
| persistence | 20.9 / +0.6 | 12.4 / +0.4 | 17.3 / +0.9 | 21.8 / +0.3 |
| weather → fitted curve | 16.5 / −6.4 | 8.8 / −2.0 | 10.2 / −1.3 | 11.7 / +1.4 |

### B's app-eligible models

Each was trained with B2's settings on the training windows of the other two
farms. Its history is the weather of the 240 h before the origin, smoother
than measured SCADA, so its training loss is not comparable with B's.

| Model | Training windows | Steps | Training time | Training loss, last 200 steps |
|---|---|---|---|---|
| B app-eligible, trained without Hill of Towie | 30,527 | 1,908 | 13 min | 2.51 |
| B app-eligible, trained without Kelmarsh | 55,446 | 3,468 | 22 min | 2.20 |
| B app-eligible, trained without Penmanshiel | 44,099 | 2,760 | 18 min | 2.24 |

### C's app-eligible models

Each was trained with C1's settings on the training windows of the other two
farms, with its own input scaling.

| Model | Training windows | Steps | Training time |
|---|---|---|---|
| C app-eligible, trained without Hill of Towie | 30,527 | 4,770 | 7 min |
| C app-eligible, trained without Kelmarsh | 55,446 | 8,670 | 13 min |
| C app-eligible, trained without Penmanshiel | 44,099 | 6,900 | 10 min |

### B's sampler

Published WindFM draws each hour by recomputing the whole sequence. B's
sampler (`src/study/windfm_b.py`) keeps the keys and values of every
attention layer, so each new hour costs one position, and it
samples 32 windows at once. It took 0.20 s per window on MPS, against
20 s for the published code. It draws from the same distribution
([study_protocol.md, Changes](study_protocol.md#changes);
[`design_b_sampler.json`](../outputs/study/design_b_sampler.json)): run like
the published code, one window at a time with its seed, it
reproduced the stored published-WindFM quantiles of
44 of 45 test windows to within 10⁻⁴ MW; batched with other seeds, the
stored quantiles ranked among the new sets as one more draw would, with a
mean rank 9.1, against
10.5 expected. Only forecasts were compared.
<!-- check_doc_numbers: end -->

## The analysis is not a forecast

<!-- check_doc_numbers: start -->
Over the 2024 and 2025 forecast hours, the issued forecast's hub-height wind
differs from the analysis by 0.6–0.8 m/s on day 1 and 2.4–3.0 m/s on day 7
(mean absolute difference), where the correlation between the two falls to
0.43–0.52 ([data.md](data.md#weather-issued-forecast-against-the-analysis)).
The models were trained and validated on the analysis, so they have never
seen a forecast error and treat the lead time as uninformative: A's and
C's band width and calibration are the same on every lead day above, and
B's band widens only a little. In the test they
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
- **Design B is frozen** in
  [`outputs/study/frozen/B.json`](../outputs/study/frozen/B.json): the chosen
  configuration B2, the model files of B and of the app-eligible variant
  with their MD5s, the training commands and commit, and the MD5 of every
  training input. Its predictions for the test, confirmation and dense
  windows are stored and have not been scored; the app-eligible variant's
  for the 2024 test and dense windows from 24 March 2024 12:00 UTC on, the
  first whose 240 h of history the held runs cover.
- **Design C is frozen** in
  [`outputs/study/frozen/C.json`](../outputs/study/frozen/C.json), the same
  way: the chosen configuration C1, the model files of C and of the
  app-eligible variant with their MD5s, the training commands and commit,
  and the MD5 of every training input. Its predictions for the test,
  confirmation and dense windows are stored and have not been scored; the
  app-eligible variant's, like B's, for the 2024 test and dense windows from
  24 March 2024 12:00 UTC on.
- **Published WindFM** has been run on the 2024 test and 2025 confirmation
  windows (seed 0, 50 samples) and its forecasts stored as quantiles; on
  Kelmarsh and Penmanshiel they reproduce the stored forecasts. They have not
  been scored. For B's reference point it was also run on the 2023
  validation windows, with B's sampler.
- **The dense grids** are built: one window a day per turbine at 00 UTC, each
  with the issued run of 12 UTC the day before
  ([study_protocol.md, Changes](study_protocol.md#changes)).
- **Next**: one run scores every design and baseline on the 2024 and 2025
  windows.
<!-- check_doc_numbers: end -->
