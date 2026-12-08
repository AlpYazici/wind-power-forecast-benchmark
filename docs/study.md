# The forecasting study: results

<!-- check_doc_numbers: start -->
**The question.** The protocol's primary question
([Question](study_protocol.md#question)): "Does a transformer that reads the
issued forecast and the turbine's measured history (design B or C) have a
lower day-ahead error than gradient boosting given the same information
(design A)?" Design A is gradient boosting, design B WindFM fine-tuned to
read the forecast (the fine-tuned WindFM) and design C a small transformer
trained from scratch ([What is compared](#what-is-compared)). As built, they
did not get the same information: only gradient boosting is told which
turbine it forecasts, it reads three summaries of the measured history where
the transformers read all of it, and only it reads weather from before the
forecast start. In training, the small transformer could also work out the
turbine from the hour at which its forecasts started ([Start
hours](#start-hours), post hoc). The question answered is therefore narrower
than the one written down.

**The answer: no.** On the primary test set, the 253 windows of 2024 that
have an issued run (179 at Hill of Towie, 39 at Kelmarsh, 35 at Penmanshiel),
gradient boosting had the lowest day-ahead MAE in the farm average, 8.9%,
against 10.4% for the small transformer, 10.7% for the fine-tuned WindFM and
10.9% for the fitted power curve. The fine-tuned WindFM's 24 h MAE skill
against gradient boosting is −0.202 (97.5% interval −0.342 to −0.066) and the
small transformer's −0.163 (−0.226 to −0.112): both intervals lie below 0, so
neither transformer beats gradient boosting by the pre-specified criterion,
and both also lose to it at longer horizons and on the probabilistic score.
For the small transformer the size of the loss is partly an artefact of the
start hours (post hoc, [Start hours](#start-hours)). On the second-year test
set, Hill of Towie in 2025, and on the daily test sets gradient boosting again
had the lowest day-ahead MAE. The tables are under [Test
results](#test-results-2024-and-2025).
<!-- check_doc_numbers: end -->

## What this does and does not show

<!-- check_doc_numbers: start -->
**What it shows.**

- On these three farms in 2024, given the issued ECMWF forecast, gradient
  boosting had a lower error than both transformers at every horizon up to
  168 h, with errors averaged over every hour up to the horizon, on the MAE
  and the probabilistic score. Neither transformer meets the pre-specified
  criterion; both intervals lie below 0.
- At Hill of Towie in 2025, a year no method had been scored on, gradient
  boosting again had the lowest day-ahead MAE and both transformers lost to it
  at every horizon on both scores, on the second-year test set and its daily
  test set, raw and recalibrated. The places of the others are not firm: on
  the second-year test set the fitted power curve (12.7%) came before the
  fine-tuned WindFM (13.0%) and the small transformer (13.2%), but on the
  daily 2025 set the small transformer (12.0%) was ahead of the curve (12.3%)
  and the fine-tuned WindFM (12.7%).
- On the MAE gradient boosting beats either power curve at every horizon, by
  less as the horizon grows. By forecast day its lead over the fitted power
  curve is a short-range one: over days 5 to 7 together the curve's MAE was
  lower in 2024, though not at Hill of Towie in 2025, and over those days
  gradient boosting and the fine-tuned WindFM cannot be told apart (post hoc
  intervals, [Late forecast days](#late-forecast-days-rmse-and-whole-farms)).
  On the RMSE, which the protocol also names but the planned write-up did not
  report, gradient boosting lost to the fitted power curve over 168 h (post
  hoc, same section).
- The fine-tuned WindFM is much better than the published WindFM, but no
  better than the small transformer trained from scratch, and no better than
  the fitted power curve on the MAE.
- Without the farm's measurements, only gradient boosting's variant beat the
  library power curve at a farm it had not been trained on. This rests on one
  clean farm: at Hill of Towie the library curve is a fit to that farm's own
  SCADA, and at Penmanshiel it is a generic placeholder, so beating it says
  little; only Kelmarsh, with a published curve, is a clean test ([Other
  checks](#other-checks)).
- For whole farms the errors were lower and the order of the three methods
  the same (post hoc, [Late forecast
  days](#late-forecast-days-rmse-and-whole-farms)).

**What it does not show.**

- That a transformer cannot beat gradient boosting on this task. One
  fine-tuned and one from-scratch transformer were tested, each with at most
  three configurations, all chosen on 2023 with the analysed weather; no
  method was trained on forecast errors, and the methods did not get the same
  information.
- Why the transformers lost. They differ from gradient boosting in more than
  being transformers (inputs, outputs and training), and from each other in
  more than pretraining (the fine-tuned WindFM samples tokens; the small
  transformer corrects the fitted curve and outputs quantiles). Part of the
  small transformer's loss is the start-hour shortcut; nothing in the study
  separates the rest.
- How the planned small transformer would do without that shortcut: only
  models retrained after scoring show it ([Second round](#second-round-start-hours-sampling-settings-and-issued-forecasts), post hoc).
  Retrained with random start hours, it lost less to gradient boosting, and
  still lost.
- How the two WindFMs would do over the WindFM paper's own horizons and
  history lengths: both were scored over 168 hours, beyond that paper's
  longest test, with 240 h of history. Its point-forecast sampling settings
  (the mean of 20 samples at temperature 0.6 and top-p 0.9 for the MAE) were
  tried only after scoring and lowered neither model's MAE by more than 4.3%
  against the study's own setting, scored or sampled again (same section).
- Anything beyond three farms in Great Britain, three turbine models, one
  weather model (ECMWF IFS HRES through Open-Meteo) and the years 2024 and
  2025.
- That a recalibration cannot help: the one pre-specified rule made the
  forecasts worse; no other rule was tried.
- How much the result owes to the one trained model of each method and to
  the turbine's identity, from the pre-specified models alone: each was
  trained once, with one seed, and only gradient boosting is told the turbine,
  though the small transformer could infer it from the start hour in
  training, and did. The post hoc models bear on both, descriptively ([Seeds
  and the turbine's identity](#seeds-and-the-turbines-identity)).

**Sample sizes and the detectable difference.** The primary test set is the
253 windows of 2024 that have an issued run (179 at Hill of Towie, 39 at
Kelmarsh, 35 at Penmanshiel), in 21, 16 and 18 blocks of 14 days. As
[The size of difference the primary test could detect](#the-size-of-difference-the-primary-test-could-detect)
shows, a true skill of about half an interval's width could end as a tie. The
farm-averaged verdicts of the success criterion are not ties; many per-farm
ties may only mean that the data cannot tell. The daily test sets narrow the
intervals but are not independent of the primary test set: all 74 primary
windows of Kelmarsh and Penmanshiel are also daily windows, with the same
weather run, and at Hill of Towie 25 of the 179 are (post hoc).

**Validation against test.** With the analysed weather of 2023 the error of
every method that reads the weather hardly grew with the horizon; with issued
forecasts its 168 h error was far higher
([Validation against test](#validation-against-test)). The fitted power
curve, which learns nothing, lost most of what gradient boosting lost: its
168 h MAE rose by 4.7 points, 76% of gradient boosting's rise of 6.2 points
(post hoc). At 24 h the gap was small except for the small transformer, and
most of its growth comes from the changed start hours, not from issued
forecasts: 63% to 83% of it, if the effect measured on 2023 carries over
(post hoc, [Start hours](#start-hours)). Retrained with random start hours,
its gap grew from validation to the primary test set by 0.55 points instead of
1.20, 55% less (post hoc, [Second round](#second-round-start-hours-sampling-settings-and-issued-forecasts)).

**The pre-specified threats** ([Known threats](study_protocol.md#known-threats)):

- *Analysis in training, issued forecasts in test* (the first): **it
  happened, mostly at long leads.** A's MAE rose from 8.9% of rated power on
  day 1 to 21.2% on day 7, and A's band, which had been as wide on every lead
  day at validation, was too narrow by day 7, with 67.3% of measured hours at
  or below its 95% quantile on day 7. At 24 h the validation-to-test gap was
  small except for the small transformer, and that mostly through the start
  hours (post hoc). The protocol's answer, the rolling recalibration, made
  the forecasts worse. Training on the issued forecasts of 2024, tried after
  scoring with one seed, widened gradient boosting's band at long lead times,
  towards but not to the nominal level, and lowered its day-7 error at Hill of
  Towie in 2025, but raised its error on the first days (post hoc,
  [Second round](#second-round-start-hours-sampling-settings-and-issued-forecasts)).
- *Few test windows* (the second): **as predicted for the per-farm
  comparisons, not for the primary ones.** B against A at Penmanshiel, −0.209
  with an interval of −0.543 to +0.067, is a tie; the farm-averaged verdicts
  of the success criterion are not.
- *Curtailment at Hill of Towie in 2022 and 2023* (the third): **not settled
  by these files.** In 2024 the medians of A, C and the fitted curve were too
  high at Hill of Towie on every lead day (post hoc, [By lead day](#by-lead-day)), and Hill of Towie
  was the hardest farm at 24 h; whether the curtailment, the blade retrofit or
  anything else causes this, the scores cannot tell.
- *The AeroUp retrofit, SCADA direction, Penmanshiel T01–T10 in training
  only, missing temperature and Open-Meteo revisions* (the fourth to seventh
  and the ninth): not examined by the plan; nothing in the scores bears on
  them.
- *The 2024 test year had been looked at before* (the eighth): **as stated.**
  On the Kelmarsh and Penmanshiel windows looked at before, persistence, the
  library curve and published WindFM score exactly as in the earlier
  benchmark (checked after scoring: published WindFM's day-ahead MAE of
  15.9% at Kelmarsh and 20.7% at Penmanshiel equals the stored benchmark's
  to four decimals). No design was fitted on those windows, and Hill of Towie
  in 2025, which no method had been scored on, again puts A ahead of B, C and
  the fitted curve.

**Post hoc material on this page**: everything marked post hoc, the section
[Checks added after scoring](#checks-added-after-scoring-post-hoc), the
explanation offered for the recalibration's effect, the mean error by farm and
lead day and its reading under the third threat, A's band width at Kelmarsh
with the forecast wind there, and the check of published WindFM against the
stored benchmark. Everything else is on the plan of the one scoring.
<!-- check_doc_numbers: end -->

## Checks added after scoring (post hoc)

None of these checks was in the plan of the one scoring. Each reads stored
forecasts, score files or the frozen models, writes its own record under
[`outputs/study/posthoc/`](../outputs/study/posthoc/) (scripts
`scripts/posthoc_*.py`), and retrains nothing, except the models retrained in
the two rounds of [supplementary.md](supplementary.md). They describe the planned results and
do not replace them; the paper reports them in its section "Checks added
after scoring".

<!-- check_doc_numbers: start -->
### Start hours

Each turbine always starts its forecasts at the same hour of the day. In
training these hours differ between the turbines of a farm, so a model that is
not told the turbine can work it out from the time of day; in the test this
link is mostly broken: every Kelmarsh and Penmanshiel forecast starts at
00 UTC, and only 2 of the 32 test turbines keep their training hour.
A method's correction is its median minus the fitted power curve's forecast,
hours 1–24, averaged over a turbine's windows
([`start_hour.json`](../outputs/study/posthoc/start_hour.json)).

- On the 2023 validation windows at Hill of Towie, which keep the training
  hours, the small transformer's corrections varied by turbine as much as
  gradient boosting's (standard deviations 4.9 and 4.3 points) and correlated
  with them at +0.99, although only gradient boosting is told the turbine.
- On the primary test set at Hill of Towie, the small transformer's correction
  for a turbine correlated +0.89 with the validation correction of the turbine
  that had that start hour in training and only +0.22 with its own (gradient
  boosting: +0.21 and +0.93).
- Run again on the 2023 validation turbines with the analysed weather, the
  frozen small transformer's day-ahead MAE rose from 9.08% to 9.59% with
  every forecast starting at 00 UTC, as on the daily test sets, and to 9.80%
  with each turbine's primary-test hour, while gradient boosting's stayed
  between 8.78% and 8.82%.
- If that effect carries over to 2024, which is an assumption, it adds 0.47
  to 0.72 points to the small transformer's day-ahead gap to gradient
  boosting: about half of that gap on the test sets (52% of 0.89 points on
  the daily 2024 set, 49% of 1.46 on the primary set), and 63% to 83% of its
  growth from validation, where the gap was 0.33 points.

The direction of the result does not rest on it: gradient boosting without
the turbine, which shows no sign of using the hour, came before the small
transformer in every seed on every test set (the retrained small
transformers' skills against it were −0.064 to −0.048 on the daily 2024 set).
Retrained with start hours that do not identify the turbine, the small
transformer's gap shrank by a quarter to a third, less than this estimate, and
it still lost to gradient boosting ([Second round](#second-round-start-hours-sampling-settings-and-issued-forecasts)). The fine-tuned WindFM's stored forecasts show no sign
of the shortcut.

### Late forecast days, RMSE and whole farms

**Late forecast days**
([`lead_day.json`](../outputs/study/posthoc/lead_day.json); intervals by the
study's block bootstrap, not corrected for looking at seven days). Over
forecast days 5 to 7 together, gradient boosting's MAE was higher than the
fitted power curve's by +0.49 points on the primary test set (95% interval
+0.12 to +0.87) and by +0.27 (+0.06 to +0.49) on the daily 2024 set, but
not at Hill of Towie in 2025 (−0.07; −0.53 to +0.32) or on the daily 2025
set (−0.03; −0.22 to +0.16). Gradient boosting's MAE over those days minus
the fine-tuned WindFM's was +0.44 points (−0.37 to +1.16) on the primary test
set, and its interval contained zero on every set: on those days the two cannot
be told apart.

**RMSE** ([`rmse.json`](../outputs/study/posthoc/rmse.json)). The scoring
stored the RMSE, which the protocol names, but the planned write-up reported
only the MAE. On the RMSE gradient boosting's lead over the fitted power
curve was smaller: +0.082 at 24 h (95% interval +0.030 to +0.145) on the
primary test set, an error 8% lower; over 168 h it lost to the curve
(−0.024; −0.036 to −0.012; daily 2024 set −0.019), and at Hill of Towie in
2025 it tied with it at 24 h (+0.030; −0.007 to +0.083). Gradient boosting's
point forecast is a median, which the absolute error rewards, while the
fitted curve gives the mean power at each wind speed, which the squared
error rewards.

**Whole farms** ([`farm_level.json`](../outputs/study/posthoc/farm_level.json)).
On the daily test sets, forecasts and measured power can be summed over the
farm-days on which every turbine has a window (403 of 730 in 2024, 78 of 319
in 2025). The farm's errors were lower than the turbines', and the order of
the three methods stayed the same: on the daily 2024 set the farm's
day-ahead MAE was 8.3% for gradient boosting, 9.0% for the small transformer
and 9.9% for the fine-tuned WindFM. Gradient boosting's skill against the
fitted power curve fell from +0.140 for single turbines on the same windows
to +0.108 for the farm, and over 168 h it tied with the curve (+0.002;
−0.015 to +0.021).

### Seeds and the turbine's identity

After the scoring, the chosen configuration of each method (A2, B2 and C1 in
the files) was retrained on another machine with three seeds, and
gradient boosting's also without the turbine input
([supplementary.md](supplementary.md); descriptive, outside the protocol). On
the primary windows the day-ahead MAE of a method's three seeds spread by
0.02 points for gradient boosting, 0.19 for the fine-tuned WindFM and 0.15
for the small transformer, while the seed ranges of gradient boosting, with
and without the turbine, lay 1.10 to 1.88 points below those of both
transformers. Each retrained transformer was paired with each retrained
gradient boosting, 9 pairings per transformer, and again with each one
without the turbine; no pairing met the success criterion, on any set of
windows. Without the turbine's identity gradient boosting's day-ahead MAE was
9.3% on the primary windows, still below both transformers' in every seed; it
lost 18% to 33% of its day-ahead lead over the two transformers on the
primary and 2025 windows. What the fine-tuned WindFM would gain from being
given the identity was not tested; for the small transformer see [Second
round](#second-round-start-hours-sampling-settings-and-issued-forecasts). Retraining did not reproduce the frozen models:
on the primary windows the original fine-tuned WindFM's day-ahead MAE, 10.7%,
was below that of each retrained one (10.8% to 11.0%), though not in 2025, so
the planned result shows it at the favourable end of what its training gives.
The small transformer with a turbine embedding and training on issued
forecasts were planned with these models and not run with them; the second
round ran both.

### Second round: start hours, sampling settings and issued forecasts

After the first round's results had been read, a second round was planned
(commit `f71be44`, before any of its models was trained) and run once at
commit `f194c31`, with 6 CPU processes at a time where the plan said eight
([supplementary.md](supplementary.md#round-2-start-hours-sampling-settings-and-issued-forecasts);
descriptive, outside the protocol). It changes no verdict on this page.

- **Start hours.** Every method was retrained with three seeds on training
  windows whose start hours were drawn at random, and the small transformer
  also with a learned turbine vector. The small transformer's corrections at
  Hill of Towie then followed the turbine's own (correlation +0.70 to +0.86 on
  the primary and second-year test sets), not those of the start hour's owner
  (−0.11 to +0.13, against +0.87 to +0.92 with fixed hours). Its day-ahead
  MAE on the primary windows was 9.9% to 10.0% (10.4% to 10.6% with fixed
  hours). Its gap to gradient boosting shrank by 0.52 of 1.54 points (34%) on
  the primary set and 0.24 of 0.88 (28%) on the daily 2024 set, and its
  growth from validation by 55%, less than the estimate under [Start
  hours](#start-hours) (about half of the gap and 63% to 83% of its growth).
  Given the turbine as well, its day-ahead MAE was 9.2% to 9.4%, its 24 h MAE
  skill −0.05 to −0.03 against gradient boosting (5 of 9 pairings a tie at
  97.5% on the primary set) and −0.01 to +0.01 against gradient boosting
  without the turbine, a tie in every pairing on every test set. No pairing of
  seeds met the success criterion against gradient boosting on any set of
  windows. On the validation windows, against gradient boosting without the
  turbine, the small transformer met it in 9 of 9 pairings with fixed hours,
  1 of 9 with random hours and 9 of 9 with the turbine vector. Random start hours moved the day-ahead MAE of gradient
  boosting and of the fine-tuned WindFM by at most 1%.
- **Sampling settings.** Published WindFM and the frozen fine-tuned WindFM
  were sampled again with the WindFM paper's settings (the mean of 20 samples
  at temperature 0.6 for the MAE and temperature 0.9 for the RMSE, top-p 0.9)
  beside the median of 50 samples at temperature 1. Against that median drawn
  again, neither WindFM's MAE fell by more than 3.5% at any horizon (4.3%
  against the forecasts the study scored); on the validation windows the paper's MAE
  setting raised the fine-tuned WindFM's MAE by up to 8%. The mean of the
  samples lowered both models' RMSE on validation by 3% to 7%. Published
  WindFM's day-ahead MAE on the primary windows was 17.8% to 18.7% in every
  setting, and the fine-tuned WindFM lost to gradient boosting on the MAE in
  every setting.
- **Issued forecasts.** Gradient boosting, the small transformer and the
  fine-tuned WindFM (seed 0) were trained on the issued forecasts of the
  7,633 daily windows of 2024, the test year, alone or added to the
  random-hour windows of the analysis, and tested at Hill of Towie in 2025.
  On the daily 2025 set, trained on issued forecasts alone, gradient boosting
  had a higher MAE than when trained on the analysis on days 1 to 4 and a
  lower one on days 5 to 7 (day 7: 19.9% against 22.3%); 88% of its day-7
  hours lay at or below its 95% quantile, against 70%, and over 168 h its MAE
  tied (+0.019; −0.028 to +0.061). The fine-tuned WindFM trained on issued
  forecasts alone was far worse (day-ahead MAE 18.8% against 12.7%). Added to
  the analysis, the issued forecasts lowered gradient boosting's MAE slightly
  at every horizon (skills +0.007 to +0.009). Trained either way, gradient
  boosting had a lower MAE than both transformers trained the same way.

### Other checks

- **Verdicts near zero**
  ([`interval_seeds.json`](../outputs/study/posthoc/interval_seeds.json)).
  Verdicts resting on an interval end within 0.005 of zero were recomputed with
  100 other bootstrap seeds: gradient boosting's win over gradient boosting
  without history at 72 h held in only 22, and with 200,000 resamples it is
  a tie; the small transformer's intervals against gradient boosting on the
  primary and the daily 2024 windows did not overlap in 43.
- **The weather forecast's own error**
  ([`window_sets.json`](../outputs/study/posthoc/window_sets.json)). From
  validation to test the fitted power curve's 168 h MAE rose by 4.7 points,
  76% of gradient boosting's rise (6.2 points); on the same primary windows
  the curve's 168 h MAE was 10.2% fed with the analysis of the forecast hours
  and 15.5% fed with the issued forecast. The same record gives the overlap
  of the primary and daily test sets quoted above.
- **WindFM's tokens**
  ([`tokenizer.json`](../outputs/study/posthoc/tokenizer.json)). On 900
  validation windows, turning the measured series into WindFM's tokens and
  back, with no forecasting at all, left an MAE of 2.05% and an RMSE of 3.56%
  of rated power over hours 1–24.
- **The unseen-farm curves**
  ([`unseen_farm_curves.json`](../outputs/study/posthoc/unseen_farm_curves.json)).
  The library curve that the variants for an unseen farm are compared with is
  a fit to the farm's own 2019 SCADA at Hill of Towie, a published curve at
  Kelmarsh and a generic cubic at Penmanshiel; only Kelmarsh is a clean test
  of a farm without measurements.
- **Weather values**
  ([`weather_values.json`](../outputs/study/posthoc/weather_values.json)). A
  checksum of the hourly values of every cached weather answer is recorded;
  `python scripts/posthoc_weather_values.py --compare DIR` compares a fresh
  download with it.
<!-- check_doc_numbers: end -->

## How these results were produced

The study compares models that read the issued weather forecast, and that
forecast put through a power curve, on one turbine's hourly power for the
next 168 h. Its rules were committed before any model was trained: [study_protocol.md](study_protocol.md). Every number in this page's
checked parts comes from a file under [`outputs/study/`](../outputs/study/)
(`scripts/check_doc_numbers.py`).

**The designs have been scored on the test, once.** After designs A, B and C
were frozen, one execution of `python scripts/study_score_once.py`, at commit
`1a8075e`, scored every design and baseline on the 2024 and 2025 windows, as
the protocol's plan of the one scoring lists; its twelve result files,
`outputs/study/scores_<run>.json`, are committed unchanged. No design has a
recorded score on 2024 or 2025 from before that scoring. Published WindFM and every baseline but the
fitted curve had: the benchmark ([benchmark.md](benchmark.md)) scored them on
the Kelmarsh and Penmanshiel windows of 2024, and a check of the study's scorer
([`scorer_check.json`](../outputs/study/scorer_check.json)) scored those
baselines again on the same 74 windows. After the question, the answer and
[what they do and do not show](#what-this-does-and-does-not-show), this page
gives the [test results](#test-results-2024-and-2025), then descriptive
breakdowns. The [validation
results](#validation-results-2023) further down are on 2023, where the models
were given the *analysed* weather, the best estimate of what the weather
actually was, instead of a forecast issued in advance. They are optimistic,
cannot show how a model copes with forecast error ([The analysis is not a
forecast](#the-analysis-is-not-a-forecast)), and served only to choose each
design's configuration.

After that scoring, with its results known, each design was retrained on
another machine with three seeds, and A also without the turbine's identity.
A second round followed (random start hours, the WindFM paper's sampling
settings, training on issued forecasts). Those post hoc models are reported in
[supplementary.md](supplementary.md), summarised under [What this does and does not
show](#what-this-does-and-does-not-show), and change none of the verdicts on
this page.

## What is compared

Each forecast is for one turbine, from an origin O, for the 168 hours after
it. Errors are in % of the turbine's rated power (2.3 MW at Hill of Towie,
2.05 MW at Kelmarsh and Penmanshiel), averaged over forecast hours 1 to h
for h = 24, 48, 72 and 168 h. The farm average weights the three farms
equally, whatever their number of windows.

The sets of windows: the **primary test set** is the windows of 2024 that
have an issued run (the protocol's test set, `test` in the result files); the
**second-year test set** is Hill of Towie's windows of 2025 (the protocol's
confirmation set, `confirmation`); the **daily test sets** have one window a
day per turbine in 2024 and at Hill of Towie in 2025 (the protocol's dense
grids, `test_dense` and `confirmation_dense`). The variants for an unseen farm
are scored on the windows of the primary and the 2024 daily test sets
(`app_test`, `app_test_dense`). Tables and some passages below keep the
protocol's names, and the detailed sections use the design letters: A for
gradient boosting, B for the fine-tuned WindFM, C for the small transformer,
with A2, B2 and C1 the configurations each chose on 2023.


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
| library power curve | the issued forecast's hub-height wind through the turbine model's catalogue power curve |
| fitted power curve | the same wind through a power curve fitted per farm on 2017–2022 SCADA |

**Design A** is gradient boosting (scikit-learn's
`HistGradientBoostingRegressor`), one model per quantile. For every forecast
hour it reads the weather of that hour (hub-height wind speed, direction,
wind shear, air density), the fitted power curve from 3 h
before to 3 h after that hour, the lead time, hour of day and month, and
three numbers from the measured power before the origin: the last hour's
power, the mean of the last 24 hours, and how far measured power stood above
or below the fitted power curve in the hours just before the
origin. It also knows which turbine it is. Where its 19 quantiles cross, they
are sorted; then they are clipped to [0, rated power].

Two more models use A's chosen configuration:

- **A without history** reads no measured power at all. Comparing A with it
  shows what the measured history adds.
- **A for an unseen farm** is the variant for a farm the model has not seen, without
  site measurements: no turbine identity, no measured power, and the
  catalogue curve instead of the fitted one. It is trained on two farms and
  scored on the third, for each farm in turn (*leave one farm out*), and
  compared with the library power curve. The protocol calls
  these variants *app-eligible*, because the removed web app could have run
  them at a site without measurements; their identifiers (`A_app`, `B_app`,
  `C_app`, and the sets of windows `app_test` and `app_test_dense`) keep that suffix.

**Design B** is the published WindFM with one addition: a linear layer that
adds the weather of the next hour to each of WindFM's inputs from the last
hour before the origin on, the way WindFM adds the time of day. The layer
starts at zero, so before fine-tuning B is the published model. B reads the
240 h of measured SCADA before the origin as WindFM does and, for every
forecast hour, seven numbers from the weather of that hour: the fitted power curve (in the window's own power scale and as a share of
rated power), the hub-height wind speed (in the window's wind-speed scale),
the sine and cosine of the direction, the shear exponent and the air density.
Fine-tuning trains every weight except the tokenizer's to predict the tokens
of the 168 forecast hours. Each hour is two tokens, a coarse one and a fine
one given the coarse; as in the WindFM paper, the fine token is trained
given a coarse token drawn from the model, and through the computation the
sampler uses (the published full-sequence forward pass computes it
differently; see `src/study/windfm_b.py`). B draws 50 paths of the next 168
hours, hour by hour; their 19 quantiles, clipped to [0, rated power], are
its forecast. Three more models go with B's chosen configuration:

- **published WindFM** is the untouched model (forecast input at zero,
  quantiles not clipped, as published) on the validation windows: the
  reference for what fine-tuning with the weather added.
- **B with shuffled forecast** gets, for every window, the weather of another
  window of the same farm, with its own measured history: if B ignored the
  weather, its score would hardly move.
- **B for an unseen farm** is B without SCADA, like A's: its 240 h of history are the
  weather of those hours, with power derived from it (the wind through the
  library curve), and the library curve replaces the fitted one. Leave one
  farm out, as for A.

**A finding about the published WindFM code.** Building B showed that the
published code computes the fine token one way when it samples and another
way in its full-sequence forward pass. When it samples (`decode_s2`), the
layer that conditions the fine token on the coarse one attends over every
position so far through a cross-attention whose rotary position embedding is
built for a single query, so nothing is rotated. In the full-sequence forward
pass (`WindFM.forward`, in training mode) the same layer rotates queries and
keys by position and masks causally. No training script is released, so
which of the two computations the published weights were trained through
cannot be checked; if it was the forward pass, their fine-token head is
sampled with a computation it was not trained with. B is fine-tuned through
the computation its sampler uses (`src/study/windfm_b.py`); published WindFM
is run as published. Post hoc, on the published weights, the sampling path
gives the true fine token a slightly lower likelihood than the forward pass
([`posthoc/windfm_fine_head.json`](../outputs/study/posthoc/windfm_fine_head.json));
what the difference costs in forecast error was not measured.

**Design C** is a small transformer trained from scratch. It differs from B
in more than pretraining: in its architecture, its size (52,275 parameters
for the chosen C1, about 4.1 million for B), what it predicts (quantiles of a
correction to the fitted curve, where B predicts WindFM's tokens), its loss
and the length of its training. Comparing B with C therefore does not
isolate what WindFM's pretraining adds. An encoder reads the 240 h of
measured SCADA before the origin in patches of six hours (power, wind speed,
direction, density, temperature, pressure and the hour of day). Each of the
168 forecast hours is one query carrying the weather of that hour (A's
weather inputs: the fitted power curve, hub-height wind,
direction, shear and density, plus the hour of day and the time of year);
the queries attend to
each other and to the encoded history. Like B, C is not told which turbine
it is, but in training it could infer it from the start hour, and did (post
hoc, [Start hours](#start-hours)). It forecasts a correction to the fitted power curve: 19 quantiles of measured power minus the curve, added to the curve,
sorted where they cross and clipped to [0, rated power]. It is trained with
the pinball loss for a fixed number of epochs from a random start, in three
sizes. Three more models use C's chosen configuration:

- **C with shuffled history** gets, for every window, the measured history
  of another window of the same farm, with its own weather: what the trained
  model loses when its history is wrong. There is no C trained without
  history, so this is not the same question as A without history.
- **C with shuffled forecast** gets the weather of another window of the
  same farm (and with it the curve it corrects), with its own history.
- **C for an unseen farm** is C without SCADA, built like B's: its history is the
  weather of the 240 h before the origin with the library curve's power, and
  it corrects the library curve instead of the fitted one. Leave one farm
  out.

## Test results (2024 and 2025)

<!-- check_doc_numbers: start -->
The primary test set is the 253 windows of 2024 that have an issued run
(179 at Hill of Towie, 39 at Kelmarsh, 35 at Penmanshiel); the confirmation
set is Hill of Towie's 194 windows of 2025. For every window each method that
reads the weather got the newest ECMWF run issued before the origin under the
protocol's rule, never the analysis. A, B and C are the frozen configurations
A2, B2 and C1. Results are raw unless marked recalibrated; the raw results
decide.

### The primary table

Day-ahead MAE (hours 1–24), % of rated power, every method of the primary
test; the farm average weights the three farms equally. This is the primary
metric.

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

Gradient boosting had the lowest day-ahead MAE in the farm average, 8.9%,
against 10.4% for the small transformer, 10.7% for the fine-tuned WindFM and
10.9% for the fitted power curve.

### Does a transformer beat gradient boosting?

The protocol's success criterion for B and for C against A: each condition's
skill against A, its interval and its verdict (a negative skill means the
design's error was higher than A's).

| Condition | Metric | Horizon | Interval | B | C |
|---|---|---|---|---|---|
| 1. above 0 | MAE | 24 h | 97.5% | −0.202 [−0.342, −0.066] not met | −0.163 [−0.226, −0.112] not met |
| 2. not losing | MAE | 48 h | 95% | −0.206 [−0.292, −0.122] loses | −0.118 [−0.153, −0.088] loses |
| 2. not losing | MAE | 72 h | 95% | −0.190 [−0.256, −0.126] loses | −0.096 [−0.125, −0.070] loses |
| 2. not losing | MAE | 168 h | 95% | −0.050 [−0.082, −0.019] loses | −0.044 [−0.060, −0.027] loses |
| 2. met | | | | not met | not met |
| 3. not losing | probabilistic score | 24 h | 95% | −0.218 [−0.340, −0.097] loses | −0.166 [−0.220, −0.121] loses |
| 3. not losing | probabilistic score | 48 h | 95% | −0.225 [−0.307, −0.141] loses | −0.129 [−0.165, −0.095] loses |
| 3. not losing | probabilistic score | 72 h | 95% | −0.207 [−0.269, −0.141] loses | −0.112 [−0.142, −0.085] loses |
| 3. not losing | probabilistic score | 168 h | 95% | −0.069 [−0.100, −0.040] loses | −0.075 [−0.092, −0.058] loses |
| 3. met | | | | not met | not met |
| **Beats gradient boosting** | | | | **no** | **no** |

In the protocol's words ([Success criterion](study_protocol.md#success-criterion)):

- **B does not beat gradient boosting.** Its 24 h MAE skill against A is
  −0.202, with a 97.5% interval of −0.342 to −0.066, entirely below 0. It
  also loses to A on the MAE at 48, 72 and 168 h and on the probabilistic
  score at 24, 48, 72 and 168 h: none of the three conditions is met.
- **C does not beat gradient boosting.** Its 24 h MAE skill against A is
  −0.163, with a 97.5% interval of −0.226 to −0.112, entirely below 0. It
  too loses to A at every horizon on both scores.

Neither result is a tie: on these windows gradient boosting was better than
either transformer, not merely as good. For the small transformer the size of
the loss is partly an artefact of the start hours (post hoc, [Start
hours](#start-hours)), and on the daily 2024 set its loss was smaller ([The
daily test sets](#the-daily-test-sets)).

**The method the protocol's question picks is A.** Its rule
([Question](study_protocol.md#question), with "beats" fixed in the plan of the
one scoring) starts from the fitted power curve and lets a more
complex candidate replace the current choice only if it beats it. A beats the
fitted curve on the 24 h MAE by +0.178 (+0.129 to +0.228), and neither C nor
B beats A. The web app the choice was meant for has been removed, so this is a
statement about the methods, not a decision.

### The primary test in full

MAE / probabilistic score, % of rated power, per farm and horizon (over
hours 1..h). For a forecast with a single value per hour (persistence,
climatology, the blend and the two curves) the two scores are equal.

| Method | Farm | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| persistence | Hill of Towie | 18.2 / 18.2 | 21.8 / 21.8 | 22.9 / 22.9 | 25.4 / 25.4 |
| persistence | Kelmarsh | 16.8 / 16.8 | 18.1 / 18.1 | 19.2 / 19.2 | 21.6 / 21.6 |
| persistence | Penmanshiel | 20.1 / 20.1 | 26.0 / 26.0 | 28.0 / 28.0 | 27.9 / 27.9 |
| persistence | farm average | 18.4 / 18.4 | 22.0 / 22.0 | 23.4 / 23.4 | 25.0 / 25.0 |
| climatology (mean) | Hill of Towie | 21.9 / 21.9 | 21.8 / 21.8 | 21.8 / 21.8 | 21.8 / 21.8 |
| climatology (mean) | Kelmarsh | 23.2 / 23.2 | 23.6 / 23.6 | 23.8 / 23.8 | 23.3 / 23.3 |
| climatology (mean) | Penmanshiel | 27.4 / 27.4 | 29.0 / 29.0 | 28.5 / 28.5 | 26.9 / 26.9 |
| climatology (mean) | farm average | 24.2 / 24.2 | 24.8 / 24.8 | 24.7 / 24.7 | 24.0 / 24.0 |
| climatological distribution | Hill of Towie | 21.2 / 15.5 | 20.8 / 15.3 | 20.7 / 15.2 | 20.6 / 15.2 |
| climatological distribution | Kelmarsh | 20.5 / 15.2 | 21.1 / 15.6 | 21.2 / 15.7 | 20.7 / 15.3 |
| climatological distribution | Penmanshiel | 24.2 / 17.6 | 27.2 / 19.3 | 27.0 / 19.2 | 24.4 / 17.6 |
| climatological distribution | farm average | 22.0 / 16.1 | 23.1 / 16.8 | 22.9 / 16.7 | 21.9 / 16.1 |
| blend | Hill of Towie | 17.2 / 17.2 | 19.2 / 19.2 | 19.8 / 19.8 | 20.9 / 20.9 |
| blend | Kelmarsh | 17.8 / 17.8 | 19.5 / 19.5 | 20.5 / 20.5 | 21.5 / 21.5 |
| blend | Penmanshiel | 20.8 / 20.8 | 25.3 / 25.3 | 25.9 / 25.9 | 25.4 / 25.4 |
| blend | farm average | 18.6 / 18.6 | 21.3 / 21.3 | 22.1 / 22.1 | 22.6 / 22.6 |
| library power curve | Hill of Towie | 12.5 / 12.5 | 12.7 / 12.7 | 13.5 / 13.5 | 17.0 / 17.0 |
| library power curve | Kelmarsh | 10.6 / 10.6 | 10.8 / 10.8 | 11.5 / 11.5 | 15.2 / 15.2 |
| library power curve | Penmanshiel | 14.0 / 14.0 | 15.6 / 15.6 | 17.2 / 17.2 | 18.8 / 18.8 |
| library power curve | farm average | 12.4 / 12.4 | 13.0 / 13.0 | 14.1 / 14.1 | 17.0 / 17.0 |
| fitted power curve | Hill of Towie | 12.7 / 12.7 | 12.9 / 12.9 | 13.6 / 13.6 | 16.9 / 16.9 |
| fitted power curve | Kelmarsh | 8.9 / 8.9 | 9.0 / 9.0 | 9.7 / 9.7 | 12.9 / 12.9 |
| fitted power curve | Penmanshiel | 11.0 / 11.0 | 12.0 / 12.0 | 12.9 / 12.9 | 16.6 / 16.6 |
| fitted power curve | farm average | 10.9 / 10.9 | 11.3 / 11.3 | 12.1 / 12.1 | 15.5 / 15.5 |
| published WindFM | Hill of Towie | 17.9 / 13.3 | 19.4 / 14.3 | 20.0 / 14.7 | 21.2 / 15.5 |
| published WindFM | Kelmarsh | 15.9 / 11.9 | 18.3 / 13.8 | 19.9 / 15.0 | 20.5 / 15.3 |
| published WindFM | Penmanshiel | 20.7 / 15.9 | 25.7 / 19.4 | 26.2 / 19.9 | 25.6 / 19.3 |
| published WindFM | farm average | 18.1 / 13.7 | 21.2 / 15.8 | 22.0 / 16.5 | 22.4 / 16.7 |
| gradient boosting (A) | Hill of Towie | 10.7 / 8.1 | 11.3 / 8.5 | 12.2 / 9.2 | 16.3 / 12.5 |
| gradient boosting (A) | Kelmarsh | 7.2 / 5.5 | 7.7 / 5.9 | 8.4 / 6.5 | 12.2 / 9.8 |
| gradient boosting (A) | Penmanshiel | 8.9 / 6.8 | 10.4 / 7.9 | 11.4 / 8.6 | 16.7 / 12.9 |
| gradient boosting (A) | farm average | 8.9 / 6.8 | 9.8 / 7.4 | 10.7 / 8.1 | 15.0 / 11.7 |
| gradient boosting without history | Hill of Towie | 10.9 / 8.3 | 11.4 / 8.6 | 12.3 / 9.3 | 16.4 / 12.7 |
| gradient boosting without history | Kelmarsh | 7.5 / 5.7 | 7.8 / 6.0 | 8.5 / 6.6 | 12.3 / 9.9 |
| gradient boosting without history | Penmanshiel | 8.9 / 6.8 | 10.5 / 7.9 | 11.4 / 8.7 | 16.7 / 13.0 |
| gradient boosting without history | farm average | 9.1 / 6.9 | 9.9 / 7.5 | 10.7 / 8.2 | 15.1 / 11.8 |
| fine-tuned WindFM (B) | Hill of Towie | 12.8 / 9.8 | 13.2 / 10.1 | 13.7 / 10.6 | 16.7 / 13.2 |
| fine-tuned WindFM (B) | Kelmarsh | 8.6 / 6.7 | 9.4 / 7.3 | 10.5 / 8.1 | 13.7 / 10.9 |
| fine-tuned WindFM (B) | Penmanshiel | 10.7 / 8.3 | 12.8 / 9.8 | 13.8 / 10.6 | 17.0 / 13.6 |
| fine-tuned WindFM (B) | farm average | 10.7 / 8.3 | 11.8 / 9.1 | 12.7 / 9.8 | 15.8 / 12.6 |
| small transformer (C) | Hill of Towie | 12.6 / 9.7 | 13.2 / 10.2 | 13.8 / 10.7 | 17.2 / 13.8 |
| small transformer (C) | Kelmarsh | 8.4 / 6.3 | 8.5 / 6.4 | 9.1 / 7.0 | 12.6 / 10.2 |
| small transformer (C) | Penmanshiel | 10.2 / 7.8 | 11.2 / 8.5 | 12.1 / 9.3 | 17.2 / 13.9 |
| small transformer (C) | farm average | 10.4 / 7.9 | 11.0 / 8.4 | 11.7 / 9.0 | 15.7 / 12.6 |

Every comparison on these windows, farm average, with its 95% interval and
verdict:

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.202 [−0.323, −0.083] loses | −0.206 [−0.292, −0.122] loses | −0.190 [−0.256, −0.126] loses | −0.050 [−0.082, −0.019] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.218 [−0.340, −0.097] loses | −0.225 [−0.307, −0.141] loses | −0.207 [−0.269, −0.141] loses | −0.069 [−0.100, −0.040] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.163 [−0.217, −0.118] loses | −0.118 [−0.153, −0.088] loses | −0.096 [−0.125, −0.070] loses | −0.044 [−0.060, −0.027] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.166 [−0.220, −0.121] loses | −0.129 [−0.165, −0.095] loses | −0.112 [−0.142, −0.085] loses | −0.075 [−0.092, −0.058] loses |
| gradient boosting (A) vs fitted power curve | MAE | +0.178 [+0.129, +0.228] beats | +0.134 [+0.095, +0.176] beats | +0.117 [+0.087, +0.149] beats | +0.027 [+0.012, +0.042] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.376 [+0.342, +0.410] beats | +0.345 [+0.318, +0.373] beats | +0.329 [+0.308, +0.348] beats | +0.240 [+0.227, +0.252] beats |
| gradient boosting (A) vs library power curve | MAE | +0.278 [+0.182, +0.363] beats | +0.248 [+0.176, +0.317] beats | +0.242 [+0.190, +0.298] beats | +0.115 [+0.088, +0.143] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.452 [+0.384, +0.512] beats | +0.432 [+0.379, +0.481] beats | +0.424 [+0.384, +0.462] beats | +0.309 [+0.286, +0.330] beats |
| gradient boosting (A) vs blend | MAE | +0.519 [+0.452, +0.577] beats | +0.540 [+0.483, +0.591] beats | +0.517 [+0.463, +0.565] beats | +0.334 [+0.292, +0.375] beats |
| gradient boosting (A) vs blend | probabilistic score | +0.635 [+0.584, +0.676] beats | +0.653 [+0.610, +0.688] beats | +0.633 [+0.593, +0.668] beats | +0.480 [+0.446, +0.511] beats |
| gradient boosting (A) vs climatological distribution | MAE | +0.593 [+0.526, +0.651] beats | +0.575 [+0.515, +0.627] beats | +0.536 [+0.480, +0.585] beats | +0.313 [+0.261, +0.362] beats |
| gradient boosting (A) vs climatological distribution | probabilistic score | +0.580 [+0.517, +0.631] beats | +0.558 [+0.502, +0.607] beats | +0.515 [+0.462, +0.562] beats | +0.269 [+0.219, +0.316] beats |
| gradient boosting (A) vs climatology (mean) | MAE | +0.630 [+0.569, +0.681] beats | +0.605 [+0.551, +0.652] beats | +0.568 [+0.520, +0.612] beats | +0.374 [+0.330, +0.415] beats |
| gradient boosting (A) vs climatology (mean) | probabilistic score | +0.719 [+0.674, +0.756] beats | +0.702 [+0.662, +0.735] beats | +0.672 [+0.637, +0.704] beats | +0.511 [+0.477, +0.543] beats |
| gradient boosting (A) vs persistence | MAE | +0.514 [+0.438, +0.577] beats | +0.554 [+0.494, +0.606] beats | +0.544 [+0.489, +0.593] beats | +0.398 [+0.350, +0.444] beats |
| gradient boosting (A) vs persistence | probabilistic score | +0.631 [+0.575, +0.677] beats | +0.663 [+0.617, +0.701] beats | +0.653 [+0.612, +0.690] beats | +0.530 [+0.492, +0.565] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | +0.012 [−0.070, +0.082] tie | −0.044 [−0.104, +0.013] tie | −0.051 [−0.100, −0.007] loses | −0.022 [−0.048, +0.005] tie |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.240 [+0.171, +0.299] beats | +0.198 [+0.150, +0.242] beats | +0.190 [+0.153, +0.225] beats | +0.187 [+0.164, +0.210] beats |
| fine-tuned WindFM (B) vs library power curve | MAE | +0.132 [+0.054, +0.206] beats | +0.094 [+0.032, +0.155] beats | +0.099 [+0.043, +0.151] beats | +0.071 [+0.041, +0.102] beats |
| fine-tuned WindFM (B) vs library power curve | probabilistic score | +0.332 [+0.269, +0.393] beats | +0.304 [+0.255, +0.352] beats | +0.305 [+0.260, +0.346] beats | +0.261 [+0.235, +0.287] beats |
| fine-tuned WindFM (B) vs blend | MAE | +0.422 [+0.368, +0.475] beats | +0.446 [+0.391, +0.496] beats | +0.426 [+0.373, +0.476] beats | +0.301 [+0.256, +0.345] beats |
| fine-tuned WindFM (B) vs blend | probabilistic score | +0.555 [+0.513, +0.597] beats | +0.574 [+0.534, +0.613] beats | +0.557 [+0.516, +0.597] beats | +0.444 [+0.406, +0.480] beats |
| fine-tuned WindFM (B) vs climatological distribution | MAE | +0.511 [+0.449, +0.574] beats | +0.488 [+0.428, +0.542] beats | +0.447 [+0.390, +0.502] beats | +0.279 [+0.229, +0.325] beats |
| fine-tuned WindFM (B) vs climatological distribution | probabilistic score | +0.488 [+0.426, +0.549] beats | +0.458 [+0.400, +0.512] beats | +0.414 [+0.357, +0.469] beats | +0.219 [+0.166, +0.267] beats |
| fine-tuned WindFM (B) vs climatology (mean) | MAE | +0.556 [+0.497, +0.609] beats | +0.524 [+0.469, +0.574] beats | +0.486 [+0.436, +0.533] beats | +0.342 [+0.297, +0.386] beats |
| fine-tuned WindFM (B) vs climatology (mean) | probabilistic score | +0.658 [+0.613, +0.699] beats | +0.634 [+0.593, +0.672] beats | +0.604 [+0.565, +0.641] beats | +0.477 [+0.438, +0.513] beats |
| fine-tuned WindFM (B) vs persistence | MAE | +0.416 [+0.349, +0.476] beats | +0.462 [+0.405, +0.515] beats | +0.457 [+0.401, +0.510] beats | +0.368 [+0.320, +0.415] beats |
| fine-tuned WindFM (B) vs persistence | probabilistic score | +0.550 [+0.497, +0.598] beats | +0.587 [+0.541, +0.627] beats | +0.582 [+0.537, +0.623] beats | +0.497 [+0.456, +0.535] beats |
| small transformer (C) vs fitted power curve | MAE | +0.043 [−0.013, +0.097] tie | +0.031 [−0.012, +0.076] tie | +0.032 [−0.005, +0.068] tie | −0.016 [−0.033, +0.003] tie |
| small transformer (C) vs fitted power curve | probabilistic score | +0.272 [+0.228, +0.315] beats | +0.260 [+0.224, +0.296] beats | +0.253 [+0.223, +0.283] beats | +0.183 [+0.167, +0.199] beats |
| small transformer (C) vs library power curve | MAE | +0.160 [+0.048, +0.258] beats | +0.159 [+0.081, +0.233] beats | +0.169 [+0.108, +0.227] beats | +0.076 [+0.043, +0.106] beats |
| small transformer (C) vs library power curve | probabilistic score | +0.361 [+0.276, +0.436] beats | +0.358 [+0.297, +0.415] beats | +0.359 [+0.310, +0.405] beats | +0.257 [+0.229, +0.281] beats |
| small transformer (C) vs blend | MAE | +0.440 [+0.364, +0.505] beats | +0.486 [+0.421, +0.543] beats | +0.471 [+0.411, +0.524] beats | +0.305 [+0.261, +0.346] beats |
| small transformer (C) vs blend | probabilistic score | +0.574 [+0.515, +0.625] beats | +0.608 [+0.557, +0.652] beats | +0.592 [+0.543, +0.634] beats | +0.441 [+0.406, +0.475] beats |
| small transformer (C) vs climatological distribution | MAE | +0.526 [+0.448, +0.595] beats | +0.525 [+0.456, +0.584] beats | +0.491 [+0.432, +0.544] beats | +0.283 [+0.231, +0.332] beats |
| small transformer (C) vs climatological distribution | probabilistic score | +0.510 [+0.432, +0.576] beats | +0.501 [+0.433, +0.560] beats | +0.460 [+0.398, +0.515] beats | +0.214 [+0.162, +0.264] beats |
| small transformer (C) vs climatology (mean) | MAE | +0.570 [+0.501, +0.627] beats | +0.559 [+0.498, +0.612] beats | +0.527 [+0.473, +0.574] beats | +0.346 [+0.303, +0.389] beats |
| small transformer (C) vs climatology (mean) | probabilistic score | +0.673 [+0.620, +0.717] beats | +0.663 [+0.616, +0.704] beats | +0.635 [+0.592, +0.673] beats | +0.474 [+0.438, +0.509] beats |
| small transformer (C) vs persistence | MAE | +0.434 [+0.351, +0.505] beats | +0.501 [+0.435, +0.560] beats | +0.500 [+0.440, +0.554] beats | +0.372 [+0.324, +0.418] beats |
| small transformer (C) vs persistence | probabilistic score | +0.570 [+0.504, +0.624] beats | +0.619 [+0.567, +0.665] beats | +0.614 [+0.567, +0.658] beats | +0.494 [+0.456, +0.533] beats |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | −0.033 [−0.143, +0.066] tie | −0.078 [−0.158, −0.001] loses | −0.085 [−0.147, −0.024] loses | −0.006 [−0.035, +0.024] tie |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | −0.045 [−0.162, +0.065] tie | −0.085 [−0.170, −0.003] loses | −0.085 [−0.149, −0.019] loses | +0.005 [−0.024, +0.035] tie |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.016 [+0.004, +0.034] beats | +0.010 [+0.001, +0.021] beats | +0.008 [+0.000, +0.018] beats | +0.005 [+0.001, +0.011] beats |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.022 [+0.009, +0.041] beats | +0.015 [+0.005, +0.026] beats | +0.013 [+0.003, +0.025] beats | +0.007 [+0.001, +0.015] beats |
| fitted power curve vs library power curve | MAE | +0.122 [+0.041, +0.193] beats | +0.132 [+0.076, +0.185] beats | +0.142 [+0.102, +0.182] beats | +0.091 [+0.067, +0.113] beats |
| fitted power curve vs library power curve | probabilistic score | +0.122 [+0.041, +0.193] beats | +0.132 [+0.076, +0.185] beats | +0.142 [+0.102, +0.182] beats | +0.091 [+0.067, +0.113] beats |
| fitted power curve vs persistence | MAE | +0.409 [+0.328, +0.478] beats | +0.485 [+0.424, +0.536] beats | +0.484 [+0.427, +0.533] beats | +0.382 [+0.334, +0.426] beats |
| fitted power curve vs persistence | probabilistic score | +0.409 [+0.328, +0.478] beats | +0.485 [+0.424, +0.536] beats | +0.484 [+0.427, +0.533] beats | +0.382 [+0.334, +0.426] beats |
| library power curve vs persistence | MAE | +0.327 [+0.228, +0.412] beats | +0.407 [+0.336, +0.467] beats | +0.398 [+0.331, +0.457] beats | +0.320 [+0.265, +0.372] beats |
| library power curve vs persistence | probabilistic score | +0.327 [+0.228, +0.412] beats | +0.407 [+0.336, +0.467] beats | +0.398 [+0.331, +0.457] beats | +0.320 [+0.265, +0.372] beats |
| fine-tuned WindFM (B) vs published WindFM | MAE | +0.408 [+0.349, +0.469] beats | +0.442 [+0.388, +0.494] beats | +0.424 [+0.362, +0.485] beats | +0.296 [+0.246, +0.342] beats |
| fine-tuned WindFM (B) vs published WindFM | probabilistic score | +0.397 [+0.339, +0.454] beats | +0.427 [+0.373, +0.477] beats | +0.409 [+0.347, +0.469] beats | +0.248 [+0.192, +0.298] beats |
| published WindFM vs persistence | MAE | +0.013 [−0.052, +0.075] tie | +0.037 [−0.039, +0.103] tie | +0.059 [−0.014, +0.118] tie | +0.102 [+0.046, +0.157] beats |
| published WindFM vs persistence | probabilistic score | +0.254 [+0.200, +0.306] beats | +0.279 [+0.220, +0.330] beats | +0.292 [+0.237, +0.339] beats | +0.331 [+0.285, +0.375] beats |
| published WindFM vs blend | MAE | +0.023 [−0.042, +0.097] tie | +0.007 [−0.061, +0.077] tie | +0.004 [−0.064, +0.070] tie | +0.007 [−0.049, +0.064] tie |
| published WindFM vs blend | probabilistic score | +0.262 [+0.208, +0.317] beats | +0.257 [+0.207, +0.308] beats | +0.251 [+0.201, +0.299] beats | +0.261 [+0.220, +0.300] beats |
| published WindFM vs climatology (mean) | MAE | +0.249 [+0.158, +0.342] beats | +0.148 [+0.068, +0.230] beats | +0.109 [+0.035, +0.184] beats | +0.066 [+0.006, +0.126] beats |
| published WindFM vs climatology (mean) | probabilistic score | +0.433 [+0.364, +0.503] beats | +0.362 [+0.301, +0.423] beats | +0.330 [+0.276, +0.384] beats | +0.304 [+0.261, +0.346] beats |
| published WindFM vs climatological distribution | MAE | +0.174 [+0.079, +0.273] beats | +0.082 [+0.011, +0.159] beats | +0.041 [−0.023, +0.105] tie | −0.024 [−0.062, +0.015] tie |
| published WindFM vs climatological distribution | probabilistic score | +0.150 [+0.058, +0.245] beats | +0.054 [−0.018, +0.131] tie | +0.008 [−0.057, +0.076] tie | −0.040 [−0.082, +0.005] tie |
| published WindFM vs fitted power curve | MAE | −0.669 [−0.876, −0.485] loses | −0.870 [−1.064, −0.686] loses | −0.823 [−1.031, −0.650] loses | −0.451 [−0.549, −0.355] loses |
| published WindFM vs fitted power curve | probabilistic score | −0.262 [−0.420, −0.115] loses | −0.400 [−0.548, −0.264] loses | −0.371 [−0.523, −0.243] loses | −0.081 [−0.152, −0.011] loses |
| published WindFM vs library power curve | MAE | −0.466 [−0.670, −0.294] loses | −0.624 [−0.811, −0.464] loses | −0.564 [−0.748, −0.412] loses | −0.320 [−0.416, −0.229] loses |
| published WindFM vs library power curve | probabilistic score | −0.108 [−0.255, +0.024] tie | −0.215 [−0.350, −0.095] loses | −0.176 [−0.309, −0.065] loses | +0.017 [−0.053, +0.083] tie |

The main comparisons per farm:

| Comparison | Metric | Farm | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | Hill of Towie | −0.196 [−0.304, −0.105] loses | −0.169 [−0.259, −0.095] loses | −0.123 [−0.195, −0.062] loses | −0.024 [−0.065, +0.016] tie |
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | Kelmarsh | −0.202 [−0.359, −0.071] loses | −0.234 [−0.332, −0.154] loses | −0.255 [−0.342, −0.183] loses | −0.124 [−0.176, −0.072] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | Penmanshiel | −0.209 [−0.543, +0.067] tie | −0.225 [−0.440, −0.031] loses | −0.213 [−0.366, −0.067] loses | −0.021 [−0.087, +0.043] tie |
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | farm average | −0.202 [−0.323, −0.083] loses | −0.206 [−0.292, −0.122] loses | −0.190 [−0.256, −0.126] loses | −0.050 [−0.082, −0.019] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | Hill of Towie | −0.219 [−0.315, −0.131] loses | −0.194 [−0.273, −0.126] loses | −0.153 [−0.211, −0.101] loses | −0.054 [−0.087, −0.021] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | Kelmarsh | −0.214 [−0.385, −0.074] loses | −0.239 [−0.335, −0.157] loses | −0.250 [−0.348, −0.169] loses | −0.117 [−0.168, −0.070] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | Penmanshiel | −0.221 [−0.559, +0.073] tie | −0.248 [−0.471, −0.037] loses | −0.232 [−0.386, −0.072] loses | −0.048 [−0.115, +0.017] tie |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | farm average | −0.218 [−0.340, −0.097] loses | −0.225 [−0.307, −0.141] loses | −0.207 [−0.269, −0.141] loses | −0.069 [−0.100, −0.040] loses |
| small transformer (C) vs gradient boosting (A) | MAE | Hill of Towie | −0.174 [−0.246, −0.109] loses | −0.167 [−0.223, −0.114] loses | −0.131 [−0.182, −0.082] loses | −0.059 [−0.091, −0.025] loses |
| small transformer (C) vs gradient boosting (A) | MAE | Kelmarsh | −0.162 [−0.275, −0.079] loses | −0.104 [−0.183, −0.042] loses | −0.093 [−0.149, −0.045] loses | −0.037 [−0.071, −0.009] loses |
| small transformer (C) vs gradient boosting (A) | MAE | Penmanshiel | −0.152 [−0.244, −0.063] loses | −0.076 [−0.117, −0.031] loses | −0.062 [−0.096, −0.024] loses | −0.033 [−0.052, −0.014] loses |
| small transformer (C) vs gradient boosting (A) | MAE | farm average | −0.163 [−0.217, −0.118] loses | −0.118 [−0.153, −0.088] loses | −0.096 [−0.125, −0.070] loses | −0.044 [−0.060, −0.027] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | Hill of Towie | −0.199 [−0.263, −0.138] loses | −0.202 [−0.256, −0.149] loses | −0.172 [−0.224, −0.121] loses | −0.104 [−0.137, −0.068] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | Kelmarsh | −0.142 [−0.265, −0.057] loses | −0.086 [−0.171, −0.023] loses | −0.077 [−0.135, −0.027] loses | −0.037 [−0.068, −0.009] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | Penmanshiel | −0.148 [−0.245, −0.049] loses | −0.084 [−0.127, −0.029] loses | −0.075 [−0.115, −0.034] loses | −0.076 [−0.090, −0.060] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | farm average | −0.166 [−0.220, −0.121] loses | −0.129 [−0.165, −0.095] loses | −0.112 [−0.142, −0.085] loses | −0.075 [−0.092, −0.058] loses |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | Hill of Towie | −0.019 [−0.076, +0.031] tie | −0.002 [−0.057, +0.048] tie | +0.007 [−0.043, +0.053] tie | +0.033 [−0.003, +0.069] tie |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | Kelmarsh | −0.034 [−0.195, +0.096] tie | −0.117 [−0.226, −0.019] loses | −0.149 [−0.239, −0.070] loses | −0.084 [−0.121, −0.044] loses |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | Penmanshiel | −0.049 [−0.355, +0.184] tie | −0.138 [−0.358, +0.050] tie | −0.142 [−0.301, +0.000] tie | +0.012 [−0.052, +0.076] tie |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | farm average | −0.033 [−0.143, +0.066] tie | −0.078 [−0.158, −0.001] loses | −0.085 [−0.147, −0.024] loses | −0.006 [−0.035, +0.024] tie |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | Hill of Towie | −0.017 [−0.081, +0.035] tie | +0.007 [−0.053, +0.059] tie | +0.017 [−0.037, +0.066] tie | +0.045 [+0.006, +0.085] beats |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | Kelmarsh | −0.063 [−0.232, +0.069] tie | −0.141 [−0.239, −0.053] loses | −0.160 [−0.251, −0.084] loses | −0.077 [−0.110, −0.043] loses |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | Penmanshiel | −0.064 [−0.396, +0.197] tie | −0.152 [−0.389, +0.055] tie | −0.145 [−0.311, +0.006] tie | +0.026 [−0.040, +0.091] tie |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | farm average | −0.045 [−0.162, +0.065] tie | −0.085 [−0.170, −0.003] loses | −0.085 [−0.149, −0.019] loses | +0.005 [−0.024, +0.035] tie |
| gradient boosting (A) vs fitted power curve | MAE | Hill of Towie | +0.156 [+0.116, +0.199] beats | +0.128 [+0.093, +0.167] beats | +0.105 [+0.075, +0.138] beats | +0.039 [+0.019, +0.059] beats |
| gradient boosting (A) vs fitted power curve | MAE | Kelmarsh | +0.187 [+0.116, +0.271] beats | +0.147 [+0.093, +0.212] beats | +0.141 [+0.104, +0.182] beats | +0.052 [+0.018, +0.091] beats |
| gradient boosting (A) vs fitted power curve | MAE | Penmanshiel | +0.195 [+0.072, +0.318] beats | +0.130 [+0.038, +0.225] beats | +0.112 [+0.039, +0.188] beats | −0.005 [−0.029, +0.019] tie |
| gradient boosting (A) vs fitted power curve | MAE | farm average | +0.178 [+0.129, +0.228] beats | +0.134 [+0.095, +0.176] beats | +0.117 [+0.087, +0.149] beats | +0.027 [+0.012, +0.042] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | Hill of Towie | +0.367 [+0.341, +0.394] beats | +0.346 [+0.324, +0.369] beats | +0.329 [+0.310, +0.349] beats | +0.261 [+0.245, +0.276] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | Kelmarsh | +0.378 [+0.324, +0.443] beats | +0.345 [+0.304, +0.391] beats | +0.330 [+0.306, +0.356] beats | +0.239 [+0.209, +0.271] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | Penmanshiel | +0.385 [+0.301, +0.462] beats | +0.345 [+0.279, +0.408] beats | +0.328 [+0.277, +0.375] beats | +0.219 [+0.200, +0.238] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | farm average | +0.376 [+0.342, +0.410] beats | +0.345 [+0.318, +0.373] beats | +0.329 [+0.308, +0.348] beats | +0.240 [+0.227, +0.252] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | Hill of Towie | −0.009 [−0.064, +0.046] tie | −0.019 [−0.065, +0.026] tie | −0.006 [−0.054, +0.038] tie | +0.016 [−0.022, +0.054] tie |
| fine-tuned WindFM (B) vs fitted power curve | MAE | Kelmarsh | +0.023 [−0.129, +0.153] tie | −0.052 [−0.156, +0.042] tie | −0.079 [−0.171, −0.002] loses | −0.066 [−0.113, −0.013] loses |
| fine-tuned WindFM (B) vs fitted power curve | MAE | Penmanshiel | +0.027 [−0.171, +0.180] tie | −0.066 [−0.211, +0.056] tie | −0.077 [−0.182, +0.018] tie | −0.026 [−0.078, +0.025] tie |
| fine-tuned WindFM (B) vs fitted power curve | MAE | farm average | +0.012 [−0.070, +0.082] tie | −0.044 [−0.104, +0.013] tie | −0.051 [−0.100, −0.007] loses | −0.022 [−0.048, +0.005] tie |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | Hill of Towie | +0.228 [+0.188, +0.273] beats | +0.219 [+0.185, +0.255] beats | +0.226 [+0.191, +0.260] beats | +0.221 [+0.190, +0.252] beats |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | Kelmarsh | +0.245 [+0.128, +0.347] beats | +0.189 [+0.123, +0.254] beats | +0.163 [+0.097, +0.216] beats | +0.150 [+0.106, +0.194] beats |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | Penmanshiel | +0.249 [+0.077, +0.386] beats | +0.182 [+0.059, +0.288] beats | +0.173 [+0.088, +0.252] beats | +0.182 [+0.135, +0.227] beats |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | farm average | +0.240 [+0.171, +0.299] beats | +0.198 [+0.150, +0.242] beats | +0.190 [+0.153, +0.225] beats | +0.187 [+0.164, +0.210] beats |
| small transformer (C) vs fitted power curve | MAE | Hill of Towie | +0.009 [−0.029, +0.048] tie | −0.017 [−0.058, +0.027] tie | −0.013 [−0.050, +0.028] tie | −0.018 [−0.044, +0.007] tie |
| small transformer (C) vs fitted power curve | MAE | Kelmarsh | +0.056 [−0.022, +0.121] tie | +0.058 [+0.003, +0.111] beats | +0.061 [+0.015, +0.100] beats | +0.017 [−0.021, +0.055] tie |
| small transformer (C) vs fitted power curve | MAE | Penmanshiel | +0.073 [−0.068, +0.213] tie | +0.064 [−0.042, +0.167] tie | +0.057 [−0.029, +0.136] tie | −0.039 [−0.072, −0.008] loses |
| small transformer (C) vs fitted power curve | MAE | farm average | +0.043 [−0.013, +0.097] tie | +0.031 [−0.012, +0.076] tie | +0.032 [−0.005, +0.068] tie | −0.016 [−0.033, +0.003] tie |
| small transformer (C) vs fitted power curve | probabilistic score | Hill of Towie | +0.241 [+0.211, +0.274] beats | +0.214 [+0.180, +0.251] beats | +0.213 [+0.181, +0.249] beats | +0.184 [+0.161, +0.208] beats |
| small transformer (C) vs fitted power curve | probabilistic score | Kelmarsh | +0.290 [+0.235, +0.337] beats | +0.289 [+0.245, +0.326] beats | +0.278 [+0.241, +0.312] beats | +0.211 [+0.176, +0.245] beats |
| small transformer (C) vs fitted power curve | probabilistic score | Penmanshiel | +0.294 [+0.188, +0.405] beats | +0.290 [+0.205, +0.374] beats | +0.278 [+0.207, +0.342] beats | +0.160 [+0.133, +0.186] beats |
| small transformer (C) vs fitted power curve | probabilistic score | farm average | +0.272 [+0.228, +0.315] beats | +0.260 [+0.224, +0.296] beats | +0.253 [+0.223, +0.283] beats | +0.183 [+0.167, +0.199] beats |
| gradient boosting (A) vs library power curve | MAE | Hill of Towie | +0.141 [+0.104, +0.179] beats | +0.113 [+0.085, +0.143] beats | +0.097 [+0.073, +0.120] beats | +0.044 [+0.028, +0.060] beats |
| gradient boosting (A) vs library power curve | MAE | Kelmarsh | +0.320 [+0.189, +0.437] beats | +0.289 [+0.214, +0.360] beats | +0.275 [+0.205, +0.328] beats | +0.197 [+0.151, +0.243] beats |
| gradient boosting (A) vs library power curve | MAE | Penmanshiel | +0.368 [+0.128, +0.537] beats | +0.330 [+0.164, +0.459] beats | +0.335 [+0.218, +0.440] beats | +0.113 [+0.049, +0.171] beats |
| gradient boosting (A) vs library power curve | MAE | farm average | +0.278 [+0.182, +0.363] beats | +0.248 [+0.176, +0.317] beats | +0.242 [+0.190, +0.298] beats | +0.115 [+0.088, +0.143] beats |
| gradient boosting (A) vs library power curve | probabilistic score | Hill of Towie | +0.356 [+0.331, +0.380] beats | +0.335 [+0.317, +0.353] beats | +0.323 [+0.305, +0.340] beats | +0.264 [+0.250, +0.278] beats |
| gradient boosting (A) vs library power curve | probabilistic score | Kelmarsh | +0.480 [+0.375, +0.571] beats | +0.454 [+0.391, +0.512] beats | +0.435 [+0.376, +0.480] beats | +0.356 [+0.316, +0.394] beats |
| gradient boosting (A) vs library power curve | probabilistic score | Penmanshiel | +0.517 [+0.345, +0.635] beats | +0.495 [+0.377, +0.586] beats | +0.497 [+0.413, +0.569] beats | +0.311 [+0.260, +0.356] beats |
| gradient boosting (A) vs library power curve | probabilistic score | farm average | +0.452 [+0.384, +0.512] beats | +0.432 [+0.379, +0.481] beats | +0.424 [+0.384, +0.462] beats | +0.309 [+0.286, +0.330] beats |
| gradient boosting (A) vs gradient boosting without history | MAE | Hill of Towie | +0.016 [+0.000, +0.029] beats | +0.010 [−0.000, +0.019] tie | +0.010 [−0.003, +0.022] tie | +0.005 [−0.002, +0.015] tie |
| gradient boosting (A) vs gradient boosting without history | MAE | Kelmarsh | +0.038 [+0.004, +0.104] beats | +0.022 [+0.000, +0.064] beats | +0.018 [−0.000, +0.051] tie | +0.011 [+0.000, +0.031] beats |
| gradient boosting (A) vs gradient boosting without history | MAE | Penmanshiel | −0.002 [−0.015, +0.011] tie | +0.001 [−0.009, +0.011] tie | −0.001 [−0.007, +0.006] tie | +0.001 [−0.002, +0.004] tie |
| gradient boosting (A) vs gradient boosting without history | MAE | farm average | +0.016 [+0.004, +0.034] beats | +0.010 [+0.001, +0.021] beats | +0.008 [+0.000, +0.018] beats | +0.005 [+0.001, +0.011] beats |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | Hill of Towie | +0.026 [+0.005, +0.046] beats | +0.019 [+0.001, +0.035] beats | +0.019 [−0.002, +0.042] tie | +0.011 [−0.003, +0.030] tie |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | Kelmarsh | +0.034 [+0.001, +0.097] beats | +0.019 [−0.000, +0.060] tie | +0.016 [−0.000, +0.045] tie | +0.009 [−0.000, +0.027] tie |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | Penmanshiel | +0.008 [+0.002, +0.013] beats | +0.007 [+0.003, +0.011] beats | +0.006 [+0.002, +0.009] beats | +0.002 [+0.000, +0.004] beats |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | farm average | +0.022 [+0.009, +0.041] beats | +0.015 [+0.005, +0.026] beats | +0.013 [+0.003, +0.025] beats | +0.007 [+0.001, +0.015] beats |
| published WindFM vs persistence | MAE | Hill of Towie | +0.020 [−0.084, +0.111] tie | +0.108 [+0.035, +0.180] beats | +0.128 [+0.068, +0.189] beats | +0.167 [+0.095, +0.235] beats |
| published WindFM vs persistence | MAE | Kelmarsh | +0.056 [−0.108, +0.188] tie | −0.014 [−0.190, +0.149] tie | −0.033 [−0.239, +0.139] tie | +0.052 [−0.069, +0.173] tie |
| published WindFM vs persistence | MAE | Penmanshiel | −0.029 [−0.096, +0.042] tie | +0.012 [−0.119, +0.116] tie | +0.065 [−0.034, +0.161] tie | +0.083 [−0.013, +0.180] tie |
| published WindFM vs persistence | MAE | farm average | +0.013 [−0.052, +0.075] tie | +0.037 [−0.039, +0.103] tie | +0.059 [−0.014, +0.118] tie | +0.102 [+0.046, +0.157] beats |
| published WindFM vs persistence | probabilistic score | Hill of Towie | +0.271 [+0.195, +0.338] beats | +0.343 [+0.283, +0.398] beats | +0.356 [+0.304, +0.404] beats | +0.388 [+0.329, +0.440] beats |
| published WindFM vs persistence | probabilistic score | Kelmarsh | +0.293 [+0.161, +0.397] beats | +0.237 [+0.111, +0.353] beats | +0.219 [+0.076, +0.343] beats | +0.292 [+0.198, +0.385] beats |
| published WindFM vs persistence | probabilistic score | Penmanshiel | +0.207 [+0.132, +0.276] beats | +0.254 [+0.146, +0.342] beats | +0.289 [+0.207, +0.368] beats | +0.310 [+0.236, +0.389] beats |
| published WindFM vs persistence | probabilistic score | farm average | +0.254 [+0.200, +0.306] beats | +0.279 [+0.220, +0.330] beats | +0.292 [+0.237, +0.339] beats | +0.331 [+0.285, +0.375] beats |
| published WindFM vs fitted power curve | MAE | Hill of Towie | −0.404 [−0.614, −0.225] loses | −0.500 [−0.697, −0.327] loses | −0.463 [−0.640, −0.309] loses | −0.249 [−0.388, −0.115] loses |
| published WindFM vs fitted power curve | MAE | Kelmarsh | −0.794 [−1.115, −0.531] loses | −1.041 [−1.626, −0.670] loses | −1.043 [−1.732, −0.617] loses | −0.594 [−0.832, −0.376] loses |
| published WindFM vs fitted power curve | MAE | Penmanshiel | −0.876 [−1.409, −0.454] loses | −1.142 [−1.515, −0.811] loses | −1.038 [−1.314, −0.772] loses | −0.547 [−0.699, −0.412] loses |
| published WindFM vs fitted power curve | MAE | farm average | −0.669 [−0.876, −0.485] loses | −0.870 [−1.064, −0.686] loses | −0.823 [−1.031, −0.650] loses | −0.451 [−0.549, −0.355] loses |
| published WindFM vs fitted power curve | probabilistic score | Hill of Towie | −0.045 [−0.202, +0.086] tie | −0.105 [−0.251, +0.014] tie | −0.081 [−0.213, +0.029] tie | +0.083 [−0.014, +0.177] tie |
| published WindFM vs fitted power curve | probabilistic score | Kelmarsh | −0.345 [−0.569, −0.151] loses | −0.535 [−0.929, −0.275] loses | −0.544 [−1.021, −0.227] loses | −0.191 [−0.357, −0.038] loses |
| published WindFM vs fitted power curve | probabilistic score | Penmanshiel | −0.446 [−0.857, −0.109] loses | −0.617 [−0.926, −0.353] loses | −0.548 [−0.766, −0.336] loses | −0.164 [−0.278, −0.065] loses |
| published WindFM vs fitted power curve | probabilistic score | farm average | −0.262 [−0.420, −0.115] loses | −0.400 [−0.548, −0.264] loses | −0.371 [−0.523, −0.243] loses | −0.081 [−0.152, −0.011] loses |
| published WindFM vs library power curve | MAE | Hill of Towie | −0.429 [−0.671, −0.230] loses | −0.525 [−0.747, −0.338] loses | −0.476 [−0.680, −0.307] loses | −0.242 [−0.388, −0.103] loses |
| published WindFM vs library power curve | MAE | Kelmarsh | −0.500 [−0.874, −0.216] loses | −0.702 [−1.266, −0.344] loses | −0.723 [−1.418, −0.337] loses | −0.349 [−0.612, −0.126] loses |
| published WindFM vs library power curve | MAE | Penmanshiel | −0.473 [−0.938, −0.126] loses | −0.649 [−0.955, −0.413] loses | −0.527 [−0.720, −0.360] loses | −0.365 [−0.466, −0.276] loses |
| published WindFM vs library power curve | MAE | farm average | −0.466 [−0.670, −0.294] loses | −0.624 [−0.811, −0.464] loses | −0.564 [−0.748, −0.412] loses | −0.320 [−0.416, −0.229] loses |
| published WindFM vs library power curve | probabilistic score | Hill of Towie | −0.064 [−0.244, +0.083] tie | −0.124 [−0.289, +0.007] tie | −0.090 [−0.242, +0.033] tie | +0.088 [−0.016, +0.185] tie |
| published WindFM vs library power curve | probabilistic score | Kelmarsh | −0.125 [−0.368, +0.066] tie | −0.280 [−0.659, −0.034] loses | −0.302 [−0.791, −0.026] loses | −0.008 [−0.192, +0.150] tie |
| published WindFM vs library power curve | probabilistic score | Penmanshiel | −0.136 [−0.481, +0.138] tie | −0.245 [−0.497, −0.055] loses | −0.160 [−0.312, −0.024] loses | −0.027 [−0.106, +0.045] tie |
| published WindFM vs library power curve | probabilistic score | farm average | −0.108 [−0.255, +0.024] tie | −0.215 [−0.350, −0.095] loses | −0.176 [−0.309, −0.065] loses | +0.017 [−0.053, +0.083] tie |

- **A against the curves.** A beats the fitted power curve at
  every horizon, on the MAE (+0.178 at 24 h, +0.027 at 168 h; 95% intervals
  +0.129 to +0.228 and +0.012 to +0.042) and on the probabilistic score. It
  beats the library curve too, +0.278 (+0.182 to +0.363) at 24 h. Per farm it
  ties with the fitted curve at Penmanshiel at 168 h and beats it on the MAE
  everywhere else.
- **What history adds to A.** A beats A without history at every horizon, by a small margin: +0.016 (+0.004 to +0.034) at 24 h.
  At 72 h the interval's lower end is +0.000, so that verdict depends on the
  random draw of the resampling: with 100 other bootstrap seeds it held in
  only 22, and with 200,000 resamples it is a tie (post hoc, [Other
  checks](#other-checks)).
- **B and C against the fitted curve.** On the MAE, B ties with the curve at
  24 h (+0.012) and so does C (+0.043); B loses to it at 72 h. On the
  probabilistic score both beat it at every horizon: the curve gives a single
  value, whose probabilistic score is its MAE.
- **B against C.** B ties with C at 24 h (−0.033, −0.143 to +0.066) and loses
  to it at 48 and 72 h.
- **Published WindFM.** Reading only the measured history, published WindFM
  ties with persistence on the MAE at 24, 48 and 72 h and beats it at 168 h
  (+0.102). It loses to both curves on the MAE at every horizon (−0.669
  against the fitted curve, −0.466 against the library curve at 24 h). On the
  probabilistic score it beats persistence at every horizon and ties with the
  library curve at 24 h. B, WindFM fine-tuned with the forecast, beats its own
  published version by +0.408 (+0.349 to +0.469) at 24 h.

### Hill of Towie in 2025

The confirmation windows: Hill of Towie in 2025, a year no method had been
scored on. MAE / probabilistic score, % of rated power:

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| persistence | 20.9 / 20.9 | 24.8 / 24.8 | 26.4 / 26.4 | 28.7 / 28.7 |
| climatology (mean) | 23.5 / 23.5 | 23.3 / 23.3 | 23.3 / 23.3 | 23.0 / 23.0 |
| climatological distribution | 21.7 / 15.9 | 21.6 / 15.9 | 21.6 / 15.9 | 21.3 / 15.6 |
| blend | 19.0 / 19.0 | 20.9 / 20.9 | 21.6 / 21.6 | 22.4 / 22.4 |
| library power curve | 12.4 / 12.4 | 13.3 / 13.3 | 13.8 / 13.8 | 17.2 / 17.2 |
| fitted power curve | 12.7 / 12.7 | 13.4 / 13.4 | 13.9 / 13.9 | 17.1 / 17.1 |
| published WindFM | 19.3 / 14.2 | 20.8 / 15.3 | 21.7 / 16.0 | 22.6 / 16.8 |
| gradient boosting (A) | 10.9 / 8.3 | 11.5 / 8.7 | 12.1 / 9.1 | 16.1 / 12.6 |
| gradient boosting without history | 10.9 / 8.3 | 11.5 / 8.7 | 12.0 / 9.1 | 16.1 / 12.5 |
| fine-tuned WindFM (B) | 13.0 / 10.0 | 13.9 / 10.8 | 14.2 / 11.1 | 17.3 / 13.8 |
| small transformer (C) | 13.2 / 10.1 | 14.0 / 10.8 | 14.5 / 11.2 | 17.9 / 14.3 |
| gradient boosting, unseen farm | 12.5 / 9.8 | 13.2 / 10.3 | 13.5 / 10.6 | 16.8 / 13.6 |

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.189 [−0.260, −0.122] loses | −0.211 [−0.270, −0.161] loses | −0.179 [−0.224, −0.136] loses | −0.069 [−0.096, −0.042] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.212 [−0.286, −0.140] loses | −0.244 [−0.298, −0.195] loses | −0.211 [−0.250, −0.173] loses | −0.103 [−0.134, −0.071] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.208 [−0.271, −0.150] loses | −0.225 [−0.269, −0.185] loses | −0.201 [−0.234, −0.172] loses | −0.108 [−0.127, −0.090] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.222 [−0.281, −0.165] loses | −0.245 [−0.289, −0.208] loses | −0.225 [−0.254, −0.196] loses | −0.142 [−0.159, −0.125] loses |
| gradient boosting (A) vs fitted power curve | MAE | +0.143 [+0.106, +0.186] beats | +0.144 [+0.112, +0.180] beats | +0.131 [+0.101, +0.161] beats | +0.055 [+0.038, +0.074] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.349 [+0.321, +0.381] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.321, +0.362] beats | +0.265 [+0.252, +0.281] beats |
| gradient boosting (A) vs library power curve | MAE | +0.125 [+0.092, +0.161] beats | +0.137 [+0.108, +0.169] beats | +0.124 [+0.098, +0.152] beats | +0.059 [+0.042, +0.078] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.335 [+0.309, +0.363] beats | +0.346 [+0.324, +0.370] beats | +0.336 [+0.318, +0.355] beats | +0.268 [+0.254, +0.283] beats |
| gradient boosting (A) vs blend | MAE | +0.428 [+0.373, +0.485] beats | +0.452 [+0.401, +0.508] beats | +0.443 [+0.393, +0.491] beats | +0.278 [+0.230, +0.330] beats |
| gradient boosting (A) vs blend | probabilistic score | +0.565 [+0.524, +0.608] beats | +0.585 [+0.548, +0.626] beats | +0.577 [+0.542, +0.613] beats | +0.439 [+0.404, +0.476] beats |
| gradient boosting (A) vs climatological distribution | MAE | +0.497 [+0.432, +0.559] beats | +0.471 [+0.407, +0.532] beats | +0.442 [+0.380, +0.498] beats | +0.240 [+0.180, +0.301] beats |
| gradient boosting (A) vs climatological distribution | probabilistic score | +0.480 [+0.413, +0.541] beats | +0.453 [+0.391, +0.512] beats | +0.423 [+0.365, +0.477] beats | +0.197 [+0.143, +0.250] beats |
| gradient boosting (A) vs climatology (mean) | MAE | +0.536 [+0.468, +0.601] beats | +0.507 [+0.443, +0.570] beats | +0.482 [+0.424, +0.537] beats | +0.299 [+0.243, +0.357] beats |
| gradient boosting (A) vs climatology (mean) | probabilistic score | +0.647 [+0.597, +0.696] beats | +0.627 [+0.579, +0.673] beats | +0.607 [+0.565, +0.648] beats | +0.455 [+0.415, +0.497] beats |
| gradient boosting (A) vs persistence | MAE | +0.478 [+0.428, +0.523] beats | +0.538 [+0.502, +0.573] beats | +0.544 [+0.512, +0.573] beats | +0.438 [+0.402, +0.476] beats |
| gradient boosting (A) vs persistence | probabilistic score | +0.604 [+0.566, +0.637] beats | +0.650 [+0.624, +0.676] beats | +0.654 [+0.631, +0.675] beats | +0.563 [+0.536, +0.591] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | −0.018 [−0.076, +0.037] tie | −0.036 [−0.075, +0.008] tie | −0.024 [−0.051, +0.007] tie | −0.011 [−0.040, +0.020] tie |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.211 [+0.162, +0.260] beats | +0.193 [+0.160, +0.232] beats | +0.202 [+0.180, +0.230] beats | +0.190 [+0.163, +0.218] beats |
| fine-tuned WindFM (B) vs library power curve | MAE | −0.040 [−0.096, +0.014] tie | −0.045 [−0.084, +0.000] tie | −0.032 [−0.061, +0.003] tie | −0.006 [−0.032, +0.022] tie |
| fine-tuned WindFM (B) vs library power curve | probabilistic score | +0.194 [+0.149, +0.242] beats | +0.187 [+0.153, +0.225] beats | +0.196 [+0.173, +0.225] beats | +0.193 [+0.170, +0.220] beats |
| fine-tuned WindFM (B) vs blend | MAE | +0.319 [+0.255, +0.391] beats | +0.337 [+0.280, +0.399] beats | +0.343 [+0.296, +0.394] beats | +0.228 [+0.176, +0.286] beats |
| fine-tuned WindFM (B) vs blend | probabilistic score | +0.473 [+0.419, +0.531] beats | +0.484 [+0.437, +0.533] beats | +0.488 [+0.450, +0.528] beats | +0.381 [+0.338, +0.428] beats |
| fine-tuned WindFM (B) vs climatological distribution | MAE | +0.402 [+0.318, +0.482] beats | +0.359 [+0.288, +0.430] beats | +0.342 [+0.282, +0.402] beats | +0.188 [+0.129, +0.244] beats |
| fine-tuned WindFM (B) vs climatological distribution | probabilistic score | +0.369 [+0.278, +0.457] beats | +0.320 [+0.243, +0.396] beats | +0.302 [+0.241, +0.362] beats | +0.115 [+0.055, +0.172] beats |
| fine-tuned WindFM (B) vs climatology (mean) | MAE | +0.448 [+0.367, +0.527] beats | +0.403 [+0.334, +0.473] beats | +0.389 [+0.331, +0.449] beats | +0.250 [+0.191, +0.314] beats |
| fine-tuned WindFM (B) vs climatology (mean) | probabilistic score | +0.572 [+0.507, +0.636] beats | +0.535 [+0.479, +0.592] beats | +0.524 [+0.477, +0.571] beats | +0.399 [+0.351, +0.450] beats |
| fine-tuned WindFM (B) vs persistence | MAE | +0.380 [+0.331, +0.424] beats | +0.440 [+0.402, +0.475] beats | +0.462 [+0.432, +0.492] beats | +0.399 [+0.358, +0.439] beats |
| fine-tuned WindFM (B) vs persistence | probabilistic score | +0.519 [+0.480, +0.556] beats | +0.564 [+0.534, +0.592] beats | +0.581 [+0.557, +0.604] beats | +0.518 [+0.484, +0.552] beats |
| small transformer (C) vs fitted power curve | MAE | −0.034 [−0.076, +0.006] tie | −0.048 [−0.081, −0.018] loses | −0.044 [−0.070, −0.017] loses | −0.048 [−0.066, −0.025] loses |
| small transformer (C) vs fitted power curve | probabilistic score | +0.205 [+0.171, +0.240] beats | +0.192 [+0.165, +0.220] beats | +0.192 [+0.170, +0.215] beats | +0.161 [+0.144, +0.180] beats |
| small transformer (C) vs library power curve | MAE | −0.057 [−0.107, −0.013] loses | −0.057 [−0.088, −0.028] loses | −0.052 [−0.077, −0.026] loses | −0.043 [−0.062, −0.020] loses |
| small transformer (C) vs library power curve | probabilistic score | +0.188 [+0.149, +0.224] beats | +0.186 [+0.159, +0.214] beats | +0.186 [+0.164, +0.211] beats | +0.165 [+0.148, +0.184] beats |
| small transformer (C) vs blend | MAE | +0.309 [+0.245, +0.375] beats | +0.330 [+0.272, +0.389] beats | +0.331 [+0.273, +0.390] beats | +0.200 [+0.147, +0.256] beats |
| small transformer (C) vs blend | probabilistic score | +0.469 [+0.416, +0.522] beats | +0.483 [+0.437, +0.532] beats | +0.482 [+0.437, +0.529] beats | +0.359 [+0.318, +0.401] beats |
| small transformer (C) vs climatological distribution | MAE | +0.393 [+0.314, +0.465] beats | +0.352 [+0.282, +0.422] beats | +0.329 [+0.260, +0.397] beats | +0.158 [+0.095, +0.222] beats |
| small transformer (C) vs climatological distribution | probabilistic score | +0.364 [+0.279, +0.441] beats | +0.319 [+0.244, +0.394] beats | +0.294 [+0.222, +0.364] beats | +0.083 [+0.024, +0.144] beats |
| small transformer (C) vs climatology (mean) | MAE | +0.440 [+0.364, +0.513] beats | +0.396 [+0.325, +0.467] beats | +0.377 [+0.309, +0.444] beats | +0.223 [+0.165, +0.285] beats |
| small transformer (C) vs climatology (mean) | probabilistic score | +0.569 [+0.506, +0.628] beats | +0.535 [+0.477, +0.592] beats | +0.518 [+0.465, +0.572] beats | +0.378 [+0.331, +0.426] beats |
| small transformer (C) vs persistence | MAE | +0.370 [+0.315, +0.420] beats | +0.434 [+0.391, +0.477] beats | +0.452 [+0.414, +0.490] beats | +0.377 [+0.335, +0.420] beats |
| small transformer (C) vs persistence | probabilistic score | +0.516 [+0.473, +0.554] beats | +0.564 [+0.531, +0.596] beats | +0.576 [+0.546, +0.606] beats | +0.501 [+0.468, +0.535] beats |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | +0.015 [−0.032, +0.066] tie | +0.011 [−0.029, +0.056] tie | +0.019 [−0.014, +0.049] tie | +0.035 [+0.013, +0.061] beats |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | +0.008 [−0.046, +0.060] tie | +0.001 [−0.043, +0.050] tie | +0.012 [−0.020, +0.042] tie | +0.034 [+0.010, +0.060] beats |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.004 [−0.002, +0.010] tie | +0.002 [−0.003, +0.006] tie | −0.000 [−0.003, +0.002] tie | −0.000 [−0.003, +0.002] tie |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.001 [−0.007, +0.008] tie | −0.000 [−0.007, +0.006] tie | −0.001 [−0.003, +0.002] tie | −0.001 [−0.003, +0.002] tie |
| fitted power curve vs library power curve | MAE | −0.021 [−0.051, +0.001] tie | −0.008 [−0.029, +0.010] tie | −0.008 [−0.022, +0.006] tie | +0.005 [−0.002, +0.011] tie |
| fitted power curve vs library power curve | probabilistic score | −0.021 [−0.051, +0.001] tie | −0.008 [−0.029, +0.010] tie | −0.008 [−0.022, +0.006] tie | +0.005 [−0.002, +0.011] tie |
| fitted power curve vs persistence | MAE | +0.391 [+0.337, +0.443] beats | +0.460 [+0.413, +0.502] beats | +0.475 [+0.439, +0.508] beats | +0.405 [+0.366, +0.442] beats |
| fitted power curve vs persistence | probabilistic score | +0.391 [+0.337, +0.443] beats | +0.460 [+0.413, +0.502] beats | +0.475 [+0.439, +0.508] beats | +0.405 [+0.366, +0.442] beats |
| library power curve vs persistence | MAE | +0.404 [+0.346, +0.459] beats | +0.464 [+0.418, +0.507] beats | +0.479 [+0.443, +0.511] beats | +0.403 [+0.365, +0.440] beats |
| library power curve vs persistence | probabilistic score | +0.404 [+0.346, +0.459] beats | +0.464 [+0.418, +0.507] beats | +0.479 [+0.443, +0.511] beats | +0.403 [+0.365, +0.440] beats |
| fine-tuned WindFM (B) vs published WindFM | MAE | +0.330 [+0.282, +0.379] beats | +0.334 [+0.276, +0.390] beats | +0.345 [+0.290, +0.395] beats | +0.238 [+0.180, +0.296] beats |
| fine-tuned WindFM (B) vs published WindFM | probabilistic score | +0.294 [+0.240, +0.352] beats | +0.295 [+0.235, +0.352] beats | +0.308 [+0.256, +0.356] beats | +0.177 [+0.114, +0.237] beats |
| published WindFM vs persistence | MAE | +0.074 [+0.008, +0.139] beats | +0.160 [+0.079, +0.233] beats | +0.178 [+0.098, +0.250] beats | +0.212 [+0.142, +0.277] beats |
| published WindFM vs persistence | probabilistic score | +0.319 [+0.269, +0.363] beats | +0.382 [+0.328, +0.430] beats | +0.394 [+0.340, +0.442] beats | +0.415 [+0.361, +0.465] beats |
| published WindFM vs blend | MAE | −0.016 [−0.066, +0.047] tie | +0.005 [−0.044, +0.060] tie | −0.003 [−0.055, +0.055] tie | −0.013 [−0.068, +0.055] tie |
| published WindFM vs blend | probabilistic score | +0.253 [+0.221, +0.292] beats | +0.268 [+0.240, +0.303] beats | +0.260 [+0.229, +0.300] beats | +0.248 [+0.206, +0.298] beats |
| published WindFM vs climatology (mean) | MAE | +0.177 [+0.101, +0.257] beats | +0.104 [+0.043, +0.172] beats | +0.067 [+0.006, +0.137] beats | +0.017 [−0.045, +0.093] tie |
| published WindFM vs climatology (mean) | probabilistic score | +0.394 [+0.343, +0.446] beats | +0.341 [+0.301, +0.389] beats | +0.312 [+0.272, +0.361] beats | +0.270 [+0.226, +0.324] beats |
| published WindFM vs climatological distribution | MAE | +0.108 [+0.034, +0.182] beats | +0.037 [−0.021, +0.099] tie | −0.005 [−0.055, +0.053] tie | −0.065 [−0.129, −0.007] loses |
| published WindFM vs climatological distribution | probabilistic score | +0.106 [+0.038, +0.177] beats | +0.036 [−0.019, +0.096] tie | −0.009 [−0.058, +0.050] tie | −0.075 [−0.136, −0.013] loses |
| published WindFM vs fitted power curve | MAE | −0.520 [−0.635, −0.415] loses | −0.556 [−0.686, −0.431] loses | −0.564 [−0.701, −0.421] loses | −0.326 [−0.445, −0.221] loses |
| published WindFM vs fitted power curve | probabilistic score | −0.118 [−0.203, −0.045] loses | −0.144 [−0.234, −0.061] loses | −0.154 [−0.246, −0.060] loses | +0.016 [−0.069, +0.091] tie |
| published WindFM vs library power curve | MAE | −0.552 [−0.697, −0.432] loses | −0.569 [−0.715, −0.429] loses | −0.577 [−0.718, −0.428] loses | −0.320 [−0.441, −0.216] loses |
| published WindFM vs library power curve | probabilistic score | −0.142 [−0.249, −0.057] loses | −0.153 [−0.257, −0.059] loses | −0.163 [−0.258, −0.066] loses | +0.020 [−0.067, +0.096] tie |
| gradient boosting, unseen farm vs library power curve | MAE | −0.007 [−0.040, +0.017] tie | +0.007 [−0.014, +0.023] tie | +0.018 [+0.001, +0.034] beats | +0.022 [+0.011, +0.035] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | +0.214 [+0.192, +0.233] beats | +0.224 [+0.206, +0.239] beats | +0.229 [+0.214, +0.244] beats | +0.207 [+0.194, +0.221] beats |

The protocol's confirmation rule asks whether the chosen method, A, loses to
the method it replaced, the fitted curve, on the 24 h MAE at Hill of Towie in
2025. It beats it: +0.143 (+0.106 to +0.186). The 2024 result held. B and C
lose to A at every horizon on both scores, as in 2024 (B −0.189, C −0.208 at
24 h). In 2025 the two curves tie at every horizon, C loses to the library
curve on the MAE at every horizon and B ties with C at 24 h.

### The daily test sets

The daily test sets, the secondary dense grids of the protocol's second
amendment, have one window a day per turbine at 00 UTC: 7,633 windows in 2024 (5,397, 1,175, 1,061) and 5,804 at
Hill of Towie in 2025. They are more windows of the same two years, not
independent ones, and published WindFM was not run on them. 2024, per farm
and horizon, MAE / probabilistic score:

| Method | Farm | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| persistence | Hill of Towie | 19.1 / 19.1 | 22.4 / 22.4 | 23.5 / 23.5 | 25.2 / 25.2 |
| persistence | Kelmarsh | 15.7 / 15.7 | 18.6 / 18.6 | 20.3 / 20.3 | 23.7 / 23.7 |
| persistence | Penmanshiel | 21.3 / 21.3 | 25.7 / 25.7 | 27.3 / 27.3 | 29.2 / 29.2 |
| persistence | farm average | 18.7 / 18.7 | 22.3 / 22.3 | 23.7 / 23.7 | 26.1 / 26.1 |
| climatology (mean) | Hill of Towie | 21.7 / 21.7 | 21.7 / 21.7 | 21.7 / 21.7 | 21.8 / 21.8 |
| climatology (mean) | Kelmarsh | 23.8 / 23.8 | 23.8 / 23.8 | 23.7 / 23.7 | 23.6 / 23.6 |
| climatology (mean) | Penmanshiel | 27.1 / 27.1 | 27.1 / 27.1 | 27.1 / 27.1 | 27.1 / 27.1 |
| climatology (mean) | farm average | 24.2 / 24.2 | 24.2 / 24.2 | 24.2 / 24.2 | 24.2 / 24.2 |
| climatological distribution | Hill of Towie | 20.5 / 15.1 | 20.5 / 15.1 | 20.5 / 15.1 | 20.5 / 15.1 |
| climatological distribution | Kelmarsh | 21.6 / 15.9 | 21.5 / 15.9 | 21.3 / 15.8 | 21.2 / 15.6 |
| climatological distribution | Penmanshiel | 24.6 / 17.8 | 24.7 / 17.8 | 24.7 / 17.8 | 25.0 / 18.0 |
| climatological distribution | farm average | 22.2 / 16.3 | 22.2 / 16.3 | 22.2 / 16.2 | 22.2 / 16.2 |
| blend | Hill of Towie | 17.8 / 17.8 | 19.6 / 19.6 | 20.2 / 20.2 | 21.0 / 21.0 |
| blend | Kelmarsh | 16.7 / 16.7 | 18.9 / 18.9 | 20.0 / 20.0 | 21.7 / 21.7 |
| blend | Penmanshiel | 21.2 / 21.2 | 23.8 / 23.8 | 24.8 / 24.8 | 25.9 / 25.9 |
| blend | farm average | 18.6 / 18.6 | 20.8 / 20.8 | 21.7 / 21.7 | 22.9 / 22.9 |
| library power curve | Hill of Towie | 12.6 / 12.6 | 12.9 / 12.9 | 13.7 / 13.7 | 16.9 / 16.9 |
| library power curve | Kelmarsh | 12.3 / 12.3 | 12.5 / 12.5 | 12.9 / 12.9 | 16.7 / 16.7 |
| library power curve | Penmanshiel | 15.7 / 15.7 | 16.0 / 16.0 | 16.5 / 16.5 | 19.5 / 19.5 |
| library power curve | farm average | 13.5 / 13.5 | 13.8 / 13.8 | 14.4 / 14.4 | 17.7 / 17.7 |
| fitted power curve | Hill of Towie | 12.6 / 12.6 | 13.0 / 13.0 | 13.7 / 13.7 | 16.8 / 16.8 |
| fitted power curve | Kelmarsh | 9.0 / 9.0 | 9.4 / 9.4 | 9.9 / 9.9 | 13.3 / 13.3 |
| fitted power curve | Penmanshiel | 11.2 / 11.2 | 11.8 / 11.8 | 12.6 / 12.6 | 17.3 / 17.3 |
| fitted power curve | farm average | 11.0 / 11.0 | 11.4 / 11.4 | 12.1 / 12.1 | 15.8 / 15.8 |
| gradient boosting (A) | Hill of Towie | 10.9 / 8.1 | 11.4 / 8.6 | 12.3 / 9.2 | 16.0 / 12.4 |
| gradient boosting (A) | Kelmarsh | 7.7 / 5.9 | 8.1 / 6.2 | 8.7 / 6.7 | 12.6 / 10.0 |
| gradient boosting (A) | Penmanshiel | 9.7 / 7.3 | 10.5 / 7.9 | 11.6 / 8.8 | 17.3 / 13.5 |
| gradient boosting (A) | farm average | 9.4 / 7.1 | 10.0 / 7.6 | 10.9 / 8.2 | 15.3 / 12.0 |
| gradient boosting without history | Hill of Towie | 11.0 / 8.3 | 11.5 / 8.7 | 12.3 / 9.4 | 16.1 / 12.5 |
| gradient boosting without history | Kelmarsh | 7.8 / 6.0 | 8.2 / 6.3 | 8.8 / 6.8 | 12.6 / 10.1 |
| gradient boosting without history | Penmanshiel | 9.7 / 7.3 | 10.5 / 8.0 | 11.6 / 8.8 | 17.4 / 13.6 |
| gradient boosting without history | farm average | 9.5 / 7.2 | 10.1 / 7.6 | 10.9 / 8.3 | 15.4 / 12.0 |
| fine-tuned WindFM (B) | Hill of Towie | 12.6 / 9.7 | 13.1 / 10.1 | 13.7 / 10.6 | 16.5 / 13.1 |
| fine-tuned WindFM (B) | Kelmarsh | 9.6 / 7.3 | 10.1 / 7.7 | 10.7 / 8.2 | 14.0 / 11.1 |
| fine-tuned WindFM (B) | Penmanshiel | 11.8 / 9.0 | 12.6 / 9.6 | 13.4 / 10.3 | 17.9 / 14.3 |
| fine-tuned WindFM (B) | farm average | 11.3 / 8.7 | 11.9 / 9.1 | 12.6 / 9.7 | 16.1 / 12.8 |
| small transformer (C) | Hill of Towie | 12.0 / 9.2 | 12.5 / 9.7 | 13.3 / 10.3 | 16.7 / 13.3 |
| small transformer (C) | Kelmarsh | 8.4 / 6.4 | 8.7 / 6.6 | 9.3 / 7.1 | 13.0 / 10.4 |
| small transformer (C) | Penmanshiel | 10.5 / 7.9 | 11.2 / 8.5 | 12.2 / 9.4 | 17.8 / 14.4 |
| small transformer (C) | farm average | 10.3 / 7.8 | 10.8 / 8.3 | 11.6 / 8.9 | 15.8 / 12.7 |

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.202 [−0.243, −0.163] loses | −0.191 [−0.228, −0.155] loses | −0.161 [−0.197, −0.129] loses | −0.053 [−0.075, −0.030] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.223 [−0.261, −0.189] loses | −0.210 [−0.244, −0.177] loses | −0.178 [−0.209, −0.150] loses | −0.071 [−0.090, −0.053] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.095 [−0.116, −0.075] loses | −0.081 [−0.099, −0.064] loses | −0.068 [−0.082, −0.053] loses | −0.033 [−0.042, −0.022] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.103 [−0.123, −0.083] loses | −0.093 [−0.110, −0.076] loses | −0.085 [−0.100, −0.070] loses | −0.063 [−0.072, −0.052] loses |
| gradient boosting (A) vs fitted power curve | MAE | +0.141 [+0.120, +0.162] beats | +0.121 [+0.100, +0.140] beats | +0.101 [+0.083, +0.119] beats | +0.030 [+0.017, +0.042] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.353 [+0.340, +0.367] beats | +0.336 [+0.323, +0.350] beats | +0.318 [+0.305, +0.330] beats | +0.242 [+0.233, +0.251] beats |
| gradient boosting (A) vs library power curve | MAE | +0.303 [+0.262, +0.342] beats | +0.275 [+0.238, +0.311] beats | +0.245 [+0.212, +0.278] beats | +0.135 [+0.106, +0.164] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.476 [+0.446, +0.504] beats | +0.453 [+0.426, +0.478] beats | +0.427 [+0.403, +0.451] beats | +0.324 [+0.303, +0.346] beats |
| gradient boosting (A) vs blend | MAE | +0.493 [+0.459, +0.526] beats | +0.518 [+0.486, +0.549] beats | +0.499 [+0.467, +0.530] beats | +0.331 [+0.291, +0.368] beats |
| gradient boosting (A) vs blend | probabilistic score | +0.618 [+0.594, +0.642] beats | +0.636 [+0.613, +0.658] beats | +0.620 [+0.597, +0.642] beats | +0.477 [+0.447, +0.507] beats |
| gradient boosting (A) vs climatological distribution | MAE | +0.577 [+0.537, +0.611] beats | +0.549 [+0.508, +0.586] beats | +0.510 [+0.470, +0.548] beats | +0.310 [+0.263, +0.355] beats |
| gradient boosting (A) vs climatological distribution | probabilistic score | +0.565 [+0.531, +0.597] beats | +0.535 [+0.499, +0.569] beats | +0.493 [+0.455, +0.527] beats | +0.263 [+0.218, +0.306] beats |
| gradient boosting (A) vs climatology (mean) | MAE | +0.611 [+0.582, +0.641] beats | +0.586 [+0.556, +0.618] beats | +0.551 [+0.519, +0.583] beats | +0.367 [+0.327, +0.404] beats |
| gradient boosting (A) vs climatology (mean) | probabilistic score | +0.707 [+0.686, +0.729] beats | +0.688 [+0.666, +0.711] beats | +0.659 [+0.636, +0.682] beats | +0.505 [+0.474, +0.534] beats |
| gradient boosting (A) vs persistence | MAE | +0.496 [+0.460, +0.529] beats | +0.550 [+0.518, +0.581] beats | +0.542 [+0.509, +0.572] beats | +0.412 [+0.373, +0.448] beats |
| gradient boosting (A) vs persistence | probabilistic score | +0.620 [+0.594, +0.644] beats | +0.661 [+0.637, +0.683] beats | +0.652 [+0.628, +0.674] beats | +0.541 [+0.511, +0.569] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | −0.033 [−0.061, −0.005] loses | −0.047 [−0.072, −0.022] loses | −0.044 [−0.068, −0.020] loses | −0.021 [−0.040, −0.001] loses |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.209 [+0.187, +0.230] beats | +0.197 [+0.177, +0.217] beats | +0.196 [+0.177, +0.215] beats | +0.188 [+0.172, +0.205] beats |
| fine-tuned WindFM (B) vs library power curve | MAE | +0.163 [+0.126, +0.198] beats | +0.136 [+0.103, +0.169] beats | +0.124 [+0.093, +0.153] beats | +0.090 [+0.061, +0.119] beats |
| fine-tuned WindFM (B) vs library power curve | probabilistic score | +0.359 [+0.331, +0.387] beats | +0.337 [+0.311, +0.363] beats | +0.325 [+0.301, +0.349] beats | +0.276 [+0.253, +0.299] beats |
| fine-tuned WindFM (B) vs blend | MAE | +0.390 [+0.360, +0.421] beats | +0.427 [+0.395, +0.460] beats | +0.419 [+0.386, +0.452] beats | +0.295 [+0.255, +0.335] beats |
| fine-tuned WindFM (B) vs blend | probabilistic score | +0.533 [+0.510, +0.556] beats | +0.560 [+0.535, +0.585] beats | +0.552 [+0.526, +0.578] beats | +0.440 [+0.406, +0.472] beats |
| fine-tuned WindFM (B) vs climatological distribution | MAE | +0.491 [+0.453, +0.527] beats | +0.464 [+0.423, +0.501] beats | +0.432 [+0.391, +0.470] beats | +0.274 [+0.229, +0.316] beats |
| fine-tuned WindFM (B) vs climatological distribution | probabilistic score | +0.467 [+0.433, +0.503] beats | +0.438 [+0.398, +0.475] beats | +0.402 [+0.362, +0.440] beats | +0.211 [+0.164, +0.256] beats |
| fine-tuned WindFM (B) vs climatology (mean) | MAE | +0.532 [+0.502, +0.564] beats | +0.508 [+0.475, +0.542] beats | +0.479 [+0.445, +0.514] beats | +0.334 [+0.292, +0.374] beats |
| fine-tuned WindFM (B) vs climatology (mean) | probabilistic score | +0.642 [+0.618, +0.666] beats | +0.622 [+0.597, +0.649] beats | +0.599 [+0.573, +0.626] beats | +0.470 [+0.436, +0.503] beats |
| fine-tuned WindFM (B) vs persistence | MAE | +0.394 [+0.360, +0.425] beats | +0.464 [+0.432, +0.494] beats | +0.468 [+0.438, +0.497] beats | +0.381 [+0.344, +0.417] beats |
| fine-tuned WindFM (B) vs persistence | probabilistic score | +0.536 [+0.509, +0.560] beats | +0.589 [+0.564, +0.613] beats | +0.590 [+0.567, +0.613] beats | +0.508 [+0.477, +0.537] beats |
| small transformer (C) vs fitted power curve | MAE | +0.059 [+0.029, +0.089] beats | +0.050 [+0.022, +0.077] beats | +0.040 [+0.016, +0.064] beats | −0.002 [−0.017, +0.014] tie |
| small transformer (C) vs fitted power curve | probabilistic score | +0.287 [+0.263, +0.310] beats | +0.275 [+0.253, +0.297] beats | +0.259 [+0.239, +0.280] beats | +0.195 [+0.182, +0.208] beats |
| small transformer (C) vs library power curve | MAE | +0.237 [+0.191, +0.284] beats | +0.216 [+0.173, +0.259] beats | +0.194 [+0.155, +0.234] beats | +0.107 [+0.075, +0.138] beats |
| small transformer (C) vs library power curve | probabilistic score | +0.421 [+0.386, +0.457] beats | +0.402 [+0.368, +0.435] beats | +0.378 [+0.347, +0.409] beats | +0.282 [+0.257, +0.307] beats |
| small transformer (C) vs blend | MAE | +0.445 [+0.405, +0.483] beats | +0.479 [+0.444, +0.514] beats | +0.465 [+0.430, +0.499] beats | +0.309 [+0.268, +0.347] beats |
| small transformer (C) vs blend | probabilistic score | +0.579 [+0.549, +0.609] beats | +0.603 [+0.574, +0.630] beats | +0.588 [+0.559, +0.615] beats | +0.444 [+0.411, +0.476] beats |
| small transformer (C) vs climatological distribution | MAE | +0.536 [+0.494, +0.576] beats | +0.513 [+0.469, +0.553] beats | +0.477 [+0.433, +0.518] beats | +0.288 [+0.239, +0.333] beats |
| small transformer (C) vs climatological distribution | probabilistic score | +0.520 [+0.479, +0.558] beats | +0.492 [+0.450, +0.532] beats | +0.449 [+0.406, +0.490] beats | +0.217 [+0.170, +0.263] beats |
| small transformer (C) vs climatology (mean) | MAE | +0.574 [+0.542, +0.607] beats | +0.553 [+0.520, +0.587] beats | +0.521 [+0.487, +0.554] beats | +0.346 [+0.305, +0.384] beats |
| small transformer (C) vs climatology (mean) | probabilistic score | +0.677 [+0.652, +0.703] beats | +0.659 [+0.633, +0.686] beats | +0.630 [+0.603, +0.657] beats | +0.474 [+0.441, +0.506] beats |
| small transformer (C) vs persistence | MAE | +0.448 [+0.406, +0.487] beats | +0.514 [+0.478, +0.549] beats | +0.510 [+0.475, +0.544] beats | +0.393 [+0.353, +0.430] beats |
| small transformer (C) vs persistence | probabilistic score | +0.581 [+0.549, +0.612] beats | +0.629 [+0.601, +0.657] beats | +0.622 [+0.595, +0.649] beats | +0.512 [+0.479, +0.542] beats |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | −0.098 [−0.136, −0.061] loses | −0.102 [−0.138, −0.066] loses | −0.087 [−0.122, −0.056] loses | −0.019 [−0.039, +0.000] tie |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | −0.109 [−0.149, −0.070] loses | −0.107 [−0.145, −0.071] loses | −0.085 [−0.121, −0.054] loses | −0.008 [−0.028, +0.011] tie |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.011 [+0.006, +0.016] beats | +0.006 [+0.003, +0.010] beats | +0.005 [+0.001, +0.009] beats | +0.004 [+0.002, +0.007] beats |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.016 [+0.008, +0.024] beats | +0.011 [+0.005, +0.017] beats | +0.009 [+0.003, +0.014] beats | +0.006 [+0.003, +0.009] beats |
| fitted power curve vs library power curve | MAE | +0.189 [+0.156, +0.222] beats | +0.175 [+0.144, +0.204] beats | +0.160 [+0.130, +0.189] beats | +0.109 [+0.081, +0.133] beats |
| fitted power curve vs library power curve | probabilistic score | +0.189 [+0.156, +0.222] beats | +0.175 [+0.144, +0.204] beats | +0.160 [+0.130, +0.189] beats | +0.109 [+0.081, +0.133] beats |
| fitted power curve vs persistence | MAE | +0.413 [+0.376, +0.445] beats | +0.488 [+0.456, +0.517] beats | +0.490 [+0.458, +0.519] beats | +0.394 [+0.358, +0.428] beats |
| fitted power curve vs persistence | probabilistic score | +0.413 [+0.376, +0.445] beats | +0.488 [+0.456, +0.517] beats | +0.490 [+0.458, +0.519] beats | +0.394 [+0.358, +0.428] beats |
| library power curve vs persistence | MAE | +0.276 [+0.230, +0.314] beats | +0.380 [+0.341, +0.414] beats | +0.393 [+0.354, +0.427] beats | +0.320 [+0.274, +0.365] beats |
| library power curve vs persistence | probabilistic score | +0.276 [+0.230, +0.314] beats | +0.380 [+0.341, +0.414] beats | +0.393 [+0.354, +0.427] beats | +0.320 [+0.274, +0.365] beats |

2025 at Hill of Towie:

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| persistence | 19.1 / 19.1 | 22.7 / 22.7 | 24.5 / 24.5 | 27.1 / 27.1 |
| climatology (mean) | 23.1 / 23.1 | 23.0 / 23.0 | 23.0 / 23.0 | 22.9 / 22.9 |
| climatological distribution | 21.3 / 15.7 | 21.3 / 15.7 | 21.3 / 15.6 | 21.1 / 15.5 |
| blend | 18.5 / 18.5 | 20.4 / 20.4 | 21.2 / 21.2 | 22.1 / 22.1 |
| library power curve | 12.1 / 12.1 | 12.7 / 12.7 | 13.3 / 13.3 | 16.7 / 16.7 |
| fitted power curve | 12.3 / 12.3 | 12.8 / 12.8 | 13.5 / 13.5 | 16.7 / 16.7 |
| gradient boosting (A) | 10.2 / 7.7 | 11.0 / 8.3 | 11.8 / 8.9 | 15.8 / 12.3 |
| gradient boosting without history | 10.3 / 7.8 | 11.0 / 8.4 | 11.8 / 8.9 | 15.8 / 12.3 |
| fine-tuned WindFM (B) | 12.7 / 9.8 | 13.5 / 10.4 | 14.1 / 10.9 | 17.0 / 13.6 |
| small transformer (C) | 12.0 / 9.1 | 12.7 / 9.7 | 13.4 / 10.3 | 17.1 / 13.6 |
| gradient boosting, unseen farm | 12.0 / 9.3 | 12.5 / 9.8 | 13.1 / 10.3 | 16.3 / 13.2 |

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.247 [−0.298, −0.193] loses | −0.230 [−0.280, −0.184] loses | −0.197 [−0.239, −0.157] loses | −0.077 [−0.109, −0.042] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.271 [−0.322, −0.217] loses | −0.254 [−0.300, −0.213] loses | −0.223 [−0.260, −0.190] loses | −0.104 [−0.140, −0.068] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.176 [−0.216, −0.146] loses | −0.151 [−0.185, −0.123] loses | −0.135 [−0.162, −0.111] loses | −0.078 [−0.091, −0.065] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.184 [−0.222, −0.151] loses | −0.162 [−0.195, −0.134] loses | −0.151 [−0.177, −0.127] loses | −0.105 [−0.119, −0.091] loses |
| gradient boosting (A) vs fitted power curve | MAE | +0.171 [+0.149, +0.194] beats | +0.144 [+0.120, +0.169] beats | +0.124 [+0.101, +0.146] beats | +0.050 [+0.039, +0.061] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.373 [+0.357, +0.390] beats | +0.352 [+0.336, +0.370] beats | +0.337 [+0.321, +0.352] beats | +0.262 [+0.252, +0.272] beats |
| gradient boosting (A) vs library power curve | MAE | +0.157 [+0.140, +0.175] beats | +0.132 [+0.114, +0.152] beats | +0.116 [+0.097, +0.134] beats | +0.054 [+0.044, +0.063] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.362 [+0.349, +0.377] beats | +0.344 [+0.331, +0.359] beats | +0.330 [+0.318, +0.343] beats | +0.265 [+0.255, +0.275] beats |
| gradient boosting (A) vs blend | MAE | +0.450 [+0.404, +0.493] beats | +0.462 [+0.411, +0.507] beats | +0.444 [+0.389, +0.493] beats | +0.285 [+0.234, +0.334] beats |
| gradient boosting (A) vs blend | probabilistic score | +0.584 [+0.551, +0.615] beats | +0.593 [+0.556, +0.626] beats | +0.579 [+0.540, +0.614] beats | +0.445 [+0.408, +0.481] beats |
| gradient boosting (A) vs climatological distribution | MAE | +0.521 [+0.475, +0.561] beats | +0.483 [+0.429, +0.530] beats | +0.446 [+0.386, +0.496] beats | +0.250 [+0.185, +0.310] beats |
| gradient boosting (A) vs climatological distribution | probabilistic score | +0.508 [+0.466, +0.547] beats | +0.469 [+0.420, +0.514] beats | +0.429 [+0.376, +0.477] beats | +0.209 [+0.152, +0.261] beats |
| gradient boosting (A) vs climatology (mean) | MAE | +0.558 [+0.513, +0.601] beats | +0.522 [+0.471, +0.569] beats | +0.487 [+0.432, +0.537] beats | +0.309 [+0.256, +0.360] beats |
| gradient boosting (A) vs climatology (mean) | probabilistic score | +0.666 [+0.633, +0.698] beats | +0.639 [+0.601, +0.673] beats | +0.612 [+0.572, +0.649] beats | +0.463 [+0.425, +0.501] beats |
| gradient boosting (A) vs persistence | MAE | +0.466 [+0.418, +0.507] beats | +0.515 [+0.459, +0.555] beats | +0.519 [+0.463, +0.560] beats | +0.416 [+0.368, +0.454] beats |
| gradient boosting (A) vs persistence | probabilistic score | +0.596 [+0.561, +0.626] beats | +0.633 [+0.592, +0.662] beats | +0.636 [+0.595, +0.665] beats | +0.546 [+0.510, +0.574] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | −0.034 [−0.079, +0.014] tie | −0.053 [−0.089, −0.016] loses | −0.049 [−0.078, −0.017] loses | −0.023 [−0.050, +0.009] tie |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.203 [+0.166, +0.242] beats | +0.188 [+0.159, +0.219] beats | +0.189 [+0.164, +0.215] beats | +0.186 [+0.162, +0.211] beats |
| fine-tuned WindFM (B) vs library power curve | MAE | −0.051 [−0.095, −0.005] loses | −0.067 [−0.102, −0.033] loses | −0.058 [−0.088, −0.030] loses | −0.019 [−0.044, +0.010] tie |
| fine-tuned WindFM (B) vs library power curve | probabilistic score | +0.190 [+0.153, +0.228] beats | +0.177 [+0.149, +0.205] beats | +0.181 [+0.157, +0.205] beats | +0.189 [+0.167, +0.212] beats |
| fine-tuned WindFM (B) vs blend | MAE | +0.314 [+0.260, +0.369] beats | +0.338 [+0.287, +0.389] beats | +0.335 [+0.280, +0.386] beats | +0.230 [+0.176, +0.283] beats |
| fine-tuned WindFM (B) vs blend | probabilistic score | +0.471 [+0.428, +0.516] beats | +0.490 [+0.447, +0.530] beats | +0.485 [+0.440, +0.526] beats | +0.387 [+0.345, +0.429] beats |
| fine-tuned WindFM (B) vs climatological distribution | MAE | +0.403 [+0.350, +0.452] beats | +0.365 [+0.309, +0.413] beats | +0.337 [+0.279, +0.387] beats | +0.192 [+0.135, +0.243] beats |
| fine-tuned WindFM (B) vs climatological distribution | probabilistic score | +0.375 [+0.319, +0.427] beats | +0.334 [+0.276, +0.384] beats | +0.302 [+0.243, +0.354] beats | +0.126 [+0.069, +0.178] beats |
| fine-tuned WindFM (B) vs climatology (mean) | MAE | +0.449 [+0.395, +0.505] beats | +0.413 [+0.359, +0.468] beats | +0.386 [+0.332, +0.442] beats | +0.256 [+0.198, +0.314] beats |
| fine-tuned WindFM (B) vs climatology (mean) | probabilistic score | +0.575 [+0.531, +0.620] beats | +0.547 [+0.504, +0.591] beats | +0.525 [+0.480, +0.570] beats | +0.407 [+0.363, +0.452] beats |
| fine-tuned WindFM (B) vs persistence | MAE | +0.334 [+0.275, +0.383] beats | +0.404 [+0.347, +0.450] beats | +0.425 [+0.369, +0.469] beats | +0.371 [+0.326, +0.408] beats |
| fine-tuned WindFM (B) vs persistence | probabilistic score | +0.487 [+0.441, +0.526] beats | +0.540 [+0.494, +0.577] beats | +0.555 [+0.508, +0.592] beats | +0.499 [+0.462, +0.528] beats |
| small transformer (C) vs fitted power curve | MAE | +0.025 [−0.005, +0.056] tie | +0.015 [−0.013, +0.043] tie | +0.006 [−0.021, +0.032] tie | −0.023 [−0.038, −0.008] loses |
| small transformer (C) vs fitted power curve | probabilistic score | +0.258 [+0.232, +0.283] beats | +0.247 [+0.223, +0.271] beats | +0.236 [+0.214, +0.258] beats | +0.185 [+0.171, +0.198] beats |
| small transformer (C) vs library power curve | MAE | +0.009 [−0.022, +0.036] tie | +0.002 [−0.022, +0.025] tie | −0.003 [−0.025, +0.018] tie | −0.019 [−0.033, −0.006] loses |
| small transformer (C) vs library power curve | probabilistic score | +0.245 [+0.222, +0.268] beats | +0.238 [+0.218, +0.257] beats | +0.229 [+0.210, +0.248] beats | +0.188 [+0.175, +0.201] beats |
| small transformer (C) vs blend | MAE | +0.353 [+0.303, +0.401] beats | +0.381 [+0.327, +0.430] beats | +0.369 [+0.312, +0.422] beats | +0.230 [+0.178, +0.280] beats |
| small transformer (C) vs blend | probabilistic score | +0.507 [+0.466, +0.546] beats | +0.527 [+0.483, +0.566] beats | +0.516 [+0.469, +0.558] beats | +0.386 [+0.345, +0.426] beats |
| small transformer (C) vs climatological distribution | MAE | +0.437 [+0.387, +0.480] beats | +0.405 [+0.349, +0.455] beats | +0.371 [+0.308, +0.425] beats | +0.191 [+0.125, +0.255] beats |
| small transformer (C) vs climatological distribution | probabilistic score | +0.418 [+0.366, +0.464] beats | +0.383 [+0.325, +0.434] beats | +0.343 [+0.281, +0.398] beats | +0.125 [+0.062, +0.185] beats |
| small transformer (C) vs climatology (mean) | MAE | +0.480 [+0.431, +0.527] beats | +0.450 [+0.397, +0.501] beats | +0.418 [+0.359, +0.472] beats | +0.255 [+0.202, +0.308] beats |
| small transformer (C) vs climatology (mean) | probabilistic score | +0.604 [+0.564, +0.642] beats | +0.580 [+0.537, +0.620] beats | +0.553 [+0.506, +0.596] beats | +0.407 [+0.364, +0.448] beats |
| small transformer (C) vs persistence | MAE | +0.372 [+0.312, +0.425] beats | +0.442 [+0.380, +0.491] beats | +0.455 [+0.392, +0.502] beats | +0.370 [+0.321, +0.410] beats |
| small transformer (C) vs persistence | probabilistic score | +0.522 [+0.474, +0.563] beats | +0.574 [+0.524, +0.612] beats | +0.581 [+0.532, +0.619] beats | +0.498 [+0.460, +0.530] beats |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | −0.061 [−0.114, −0.007] loses | −0.069 [−0.110, −0.029] loses | −0.055 [−0.089, −0.022] loses | +0.001 [−0.029, +0.034] tie |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | −0.073 [−0.130, −0.016] loses | −0.079 [−0.122, −0.037] loses | −0.062 [−0.099, −0.029] loses | +0.001 [−0.031, +0.035] tie |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.012 [+0.002, +0.025] beats | +0.004 [−0.002, +0.012] tie | +0.001 [−0.003, +0.006] tie | −0.001 [−0.003, +0.002] tie |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.016 [+0.003, +0.036] beats | +0.006 [−0.002, +0.017] tie | +0.002 [−0.002, +0.009] tie | −0.001 [−0.003, +0.001] tie |
| fitted power curve vs library power curve | MAE | −0.017 [−0.027, −0.008] loses | −0.013 [−0.023, −0.004] loses | −0.009 [−0.018, −0.002] loses | +0.004 [−0.001, +0.009] tie |
| fitted power curve vs library power curve | probabilistic score | −0.017 [−0.027, −0.008] loses | −0.013 [−0.023, −0.004] loses | −0.009 [−0.018, −0.002] loses | +0.004 [−0.001, +0.009] tie |
| fitted power curve vs persistence | MAE | +0.356 [+0.305, +0.401] beats | +0.434 [+0.381, +0.474] beats | +0.452 [+0.399, +0.491] beats | +0.385 [+0.339, +0.421] beats |
| fitted power curve vs persistence | probabilistic score | +0.356 [+0.305, +0.401] beats | +0.434 [+0.381, +0.474] beats | +0.452 [+0.399, +0.491] beats | +0.385 [+0.339, +0.421] beats |
| library power curve vs persistence | MAE | +0.367 [+0.312, +0.414] beats | +0.441 [+0.385, +0.484] beats | +0.457 [+0.402, +0.497] beats | +0.382 [+0.336, +0.419] beats |
| library power curve vs persistence | probabilistic score | +0.367 [+0.312, +0.414] beats | +0.441 [+0.385, +0.484] beats | +0.457 [+0.402, +0.497] beats | +0.382 [+0.336, +0.419] beats |
| gradient boosting, unseen farm vs library power curve | MAE | +0.011 [−0.005, +0.027] tie | +0.015 [+0.000, +0.029] beats | +0.019 [+0.006, +0.033] beats | +0.024 [+0.015, +0.035] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | +0.232 [+0.220, +0.244] beats | +0.231 [+0.220, +0.242] beats | +0.231 [+0.220, +0.241] beats | +0.211 [+0.200, +0.221] beats |

The ranking is the same, with intervals two to three times narrower: B loses
to A by −0.202 (−0.243 to −0.163) and C by −0.095 (−0.116 to −0.075) at 24 h
in 2024. The small transformer's skill against gradient boosting on these
windows and on the primary windows each lie outside the other's 95% interval,
although the windows cover the same months; whether the intervals overlap
depends on the random draw of the resampling, and part of the difference is
the start-hour effect (post hoc, [Start hours](#start-hours) and [Other
checks](#other-checks)). Comparisons that tie on the primary windows separate here: C beats
the fitted curve at 24 h (+0.059, +0.029 to +0.089) and B loses to it
(−0.033, −0.061 to −0.005); B loses to C at 24, 48 and 72 h. In 2025 C ties
with the fitted curve at 24 h and the fitted curve loses to the library curve
at 24, 48 and 72 h.

### The success criterion on every set of windows

It decides on the raw primary test only; on the other sets of windows it is a
description.

| Windows | Design | 24 h MAE skill against A, 97.5% interval | 1. | 2. | 3. | Beats gradient boosting |
|---|---|---|---|---|---|---|
| `test` | B | −0.202 [−0.342, −0.066] | not met | not met | not met | no |
| `test` | C | −0.163 [−0.226, −0.112] | not met | not met | not met | no |
| `test_recalibrated` | B | −0.229 [−0.351, −0.105] | not met | not met | not met | no |
| `test_recalibrated` | C | −0.169 [−0.230, −0.118] | not met | not met | not met | no |
| `confirmation` | B | −0.189 [−0.272, −0.114] | not met | not met | not met | no |
| `confirmation` | C | −0.208 [−0.279, −0.141] | not met | not met | not met | no |
| `confirmation_recalibrated` | B | −0.181 [−0.269, −0.106] | not met | not met | not met | no |
| `confirmation_recalibrated` | C | −0.164 [−0.239, −0.106] | not met | not met | not met | no |
| `test_dense` | B | −0.202 [−0.247, −0.158] | not met | not met | not met | no |
| `test_dense` | C | −0.095 [−0.119, −0.072] | not met | not met | not met | no |
| `test_dense_recalibrated` | B | −0.232 [−0.272, −0.192] | not met | not met | not met | no |
| `test_dense_recalibrated` | C | −0.105 [−0.128, −0.084] | not met | not met | not met | no |
| `confirmation_dense` | B | −0.247 [−0.308, −0.188] | not met | not met | not met | no |
| `confirmation_dense` | C | −0.176 [−0.221, −0.143] | not met | not met | not met | no |
| `confirmation_dense_recalibrated` | B | −0.237 [−0.291, −0.180] | not met | not met | not met | no |
| `confirmation_dense_recalibrated` | C | −0.166 [−0.214, −0.135] | not met | not met | not met | no |

B and C fail all three conditions on every set of windows, raw and recalibrated.

### Recalibrated

The protocol's third amendment corrects every forecast-driven method (the two
curves, the designs and their variants) per farm and lead day: a
least-squares fit of measured power on the method's median, and a factor s
that widens or narrows its band, both fitted on the method's own raw
forecasts on the daily windows whose target hours all lie in the 42 days
before the origin. A window keeps its raw forecast when those windows have
too few origins: in 2024 the windows before about mid-April, and more often
at Kelmarsh, whose daily test set has gaps. Farm-averaged errors, raw →
recalibrated, % of rated power:

| Windows | Method | MAE 24 h | MAE 168 h | Probabilistic score 24 h | Probabilistic score 168 h |
|---|---|---|---|---|---|
| `test` | gradient boosting (A) | 8.9 → 9.3 | 15.0 → 15.5 | 6.8 → 7.3 | 11.7 → 12.4 |
| `test` | gradient boosting without history | 9.1 → 9.4 | 15.1 → 15.5 | 6.9 → 7.4 | 11.8 → 12.5 |
| `test` | fine-tuned WindFM (B) | 10.7 → 11.4 | 15.8 → 16.6 | 8.3 → 8.9 | 12.6 → 13.4 |
| `test` | small transformer (C) | 10.4 → 10.9 | 15.7 → 16.0 | 7.9 → 8.4 | 12.6 → 13.0 |
| `test` | fitted power curve | 10.9 → 11.4 | 15.5 → 16.1 | 10.9 → 11.4 | 15.5 → 16.1 |
| `test` | library power curve | 12.4 → 12.6 | 17.0 → 17.3 | 12.4 → 12.6 | 17.0 → 17.3 |
| `confirmation` | gradient boosting (A) | 10.9 → 11.3 | 16.1 → 16.4 | 8.3 → 8.8 | 12.6 → 13.0 |
| `confirmation` | gradient boosting, unseen farm | 12.5 → 13.2 | 16.8 → 17.5 | 9.8 → 10.2 | 13.6 → 14.1 |
| `confirmation` | gradient boosting without history | 10.9 → 11.4 | 16.1 → 16.4 | 8.3 → 8.8 | 12.5 → 13.0 |
| `confirmation` | fine-tuned WindFM (B) | 13.0 → 13.4 | 17.3 → 18.0 | 10.0 → 10.4 | 13.8 → 14.5 |
| `confirmation` | small transformer (C) | 13.2 → 13.2 | 17.9 → 17.7 | 10.1 → 10.2 | 14.3 → 14.1 |
| `confirmation` | fitted power curve | 12.7 → 12.8 | 17.1 → 17.4 | 12.7 → 12.8 | 17.1 → 17.4 |
| `confirmation` | library power curve | 12.4 → 12.7 | 17.2 → 17.4 | 12.4 → 12.7 | 17.2 → 17.4 |
| `test_dense` | gradient boosting (A) | 9.4 → 9.7 | 15.3 → 15.7 | 7.1 → 7.5 | 12.0 → 12.6 |
| `test_dense` | gradient boosting without history | 9.5 → 9.8 | 15.4 → 15.7 | 7.2 → 7.6 | 12.0 → 12.6 |
| `test_dense` | fine-tuned WindFM (B) | 11.3 → 11.9 | 16.1 → 16.8 | 8.7 → 9.2 | 12.8 → 13.5 |
| `test_dense` | small transformer (C) | 10.3 → 10.7 | 15.8 → 16.1 | 7.8 → 8.2 | 12.7 → 13.1 |
| `test_dense` | fitted power curve | 11.0 → 11.3 | 15.8 → 16.4 | 11.0 → 11.3 | 15.8 → 16.4 |
| `test_dense` | library power curve | 13.5 → 13.4 | 17.7 → 17.9 | 13.5 → 13.4 | 17.7 → 17.9 |
| `confirmation_dense` | gradient boosting (A) | 10.2 → 10.7 | 15.8 → 16.0 | 7.7 → 8.3 | 12.3 → 12.7 |
| `confirmation_dense` | gradient boosting, unseen farm | 12.0 → 12.8 | 16.3 → 17.0 | 9.3 → 9.8 | 13.2 → 13.7 |
| `confirmation_dense` | gradient boosting without history | 10.3 → 10.8 | 15.8 → 16.0 | 7.8 → 8.4 | 12.3 → 12.7 |
| `confirmation_dense` | fine-tuned WindFM (B) | 12.7 → 13.2 | 17.0 → 17.7 | 9.8 → 10.3 | 13.6 → 14.2 |
| `confirmation_dense` | small transformer (C) | 12.0 → 12.5 | 17.1 → 17.0 | 9.1 → 9.6 | 13.6 → 13.6 |
| `confirmation_dense` | fitted power curve | 12.3 → 12.5 | 16.7 → 16.9 | 12.3 → 12.5 | 16.7 → 16.9 |
| `confirmation_dense` | library power curve | 12.1 → 12.5 | 16.7 → 17.0 | 12.1 → 12.5 | 16.7 → 17.0 |
| `app_test` | gradient boosting (A) | 9.0 → 9.4 | 15.0 → 15.4 | 6.8 → 7.3 | 11.7 → 12.4 |
| `app_test` | gradient boosting, unseen farm | 10.9 → 12.1 | 15.6 → 16.5 | 8.5 → 9.5 | 12.5 → 13.5 |
| `app_test` | fine-tuned WindFM (B) | 10.8 → 11.6 | 15.7 → 16.5 | 8.3 → 9.0 | 12.5 → 13.3 |
| `app_test` | fine-tuned WindFM, unseen farm | 13.5 → 13.8 | 17.5 → 18.0 | 11.4 → 11.5 | 15.1 → 15.3 |
| `app_test` | small transformer (C) | 10.5 → 11.0 | 15.6 → 15.9 | 8.0 → 8.5 | 12.6 → 13.0 |
| `app_test` | small transformer, unseen farm | 13.0 → 13.2 | 17.5 → 17.4 | 10.3 → 10.6 | 14.3 → 14.4 |
| `app_test` | fitted power curve | 10.9 → 11.4 | 15.4 → 16.0 | 10.9 → 11.4 | 15.4 → 16.0 |
| `app_test` | library power curve | 12.5 → 12.8 | 16.9 → 17.2 | 12.5 → 12.8 | 16.9 → 17.2 |
| `app_test_dense` | gradient boosting (A) | 9.4 → 9.7 | 15.3 → 15.6 | 7.1 → 7.5 | 11.9 → 12.6 |
| `app_test_dense` | gradient boosting, unseen farm | 11.4 → 12.3 | 16.1 → 17.0 | 8.9 → 9.8 | 12.8 → 13.9 |
| `app_test_dense` | fine-tuned WindFM (B) | 11.3 → 12.0 | 16.0 → 16.8 | 8.7 → 9.2 | 12.8 → 13.5 |
| `app_test_dense` | fine-tuned WindFM, unseen farm | 14.4 → 14.5 | 17.9 → 18.4 | 12.2 → 12.1 | 15.4 → 15.7 |
| `app_test_dense` | small transformer (C) | 10.4 → 10.7 | 15.8 → 16.0 | 7.9 → 8.3 | 12.7 → 13.0 |
| `app_test_dense` | small transformer, unseen farm | 13.5 → 13.5 | 17.8 → 17.8 | 10.6 → 10.8 | 14.6 → 14.8 |
| `app_test_dense` | fitted power curve | 10.9 → 11.3 | 15.7 → 16.4 | 10.9 → 11.3 | 15.7 → 16.4 |
| `app_test_dense` | library power curve | 13.5 → 13.4 | 17.6 → 17.8 | 13.5 → 13.4 | 17.6 → 17.8 |

**The recalibration made the forecasts worse.** In 314 of the 336 pairs of
raw and recalibrated farm-averaged errors on these sets of windows (every recalibrated
method, both scores, four horizons) the recalibrated error was not lower,
and where it was lower the gain was at most 0.3 points. A's day-ahead MAE on
the primary windows rose from 8.9% to 9.3%, B's from 10.7% to 11.4%, C's from
10.4% to 10.9%, and the fitted curve's from 10.9% to 11.4%.

The fit by lead day: the share of windows corrected, and the mean intercept
a (% of rated power), slope b and band factor s over each farm's corrected
windows, farms weighted equally. A quantile's distance from the median is
multiplied by s × b; the curves give a single value, so s does not apply to
them. On the 2024 primary windows:

| Method | Fit | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|---|
| library power curve | windows corrected | 72% | 72% | 72% | 72% | 72% | 72% | 72% |
| library power curve | intercept a | 6.8% | 7.1% | 9.2% | 10.9% | 13.1% | 15.2% | 17.7% |
| library power curve | slope b | 0.80 | 0.79 | 0.67 | 0.60 | 0.50 | 0.44 | 0.33 |
| fitted power curve | windows corrected | 72% | 72% | 72% | 72% | 72% | 72% | 72% |
| fitted power curve | intercept a | 1.7% | 2.5% | 4.8% | 7.5% | 10.4% | 13.0% | 16.0% |
| fitted power curve | slope b | 0.92 | 0.90 | 0.81 | 0.69 | 0.57 | 0.48 | 0.38 |
| gradient boosting (A) | windows corrected | 72% | 72% | 72% | 72% | 72% | 72% | 72% |
| gradient boosting (A) | intercept a | 2.6% | 3.5% | 5.7% | 8.4% | 11.2% | 13.7% | 16.5% |
| gradient boosting (A) | slope b | 0.85 | 0.83 | 0.75 | 0.64 | 0.52 | 0.44 | 0.36 |
| gradient boosting (A) | spread factor s | 1.32 | 1.57 | 2.04 | 2.65 | 2.97 | 3.00 | 3.00 |
| gradient boosting without history | windows corrected | 72% | 72% | 72% | 72% | 72% | 72% | 72% |
| gradient boosting without history | intercept a | 2.7% | 3.5% | 5.7% | 8.4% | 11.3% | 13.7% | 16.5% |
| gradient boosting without history | slope b | 0.85 | 0.83 | 0.75 | 0.64 | 0.52 | 0.44 | 0.35 |
| gradient boosting without history | spread factor s | 1.33 | 1.56 | 2.04 | 2.66 | 2.97 | 3.00 | 3.00 |
| fine-tuned WindFM (B) | windows corrected | 72% | 72% | 72% | 72% | 72% | 72% | 72% |
| fine-tuned WindFM (B) | intercept a | 4.3% | 5.8% | 7.7% | 9.8% | 12.2% | 14.9% | 17.6% |
| fine-tuned WindFM (B) | slope b | 0.80 | 0.83 | 0.76 | 0.68 | 0.56 | 0.46 | 0.37 |
| fine-tuned WindFM (B) | spread factor s | 1.79 | 1.82 | 2.15 | 2.60 | 2.88 | 3.00 | 3.00 |
| small transformer (C) | windows corrected | 72% | 72% | 72% | 72% | 72% | 72% | 72% |
| small transformer (C) | intercept a | 3.8% | 4.5% | 6.5% | 9.0% | 11.5% | 14.0% | 16.7% |
| small transformer (C) | slope b | 0.82 | 0.80 | 0.73 | 0.63 | 0.51 | 0.43 | 0.35 |
| small transformer (C) | spread factor s | 1.62 | 1.85 | 2.32 | 2.80 | 2.99 | 3.00 | 3.00 |

On the 2025 windows, fitted on the 2024 and 2025 daily windows:

| Method | Fit | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|---|
| library power curve | windows corrected | 82% | 82% | 82% | 82% | 82% | 82% | 82% |
| library power curve | intercept a | 3.7% | 5.0% | 6.1% | 7.5% | 10.3% | 14.3% | 17.2% |
| library power curve | slope b | 0.80 | 0.76 | 0.73 | 0.67 | 0.57 | 0.44 | 0.30 |
| fitted power curve | windows corrected | 82% | 82% | 82% | 82% | 82% | 82% | 82% |
| fitted power curve | intercept a | 1.3% | 2.7% | 3.9% | 5.6% | 8.8% | 13.1% | 16.4% |
| fitted power curve | slope b | 0.89 | 0.85 | 0.80 | 0.73 | 0.62 | 0.48 | 0.33 |
| gradient boosting (A) | windows corrected | 82% | 82% | 82% | 82% | 82% | 82% | 82% |
| gradient boosting (A) | intercept a | 3.2% | 4.5% | 5.6% | 7.4% | 10.3% | 14.1% | 16.9% |
| gradient boosting (A) | slope b | 0.82 | 0.78 | 0.74 | 0.66 | 0.56 | 0.44 | 0.31 |
| gradient boosting (A) | spread factor s | 1.40 | 1.74 | 2.04 | 2.50 | 2.83 | 3.00 | 3.00 |
| gradient boosting without history | windows corrected | 82% | 82% | 82% | 82% | 82% | 82% | 82% |
| gradient boosting without history | intercept a | 3.3% | 4.5% | 5.6% | 7.4% | 10.3% | 14.1% | 16.9% |
| gradient boosting without history | slope b | 0.81 | 0.78 | 0.74 | 0.66 | 0.56 | 0.44 | 0.31 |
| gradient boosting without history | spread factor s | 1.42 | 1.71 | 2.01 | 2.48 | 2.82 | 2.99 | 3.00 |
| fine-tuned WindFM (B) | windows corrected | 82% | 82% | 82% | 82% | 82% | 82% | 82% |
| fine-tuned WindFM (B) | intercept a | 5.9% | 8.2% | 9.2% | 10.5% | 12.5% | 16.1% | 19.0% |
| fine-tuned WindFM (B) | slope b | 0.74 | 0.74 | 0.73 | 0.68 | 0.59 | 0.45 | 0.31 |
| fine-tuned WindFM (B) | spread factor s | 2.05 | 2.21 | 2.38 | 2.66 | 2.95 | 3.00 | 3.00 |
| small transformer (C) | windows corrected | 82% | 82% | 82% | 82% | 82% | 82% | 82% |
| small transformer (C) | intercept a | 4.4% | 5.5% | 6.7% | 8.2% | 11.4% | 14.8% | 17.6% |
| small transformer (C) | slope b | 0.76 | 0.72 | 0.68 | 0.62 | 0.51 | 0.40 | 0.27 |
| small transformer (C) | spread factor s | 1.87 | 2.16 | 2.51 | 2.79 | 2.95 | 3.00 | 3.00 |
| gradient boosting, unseen farm | windows corrected | 82% | 82% | 82% | 82% | 82% | 82% | 82% |
| gradient boosting, unseen farm | intercept a | 4.7% | 6.0% | 7.0% | 8.4% | 11.0% | 14.8% | 17.7% |
| gradient boosting, unseen farm | slope b | 0.84 | 0.80 | 0.76 | 0.70 | 0.60 | 0.45 | 0.31 |
| gradient boosting, unseen farm | spread factor s | 2.16 | 2.42 | 2.73 | 2.93 | 2.99 | 3.00 | 3.00 |

The fits found what the protocol's first threat predicted: the slope b of A
falls from 0.85 on day 1 to 0.36 on day 7, pulling the median towards the
recent mean power of that lead day, and its band factor s reaches the top of
its range, 3.0, by day 6. Applied to the windows that followed, the
correction raised the error. *Post hoc, not tested:* least squares moves the
median towards the recent mean power, while the MAE is lowest at the median
of measured power, which for wind power lies below its mean (the protocol
chose least squares knowing it does not suit the MAE); and A's and C's raw
medians were already close to unbiased on most lead days
([By lead day](#by-lead-day)).

Selected comparisons after recalibration (every comparison on every set of windows is in
its file). 2024 primary windows:

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.229 [−0.336, −0.121] loses | −0.232 [−0.312, −0.154] loses | −0.213 [−0.278, −0.150] loses | −0.075 [−0.102, −0.047] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.221 [−0.320, −0.120] loses | −0.225 [−0.295, −0.153] loses | −0.206 [−0.260, −0.150] loses | −0.078 [−0.100, −0.055] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.169 [−0.219, −0.123] loses | −0.119 [−0.148, −0.092] loses | −0.093 [−0.116, −0.072] loses | −0.036 [−0.048, −0.024] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.154 [−0.200, −0.112] loses | −0.110 [−0.138, −0.085] loses | −0.090 [−0.111, −0.070] loses | −0.048 [−0.059, −0.037] loses |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | −0.051 [−0.153, +0.047] tie | −0.101 [−0.177, −0.027] loses | −0.109 [−0.170, −0.049] loses | −0.038 [−0.064, −0.012] loses |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | −0.058 [−0.154, +0.034] tie | −0.103 [−0.170, −0.038] loses | −0.106 [−0.160, −0.053] loses | −0.028 [−0.053, −0.004] loses |
| gradient boosting (A) vs fitted power curve | MAE | +0.183 [+0.153, +0.216] beats | +0.135 [+0.110, +0.162] beats | +0.117 [+0.096, +0.140] beats | +0.040 [+0.030, +0.051] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.360 [+0.333, +0.386] beats | +0.326 [+0.305, +0.347] beats | +0.310 [+0.293, +0.328] beats | +0.229 [+0.218, +0.240] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | −0.004 [−0.088, +0.074] tie | −0.066 [−0.132, −0.002] loses | −0.072 [−0.121, −0.023] loses | −0.031 [−0.055, −0.007] loses |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.219 [+0.149, +0.285] beats | +0.174 [+0.121, +0.223] beats | +0.168 [+0.130, +0.206] beats | +0.169 [+0.148, +0.191] beats |
| small transformer (C) vs fitted power curve | MAE | +0.044 [+0.007, +0.086] beats | +0.032 [+0.003, +0.065] beats | +0.034 [+0.008, +0.065] beats | +0.006 [−0.007, +0.019] tie |
| small transformer (C) vs fitted power curve | probabilistic score | +0.262 [+0.232, +0.293] beats | +0.252 [+0.226, +0.278] beats | +0.248 [+0.227, +0.272] beats | +0.192 [+0.179, +0.205] beats |
| gradient boosting (A) vs library power curve | MAE | +0.263 [+0.195, +0.329] beats | +0.225 [+0.164, +0.282] beats | +0.223 [+0.176, +0.273] beats | +0.107 [+0.084, +0.130] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.423 [+0.368, +0.476] beats | +0.396 [+0.345, +0.442] beats | +0.394 [+0.354, +0.432] beats | +0.283 [+0.262, +0.302] beats |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.013 [+0.001, +0.030] beats | +0.006 [−0.002, +0.018] tie | +0.006 [−0.002, +0.016] tie | +0.003 [−0.001, +0.009] tie |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.020 [+0.008, +0.037] beats | +0.012 [+0.003, +0.024] beats | +0.012 [+0.003, +0.023] beats | +0.006 [+0.001, +0.012] beats |
| fitted power curve vs library power curve | MAE | +0.099 [+0.023, +0.168] beats | +0.104 [+0.045, +0.158] beats | +0.121 [+0.077, +0.163] beats | +0.069 [+0.048, +0.090] beats |
| fitted power curve vs library power curve | probabilistic score | +0.099 [+0.023, +0.168] beats | +0.104 [+0.045, +0.158] beats | +0.121 [+0.077, +0.163] beats | +0.069 [+0.048, +0.090] beats |

2025 at Hill of Towie:

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.181 [−0.257, −0.113] loses | −0.204 [−0.268, −0.154] loses | −0.186 [−0.235, −0.143] loses | −0.095 [−0.115, −0.074] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.181 [−0.254, −0.113] loses | −0.215 [−0.278, −0.167] loses | −0.199 [−0.247, −0.160] loses | −0.114 [−0.134, −0.094] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.164 [−0.229, −0.113] loses | −0.175 [−0.222, −0.139] loses | −0.157 [−0.189, −0.129] loses | −0.078 [−0.096, −0.063] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.157 [−0.215, −0.109] loses | −0.167 [−0.211, −0.133] loses | −0.149 [−0.177, −0.125] loses | −0.090 [−0.106, −0.077] loses |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | −0.014 [−0.062, +0.030] tie | −0.024 [−0.067, +0.017] tie | −0.025 [−0.063, +0.004] tie | −0.015 [−0.036, +0.006] tie |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | −0.020 [−0.075, +0.027] tie | −0.041 [−0.088, −0.001] loses | −0.043 [−0.083, −0.015] loses | −0.022 [−0.047, +0.001] tie |
| gradient boosting (A) vs fitted power curve | MAE | +0.118 [+0.082, +0.159] beats | +0.122 [+0.094, +0.152] beats | +0.114 [+0.090, +0.139] beats | +0.053 [+0.041, +0.068] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.317 [+0.290, +0.345] beats | +0.322 [+0.302, +0.343] beats | +0.316 [+0.300, +0.334] beats | +0.253 [+0.240, +0.267] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | −0.041 [−0.097, +0.010] tie | −0.056 [−0.102, −0.012] loses | −0.051 [−0.088, −0.016] loses | −0.036 [−0.058, −0.015] loses |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.193 [+0.142, +0.238] beats | +0.176 [+0.137, +0.212] beats | +0.180 [+0.149, +0.208] beats | +0.168 [+0.148, +0.184] beats |
| small transformer (C) vs fitted power curve | MAE | −0.027 [−0.064, +0.007] tie | −0.032 [−0.062, −0.004] loses | −0.025 [−0.046, −0.004] loses | −0.021 [−0.033, −0.007] loses |
| small transformer (C) vs fitted power curve | probabilistic score | +0.209 [+0.178, +0.241] beats | +0.209 [+0.183, +0.233] beats | +0.214 [+0.197, +0.233] beats | +0.185 [+0.170, +0.200] beats |
| gradient boosting (A) vs library power curve | MAE | +0.111 [+0.075, +0.152] beats | +0.122 [+0.092, +0.153] beats | +0.113 [+0.088, +0.139] beats | +0.057 [+0.045, +0.072] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.311 [+0.285, +0.339] beats | +0.322 [+0.302, +0.343] beats | +0.315 [+0.300, +0.332] beats | +0.256 [+0.244, +0.269] beats |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.006 [−0.000, +0.013] tie | +0.004 [−0.000, +0.008] tie | +0.001 [−0.002, +0.004] tie | +0.000 [−0.002, +0.002] tie |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.006 [−0.004, +0.013] tie | +0.002 [−0.003, +0.007] tie | +0.001 [−0.002, +0.003] tie | +0.001 [−0.001, +0.002] tie |
| fitted power curve vs library power curve | MAE | −0.008 [−0.030, +0.010] tie | −0.000 [−0.019, +0.016] tie | −0.001 [−0.015, +0.012] tie | +0.004 [−0.001, +0.010] tie |
| fitted power curve vs library power curve | probabilistic score | −0.008 [−0.030, +0.010] tie | −0.000 [−0.019, +0.016] tie | −0.001 [−0.015, +0.012] tie | +0.004 [−0.001, +0.010] tie |

2024 daily windows:

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.232 [−0.269, −0.197] loses | −0.224 [−0.258, −0.191] loses | −0.191 [−0.220, −0.160] loses | −0.074 [−0.091, −0.058] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.233 [−0.266, −0.201] loses | −0.223 [−0.251, −0.195] loses | −0.188 [−0.213, −0.163] loses | −0.077 [−0.092, −0.063] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.105 [−0.124, −0.087] loses | −0.088 [−0.104, −0.074] loses | −0.070 [−0.082, −0.058] loses | −0.027 [−0.034, −0.020] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.105 [−0.121, −0.089] loses | −0.087 [−0.100, −0.074] loses | −0.072 [−0.082, −0.062] loses | −0.039 [−0.044, −0.034] loses |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | −0.115 [−0.149, −0.081] loses | −0.126 [−0.158, −0.094] loses | −0.113 [−0.143, −0.086] loses | −0.046 [−0.061, −0.031] loses |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | −0.116 [−0.150, −0.083] loses | −0.125 [−0.156, −0.096] loses | −0.108 [−0.137, −0.082] loses | −0.037 [−0.051, −0.022] loses |
| gradient boosting (A) vs fitted power curve | MAE | +0.144 [+0.125, +0.162] beats | +0.125 [+0.108, +0.142] beats | +0.106 [+0.090, +0.121] beats | +0.046 [+0.037, +0.055] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.339 [+0.323, +0.355] beats | +0.322 [+0.308, +0.336] beats | +0.303 [+0.291, +0.317] beats | +0.234 [+0.223, +0.245] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | −0.055 [−0.081, −0.025] loses | −0.071 [−0.096, −0.045] loses | −0.065 [−0.088, −0.041] loses | −0.025 [−0.040, −0.008] loses |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.185 [+0.163, +0.209] beats | +0.171 [+0.150, +0.193] beats | +0.172 [+0.154, +0.193] beats | +0.175 [+0.159, +0.191] beats |
| small transformer (C) vs fitted power curve | MAE | +0.054 [+0.032, +0.077] beats | +0.048 [+0.027, +0.071] beats | +0.043 [+0.024, +0.064] beats | +0.021 [+0.011, +0.031] beats |
| small transformer (C) vs fitted power curve | probabilistic score | +0.270 [+0.250, +0.290] beats | +0.263 [+0.244, +0.282] beats | +0.253 [+0.236, +0.271] beats | +0.204 [+0.193, +0.217] beats |
| gradient boosting (A) vs library power curve | MAE | +0.281 [+0.242, +0.316] beats | +0.254 [+0.221, +0.285] beats | +0.225 [+0.196, +0.252] beats | +0.128 [+0.108, +0.148] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.444 [+0.415, +0.472] beats | +0.422 [+0.395, +0.447] beats | +0.396 [+0.372, +0.419] beats | +0.300 [+0.281, +0.318] beats |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.010 [+0.006, +0.014] beats | +0.006 [+0.002, +0.009] beats | +0.004 [+0.001, +0.009] beats | +0.003 [+0.001, +0.005] beats |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.017 [+0.011, +0.023] beats | +0.011 [+0.006, +0.016] beats | +0.009 [+0.004, +0.014] beats | +0.005 [+0.002, +0.008] beats |
| fitted power curve vs library power curve | MAE | +0.160 [+0.122, +0.195] beats | +0.148 [+0.114, +0.179] beats | +0.133 [+0.105, +0.160] beats | +0.085 [+0.065, +0.107] beats |
| fitted power curve vs library power curve | probabilistic score | +0.160 [+0.122, +0.195] beats | +0.148 [+0.114, +0.179] beats | +0.133 [+0.105, +0.160] beats | +0.085 [+0.065, +0.107] beats |

2025 daily windows:

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| fine-tuned WindFM (B) vs gradient boosting (A) | MAE | −0.237 [−0.286, −0.189] loses | −0.229 [−0.272, −0.190] loses | −0.208 [−0.245, −0.175] loses | −0.103 [−0.127, −0.078] loses |
| fine-tuned WindFM (B) vs gradient boosting (A) | probabilistic score | −0.245 [−0.292, −0.202] loses | −0.239 [−0.280, −0.201] loses | −0.219 [−0.254, −0.186] loses | −0.117 [−0.140, −0.094] loses |
| small transformer (C) vs gradient boosting (A) | MAE | −0.166 [−0.207, −0.137] loses | −0.139 [−0.174, −0.112] loses | −0.123 [−0.150, −0.101] loses | −0.063 [−0.075, −0.052] loses |
| small transformer (C) vs gradient boosting (A) | probabilistic score | −0.164 [−0.205, −0.132] loses | −0.136 [−0.171, −0.109] loses | −0.122 [−0.149, −0.100] loses | −0.075 [−0.089, −0.063] loses |
| fine-tuned WindFM (B) vs small transformer (C) | MAE | −0.061 [−0.106, −0.013] loses | −0.079 [−0.113, −0.044] loses | −0.076 [−0.105, −0.047] loses | −0.038 [−0.061, −0.014] loses |
| fine-tuned WindFM (B) vs small transformer (C) | probabilistic score | −0.070 [−0.116, −0.019] loses | −0.090 [−0.127, −0.052] loses | −0.087 [−0.121, −0.054] loses | −0.039 [−0.067, −0.013] loses |
| gradient boosting (A) vs fitted power curve | MAE | +0.145 [+0.127, +0.163] beats | +0.124 [+0.107, +0.142] beats | +0.109 [+0.094, +0.125] beats | +0.051 [+0.043, +0.059] beats |
| gradient boosting (A) vs fitted power curve | probabilistic score | +0.339 [+0.324, +0.354] beats | +0.323 [+0.308, +0.338] beats | +0.313 [+0.300, +0.327] beats | +0.250 [+0.239, +0.260] beats |
| fine-tuned WindFM (B) vs fitted power curve | MAE | −0.058 [−0.098, −0.017] loses | −0.077 [−0.109, −0.045] loses | −0.076 [−0.105, −0.048] loses | −0.046 [−0.067, −0.023] loses |
| fine-tuned WindFM (B) vs fitted power curve | probabilistic score | +0.176 [+0.142, +0.212] beats | +0.161 [+0.132, +0.189] beats | +0.163 [+0.137, +0.187] beats | +0.162 [+0.143, +0.179] beats |
| small transformer (C) vs fitted power curve | MAE | +0.003 [−0.023, +0.025] tie | +0.002 [−0.019, +0.022] tie | −0.000 [−0.017, +0.017] tie | −0.009 [−0.019, +0.001] tie |
| small transformer (C) vs fitted power curve | probabilistic score | +0.230 [+0.211, +0.249] beats | +0.231 [+0.214, +0.248] beats | +0.229 [+0.215, +0.245] beats | +0.193 [+0.179, +0.207] beats |
| gradient boosting (A) vs library power curve | MAE | +0.147 [+0.130, +0.165] beats | +0.126 [+0.108, +0.144] beats | +0.111 [+0.095, +0.127] beats | +0.055 [+0.047, +0.062] beats |
| gradient boosting (A) vs library power curve | probabilistic score | +0.341 [+0.327, +0.356] beats | +0.324 [+0.310, +0.339] beats | +0.314 [+0.302, +0.327] beats | +0.252 [+0.243, +0.262] beats |
| gradient boosting (A) vs gradient boosting without history | MAE | +0.014 [+0.005, +0.026] beats | +0.004 [−0.001, +0.012] tie | +0.001 [−0.003, +0.006] tie | −0.001 [−0.003, +0.000] tie |
| gradient boosting (A) vs gradient boosting without history | probabilistic score | +0.018 [+0.007, +0.036] beats | +0.007 [−0.000, +0.017] tie | +0.004 [−0.001, +0.010] tie | −0.001 [−0.003, +0.001] tie |
| fitted power curve vs library power curve | MAE | +0.003 [−0.008, +0.015] tie | +0.002 [−0.009, +0.013] tie | +0.002 [−0.008, +0.012] tie | +0.004 [−0.001, +0.009] tie |
| fitted power curve vs library power curve | probabilistic score | +0.003 [−0.008, +0.015] tie | +0.002 [−0.009, +0.013] tie | +0.002 [−0.008, +0.012] tie | +0.004 [−0.001, +0.009] tie |

After recalibration B and C still lose to A at every horizon on both scores
on all four sets of windows, and A still beats both curves.

### Transfer to a farm without measurements

The fourth amendment's variants for an unseen farm read no turbine identity and no
measured power, and use the library curve where the designs use the fitted
one; each farm's variant was trained on the other two farms. They are scored
on the primary windows from 24 March 2024 12:00 UTC on: 244 windows (172, 38,
34), and 7,355 daily windows. A, B and C, which read the farm's measurements,
are shown for reference. Day-ahead MAE, % of rated power:

| Method | Hill of Towie | Kelmarsh | Penmanshiel | Farm average |
|---|---|---|---|---|
| library power curve | 12.6% | 10.8% | 14.2% | 12.5% |
| fitted power curve | 12.8% | 8.9% | 11.1% | 10.9% |
| gradient boosting (A) | 10.8% | 7.3% | 9.0% | 9.0% |
| fine-tuned WindFM (B) | 12.9% | 8.7% | 10.9% | 10.8% |
| small transformer (C) | 12.7% | 8.4% | 10.4% | 10.5% |
| gradient boosting, unseen farm | 12.4% | 8.8% | 11.4% | 10.9% |
| small transformer, unseen farm | 15.8% | 9.8% | 13.5% | 13.0% |
| fine-tuned WindFM, unseen farm | 13.7% | 12.3% | 14.4% | 13.5% |

MAE / probabilistic score by horizon, farm average:

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| library power curve | 12.5 / 12.5 | 13.1 / 13.1 | 14.1 / 14.1 | 16.9 / 16.9 |
| fitted power curve | 10.9 / 10.9 | 11.4 / 11.4 | 12.1 / 12.1 | 15.4 / 15.4 |
| gradient boosting (A) | 9.0 / 6.8 | 9.9 / 7.5 | 10.7 / 8.1 | 15.0 / 11.7 |
| fine-tuned WindFM (B) | 10.8 / 8.3 | 11.9 / 9.2 | 12.8 / 9.8 | 15.7 / 12.5 |
| small transformer (C) | 10.5 / 8.0 | 11.1 / 8.5 | 11.7 / 9.1 | 15.6 / 12.6 |
| gradient boosting, unseen farm | 10.9 / 8.5 | 11.5 / 9.0 | 12.3 / 9.7 | 15.6 / 12.5 |
| small transformer, unseen farm | 13.0 / 10.3 | 13.6 / 10.8 | 14.5 / 11.5 | 17.5 / 14.3 |
| fine-tuned WindFM, unseen farm | 13.5 / 11.4 | 14.5 / 12.4 | 15.5 / 13.3 | 17.5 / 15.1 |

Per farm:

| Comparison | Metric | Farm | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| gradient boosting, unseen farm vs library power curve | MAE | Hill of Towie | +0.012 [−0.005, +0.030] tie | +0.017 [+0.002, +0.032] beats | +0.023 [+0.006, +0.040] beats | +0.028 [+0.017, +0.040] beats |
| gradient boosting, unseen farm vs library power curve | MAE | Kelmarsh | +0.182 [+0.113, +0.250] beats | +0.163 [+0.127, +0.202] beats | +0.155 [+0.113, +0.196] beats | +0.104 [+0.078, +0.130] beats |
| gradient boosting, unseen farm vs library power curve | MAE | Penmanshiel | +0.197 [+0.114, +0.276] beats | +0.185 [+0.127, +0.241] beats | +0.190 [+0.149, +0.233] beats | +0.099 [+0.076, +0.121] beats |
| gradient boosting, unseen farm vs library power curve | MAE | farm average | +0.131 [+0.091, +0.170] beats | +0.124 [+0.095, +0.151] beats | +0.127 [+0.104, +0.148] beats | +0.077 [+0.064, +0.090] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | Hill of Towie | +0.231 [+0.212, +0.250] beats | +0.231 [+0.214, +0.246] beats | +0.232 [+0.215, +0.247] beats | +0.213 [+0.202, +0.224] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | Kelmarsh | +0.371 [+0.319, +0.421] beats | +0.358 [+0.325, +0.390] beats | +0.348 [+0.304, +0.385] beats | +0.304 [+0.276, +0.332] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | Penmanshiel | +0.363 [+0.313, +0.411] beats | +0.348 [+0.312, +0.384] beats | +0.353 [+0.325, +0.385] beats | +0.269 [+0.245, +0.290] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | farm average | +0.321 [+0.294, +0.347] beats | +0.313 [+0.293, +0.333] beats | +0.313 [+0.295, +0.330] beats | +0.261 [+0.247, +0.273] beats |
| small transformer, unseen farm vs library power curve | MAE | Hill of Towie | −0.256 [−0.414, −0.138] loses | −0.229 [−0.356, −0.129] loses | −0.206 [−0.323, −0.111] loses | −0.164 [−0.250, −0.098] loses |
| small transformer, unseen farm vs library power curve | MAE | Kelmarsh | +0.091 [−0.034, +0.207] tie | +0.058 [−0.024, +0.143] tie | +0.056 [−0.020, +0.125] tie | +0.038 [+0.004, +0.071] beats |
| small transformer, unseen farm vs library power curve | MAE | Penmanshiel | +0.055 [+0.000, +0.107] beats | +0.051 [−0.005, +0.101] tie | +0.060 [+0.018, +0.098] beats | +0.021 [−0.001, +0.041] tie |
| small transformer, unseen farm vs library power curve | MAE | farm average | −0.039 [−0.102, +0.016] tie | −0.038 [−0.088, +0.007] tie | −0.027 [−0.069, +0.011] tie | −0.036 [−0.063, −0.012] loses |
| small transformer, unseen farm vs library power curve | probabilistic score | Hill of Towie | −0.004 [−0.135, +0.093] tie | +0.016 [−0.089, +0.098] tie | +0.028 [−0.068, +0.107] tie | +0.036 [−0.033, +0.092] tie |
| small transformer, unseen farm vs library power curve | probabilistic score | Kelmarsh | +0.306 [+0.199, +0.401] beats | +0.279 [+0.214, +0.350] beats | +0.269 [+0.203, +0.331] beats | +0.231 [+0.197, +0.268] beats |
| small transformer, unseen farm vs library power curve | probabilistic score | Penmanshiel | +0.249 [+0.193, +0.304] beats | +0.238 [+0.184, +0.285] beats | +0.245 [+0.206, +0.282] beats | +0.198 [+0.174, +0.219] beats |
| small transformer, unseen farm vs library power curve | probabilistic score | farm average | +0.181 [+0.129, +0.227] beats | +0.177 [+0.135, +0.215] beats | +0.182 [+0.147, +0.215] beats | +0.153 [+0.130, +0.176] beats |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | Hill of Towie | −0.086 [−0.149, −0.039] loses | −0.082 [−0.134, −0.042] loses | −0.066 [−0.118, −0.028] loses | −0.024 [−0.057, −0.001] loses |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | Kelmarsh | −0.142 [−0.272, −0.004] loses | −0.169 [−0.341, −0.021] loses | −0.162 [−0.316, −0.038] loses | −0.054 [−0.123, +0.007] tie |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | Penmanshiel | −0.010 [−0.250, +0.181] tie | −0.081 [−0.259, +0.032] tie | −0.077 [−0.184, +0.002] tie | −0.031 [−0.069, +0.003] tie |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | farm average | −0.073 [−0.175, +0.016] tie | −0.105 [−0.194, −0.036] loses | −0.096 [−0.158, −0.043] loses | −0.035 [−0.062, −0.011] loses |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | Hill of Towie | +0.073 [+0.027, +0.109] beats | +0.086 [+0.048, +0.115] beats | +0.100 [+0.061, +0.129] beats | +0.122 [+0.100, +0.139] beats |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | Kelmarsh | +0.085 [−0.027, +0.204] tie | +0.058 [−0.085, +0.187] tie | +0.062 [−0.085, +0.175] tie | +0.148 [+0.084, +0.204] beats |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | Penmanshiel | +0.100 [−0.137, +0.297] tie | +0.022 [−0.158, +0.141] tie | +0.024 [−0.082, +0.109] tie | +0.058 [+0.015, +0.093] beats |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | farm average | +0.087 [−0.013, +0.174] tie | +0.053 [−0.033, +0.119] tie | +0.059 [−0.002, +0.110] tie | +0.106 [+0.080, +0.130] beats |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | Hill of Towie | −0.272 [−0.438, −0.149] loses | −0.250 [−0.387, −0.145] loses | −0.234 [−0.360, −0.136] loses | −0.198 [−0.292, −0.128] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | Kelmarsh | −0.111 [−0.184, −0.034] loses | −0.125 [−0.191, −0.060] loses | −0.117 [−0.176, −0.065] loses | −0.073 [−0.100, −0.045] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | Penmanshiel | −0.178 [−0.275, −0.095] loses | −0.163 [−0.244, −0.094] loses | −0.161 [−0.215, −0.117] loses | −0.086 [−0.112, −0.064] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | farm average | −0.196 [−0.261, −0.137] loses | −0.185 [−0.240, −0.136] loses | −0.176 [−0.222, −0.134] loses | −0.122 [−0.153, −0.095] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | Hill of Towie | −0.305 [−0.483, −0.170] loses | −0.280 [−0.421, −0.168] loses | −0.265 [−0.399, −0.162] loses | −0.225 [−0.320, −0.152] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | Kelmarsh | −0.103 [−0.203, −0.002] loses | −0.123 [−0.187, −0.052] loses | −0.121 [−0.187, −0.058] loses | −0.105 [−0.148, −0.062] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | Penmanshiel | −0.178 [−0.241, −0.117] loses | −0.168 [−0.231, −0.115] loses | −0.168 [−0.210, −0.133] loses | −0.097 [−0.129, −0.065] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | farm average | −0.207 [−0.275, −0.145] loses | −0.197 [−0.250, −0.150] loses | −0.191 [−0.236, −0.148] loses | −0.145 [−0.179, −0.114] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | Hill of Towie | −0.099 [−0.168, −0.047] loses | −0.101 [−0.157, −0.060] loses | −0.090 [−0.145, −0.054] loses | −0.054 [−0.088, −0.030] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | Kelmarsh | −0.396 [−0.521, −0.263] loses | −0.396 [−0.584, −0.235] loses | −0.375 [−0.559, −0.211] loses | −0.176 [−0.258, −0.101] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | Penmanshiel | −0.259 [−0.680, +0.023] tie | −0.326 [−0.633, −0.137] loses | −0.329 [−0.510, −0.205] loses | −0.144 [−0.198, −0.093] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | farm average | −0.235 [−0.386, −0.115] loses | −0.262 [−0.391, −0.168] loses | −0.255 [−0.342, −0.183] loses | −0.121 [−0.153, −0.090] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | Hill of Towie | −0.204 [−0.271, −0.149] loses | −0.189 [−0.241, −0.149] loses | −0.171 [−0.221, −0.135] loses | −0.116 [−0.148, −0.092] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | Kelmarsh | −0.454 [−0.628, −0.274] loses | −0.467 [−0.663, −0.278] loses | −0.438 [−0.651, −0.249] loses | −0.224 [−0.316, −0.143] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | Penmanshiel | −0.412 [−0.892, −0.077] loses | −0.500 [−0.846, −0.283] loses | −0.509 [−0.728, −0.355] loses | −0.289 [−0.355, −0.227] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | farm average | −0.344 [−0.523, −0.204] loses | −0.378 [−0.524, −0.268] loses | −0.369 [−0.470, −0.280] loses | −0.209 [−0.246, −0.171] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | Hill of Towie | +0.136 [+0.065, +0.212] beats | +0.120 [+0.056, +0.188] beats | +0.116 [+0.058, +0.176] beats | +0.120 [+0.076, +0.167] beats |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | Kelmarsh | −0.256 [−0.401, −0.130] loses | −0.241 [−0.378, −0.113] loses | −0.231 [−0.380, −0.088] loses | −0.095 [−0.177, −0.029] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | Penmanshiel | −0.069 [−0.337, +0.125] tie | −0.139 [−0.353, +0.000] tie | −0.145 [−0.284, −0.039] loses | −0.053 [−0.099, −0.009] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | farm average | −0.033 [−0.136, +0.050] tie | −0.065 [−0.153, +0.006] tie | −0.068 [−0.137, −0.009] loses | +0.001 [−0.029, +0.032] tie |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | Hill of Towie | +0.077 [−0.007, +0.166] tie | +0.071 [−0.005, +0.152] tie | +0.074 [+0.002, +0.148] beats | +0.089 [+0.038, +0.142] beats |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | Kelmarsh | −0.318 [−0.491, −0.167] loses | −0.307 [−0.457, −0.167] loses | −0.283 [−0.461, −0.124] loses | −0.108 [−0.201, −0.035] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | Penmanshiel | −0.198 [−0.556, +0.054] tie | −0.284 [−0.567, −0.095] loses | −0.292 [−0.481, −0.151] loses | −0.174 [−0.242, −0.112] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | farm average | −0.114 [−0.249, −0.005] loses | −0.151 [−0.268, −0.060] loses | −0.150 [−0.237, −0.077] loses | −0.055 [−0.093, −0.019] loses |

**The fourth amendment's rule picks A's variant.** A's variant beats the
library curve on the 24 h MAE by +0.131 (+0.091 to +0.170); C's ties with it
(−0.039, −0.102 to +0.016) and B's ties with it (−0.073, −0.175 to +0.016).
Only A's qualifies; with the web app removed, no decision follows. By farm, A's
variant ties with the library curve at 24 h at Hill of Towie, where that curve
was itself fitted on the farm's SCADA (the amendment's caveat), and beats it at Kelmarsh (+0.182) and Penmanshiel (+0.197). At Penmanshiel
the library curve is a generic cubic placeholder, not a manufacturer's curve,
so beating it says little; only Kelmarsh, with a published curve, is a clean
test of a farm without measurements (post hoc, [Other checks](#other-checks)). C's variant loses to the
library curve at Hill of Towie on the MAE at every horizon. B's and C's variants lose to
A's at every horizon on both scores.

On the daily windows:

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| library power curve | 13.5 / 13.5 | 13.8 / 13.8 | 14.3 / 14.3 | 17.6 / 17.6 |
| fitted power curve | 10.9 / 10.9 | 11.4 / 11.4 | 12.0 / 12.0 | 15.7 / 15.7 |
| gradient boosting (A) | 9.4 / 7.1 | 10.0 / 7.6 | 10.9 / 8.2 | 15.3 / 11.9 |
| fine-tuned WindFM (B) | 11.3 / 8.7 | 11.9 / 9.2 | 12.6 / 9.7 | 16.0 / 12.8 |
| small transformer (C) | 10.4 / 7.9 | 10.9 / 8.3 | 11.6 / 9.0 | 15.8 / 12.7 |
| gradient boosting, unseen farm | 11.4 / 8.9 | 11.8 / 9.2 | 12.4 / 9.7 | 16.1 / 12.8 |
| small transformer, unseen farm | 13.5 / 10.6 | 13.8 / 10.9 | 14.3 / 11.4 | 17.8 / 14.6 |
| fine-tuned WindFM, unseen farm | 14.4 / 12.2 | 14.7 / 12.4 | 15.1 / 12.8 | 17.9 / 15.4 |

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| gradient boosting, unseen farm vs library power curve | MAE | +0.150 [+0.134, +0.167] beats | +0.143 [+0.128, +0.160] beats | +0.133 [+0.118, +0.149] beats | +0.083 [+0.073, +0.094] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | +0.340 [+0.328, +0.352] beats | +0.332 [+0.320, +0.344] beats | +0.322 [+0.310, +0.335] beats | +0.269 [+0.259, +0.279] beats |
| small transformer, unseen farm vs library power curve | MAE | −0.003 [−0.043, +0.033] tie | −0.000 [−0.037, +0.033] tie | −0.001 [−0.036, +0.030] tie | −0.015 [−0.042, +0.010] tie |
| small transformer, unseen farm vs library power curve | probabilistic score | +0.212 [+0.178, +0.242] beats | +0.210 [+0.180, +0.238] beats | +0.205 [+0.176, +0.231] beats | +0.172 [+0.148, +0.193] beats |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | −0.065 [−0.094, −0.039] loses | −0.066 [−0.100, −0.035] loses | −0.054 [−0.086, −0.024] loses | −0.018 [−0.036, +0.001] tie |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | +0.095 [+0.069, +0.119] beats | +0.096 [+0.066, +0.125] beats | +0.106 [+0.078, +0.134] beats | +0.123 [+0.106, +0.139] beats |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | −0.180 [−0.230, −0.137] loses | −0.167 [−0.209, −0.131] loses | −0.155 [−0.194, −0.123] loses | −0.107 [−0.136, −0.082] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | −0.195 [−0.250, −0.149] loses | −0.182 [−0.227, −0.142] loses | −0.173 [−0.215, −0.137] loses | −0.133 [−0.164, −0.105] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | −0.254 [−0.295, −0.217] loses | −0.243 [−0.287, −0.203] loses | −0.216 [−0.259, −0.177] loses | −0.110 [−0.134, −0.085] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | −0.371 [−0.416, −0.332] loses | −0.353 [−0.401, −0.309] loses | −0.319 [−0.367, −0.275] loses | −0.200 [−0.227, −0.173] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | −0.062 [−0.107, −0.022] loses | −0.066 [−0.110, −0.024] loses | −0.053 [−0.095, −0.013] loses | −0.003 [−0.028, +0.023] tie |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | −0.148 [−0.199, −0.099] loses | −0.144 [−0.198, −0.095] loses | −0.124 [−0.175, −0.078] loses | −0.059 [−0.089, −0.028] loses |

On the daily windows A's variant beats the library curve at every horizon
(+0.150 at 24 h), C's ties with it at every horizon, and B's loses to it at
24, 48 and 72 h.

Recalibrated, for completeness: fitted on the farm's measured power, a
recalibrated variant is no longer a forecast without site measurements.
Primary, then daily windows:

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| gradient boosting, unseen farm vs library power curve | MAE | +0.054 [+0.002, +0.096] beats | +0.058 [+0.019, +0.088] beats | +0.073 [+0.047, +0.094] beats | +0.038 [+0.027, +0.050] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | +0.256 [+0.222, +0.284] beats | +0.255 [+0.230, +0.277] beats | +0.262 [+0.243, +0.280] beats | +0.212 [+0.198, +0.227] beats |
| small transformer, unseen farm vs library power curve | MAE | −0.034 [−0.080, +0.011] tie | −0.030 [−0.066, +0.008] tie | −0.012 [−0.042, +0.017] tie | −0.009 [−0.026, +0.008] tie |
| small transformer, unseen farm vs library power curve | probabilistic score | +0.175 [+0.137, +0.219] beats | +0.179 [+0.149, +0.211] beats | +0.189 [+0.164, +0.214] beats | +0.162 [+0.146, +0.178] beats |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | −0.076 [−0.182, +0.014] tie | −0.113 [−0.191, −0.056] loses | −0.090 [−0.149, −0.044] loses | −0.046 [−0.078, −0.016] loses |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | +0.100 [+0.009, +0.179] beats | +0.073 [+0.003, +0.126] beats | +0.095 [+0.043, +0.138] beats | +0.109 [+0.081, +0.135] beats |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | −0.094 [−0.146, −0.047] loses | −0.093 [−0.133, −0.055] loses | −0.092 [−0.125, −0.062] loses | −0.049 [−0.066, −0.033] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | −0.108 [−0.162, −0.057] loses | −0.102 [−0.146, −0.062] loses | −0.099 [−0.134, −0.066] loses | −0.065 [−0.087, −0.042] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | −0.138 [−0.252, −0.037] loses | −0.181 [−0.271, −0.107] loses | −0.176 [−0.242, −0.115] loses | −0.088 [−0.120, −0.057] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | −0.209 [−0.328, −0.104] loses | −0.244 [−0.348, −0.159] loses | −0.227 [−0.308, −0.156] loses | −0.131 [−0.169, −0.097] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | −0.040 [−0.127, +0.032] tie | −0.081 [−0.154, −0.023] loses | −0.077 [−0.133, −0.027] loses | −0.037 [−0.066, −0.008] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | −0.091 [−0.191, −0.008] loses | −0.129 [−0.219, −0.057] loses | −0.116 [−0.186, −0.057] loses | −0.063 [−0.098, −0.030] loses |

| Comparison | Metric | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|
| gradient boosting, unseen farm vs library power curve | MAE | +0.080 [+0.055, +0.101] beats | +0.078 [+0.056, +0.097] beats | +0.074 [+0.058, +0.090] beats | +0.045 [+0.036, +0.056] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | +0.269 [+0.251, +0.286] beats | +0.267 [+0.251, +0.283] beats | +0.261 [+0.246, +0.275] beats | +0.220 [+0.207, +0.232] beats |
| small transformer, unseen farm vs library power curve | MAE | −0.008 [−0.036, +0.019] tie | −0.002 [−0.029, +0.025] tie | +0.002 [−0.022, +0.025] tie | +0.001 [−0.014, +0.016] tie |
| small transformer, unseen farm vs library power curve | probabilistic score | +0.192 [+0.169, +0.215] beats | +0.197 [+0.175, +0.220] beats | +0.196 [+0.177, +0.216] beats | +0.170 [+0.157, +0.184] beats |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | −0.081 [−0.107, −0.057] loses | −0.087 [−0.121, −0.057] loses | −0.072 [−0.106, −0.042] loses | −0.035 [−0.055, −0.015] loses |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | +0.099 [+0.079, +0.118] beats | +0.095 [+0.070, +0.121] beats | +0.109 [+0.083, +0.133] beats | +0.116 [+0.099, +0.132] beats |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | −0.096 [−0.131, −0.060] loses | −0.087 [−0.118, −0.055] loses | −0.078 [−0.104, −0.053] loses | −0.046 [−0.061, −0.031] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | −0.106 [−0.141, −0.070] loses | −0.096 [−0.128, −0.064] loses | −0.088 [−0.114, −0.061] loses | −0.063 [−0.081, −0.046] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | −0.176 [−0.213, −0.135] loses | −0.179 [−0.221, −0.135] loses | −0.158 [−0.198, −0.120] loses | −0.083 [−0.104, −0.062] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | −0.233 [−0.274, −0.191] loses | −0.234 [−0.279, −0.190] loses | −0.206 [−0.246, −0.166] loses | −0.132 [−0.155, −0.110] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | −0.073 [−0.106, −0.041] loses | −0.085 [−0.123, −0.047] loses | −0.074 [−0.110, −0.038] loses | −0.036 [−0.055, −0.015] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | −0.115 [−0.153, −0.079] loses | −0.126 [−0.168, −0.085] loses | −0.108 [−0.148, −0.069] loses | −0.065 [−0.088, −0.041] loses |

## Descriptive breakdowns

Read from the same files, as the plan of the one scoring lists them; the
2024 primary windows unless stated.

### Per farm and per horizon

The tables of [The primary test in full](#the-primary-test-in-full),
[The daily test sets](#the-daily-test-sets) and
[Transfer to a farm without measurements](#transfer-to-a-farm-without-measurements)
give every method's MAE and probabilistic score per farm and horizon. At 24 h
Hill of Towie was the hardest farm for A, B, C and the fitted curve: A's
day-ahead MAE there was 10.7% against 7.2% at Kelmarsh and 8.9% at
Penmanshiel, and B (12.8%) and C (12.6%) were close to either power curve (fitted 12.7%, library 12.5%).

### By lead day

Farm averages over the hours of each lead day (day 1 = hours 1–24). MAE, % of
rated power:

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| persistence | 18.4 | 25.5 | 26.2 | 25.7 | 25.9 | 25.6 | 27.5 |
| climatology (mean) | 24.2 | 25.5 | 24.4 | 23.9 | 22.7 | 23.0 | 24.3 |
| climatological distribution | 22.0 | 24.2 | 22.7 | 22.0 | 20.7 | 20.0 | 21.7 |
| blend | 18.6 | 24.1 | 23.6 | 23.2 | 22.2 | 22.5 | 24.0 |
| library power curve | 12.4 | 13.7 | 16.1 | 17.1 | 18.4 | 20.0 | 21.2 |
| fitted power curve | 10.9 | 11.8 | 13.6 | 15.5 | 17.2 | 18.7 | 20.6 |
| published WindFM | 18.1 | 24.2 | 23.7 | 22.2 | 23.2 | 21.9 | 23.7 |
| gradient boosting (A) | 8.9 | 10.7 | 12.4 | 15.4 | 17.5 | 19.2 | 21.2 |
| gradient boosting without history | 9.1 | 10.7 | 12.4 | 15.4 | 17.7 | 19.3 | 21.3 |
| fine-tuned WindFM (B) | 10.7 | 12.9 | 14.4 | 15.9 | 17.4 | 18.7 | 20.5 |
| small transformer (C) | 10.4 | 11.5 | 13.1 | 16.0 | 17.5 | 19.8 | 21.5 |

Mean error (measured minus median; positive means the median was too low),
% of rated power:

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| persistence | −0.3 | +2.4 | +1.1 | +0.1 | −1.3 | −2.7 | −1.2 |
| climatology (mean) | −1.8 | +0.9 | −0.4 | −1.4 | −2.8 | −4.2 | −2.6 |
| climatological distribution | +9.4 | +12.1 | +10.8 | +9.8 | +8.4 | +7.0 | +8.5 |
| blend | −0.9 | +1.3 | −0.1 | −1.2 | −2.5 | −4.0 | −2.4 |
| library power curve | +0.5 | +1.5 | +2.6 | +1.4 | +1.7 | +0.5 | +4.8 |
| fitted power curve | −0.3 | +0.8 | +1.0 | +1.1 | +0.6 | −1.0 | +3.5 |
| published WindFM | +1.2 | +9.4 | +9.9 | +9.8 | +7.9 | +5.1 | +6.1 |
| gradient boosting (A) | −1.2 | −0.7 | −0.1 | −0.1 | −0.4 | −2.0 | +2.7 |
| gradient boosting without history | −1.4 | −0.9 | −0.3 | −0.2 | −0.4 | −2.1 | +2.6 |
| fine-tuned WindFM (B) | −0.5 | +1.7 | +2.6 | +3.9 | +3.1 | +1.1 | +6.1 |
| small transformer (C) | −1.0 | −0.4 | +0.4 | +0.4 | −0.2 | −2.0 | +2.8 |

*Post hoc* (the plan lists the mean error by lead day, not by farm and lead
day):

| Method | Farm | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|---|
| fitted power curve | Hill of Towie | −2.6 | −2.1 | −2.6 | −1.9 | −1.5 | −1.5 | −1.4 |
| fitted power curve | Kelmarsh | +2.7 | +2.7 | +3.3 | +3.4 | +4.5 | +2.1 | +8.4 |
| fitted power curve | Penmanshiel | −1.0 | +1.6 | +2.3 | +1.7 | −1.1 | −3.7 | +3.3 |
| gradient boosting (A) | Hill of Towie | −2.8 | −2.2 | −2.7 | −2.0 | −1.9 | −1.6 | −2.3 |
| gradient boosting (A) | Kelmarsh | +2.8 | +2.6 | +3.7 | +2.9 | +4.8 | +2.7 | +8.8 |
| gradient boosting (A) | Penmanshiel | −3.7 | −2.5 | −1.2 | −1.3 | −3.9 | −7.0 | +1.6 |
| fine-tuned WindFM (B) | Hill of Towie | −1.5 | +1.2 | +2.1 | +3.6 | +2.7 | +3.3 | +3.6 |
| fine-tuned WindFM (B) | Kelmarsh | −0.4 | +1.5 | +2.0 | +3.3 | +5.1 | +1.6 | +8.4 |
| fine-tuned WindFM (B) | Penmanshiel | +0.5 | +2.4 | +3.7 | +4.9 | +1.6 | −1.4 | +6.5 |
| small transformer (C) | Hill of Towie | −2.9 | −2.4 | −2.2 | −1.0 | −1.4 | −1.7 | −2.9 |
| small transformer (C) | Kelmarsh | +2.7 | +3.4 | +4.7 | +3.8 | +4.9 | +2.5 | +9.1 |
| small transformer (C) | Penmanshiel | −2.8 | −2.3 | −1.3 | −1.6 | −4.0 | −6.9 | +2.1 |

Probabilistic score:

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| persistence | 18.4 | 25.5 | 26.2 | 25.7 | 25.9 | 25.6 | 27.5 |
| climatology (mean) | 24.2 | 25.5 | 24.4 | 23.9 | 22.7 | 23.0 | 24.3 |
| climatological distribution | 16.1 | 17.4 | 16.6 | 16.1 | 15.3 | 15.0 | 16.0 |
| blend | 18.6 | 24.1 | 23.6 | 23.2 | 22.2 | 22.5 | 24.0 |
| library power curve | 12.4 | 13.7 | 16.1 | 17.1 | 18.4 | 20.0 | 21.2 |
| fitted power curve | 10.9 | 11.8 | 13.6 | 15.5 | 17.2 | 18.7 | 20.6 |
| published WindFM | 13.7 | 18.0 | 18.0 | 16.6 | 16.7 | 16.1 | 17.9 |
| gradient boosting (A) | 6.8 | 8.0 | 9.5 | 11.9 | 13.7 | 15.1 | 17.3 |
| gradient boosting without history | 6.9 | 8.1 | 9.6 | 11.9 | 13.8 | 15.2 | 17.3 |
| fine-tuned WindFM (B) | 8.3 | 9.9 | 11.2 | 12.5 | 13.9 | 15.0 | 17.1 |
| small transformer (C) | 7.9 | 8.8 | 10.3 | 12.7 | 14.1 | 16.3 | 18.2 |

Width of the 5–95% band, % of rated power:

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| gradient boosting (A) | 42.8 | 44.4 | 43.2 | 42.4 | 42.5 | 41.8 | 36.9 |
| gradient boosting without history | 42.9 | 44.4 | 43.4 | 42.4 | 42.5 | 41.9 | 36.9 |
| fine-tuned WindFM (B) | 31.0 | 34.6 | 35.0 | 34.4 | 34.8 | 34.4 | 30.1 |
| small transformer (C) | 31.1 | 31.5 | 31.4 | 31.6 | 32.4 | 31.5 | 28.4 |
| published WindFM | 60.1 | 69.7 | 68.9 | 69.3 | 70.8 | 71.8 | 72.5 |
| climatological distribution | 93.3 | 93.3 | 93.3 | 93.3 | 93.3 | 93.3 | 93.3 |

MAE on the 2024 daily windows:

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| persistence | 18.7 | 25.8 | 26.5 | 27.0 | 26.9 | 27.9 | 29.5 |
| climatology (mean) | 24.2 | 24.2 | 24.1 | 24.2 | 24.2 | 24.2 | 24.3 |
| climatological distribution | 22.2 | 22.2 | 22.1 | 22.2 | 22.2 | 22.2 | 22.3 |
| blend | 18.6 | 23.0 | 23.5 | 23.7 | 23.6 | 23.7 | 24.1 |
| library power curve | 13.5 | 14.1 | 15.5 | 17.6 | 19.8 | 21.1 | 22.3 |
| fitted power curve | 11.0 | 11.8 | 13.4 | 15.6 | 18.0 | 19.7 | 21.0 |
| gradient boosting (A) | 9.4 | 10.6 | 12.5 | 15.1 | 18.0 | 20.1 | 21.4 |
| gradient boosting without history | 9.5 | 10.6 | 12.6 | 15.2 | 18.1 | 20.2 | 21.4 |
| fine-tuned WindFM (B) | 11.3 | 12.5 | 14.0 | 15.7 | 18.0 | 20.0 | 21.3 |
| small transformer (C) | 10.3 | 11.3 | 13.1 | 15.6 | 18.3 | 20.4 | 21.5 |

- **A's lead over the fitted curve is a short-range one.** On day 1 A's MAE
  was 8.9% against the fitted curve's 10.9%; on day 4 they were level (15.4%
  and 15.5%), and on days 5 to 7 the curve's was lower (17.2%, 18.7% and
  20.6% against 17.5%, 19.2% and 21.2%). B's MAE was also below A's on days 5
  to 7 (17.4%, 18.7% and 20.5%). On the daily windows the curve's MAE was also
  lower than A's on days 5 to 7 (18.0%, 19.7% and 21.0% against 18.0%, 20.1%
  and 21.4%), and B's was 18.0%, 20.0% and 21.3% on days 5 to 7 against A's 18.0%, 20.1%
  and 21.4%. These lead-day figures have no intervals in the planned results;
  the post hoc intervals of [Late forecast days](#late-forecast-days-rmse-and-whole-farms)
  confirm the curve's lower MAE over those three days together in 2024 but
  not at Hill of Towie in 2025, and do not tell gradient boosting and the
  fine-tuned WindFM apart on those days. The comparisons at
  each horizon up to 168 h, which average every hour from the first, still
  favour A over the curve, B and C.
- **Bias.** On days 1 to 6 the mean errors of A and C lay between −2.04
  points (C on day 6, a median too high) and +0.43; B's median was too low by
  up to 3.9 points on those days and by 6.1 on day 7, published WindFM's by
  up to 9.9. By farm (post hoc), at Hill of Towie
  the medians of A, C and the fitted curve were too high on every lead day,
  by 1.0 to 2.9 points; at Kelmarsh too low, by 2.1 to 9.1. The farm average
  hides biases of opposite sign.
- **Probabilistic score.** B's probabilistic score was slightly below A's on
  days 6 and 7 (15.0% and 17.1% against 15.1% and 17.3%); on the other days
  A's was the lowest or equal lowest.
- **Band width.** A's 5–95% band was 42.8% of rated power wide on day 1 and
  36.9% on day 7, and on the daily windows 43.9% and 40.7%: it did not widen
  while its error more than doubled. B's and C's were narrower, 31.0% and
  31.1% on day 1, and published WindFM's widened from 60.1% to 72.5%. By
  farm (post hoc), A's band narrowed most at Kelmarsh, from 36.6% on day 1 to
  26.7% on day 7; on day 7 the issued forecast's hub-height wind there
  averaged 0.95 m/s below the analysis, over the origins of its 2024 test
  grid that have an issued run (`outputs/study/weather.json`).

### Calibration

The share of measured hours at or below each of five quantiles, farm
average, by lead day, with the band width; for a calibrated forecast the
share equals the quantile's level.

| Method | Lead day | at or below 5% | at or below 25% | at or below 50% | at or below 75% | at or below 95% | 5–95% width |
|---|---|---|---|---|---|---|---|
| gradient boosting (A) | 1 | 13.3% | 34.6% | 54.9% | 75.7% | 93.6% | 42.8% |
| gradient boosting (A) | 2 | 11.9% | 36.1% | 53.5% | 70.7% | 89.5% | 44.4% |
| gradient boosting (A) | 3 | 10.5% | 34.2% | 52.2% | 68.1% | 85.4% | 43.2% |
| gradient boosting (A) | 4 | 12.1% | 38.5% | 51.8% | 63.6% | 80.0% | 42.4% |
| gradient boosting (A) | 5 | 14.1% | 40.1% | 52.9% | 63.9% | 78.1% | 42.5% |
| gradient boosting (A) | 6 | 14.2% | 44.1% | 54.9% | 64.2% | 75.7% | 41.8% |
| gradient boosting (A) | 7 | 12.0% | 37.7% | 47.0% | 56.1% | 67.3% | 36.9% |
| fine-tuned WindFM (B) | 1 | 23.5% | 39.8% | 56.2% | 72.7% | 89.3% | 31.0% |
| fine-tuned WindFM (B) | 2 | 20.3% | 36.1% | 52.8% | 69.4% | 86.5% | 34.6% |
| fine-tuned WindFM (B) | 3 | 20.2% | 33.8% | 47.9% | 64.4% | 85.2% | 35.0% |
| fine-tuned WindFM (B) | 4 | 22.2% | 34.3% | 47.9% | 61.9% | 80.3% | 34.4% |
| fine-tuned WindFM (B) | 5 | 25.8% | 37.1% | 48.6% | 61.4% | 78.0% | 34.8% |
| fine-tuned WindFM (B) | 6 | 28.6% | 41.6% | 51.8% | 63.4% | 77.8% | 34.4% |
| fine-tuned WindFM (B) | 7 | 25.0% | 34.9% | 44.1% | 55.2% | 70.4% | 30.1% |
| small transformer (C) | 1 | 20.4% | 35.8% | 54.2% | 72.2% | 91.7% | 31.1% |
| small transformer (C) | 2 | 19.4% | 36.3% | 52.0% | 69.0% | 88.8% | 31.5% |
| small transformer (C) | 3 | 18.8% | 35.1% | 50.5% | 65.1% | 85.2% | 31.4% |
| small transformer (C) | 4 | 23.3% | 39.0% | 50.7% | 63.1% | 80.7% | 31.6% |
| small transformer (C) | 5 | 27.3% | 40.7% | 52.5% | 63.8% | 79.3% | 32.4% |
| small transformer (C) | 6 | 31.6% | 44.1% | 54.3% | 64.0% | 77.2% | 31.5% |
| small transformer (C) | 7 | 25.3% | 37.5% | 46.2% | 56.4% | 70.0% | 28.4% |
| published WindFM | 1 | 9.0% | 30.7% | 54.1% | 74.0% | 91.4% | 60.1% |
| published WindFM | 2 | 6.1% | 24.6% | 47.1% | 68.6% | 85.9% | 69.7% |
| published WindFM | 3 | 4.9% | 21.1% | 44.8% | 69.2% | 86.1% | 68.9% |
| published WindFM | 4 | 4.0% | 23.1% | 47.1% | 69.8% | 88.5% | 69.3% |
| published WindFM | 5 | 6.0% | 27.9% | 46.3% | 68.9% | 89.9% | 70.8% |
| published WindFM | 6 | 5.3% | 27.5% | 50.7% | 74.4% | 91.4% | 71.8% |
| published WindFM | 7 | 7.1% | 29.1% | 52.9% | 72.8% | 87.4% | 72.5% |

On day 1, 93.6% of measured hours lay at or below A's 95% quantile, but 13.3%
at or below its 5% quantile; on day 7 only 67.3% lay at or below its 95%
quantile. B and C were too narrow from day 1: 23.5% and 20.4% of hours at or
below their 5% quantiles, 89.3% and 91.7% at or below their 95% quantiles.
Published WindFM, with the widest band of the four, had 9.0% and 91.4% on day
1 and 7.1% and 87.4% on day 7.

### Validation against test

Farm-averaged errors on the 2023 validation windows (analysed weather) → on
the 2024 primary test windows (issued forecasts), % of rated power; A, B and
C are A2, B2 and C1.

| Method | MAE 24 h | MAE 168 h | Probabilistic score 24 h | Probabilistic score 168 h |
|---|---|---|---|---|
| persistence | 18.7 → 18.4 | 25.9 → 25.0 | 18.7 → 18.4 | 25.9 → 25.0 |
| climatology (mean) | 23.9 → 24.2 | 23.8 → 24.0 | 23.9 → 24.2 | 23.8 → 24.0 |
| climatological distribution | 21.6 → 22.0 | 21.5 → 21.9 | 15.9 → 16.1 | 15.9 → 16.1 |
| blend | 18.4 → 18.6 | 22.6 → 22.6 | 18.4 → 18.6 | 22.6 → 22.6 |
| library power curve | 14.9 → 12.4 | 15.0 → 17.0 | 14.9 → 12.4 | 15.0 → 17.0 |
| fitted power curve | 10.8 → 10.9 | 10.8 → 15.5 | 10.8 → 10.9 | 10.8 → 15.5 |
| published WindFM | 18.0 → 18.1 | 21.7 → 22.4 | 13.3 → 13.7 | 16.0 → 16.7 |
| gradient boosting (A) | 8.8 → 8.9 | 8.9 → 15.0 | 6.6 → 6.8 | 6.7 → 11.7 |
| gradient boosting without history | 8.9 → 9.1 | 8.9 → 15.1 | 6.8 → 6.9 | 6.8 → 11.8 |
| fine-tuned WindFM (B) | 11.0 → 10.7 | 12.0 → 15.8 | 8.4 → 8.3 | 9.2 → 12.6 |
| small transformer (C) | 9.1 → 10.4 | 9.2 → 15.7 | 6.9 → 7.9 | 6.9 → 12.6 |

At 24 h the gap was small for every method but C, whose day-ahead MAE rose
from 9.1% to 10.4%: A's went from 8.8% to 8.9%, B's from 11.0% to 10.7% and
the fitted curve's from 10.8% to 10.9%. Most of the growth of the small
transformer's gap to gradient boosting comes from the changed start hours, not
from forecast error: 63% to 83% of it, if the effect measured on 2023 carries
over (post hoc, [Start hours](#start-hours)). At 168 h every method that reads the
weather lost far more: A from 8.9% to 15.0%, B from 12.0% to 15.8%, C from
9.2% to 15.7% and the fitted curve from 10.8% to 15.5%. With the analysis,
error hardly grows with the horizon; with an issued forecast it does. The
fitted power curve learns nothing, so its rise is the weather forecast's own
error: its 168 h MAE rose by 4.7 points, 76% of gradient boosting's rise of
6.2 points (post hoc, [Other checks](#other-checks)). The
library curve's day-ahead MAE fell from 14.9% to 12.4%.

### The size of difference the primary test could detect

Width of the 95% interval of the 24 h MAE skill (upper minus lower end):

| Windows | Comparison | Hill of Towie | Kelmarsh | Penmanshiel | Farm average |
|---|---|---|---|---|---|
| `test` | fine-tuned WindFM (B) vs gradient boosting (A) | 0.199 | 0.289 | 0.610 | 0.240 |
| `test` | small transformer (C) vs gradient boosting (A) | 0.137 | 0.196 | 0.181 | 0.099 |
| `test` | fine-tuned WindFM (B) vs small transformer (C) | 0.107 | 0.291 | 0.539 | 0.209 |
| `test` | gradient boosting (A) vs fitted power curve | 0.083 | 0.154 | 0.246 | 0.099 |
| `test` | gradient boosting (A) vs library power curve | 0.075 | 0.247 | 0.409 | 0.181 |
| `test` | gradient boosting (A) vs gradient boosting without history | 0.029 | 0.100 | 0.026 | 0.030 |
| `test` | fitted power curve vs library power curve | 0.037 | 0.279 | 0.313 | 0.152 |
| `test_dense` | fine-tuned WindFM (B) vs gradient boosting (A) | 0.119 | 0.061 | 0.178 | 0.079 |
| `test_dense` | small transformer (C) vs gradient boosting (A) | 0.079 | 0.061 | 0.064 | 0.041 |
| `test_dense` | fine-tuned WindFM (B) vs small transformer (C) | 0.075 | 0.085 | 0.182 | 0.075 |
| `test_dense` | gradient boosting (A) vs fitted power curve | 0.050 | 0.057 | 0.107 | 0.042 |
| `test_dense` | gradient boosting (A) vs library power curve | 0.037 | 0.066 | 0.167 | 0.080 |
| `test_dense` | gradient boosting (A) vs gradient boosting without history | 0.022 | 0.015 | 0.014 | 0.011 |
| `test_dense` | fitted power curve vs library power curve | 0.025 | 0.095 | 0.123 | 0.066 |

On the primary windows the farm-average interval of B against A was 0.240
wide and that of C against A 0.099; a true skill of about half that width,
0.12 for B and 0.05 for C, could still have ended as a tie. Per farm the
intervals are wider: at Penmanshiel the interval of B against A was 0.610
wide. On the daily windows the widths were 0.079 and 0.041.

<!-- check_doc_numbers: end -->

## Validation results (2023)

**Written before the test.** This section was written before the 2024 and
2025 windows were scored: the commits that wrote it (`6aef164`, `cb46d88` and
`94f5613`, 6 December 2026) precede the one scoring (`4f33dcc`, 09:25 the same
day). Since then only the names of the variants for an unseen farm and one
phrase have changed; its forward-looking remarks are kept as written, and
what happened in the test is reported [above](#test-results-2024-and-2025).

**Read these as optimistic.** The models and the two curves were given the
analysed weather of every forecast hour, which no forecaster has in advance.
The validation year was used only to choose among each design's three
configurations.

<!-- check_doc_numbers: start -->
- **A against the fitted power curve.** A's day-ahead MAE was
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
- **The variant for an unseen farm**, leave one farm out, had a day-ahead MAE of
  12.6% against 14.9% for the library power curve: a skill of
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
  (farm average), against 10.8% for the fitted power curve and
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
- **The variant for an unseen farm**, leave one farm out, had a
  day-ahead MAE of 15.8% against 14.9% for the library power curve: it loses (−0.055, −0.085 to −0.030), at Hill of Towie and Kelmarsh,
  and ties at Penmanshiel. Its probabilistic score,
  13.5%, beats the library curve's 14.9%. It loses to A's variant
  for an unseen farm (−0.250, −0.295 to −0.209).
- **C against the fitted curve and A.** C's day-ahead MAE was 9.1% of rated
  power (farm average), against 10.8% for the fitted power curve and 8.8% for A: it beats the curve (+0.157, +0.137 to +0.178) and
  loses to A (−0.038, −0.057 to −0.018). By farm it loses to A at Penmanshiel
  (−0.065) and ties at Hill of Towie (−0.029) and Kelmarsh (−0.016). Its
  probabilistic score, 6.9%, beats the curve's 10.8% and loses to A's 6.6%
  (−0.036, −0.051 to −0.020).
- **C beats B.** B's day-ahead MAE skill against C is −0.213 (−0.265 to
  −0.161), and B loses to C at every horizon, on MAE and on the
  probabilistic score. On these windows the pretrained WindFM, fine-tuned,
  did worse than a transformer of 52,275 parameters trained from scratch on
  similar inputs (neither reads the turbine's identity).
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
- **The variant for an unseen farm**, leave one farm out, had a day-ahead MAE of
  15.3% against 14.9% for the library power curve: a tie
  (−0.024, −0.055 to +0.006). It beats the library curve at Kelmarsh
  (+0.080) and Penmanshiel (+0.031) and loses at Hill of Towie (−0.246),
  whose library curve is a fit to that farm's SCADA. Its probabilistic
  score, 12.1%, beats the library curve's 14.9%. It loses to A's
  variant for an unseen farm (−0.212, −0.257 to −0.169) and ties with B's (B's
  against C's: −0.031, −0.066 to +0.004).

### Windows

Complete windows of the window index
([`windows.json`](../outputs/study/windows.json)); for the 2024 primary
test, those with an issued run. The training and validation windows were
used to train and choose the models; the test windows were scored once,
afterwards.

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
| library power curve | 14.9% | 15.0% | 14.9% | 15.0% |
| fitted power curve | 10.8% | 10.8% | 10.8% | 10.8% |
| A1 | 9.0% | 9.1% | 6.8% | 6.9% |
| A2 | 8.8% | 8.9% | 6.6% | 6.7% |
| A3 | 9.3% | 9.4% | 7.0% | 7.0% |
| gradient boosting without history | 8.9% | 8.9% | 6.8% | 6.8% |
| gradient boosting, unseen farm | 12.6% | 12.6% | 9.7% | 9.7% |
| published WindFM | 18.0% | 21.7% | 13.3% | 16.0% |
| B1 | 12.5% | 13.7% | 9.4% | 10.3% |
| B2 | 11.0% | 12.0% | 8.4% | 9.2% |
| B3 | 11.4% | 12.3% | 8.9% | 9.6% |
| B with shuffled forecast | 25.5% | 27.1% | 21.3% | 22.9% |
| fine-tuned WindFM, unseen farm | 15.8% | 15.8% | 13.5% | 13.3% |
| C1 | 9.1% | 9.2% | 6.9% | 6.9% |
| C2 | 9.1% | 9.1% | 7.0% | 7.0% |
| C3 | 9.2% | 9.3% | 7.2% | 7.2% |
| C with shuffled history | 9.4% | 9.4% | 7.1% | 7.2% |
| C with shuffled forecast | 30.3% | 30.0% | 26.3% | 25.9% |
| small transformer, unseen farm | 15.3% | 15.4% | 12.1% | 12.3% |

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
| library power curve | Hill of Towie | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 |
| library power curve | Kelmarsh | 14.7 / 14.7 | 14.7 / 14.7 | 14.8 / 14.8 | 14.9 / 14.9 |
| library power curve | Penmanshiel | 18.6 / 18.6 | 18.6 / 18.6 | 18.6 / 18.6 | 18.6 / 18.6 |
| library power curve | farm average | 14.9 / 14.9 | 14.9 / 14.9 | 14.9 / 14.9 | 15.0 / 15.0 |
| fitted power curve | Hill of Towie | 11.7 / 11.7 | 11.7 / 11.7 | 11.7 / 11.7 | 11.7 / 11.7 |
| fitted power curve | Kelmarsh | 9.1 / 9.1 | 9.1 / 9.1 | 9.1 / 9.1 | 9.1 / 9.1 |
| fitted power curve | Penmanshiel | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 | 11.5 / 11.5 |
| fitted power curve | farm average | 10.8 / 10.8 | 10.8 / 10.8 | 10.8 / 10.8 | 10.8 / 10.8 |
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
| gradient boosting without history | Hill of Towie | 9.8 / 7.5 | 9.8 / 7.4 | 9.8 / 7.4 | 9.8 / 7.4 |
| gradient boosting without history | Kelmarsh | 7.8 / 6.0 | 7.8 / 6.0 | 7.8 / 6.0 | 7.9 / 6.0 |
| gradient boosting without history | Penmanshiel | 9.0 / 6.9 | 9.0 / 6.9 | 9.0 / 6.9 | 9.0 / 6.9 |
| gradient boosting without history | farm average | 8.9 / 6.8 | 8.9 / 6.8 | 8.9 / 6.8 | 8.9 / 6.8 |
| gradient boosting, unseen farm | Hill of Towie | 11.6 / 9.1 | 11.6 / 9.1 | 11.6 / 9.1 | 11.7 / 9.1 |
| gradient boosting, unseen farm | Kelmarsh | 11.4 / 8.4 | 11.4 / 8.4 | 11.4 / 8.4 | 11.5 / 8.5 |
| gradient boosting, unseen farm | Penmanshiel | 14.8 / 11.4 | 14.7 / 11.4 | 14.7 / 11.4 | 14.7 / 11.4 |
| gradient boosting, unseen farm | farm average | 12.6 / 9.7 | 12.6 / 9.7 | 12.6 / 9.7 | 12.6 / 9.7 |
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
| fine-tuned WindFM, unseen farm | Hill of Towie | 12.9 / 11.0 | 13.1 / 11.0 | 13.1 / 11.0 | 13.2 / 10.9 |
| fine-tuned WindFM, unseen farm | Kelmarsh | 15.9 / 12.7 | 15.4 / 12.2 | 15.2 / 12.0 | 15.2 / 11.9 |
| fine-tuned WindFM, unseen farm | Penmanshiel | 18.5 / 16.7 | 18.6 / 16.8 | 18.7 / 16.8 | 19.0 / 17.0 |
| fine-tuned WindFM, unseen farm | farm average | 15.8 / 13.5 | 15.7 / 13.3 | 15.7 / 13.3 | 15.8 / 13.3 |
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
| small transformer, unseen farm | Hill of Towie | 14.3 / 11.4 | 14.3 / 11.4 | 14.3 / 11.5 | 14.5 / 11.6 |
| small transformer, unseen farm | Kelmarsh | 13.5 / 10.3 | 13.5 / 10.3 | 13.6 / 10.4 | 13.7 / 10.5 |
| small transformer, unseen farm | Penmanshiel | 18.0 / 14.6 | 18.0 / 14.6 | 18.0 / 14.6 | 18.0 / 14.7 |
| small transformer, unseen farm | farm average | 15.3 / 12.1 | 15.3 / 12.1 | 15.3 / 12.1 | 15.4 / 12.3 |

### Skills with 95% intervals

| Comparison | Metric | Farm | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| A1 vs fitted power curve | MAE | Hill of Towie | +0.168 [+0.115, +0.216] beats | +0.166 [+0.116, +0.212] beats | +0.164 [+0.114, +0.210] beats | +0.157 [+0.114, +0.204] beats |
| A1 vs fitted power curve | MAE | Kelmarsh | +0.130 [+0.109, +0.158] beats | +0.127 [+0.106, +0.154] beats | +0.124 [+0.104, +0.151] beats | +0.115 [+0.096, +0.138] beats |
| A1 vs fitted power curve | MAE | Penmanshiel | +0.198 [+0.166, +0.227] beats | +0.196 [+0.163, +0.224] beats | +0.195 [+0.163, +0.223] beats | +0.193 [+0.161, +0.221] beats |
| A1 vs fitted power curve | MAE | farm average | +0.168 [+0.142, +0.190] beats | +0.166 [+0.141, +0.186] beats | +0.164 [+0.139, +0.185] beats | +0.158 [+0.137, +0.179] beats |
| A1 vs fitted power curve | probabilistic score | Hill of Towie | +0.375 [+0.342, +0.404] beats | +0.373 [+0.344, +0.401] beats | +0.370 [+0.340, +0.399] beats | +0.364 [+0.336, +0.395] beats |
| A1 vs fitted power curve | probabilistic score | Kelmarsh | +0.339 [+0.323, +0.361] beats | +0.337 [+0.321, +0.359] beats | +0.335 [+0.320, +0.356] beats | +0.329 [+0.315, +0.348] beats |
| A1 vs fitted power curve | probabilistic score | Penmanshiel | +0.391 [+0.368, +0.412] beats | +0.389 [+0.365, +0.410] beats | +0.389 [+0.366, +0.410] beats | +0.388 [+0.364, +0.409] beats |
| A1 vs fitted power curve | probabilistic score | farm average | +0.370 [+0.354, +0.385] beats | +0.368 [+0.353, +0.382] beats | +0.367 [+0.351, +0.381] beats | +0.363 [+0.348, +0.377] beats |
| A2 vs fitted power curve | MAE | Hill of Towie | +0.181 [+0.127, +0.228] beats | +0.178 [+0.129, +0.223] beats | +0.174 [+0.125, +0.221] beats | +0.168 [+0.123, +0.214] beats |
| A2 vs fitted power curve | MAE | Kelmarsh | +0.155 [+0.135, +0.180] beats | +0.150 [+0.131, +0.175] beats | +0.146 [+0.128, +0.170] beats | +0.138 [+0.121, +0.158] beats |
| A2 vs fitted power curve | MAE | Penmanshiel | +0.221 [+0.186, +0.251] beats | +0.218 [+0.183, +0.249] beats | +0.217 [+0.183, +0.248] beats | +0.216 [+0.182, +0.247] beats |
| A2 vs fitted power curve | MAE | farm average | +0.188 [+0.162, +0.210] beats | +0.184 [+0.160, +0.206] beats | +0.182 [+0.158, +0.204] beats | +0.177 [+0.155, +0.198] beats |
| A2 vs fitted power curve | probabilistic score | Hill of Towie | +0.385 [+0.357, +0.411] beats | +0.382 [+0.357, +0.407] beats | +0.378 [+0.350, +0.405] beats | +0.371 [+0.345, +0.400] beats |
| A2 vs fitted power curve | probabilistic score | Kelmarsh | +0.355 [+0.338, +0.377] beats | +0.351 [+0.335, +0.373] beats | +0.349 [+0.334, +0.369] beats | +0.343 [+0.329, +0.361] beats |
| A2 vs fitted power curve | probabilistic score | Penmanshiel | +0.403 [+0.379, +0.425] beats | +0.402 [+0.377, +0.424] beats | +0.401 [+0.377, +0.423] beats | +0.400 [+0.375, +0.423] beats |
| A2 vs fitted power curve | probabilistic score | farm average | +0.383 [+0.368, +0.397] beats | +0.380 [+0.366, +0.394] beats | +0.378 [+0.363, +0.392] beats | +0.374 [+0.359, +0.388] beats |
| A3 vs fitted power curve | MAE | Hill of Towie | +0.153 [+0.098, +0.202] beats | +0.152 [+0.099, +0.198] beats | +0.150 [+0.099, +0.197] beats | +0.145 [+0.103, +0.193] beats |
| A3 vs fitted power curve | MAE | Kelmarsh | +0.113 [+0.090, +0.141] beats | +0.109 [+0.088, +0.138] beats | +0.107 [+0.086, +0.135] beats | +0.098 [+0.078, +0.122] beats |
| A3 vs fitted power curve | MAE | Penmanshiel | +0.147 [+0.121, +0.170] beats | +0.145 [+0.119, +0.167] beats | +0.144 [+0.118, +0.166] beats | +0.141 [+0.116, +0.162] beats |
| A3 vs fitted power curve | MAE | farm average | +0.140 [+0.116, +0.160] beats | +0.137 [+0.115, +0.157] beats | +0.136 [+0.113, +0.155] beats | +0.130 [+0.112, +0.149] beats |
| A3 vs fitted power curve | probabilistic score | Hill of Towie | +0.362 [+0.326, +0.393] beats | +0.361 [+0.327, +0.390] beats | +0.360 [+0.327, +0.389] beats | +0.357 [+0.329, +0.386] beats |
| A3 vs fitted power curve | probabilistic score | Kelmarsh | +0.328 [+0.312, +0.350] beats | +0.326 [+0.310, +0.348] beats | +0.325 [+0.309, +0.346] beats | +0.320 [+0.305, +0.338] beats |
| A3 vs fitted power curve | probabilistic score | Penmanshiel | +0.366 [+0.347, +0.384] beats | +0.365 [+0.346, +0.383] beats | +0.365 [+0.346, +0.383] beats | +0.364 [+0.344, +0.381] beats |
| A3 vs fitted power curve | probabilistic score | farm average | +0.354 [+0.338, +0.368] beats | +0.353 [+0.337, +0.366] beats | +0.352 [+0.336, +0.365] beats | +0.349 [+0.335, +0.362] beats |
| A2 vs gradient boosting without history | MAE | Hill of Towie | +0.021 [+0.006, +0.038] beats | +0.016 [+0.002, +0.035] beats | +0.011 [−0.000, +0.026] tie | +0.003 [−0.005, +0.014] tie |
| A2 vs gradient boosting without history | MAE | Kelmarsh | +0.018 [+0.004, +0.038] beats | +0.013 [+0.001, +0.033] beats | +0.010 [−0.001, +0.029] tie | +0.003 [−0.009, +0.019] tie |
| A2 vs gradient boosting without history | MAE | Penmanshiel | +0.004 [−0.000, +0.008] tie | −0.000 [−0.004, +0.004] tie | −0.001 [−0.005, +0.003] tie | −0.004 [−0.007, +0.000] tie |
| A2 vs gradient boosting without history | MAE | farm average | +0.014 [+0.006, +0.023] beats | +0.010 [+0.002, +0.019] beats | +0.007 [−0.000, +0.015] tie | +0.001 [−0.004, +0.007] tie |
| A2 vs gradient boosting without history | probabilistic score | Hill of Towie | +0.033 [+0.009, +0.061] beats | +0.027 [+0.005, +0.057] beats | +0.020 [+0.002, +0.044] beats | +0.010 [−0.003, +0.027] tie |
| A2 vs gradient boosting without history | probabilistic score | Kelmarsh | +0.023 [+0.005, +0.051] beats | +0.017 [+0.001, +0.045] beats | +0.014 [+0.000, +0.041] beats | +0.007 [−0.006, +0.028] tie |
| A2 vs gradient boosting without history | probabilistic score | Penmanshiel | +0.004 [+0.001, +0.007] beats | +0.001 [−0.002, +0.003] tie | −0.000 [−0.002, +0.002] tie | −0.002 [−0.004, −0.000] loses |
| A2 vs gradient boosting without history | probabilistic score | farm average | +0.020 [+0.008, +0.035] beats | +0.015 [+0.003, +0.030] beats | +0.012 [+0.002, +0.024] beats | +0.005 [−0.003, +0.014] tie |
| gradient boosting, unseen farm vs library power curve | MAE | Hill of Towie | −0.014 [−0.045, +0.010] tie | −0.015 [−0.046, +0.009] tie | −0.015 [−0.047, +0.009] tie | −0.016 [−0.047, +0.008] tie |
| gradient boosting, unseen farm vs library power curve | MAE | Kelmarsh | +0.223 [+0.200, +0.246] beats | +0.224 [+0.202, +0.248] beats | +0.225 [+0.203, +0.249] beats | +0.228 [+0.206, +0.252] beats |
| gradient boosting, unseen farm vs library power curve | MAE | Penmanshiel | +0.206 [+0.175, +0.240] beats | +0.206 [+0.174, +0.241] beats | +0.206 [+0.174, +0.239] beats | +0.207 [+0.173, +0.240] beats |
| gradient boosting, unseen farm vs library power curve | MAE | farm average | +0.155 [+0.136, +0.174] beats | +0.155 [+0.137, +0.174] beats | +0.156 [+0.137, +0.174] beats | +0.157 [+0.138, +0.175] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | Hill of Towie | +0.207 [+0.180, +0.227] beats | +0.206 [+0.180, +0.227] beats | +0.206 [+0.180, +0.226] beats | +0.205 [+0.179, +0.225] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | Kelmarsh | +0.428 [+0.409, +0.447] beats | +0.429 [+0.410, +0.448] beats | +0.430 [+0.412, +0.448] beats | +0.432 [+0.415, +0.451] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | Penmanshiel | +0.384 [+0.358, +0.413] beats | +0.384 [+0.358, +0.412] beats | +0.384 [+0.359, +0.412] beats | +0.384 [+0.358, +0.412] beats |
| gradient boosting, unseen farm vs library power curve | probabilistic score | farm average | +0.353 [+0.336, +0.370] beats | +0.353 [+0.337, +0.370] beats | +0.353 [+0.338, +0.369] beats | +0.354 [+0.339, +0.370] beats |
| B2 vs fitted power curve | MAE | Hill of Towie | +0.015 [−0.057, +0.086] tie | −0.030 [−0.117, +0.058] tie | −0.055 [−0.148, +0.038] tie | −0.098 [−0.194, −0.009] loses |
| B2 vs fitted power curve | MAE | Kelmarsh | −0.088 [−0.141, −0.029] loses | −0.093 [−0.148, −0.029] loses | −0.101 [−0.160, −0.034] loses | −0.135 [−0.212, −0.058] loses |
| B2 vs fitted power curve | MAE | Penmanshiel | −0.009 [−0.052, +0.030] tie | −0.052 [−0.098, −0.011] loses | −0.075 [−0.125, −0.030] loses | −0.116 [−0.182, −0.054] loses |
| B2 vs fitted power curve | MAE | farm average | −0.023 [−0.059, +0.013] tie | −0.056 [−0.095, −0.015] loses | −0.075 [−0.117, −0.032] loses | −0.115 [−0.162, −0.070] loses |
| B2 vs fitted power curve | probabilistic score | Hill of Towie | +0.242 [+0.189, +0.297] beats | +0.209 [+0.143, +0.277] beats | +0.191 [+0.119, +0.263] beats | +0.161 [+0.087, +0.229] beats |
| B2 vs fitted power curve | probabilistic score | Kelmarsh | +0.174 [+0.132, +0.220] beats | +0.170 [+0.126, +0.219] beats | +0.164 [+0.115, +0.217] beats | +0.136 [+0.074, +0.198] beats |
| B2 vs fitted power curve | probabilistic score | Penmanshiel | +0.228 [+0.192, +0.262] beats | +0.197 [+0.159, +0.232] beats | +0.181 [+0.139, +0.221] beats | +0.149 [+0.095, +0.201] beats |
| B2 vs fitted power curve | probabilistic score | farm average | +0.218 [+0.190, +0.246] beats | +0.194 [+0.163, +0.226] beats | +0.180 [+0.146, +0.214] beats | +0.150 [+0.112, +0.186] beats |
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
| fine-tuned WindFM, unseen farm vs library power curve | MAE | Hill of Towie | −0.127 [−0.207, −0.067] loses | −0.139 [−0.232, −0.070] loses | −0.145 [−0.241, −0.072] loses | −0.147 [−0.226, −0.081] loses |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | Kelmarsh | −0.076 [−0.141, −0.016] loses | −0.044 [−0.109, +0.018] tie | −0.028 [−0.091, +0.036] tie | −0.020 [−0.093, +0.049] tie |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | Penmanshiel | +0.005 [−0.016, +0.026] tie | −0.004 [−0.029, +0.020] tie | −0.009 [−0.038, +0.017] tie | −0.023 [−0.062, +0.012] tie |
| fine-tuned WindFM, unseen farm vs library power curve | MAE | farm average | −0.055 [−0.085, −0.030] loses | −0.052 [−0.084, −0.023] loses | −0.050 [−0.083, −0.020] loses | −0.054 [−0.088, −0.022] loses |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | Hill of Towie | +0.045 [−0.011, +0.087] tie | +0.043 [−0.023, +0.093] tie | +0.042 [−0.030, +0.096] tie | +0.048 [−0.010, +0.097] tie |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | Kelmarsh | +0.136 [+0.082, +0.186] beats | +0.171 [+0.117, +0.224] beats | +0.188 [+0.136, +0.242] beats | +0.200 [+0.139, +0.257] beats |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | Penmanshiel | +0.103 [+0.074, +0.130] beats | +0.098 [+0.067, +0.126] beats | +0.094 [+0.060, +0.126] beats | +0.084 [+0.042, +0.123] beats |
| fine-tuned WindFM, unseen farm vs library power curve | probabilistic score | farm average | +0.099 [+0.075, +0.122] beats | +0.108 [+0.082, +0.133] beats | +0.112 [+0.085, +0.139] beats | +0.113 [+0.084, +0.141] beats |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | Hill of Towie | −0.112 [−0.192, −0.050] loses | −0.123 [−0.208, −0.054] loses | −0.128 [−0.217, −0.057] loses | −0.128 [−0.205, −0.065] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | Kelmarsh | −0.385 [−0.476, −0.310] loses | −0.345 [−0.432, −0.266] loses | −0.327 [−0.411, −0.247] loses | −0.321 [−0.417, −0.234] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | Penmanshiel | −0.253 [−0.325, −0.200] loses | −0.265 [−0.338, −0.208] loses | −0.271 [−0.343, −0.213] loses | −0.289 [−0.364, −0.234] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | MAE | farm average | −0.250 [−0.295, −0.209] loses | −0.245 [−0.292, −0.204] loses | −0.244 [−0.291, −0.201] loses | −0.250 [−0.296, −0.206] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | Hill of Towie | −0.204 [−0.284, −0.138] loses | −0.205 [−0.295, −0.135] loses | −0.206 [−0.298, −0.132] loses | −0.197 [−0.276, −0.133] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | Kelmarsh | −0.510 [−0.613, −0.421] loses | −0.452 [−0.549, −0.364] loses | −0.424 [−0.517, −0.336] loses | −0.408 [−0.510, −0.311] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | Penmanshiel | −0.457 [−0.547, −0.384] loses | −0.465 [−0.561, −0.386] loses | −0.470 [−0.568, −0.392] loses | −0.487 [−0.597, −0.407] loses |
| fine-tuned WindFM, unseen farm vs gradient boosting, unseen farm | probabilistic score | farm average | −0.393 [−0.447, −0.346] loses | −0.379 [−0.435, −0.331] loses | −0.374 [−0.430, −0.325] loses | −0.373 [−0.427, −0.323] loses |
| C1 vs fitted power curve | MAE | Hill of Towie | +0.157 [+0.131, +0.188] beats | +0.154 [+0.127, +0.185] beats | +0.151 [+0.123, +0.184] beats | +0.147 [+0.118, +0.180] beats |
| C1 vs fitted power curve | MAE | Kelmarsh | +0.141 [+0.119, +0.167] beats | +0.139 [+0.118, +0.164] beats | +0.136 [+0.116, +0.161] beats | +0.131 [+0.111, +0.156] beats |
| C1 vs fitted power curve | MAE | Penmanshiel | +0.170 [+0.124, +0.213] beats | +0.170 [+0.127, +0.211] beats | +0.171 [+0.128, +0.210] beats | +0.170 [+0.122, +0.214] beats |
| C1 vs fitted power curve | MAE | farm average | +0.157 [+0.137, +0.178] beats | +0.155 [+0.136, +0.176] beats | +0.154 [+0.134, +0.175] beats | +0.151 [+0.129, +0.172] beats |
| C1 vs fitted power curve | probabilistic score | Hill of Towie | +0.350 [+0.318, +0.382] beats | +0.346 [+0.315, +0.379] beats | +0.344 [+0.312, +0.379] beats | +0.340 [+0.308, +0.375] beats |
| C1 vs fitted power curve | probabilistic score | Kelmarsh | +0.355 [+0.339, +0.376] beats | +0.354 [+0.338, +0.373] beats | +0.352 [+0.337, +0.371] beats | +0.348 [+0.333, +0.366] beats |
| C1 vs fitted power curve | probabilistic score | Penmanshiel | +0.376 [+0.342, +0.409] beats | +0.377 [+0.344, +0.409] beats | +0.377 [+0.345, +0.408] beats | +0.376 [+0.340, +0.409] beats |
| C1 vs fitted power curve | probabilistic score | farm average | +0.361 [+0.342, +0.379] beats | +0.359 [+0.341, +0.378] beats | +0.358 [+0.340, +0.377] beats | +0.355 [+0.337, +0.373] beats |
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
| small transformer, unseen farm vs library power curve | MAE | Hill of Towie | −0.246 [−0.374, −0.151] loses | −0.248 [−0.372, −0.156] loses | −0.251 [−0.367, −0.161] loses | −0.268 [−0.378, −0.178] loses |
| small transformer, unseen farm vs library power curve | MAE | Kelmarsh | +0.080 [+0.024, +0.136] beats | +0.081 [+0.024, +0.137] beats | +0.081 [+0.024, +0.138] beats | +0.082 [+0.021, +0.138] beats |
| small transformer, unseen farm vs library power curve | MAE | Penmanshiel | +0.031 [+0.003, +0.060] beats | +0.031 [+0.003, +0.060] beats | +0.031 [+0.004, +0.058] beats | +0.030 [+0.008, +0.052] beats |
| small transformer, unseen farm vs library power curve | MAE | farm average | −0.024 [−0.055, +0.006] tie | −0.024 [−0.055, +0.005] tie | −0.025 [−0.055, +0.004] tie | −0.029 [−0.057, −0.002] loses |
| small transformer, unseen farm vs library power curve | probabilistic score | Hill of Towie | +0.005 [−0.097, +0.078] tie | +0.003 [−0.092, +0.073] tie | +0.001 [−0.090, +0.068] tie | −0.014 [−0.099, +0.054] tie |
| small transformer, unseen farm vs library power curve | probabilistic score | Kelmarsh | +0.298 [+0.252, +0.343] beats | +0.297 [+0.250, +0.344] beats | +0.298 [+0.250, +0.344] beats | +0.298 [+0.248, +0.344] beats |
| small transformer, unseen farm vs library power curve | probabilistic score | Penmanshiel | +0.213 [+0.184, +0.245] beats | +0.212 [+0.184, +0.244] beats | +0.212 [+0.184, +0.242] beats | +0.210 [+0.185, +0.235] beats |
| small transformer, unseen farm vs library power curve | probabilistic score | farm average | +0.188 [+0.161, +0.213] beats | +0.187 [+0.161, +0.212] beats | +0.186 [+0.161, +0.210] beats | +0.182 [+0.158, +0.204] beats |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | Hill of Towie | −0.228 [−0.358, −0.134] loses | −0.230 [−0.354, −0.139] loses | −0.232 [−0.350, −0.144] loses | −0.247 [−0.356, −0.158] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | Kelmarsh | −0.184 [−0.235, −0.132] loses | −0.184 [−0.236, −0.133] loses | −0.185 [−0.238, −0.137] loses | −0.189 [−0.242, −0.143] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | Penmanshiel | −0.221 [−0.284, −0.159] loses | −0.221 [−0.282, −0.158] loses | −0.221 [−0.281, −0.159] loses | −0.223 [−0.280, −0.162] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | MAE | farm average | −0.212 [−0.257, −0.169] loses | −0.213 [−0.258, −0.171] loses | −0.214 [−0.258, −0.172] loses | −0.220 [−0.262, −0.181] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | Hill of Towie | −0.254 [−0.391, −0.154] loses | −0.256 [−0.389, −0.159] loses | −0.258 [−0.384, −0.162] loses | −0.275 [−0.391, −0.182] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | Kelmarsh | −0.228 [−0.288, −0.168] loses | −0.230 [−0.291, −0.171] loses | −0.232 [−0.293, −0.174] loses | −0.237 [−0.301, −0.185] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | Penmanshiel | −0.278 [−0.333, −0.220] loses | −0.279 [−0.332, −0.221] loses | −0.279 [−0.332, −0.223] loses | −0.282 [−0.333, −0.229] loses |
| small transformer, unseen farm vs gradient boosting, unseen farm | probabilistic score | farm average | −0.256 [−0.304, −0.212] loses | −0.257 [−0.304, −0.214] loses | −0.259 [−0.305, −0.217] loses | −0.267 [−0.310, −0.227] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | Hill of Towie | +0.095 [+0.034, +0.165] beats | +0.087 [+0.022, +0.156] beats | +0.085 [+0.019, +0.154] beats | +0.096 [+0.038, +0.162] beats |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | Kelmarsh | −0.170 [−0.270, −0.085] loses | −0.136 [−0.230, −0.054] loses | −0.119 [−0.209, −0.041] loses | −0.111 [−0.206, −0.030] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | Penmanshiel | −0.027 [−0.068, +0.009] tie | −0.036 [−0.081, +0.001] tie | −0.041 [−0.086, −0.003] loses | −0.054 [−0.103, −0.012] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | MAE | farm average | −0.031 [−0.066, +0.004] tie | −0.027 [−0.064, +0.008] tie | −0.025 [−0.060, +0.009] tie | −0.024 [−0.060, +0.011] tie |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | Hill of Towie | +0.040 [−0.029, +0.118] tie | +0.040 [−0.031, +0.117] tie | +0.041 [−0.030, +0.118] tie | +0.061 [−0.002, +0.134] tie |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | Kelmarsh | −0.230 [−0.341, −0.134] loses | −0.180 [−0.285, −0.089] loses | −0.156 [−0.256, −0.069] loses | −0.139 [−0.241, −0.050] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | Penmanshiel | −0.140 [−0.209, −0.085] loses | −0.146 [−0.219, −0.086] loses | −0.149 [−0.223, −0.088] loses | −0.159 [−0.233, −0.096] loses |
| fine-tuned WindFM, unseen farm vs small transformer, unseen farm | probabilistic score | farm average | −0.109 [−0.153, −0.067] loses | −0.097 [−0.140, −0.054] loses | −0.091 [−0.133, −0.051] loses | −0.084 [−0.127, −0.043] loses |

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
| gradient boosting without history | 65,036 | 4,000,000 | 84.5% | 1.7% | 0.5% |
| A for an unseen farm, trained without Hill of Towie | 30,527 | 4,000,000 | 96.0% | 1.9% | 0.0% |
| A for an unseen farm, trained without Kelmarsh | 55,446 | 4,000,000 | 74.5% | 0.6% | 0.2% |
| A for an unseen farm, trained without Penmanshiel | 44,099 | 4,000,000 | 79.3% | 2.8% | 0.2% |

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
| gradient boosting without history | 15.2 / −6.8 | 7.1 / −0.6 | 8.5 / −0.6 | 8.9 / +0.3 |
| persistence | 20.9 / +0.6 | 12.4 / +0.4 | 17.3 / +0.9 | 21.8 / +0.3 |
| fitted power curve | 16.5 / −6.4 | 8.8 / −2.0 | 10.2 / −1.3 | 11.7 / +1.4 |

The same for B, next to the untouched published WindFM:

| Method | Q1 (1582) | Q2 (1785) | Q3 (1526) | Q4 (1661) |
|---|---|---|---|---|
| B2 | 15.6 / +0.3 | 8.2 / +0.1 | 10.6 / +2.2 | 12.2 / +1.4 |
| published WindFM | 18.3 / +1.9 | 11.0 / +4.0 | 14.8 / +6.6 | 21.7 / +7.6 |
| persistence | 20.9 / +0.6 | 12.4 / +0.4 | 17.3 / +0.9 | 21.8 / +0.3 |
| fitted power curve | 16.5 / −6.4 | 8.8 / −2.0 | 10.2 / −1.3 | 11.7 / +1.4 |

The same for C, next to C with the history of another window:

| Method | Q1 (1582) | Q2 (1785) | Q3 (1526) | Q4 (1661) |
|---|---|---|---|---|
| C1 | 14.7 / −3.4 | 6.9 / −0.6 | 8.8 / +0.8 | 9.6 / +0.4 |
| C with shuffled history | 15.7 / −5.0 | 7.0 / −0.1 | 8.9 / +0.6 | 10.4 / +1.9 |
| A2 | 14.5 / −5.9 | 7.0 / −0.5 | 8.4 / −0.5 | 8.8 / +0.2 |
| persistence | 20.9 / +0.6 | 12.4 / +0.4 | 17.3 / +0.9 | 21.8 / +0.3 |
| fitted power curve | 16.5 / −6.4 | 8.8 / −2.0 | 10.2 / −1.3 | 11.7 / +1.4 |

### B's models for an unseen farm

Each was trained with B2's settings on the training windows of the other two
farms. Its history is the weather of the 240 h before the origin, smoother
than measured SCADA, so its training loss is not comparable with B's.

| Model | Training windows | Steps | Training time | Training loss, last 200 steps |
|---|---|---|---|---|
| B for an unseen farm, trained without Hill of Towie | 30,527 | 1,908 | 13 min | 2.51 |
| B for an unseen farm, trained without Kelmarsh | 55,446 | 3,468 | 22 min | 2.20 |
| B for an unseen farm, trained without Penmanshiel | 44,099 | 2,760 | 18 min | 2.24 |

### C's models for an unseen farm

Each was trained with C1's settings on the training windows of the other two
farms, with its own input scaling.

| Model | Training windows | Steps | Training time |
|---|---|---|---|
| C for an unseen farm, trained without Hill of Towie | 30,527 | 4,770 | 7 min |
| C for an unseen farm, trained without Kelmarsh | 55,446 | 8,670 | 13 min |
| C for an unseen farm, trained without Penmanshiel | 44,099 | 6,900 | 10 min |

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
recalibrated, with a rolling correction fitted on the daily windows that
ended before each origin (the protocol's third amendment). What happened in
the test is under [What this does and does not
show](#what-this-does-and-does-not-show).
<!-- check_doc_numbers: end -->

## What is frozen and what was scored

<!-- check_doc_numbers: start -->
- **Design A is frozen** in
  [`outputs/study/frozen/A.json`](../outputs/study/frozen/A.json): the chosen
  configuration A2, the model files of A, A without history and the
  variant for an unseen farm with their MD5s, the training command and commit, and
  the MD5 of every training input. The prediction store accepts 2024 and 2025
  predictions of A only from those files. Its predictions for the test,
  confirmation and daily windows are stored and were scored once.
- **Design B is frozen** in
  [`outputs/study/frozen/B.json`](../outputs/study/frozen/B.json): the chosen
  configuration B2, the model files of B and of the variant for an unseen farm
  with their MD5s, the training commands and commit, and the MD5 of every
  training input. Its predictions for the test, confirmation and dense
  windows are stored and were scored once; the unseen-farm variant's
  for the 2024 test and daily windows from 24 March 2024 12:00 UTC on, the
  first whose 240 h of history the held runs cover.
- **Design C is frozen** in
  [`outputs/study/frozen/C.json`](../outputs/study/frozen/C.json), the same
  way: the chosen configuration C1, the model files of C and of the
  variant for an unseen farm with their MD5s, the training commands and commit,
  and the MD5 of every training input. Its predictions for the test,
  confirmation and daily windows are stored and were scored once; the
  unseen-farm variant's, like B's, for the 2024 test and daily windows from
  24 March 2024 12:00 UTC on.
- **Published WindFM** has been run on the 2024 test and 2025 confirmation
  windows (seed 0, 50 samples) and its forecasts stored as quantiles; on
  Kelmarsh and Penmanshiel they reproduce the stored forecasts. The one
  scoring scored them with the rest; their Kelmarsh and Penmanshiel
  windows of 2024 had been scored before, by the benchmark. For B's reference
  point it was also run on the 2023 validation windows, with B's sampler.
- **The daily test sets (the dense grids)** are built: one window a day per turbine at 00 UTC, each
  with the issued run of 12 UTC the day before
  ([study_protocol.md, Changes](study_protocol.md#changes)).
- **Scored once**: one execution of `scripts/study_score_once.py` scored every
  design and baseline on the 2024 and 2025 windows (above), the only time any
  design was scored on those years. Every baseline but the fitted curve had
  been scored before on the Kelmarsh and Penmanshiel windows of 2024, by the
  benchmark and again by the scorer check
  ([`scorer_check.json`](../outputs/study/scorer_check.json)). Nothing is left
  to score; under the protocol no design, configuration, prediction or
  scoring rule changes now.
<!-- check_doc_numbers: end -->
