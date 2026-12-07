# The commands of README.md (Reproduce the benchmark, Reproduce the study), of
# docs/benchmark.md and docs/data.md (Reproduce) and of docs/supplementary.md
# (How to reproduce), one target each, run from
# the repository root. `make -n <target>` prints a target's commands without
# running them. Freezing a design means committing its frozen file, so the
# study's steps are run one target at a time, not as one group.
# PYTHON=<interpreter> chooses the Python (default: python).

PYTHON ?= python
# Torch device of the WindFM steps: mps, cuda or cpu
DEVICE ?= mps
PAPER_BUILD ?= paper/build
SPLITS := test confirmation test_dense confirmation_dense
FROZEN := outputs/study/frozen/A.json outputs/study/frozen/B.json outputs/study/frozen/C.json

# One process at a time: the WindFM and design B steps share one MPS device.
.NOTPARALLEL:
.DEFAULT_GOAL := test

.PHONY: download weather hourly-tables windows check-data baselines \
	a-train a-freeze a-predict published-windfm \
	b-check-sampler b-train b-validate b-unseen-farm b-freeze b-predict \
	c-train c-validate c-unseen-farm c-freeze c-predict \
	validation-scores scorer-check score tables check test paper \
	supplementary supplementary-tables posthoc \
	benchmark benchmark-hourly-tables benchmark-hill-of-towie benchmark-seed1 \
	benchmark-kelmarsh benchmark-penmanshiel benchmark-pooled benchmark-farm-data

# --- Data pipeline (README, Reproduce the study) ---

download:  # 35 Zenodo files, 23.1 GB, MD5-checked; present files are kept
	$(PYTHON) scripts/download_data.py

weather:  # Open-Meteo ECMWF IFS analysis and issued runs, cached
	$(PYTHON) scripts/fetch_weather.py

hourly-tables:  # one hourly SCADA table per farm, 2017-2024/2025
	$(PYTHON) scripts/build_hourly_tables.py

windows:  # the window index: every training, validation and test example
	$(PYTHON) scripts/build_windows.py

check-data:  # power and direction against the analysed weather, 2017-2023
	$(PYTHON) scripts/check_study_data.py

# --- The study ---

baselines:  # the six baselines, into the prediction store
	set -e; for s in validation test test_dense confirmation confirmation_dense; do \
	    $(PYTHON) scripts/study_baselines.py --split $$s; \
	done

# Design A trains, validates and chooses its configuration in one run, so it
# has no separate validation target.
a-train:  # 3 configurations, the no-history and unseen-farm variants
	$(PYTHON) scripts/study_design_a.py

a-freeze:  # outputs/study/frozen/A.json; committing it freezes A
	$(PYTHON) scripts/study_design_a.py --freeze

a-predict:  # the frozen models' predictions (not scored)
	set -e; for s in $(SPLITS); do \
	    $(PYTHON) scripts/study_design_a.py --predict $$s; \
	done

published-windfm:  # published WindFM on the test and confirmation windows
	$(PYTHON) scripts/study_published_windfm.py --device $(DEVICE)

b-check-sampler:  # design B's cached sampler against the published one
	$(PYTHON) scripts/study_design_b.py --check_sampler

b-train:  # B1-B3 fine-tuned from the published weights
	$(PYTHON) scripts/study_design_b.py --train

b-validate:  # 2023 validation, choice, untouched and shuffled-forecast runs
	$(PYTHON) scripts/study_design_b.py --validate

b-unseen-farm:  # the variant for an unseen farm (--app), leave one farm out
	$(PYTHON) scripts/study_design_b.py --app

b-freeze:  # outputs/study/frozen/B.json; committing it freezes B
	$(PYTHON) scripts/study_design_b.py --freeze

b-predict:  # the frozen models' predictions (not scored)
	set -e; for s in $(SPLITS); do \
	    $(PYTHON) scripts/study_design_b.py --predict $$s; \
	done

c-train:  # C1-C3 trained from scratch
	$(PYTHON) scripts/study_design_c.py --train

c-validate:  # 2023 validation, choice, shuffled-history and shuffled-forecast runs, loss by epoch
	$(PYTHON) scripts/study_design_c.py --validate

