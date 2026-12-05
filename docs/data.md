# Data: wind farms and archived weather forecasts

This page lists the SCADA datasets behind the evaluation, how they are turned
into hourly tables, how much of each year survives, and which archived
weather forecasts Open-Meteo holds for each farm. The Hill of Towie data are
described in [evaluation.md](evaluation.md#setup). No dataset is in the
repository: raw files go to `data/<farm>/raw/`, hourly tables to
`data/<farm>/processed/` (both git-ignored).
Raw numbers: [`outputs/evaluation/farm_data/`](../outputs/evaluation/farm_data/).

## Summary

| Farm | Turbines used | Reference / test year | Valid 7-day windows (grid origins) | Archived forecasts in the test year |
|---|---|---|---|---|
| Hill of Towie | 21 (T01–T21) | 2019 / 2020 | 216 (245) | JMA GSM only: 10 m wind, lead days 1–4 |
| Kelmarsh | 6 (KWF1–KWF6) | 2023 / 2024 | 51 (70) | Several models from 19 Jan / 4 Feb 2024, ECMWF IFS full runs from 14 Mar 2024 |
| Penmanshiel | 5 (T11–T15) | 2023 / 2024 | 45 (59) | As Kelmarsh |
| La Haute Borne | 4 | 2016 / 2017 | **0** (47) | JMA GSM only: 10 m wind, lead days 1–2 |

Windows are counted with `evaluate.py`'s own grid (240 h of history, 168 h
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
  `evaluate.py` skips any window that touches one.
- **Curtailment and downtime are not filtered**, as for Hill of Towie: the
  tables are the measured output, stops and curtailment included. The
  Greenbyte files carry lost-production and availability columns; they are
  not read.
- **Directions are averaged on the circle** (as unit vectors).
  `hot_loader.py` still averages Hill of Towie's yaw position as plain
  numbers, a flaw already noted in [evaluation.md](evaluation.md). It was
  left alone so that the committed Hill of Towie results stay reproducible.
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
([`coverage.json`](../outputs/evaluation/farm_data/coverage.json)).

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
  ([`la_haute_borne_checks.json`](../outputs/evaluation/farm_data/la_haute_borne_checks.json)).
  The pattern at the clock changes fits: each spring, 02:00–02:50 appears as
  a second copy of 03:00–03:50. The loader therefore reads the clock time as
  UTC and drops times that occur twice: those six per turbine and year, and
  two more at R80711 on 10 June 2017.

`evaluate.py` does not list La Haute Borne. The loader and its tables exist
so that these limits can be checked.

## Archived weather forecasts on Open-Meteo

[`scripts/probe_forecast_archive.py`](../scripts/probe_forecast_archive.py)
sends about 500 one-day requests. It finds by bisection the first day with
data per model at the Kelmarsh centroid, then checks fixed days at all four
farms
([`open_meteo_forecast_archive.json`](../outputs/evaluation/farm_data/open_meteo_forecast_archive.json)).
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
  ([`open_meteo_single_runs_2017_2020.json`](../outputs/evaluation/farm_data/open_meteo_single_runs_2017_2020.json)).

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

## Reproduce

From the repository root, with the raw files in place:

```bash
python -m src.data.greenbyte_loader kelmarsh --year 2023 --zips data/kelmarsh/raw/Kelmarsh_SCADA_2023_5961.zip --out reference.parquet
python -m src.data.greenbyte_loader kelmarsh --year 2024 --zips data/kelmarsh/raw/Kelmarsh_SCADA_2024_5962.zip --out eval.parquet
python -m src.data.greenbyte_loader penmanshiel --year 2023 --zips data/penmanshiel/raw/Penmanshiel_SCADA_2023_WT_11-15_5964.zip --out reference.parquet
python -m src.data.greenbyte_loader penmanshiel --year 2024 --zips data/penmanshiel/raw/Penmanshiel_SCADA_2024_WT_11-15_5966.zip --out eval.parquet
python -m src.data.la_haute_borne_loader --year 2016 --out reference.parquet
python -m src.data.la_haute_borne_loader --year 2017 --out eval.parquet
python scripts/farm_data_coverage.py --out outputs/evaluation/farm_data/coverage.json
python scripts/check_la_haute_borne.py --out outputs/evaluation/farm_data/la_haute_borne_checks.json
python scripts/probe_forecast_archive.py --out outputs/evaluation/farm_data/open_meteo_forecast_archive.json
python scripts/probe_forecast_archive.py --runs hill_of_towie,ecmwf_ifs,2020-01-01T00:00 hill_of_towie,ecmwf_ifs,2020-06-01T00:00 hill_of_towie,ecmwf_ifs,2020-12-31T00:00 la_haute_borne,ecmwf_ifs,2017-06-01T00:00 --out outputs/evaluation/farm_data/open_meteo_single_runs_2017_2020.json
```

Each loader run takes about 20 s.
