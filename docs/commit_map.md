# Commit identifiers

The documents and the result records of this repository name commits by the
identifiers they had when the work was done. Before the repository was
published, its history was rewritten once, on 7 December 2026:

- a third-party PDF (the WindFM paper, which the first commit had bundled and
  a commit of 5 December 2026 removed) was taken out of every commit;
- the five commits of the web application made on 12 March 2026 were combined
  into one, the first commit of the published history;
- the author's e-mail address was made the same in every commit.

Apart from the absence of that PDF, no commit from 4 December 2026 on changed
in content, message, author date or commit date. Its identifier changed all
the same, because a commit's identifier depends on every commit before it.

The table gives the published identifier of every original one. A commit
that a document, a script or a record of this repository names also has a tag
`original/<first seven characters of the original identifier>`: for example
`git show original/dfefcc6` shows the commit the documents call `dfefcc6`.
Commits made after the rewrite have only one identifier and are not listed.

| Date | Original | Published | Subject |
|---|---|---|---|
| 2026-03-12 02:47 | `6563a6e` | `b6dbd78` | Web application, commit of 12 March 2026 (combined into the first commit) |
| 2026-03-12 07:10 | `7605801` | `b6dbd78` | Web application, commit of 12 March 2026 (combined into the first commit) |
| 2026-03-12 07:12 | `f62fdf0` | `b6dbd78` | Web application, commit of 12 March 2026 (combined into the first commit) |
| 2026-03-12 07:16 | `e043aca` | `b6dbd78` | Web application, commit of 12 March 2026 (combined into the first commit) |
| 2026-03-12 07:36 | `aa21c47` | `b6dbd78` | Web application, commit of 12 March 2026 (combined into the first commit) |
| 2026-12-04 16:49 | `bae686b` | `7ce9dc6` | Add reproduction of the published Hill of Towie WindFM evaluation |
| 2026-12-04 17:09 | `4d918c6` | `85cc292` | Score WindFM against naive baselines on a staggered window grid |
| 2026-12-04 17:09 | `9c59673` | `df8e87e` | Let the Hill of Towie loader process chosen zips into a named file |
| 2026-12-04 17:09 | `fbceede` | `013f088` | Add naive baseline forecasts and skill metrics |
| 2026-12-04 18:03 | `d3abbe9` | `d2998b0` | Add Hill of Towie 2020 evaluation against naive baselines |
| 2026-12-04 18:23 | `9b45434` | `0ee93fc` | Return HTTP 503 instead of a mock forecast when the model cannot run |
| 2026-12-04 18:23 | `b8ea986` | `69a73cb` | Pick the inference device automatically: MPS, then CUDA, then CPU |
| 2026-12-04 18:23 | `ba31ac0` | `48d8de4` | Use published and empirical power curves and label the generic ones |
| 2026-12-04 18:23 | `bbb8dbf` | `8d5eebb` | Add an empirical SWT-2.3-VS-82 power curve fitted to Hill of Towie SCADA |
| 2026-12-04 18:39 | `550513e` | `cfbc2e9` | Add a script that times app forecasts at several sample counts |
| 2026-12-04 18:39 | `5f7473e` | `d72766e` | Build the app's forecast bands from sampled WindFM futures |
| 2026-12-04 18:39 | `c2e1bd8` | `9d3a335` | Draw up to 50 WindFM samples per forward pass, never more than pred_len |
| 2026-12-04 18:55 | `7681b19` | `57f61b4` | Label the dashboard charts as median and percentiles of sampled forecasts |
| 2026-12-04 18:55 | `d2465d1` | `9d966d5` | Record app forecast latency by sample count and document the bands |
| 2026-12-04 19:06 | `26862be` | `e094dc7` | Factor window planning and naive forecasts out of evaluate_dataset |
| 2026-12-04 19:06 | `7a386f5` | `d0414dc` | Split the app's forecast pipeline into reusable steps |
| 2026-12-04 19:12 | `d1ed0ba` | `ac55ad9` | Add a backtest of the app's weather-driven pipeline |
| 2026-12-04 20:03 | `7e5fb71` | `8bc3c83` | List the app-pipeline backtest script in the README |
| 2026-12-04 20:03 | `b2c96c9` | `c81e2c9` | Score the clip-only app variant against the baselines too |
| 2026-12-04 20:52 | `6015936` | `451acfa` | Add the Hill of Towie 2020 backtest of the app pipeline |
| 2026-12-04 21:07 | `a2bedfe` | `df18ac0` | Store model paths relative to the project root and keep default runs out of committed results |
| 2026-12-04 21:09 | `4fc7032` | `16a9a89` | Remove machine-specific paths from committed result files |
| 2026-12-04 21:16 | `47d181b` | `de5ba11` | Qualify the evaluation wording where it overstated the results |
| 2026-12-04 21:16 | `7bc0f53` | `7bdca6e` | Add a script that checks skill across sampling seeds and bootstrap block lengths |
| 2026-12-04 22:43 | `4250ae7` | `130f9e5` | Re-run both Hill of Towie evaluations with a second sampling seed |
| 2026-12-04 22:44 | `b2c4f66` | `335f652` | Rewrite the README around what the app does and what the evaluation found |
| 2026-12-04 23:25 | `afb205f` | `80970ec` | Merge pull request #1 from AlpYazici/evaluation-baselines-real-bands |
| 2026-12-05 00:14 | `74c4017` | `323e141` | Add a checked Greenbyte loader for Kelmarsh and Penmanshiel |
| 2026-12-05 00:14 | `d5bd246` | `0bfa4b3` | Add a probe of the weather forecasts Open-Meteo has archived for each farm |
| 2026-12-05 00:15 | `249f6a2` | `7fc858c` | Add a La Haute Borne loader and a check of its timestamps and gaps |
| 2026-12-05 00:15 | `a0f3398` | `54bc1ca` | Register Kelmarsh and Penmanshiel reference years and count their windows |
| 2026-12-05 00:18 | `161d9da` | `c2446c7` | Document the wind-farm data and correct the Hill of Towie forecast finding |
| 2026-12-05 00:24 | `318073e` | `d57516f` | Add a script that prints the evaluation tables from a result file |
| 2026-12-05 00:24 | `7c3a9dd` | `ce036f1` | Let skill_robustness.py summarise the seed runs of any single farm |
| 2026-12-05 01:04 | `be8ee88` | `7244e21` | Evaluate WindFM against the naive baselines at Kelmarsh and Penmanshiel 2024 |
| 2026-12-05 01:05 | `18837e9` | `0bd3434` | Document the Kelmarsh and Penmanshiel evaluation and where it differs from Hill of Towie |
| 2026-12-05 01:17 | `6f1f959` | `b1a0384` | Let evaluate_app.py backtest the app pipeline on any registered farm |
| 2026-12-05 01:32 | `e0d413a` | `2b4e363` | Add a weather-forecast baseline scored on evaluate.py's windows |
| 2026-12-05 01:39 | `d82962f` | `b7f724a` | Compare forecast and archive wind with the nacelle wind in evaluate_nwp.py |
| 2026-12-05 01:43 | `99ce694` | `e4e92fe` | Record the environment and git state in evaluate_nwp.py's result file |
| 2026-12-05 02:01 | `0d28449` | `7b250c2` | Score the issued-forecast baseline at Kelmarsh and Penmanshiel 2024 |
| 2026-12-05 02:01 | `fac3bd3` | `b0fff44` | Backtest the app pipeline at Kelmarsh and Penmanshiel 2024 |
| 2026-12-05 02:07 | `c26b4b8` | `c8a004f` | Document the issued-forecast baseline and the app pipeline at the new farms |
| 2026-12-05 02:08 | `620f6d6` | `9f03c3e` | State the publication delay in evaluate_nwp.py as an assumption |
| 2026-12-05 02:20 | `55be4bd` | `2f52ed7` | Pool the stored evaluation results over the scored wind farms |
| 2026-12-05 02:38 | `b7ae108` | `746ff67` | Document the pooled evaluation and revise results and limitations |
| 2026-12-05 02:39 | `e57a3ea` | `2f3b396` | Trace the numbers quoted for the new farms to the stored results |
| 2026-12-05 02:50 | `0a63fea` | `dfef7bd` | Remove unused imports and never-read local variables |
| 2026-12-05 02:51 | `2d56471` | `a5422d4` | Remove the archive branch of fetch_weather and fetch_historical |
| 2026-12-05 02:51 | `749aaaa` | `9afa993` | Remove the unused city-name entry point and the backend geocoding client |
| 2026-12-05 02:52 | `0f3300b` | `cda9210` | Remove functions that no application code, script or document calls |
| 2026-12-05 02:53 | `45207f4` | `7b9dea4` | Remove requirement entries that nothing imports |
| 2026-12-05 02:53 | `b01d89e` | `435de8d` | Remove parameters and an option value that no caller uses |
| 2026-12-05 02:53 | `c3fcd62` | `c660eb2` | Remove branches that the forecast pipeline can never take |
| 2026-12-05 02:54 | `7298842` | `04feeeb` | Remove the superseded MPS compatibility report |
| 2026-12-05 02:54 | `7e1ddcf` | `ce50f89` | Remove an unused chart field and an unused input ref from the frontend |
| 2026-12-05 02:55 | `bed59b4` | `69e23af` | Give WINDFM_FEATURES, R_D and pressure_from_elevation one home |
| 2026-12-05 02:57 | `53927f4` | `78e6848` | Load src modules once: import them as src.* in evaluate.py |
| 2026-12-05 02:58 | `0968f25` | `d8859eb` | Give the baseline list and the provenance helpers one home in evaluate.py |
| 2026-12-05 02:58 | `689d6f7` | `ee4bb59` | Name the protocol constants instead of repeating bare numbers |
| 2026-12-05 03:00 | `5f7211c` | `8790e64` | Make three error messages say what to do |
| 2026-12-05 03:00 | `8745dc6` | `df62037` | Correct the usage examples in the evaluate.py docstring |
| 2026-12-05 03:00 | `af6fd40` | `1131c79` | Add docstrings with purpose and units to undocumented script helpers |
| 2026-12-05 03:26 | `43d667b` | `3b316f8` | Call the Hill of Towie archive-wind row an approximate upper bound |
| 2026-12-05 03:26 | `86f5e6f` | `8f28378` | Name the La Haute Borne zip by its saved name and record the Open-Meteo licence |
| 2026-12-05 03:28 | `b8e8efa` | `c6237a0` | State where WindFM loses to climatology and where the app pipeline loses |
| 2026-12-05 03:29 | `092cc24` | `443ff99` | Give the nacelle-temperature gaps in turbine-hours |
| 2026-12-05 03:30 | `1812d43` | `e3fe173` | Let probe_forecast_archive.py probe only given single runs |
| 2026-12-05 03:30 | `cf6f66d` | `57abea8` | Check that Open-Meteo has no ECMWF IFS runs for the 2017 and 2020 test years |
| 2026-12-05 03:31 | `34236f4` | `11ee60f` | Say that the new farms' provenance files were assembled by hand |
| 2026-12-05 03:31 | `d06c995` | `622f0f3` | State how far the forecast grid cell lies from each farm |
| 2026-12-05 03:32 | `34cb536` | `4fcacd9` | Default evaluate.py to hill_of_towie instead of every registered dataset |
| 2026-12-05 03:32 | `b864f91` | `c6f26fc` | Give the verdict rule, the method labels and the percent format one home |
| 2026-12-05 03:33 | `5aa8d93` | `35d88dd` | Add the weights hint to a model-load error only when weights are missing |
| 2026-12-05 03:33 | `60415c7` | `2b8bbed` | Correct two README descriptions and note check_doc_numbers.py's limits |
| 2026-12-05 21:16 | `e5964c2` | `fcc99c9` | Remove the unused fine-tuning code and checkpoint loading |
| 2026-12-05 21:17 | `357c81c` | `e14db1f` | Remove the exploratory notebook and its plotting dependencies |
| 2026-12-05 21:17 | `3e74524` | `789f308` | Remove the bundled WindFM paper and cite it in full instead |
| 2026-12-05 21:17 | `6e4a7dc` | `e338811` | Remove SDWPF support |
| 2026-12-05 21:18 | `4d5afe1` | `5f7c7a9` | Remove the result file of the old evaluation protocol |
| 2026-12-05 21:20 | `83a8767` | `78c6220` | Run the forecast endpoint in a worker thread |
| 2026-12-05 21:22 | `2390555` | `50035f6` | Remove the unused react-leaflet dependency |
| 2026-12-05 21:23 | `9153aef` | `6bec080` | Rename WindChart to UncertaintyChart |
| 2026-12-05 21:23 | `a4382e1` | `333c06a` | Credit Open-Meteo on the page and spell out the map attribution |
| 2026-12-05 21:23 | `e1667d5` | `bb509e3` | Remove an unused time formatter from ForecastChart |
| 2026-12-05 21:24 | `80aecb1` | `4eff8c8` | Add an MIT LICENSE file and a Licence section to the README |
| 2026-12-05 21:35 | `327526c` | `5cf55c8` | Remove the unused no-reference path from evaluate.py |
| 2026-12-05 21:35 | `794919c` | `08de556` | Drop the unused max_context and clip parameters of WindFMWrapper |
| 2026-12-05 21:36 | `e6b5245` | `b93f0d0` | Remove the set-up reproduction outputs and the old-windows check |
| 2026-12-05 21:47 | `e33f2d3` | `d8b38c5` | Add a script that downloads the study's wind-farm files from Zenodo |
| 2026-12-05 21:54 | `521dffe` | `e963adc` | Build multi-year hourly SCADA tables for the forecasting study |
| 2026-12-05 22:02 | `3d89cf3` | `5b9babb` | Say in the README how the Hill of Towie WindFM run was started |
| 2026-12-05 22:07 | `72b5e94` | `48e9b2e` | Fetch the study's ECMWF IFS analysis and issued runs from Open-Meteo |
| 2026-12-05 22:07 | `b50e679` | `ff1d954` | Pin the versions the study data were built and tested with |
| 2026-12-05 22:19 | `194c754` | `8dd6c93` | Check the study's SCADA against the analysed weather |
| 2026-12-05 22:19 | `6843b64` | `4291622` | Build the study's window index |
| 2026-12-05 22:19 | `9a0cf86` | `c8d3cee` | End each turbine's hourly rows with its last year of files |
| 2026-12-05 22:24 | `01e9bce` | `7893d6a` | Add the reports of the study's data build |
| 2026-12-05 22:27 | `dfefcc6` | `0bbb231` | Pre-register the protocol of the forecasting study |
| 2026-12-05 22:27 | `e7624ff` | `325c6c3` | Document the study's data and how to rebuild it |
| 2026-12-05 22:38 | `799590f` | `a94cb34` | Amend the study protocol before any design is trained |
| 2026-12-05 22:43 | `07b0621` | `627ef46` | Run published WindFM on the study's test and confirmation windows |
| 2026-12-05 22:43 | `ebe7fcf` | `8506a9f` | Add the study's prediction store and its score-once guard |
| 2026-12-05 22:44 | `01fb9ad` | `4a590ae` | Add the dense test grids to the window index and weather fetch |
| 2026-12-05 22:47 | `a11573e` | `04db1bb` | Add the study's window inputs with the leakage guards in code |
| 2026-12-05 22:51 | `d047025` | `0877bae` | Add the study's baselines and scorer |
| 2026-12-05 22:51 | `e77a30b` | `0d4bd5d` | Check the study scorer against stored Kelmarsh and Penmanshiel numbers |
| 2026-12-05 22:55 | `501e71f` | `01924f3` | Add Design A: quantile gradient boosting on the forecast and history |
| 2026-12-05 23:04 | `8ac3488` | `ede5a29` | Record the dense grids' issued runs in the weather report |
| 2026-12-06 00:43 | `185f75a` | `a809e0f` | Record the published WindFM run on the test and confirmation windows |
| 2026-12-06 01:04 | `9c032bf` | `858f897` | Add the protocol's rolling recalibration |
| 2026-12-06 01:04 | `b1f34ac` | `88eddb0` | Add freeze and predict modes to Design A |
| 2026-12-06 01:04 | `c33dd85` | `b7d2640` | Declare scikit-learn, which Design A uses |
| 2026-12-06 01:04 | `f16069c` | `47bc193` | Let the study scorer score windows from a first origin |
| 2026-12-06 01:05 | `2de8646` | `06bc9d6` | Record Design A's training and the 2023 validation scores |
| 2026-12-06 01:05 | `a6ae437` | `97b20fa` | Add the dense test grids' windows to the window index report |
| 2026-12-06 01:06 | `30ba0bd` | `184ac14` | Freeze Design A |
| 2026-12-06 01:06 | `afc8b17` | `7f31db4` | Record the decisions made while building design A in the protocol |
| 2026-12-06 01:13 | `6aef164` | `ed73ec3` | Write up the study so far and trace its numbers |
| 2026-12-06 01:13 | `9b0fb08` | `d57f69d` | Document the study's model and scoring commands and the dense grids |
| 2026-12-06 01:39 | `a8241f5` | `454a401` | Add design B's script with its three configurations |
| 2026-12-06 01:39 | `bccb090` | `df6de10` | Add design B's model code: WindFM with a forecast input and a cached sampler |
| 2026-12-06 01:45 | `40f7714` | `1614c4c` | Amend the protocol for design B's sampler before any B configuration is validated |
| 2026-12-06 01:45 | `d77184f` | `b903e00` | Let the app-eligible B predict the dense 2024 windows it has history for |
| 2026-12-06 02:11 | `4eeebbf` | `21a02f6` | Remove the FastAPI service and its tests |
| 2026-12-06 02:11 | `69d15ca` | `2c0354b` | Remove the Next.js frontend |
| 2026-12-06 02:11 | `c238494` | `b040e95` | Drop fastapi and uvicorn from the requirements and the lock file |
| 2026-12-06 02:12 | `104c462` | `dd8b7a8` | Remove the serving-latency timing and the passages that quote it |
| 2026-12-06 02:13 | `c841cc9` | `6cd5d75` | Remove the app's forecast entry point predict() and its band tests |
| 2026-12-06 02:14 | `dc1068c` | `0eef81b` | Remove the live forecast and elevation requests from the weather client |
| 2026-12-06 02:21 | `b647dcf` | `b7b6022` | Rewrite the README for the study repository |
| 2026-12-06 02:21 | `e208723` | `12a5967` | State the storage layout and what is in git in docs/data.md |
| 2026-12-06 02:22 | `fca479b` | `cf7f230` | Say what "the app" means now that the app is removed |
| 2026-12-06 02:23 | `6bb0bc1` | `f541d32` | Keep the README heading after Reproduce the study as Project structure |
| 2026-12-06 02:24 | `eee822e` | `378bf96` | Download the WindFM weights with the hf command |
| 2026-12-06 03:32 | `003cee8` | `5f3f35d` | Add design C's model code: a small transformer with direct quantile outputs |
| 2026-12-06 03:32 | `f3a4b27` | `2f0af93` | Add design C's script with its three configurations |
| 2026-12-06 05:48 | `53420e6` | `afa6d99` | Record design C's training and the 2023 validation scores |
| 2026-12-06 05:48 | `f866d33` | `137645e` | Freeze design C |
| 2026-12-06 07:23 | `0049727` | `f3c3d9f` | Record design B's prediction runs in its report |
| 2026-12-06 07:23 | `8942554` | `ab30729` | Record design B's training and 2023 validation |
| 2026-12-06 07:23 | `b7eede5` | `48be830` | Freeze design B |
| 2026-12-06 07:25 | `aff5b4f` | `82d655a` | Record design B's test predictions |
| 2026-12-06 07:26 | `c062fdc` | `35a7c33` | Record design B's confirmation predictions |
| 2026-12-06 08:18 | `e649a94` | `1ad2939` | Record design B's test_dense predictions |
| 2026-12-06 08:38 | `52e2dcd` | `0a1b515` | Record design B's confirmation_dense predictions |
| 2026-12-06 08:39 | `cb46d88` | `38c9b3f` | Write up design B's validation and freeze, and its commands |
| 2026-12-06 08:40 | `1f352d7` | `641bb50` | Merge design C into the study branch |
| 2026-12-06 08:40 | `5fe5a15` | `ffe6e29` | Merge the removal of the web app into the study branch |
| 2026-12-06 08:48 | `c37b93e` | `ff03968` | Record the removal of the web app in the protocol's changes |
| 2026-12-06 08:48 | `de31c03` | `1658d49` | Record what design C is in the protocol's changes |
| 2026-12-06 08:49 | `31be722` | `8d23c2d` | Score design C's validation runs with the other methods |
| 2026-12-06 08:52 | `94f5613` | `f41a0ad` | Write up design C's validation and freeze in docs/study.md |
| 2026-12-06 08:52 | `c796062` | `0d49855` | State the fine-token mismatch of the published WindFM code in docs/study.md |
| 2026-12-06 08:53 | `10a52c2` | `78ba65e` | Add design C's commands and files to the README |
| 2026-12-06 08:56 | `5fda01d` | `59e4408` | Apply the protocol's recalibration in the scorer and break errors down by lead day |
| 2026-12-06 08:58 | `62caaa4` | `23273bd` | Fix the one scoring of the 2024 and 2025 windows in a script, with its rules |
| 2026-12-06 08:59 | `229a025` | `5789370` | Match stored predictions to the scored windows by window, not by row order |
| 2026-12-06 09:00 | `1a8075e` | `d3850a3` | Write the plan of the one scoring into the protocol before any test score |
| 2026-12-06 09:00 | `d358e4c` | `21f31da` | Record the pre-scoring check of every planned scoring run |
| 2026-12-06 09:25 | `4f33dcc` | `9547d93` | Score the frozen designs and the baselines on the 2024 and 2025 windows, once |
| 2026-12-06 09:39 | `edfdd46` | `ca5acd3` | Render the 2024 and 2025 result tables from the score files |
| 2026-12-06 09:40 | `76675bc` | `26f8615` | Report the 2024 and 2025 results in docs/study.md and the README |
| 2026-12-06 09:40 | `b373862` | `164cf91` | List the one scoring run in the README's commands and tree |
| 2026-12-06 09:50 | `f1df2a4` | `618ccf3` | Move the Open-Meteo client from src/api to src/weather |
| 2026-12-06 09:55 | `afb7739` | `be9d642` | Give the benchmark of published WindFM one name: scripts, module, results, write-up |
| 2026-12-06 09:57 | `3b668b6` | `60de2e0` | Remove the web app's leftovers from the benchmark's code |
| 2026-12-06 10:01 | `aee5ce9` | `5867817` | Describe the benchmark's weather-history forecast by what it is, not as the app |
| 2026-12-06 10:03 | `65ad369` | `5235e73` | Name the study's _app variants by what they are in its write-up |
| 2026-12-06 10:08 | `7c0564e` | `1c8d0f1` | Add a Makefile and map the repository as benchmark, study and data pipeline |
| 2026-12-06 10:09 | `1e2c9df` | `7e7bad6` | Name the issued-forecast test of the weather-history rows after them |
| 2026-12-06 10:09 | `e734303` | `aedd6b4` | Record in the protocol that files were renamed after scoring |
| 2026-12-06 11:16 | `5dc4a2f` | `5ec27c1` | Add the built PDF of the paper draft |
| 2026-12-06 11:16 | `dfeae3e` | `08f2001` | Add a make target that regenerates and builds the paper, and list paper/ in the repository map |
| 2026-12-06 11:16 | `fe42cf8` | `30e343f` | Add the first draft of the paper with its numbers, tables and figure data generated from the result records |
| 2026-12-06 11:53 | `eb3d9b6` | `e845750` | Add the plan of three post hoc supplementary experiments: seed variation, equal inputs, training on issued forecasts |
| 2026-12-06 11:55 | `4904aac` | `7dc7d34` | Add two post hoc scripts: origin hours by split, and the issued runs' time step |
| 2026-12-06 11:57 | `1f1dad0` | `8ac71dc` | Record the post hoc origin-hour and time-step results |
| 2026-12-06 11:57 | `81bc5c9` | `6998531` | Add a post hoc measurement of the published WindFM's fine-token head |
| 2026-12-06 11:59 | `39ed5dc` | `c4b5df3` | Record the post hoc fine-token head measurement of the published WindFM |
| 2026-12-06 12:00 | `04a3c08` | `736f86a` | Make the recalibration test independent of the git-ignored prediction store |
| 2026-12-06 12:00 | `06d1ce4` | `d3f4d3e` | Add a script that records the study's dated steps from the git history |
| 2026-12-06 12:00 | `36475af` | `9afb68f` | Add the code of the supplementary experiments: seed wrapper, S3 leakage guard, turbine embedding for C, scorer |
| 2026-12-06 12:00 | `7798554` | `95f35c7` | Record the study's dated steps from the git history |
| 2026-12-06 12:02 | `1981ae2` | `9846130` | Read frozen methods through the study's reader bound at import, and list run files from the study's root |
| 2026-12-06 12:17 | `3b174f8` | `4fe8c60` | Correct misstatements in the README and the study report |
| 2026-12-06 12:17 | `d121f32` | `85989ba` | Record in the protocol how pre-registered is read and the post hoc analyses |
| 2026-12-06 12:36 | `4fcb61a` | `216bad4` | Revise the paper: confine claims, date the record, report post hoc analyses |
| 2026-12-06 12:36 | `7b4dd0e` | `a66180c` | Add the references the revised paper cites |
| 2026-12-06 12:36 | `a234369` | `c043bd2` | Rebuild the PDF of the revised paper |
| 2026-12-06 12:38 | `a5da245` | `9d4be8d` | State in the paper that the lock file pins imported packages only |
| 2026-12-06 13:38 | `d6c731d` | `9133c43` | Let the supplementary training take its CPU thread count as an option and record it |
| 2026-12-06 13:38 | `e52e1a7` | `acfbb12` | Record the reduced scope of the supplementary experiments before the remaining run |
| 2026-12-06 13:45 | `60fe7f4` | `af8cb10` | Record that the seed experiment is restored to the supplementary scope |
| 2026-12-06 14:40 | `1c64e8f` | `2d3716b` | Add the records of the supplementary models trained on the laptop and its seed 0 check |
| 2026-12-06 14:40 | `7e9efa0` | `0e0935c` | Record that the supplementary models are retrained on a Linux GPU server |
| 2026-12-06 14:51 | `c3c2440` | `335d288` | Run the supplementary experiments on a Linux GPU server from one resumable command |
| 2026-12-06 14:51 | `fc5af6a` | `8fbb940` | Describe the server run's inputs, commands and outputs, and two laptop model files lost to a test |
| 2026-12-06 15:21 | `4fecf6c` | `df40691` | Give the paper's author without an affiliation |
| 2026-12-06 15:21 | `87490be` | `0fd68e5` | Drop editor-specific entries from .gitignore |
| 2026-12-07 01:09 | `ce961fc` | `9d806a4` | Add the records, scores and tables of the supplementary models trained on the Linux GPU server |
| 2026-12-07 01:10 | `e2f7b8c` | `349e219` | Merge the supplementary experiments: seed variation and gradient boosting without the turbine feature |
| 2026-12-07 01:34 | `64ba0a4` | `5ad1fdc` | Generate the paper's numbers and tables of the supplementary models |
| 2026-12-07 01:34 | `b5977f5` | `abad984` | Add Makefile targets for the supplementary run and its tables |
| 2026-12-07 01:41 | `13a3baf` | `308d339` | Restructure docs/supplementary.md: purpose, design, runs, deviations, reproduction |
| 2026-12-07 01:41 | `225c927` | `831eb30` | Report the supplementary seeds and A without turbine in the paper, as post hoc |
| 2026-12-07 01:41 | `6b269b2` | `c501d46` | Summarise the post hoc seeds and A without turbine in the README and study.md |
| 2026-12-07 01:45 | `5c0eda9` | `9519869` | Record the supplementary experiments in the protocol's changes as post hoc |
| 2026-12-07 01:45 | `c70cca4` | `cdbfdb8` | Name the repository wind-power-forecast-benchmark and the paper's files paper.tex and paper.pdf |
| 2026-12-07 01:45 | `e513dc3` | `21758d0` | State the command the server run of the supplementary models was started with |
| 2026-12-07 11:46 | `0b66eb2` | `287e59b` | Plan a second round of post hoc supplementary experiments |