c-unseen-farm:  # the variant for an unseen farm (--app), leave one farm out
	$(PYTHON) scripts/study_design_c.py --app

c-freeze:  # outputs/study/frozen/C.json; committing it freezes C
	$(PYTHON) scripts/study_design_c.py --freeze

c-predict:  # the frozen models' predictions (not scored)
	set -e; for s in $(SPLITS); do \
	    $(PYTHON) scripts/study_design_c.py --predict $$s; \
	done

validation-scores:  # outputs/study/scores_validation.json
	$(PYTHON) scripts/study_score.py --split validation \
	    --methods persistence,climatology,climatological_distribution,blend,nwp_library,nwp_fitted,A1,A2,A3,A_no_history,A_app,published_windfm,B1,B2,B3,B_shuffled_forecast,B_app,C1,C2,C3,C_shuffled_history,C_shuffled_forecast,C_app \
	    --skill A1:nwp_fitted,A2:nwp_fitted,A3:nwp_fitted,A2:A_no_history,A_app:nwp_library,B2:nwp_fitted,B2:published_windfm,B2:A2,B2:B_shuffled_forecast,B_app:nwp_library,B_app:A_app,C1:nwp_fitted,C1:A2,C1:C_shuffled_history,C1:C_shuffled_forecast,B2:C1,C_app:nwp_library,C_app:A_app,B_app:C_app \
	    --out outputs/study/scores_validation.json

scorer-check:  # the scorer against the stored benchmark results
	$(PYTHON) scripts/study_score.py --check_stored --out outputs/study/scorer_check.json

# The one scoring of 2024 and 2025. It refuses to start unless the three frozen
# files exist; study_score_once.py --check then applies the freeze guard of
# src/study/predictions.py (each frozen file committed and unchanged, every
# model file with its frozen MD5) and fails if a score file exists already.
score:
	@for f in $(FROZEN); do \
	    test -f $$f || { echo "refusing to score: $$f is missing; freeze A, B and C first" >&2; exit 1; }; \
	done
	$(PYTHON) scripts/study_score_once.py --check
	$(PYTHON) scripts/study_score_once.py

tables:  # the tables of docs/study.md
	$(PYTHON) scripts/study_tables.py

# --- Supplementary experiments (post hoc; docs/supplementary.md) ---

# Resumable: a model whose record exists is not trained again, and existing
# score files are not scored again. The command is the one the server run was
# started with; B needs a CUDA GPU.
supplementary:  # train, compare with the frozen models, score and tabulate the 12 server models
	$(PYTHON) scripts/supplementary_server.py --device cuda --threads 4 --cpu_jobs 6

supplementary-tables:  # the results section of docs/supplementary.md, from the stored score files
	$(PYTHON) scripts/supplementary_server.py --steps tables

.PHONY: supplementary2 supplementary2-tables

# Round 2 (docs/supplementary.md, Round 2): resumable in the same way. The
# command is the one the server run was started with (6 CPU jobs at once).
supplementary2:  # random-hour index, round 2's models and sampling runs, scoring and tables
	$(PYTHON) scripts/supplementary_server.py --set server2 --device cuda --threads 4 --cpu_jobs 6

supplementary2-tables:  # the round 2 results section of docs/supplementary.md, from its stored score files
	$(PYTHON) scripts/supplementary_server.py --set server2 --steps tables

# --- Post hoc analyses of stored results (outputs/study/posthoc/) ---

# Every scripts/posthoc_*.py but posthoc_timeline.py, one after another. Each
# reads stored predictions, scores, models and weather and writes only its
# own record; a record whose content is unchanged apart from the run's
# command, commit, tree state and run times is left as it is, so a rerun on
# unchanged inputs leaves the tree clean. posthoc_timeline.py is left out: it
# reads commits by the identifiers they had before the history was rewritten,
# which its record keeps (docs/commit_map.md) and a rewritten clone does not
# resolve.
POSTHOC := $(filter-out scripts/posthoc_timeline.py,$(sort $(wildcard scripts/posthoc_*.py)))

