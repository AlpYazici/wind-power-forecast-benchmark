# WindSight

WindSight is a web app and API that charts a wind turbine's expected hourly
power output for the next seven days at any location. You pick a point on a
map and a turbine model; WindSight takes the last ten days of weather at that
point from Open-Meteo, converts it into the power that turbine would have
produced, and asks WindFM, a published pretrained model for wind power, to
continue that series for 168 hours. It draws 30 possible futures and charts
their median with 5th–95th and 25th–75th percentile bands.

<!-- check_doc_numbers: start -->
It has been checked against measured output from three wind farms: Hill of
Towie (Scotland, 21 turbines, 2020), Kelmarsh (England, 6 turbines, 2024) and
Penmanshiel (Scotland, 5 turbines, 2024). A fourth open dataset, La Haute Borne,
could not be scored. In short: given each turbine's own measured
history, WindFM's mean absolute error one day ahead was significantly lower
than persistence's only at Hill of Towie. Pooled over the three farms with each
farm weighted equally, it was significantly lower than persistence's only 3
and 7 days ahead; it beat climatology on MAE up to 3 days ahead but lost
to it on RMSE 7 days ahead, tied a standard persistence-to-climatology
reference on MAE and lost to that reference on RMSE at every horizon. At
Kelmarsh and Penmanshiel a plain physical forecast, an ECMWF weather forecast issued before each window with its
hub-height wind put through the power curve, beat WindFM on MAE and RMSE at
every horizon up to 7 days. The app's own pipeline, which builds WindFM's
history from weather, had no significantly lower MAE than WindFM on
measured history at any farm, a significantly higher one at Kelmarsh at
every horizon and at Penmanshiel 3 days ahead, and its bands are too
narrow. Details are in
[How well it works](#how-well-it-works) and
[docs/evaluation.md](docs/evaluation.md).

<!-- check_doc_numbers: end -->

## What comes from where

| Part | Source |
|---|---|
| Forecasting model | [WindFM](https://github.com/shiyu-coder/WindFM) (Fan et al., 2025). The code is a git submodule (`WindFM/`); the weights are downloaded from Hugging Face (`NeoQuasar/WindFM`, `NeoQuasar/WindFM-Tokenizer`). The app and the evaluation use the published weights as they are. |
| Weather and elevation | [Open-Meteo](https://open-meteo.com/) forecast API (past 10 days and the next 7), historical archive API and single-runs API (archived forecasts; both for the backtest) and elevation API. No API key. |
| Power curves | 6 published curves from the Open Energy Database turbine library (ODbL-1.0), 1 curve fitted here to Hill of Towie SCADA, 6 generic placeholders. See [Available turbines](#available-turbines). |
| Evaluation data | Hill of Towie, Kelmarsh and Penmanshiel wind farm open datasets (Zenodo records 22662930, 16807551 and 16807304, CC-BY-4.0). Not included in the repository. |
| Written for this project | The forecast pipeline (`src/pipeline/predictor.py`), the Open-Meteo client with hub-height wind and air density (`src/api/weather.py`), turbine specs and power-curve handling (`src/data/turbine_db.py`), the FastAPI backend (`api.py`), the Next.js frontend (`frontend/`), the dataset loaders (`src/data/*_loader.py`), the evaluation code (`scripts/evaluate.py`, `scripts/evaluate_app.py`, `scripts/evaluate_nwp.py`, `scripts/pooled_evaluation.py`, `src/evaluation/`), the power-curve fit (`scripts/fit_power_curve.py`), the timing script and the tests. |

## How a forecast is made

```
Location (lat/lon) + turbine
  -> Open-Meteo: hourly weather for the past 10 days and the next 7
  -> hub-height wind (power law from 10 m and 80 m wind), air density
  -> history: past hub-height wind through the turbine's power curve = "power"
  -> WindFM: 30 sampled continuations of that history, 168 hours each
  -> each sample clipped to [0, rated power], set to 0 below cut-in / above cut-out
  -> median and 5th/25th/75th/95th percentiles per hour
```

1. **Weather.** `src/api/weather.py` fetches hourly wind at 10 m and 80 m,
   wind direction, 2 m temperature and surface pressure. It extrapolates wind
   to the turbine's hub height with a power law whose exponent comes from the
   10 m and 80 m wind, and computes air density from pressure and temperature.
2. **History.** The app has no measured power for an arbitrary location, so it
   builds one: the hub-height wind of the past hours (240 to 263 of them,
   depending on the time of day) is run through the turbine's power curve.
3. **WindFM.** The model receives six features per past hour (wind speed,
   direction, this synthetic power, air density, temperature, pressure) and
   the timestamps of the next 168 hours. It does **not** receive the weather
   forecast for those hours. It samples 30 futures (temperature 1, top-p 1,
   that is plain sampling without truncation).
4. **Post-processing.** Each sample is clipped to [0, rated power] and set to
   0 in hours where the forecast wind is below cut-in or above cut-out. This
   is the only place where the 7-day weather forecast is used.
5. **Output.** `p50` is the median of the samples in each hour and
   `p5`/`p25`/`p75`/`p95` are the empirical percentiles. Daily energy and
   capacity factor are computed from the hourly median.

<!-- check_doc_numbers: start -->
The band is the spread of 30 sampled futures, not a calibrated confidence
interval. Even with perfectly calibrated samples, the 5th–95th percentile of
30 samples would contain the outcome only about 84% of the time
(0.9 × 29/31). In the backtests below it held 71–73% at Hill of Towie,
77–79% at Kelmarsh and 54–56% at Penmanshiel.

<!-- check_doc_numbers: end -->

If the model cannot run (missing weights, import error, weather or inference
failure), `POST /forecast` returns HTTP 503 with the reason and no numbers.
There is no silent fallback. For frontend work without the model, start the
API with `WINDSIGHT_DEMO_MODE=1`: it then returns the Open-Meteo wind forecast
through the power curve with hand-set bands, marked `"source": "demo"`.

## How well it works

All numbers come from files in [`outputs/evaluation/`](outputs/evaluation/);
the method, every table and the caveats are in
[docs/evaluation.md](docs/evaluation.md).

**Data and windows.** Hill of Towie wind farm, Scotland: all 21 Siemens
SWT-2.3-VS-82 turbines (2.3 MW), hourly means of the 2020 SCADA. Each turbine
gets a forecast origin every 30 days, staggered across turbines, giving 216
seven-day windows that start at 216 different times. A window is used only if
all 240 hours of history and 168 hours of target are present. The
climatology and blend baselines are fitted on 2019 only. WindFM draws 50
samples per window (seed 0, Apple MPS); the app's default of 30 is scored from
the first 30 of them.

**Two ways of feeding WindFM.**
- *Measured history*: the turbine's own SCADA (wind, yaw as direction, power,
  density, temperature) for the 240 hours before the origin. This tests the
  model, not the app.
- *App pipeline*: the app's own code path (`scripts/evaluate_app.py`), with
  history built from Open-Meteo archive weather through the power curve, as
  the app does. Open-Meteo has no archived hub-height forecasts for this site
  in 2020 (only JMA GSM's coarse 10 m wind, see
  [docs/data.md](docs/data.md)), so the forecast-hour wind that the app uses
  to zero calm hours could only be the archive (analysed) wind, which the
  live app does not have. The app row below therefore uses clipping only and
  no weather of the forecast hours.

**Mean absolute error, MW (share of the 2.3 MW rating), 216 windows:**

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM on measured turbine history | 0.445 (19.3%) | 0.485 (21.1%) | 0.503 (21.9%) | 0.534 (23.2%) |
| **App pipeline: WindFM on weather-derived history** | **0.436 (18.9%)** | **0.482 (20.9%)** | **0.503 (21.9%)** | **0.522 (22.7%)** |
| Persistence (last measured hour, repeated) | 0.479 (20.8%) | 0.557 (24.2%) | 0.600 (26.1%) | 0.646 (28.1%) |
| Climatology (turbine's 2019 mean) | 0.576 (25.0%) | 0.573 (24.9%) | 0.575 (25.0%) | 0.572 (24.9%) |
| Persistence-to-climatology blend | 0.459 (20.0%) | 0.504 (21.9%) | 0.527 (22.9%) | 0.549 (23.9%) |
| Weather only: archive wind of the forecast hours through the power curve (approximate upper bound, not a forecast) | 0.251 (10.9%) | 0.250 (10.9%) | 0.251 (10.9%) | 0.250 (10.9%) |

**Root mean squared error, MW:**

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| WindFM on measured turbine history | 0.636 | 0.683 | 0.703 | 0.738 |
| **App pipeline: WindFM on weather-derived history** | **0.622** | **0.677** | **0.698** | **0.714** |
| Persistence | 0.710 | 0.792 | 0.840 | 0.884 |
| Climatology (2019 mean) | 0.698 | 0.698 | 0.702 | 0.697 |
| Persistence-to-climatology blend | 0.589 | 0.634 | 0.658 | 0.675 |
| Weather only (approximate upper bound, not a forecast) | 0.392 | 0.386 | 0.387 | 0.389 |

The blend is a standard reference for wind power forecasts
(climatology + ρ(k) × (last value − climatology), with ρ(k) the lag-k
autocorrelation of the turbine's 2019 power). The weather-only row uses
analysed wind of the forecast hours, which no forecast has. It is only an
approximate upper bound: at Kelmarsh and Penmanshiel an issued forecast
through the library curve did better than the analysed wind from 24 to
72 h ([docs/evaluation.md](docs/evaluation.md#an-issued-weather-forecast-and-the-app-pipeline-at-kelmarsh-and-penmanshiel)).

**What this shows at Hill of Towie** (skill = 1 − error of WindFM / error
of the reference; 95% block-bootstrap intervals over forecast windows):

- **Against persistence:** WindFM on measured history had a 7.2% lower MAE at
  24 h (95% CI 0.2% to 13.5%) and 17.4% lower at 168 h. A second sampling
  seed gave 7.4% at 24 h; pooled over both seeds the 24 h result is 7.3%
  (0.7% to 13.3%). The app pipeline was 19.2% lower at 168 h. At 24 h it was
  9.1% lower (0.2% to 16.4%), but that is not robust: the second seed gave
  8.1% with an interval including 0, and both seeds pooled give 8.6%
  (−0.2% to 15.7%).
- **Against climatology:** 22.7% lower MAE at 24 h for WindFM on measured
  history; at 168 h the MAE difference is a tie and its RMSE is 5.9% higher.
- **Against the blend:** no significant MAE difference at any horizon for
  WindFM on measured history, and an RMSE 7% to 9% *higher* at every horizon.
  The app pipeline's 24 h MAE was 5.1% lower than the blend's, with an
  interval that touches 0 (0.0% to 10.6%) and a tie with the second seed;
  its RMSE was 6% to 7% higher at every horizon.
- **Weather-derived vs measured history:** no significant MAE difference
  (skill +0.019, 95% CI −0.037 to +0.068 at 24 h). Conditions favoured the
  weather history: the power curve was fitted to this farm's 2019 SCADA and
  the history is archive weather, not the live forecast API.
- **Bands:** WindFM's 5th–95th percentile band on measured history held
  82.7% (24 h) to 86.0% (168 h) of measured hours, against 86.5% expected for
  a calibrated 50-sample band. The app's band at its default 30 samples held
  70.6% to 72.8%, against about 84% expected: too narrow.
- **Where the information is:** putting the analysed wind of the forecast
  hours through the power curve halves the error. WindFM, as the app uses it,
  only continues the recent past; the obvious next step is to give it the
  weather forecast.

<!-- check_doc_numbers: start -->
**Two more farms.** The measured-history run was repeated, with the same
script and protocol, on Kelmarsh (6 Senvion MM92, 2.05 MW) and Penmanshiel
(Senvion MM82, turbines T11–T15) in 2024, with 2023 as the reference year.
WindFM on measured history: MAE in MW
(share of the rating), MAE skill against each baseline (seed 0; the 95%
block-bootstrap interval decides the verdict) and 5–95% band coverage:

| Farm, test year (windows) | WindFM MAE, 24 h / 168 h | vs persistence, 24 h / 168 h | vs climatology, 24 h / 168 h | vs blend, 24 h / 168 h | 5–95% band coverage |
|---|---|---|---|---|---|
| Hill of Towie 2020 (216) | 0.445 (19.3%) / 0.534 (23.2%) | +0.072 beats / +0.174 beats | +0.227 beats / +0.067 tie | +0.031 tie / +0.029 tie | 82.7–86.0% |
| Kelmarsh 2024 (51) | 0.355 (17.3%) / 0.463 (22.6%) | +0.033 tie / +0.089 tie | +0.312 beats / +0.068 tie | +0.089 beats / +0.005 tie | 79.7–80.7% |
| Penmanshiel 2024 (45) | 0.451 (22.0%) / 0.551 (26.9%) | −0.015 tie / +0.087 tie | +0.196 tie / +0.008 tie | −0.015 tie / −0.038 tie | 77.6–78.9% |

- **Persistence:** the Hill of Towie advantage did not carry over. WindFM
  ties persistence at every horizon at Kelmarsh; at Penmanshiel it beats
  persistence only at 72 h with seed 0, a tie with a second seed.
- **Climatology:** at Penmanshiel WindFM never beat the climatological mean
  on MAE; it lost to it on RMSE at 72 and 168 h and, as a probabilistic
  forecast, on CRPS against the climatological distribution at 168 h.
- **Blend:** Kelmarsh's day-ahead MAE win (+0.084, 95% CI +0.007 to +0.159
  over two seeds) is the only MAE win over the blend on the three farms. On
  RMSE WindFM loses to the blend at every horizon at Hill of Towie and
  Penmanshiel, and at 168 h at Kelmarsh.
- **Bands:** too narrow on both farms at every horizon, against about 86.5%
  for a calibrated 50-sample band.
- With 51 and 45 windows the intervals are wider than at Hill of Towie, so
  many of these ties mean the data cannot tell. A third new dataset, La Haute
  Borne, could not be scored: its published files have calm hours removed
  and no wind direction or temperature.

**Against an issued weather forecast.** For 2024 Open-Meteo keeps whole
ECMWF IFS HRES runs from 14 March on, so Kelmarsh (39 windows) and
Penmanshiel (35) could also be scored against the usual physical reference:
the run initialised 12 h before each window's origin (leads 12–179 h), its wind
brought to each turbine's hub height and put through a power curve
(`scripts/evaluate_nwp.py`). MAE in MW (share of the 2.05 MW rating) on
those windows:

| Farm (windows) | Forecast → library curve, 24 h / 168 h | Forecast → curve fitted on 2023 SCADA, 24 h / 168 h | WindFM on measured history, 24 h / 168 h | WindFM's MAE skill against the forecast (library curve), 24 h / 168 h |
|---|---|---|---|---|
| Kelmarsh (39) | 0.217 (10.6%) / 0.311 (15.2%) | 0.224 (10.9%) / 0.317 (15.5%) | 0.325 (15.9%) / 0.420 (20.5%) | −0.500 loses / −0.349 loses |
| Penmanshiel (35) | 0.288 (14.0%) / 0.385 (18.8%) | 0.222 (10.8%) / 0.344 (16.8%) | 0.424 (20.7%) / 0.525 (25.6%) | −0.473 loses / −0.365 loses |

- WindFM loses to the forecast on MAE and RMSE at every horizon on both
  farms, with both curves and two sampling seeds. On CRPS (the forecast's
  absolute error) it ties in 12 of 16 comparisons and loses in 4.
- The forecast beats persistence and the blend on MAE at every horizon. For
  the MM82 the library has only a generic curve; a curve fitted on
  Penmanshiel's 2023 SCADA lowered the forecast's day-ahead MAE by 23%.
- The app's own pipeline, run on all windows of both farms, had a higher
  MAE than WindFM on measured history at Kelmarsh (by 16% to 24%) and tied
  it at Penmanshiel except at 72 h; its bands held 79–81% of measured hours
  at Kelmarsh and 64–68% at Penmanshiel.
- Hill of Towie 2020 has no such forecast on Open-Meteo, so its
  weather-driven reference stays the archive (analysed) wind, an
  approximate upper bound.

**All three farms pooled.** `scripts/pooled_evaluation.py` pools the stored
per-window errors of the three farms (312 windows), each as a share of its
farm's rated power. It pools them two ways: by window, where Hill of Towie's
216 windows dominate, and as a farm average, where each farm counts once.
Skill of WindFM on measured history (seed 0; the verdict comes from a 95%
interval that resamples the 14-day blocks of each farm; the farm counts are
the per-farm verdicts, out of the farms with a result):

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
- **Climatology:** in both weightings WindFM beats it on MAE up to 72 h but
  loses to it on RMSE at 168 h, as it does at Hill of Towie and Penmanshiel
  on their own.
- **Blend:** in both weightings WindFM ties it on MAE and loses to it on
  RMSE at every horizon.
- **Error level:** WindFM's pooled day-ahead MAE is 19.4% of the rating by
  window and 19.6% as a farm average, against 20.5% and 20.1% for
  persistence and 20.1% and 20.2% for the blend.
- **Checks:** with a second sampling seed three wins in the farm average
  (none of them in this table) become ties. Resampling Kelmarsh and
  Penmanshiel by the same 14-day blocks of 2024, since they share its
  weather, turns the day-ahead win over persistence pooled by window into a
  tie. All pooled tables are in
  [docs/evaluation.md](docs/evaluation.md#all-farms-pooled).

## Limitations

- **Three farms, one year each.** WindFM and the app's own pipeline have
  been checked at Hill of Towie in 2020 and at Kelmarsh and Penmanshiel in
  2024 (51 and 45 windows), with one turbine model and one weather grid cell
  per farm; La Haute Borne could not be scored. The pooled figures describe
  these three farms, and pooled by window they are mostly Hill of Towie's.
  The app runs for any location Open-Meteo covers, but its accuracy
  elsewhere is unknown.
- **A plain weather forecast does better.** At Kelmarsh and Penmanshiel an
  issued ECMWF forecast through the power curve beat WindFM on MAE and
  RMSE at every horizon, so the app's current use of WindFM, which ignores
  the forecast weather apart from calm and storm hours, is not the better
  forecast there.
- **Conditions favour the app in the Hill of Towie backtest.** The
  SWT-2.3-VS-82 power curve was fitted on 2019 SCADA from the same turbines
  (out-of-sample only in time). The history is archive (analysis) weather,
  which can include observations made shortly after each hour; the live app
  uses the forecast API's past days. At other sites the app uses a published
  or generic curve.
- **At Hill of Towie the comparison of the two histories is tilted towards
  the weather history**: the measured-history input averages the yaw
  position into hours as plain numbers, so hours that straddle north get a
  wrong direction. The Kelmarsh and Penmanshiel loaders average the wind
  direction on the circle.
- **Sampling noise is not in the intervals.** The 95% intervals cover the
  choice of windows only. A second sampling seed changed WindFM's MAE skills
  on measured history by at most 0.002 and the app pipeline's by up to
  0.011, enough to turn the app's marginal 24 h wins into ties
  ([docs/evaluation.md](docs/evaluation.md#sampling-noise-and-bootstrap-block-length)).
  At Kelmarsh and Penmanshiel, with about a quarter of the windows, it moved
  WindFM's MAE skills by up to 0.012 and 0.020 and changed six verdicts
  whose bounds lay near 0. Only two seeds were run.
- **The 7-day weather forecast is not a model input.** It is used only to set
  power to 0 at calm or storm hours. In the Hill of Towie backtest this step
  lowered MAE by 5–6%, but only because it used analysed wind, so that gain
  is optimistic.
- **Bands are too narrow.** The app's 5–95% band at its default 30 samples
  held 54% to 79% of the measured hours on the three farms, where about 84%
  is expected, and
  WindFM's own band on measured history held 78–81% at Kelmarsh and
  Penmanshiel, where about 86.5% is expected.
- **WindFM loses to the persistence-to-climatology blend on RMSE** at every
  horizon, pooled over the three farms and at all three farms at 168 h.
- **Six of the 13 power curves are generic placeholders**, not manufacturer
  curves, and the rotor diameters, hub heights and cut-out speeds in
  `data/turbine_specs.json` have no cited source.
- **Response time.** One forecast takes about 9 s on an Apple M5 Pro (MPS) and
  about 28 s on its CPU.
- **Frontend.** The charts do not yet show the number of samples or the demo
  label; the API response carries both.

<!-- check_doc_numbers: end -->

## Quick start

### Prerequisites

- Python 3.11+
- Node.js 18+
- About 2 GB of disk space (model weights and dependencies)

### 1. Clone

```bash
git clone --recurse-submodules https://github.com/AlpYazici/windsight.git
cd windsight
```

### 2. Download the model weights

The WindFM weights are not in the repository. Download them from Hugging Face:

```bash
mkdir -p models/windfm models/windfm-tokenizer

# Model (~16 MB)
huggingface-cli download NeoQuasar/WindFM --local-dir models/windfm

# Tokenizer (~15 MB)
huggingface-cli download NeoQuasar/WindFM-Tokenizer --local-dir models/windfm-tokenizer
```

### 3. Install the Python dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt   # only for running the tests
```

### 4. Start the API

```bash
uvicorn api:app --port 8000
```

### 5. Start the frontend

```bash
cd frontend
npm install
npm run dev -- -p 3001
```

Open http://localhost:3001 in your browser.

## Usage

### Web interface

1. Search for a city or click on the map to select a location
2. Choose a turbine model from the dropdown (13 models)
3. Click **Generate Forecast**
4. The chart shows the median of the sampled WindFM forecasts (30 by default)
   with their 5th–95th and 25th–75th percentile bands

### API

```bash
# Health check
curl http://localhost:8000/health

# List available turbines
curl http://localhost:8000/turbines

# Generate forecast
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d '{"lat": 55.95, "lon": -3.19, "turbine_model": "Vestas V90"}'
```

`/health` reports `pipeline_available` and `pipeline_error`. The forecast
response includes:
- 168 hourly values in kW: `p50` (repeated as `power_kw`) and
  `p5`/`p25`/`p75`/`p95`, computed as described in
  [How a forecast is made](#how-a-forecast-is-made)
- daily energy (MWh) and capacity factor, both from the hourly median
- location metadata (elevation)
- `n_samples` and `band_method`, a sentence stating how the numbers were
  obtained
- `source` (`"windfm"`, or `"demo"` in demo mode) and `notice` (demo mode
  only). In demo mode `n_samples` is null and `band_method` says the bands
  are hand-set.

### Sample count and response time

`WINDSIGHT_SAMPLE_COUNT` sets how many futures are sampled per forecast
(default 30, minimum 20); from Python, pass `predict(..., sample_count=N)`.
One 7-day forecast for Hill of Towie (SWT-2.3-VS-82) on an Apple M5 Pro, with
weather fetched once and 8 repeats per row, measured with
`scripts/time_app_forecast.py`
([`outputs/evaluation/app_bands/`](outputs/evaluation/app_bands/)):

| Samples | Time per forecast, MPS (median) | 7-day energy: SD between repeats | Median line: SD between repeats (hourly mean) | 5–95% band coverage if perfectly calibrated |
|---|---|---|---|---|
| 20 | 6.9 s | 14.0 MWh (10%) | 266 kW | 81% |
| **30** | **9.3 s** | **11.5 MWh (9%)** | **192 kW** | **84%** |
| 40 | 11.8 s | 11.1 MWh (8%) | 166 kW | 86% |
| 50 | 14.3 s | 11.0 MWh (8%) | 160 kW | 86.5% |
| 100 | 28.4 s | 8.2 MWh (6%) | 123 kW | 88% |

- **Why 30:** it is the largest multiple of 10 that keeps a forecast under
  10 s on this machine. Each extra sample costs about 0.25 to 0.28 s. The
  first forecast after start-up took 1.5 to 1.8 s longer.
- **What fewer samples cost:** the band and the median move more between two
  runs on identical inputs. With 30 samples, the 7-day energy differed
  between repeats by 11.5 MWh (SD), about 9% of the mean. With 8 repeats,
  each SD in the table is itself uncertain by roughly a quarter.
- **Sampling speed:** samples are drawn 50 per forward pass. In passes of 10
  (the earlier setting), 30 samples took 13.0 s and 50 took 21.3 s.
- **On CPU** (same machine), 30 samples took 27.7 s and 50 took 45.0 s, about
  3 times slower than MPS. The device is chosen automatically: MPS if
  available, then CUDA, then CPU.

### Python

```python
from src.pipeline.predictor import predict

result = predict(lat=55.95, lon=-3.19, turbine_model="Vestas V90")
print(f"Capacity factor: {result.capacity_factor:.1%}")
print(f"7-day energy: {sum(result.daily_energy_mwh):.1f} MWh")
```

## WindFM

[WindFM](https://github.com/shiyu-coder/WindFM) (Fan et al., 2025) is an
8.1M-parameter model for wind power: a BSQ tokenizer (3.96M parameters) and
an autoregressive transformer (4.1M parameters). It takes six features per
hour (wind speed in m/s, wind direction in degrees, power in MW, air density
in kg/m³, temperature in K, pressure in Pa), normalises each input window by
its own mean and spread, accepts up to 512 hours of context and generates the
future token by token. WindSight uses it with temperature 1 and top-p 1.

Hang Fan, Yu Shi, Zongliang Fu, Shuo Chen, Wei Wei, Wei Xu and Jian Li
(2025). WindFM: An Open-Source Foundation Model for Zero-Shot Wind Power
Forecasting. arXiv:2509.06311.

## Available turbines

13 turbine models. Each power curve is labelled with where it comes from
(`power_curve_type` in `data/turbine_specs.json` and in `GET /turbines`):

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
  (`outputs/evaluation/power_curve_hot/fit_swt23vs82.json`).
- **Generic placeholder**: no public, redistributable curve was found. These
  are `rated × ((v − cut-in) / (rated speed − cut-in))³` up to rated speed and
  flat to cut-out; they are not manufacturer curves, and their cut-in, rated
  and cut-out speeds are unverified.

Power is zero below cut-in and above cut-out. Sources, licences, retrieval
dates and the rules used to set cut-in and rated speeds are in
`data/power_curves/README.md`.

## Reproducing the evaluation

`python scripts/download_data.py` puts the wind-farm files from Zenodo in
`data/<farm>/raw/` under their published names (git-ignored).

```bash
python -m src.data.hot_loader --zips data/hill_of_towie/raw/2020.zip
python -m src.data.hot_loader --zips data/hill_of_towie/raw/2019.zip --out reference.parquet

# WindFM on measured history, 216 windows (about 50 min on an M5 Pro)
python scripts/evaluate.py --datasets hill_of_towie --n_samples 50 \
    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 0 --device mps \
    --output_dir outputs/evaluation/baselines_hot2020

# The app's pipeline on the same windows (one Open-Meteo archive request, cached)
python scripts/evaluate_app.py --output_dir outputs/evaluation/app_pipeline_hot2020
```

Each result file stores the command that produced it. The Hill of Towie
WindFM run in `outputs/evaluation/baselines_hot2020/` was started through a
helper that fed `evaluate.py` the same hourly tables from pickles; its
`provenance.json` records how. The full list,
including the seed re-runs, the Kelmarsh and Penmanshiel runs (about
10 min each), the issued-forecast baseline and the pooled evaluation, is in
[docs/evaluation.md](docs/evaluation.md#reproduce).
`python scripts/check_doc_numbers.py` checks that every number this README
and docs/evaluation.md quote for the new farms and the pooled evaluation
comes from a stored result file or is a setting of the protocol.

## Reproduce the study

The forecasting study of [docs/study_protocol.md](docs/study_protocol.md)
(models that use the issued weather forecast) is built from public sources
only, in this order, from the repository root:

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
MD5 of every input and output, so a rebuilt file can be checked against the
one the study used. Nothing in these steps is random; the seeds of the later
stages are fixed in the protocol. What the files contain is described in
[docs/data.md](docs/data.md#the-forecasting-study).

Then the models and their scores ([docs/study.md](docs/study.md) reports
them). Validation scores use the analysed weather and are optimistic; the
2024 and 2025 windows are scored once, after every design is frozen.

```bash
for s in validation test test_dense confirmation confirmation_dense; do
    python scripts/study_baselines.py --split $s          # the six baselines, into the prediction store
done
python scripts/study_design_a.py                         # design A: 3 configurations, the no-history and app variants (1-2 h on 18 CPU cores)
python scripts/study_design_a.py --freeze                # outputs/study/frozen/A.json; committing it freezes A
for s in test confirmation test_dense confirmation_dense; do
    python scripts/study_design_a.py --predict $s         # the frozen models' predictions (not scored)
done
python scripts/study_published_windfm.py --device mps    # published WindFM on the test and confirmation windows (about 2 h)
python scripts/study_design_b.py --check_sampler         # design B's cached sampler against the published one (about 6 min on MPS)
python scripts/study_design_b.py --train                 # design B: B1-B3 fine-tuned from the published weights (about 1 h on MPS)
python scripts/study_design_b.py --validate              # 2023 validation, choice, untouched and shuffled-forecast runs (about 3 h)
python scripts/study_design_b.py --app                   # the app-eligible variant, leave one farm out (about 1.5 h)
python scripts/study_design_b.py --freeze                # outputs/study/frozen/B.json; committing it freezes B
for s in test confirmation test_dense confirmation_dense; do
    python scripts/study_design_b.py --predict $s         # the frozen models' predictions (not scored; about 1.3 h in all)
done
python scripts/study_score.py --split validation \
    --methods persistence,climatology,climatological_distribution,blend,nwp_library,nwp_fitted,A1,A2,A3,A_no_history,A_app,published_windfm,B1,B2,B3,B_shuffled_forecast,B_app \
    --skill A1:nwp_fitted,A2:nwp_fitted,A3:nwp_fitted,A2:A_no_history,A_app:nwp_library,B2:nwp_fitted,B2:published_windfm,B2:A2,B2:B_shuffled_forecast,B_app:nwp_library,B_app:A_app \
    --out outputs/study/scores_validation.json
python scripts/study_score.py --check_stored --out outputs/study/scorer_check.json
python scripts/study_tables.py                           # the tables of docs/study.md
python scripts/check_doc_numbers.py                      # every number of docs/study.md traced to outputs/study/
```

Predictions are stored per method and split under
`data/study/processed/predictions/` (19 quantiles per window and hour) and
models under `models/study/`, both git-ignored; their MD5s are in the JSON
files under `outputs/study/`. Every script uses seed 0. The design B steps
use MPS (`--device`; one MPS process at a time).

## Project structure

```
windsight/
├── api.py                    # FastAPI backend
├── frontend/                 # Next.js + React frontend
│   └── src/
│       ├── app/page.tsx      # Main dashboard
│       ├── components/       # Map, charts, selectors
│       └── lib/              # API client, types
├── src/
│   ├── api/weather.py        # Open-Meteo client, hub-height wind, air density
│   ├── data/turbine_db.py    # Turbine specs and power-curve lookup
│   ├── data/*_loader.py      # SCADA loaders (Hill of Towie, Kelmarsh and Penmanshiel, La Haute Borne)
│   ├── models/windfm_wrapper.py  # WindFM inference wrapper, device choice
│   ├── pipeline/predictor.py # End-to-end forecast pipeline
│   ├── evaluation/           # Metrics, block bootstrap, naive baselines
│   └── study/                # Study inputs with leakage guards, baselines, prediction store, recalibration,
│                             # design B's WindFM with a forecast input and its cached sampler
├── scripts/evaluate.py       # WindFM on measured history vs naive baselines
├── scripts/evaluate_app.py   # Backtest of the app's weather-driven pipeline
├── scripts/evaluate_nwp.py   # Issued weather forecast through the power curve, on the same windows
├── scripts/skill_robustness.py  # Skill across sampling seeds and bootstrap block lengths
├── scripts/pooled_evaluation.py # All scored farms pooled: errors, skill, farm counts
├── scripts/evaluation_tables.py # Result tables of docs/evaluation.md from an evaluate.py file
├── scripts/check_doc_numbers.py # Numbers quoted for the new farms and the study traced to the result files
├── scripts/fit_power_curve.py   # Method-of-bins curve fit (Hill of Towie; new farms via evaluate_nwp.py)
├── scripts/time_app_forecast.py # Forecast time and band repeatability vs sample count
├── scripts/farm_data_coverage.py   # Hours present and evaluation windows per farm
├── scripts/probe_forecast_archive.py # Archived weather forecasts on Open-Meteo per farm
├── scripts/check_la_haute_borne.py # Timestamp and gap checks of the La Haute Borne files
├── scripts/download_data.py  # The study's wind-farm files from Zenodo, MD5-checked
├── scripts/fetch_weather.py  # Open-Meteo ECMWF IFS analysis and issued runs for the study
├── scripts/build_hourly_tables.py # Multi-year hourly SCADA tables per farm
├── scripts/build_windows.py  # Window index of the study (farm, turbine, origin, split)
├── scripts/check_study_data.py # Power and direction against the analysed weather
├── scripts/study_baselines.py  # The study's baselines into the prediction store
├── scripts/study_design_a.py   # Design A: training, choice, freeze, predictions
├── scripts/study_design_b.py   # Design B: sampler check, fine-tuning, choice, freeze, predictions
├── scripts/study_published_windfm.py # Published WindFM on the study's test and confirmation windows
├── scripts/study_score.py      # The study's scorer: errors, skill, block bootstrap, calibration
├── scripts/study_tables.py     # Tables of docs/study.md from outputs/study/
├── data/turbine_specs.json   # 13 turbine specs, curve type and source per turbine
├── data/power_curves/        # Vendored oedb curves (ODbL-1.0) and source notes
├── docs/evaluation.md        # Evaluation method, all result tables, caveats
├── docs/data.md              # Wind-farm data: sources, years, coverage, archived forecasts
├── docs/study_protocol.md    # Pre-registered protocol of the forecasting study
├── docs/study.md             # The study's results so far
├── outputs/evaluation/       # Saved results, each with the command that made it
├── outputs/study/            # Reports and provenance of the study's data, scores and frozen designs
├── WindFM/                   # WindFM model code (git submodule)
└── models/                   # Model weights (not in the repository)
```

## Data sources

| Dataset | Turbines | Location | Source | Used here |
|---------|----------|----------|--------|-----------|
| Hill of Towie | 21 × Siemens SWT-2.3-VS-82 | Scotland | Zenodo record 22662930 (CC-BY-4.0) | Evaluation (2020), baselines and power-curve fit (2019); study 2017–2025 |
| Kelmarsh | 6 × Senvion MM92 | England | Zenodo record 16807551 (CC-BY-4.0) | Evaluation of WindFM on measured history (2024), baselines (2023); study 2017–2024 |
| Penmanshiel | 14 × Senvion MM82 | Scotland | Zenodo record 16807304 (CC-BY-4.0) | As Kelmarsh, turbines T11–T15 only (the only ones with 2024 data); study 2017–2024, T01–T10 in training only |
| La Haute Borne | 4 × Senvion MM82 | France | Mendeley Data vmyg4yp3s8 v2 (CC-BY-4.0) | Loader only: the published files are filtered and lack direction and temperature, so no evaluation window qualifies |

None of these datasets is included in the repository. Versions, checksums,
years and coverage are in [docs/data.md](docs/data.md).

## Licence

- **This repository's code** is MIT-licensed; see [LICENSE](LICENSE).
- **WindFM**: the model code is the `WindFM/` git submodule under its own MIT
  licence. The weights are downloaded from the authors' Hugging Face
  repositories (Quick start, step 2) and are not redistributed here.
- **Power curves**: `data/power_curves/oedb_power_curves.csv` and
  `data/power_curves/oedb_turbine_data.csv` are ODbL-1.0, not MIT:
  "Wind Turbine Library" (c) Reiner Lemoine Institut, as redistributed by
  windpowerlib; see `data/power_curves/README.md`.
- **Wind-farm datasets** (Hill of Towie, Kelmarsh, Penmanshiel, La Haute
  Borne) are CC BY 4.0 and are not redistributed in this repository; their
  sources are under [Data sources](#data-sources).
- **Open-Meteo** weather, elevation and geocoding data are CC BY 4.0; the
  dashboard credits Open-Meteo.
