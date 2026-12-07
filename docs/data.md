# Data: wind farms and archived weather forecasts

This page lists the SCADA datasets behind the benchmark, how they are turned
into hourly tables, how much of each year survives, and which archived
weather forecasts Open-Meteo holds for each farm. The Hill of Towie data are
described in [benchmark.md](benchmark.md#setup). No dataset is in the
repository: raw files go to `data/<farm>/raw/`, hourly tables to
`data/<farm>/processed/` (both git-ignored). Where every downloaded and
generated file lives, and what is in git, is under
[Storage layout](#storage-layout).
Raw numbers: [`outputs/benchmark/farm_data/`](../outputs/benchmark/farm_data/).
The data of the forecasting study (2017–2025, weather inputs, window index)
are in [their own section](#the-forecasting-study).

## Summary

| Farm | Turbines used | Reference / test year | Valid 7-day windows (grid origins) | Archived forecasts in the test year |
|---|---|---|---|---|
| Hill of Towie | 21 (T01–T21) | 2019 / 2020 | 216 (245) | JMA GSM only: 10 m wind, lead days 1–4 |
| Kelmarsh | 6 (KWF1–KWF6) | 2023 / 2024 | 51 (70) | Several models from 19 Jan / 4 Feb 2024, ECMWF IFS full runs from 14 Mar 2024 |
| Penmanshiel | 5 (T11–T15) | 2023 / 2024 | 45 (59) | As Kelmarsh |
| La Haute Borne | 4 | 2016 / 2017 | **0** (47) | JMA GSM only: 10 m wind, lead days 1–2 |

Windows are counted with `benchmark_measured_history.py`'s own grid (240 h of history, 168 h
ahead, an origin every 720 h per turbine, staggered over the turbines; every
hour must be present). The count reproduces Hill of Towie's 216 of 245.
**La Haute Borne cannot be scored with this protocol** (see
[La Haute Borne](#la-haute-borne)). Kelmarsh and Penmanshiel together give
96 windows, under half of Hill of Towie's 216, so their intervals will be
wider.

## Sources, versions, licences and checksums

All three datasets are CC BY 4.0. Only the years needed were downloaded
(2.78 GB in total). Zenodo publishes an MD5 per file and Mendeley a SHA-256;
every file below matched.

| Dataset | Record and version | File (as published) | Bytes | Checksum |
|---|---|---|---|---|
| Kelmarsh wind farm data | Zenodo 16807551 (doi 10.5281/zenodo.16807551), published 2025-08-12, latest version of concept record 5841833 | `Kelmarsh_SCADA_2023_5961.zip` | 716,099,870 | md5 `685d9589347d1866f6f2cfe45b9af4f4` |
| | | `Kelmarsh_SCADA_2024_5962.zip` | 704,598,245 | md5 `e9e3318f5b393d8596ff1801f8da0414` |
| | | `Kelmarsh_WT_static.csv` | 807 | md5 `af3a038f0f7fddfc1608ad0bfc8cf5ba` |
| | | `Kelmarsh_WT_dataSignalMapping.csv` | 3,150 | md5 `ca8fe399ab15ae7111d3214c632efd36` |
| Penmanshiel wind farm data | Zenodo 16807304 (doi 10.5281/zenodo.16807304), published 2025-08-13, latest version of concept record 5946807 | `Penmanshiel_SCADA_2023_WT_11-15_5964.zip` | 633,272,988 | md5 `813ad4635cf50b9d96b253ee53175086` |
| | | `Penmanshiel_SCADA_2024_WT_11-15_5966.zip` | 653,879,317 | md5 `e0a700cad1d45f4130272feaef244b12` |
| | | `Penmanshiel_WT_static.csv` | 2,029 | md5 `c4cd4191234c1a67a391fe5d2978256b` |
| La Haute Borne SCADA | Mendeley Data vmyg4yp3s8 version 2 (doi 10.17632/vmyg4yp3s8.2), published 2026-09-01; version 1 has no files | the single zip of version 2, saved as `la_haute_borne_scada_v2.zip` | 77,066,903 | sha256 `2291f5c6c9016b5f48543bf212567bf1690cc54db19b354683479ed1145ec9f9` |

Open-Meteo data (forecast probe, archive wind for the timestamp check) are
requested by the scripts below; the exact URLs are stored in their outputs.
Open-Meteo offers its API data under CC BY 4.0.

## Farms

From each dataset's static file.

| | Kelmarsh | Penmanshiel | La Haute Borne |
|---|---|---|---|
| Location | Northamptonshire, England | Scottish Borders, Scotland | Meuse, France |
| Turbines in the farm | 6 | 14 (T01, T02, T04–T15) | 4 |
| Turbines used | KWF1–KWF6 | T11–T15 | R80711, R80721, R80736, R80790 |
| Model | Senvion MM92 | Senvion MM82 | Senvion MM82 |
| Rated power | 2.05 MW | 2.05 MW | 2.05 MW |
| Rotor diameter | 92 m | 82 m | 82 m |
| Hub height | 78.5 m (KWF1, 2, 4, 5), 68.5 m (KWF3, 6) | 59 m | 80 m |
| Centroid of the turbines used | 52.4015 N, 0.9431 W | 55.9048 N, 2.2836 W (whole farm: 55.9037 N, 2.2920 W) | 48.4516 N, 5.5879 E |
| Elevation | 135–157 m | 205–228 m (T11–T15) | 411 m |

The Mendeley description places La Haute Borne in Villeneuve-d'Ascq; its
static file gives the Meuse coordinates above, which are used.

## Years

Decided before any year file was downloaded and before any model run on
these farms, and not changed afterwards.

- **Kelmarsh: reference 2023, test 2024.** The record covers 2016–2024.
  Open-Meteo's Previous Runs archive, the only one with forecasts at fixed
  lead times, starts in January 2024 for most models, so 2024 is the only full
  year with archived forecasts. The 2023 and 2024 files are of similar size.
- **Penmanshiel: reference 2023, test 2024, turbines T11–T15 only.** The
  record has 2024 data only for T11–T15 (`..._2024_WT_11-15_...`). For
  T01–T10 it has no 2024 file and splits 2023 into February, March, Q2 and
  Q3–Q4 files, with no January. The alternative, 2021/2022 with all 14
  turbines, has no archived lead-time forecasts. The subset is fixed by
  which files the publisher released, not by any score.
- **La Haute Borne: the last two full calendar years in the file.** The
  description says the upload covers 2013–2018, so 2017/2018 was expected.
  The files end on 13 January 2018, so the rule gives **reference 2016, test
  2017**.

## From 10-minute records to hourly tables

[`src/data/scada.py`](../src/data/scada.py) does the hourly step for the new
loaders. The output has the columns and units of Hill of Towie's
`hot_loader.py`: `TurbID`, `time` (UTC), `wind_speed` (m/s),
`wind_direction` (°), `power` (MW), `density` (kg/m³), `temperature` (K),
`pressure` (Pa).

- **Hour label.** Hour H holds the 10-minute periods that *end* at H:00 to
  H:50, which is what `hot_loader.py` produces from Hill of Towie's
  end-of-period stamps. Greenbyte (Kelmarsh, Penmanshiel) stamps the *start*
  of each period in UTC: the files run from 00:00 on 1 January to 23:50 on
  31 December. These loaders add 10 minutes before labelling. The year's last
  period therefore lands in an hour labelled 00:00 on 1 January of the next
  year, as in Hill of Towie's tables. Years are split by period start.
- **Cleaning, the same as Hill of Towie.** Records without wind speed or
  power are dropped, power is clipped to [0, rated] and wind speeds outside
  0–40 m/s are dropped. An hour needs at least one valid record. Hours missing
  any feature are dropped and nothing is filled, so gaps stay gaps and
  `benchmark_measured_history.py` skips any window that touches one.
- **Curtailment and downtime are not filtered**, as for Hill of Towie: the
  tables are the measured output, stops and curtailment included. The
  Greenbyte files carry lost-production and availability columns; they are
  not read.
- **Directions are averaged on the circle** (as unit vectors).
  `hot_loader.py` still averages Hill of Towie's yaw position as plain
  numbers, a flaw already noted in [benchmark.md](benchmark.md). It was
  left alone so that the committed Hill of Towie results stay reproducible;
  the study's tables average it on the circle.
- **Inputs per source.**

| | Hill of Towie | Kelmarsh, Penmanshiel | La Haute Borne |
|---|---|---|---|
| Wind speed | turbine wind speed (`AcWindSp` or `PrWindSp`) | `Wind speed (m/s)` | `Ws_avg` |
| Direction | yaw position (proxy) | `Wind direction (°)` | none (NaN) |
| Temperature | ambient (`AmbieTmp`) | `Nacelle ambient temperature (°C)` | none (NaN) |
| Pressure | standard atmosphere at 350 m | standard atmosphere at each turbine's elevation | standard atmosphere at 411 m |

- **Repeated records.** The 2023 and 2024 Greenbyte files repeat each
  timestamp about 40 times (2,174,760 rows for 52,560 periods in one turbine
  file). All repeats but one are empty in every column read and drop out. If
  a turbine and period still occurred twice, both records would be dropped;
  this happens only in La Haute Borne.
- **Temperature gaps cost windows.** The nacelle temperature is missing,
  while wind and power are present, for 622 turbine-hours in September 2024
  at Kelmarsh (102–104 h per turbine) and for 345 turbine-hours in December
  2024 at Penmanshiel (65–70 h per turbine). Those hours are dropped like
  any incomplete hour. Keeping them would add 2 and 4 windows. These counts
  come from the raw 2024 files and are not stored under `outputs/`.

## Coverage

Hours present out of the year's hours (8,760; 8,784 in 2016 and 2024), the
longest run of consecutive hours in the test year, and the valid windows
([`coverage.json`](../outputs/benchmark/farm_data/coverage.json)).

| Turbine | Reference year | Test year | Longest run, test year (h) | Windows / grid origins |
|---|---|---|---|---|
| Kelmarsh KWF1 | 8,753 (99.9%) | 8,664 (98.6%) | 2,026 | 10 / 12 |
| Kelmarsh KWF2 | 8,754 (99.9%) | 8,668 (98.7%) | 2,026 | 10 / 12 |
| Kelmarsh KWF3 | 8,728 (99.6%) | 8,664 (98.6%) | 2,026 | 8 / 12 |
| Kelmarsh KWF4 | 8,416 (96.1%) | 8,617 (98.1%) | 1,979 | 8 / 12 |
| Kelmarsh KWF5 | 8,717 (99.5%) | 8,659 (98.6%) | 2,026 | 7 / 11 |
| Kelmarsh KWF6 | 8,719 (99.5%) | 8,550 (97.3%) | 2,026 | 8 / 11 |
| Penmanshiel T11 | 8,737 (99.7%) | 8,654 (98.5%) | 2,421 | 8 / 12 |
| Penmanshiel T12 | 8,701 (99.3%) | 8,587 (97.8%) | 3,959 | 8 / 12 |
| Penmanshiel T13 | 8,732 (99.7%) | 8,702 (99.1%) | 5,553 | 10 / 12 |
| Penmanshiel T14 | 8,702 (99.3%) | 8,658 (98.6%) | 5,553 | 9 / 12 |
| Penmanshiel T15 | 8,737 (99.7%) | 8,589 (97.8%) | 2,880 | 10 / 11 |
| La Haute Borne R80711 | 7,513 (85.5%) | 7,367 (84.1%) | 207 | 0 / 12 |
| La Haute Borne R80721 | 7,287 (83.0%) | 7,085 (80.9%) | 207 | 0 / 12 |
| La Haute Borne R80736 | 7,324 (83.4%) | 7,036 (80.3%) | 196 | 0 / 12 |
| La Haute Borne R80790 | 7,531 (85.7%) | 7,211 (82.3%) | 231 | 0 / 11 |

Kelmarsh and Penmanshiel miss only 1–3% of hours, but the gaps are spread
over the year, so 27% and 24% of grid origins are lost. Mean turbine power
was 0.605 MW in 2023 and 0.578 MW in 2024 at Kelmarsh, and 0.641 MW and
0.679 MW at Penmanshiel. A climatology fitted on the reference year cannot
know about such year-to-year changes.

## La Haute Borne

The Mendeley upload is not the operator's raw SCADA but a cleaned version, and
three things follow from it:

- **Calm and filtered periods are missing.** The `_F99` files (the less
  filtered of two variants; `_F95` is stricter) keep only records with power
  above 0 and wind speeds of about 2.3–17.7 m/s, so 16–20% of the hours of
  2017 are absent. The longest run of consecutive hours in 2017 is 196–231 h,
  shorter than the 240 h of history alone, so no window qualifies. The
  missing hours are mostly calm: Open-Meteo's archive wind averages
  3.3–3.7 m/s in them and 6.5–6.7 m/s in the hours present, and 68–73% of
  them are below 4 m/s. Even a looser protocol would therefore score a
  selection of windy periods.
- **No direction and no outdoor temperature.** The files have no wind
  direction, yaw or outdoor temperature column. `wind_direction`,
  `temperature` and `density` are left NaN rather than invented, so WindFM
  could not be run on measured history here anyway.
- **The timestamps carry wrong UTC offsets.** Each stamp ends in +01:00 or
  +02:00, but the clock time itself is UTC. Read with the offset, the hourly
  wind correlates best with Open-Meteo's archive wind 1 h later in winter
  (0.892) and 2 h later in summer (0.717). Read as UTC, both seasons peak
  with no shift (0.892 and 0.717), as Kelmarsh's UTC data do (0.930 and
  0.859, the latter tied with +1 h)
  ([`la_haute_borne_checks.json`](../outputs/benchmark/farm_data/la_haute_borne_checks.json)).
  The pattern at the clock changes fits: each spring, 02:00–02:50 appears as
  a second copy of 03:00–03:50. The loader therefore reads the clock time as
  UTC and drops times that occur twice: those six per turbine and year, and
  two more at R80711 on 10 June 2017.

`benchmark_measured_history.py` does not list La Haute Borne. The loader and its tables exist
so that these limits can be checked.

## Archived weather forecasts on Open-Meteo

[`scripts/probe_forecast_archive.py`](../scripts/probe_forecast_archive.py)
sends about 500 one-day requests. It finds by bisection the first day with
data per model at the Kelmarsh centroid, then checks fixed days at all four
farms
([`open_meteo_forecast_archive.json`](../outputs/benchmark/farm_data/open_meteo_forecast_archive.json)).
The bisection assumes an archive has no gaps once it starts.

What each endpoint is:

- **Archive API**: reanalysis and analysis (ERA5, ECMWF IFS analysis). Not a
  forecast.
- **Historical Forecast API**: the first hours of each model run stitched
  into one series. It is close to an analysis and **not a multi-day
  forecast**. With `models=ecmwf_ifs` it returned exactly the archive values
  on every probed day from 2017 on; the default did so at Hill of Towie
  (2019–2020) and La Haute Borne (2017), but not at Kelmarsh and Penmanshiel
  in 2023–2024, where it draws on other models.
- **Previous Runs API**: `<variable>_previous_dayN` (N = 1–7) is a real
  forecast at a fixed lead. Matched against single runs (ECMWF IFS 0.25°,
  Kelmarsh, valid day 2026-06-03; the two archives overlap only from April
  2026), the value at valid time T comes from the latest run initialised at
  least 24N h before T. On the model's 3-hourly steps the leads were
  24N to 24N + 3 h for N = 1–5. For N = 6 and 7 only the 00 and 12 UTC runs
  are used, giving 24N to 24N + 9 h. To forecast hour T of a window from runs
  issued before the origin O, N must therefore cover T − O plus the
  4–6 h a global run takes to be published.
- **Single Runs API**: the whole horizon of one run, chosen by its
  initialisation time. For 2024 only ECMWF IFS HRES 9 km (`ecmwf_ifs`) is
  archived: the 2024-03-13 00 UTC run is missing, runs from 2024-03-14
  00 UTC are present, and the 2024-06-01 06 UTC run is missing. Other models
  start on 2026-04-02 according to Open-Meteo. A separate request for the
  ECMWF IFS runs of 2020-01-01, 2020-06-01 and 2020-12-31 at Hill of Towie
  and of 2017-06-01 at La Haute Borne found none of them
  ([`open_meteo_single_runs_2017_2020.json`](../outputs/benchmark/farm_data/open_meteo_single_runs_2017_2020.json)).

First day with data in the Previous Runs API, and lead days present on
probed days in 2024 (10 m wind; 100 m behaves the same unless noted):

| Model (`models=`) | previous_day1 from | previous_day7 from | Lead days present | Notes |
|---|---|---|---|---|
| `best_match` | 2024-02-04 | 2024-02-10 | 1–7 | |
| `ecmwf_ifs025` | 2024-02-04 | 2024-02-10 | 1–7 | |
| `gfs_seamless` | 2024-01-19 | 2024-01-25 | 1–7 | |
| `icon_seamless` | 2024-01-19 | never | 1–6 | |
| `ukmo_seamless` | 2024-08-06 | never | partly | On 2024-12-31: 10 m days 1, 3, 5 complete, 2, 4, 6 partial; 100 m only day 1 |
| `jma_gsm` | 2016-01-02 | 2021-01-08 | 1–7 from 2021 | 10 m only; lead days 1–4 at Hill of Towie in 2019–2020, 1–2 at La Haute Borne in 2016–2017 |
| `ecmwf_ifs`, `meteofrance_seamless` | never | never | none | |

Windows that start after these dates (test year 2024):

| Origin on or after | Kelmarsh (of 51) | Penmanshiel (of 45) |
|---|---|---|
| 2024-01-19 (GFS, ICON day 1) | 49 | 44 |
| 2024-02-11 (ECMWF IFS 0.25° and best_match, all 7 lead days) | 44 | 40 |
| 2024-03-14 (ECMWF IFS HRES full runs) | 39 | 35 |

For Hill of Towie 2020 this corrects the earlier finding that Open-Meteo has
no archived forecasts: `jma_gsm`, which was not tried then, has 10 m wind at
lead days 1–4. It is a coarse global model without hub-height wind.

## The forecasting study

The study of [study_protocol.md](study_protocol.md) uses more years than the
benchmark above: Hill of Towie 2017–2025, Kelmarsh and Penmanshiel
2017–2024. Five scripts build its data, in the order given under
[Reproduce the study](../README.md#reproduce-the-study). Each writes a report
with the command, the git commit and the MD5 of every input and output to
[`outputs/study/`](../outputs/study/); the numbers below come from those
reports unless marked otherwise. The tables and results of the sections above
are unchanged.

### Files

`scripts/download_data.py` fetches the 35 files listed, with Zenodo's sizes
and MD5s, in `FILES` of [`src/data/study.py`](../src/data/study.py)
(23.1 GB). A file already present with the published size and MD5 is kept, an
interrupted download resumes, and a file that differs is reported and left
alone.

| Record | Files |
|---|---|
| Hill of Towie, Zenodo 22662930 (v2.1.0) | `2017.zip` … `2025.zip`, `Hill_of_Towie_turbine_metadata.csv`, `Hill_of_Towie_AeroUp_install_dates.csv` |
| Kelmarsh, Zenodo 16807551 | `Kelmarsh_SCADA_<year>_*.zip` for 2017–2024, `Kelmarsh_WT_static.csv` |
| Penmanshiel, Zenodo 16807304 | `…_WT01-10_…` and `…_WT11-15_…` for 2017–2022, `…_WT_11-15_…` for 2023 and 2024, `Penmanshiel_WT_static.csv` |

- **Penmanshiel T01–T10 stop in 2022.** The record has no 2024 file for them
  and splits their 2023 data into February, March, Q2 and Q3–Q4 files, with
  no January. Those files could only add validation windows of turbines that
  are never tested, so they are not downloaded: T01–T10 are training
  turbines, and validation and test use T11–T15.
- La Haute Borne (Mendeley) is not part of the study and is not downloaded by
  the script.

### Hourly tables

`scripts/build_hourly_tables.py` writes one table per farm,
`data/<farm>/processed/study_hourly.parquet`, with the columns, hour labels
and cleaning of [the section above](#from-10-minute-records-to-hourly-tables)
(`scada.hourly_means`), and these additions:

- **Years are pooled before averaging**, so the hour labelled 00:00 on
  1 January holds the last record of one year file and the first five of the
  next. Each turbine's rows end with the last hour of its last year with a
  file.
- **Hill of Towie directions are averaged on the circle**, unlike in its
  2019/2020 tables, and are the yaw position in every year (see
  [below](#hill-of-towie-wind-direction)).
- **Repeated records.** Hill of Towie's monthly files both hold the record
  that ends at 00:00 on the first of the month: 2,150 exact repeats in
  2017–2025, kept once. 108 records at three month starts repeat with a value
  (such as the temperature) missing in one copy; both copies are dropped and
  the hour keeps its other records. The empty repeats of the Kelmarsh and
  Penmanshiel 2023 and 2024 files are dropped by the loader before anything is
  counted ([above](#from-10-minute-records-to-hourly-tables)); no conflicting
  repeat remains at either farm.
- Hill of Towie turbines can briefly run above 2,300 kW (power boost); hourly
  power is clipped to rated as before.

Rows: 1,631,896 at Hill of Towie, 412,795 at Kelmarsh, 788,940 at
Penmanshiel. Coverage is the share of turbine-hours of the year present in
the table ([`hourly_tables.json`](../outputs/study/hourly_tables.json));
"dropped" counts turbine-hours that had a valid record but missed a feature,
which is nearly always the nacelle temperature.

| Year | Hill of Towie (21 turbines) | Kelmarsh (6) | Penmanshiel (14; 5 from 2023) |
|---|---|---|---|
| 2017 | 98.7% | 99.0% | 99.8% |
| 2018 | 99.3% | 96.5% | **82.3%** (21,155 dropped) |
| 2019 | 99.8% | 99.2% (390 dropped) | 98.9% (253) |
| 2020 | 99.6% | 98.8% (240) | 94.3% (303) |
| 2021 | 98.9% | **94.4%** (2,295 dropped) | 99.3% (393) |
| 2022 | 95.1% | 99.6% (42) | 97.6% (1,726) |
| 2023 | 99.6% (2) | 99.1% | 99.6% |
| 2024 | 99.7% | 98.3% (622) | 98.3% (345) |
| 2025 | 96.1% | – | – |

The two large temperature gaps fall in February–May 2018 at Penmanshiel and
mostly in June 2021 at Kelmarsh (months from the raw files; not stored under
`outputs/`). Hours with wind and power but no temperature are dropped like
any incomplete hour, so these gaps cost training windows.

### Hill of Towie: wind direction

- **The direction input is the nacelle yaw position in every year**, as in
  the benchmark. The turbines' own wind direction (`wtc_ActualWindDirection`,
  the yaw position combined with the vane) is in the record only from
  2022-04-04 08:00. In producing hours (mean power at least 5% of rated) the
  two differ by 0.5° on average in 2022–2025 (over 30° in under 0.1% of
  hours); in other hours, when the nacelle need not follow the wind, by
  12–15° (over 30° in 11–15% of hours). Switching in 2022 would therefore add
  little while the turbine produces and would change what the input means
  between training and test.
- **Both are in "turbine north"**, which the record's data dictionary warns
  may be miscalibrated and may change after recalibration. Against the
  analysed direction at hub height, in producing hours of 2017–2023
  ([`data_checks.json`](../outputs/study/data_checks.json)), the offset of
  most turbines stays within a few degrees from year to year but differs
  between turbines (about −21° to +28°). It jumps at T19 in 2019 (−8° to
  +14°), at T12 in 2020 (+162° to −8°) and at T16 in 2017 and again in 2023
  (−83° to −3°, the validation year). Kelmarsh turbines sit at −1° to −11°,
  within a few degrees from year to year except KWF6 in 2023 (−4° to +23°);
  Penmanshiel turbines at −7° to −13°, steady.
- The Dynamic Yaw (wake steering) campaign that the record documents ran in
  2026, after the study years.

### Hill of Towie: AeroUp retrofit and curtailment

- The AeroUp blade works ran from 23 to 29 September 2021 at T13 and between
  July 2022 and May 2023 at the other 20 turbines
  (`Hill_of_Towie_AeroUp_install_dates.csv`).
- `scripts/check_study_data.py` compares each turbine's power with its own
  curve of power against the analysed hub-height wind, fitted on 2017–2021
  before its works. The farm median ratio is 0.98–1.01 in 2017–2021 and 0.95
  in 2022 and 2023. By quarter it stays within 0.94–1.05 up to Q3 2022, falls
  to 0.81 in Q4 2022 and 0.89 in Q1 2023, and is back at 1.01 in Q4 2023.
  Kelmarsh and Penmanshiel, without a retrofit, stay at 0.89–1.07 by quarter
  (their lowest quarters are summers) and 0.99–1.03 by year.
- The fall is farm-wide and does not follow each turbine's works dates: T13,
  retrofitted in 2021, has one of its highest ratios in 2021 (1.03) and falls
  with the others in 2022 (0.985) and 2023 (0.95). It matches the power
  set-point, which was below rated in 13–35% of 10-minute records each month
  from September 2022 to February 2023, against 2–11% in every month before.
  That is curtailment or derating, which stays in the target like all
  curtailment. A step from the retrofit itself is not visible at this
  resolution.
- The window index records for every Hill of Towie window whether its origin
  falls before, during or after its turbine's works (`aeroup`).

### Weather: sources and variables

`scripts/fetch_weather.py` caches every Open-Meteo answer in
`data/open_meteo/raw/` ([`weather.json`](../outputs/study/weather.json)). Both
sources are ECMWF IFS HRES 9 km (`models=ecmwf_ifs`) at each farm's centroid,
and both answer with the same grid cell per farm: 57.469 N 3.083 W (308 m) at
Hill of Towie, 52.408 N 1.002 W (141 m) at Kelmarsh, 55.852 N 2.388 W (219 m)
at Penmanshiel.

What each source returns on a probe day (Kelmarsh, 2024-06-01):

| Variable | Analysis (Historical Weather API) | Issued run (Single Runs API) |
|---|---|---|
| Wind speed and direction at 10, 80, 100 and 120 m | yes | yes |
| Wind speed and direction at 180 m | no | yes |
| 10 m gusts, 2 m temperature, surface and sea-level pressure, humidity, dew point | yes | yes (no gust at the run's first hour) |
| Temperature at 80 and 120 m | no | no |
| Boundary-layer height, CAPE | no | yes |

The study asks both sources for the same ten variables: wind speed at 10, 80,
100 and 120 m, direction at 10, 80 and 120 m, 10 m gusts, 2 m temperature and
surface pressure (the 100 m direction is left out to keep each request at ten
variables, which Open-Meteo counts as one call). Every feature can therefore
be built the same way from either source; the hub-height wind
(`weather._hourly_to_windfm`) uses the 10 and 80 m values.

- **Analysis**: every hour of 2017–2025 at all three farms, with all ten
  variables. A model reads it only before 2024 (`study.read_analysis`);
  2024 and 2025 are fetched only for the comparison below.
- **Issued runs**: for each test and confirmation origin, the newest run
  initialised at least 7 h before it that covers all 168 forecast hours
  (`benchmark_issued_forecast.issued_forecast`). The 06 and 18 UTC runs reach only 144 h
  ahead, so every run chosen is a 00 or 12 UTC run. No run before 14 March
  2024 is held; after the first origin with a run, every origin has one.
  Lead at the origin is the time from the run's initialisation to the origin.

| Farm, year | Grid origins | With a run | First origin with a run | Lead at the origin | Complete windows with a run |
|---|---|---|---|---|---|
| Hill of Towie 2024 | 245 | 200 | 2024-03-15 07:00 | 7–17 h | 179 of 215 |
| Hill of Towie 2025 | 244 | 244 | 2025-01-11 00:00 | 7–17 h | 194 of 194 |
| Kelmarsh 2024 | 70 | 57 | 2024-03-16 00:00 | 12 h | 39 of 51 |
| Penmanshiel 2024 | 59 | 48 | 2024-03-17 00:00 | 12 h | 35 of 45 |

The Kelmarsh and Penmanshiel windows and runs are exactly those of the
issued-forecast baseline in [benchmark.md](benchmark.md); `build_windows.py`
checks this.

Cached answers are the study's record. Each answer is saved as Open-Meteo
sent it, including how long Open-Meteo took to compute it
(`generationtime_ms`), which differs on every request. A re-fetched answer
therefore never has the MD5 that `outputs/study/weather.json` records, even
when every weather value is the same. A checksum of the hourly values alone
was recorded after scoring (post hoc,
`outputs/study/posthoc/weather_values.json`), and
`python scripts/posthoc_weather_values.py --compare DIR` compares a re-fetch
with it. Open-Meteo
may also revise its archives.

### Weather: issued forecast against the analysis

On the 168 forecast hours of every origin with a run, the issued forecast
minus the analysis of the same hour, for the hub-height wind of
`weather._hourly_to_windfm` (m/s). Bias
is the mean difference, MAE the mean absolute difference, r the correlation.
Lead day 1 is forecast hours 1–24.

| Farm, year (origins) | Mean analysis | Day 1: bias, MAE, r | Day 3 | Day 7 | All 7 days |
|---|---|---|---|---|---|
| Hill of Towie 2024 (200) | 6.55 | +0.08, 0.65, 0.956 | +0.01, 1.24, 0.852 | +0.00, 2.43, 0.472 | −0.00, 1.56, 0.742 |
| Hill of Towie 2025 (244) | 6.58 | −0.02, 0.63, 0.958 | −0.02, 1.29, 0.845 | −0.31, 2.50, 0.445 | −0.18, 1.61, 0.729 |
| Kelmarsh 2024 (57) | 6.93 | −0.22, 0.69, 0.954 | −0.41, 1.28, 0.855 | −0.95, 2.37, 0.519 | −0.41, 1.60, 0.725 |
| Penmanshiel 2024 (48) | 6.86 | +0.26, 0.79, 0.962 | +0.50, 1.39, 0.854 | −0.01, 3.03, 0.431 | +0.32, 1.74, 0.768 |

- **No systematic level difference.** The bias of the hub-height wind over
  all seven days is −0.41 to +0.32 m/s, with opposite signs at Kelmarsh and
  Penmanshiel and none at Hill of Towie in 2024. With 48–244 origins whose
  168 hours overlap in weather, these biases are as likely sampling as a
  property of the two products. The 10, 100 and 120 m winds behave the same.
  Over the seven days the forecast is 0.1–0.3 °C cooler and its surface
  pressure 0.3–0.7 hPa higher.
- **Random error grows with lead.** The hub-wind MAE is 0.6–0.8 m/s on day 1
  and 2.4–3.0 m/s on day 7, where the correlation falls to 0.43–0.52. The
  direction MAE grows from 9–10° to 47–58°. The 10 m gusts drift up with
  lead (+0.1 to +1.2 m/s on day 7).
- **What it implies.** A model trained on the analysis sees, at every lead,
  weather as good as a perfect forecast, and the lead time tells it nothing.
  On issued forecasts its day-ahead inputs are close to what it was trained
  on, but from day 3 on it will trust the weather more than the forecast
  deserves: its point forecasts will not move towards climatology as the
  forecast degrades, and its bands will be too narrow. Validation on 2023,
  where only the analysis exists, cannot show this. The protocol records it
  as the first threat to the design.

### Window index

`scripts/build_windows.py` writes `data/study/processed/windows.parquet`, one
row per example: farm, turbine, split, origin, the issued run (test and
confirmation) and the AeroUp state (Hill of Towie). The rules are in
[study_protocol.md](study_protocol.md#splits-and-windows); counts from
[`windows.json`](../outputs/study/windows.json), complete windows with grid
origins in brackets:

| Farm | Train 2017–2022 | Validation 2023 | Test 2024 | Test with a run | Confirmation 2025 |
|---|---|---|---|---|---|
| Hill of Towie | 34,509 (45,655) | 6,554 (7,309) | 215 (245) | 179 | 194 (244), all with a run |
| Kelmarsh | 9,590 (13,045) | 1,697 (2,089) | 51 (70) | 39 | – |
| Penmanshiel | 20,937 (30,437) | 1,511 (1,741) | 45 (59) | 35 | – |
| All | 65,036 | 9,762 | 311 | 253 | 194 |

Training and validation windows start every 24 h and are 408 h long, so each
hour sits in up to 17 windows of a turbine; their number overstates the
independent information. A window is lost to any missing hour, so the
Penmanshiel 2018 gap alone removes much of that year's training windows. Of
the Hill of Towie training windows, 32,396 start before their turbine's
AeroUp works, 848 during and 1,265 after; all its validation windows start
during (863) or after (5,691), and all test and confirmation windows after.

**Dense test grids** (the protocol's Changes, amendment 2): one origin a day
at 00 UTC for every test turbine, 15 March to 25 December 2024 at all three
farms and 11 January to 25 December 2025 at Hill of Towie, as the splits
`test_dense` and `confirmation_dense`. All turbines of a farm share the
origins, and every origin has the 12 UTC run of the day before (12 h before
the origin; 286 runs per farm in 2024, 349 in 2025). Complete windows, with
grid origins in brackets:

| Farm | Dense test 2024 | Dense confirmation 2025 |
|---|---|---|
| Hill of Towie | 5,397 (6,006) | 5,804 (7,329) |
| Kelmarsh | 1,175 (1,716) | – |
| Penmanshiel | 1,061 (1,430) | – |

They cover the period of the primary test windows, partly the same hours,
and a window's 168 target hours overlap those of the six days before and
after it; they are more windows of the same years, not more years.

## Storage layout

Paths are relative to the repository root. In git are the code, the
documents, the tests (with one small synthetic weather answer,
`tests/fixtures/open_meteo_archive_tiny.json`), the two reference tables the
code reads (`data/turbine_specs.json`, `data/power_curves/`) and the reports
and result files under `outputs/`. Every dataset file, every weather answer,
every table built from them and every model file is downloaded or generated
into directories that `.gitignore` excludes (`data/*/raw/`,
`data/*/processed/`, `/models/`):

```
data/
├── turbine_specs.json          in git     turbine specs, curve type and source per turbine
├── power_curves/               in git     vendored oedb curves (ODbL-1.0) and their source notes
│   └── raw/                    ignored    a comparison curve that may not be redistributed (power_curves/README.md)
├── hill_of_towie/
│   ├── raw/                    ignored    Zenodo files as published (download_data.py)
│   └── processed/              ignored    eval.parquet (2020), reference.parquet (2019), study_hourly.parquet
├── kelmarsh/, penmanshiel/
│   ├── raw/                    ignored    Zenodo files as published (download_data.py)
│   └── processed/              ignored    eval.parquet (2024), reference.parquet (2023), study_hourly.parquet
├── la_haute_borne/
│   ├── raw/                    ignored    la_haute_borne_scada_v2.zip, downloaded by hand from Mendeley
│   └── processed/              ignored    eval.parquet (2017), reference.parquet (2016)
├── open_meteo/raw/             ignored    every Open-Meteo answer as JSON: the weather cache
└── study/processed/
    ├── windows.parquet         ignored    the window index (build_windows.py)
    └── predictions/            ignored    <method>/<split>.parquet and .json: the prediction store
models/                         ignored
├── windfm/, windfm-tokenizer/  published WindFM weights from Hugging Face
└── study/<design>/             the study's trained models (study_design_a.py, study_design_b.py)
outputs/                        in git
├── benchmark/                  result files of the benchmark, each with the command that made it
└── study/                      one report per step of the study; frozen/<design>.json
```

- **Hourly tables.** `eval.parquet` and `reference.parquet` are the test and
  reference years of the benchmark, written by the loaders
  ([Reproduce](#reproduce) and [benchmark.md](benchmark.md#reproduce));
  `study_hourly.parquet` holds all the study's years of a farm
  ([Hourly tables](#hourly-tables)).
- **Weather cache.** `scripts/fetch_weather.py`, `scripts/benchmark_weather_history.py`
  and `scripts/benchmark_issued_forecast.py` save each answer there and read it back
  instead of asking again. The cached answers are the study's record of the
  weather: Open-Meteo may revise its archives, and a re-fetch gives files
  with other MD5s even when the values are the same ([Weather: sources and
  variables](#weather-sources-and-variables)).
- **Prediction store.** One file per method and split, 19 quantiles per
  window and forecast hour, with a metadata file beside it
  (`src/study/predictions.py`). The store accepts 2024 and 2025 predictions
  of a trained design only from the model files its committed frozen
  configuration lists.
- **What links git to the ignored files.** The reports under
  `outputs/study/` record the MD5 of every file their step read and wrote,
  and each frozen configuration the MD5 of its model files and training
  inputs. A rebuilt or downloaded wind-farm file, hourly table, window index
  or prediction file can be checked by its MD5 against the one the study
  used. A re-fetched weather answer or a retrained model file cannot: its
  bytes differ even when its content is the same; a weather answer is
  checked by the checksum of its hourly values instead (see above and
  [README, Did my rerun match?](../README.md#did-my-rerun-match)). The
  archive described in [archive.md](archive.md) holds the study's own
  copies. `scripts/benchmark_measured_history.py` writes to `outputs/benchmark/latest/`
  unless given `--output_dir`; that directory is ignored too.

## Reproduce

From the repository root, with the raw files in place:

```bash
python -m src.data.greenbyte_loader kelmarsh --year 2023 --zips data/kelmarsh/raw/Kelmarsh_SCADA_2023_5961.zip --out reference.parquet
python -m src.data.greenbyte_loader kelmarsh --year 2024 --zips data/kelmarsh/raw/Kelmarsh_SCADA_2024_5962.zip --out eval.parquet
python -m src.data.greenbyte_loader penmanshiel --year 2023 --zips data/penmanshiel/raw/Penmanshiel_SCADA_2023_WT_11-15_5964.zip --out reference.parquet
python -m src.data.greenbyte_loader penmanshiel --year 2024 --zips data/penmanshiel/raw/Penmanshiel_SCADA_2024_WT_11-15_5966.zip --out eval.parquet
python -m src.data.la_haute_borne_loader --year 2016 --out reference.parquet
python -m src.data.la_haute_borne_loader --year 2017 --out eval.parquet
python scripts/farm_data_coverage.py --out outputs/benchmark/farm_data/coverage.json
python scripts/check_la_haute_borne.py --out outputs/benchmark/farm_data/la_haute_borne_checks.json
python scripts/probe_forecast_archive.py --out outputs/benchmark/farm_data/open_meteo_forecast_archive.json
python scripts/probe_forecast_archive.py --runs hill_of_towie,ecmwf_ifs,2020-01-01T00:00 hill_of_towie,ecmwf_ifs,2020-06-01T00:00 hill_of_towie,ecmwf_ifs,2020-12-31T00:00 la_haute_borne,ecmwf_ifs,2017-06-01T00:00 --out outputs/benchmark/farm_data/open_meteo_single_runs_2017_2020.json
```

Each loader run takes about 20 s.