posthoc:  # the records under outputs/study/posthoc/ but timeline.json
	set -e; for s in $(POSTHOC); do \
	    $(PYTHON) $$s; \
	done

# --- Checks ---

check:  # every number of the checked passages traced to a stored result
	$(PYTHON) scripts/check_doc_numbers.py

test:  # the test suite: synthetic data and fakes, no network, weights or data
	$(PYTHON) -m pytest

# --- The paper ---

# Numbers, tables and figure data from the result records under outputs/ (no
# data needed), then the PDF; LaTeX's own files go to PAPER_BUILD.
paper:  # paper/generated/ and paper/paper.pdf
	$(PYTHON) paper/make_numbers.py
	$(PYTHON) paper/make_figures.py
	cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=$(abspath $(PAPER_BUILD)) paper.tex
	cp $(PAPER_BUILD)/paper.pdf paper/paper.pdf

# --- Benchmark of published WindFM (README, Reproduce the benchmark; docs/benchmark.md, Reproduce) ---

benchmark: benchmark-hourly-tables benchmark-hill-of-towie benchmark-seed1 \
	benchmark-kelmarsh benchmark-penmanshiel benchmark-pooled

benchmark-hourly-tables:  # 2019/2020 and 2023/2024 tables (docs/data.md, Reproduce)
	$(PYTHON) -m src.data.hot_loader --zips data/hill_of_towie/raw/2020.zip
	$(PYTHON) -m src.data.hot_loader --zips data/hill_of_towie/raw/2019.zip --out reference.parquet
	$(PYTHON) -m src.data.greenbyte_loader kelmarsh --year 2023 --zips data/kelmarsh/raw/Kelmarsh_SCADA_2023_5961.zip --out reference.parquet
	$(PYTHON) -m src.data.greenbyte_loader kelmarsh --year 2024 --zips data/kelmarsh/raw/Kelmarsh_SCADA_2024_5962.zip --out eval.parquet
	$(PYTHON) -m src.data.greenbyte_loader penmanshiel --year 2023 --zips data/penmanshiel/raw/Penmanshiel_SCADA_2023_WT_11-15_5964.zip --out reference.parquet
	$(PYTHON) -m src.data.greenbyte_loader penmanshiel --year 2024 --zips data/penmanshiel/raw/Penmanshiel_SCADA_2024_WT_11-15_5966.zip --out eval.parquet

benchmark-hill-of-towie:  # WindFM on measured history, then on a history built from weather, 216 windows
	$(PYTHON) scripts/benchmark_measured_history.py --datasets hill_of_towie --n_samples 50 \
	    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 0 --device $(DEVICE) \
	    --output_dir outputs/benchmark/baselines_hot2020
	$(PYTHON) scripts/benchmark_weather_history.py --output_dir outputs/benchmark/weather_history_hot2020

benchmark-seed1:  # Hill of Towie's second sampling seed and the seed / block-length summary
	$(PYTHON) scripts/benchmark_measured_history.py --datasets hill_of_towie --n_samples 50 \
	    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 1 --device $(DEVICE) \
	    --output_dir outputs/benchmark/seed_check/measured_seed1
	$(PYTHON) scripts/benchmark_weather_history.py --seed 1 --device $(DEVICE) \
	    --output_dir outputs/benchmark/seed_check/weather_history_seed1
	$(PYTHON) scripts/benchmark_robustness.py \
	    --measured outputs/benchmark/baselines_hot2020/results_windfm.json \
	               outputs/benchmark/seed_check/measured_seed1/results_windfm.json \
	    --app outputs/benchmark/weather_history_hot2020/results_weather_history.json \
	          outputs/benchmark/seed_check/weather_history_seed1/results_weather_history.json \
	    --output outputs/benchmark/seed_check/skill_robustness.json

# One 2024 farm: measured history (seeds 0 and 1), its tables, weather history
# (seeds 0 and 1), the issued-forecast baseline and the seed summaries.
define FARM_2024
	$(PYTHON) scripts/benchmark_measured_history.py --datasets $(1) --n_samples 50 \
	    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 0 --device $(DEVICE) \
	    --output_dir outputs/benchmark/$(1)_2024
	$(PYTHON) scripts/benchmark_measured_history.py --datasets $(1) --n_samples 50 \
	    --pred_horizons 24,48,72,168 --origin_stride 720 --seed 1 --device $(DEVICE) \
	    --output_dir outputs/benchmark/$(1)_2024/seed1
	$(PYTHON) scripts/benchmark_robustness.py \
	    --measured outputs/benchmark/$(1)_2024/results_windfm.json \
	               outputs/benchmark/$(1)_2024/seed1/results_windfm.json \
	    --output outputs/benchmark/$(1)_2024/skill_robustness.json
	$(PYTHON) scripts/benchmark_tables.py outputs/benchmark/$(1)_2024/results_windfm.json
	$(PYTHON) scripts/benchmark_weather_history.py --dataset $(1) \
	    --measured_results outputs/benchmark/$(1)_2024/results_windfm.json \
	    --device $(DEVICE) --output_dir outputs/benchmark/$(1)_2024/weather_history
	$(PYTHON) scripts/benchmark_weather_history.py --dataset $(1) \
	    --measured_results outputs/benchmark/$(1)_2024/seed1/results_windfm.json \
	    --seed 1 --device $(DEVICE) --output_dir outputs/benchmark/$(1)_2024/weather_history/seed1
	$(PYTHON) scripts/benchmark_issued_forecast.py --dataset $(1) \
	    --measured_results outputs/benchmark/$(1)_2024/results_windfm.json \
	    --app_results outputs/benchmark/$(1)_2024/weather_history/results_weather_history.json \
	    --output_dir outputs/benchmark/$(1)_2024/nwp_baseline
	$(PYTHON) scripts/benchmark_issued_forecast.py --dataset $(1) \
	    --measured_results outputs/benchmark/$(1)_2024/seed1/results_windfm.json \
	    --app_results outputs/benchmark/$(1)_2024/weather_history/seed1/results_weather_history.json \
	    --output_dir outputs/benchmark/$(1)_2024/nwp_baseline/seed1
	$(PYTHON) scripts/benchmark_robustness.py \
	    --measured outputs/benchmark/$(1)_2024/results_windfm.json \
	               outputs/benchmark/$(1)_2024/seed1/results_windfm.json \
	    --app outputs/benchmark/$(1)_2024/weather_history/results_weather_history.json \
	          outputs/benchmark/$(1)_2024/weather_history/seed1/results_weather_history.json \
	    --output outputs/benchmark/$(1)_2024/weather_history/skill_robustness.json
endef

benchmark-kelmarsh:
	$(call FARM_2024,kelmarsh)

benchmark-penmanshiel:
	$(call FARM_2024,penmanshiel)

benchmark-pooled:  # all farms pooled, from the result files above (no model run)
	$(PYTHON) scripts/benchmark_pooled.py --output outputs/benchmark/pooled/results_pooled.json

# Not part of `benchmark`: La Haute Borne's files are downloaded by hand.
benchmark-farm-data:  # La Haute Borne's tables, coverage of every farm, the forecast-archive probes (docs/data.md, Reproduce)
	$(PYTHON) -m src.data.la_haute_borne_loader --year 2016 --out reference.parquet
	$(PYTHON) -m src.data.la_haute_borne_loader --year 2017 --out eval.parquet
	$(PYTHON) scripts/farm_data_coverage.py --out outputs/benchmark/farm_data/coverage.json
	$(PYTHON) scripts/check_la_haute_borne.py --out outputs/benchmark/farm_data/la_haute_borne_checks.json
	$(PYTHON) scripts/probe_forecast_archive.py --out outputs/benchmark/farm_data/open_meteo_forecast_archive.json
	$(PYTHON) scripts/probe_forecast_archive.py --runs hill_of_towie,ecmwf_ifs,2020-01-01T00:00 hill_of_towie,ecmwf_ifs,2020-06-01T00:00 hill_of_towie,ecmwf_ifs,2020-12-31T00:00 la_haute_borne,ecmwf_ifs,2017-06-01T00:00 --out outputs/benchmark/farm_data/open_meteo_single_runs_2017_2020.json
