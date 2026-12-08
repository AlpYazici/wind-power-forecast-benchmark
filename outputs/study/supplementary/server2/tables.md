Set `server2`: models `S_r2_...`, seeds 0, 1, 2. Errors and skills in % of rated power, farm averages; skill = 1 − error / reference error; intervals from the study's block bootstrap.

### Runs

| Run | Experiment | Training windows | Training (min) | Predictions (min) | Device | Threads | Jobs at once (CPU / device) | Peak memory (MB) | Machine |
|---|---|---|---|---|---|---|---|---|---|
| `S_r2_A2_issued` | F | 7,633 | 18 | 3 | cpu | 4 | 6 / 1 | 1779 | Linux x86_64 |
| `S_r2_A2_mixed` | F | 72,681 | 78 | 3 | cpu | 4 | 6 / 1 | 4147 | Linux x86_64 |
| `S_r2_A2_no_turbine_seed0` | H | 65,048 | 74 | 22 | cpu | 4 | 6 / 1 | 3727 | Linux x86_64 |
| `S_r2_A2_no_turbine_seed1` | H | 65,048 | 82 | 16 | cpu | 4 | 6 / 1 | 3720 | Linux x86_64 |
| `S_r2_A2_no_turbine_seed2` | H | 65,048 | 77 | 11 | cpu | 4 | 6 / 1 | 3716 | Linux x86_64 |
| `S_r2_A2_seed0` | H | 65,048 | 76 | 13 | cpu | 4 | 6 / 1 | 3811 | Linux x86_64 |
| `S_r2_A2_seed1` | H | 65,048 | 83 | 10 | cpu | 4 | 6 / 1 | 3813 | Linux x86_64 |
| `S_r2_A2_seed2` | H | 65,048 | 78 | 8 | cpu | 4 | 6 / 1 | 3805 | Linux x86_64 |
| `S_r2_B2_issued` | F | 7,633 | 0 | 5 | cuda | 4 | 6 / 1 | 2890 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_mixed` | F | 72,681 | 3 | 5 | cuda | 4 | 6 / 1 | 6547 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_seed0` | H | 65,048 | 3 | 18 | cuda | 4 | 6 / 1 | 6094 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_seed1` | H | 65,048 | 3 | 18 | cuda | 4 | 6 / 1 | 6129 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_B2_seed2` | H | 65,048 | 3 | 19 | cuda | 4 | 6 / 1 | 6149 / 7907 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_C1_issued` | F | 7,633 | 5 | 0 | cpu | 4 | 6 / 1 | 2217 | Linux x86_64 |
| `S_r2_C1_mixed` | F | 72,681 | 78 | 0 | cpu | 4 | 6 / 1 | 4519 | Linux x86_64 |
| `S_r2_C1_seed0` | H | 65,048 | 74 | 1 | cpu | 4 | 6 / 1 | 4151 | Linux x86_64 |
| `S_r2_C1_seed1` | H | 65,048 | 72 | 1 | cpu | 4 | 6 / 1 | 4158 | Linux x86_64 |
| `S_r2_C1_seed2` | H | 65,048 | 48 | 0 | cpu | 4 | 6 / 1 | 4148 | Linux x86_64 |
| `S_r2_C1_turbine_seed0` | H | 65,048 | 76 | 1 | cpu | 4 | 6 / 1 | 4152 | Linux x86_64 |
| `S_r2_C1_turbine_seed1` | H | 65,048 | 75 | 1 | cpu | 4 | 6 / 1 | 4146 | Linux x86_64 |
| `S_r2_C1_turbine_seed2` | H | 65,048 | 43 | 0 | cpu | 4 | 6 / 1 | 4157 | Linux x86_64 |
| `S_r2_T_B2_mae` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3591 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_B2_mean` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4907 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_B2_median` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4907 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_B2_rmse` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3586 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_mae` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3363 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_mean` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4954 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_median` | T | – | 0 | 8 | cuda | 4 | 6 / 1 | 4954 / 7894 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_T_pub_rmse` | T | – | 0 | 4 | cuda | 4 | 6 / 1 | 3365 / 4037 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_A2_no_turbine_seed0` | H, fixed-hour reference | – | 0 | 5 | cpu | 4 | 6 / 1 | 2262 | Linux x86_64 |
| `S_r2_fixed_A2_no_turbine_seed1` | H, fixed-hour reference | – | 0 | 4 | cpu | 4 | 6 / 1 | 2235 | Linux x86_64 |
| `S_r2_fixed_A2_no_turbine_seed2` | H, fixed-hour reference | – | 0 | 4 | cpu | 4 | 6 / 1 | 2276 | Linux x86_64 |
| `S_r2_fixed_A2_seed0` | H, fixed-hour reference | – | 0 | 3 | cpu | 4 | 6 / 1 | 2297 | Linux x86_64 |
| `S_r2_fixed_A2_seed1` | H, fixed-hour reference | – | 0 | 3 | cpu | 4 | 6 / 1 | 2255 | Linux x86_64 |
| `S_r2_fixed_A2_seed2` | H, fixed-hour reference | – | 0 | 3 | cpu | 4 | 6 / 1 | 2299 | Linux x86_64 |
| `S_r2_fixed_B2_seed0` | H, fixed-hour reference | – | 0 | 18 | cuda | 4 | 6 / 1 | 2998 / 7909 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_B2_seed1` | H, fixed-hour reference | – | 0 | 18 | cuda | 4 | 6 / 1 | 3000 / 7909 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_B2_seed2` | H, fixed-hour reference | – | 0 | 18 | cuda | 4 | 6 / 1 | 3000 / 7909 | Linux x86_64, NVIDIA RTX PRO 6000 Blackwell Workstation Edition |
| `S_r2_fixed_C1_seed0` | H, fixed-hour reference | – | 0 | 0 | cpu | 4 | 6 / 1 | 2208 | Linux x86_64 |
| `S_r2_fixed_C1_seed1` | H, fixed-hour reference | – | 0 | 0 | cpu | 4 | 6 / 1 | 2263 | Linux x86_64 |
| `S_r2_fixed_C1_seed2` | H, fixed-hour reference | – | 0 | 0 | cpu | 4 | 6 / 1 | 2203 | Linux x86_64 |

### H: training windows with random start hours

Days 2017-01-11 to 2022-12-24 (2,174), seed 0; 65,048 of 89,134 drawn windows complete.

| Farm | Windows, random hours | Windows, study's index | Cramér's V, random hours | Cramér's V, study's index | Start hours per turbine, random hours | Start hours per turbine, study's index |
|---|---|---|---|---|---|---|
| Hill of Towie | 34,490 | 34,509 | 0.025 | 1.000 | 24–24 | 1–1 |
| Kelmarsh | 9,578 | 9,590 | 0.051 | 1.000 | 24–24 | 1–1 |
| Penmanshiel | 20,980 | 20,937 | 0.035 | 1.000 | 24–24 | 1–1 |

### T: the sampler against the released sampler

| Setting | Samples | Temperature | Top-p | Windows reproduced | Seconds per window, cached / released |
|---|---|---|---|---|---|
| t1 | 50 | 1.0 | 1.0 | 43 of 45 | 0.443 / 1.582 |
| mae | 20 | 0.6 | 0.9 | 45 of 45 | 0.408 / 0.729 |
| rmse | 20 | 0.9 | 0.9 | 44 of 45 | 0.424 / 0.751 |

Rule: at least 41 of 45 windows in every setting; met: published WindFM was sampled with the cached sampler (device cuda).

Largest absolute difference between a frozen or stored method's errors in these files and in the study's score files of the same windows: 0 percentage points.

### H: day-ahead MAE of each seed and spread

| Windows | Hours | Design | Seed 0 | Seed 1 | Seed 2 | Spread |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | random | A | 8.76 | 8.73 | 8.75 | 0.02 |
| validation 2023 (9,762) | random | A without turbine | 9.47 | 9.44 | 9.45 | 0.03 |
| validation 2023 (9,762) | random | B | 11.00 | 11.02 | 10.99 | 0.03 |
| validation 2023 (9,762) | random | C | 9.22 | 9.17 | 9.27 | 0.09 |
| validation 2023 (9,762) | random | C with turbine | 8.88 | 8.93 | 8.83 | 0.10 |
| validation 2023 (9,762) | fixed | A | 8.72 | 8.73 | 8.73 | 0.01 |
| validation 2023 (9,762) | fixed | A without turbine | 9.47 | 9.49 | 9.48 | 0.02 |
| validation 2023 (9,762) | fixed | B | 11.00 | 11.00 | 10.99 | 0.01 |
| validation 2023 (9,762) | fixed | C | 9.08 | 9.07 | 9.03 | 0.05 |
| primary test (253) | random | A | 8.96 | 8.92 | 8.94 | 0.04 |
| primary test (253) | random | A without turbine | 9.30 | 9.28 | 9.31 | 0.04 |
| primary test (253) | random | B | 10.84 | 10.75 | 10.92 | 0.17 |
| primary test (253) | random | C | 9.91 | 9.94 | 10.03 | 0.13 |
| primary test (253) | random | C with turbine | 9.20 | 9.34 | 9.35 | 0.15 |
| primary test (253) | fixed | A | 8.90 | 8.92 | 8.92 | 0.02 |
| primary test (253) | fixed | A without turbine | 9.30 | 9.30 | 9.30 | 0.01 |
| primary test (253) | fixed | B | 10.94 | 10.81 | 11.00 | 0.19 |
| primary test (253) | fixed | C | 10.40 | 10.55 | 10.40 | 0.15 |
| Hill of Towie 2025 (194) | random | A | 10.94 | 10.93 | 10.91 | 0.03 |
| Hill of Towie 2025 (194) | random | A without turbine | 11.52 | 11.51 | 11.52 | 0.01 |
| Hill of Towie 2025 (194) | random | B | 12.86 | 12.86 | 12.81 | 0.05 |
| Hill of Towie 2025 (194) | random | C | 12.25 | 12.38 | 12.34 | 0.13 |
| Hill of Towie 2025 (194) | random | C with turbine | 11.41 | 11.49 | 11.41 | 0.08 |
| Hill of Towie 2025 (194) | fixed | A | 10.88 | 10.88 | 10.89 | 0.01 |
| Hill of Towie 2025 (194) | fixed | A without turbine | 11.55 | 11.54 | 11.54 | 0.01 |
| Hill of Towie 2025 (194) | fixed | B | 12.87 | 12.86 | 12.95 | 0.09 |
| Hill of Towie 2025 (194) | fixed | C | 13.16 | 13.23 | 13.09 | 0.14 |
| dense 2024 (7,633) | random | A | 9.43 | 9.41 | 9.41 | 0.02 |
| dense 2024 (7,633) | random | A without turbine | 9.71 | 9.67 | 9.70 | 0.04 |
| dense 2024 (7,633) | random | B | 11.28 | 11.28 | 11.30 | 0.02 |
| dense 2024 (7,633) | random | C | 10.02 | 9.99 | 10.17 | 0.18 |
| dense 2024 (7,633) | random | C with turbine | 9.62 | 9.64 | 9.58 | 0.07 |
| dense 2024 (7,633) | fixed | A | 9.39 | 9.39 | 9.40 | 0.01 |
| dense 2024 (7,633) | fixed | A without turbine | 9.71 | 9.72 | 9.72 | 0.01 |
| dense 2024 (7,633) | fixed | B | 11.34 | 11.33 | 11.36 | 0.04 |
| dense 2024 (7,633) | fixed | C | 10.31 | 10.33 | 10.19 | 0.14 |
| dense Hill of Towie 2025 (5,804) | random | A | 10.22 | 10.21 | 10.21 | 0.01 |
| dense Hill of Towie 2025 (5,804) | random | A without turbine | 10.88 | 10.84 | 10.87 | 0.04 |
| dense Hill of Towie 2025 (5,804) | random | B | 12.66 | 12.70 | 12.66 | 0.04 |
| dense Hill of Towie 2025 (5,804) | random | C | 11.56 | 11.71 | 11.82 | 0.26 |
| dense Hill of Towie 2025 (5,804) | random | C with turbine | 10.77 | 10.87 | 10.99 | 0.22 |
| dense Hill of Towie 2025 (5,804) | fixed | A | 10.18 | 10.20 | 10.20 | 0.02 |
| dense Hill of Towie 2025 (5,804) | fixed | A without turbine | 10.87 | 10.88 | 10.87 | 0.01 |
| dense Hill of Towie 2025 (5,804) | fixed | B | 12.74 | 12.71 | 12.72 | 0.02 |
| dense Hill of Towie 2025 (5,804) | fixed | C | 12.01 | 11.98 | 11.99 | 0.03 |

### H: random hours against fixed hours, same configuration and seed

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.004 [−0.006, −0.002] loses | −0.003 [−0.005, −0.001] loses | −0.003 [−0.004, −0.001] loses | −0.002 [−0.004, −0.001] loses |
| validation 2023 (9,762) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.003 [−0.005, −0.002] loses | −0.002 [−0.004, −0.001] loses | −0.002 [−0.003, −0.001] loses | −0.001 [−0.002, −0.000] loses |
| validation 2023 (9,762) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.001 [−0.003, +0.002] tie | +0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.002] tie | +0.001 [−0.001, +0.002] tie |
| validation 2023 (9,762) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | +0.001 [+0.000, +0.002] beats | +0.002 [+0.001, +0.002] beats | +0.002 [+0.001, +0.003] beats | +0.002 [+0.001, +0.003] beats |
| validation 2023 (9,762) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.001 [−0.004, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.003, +0.000] tie |
| validation 2023 (9,762) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.000 [−0.002, +0.001] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie |
| validation 2023 (9,762) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | +0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.002] tie | +0.001 [−0.001, +0.002] tie | +0.001 [−0.001, +0.002] tie |
| validation 2023 (9,762) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| validation 2023 (9,762) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.005 [+0.002, +0.008] beats | +0.003 [+0.001, +0.005] beats | +0.002 [−0.000, +0.004] tie | +0.000 [−0.002, +0.002] tie |
| validation 2023 (9,762) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.001 [−0.000, +0.002] tie | +0.000 [−0.000, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| validation 2023 (9,762) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.003 [+0.001, +0.006] beats | +0.003 [+0.001, +0.005] beats | +0.002 [+0.001, +0.004] beats | +0.002 [+0.000, +0.003] beats |
| validation 2023 (9,762) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.001 [−0.000, +0.003] tie | +0.001 [−0.000, +0.002] tie | +0.001 [−0.000, +0.002] tie | +0.001 [+0.000, +0.001] beats |
| validation 2023 (9,762) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.000 [−0.002, +0.003] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.003, +0.004] tie |
| validation 2023 (9,762) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | −0.001 [−0.003, +0.002] tie | +0.001 [−0.002, +0.003] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.003, +0.004] tie |
| validation 2023 (9,762) | B seed 1, random hours vs B seed 1, fixed hours | MAE | −0.002 [−0.005, +0.001] tie | −0.002 [−0.005, +0.000] tie | −0.001 [−0.004, +0.001] tie | +0.000 [−0.002, +0.002] tie |
| validation 2023 (9,762) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | −0.002 [−0.005, +0.001] tie | −0.001 [−0.004, +0.001] tie | −0.000 [−0.003, +0.002] tie | +0.001 [−0.001, +0.003] tie |
| validation 2023 (9,762) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.000 [−0.002, +0.003] tie | +0.001 [−0.002, +0.003] tie | +0.001 [−0.002, +0.003] tie | −0.001 [−0.004, +0.002] tie |
| validation 2023 (9,762) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.004] tie | −0.000 [−0.004, +0.003] tie |
| validation 2023 (9,762) | C seed 0, random hours vs C seed 0, fixed hours | MAE | −0.015 [−0.035, +0.007] tie | −0.018 [−0.035, −0.002] loses | −0.022 [−0.038, −0.007] loses | −0.022 [−0.039, −0.007] loses |
| validation 2023 (9,762) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | −0.009 [−0.031, +0.017] tie | −0.012 [−0.030, +0.007] tie | −0.016 [−0.034, +0.000] tie | −0.017 [−0.035, −0.002] loses |
| validation 2023 (9,762) | C seed 1, random hours vs C seed 1, fixed hours | MAE | −0.011 [−0.036, +0.018] tie | −0.014 [−0.034, +0.007] tie | −0.015 [−0.034, +0.005] tie | −0.016 [−0.033, +0.003] tie |
| validation 2023 (9,762) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | −0.005 [−0.033, +0.030] tie | −0.008 [−0.030, +0.017] tie | −0.009 [−0.030, +0.014] tie | −0.010 [−0.029, +0.012] tie |
| validation 2023 (9,762) | C seed 2, random hours vs C seed 2, fixed hours | MAE | −0.026 [−0.057, +0.008] tie | −0.030 [−0.056, −0.002] loses | −0.033 [−0.058, −0.008] loses | −0.036 [−0.057, −0.016] loses |
| validation 2023 (9,762) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | −0.016 [−0.049, +0.020] tie | −0.021 [−0.049, +0.009] tie | −0.024 [−0.050, +0.002] tie | −0.029 [−0.051, −0.008] loses |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.023 [+0.013, +0.032] beats | +0.022 [+0.013, +0.032] beats | +0.020 [+0.011, +0.029] beats | +0.019 [+0.010, +0.029] beats |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.023 [+0.013, +0.033] beats | +0.022 [+0.013, +0.032] beats | +0.019 [+0.010, +0.029] beats | +0.017 [+0.008, +0.027] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.015 [+0.002, +0.030] beats | +0.014 [+0.003, +0.026] beats | +0.014 [+0.002, +0.026] beats | +0.014 [+0.002, +0.026] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.016 [+0.001, +0.033] beats | +0.015 [+0.002, +0.030] beats | +0.015 [+0.002, +0.029] beats | +0.015 [+0.002, +0.028] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.022 [−0.001, +0.041] tie | +0.021 [+0.002, +0.038] beats | +0.019 [+0.001, +0.035] beats | +0.018 [+0.005, +0.030] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.024 [−0.000, +0.044] tie | +0.022 [+0.002, +0.040] beats | +0.020 [+0.001, +0.037] beats | +0.018 [+0.004, +0.030] beats |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.037 [+0.016, +0.055] beats | +0.040 [+0.023, +0.055] beats | +0.041 [+0.027, +0.055] beats | +0.040 [+0.027, +0.053] beats |
| validation 2023 (9,762) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.031 [+0.003, +0.053] beats | +0.034 [+0.013, +0.052] beats | +0.035 [+0.017, +0.052] beats | +0.034 [+0.018, +0.050] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.026 [+0.006, +0.044] beats | +0.028 [+0.013, +0.042] beats | +0.029 [+0.015, +0.041] beats | +0.029 [+0.016, +0.041] beats |
| validation 2023 (9,762) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.021 [−0.001, +0.040] tie | +0.023 [+0.007, +0.038] beats | +0.024 [+0.010, +0.038] beats | +0.024 [+0.010, +0.037] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.047 [+0.009, +0.076] beats | +0.049 [+0.016, +0.076] beats | +0.050 [+0.018, +0.076] beats | +0.052 [+0.028, +0.074] beats |
| validation 2023 (9,762) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.039 [−0.002, +0.071] tie | +0.042 [+0.005, +0.071] beats | +0.043 [+0.008, +0.071] beats | +0.045 [+0.020, +0.069] beats |
| primary test (253) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.006 [−0.012, −0.001] loses | −0.005 [−0.009, −0.002] loses | −0.004 [−0.006, −0.002] loses | −0.001 [−0.002, −0.000] loses |
| primary test (253) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.002 [−0.005, +0.001] tie | −0.002 [−0.005, −0.000] loses | −0.002 [−0.004, −0.001] loses | −0.001 [−0.001, +0.001] tie |
| primary test (253) | A seed 1, random hours vs A seed 1, fixed hours | MAE | +0.000 [−0.006, +0.007] tie | −0.000 [−0.004, +0.003] tie | −0.002 [−0.005, +0.001] tie | −0.000 [−0.002, +0.002] tie |
| primary test (253) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | −0.000 [−0.003, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.000 [−0.001, +0.001] tie | +0.000 [−0.000, +0.001] tie |
| primary test (253) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.002 [−0.007, +0.003] tie | +0.001 [−0.002, +0.004] tie | −0.001 [−0.004, +0.002] tie | −0.001 [−0.002, +0.001] tie |
| primary test (253) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.002 [−0.006, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie |
| primary test (253) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | −0.001 [−0.006, +0.004] tie | −0.000 [−0.005, +0.004] tie | −0.001 [−0.005, +0.002] tie | +0.000 [−0.001, +0.002] tie |
| primary test (253) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | −0.002 [−0.005, +0.002] tie | −0.002 [−0.005, +0.001] tie | −0.002 [−0.004, +0.000] tie | −0.000 [−0.001, +0.001] tie |
| primary test (253) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.002 [−0.004, +0.009] tie | +0.003 [−0.002, +0.008] tie | +0.003 [−0.000, +0.006] tie | +0.003 [+0.002, +0.004] beats |
| primary test (253) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | −0.000 [−0.004, +0.003] tie | −0.000 [−0.002, +0.003] tie | +0.000 [−0.001, +0.002] tie | +0.001 [+0.000, +0.002] beats |
| primary test (253) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | −0.001 [−0.006, +0.004] tie | +0.003 [−0.001, +0.006] tie | +0.003 [+0.000, +0.005] beats | +0.002 [+0.001, +0.003] beats |
| primary test (253) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | −0.001 [−0.005, +0.002] tie | +0.001 [−0.002, +0.003] tie | −0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.010 [+0.001, +0.018] beats | +0.002 [−0.006, +0.010] tie | +0.005 [−0.002, +0.012] tie | +0.004 [−0.001, +0.008] tie |
| primary test (253) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.007 [−0.001, +0.015] tie | +0.004 [−0.004, +0.011] tie | +0.007 [−0.001, +0.014] tie | +0.005 [+0.001, +0.009] beats |
| primary test (253) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.005 [−0.009, +0.023] tie | +0.009 [−0.003, +0.021] tie | +0.008 [+0.000, +0.017] beats | +0.002 [−0.002, +0.005] tie |
| primary test (253) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | +0.008 [−0.006, +0.023] tie | +0.007 [−0.003, +0.017] tie | +0.007 [+0.001, +0.014] beats | +0.002 [−0.002, +0.006] tie |
| primary test (253) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.007 [−0.001, +0.015] tie | +0.004 [−0.006, +0.013] tie | +0.004 [−0.004, +0.011] tie | +0.004 [−0.001, +0.009] tie |
| primary test (253) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.006 [−0.003, +0.014] tie | +0.005 [−0.005, +0.013] tie | +0.003 [−0.004, +0.011] tie | +0.005 [−0.001, +0.010] tie |
| primary test (253) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.048 [+0.006, +0.087] beats | +0.047 [+0.017, +0.074] beats | +0.038 [+0.008, +0.062] beats | +0.021 [+0.001, +0.037] beats |
| primary test (253) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.059 [+0.016, +0.100] beats | +0.058 [+0.026, +0.086] beats | +0.047 [+0.016, +0.072] beats | +0.028 [+0.007, +0.045] beats |
| primary test (253) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.058 [+0.009, +0.105] beats | +0.052 [+0.016, +0.091] beats | +0.050 [+0.018, +0.082] beats | +0.033 [+0.014, +0.051] beats |
| primary test (253) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.065 [+0.012, +0.117] beats | +0.059 [+0.020, +0.103] beats | +0.056 [+0.022, +0.092] beats | +0.039 [+0.019, +0.058] beats |
| primary test (253) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.036 [−0.003, +0.073] tie | +0.031 [+0.003, +0.059] beats | +0.026 [−0.002, +0.052] tie | +0.013 [−0.007, +0.028] tie |
| primary test (253) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.042 [+0.004, +0.078] beats | +0.041 [+0.012, +0.070] beats | +0.035 [+0.005, +0.063] beats | +0.019 [−0.001, +0.035] tie |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.116 [+0.080, +0.153] beats | +0.078 [+0.047, +0.110] beats | +0.070 [+0.042, +0.100] beats | +0.037 [+0.019, +0.055] beats |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.119 [+0.084, +0.156] beats | +0.081 [+0.049, +0.112] beats | +0.073 [+0.043, +0.104] beats | +0.038 [+0.021, +0.056] beats |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.115 [+0.076, +0.152] beats | +0.078 [+0.043, +0.109] beats | +0.070 [+0.040, +0.100] beats | +0.041 [+0.025, +0.059] beats |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.119 [+0.082, +0.155] beats | +0.082 [+0.045, +0.114] beats | +0.073 [+0.041, +0.104] beats | +0.040 [+0.023, +0.059] beats |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.101 [+0.063, +0.140] beats | +0.064 [+0.027, +0.099] beats | +0.056 [+0.023, +0.088] beats | +0.038 [+0.020, +0.056] beats |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.103 [+0.066, +0.139] beats | +0.069 [+0.032, +0.103] beats | +0.059 [+0.026, +0.092] beats | +0.038 [+0.020, +0.056] beats |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.071 [+0.044, +0.098] beats | +0.032 [+0.005, +0.059] beats | +0.034 [+0.007, +0.062] beats | +0.017 [−0.001, +0.036] tie |
| primary test (253) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.064 [+0.037, +0.091] beats | +0.025 [−0.004, +0.053] tie | +0.028 [−0.000, +0.057] tie | +0.011 [−0.007, +0.032] tie |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.060 [+0.026, +0.089] beats | +0.027 [−0.001, +0.054] tie | +0.021 [−0.001, +0.043] tie | +0.009 [−0.005, +0.023] tie |
| primary test (253) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.057 [+0.022, +0.088] beats | +0.024 [−0.007, +0.052] tie | +0.018 [−0.006, +0.041] tie | +0.002 [−0.012, +0.017] tie |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.068 [+0.028, +0.105] beats | +0.033 [−0.009, +0.070] tie | +0.030 [−0.007, +0.068] tie | +0.025 [+0.004, +0.052] beats |
| primary test (253) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.063 [+0.020, +0.103] beats | +0.029 [−0.015, +0.067] tie | +0.025 [−0.015, +0.065] tie | +0.019 [−0.004, +0.048] tie |
| Hill of Towie 2025 (194) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.005 [−0.010, −0.001] loses | −0.003 [−0.006, −0.000] loses | −0.002 [−0.004, −0.000] loses | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.001 [−0.003, +0.002] tie | −0.001 [−0.002, +0.001] tie | −0.000 [−0.002, +0.001] tie | −0.001 [−0.001, −0.000] loses |
| Hill of Towie 2025 (194) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.005 [−0.009, −0.002] loses | −0.004 [−0.005, −0.002] loses | −0.002 [−0.004, −0.001] loses | +0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.003 [−0.007, +0.001] tie | −0.002 [−0.004, +0.001] tie | −0.001 [−0.003, +0.001] tie | −0.000 [−0.002, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.001 [−0.003, +0.001] tie | −0.000 [−0.001, +0.001] tie | −0.001 [−0.001, +0.000] tie | +0.000 [−0.000, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | +0.002 [−0.002, +0.006] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.000 [−0.002, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | +0.001 [−0.001, +0.003] tie | −0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.002 [−0.002, +0.006] tie | +0.001 [−0.002, +0.004] tie | −0.001 [−0.006, +0.002] tie | −0.002 [−0.006, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.002, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.001 [−0.003, +0.002] tie | −0.001 [−0.003, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.001 [−0.002, +0.005] tie | +0.001 [−0.002, +0.004] tie | −0.000 [−0.003, +0.003] tie | −0.001 [−0.003, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.001 [−0.001, +0.003] tie | +0.000 [−0.001, +0.002] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.000 [−0.007, +0.008] tie | +0.003 [−0.005, +0.011] tie | +0.002 [−0.004, +0.008] tie | +0.003 [−0.003, +0.009] tie |
| Hill of Towie 2025 (194) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.002 [−0.005, +0.009] tie | +0.003 [−0.004, +0.011] tie | +0.003 [−0.003, +0.008] tie | +0.003 [−0.003, +0.008] tie |
| Hill of Towie 2025 (194) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.000 [−0.005, +0.006] tie | +0.002 [−0.003, +0.009] tie | +0.002 [−0.005, +0.009] tie | +0.001 [−0.003, +0.004] tie |
| Hill of Towie 2025 (194) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | −0.002 [−0.011, +0.007] tie | +0.001 [−0.006, +0.009] tie | +0.002 [−0.005, +0.009] tie | +0.001 [−0.002, +0.005] tie |
| Hill of Towie 2025 (194) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.010 [+0.001, +0.020] beats | +0.002 [−0.007, +0.012] tie | +0.003 [−0.004, +0.010] tie | +0.001 [−0.003, +0.004] tie |
| Hill of Towie 2025 (194) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.012 [+0.001, +0.024] beats | +0.003 [−0.006, +0.012] tie | +0.004 [−0.003, +0.011] tie | +0.000 [−0.003, +0.004] tie |
| Hill of Towie 2025 (194) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.070 [+0.017, +0.121] beats | +0.076 [+0.042, +0.114] beats | +0.072 [+0.046, +0.098] beats | +0.046 [+0.025, +0.066] beats |
| Hill of Towie 2025 (194) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.076 [+0.023, +0.129] beats | +0.085 [+0.047, +0.125] beats | +0.081 [+0.054, +0.109] beats | +0.057 [+0.034, +0.079] beats |
| Hill of Towie 2025 (194) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.064 [+0.018, +0.114] beats | +0.088 [+0.056, +0.125] beats | +0.076 [+0.050, +0.104] beats | +0.053 [+0.027, +0.077] beats |
| Hill of Towie 2025 (194) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.076 [+0.029, +0.127] beats | +0.101 [+0.064, +0.140] beats | +0.089 [+0.060, +0.119] beats | +0.066 [+0.036, +0.093] beats |
| Hill of Towie 2025 (194) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.057 [+0.008, +0.105] beats | +0.072 [+0.043, +0.104] beats | +0.060 [+0.033, +0.086] beats | +0.039 [+0.017, +0.060] beats |
| Hill of Towie 2025 (194) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.058 [+0.010, +0.106] beats | +0.076 [+0.046, +0.109] beats | +0.064 [+0.037, +0.092] beats | +0.050 [+0.025, +0.074] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.133 [+0.091, +0.172] beats | +0.140 [+0.116, +0.166] beats | +0.136 [+0.110, +0.160] beats | +0.081 [+0.063, +0.098] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.135 [+0.091, +0.178] beats | +0.145 [+0.119, +0.175] beats | +0.139 [+0.112, +0.165] beats | +0.082 [+0.064, +0.100] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.132 [+0.096, +0.165] beats | +0.143 [+0.122, +0.166] beats | +0.130 [+0.105, +0.153] beats | +0.075 [+0.054, +0.094] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.134 [+0.096, +0.172] beats | +0.147 [+0.124, +0.174] beats | +0.134 [+0.107, +0.160] beats | +0.077 [+0.054, +0.099] beats |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.128 [+0.089, +0.168] beats | +0.133 [+0.110, +0.159] beats | +0.130 [+0.106, +0.153] beats | +0.079 [+0.063, +0.093] beats |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.130 [+0.088, +0.174] beats | +0.137 [+0.111, +0.166] beats | +0.135 [+0.110, +0.159] beats | +0.083 [+0.066, +0.100] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.068 [+0.030, +0.105] beats | +0.069 [+0.033, +0.101] beats | +0.069 [+0.038, +0.096] beats | +0.038 [+0.014, +0.062] beats |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.064 [+0.027, +0.098] beats | +0.066 [+0.029, +0.098] beats | +0.063 [+0.032, +0.092] beats | +0.027 [+0.001, +0.053] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.072 [+0.035, +0.109] beats | +0.060 [+0.024, +0.091] beats | +0.058 [+0.028, +0.083] beats | +0.023 [+0.002, +0.043] beats |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.062 [+0.020, +0.103] beats | +0.052 [+0.012, +0.086] beats | +0.049 [+0.017, +0.078] beats | +0.012 [−0.011, +0.034] tie |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.075 [+0.036, +0.110] beats | +0.066 [+0.035, +0.099] beats | +0.075 [+0.045, +0.103] beats | +0.041 [+0.018, +0.065] beats |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.076 [+0.037, +0.114] beats | +0.066 [+0.035, +0.098] beats | +0.075 [+0.046, +0.102] beats | +0.035 [+0.010, +0.060] beats |
| dense 2024 (7,633) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.004 [−0.005, −0.003] loses | −0.003 [−0.004, −0.002] loses | −0.002 [−0.004, −0.001] loses | −0.001 [−0.002, −0.001] loses |
| dense 2024 (7,633) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.003 [−0.004, −0.001] loses | −0.002 [−0.003, −0.001] loses | −0.002 [−0.002, −0.001] loses | −0.001 [−0.001, −0.000] loses |
| dense 2024 (7,633) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.002 [−0.004, −0.000] loses | −0.001 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | −0.000 [−0.001, +0.001] tie | +0.001 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | −0.000 [−0.000, +0.000] tie |
| dense 2024 (7,633) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.001 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | −0.001 [−0.002, −0.000] loses | −0.001 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | −0.000 [−0.002, +0.002] tie | +0.001 [−0.000, +0.002] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.001] tie |
| dense 2024 (7,633) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | −0.001 [−0.003, +0.000] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense 2024 (7,633) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.005 [+0.004, +0.007] beats | +0.004 [+0.002, +0.005] beats | +0.003 [+0.002, +0.004] beats | +0.002 [+0.001, +0.002] beats |
| dense 2024 (7,633) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.001 [+0.000, +0.001] beats | +0.001 [+0.000, +0.001] beats | +0.000 [+0.000, +0.001] beats |
| dense 2024 (7,633) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.002 [+0.000, +0.004] beats | +0.001 [+0.000, +0.003] beats | +0.001 [−0.000, +0.002] tie | +0.001 [+0.000, +0.001] beats |
| dense 2024 (7,633) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie |
| dense 2024 (7,633) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.006 [+0.002, +0.009] beats | +0.003 [+0.000, +0.005] beats | +0.002 [−0.000, +0.005] tie | +0.003 [+0.001, +0.005] beats |
| dense 2024 (7,633) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.005 [+0.002, +0.008] beats | +0.002 [−0.000, +0.005] tie | +0.002 [−0.001, +0.004] tie | +0.002 [−0.000, +0.005] tie |
| dense 2024 (7,633) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.004 [+0.001, +0.007] beats | +0.003 [+0.000, +0.006] beats | +0.002 [−0.000, +0.005] tie | +0.001 [−0.001, +0.003] tie |
| dense 2024 (7,633) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | +0.005 [+0.002, +0.008] beats | +0.003 [+0.000, +0.006] beats | +0.002 [−0.000, +0.005] tie | +0.001 [−0.001, +0.003] tie |
| dense 2024 (7,633) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.005 [+0.002, +0.009] beats | +0.003 [+0.001, +0.006] beats | +0.002 [+0.000, +0.005] beats | +0.002 [−0.000, +0.004] tie |
| dense 2024 (7,633) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.005 [+0.002, +0.009] beats | +0.004 [+0.001, +0.006] beats | +0.003 [−0.000, +0.005] tie | +0.002 [−0.000, +0.004] tie |
| dense 2024 (7,633) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.029 [+0.005, +0.050] beats | +0.027 [+0.007, +0.044] beats | +0.022 [+0.003, +0.039] beats | +0.009 [−0.005, +0.021] tie |
| dense 2024 (7,633) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.036 [+0.012, +0.058] beats | +0.033 [+0.012, +0.051] beats | +0.027 [+0.008, +0.045] beats | +0.015 [−0.000, +0.027] tie |
| dense 2024 (7,633) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.033 [+0.009, +0.057] beats | +0.029 [+0.009, +0.050] beats | +0.026 [+0.008, +0.045] beats | +0.016 [+0.005, +0.027] beats |
| dense 2024 (7,633) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.036 [+0.011, +0.062] beats | +0.032 [+0.011, +0.054] beats | +0.029 [+0.010, +0.050] beats | +0.022 [+0.010, +0.033] beats |
| dense 2024 (7,633) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.003 [−0.024, +0.024] tie | +0.004 [−0.016, +0.021] tie | +0.002 [−0.016, +0.018] tie | −0.002 [−0.016, +0.009] tie |
| dense 2024 (7,633) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.007 [−0.019, +0.030] tie | +0.009 [−0.012, +0.027] tie | +0.007 [−0.013, +0.023] tie | +0.004 [−0.011, +0.015] tie |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.068 [+0.052, +0.085] beats | +0.061 [+0.047, +0.076] beats | +0.052 [+0.040, +0.066] beats | +0.030 [+0.022, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.070 [+0.054, +0.087] beats | +0.062 [+0.048, +0.076] beats | +0.053 [+0.039, +0.067] beats | +0.030 [+0.021, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.066 [+0.049, +0.083] beats | +0.059 [+0.044, +0.072] beats | +0.051 [+0.038, +0.063] beats | +0.031 [+0.022, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.068 [+0.051, +0.085] beats | +0.059 [+0.044, +0.073] beats | +0.051 [+0.037, +0.064] beats | +0.030 [+0.022, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.060 [+0.040, +0.077] beats | +0.051 [+0.033, +0.066] beats | +0.044 [+0.029, +0.058] beats | +0.029 [+0.020, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.061 [+0.040, +0.079] beats | +0.051 [+0.033, +0.066] beats | +0.044 [+0.028, +0.058] beats | +0.029 [+0.020, +0.039] beats |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.040 [+0.018, +0.063] beats | +0.035 [+0.017, +0.054] beats | +0.031 [+0.015, +0.048] beats | +0.021 [+0.011, +0.034] beats |
| dense 2024 (7,633) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.036 [+0.013, +0.060] beats | +0.030 [+0.012, +0.050] beats | +0.026 [+0.010, +0.044] beats | +0.015 [+0.004, +0.029] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.034 [+0.015, +0.055] beats | +0.031 [+0.014, +0.047] beats | +0.026 [+0.012, +0.039] beats | +0.015 [+0.007, +0.024] beats |
| dense 2024 (7,633) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.033 [+0.014, +0.053] beats | +0.028 [+0.011, +0.044] beats | +0.022 [+0.008, +0.036] beats | +0.009 [+0.000, +0.017] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.058 [+0.029, +0.087] beats | +0.047 [+0.023, +0.069] beats | +0.042 [+0.021, +0.063] beats | +0.031 [+0.018, +0.046] beats |
| dense 2024 (7,633) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.054 [+0.024, +0.084] beats | +0.042 [+0.018, +0.066] beats | +0.037 [+0.016, +0.059] beats | +0.025 [+0.012, +0.041] beats |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs A seed 0, fixed hours | MAE | −0.004 [−0.007, −0.001] loses | −0.002 [−0.004, −0.000] loses | −0.001 [−0.003, −0.000] loses | −0.001 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs A seed 0, fixed hours | probabilistic score | −0.002 [−0.003, −0.001] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.002, −0.000] loses | −0.001 [−0.001, −0.000] loses |
| dense Hill of Towie 2025 (5,804) | A seed 1, random hours vs A seed 1, fixed hours | MAE | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie | −0.000 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A seed 1, random hours vs A seed 1, fixed hours | probabilistic score | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A seed 2, random hours vs A seed 2, fixed hours | MAE | −0.001 [−0.003, −0.000] loses | −0.001 [−0.002, +0.000] tie | −0.001 [−0.002, +0.000] tie | +0.000 [−0.000, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A seed 2, random hours vs A seed 2, fixed hours | probabilistic score | +0.000 [−0.001, +0.001] tie | +0.000 [−0.001, +0.001] tie | −0.000 [−0.001, +0.000] tie | −0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | MAE | −0.000 [−0.003, +0.001] tie | −0.001 [−0.002, +0.001] tie | −0.000 [−0.002, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 0, random hours vs A without turbine seed 0, fixed hours | probabilistic score | +0.000 [−0.001, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.001 [+0.000, +0.001] beats | +0.001 [+0.000, +0.001] beats |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | MAE | +0.004 [+0.002, +0.006] beats | +0.002 [+0.000, +0.004] beats | +0.001 [+0.000, +0.003] beats | +0.000 [−0.000, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 1, random hours vs A without turbine seed 1, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie | +0.000 [−0.000, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | MAE | +0.000 [−0.002, +0.002] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.002] tie | −0.000 [−0.001, +0.001] tie |
| dense Hill of Towie 2025 (5,804) | A without turbine seed 2, random hours vs A without turbine seed 2, fixed hours | probabilistic score | +0.001 [−0.000, +0.002] tie | +0.001 [−0.000, +0.001] tie | +0.001 [−0.000, +0.002] tie | +0.000 [−0.000, +0.000] tie |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs B seed 0, fixed hours | MAE | +0.006 [+0.002, +0.010] beats | +0.004 [+0.001, +0.008] beats | +0.003 [−0.001, +0.006] tie | +0.002 [−0.001, +0.005] tie |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs B seed 0, fixed hours | probabilistic score | +0.005 [+0.001, +0.009] beats | +0.003 [−0.000, +0.007] tie | +0.002 [−0.002, +0.005] tie | +0.001 [−0.002, +0.004] tie |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours vs B seed 1, fixed hours | MAE | +0.001 [−0.004, +0.006] tie | −0.001 [−0.005, +0.004] tie | −0.002 [−0.006, +0.002] tie | +0.000 [−0.003, +0.003] tie |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours vs B seed 1, fixed hours | probabilistic score | +0.002 [−0.003, +0.007] tie | +0.000 [−0.004, +0.005] tie | −0.001 [−0.005, +0.003] tie | +0.000 [−0.002, +0.003] tie |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours vs B seed 2, fixed hours | MAE | +0.004 [−0.001, +0.010] tie | +0.003 [−0.001, +0.007] tie | +0.002 [−0.002, +0.006] tie | +0.001 [−0.002, +0.003] tie |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours vs B seed 2, fixed hours | probabilistic score | +0.005 [−0.000, +0.010] tie | +0.003 [−0.001, +0.007] tie | +0.002 [−0.002, +0.005] tie | −0.000 [−0.003, +0.002] tie |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs C seed 0, fixed hours | MAE | +0.038 [+0.006, +0.077] beats | +0.034 [+0.008, +0.062] beats | +0.029 [+0.004, +0.054] beats | +0.024 [+0.003, +0.043] beats |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.041 [+0.010, +0.077] beats | +0.039 [+0.014, +0.065] beats | +0.035 [+0.011, +0.059] beats | +0.032 [+0.012, +0.051] beats |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours vs C seed 1, fixed hours | MAE | +0.023 [−0.015, +0.051] tie | +0.026 [−0.003, +0.051] tie | +0.025 [−0.002, +0.049] tie | +0.032 [+0.009, +0.052] beats |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.031 [−0.005, +0.060] tie | +0.034 [+0.006, +0.060] beats | +0.036 [+0.008, +0.060] beats | +0.043 [+0.020, +0.062] beats |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours vs C seed 2, fixed hours | MAE | +0.014 [−0.020, +0.053] tie | +0.015 [−0.009, +0.042] tie | +0.017 [−0.004, +0.037] tie | +0.018 [−0.002, +0.034] tie |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.015 [−0.019, +0.055] tie | +0.017 [−0.006, +0.044] tie | +0.021 [+0.002, +0.041] beats | +0.025 [+0.005, +0.041] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, fixed hours | MAE | +0.104 [+0.083, +0.128] beats | +0.095 [+0.077, +0.115] beats | +0.086 [+0.070, +0.104] beats | +0.057 [+0.048, +0.068] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, fixed hours | probabilistic score | +0.102 [+0.082, +0.125] beats | +0.093 [+0.075, +0.114] beats | +0.085 [+0.069, +0.104] beats | +0.055 [+0.045, +0.065] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, fixed hours | MAE | +0.093 [+0.071, +0.113] beats | +0.086 [+0.068, +0.103] beats | +0.075 [+0.059, +0.091] beats | +0.048 [+0.039, +0.056] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, fixed hours | probabilistic score | +0.098 [+0.075, +0.119] beats | +0.090 [+0.071, +0.109] beats | +0.078 [+0.061, +0.096] beats | +0.048 [+0.039, +0.057] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, fixed hours | MAE | +0.084 [+0.059, +0.106] beats | +0.076 [+0.059, +0.091] beats | +0.071 [+0.056, +0.084] beats | +0.046 [+0.036, +0.056] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, fixed hours | probabilistic score | +0.084 [+0.058, +0.108] beats | +0.077 [+0.060, +0.093] beats | +0.072 [+0.057, +0.086] beats | +0.046 [+0.035, +0.056] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, random hours | MAE | +0.069 [+0.040, +0.096] beats | +0.063 [+0.037, +0.089] beats | +0.059 [+0.034, +0.084] beats | +0.034 [+0.013, +0.055] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours vs C seed 0, random hours | probabilistic score | +0.063 [+0.033, +0.092] beats | +0.057 [+0.029, +0.084] beats | +0.052 [+0.025, +0.078] beats | +0.023 [+0.002, +0.045] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, random hours | MAE | +0.072 [+0.038, +0.105] beats | +0.062 [+0.034, +0.089] beats | +0.051 [+0.022, +0.077] beats | +0.016 [−0.007, +0.040] tie |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours vs C seed 1, random hours | probabilistic score | +0.069 [+0.032, +0.102] beats | +0.058 [+0.027, +0.086] beats | +0.044 [+0.011, +0.072] beats | +0.005 [−0.018, +0.031] tie |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, random hours | MAE | +0.071 [+0.031, +0.106] beats | +0.062 [+0.034, +0.088] beats | +0.055 [+0.033, +0.077] beats | +0.029 [+0.009, +0.049] beats |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours vs C seed 2, random hours | probabilistic score | +0.069 [+0.030, +0.105] beats | +0.061 [+0.033, +0.086] beats | +0.053 [+0.030, +0.074] beats | +0.022 [+0.001, +0.042] beats |

### H: success criterion over seed pairings

| Windows | Hours | Design | Against | Pairings meeting the criterion | 24 h MAE skill, range over pairings | 24 h MAE verdicts (97.5%) |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | random | B | A | 0 of 9 | −0.262 to −0.255 | 9 loses |
| validation 2023 (9,762) | random | B | A without turbine | 0 of 9 | −0.167 to −0.161 | 9 loses |
| validation 2023 (9,762) | random | C | A | 0 of 9 | −0.061 to −0.047 | 6 loses |
| validation 2023 (9,762) | random | C | A without turbine | 1 of 9 | +0.019 to +0.032 | 1 beats |
| validation 2023 (9,762) | random | C with turbine | A | 0 of 9 | −0.023 to −0.009 |  |
| validation 2023 (9,762) | random | C with turbine | A without turbine | 9 of 9 | +0.054 to +0.067 | 9 beats |
| validation 2023 (9,762) | fixed | B | A | 0 of 9 | −0.261 to −0.259 | 9 loses |
| validation 2023 (9,762) | fixed | B | A without turbine | 0 of 9 | −0.161 to −0.159 | 9 loses |
| validation 2023 (9,762) | fixed | C | A | 0 of 9 | −0.041 to −0.034 | 9 loses |
| validation 2023 (9,762) | fixed | C | A without turbine | 9 of 9 | +0.041 to +0.048 | 9 beats |
| primary test (253) | random | B | A | 0 of 9 | −0.224 to −0.200 | 9 loses |
| primary test (253) | random | B | A without turbine | 0 of 9 | −0.177 to −0.154 | 9 loses |
| primary test (253) | random | C | A | 0 of 9 | −0.125 to −0.106 | 9 loses |
| primary test (253) | random | C | A without turbine | 0 of 9 | −0.082 to −0.064 | 9 loses |
| primary test (253) | random | C with turbine | A | 0 of 9 | −0.048 to −0.027 | 4 loses |
| primary test (253) | random | C with turbine | A without turbine | 0 of 9 | −0.008 to +0.012 |  |
| primary test (253) | fixed | B | A | 0 of 9 | −0.235 to −0.211 | 9 loses |
| primary test (253) | fixed | B | A without turbine | 0 of 9 | −0.183 to −0.162 | 9 loses |
| primary test (253) | fixed | C | A | 0 of 9 | −0.185 to −0.166 | 9 loses |
| primary test (253) | fixed | C | A without turbine | 0 of 9 | −0.135 to −0.118 | 9 loses |
| Hill of Towie 2025 (194) | random | B | A | 0 of 9 | −0.179 to −0.171 | 9 loses |
| Hill of Towie 2025 (194) | random | B | A without turbine | 0 of 9 | −0.117 to −0.112 | 9 loses |
| Hill of Towie 2025 (194) | random | C | A | 0 of 9 | −0.134 to −0.120 | 9 loses |
| Hill of Towie 2025 (194) | random | C | A without turbine | 0 of 9 | −0.075 to −0.063 | 9 loses |
| Hill of Towie 2025 (194) | random | C with turbine | A | 0 of 9 | −0.052 to −0.043 | 9 loses |
| Hill of Towie 2025 (194) | random | C with turbine | A without turbine | 0 of 9 | +0.002 to +0.010 |  |
| Hill of Towie 2025 (194) | fixed | B | A | 0 of 9 | −0.190 to −0.181 | 9 loses |
| Hill of Towie 2025 (194) | fixed | B | A without turbine | 0 of 9 | −0.122 to −0.113 | 9 loses |
| Hill of Towie 2025 (194) | fixed | C | A | 0 of 9 | −0.216 to −0.202 | 9 loses |
| Hill of Towie 2025 (194) | fixed | C | A without turbine | 0 of 9 | −0.146 to −0.133 | 9 loses |
| dense 2024 (7,633) | random | B | A | 0 of 9 | −0.201 to −0.196 | 9 loses |
| dense 2024 (7,633) | random | B | A without turbine | 0 of 9 | −0.169 to −0.161 | 9 loses |
| dense 2024 (7,633) | random | C | A | 0 of 9 | −0.080 to −0.059 | 9 loses |
| dense 2024 (7,633) | random | C | A without turbine | 0 of 9 | −0.051 to −0.029 | 8 loses |
| dense 2024 (7,633) | random | C with turbine | A | 0 of 9 | −0.025 to −0.016 | 5 loses |
| dense 2024 (7,633) | random | C with turbine | A without turbine | 0 of 9 | +0.003 to +0.014 |  |
| dense 2024 (7,633) | fixed | B | A | 0 of 9 | −0.210 to −0.204 | 9 loses |
| dense 2024 (7,633) | fixed | B | A without turbine | 0 of 9 | −0.170 to −0.165 | 9 loses |
| dense 2024 (7,633) | fixed | C | A | 0 of 9 | −0.100 to −0.084 | 9 loses |
| dense 2024 (7,633) | fixed | C | A without turbine | 0 of 9 | −0.064 to −0.048 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | B | A | 0 of 9 | −0.244 to −0.239 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | B | A without turbine | 0 of 9 | −0.172 to −0.164 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C | A | 0 of 9 | −0.158 to −0.131 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C | A without turbine | 0 of 9 | −0.090 to −0.063 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C with turbine | A | 0 of 9 | −0.076 to −0.053 | 9 loses |
| dense Hill of Towie 2025 (5,804) | random | C with turbine | A without turbine | 0 of 9 | −0.013 to +0.010 |  |
| dense Hill of Towie 2025 (5,804) | fixed | B | A | 0 of 9 | −0.250 to −0.246 | 9 loses |
| dense Hill of Towie 2025 (5,804) | fixed | B | A without turbine | 0 of 9 | −0.171 to −0.168 | 9 loses |
| dense Hill of Towie 2025 (5,804) | fixed | C | A | 0 of 9 | −0.180 to −0.175 | 9 loses |
| dense Hill of Towie 2025 (5,804) | fixed | C | A without turbine | 0 of 9 | −0.105 to −0.101 | 9 loses |

### H: random hours, B, C and C with turbine against A (24 h MAE skill, 97.5% interval; criterion)

| Windows | Model | against A seed 0 | against A seed 1 | against A seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, random hours | −0.256 [−0.324, −0.176], not met (1, 2, 3) | −0.259 [−0.329, −0.177], not met (1, 2, 3) | −0.257 [−0.326, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, random hours | −0.259 [−0.326, −0.180], not met (1, 2, 3) | −0.262 [−0.331, −0.182], not met (1, 2, 3) | −0.260 [−0.328, −0.181], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, random hours | −0.255 [−0.324, −0.175], not met (1, 2, 3) | −0.259 [−0.328, −0.177], not met (1, 2, 3) | −0.257 [−0.327, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, random hours | −0.053 [−0.084, −0.013], not met (1, 2, 3) | −0.056 [−0.088, −0.014], not met (1, 2, 3) | −0.054 [−0.086, −0.014], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 1, random hours | −0.047 [−0.086, +0.002], not met (1, 2, 3) | −0.050 [−0.090, +0.001], not met (1, 2, 3) | −0.049 [−0.087, +0.001], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 2, random hours | −0.058 [−0.101, −0.002], not met (1, 2, 3) | −0.061 [−0.104, −0.004], not met (1, 2, 3) | −0.059 [−0.102, −0.004], not met (1, 2, 3) |
| validation 2023 (9,762) | C with turbine seed 0, random hours | −0.014 [−0.034, +0.009], not met (1) | −0.017 [−0.037, +0.007], not met (1) | −0.015 [−0.035, +0.008], not met (1) |
| validation 2023 (9,762) | C with turbine seed 1, random hours | −0.020 [−0.048, +0.013], not met (1) | −0.023 [−0.051, +0.011], not met (1) | −0.021 [−0.049, +0.012], not met (1) |
| validation 2023 (9,762) | C with turbine seed 2, random hours | −0.009 [−0.038, +0.017], not met (1) | −0.011 [−0.041, +0.015], not met (1) | −0.010 [−0.039, +0.016], not met (1) |
| primary test (253) | B seed 0, random hours | −0.210 [−0.350, −0.076], not met (1, 2, 3) | −0.215 [−0.358, −0.079], not met (1, 2, 3) | −0.213 [−0.354, −0.078], not met (1, 2, 3) |
| primary test (253) | B seed 1, random hours | −0.200 [−0.330, −0.069], not met (1, 2, 3) | −0.205 [−0.337, −0.072], not met (1, 2, 3) | −0.203 [−0.337, −0.071], not met (1, 2, 3) |
| primary test (253) | B seed 2, random hours | −0.219 [−0.359, −0.087], not met (1, 2, 3) | −0.224 [−0.370, −0.088], not met (1, 2, 3) | −0.222 [−0.364, −0.088], not met (1, 2, 3) |
| primary test (253) | C seed 0, random hours | −0.106 [−0.155, −0.064], not met (1, 2, 3) | −0.110 [−0.160, −0.067], not met (1, 2, 3) | −0.108 [−0.158, −0.064], not met (1, 2, 3) |
| primary test (253) | C seed 1, random hours | −0.109 [−0.160, −0.064], not met (1, 2, 3) | −0.114 [−0.167, −0.068], not met (1, 2, 3) | −0.112 [−0.164, −0.066], not met (1, 2, 3) |
| primary test (253) | C seed 2, random hours | −0.120 [−0.172, −0.073], not met (1, 2, 3) | −0.125 [−0.178, −0.077], not met (1, 2, 3) | −0.123 [−0.176, −0.076], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 0, random hours | −0.027 [−0.074, +0.013], not met (1, 3) | −0.031 [−0.080, +0.010], not met (1, 2, 3) | −0.029 [−0.076, +0.011], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 1, random hours | −0.043 [−0.096, +0.001], not met (1, 2, 3) | −0.047 [−0.103, −0.001], not met (1, 2, 3) | −0.045 [−0.100, +0.000], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 2, random hours | −0.044 [−0.091, −0.006], not met (1, 2, 3) | −0.048 [−0.098, −0.010], not met (1, 2, 3) | −0.046 [−0.094, −0.009], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 0, random hours | −0.176 [−0.258, −0.103], not met (1, 2, 3) | −0.177 [−0.257, −0.105], not met (1, 2, 3) | −0.179 [−0.261, −0.106], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, random hours | −0.175 [−0.259, −0.097], not met (1, 2, 3) | −0.176 [−0.259, −0.099], not met (1, 2, 3) | −0.178 [−0.261, −0.099], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, random hours | −0.171 [−0.254, −0.093], not met (1, 2, 3) | −0.172 [−0.252, −0.095], not met (1, 2, 3) | −0.174 [−0.257, −0.095], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, random hours | −0.120 [−0.156, −0.086], not met (1, 2, 3) | −0.120 [−0.158, −0.085], not met (1, 2, 3) | −0.122 [−0.161, −0.088], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, random hours | −0.131 [−0.173, −0.092], not met (1, 2, 3) | −0.132 [−0.175, −0.092], not met (1, 2, 3) | −0.134 [−0.177, −0.094], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, random hours | −0.128 [−0.174, −0.089], not met (1, 2, 3) | −0.129 [−0.176, −0.088], not met (1, 2, 3) | −0.131 [−0.179, −0.091], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours | −0.043 [−0.083, −0.009], not met (1, 2, 3) | −0.044 [−0.084, −0.010], not met (1, 2, 3) | −0.046 [−0.084, −0.013], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours | −0.050 [−0.094, −0.013], not met (1, 2, 3) | −0.051 [−0.095, −0.012], not met (1, 2, 3) | −0.052 [−0.094, −0.017], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours | −0.043 [−0.078, −0.013], not met (1, 2, 3) | −0.044 [−0.079, −0.014], not met (1, 2, 3) | −0.045 [−0.079, −0.017], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 0, random hours | −0.196 [−0.241, −0.153], not met (1, 2, 3) | −0.198 [−0.244, −0.154], not met (1, 2, 3) | −0.198 [−0.243, −0.154], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, random hours | −0.196 [−0.241, −0.153], not met (1, 2, 3) | −0.199 [−0.244, −0.154], not met (1, 2, 3) | −0.198 [−0.243, −0.154], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, random hours | −0.199 [−0.244, −0.155], not met (1, 2, 3) | −0.201 [−0.246, −0.157], not met (1, 2, 3) | −0.201 [−0.246, −0.157], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, random hours | −0.062 [−0.086, −0.038], not met (1, 2, 3) | −0.064 [−0.087, −0.039], not met (1, 2, 3) | −0.064 [−0.088, −0.039], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, random hours | −0.059 [−0.084, −0.033], not met (1, 2, 3) | −0.061 [−0.086, −0.035], not met (1, 2, 3) | −0.061 [−0.086, −0.035], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, random hours | −0.078 [−0.106, −0.049], not met (1, 2, 3) | −0.080 [−0.108, −0.051], not met (1, 2, 3) | −0.080 [−0.108, −0.051], not met (1, 2, 3) |
| dense 2024 (7,633) | C with turbine seed 0, random hours | −0.020 [−0.043, +0.000], not met (1, 3) | −0.022 [−0.044, −0.002], not met (1, 3) | −0.022 [−0.044, −0.002], not met (1, 3) |
| dense 2024 (7,633) | C with turbine seed 1, random hours | −0.023 [−0.050, −0.000], not met (1, 2, 3) | −0.025 [−0.052, −0.002], not met (1, 2, 3) | −0.024 [−0.051, −0.002], not met (1, 2, 3) |
| dense 2024 (7,633) | C with turbine seed 2, random hours | −0.016 [−0.047, +0.011], not met (1, 3) | −0.018 [−0.049, +0.009], not met (1, 3) | −0.017 [−0.050, +0.009], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours | −0.239 [−0.301, −0.177], not met (1, 2, 3) | −0.240 [−0.301, −0.179], not met (1, 2, 3) | −0.240 [−0.301, −0.180], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours | −0.243 [−0.307, −0.180], not met (1, 2, 3) | −0.244 [−0.309, −0.182], not met (1, 2, 3) | −0.244 [−0.308, −0.183], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours | −0.239 [−0.302, −0.177], not met (1, 2, 3) | −0.241 [−0.303, −0.178], not met (1, 2, 3) | −0.240 [−0.303, −0.179], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours | −0.131 [−0.170, −0.096], not met (1, 2, 3) | −0.133 [−0.172, −0.097], not met (1, 2, 3) | −0.132 [−0.171, −0.097], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours | −0.146 [−0.196, −0.103], not met (1, 2, 3) | −0.147 [−0.198, −0.104], not met (1, 2, 3) | −0.147 [−0.197, −0.104], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours | −0.157 [−0.195, −0.119], not met (1, 2, 3) | −0.158 [−0.196, −0.121], not met (1, 2, 3) | −0.157 [−0.196, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours | −0.053 [−0.082, −0.030], not met (1, 2, 3) | −0.055 [−0.083, −0.030], not met (1, 2, 3) | −0.054 [−0.082, −0.031], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours | −0.063 [−0.088, −0.043], not met (1, 2, 3) | −0.065 [−0.090, −0.044], not met (1, 2, 3) | −0.064 [−0.089, −0.044], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours | −0.075 [−0.116, −0.048], not met (1, 2, 3) | −0.076 [−0.117, −0.049], not met (1, 2, 3) | −0.076 [−0.116, −0.049], not met (1, 2, 3) |

### H: random hours, against A without turbine

| Windows | Model | against A without turbine seed 0 | against A without turbine seed 1 | against A without turbine seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, random hours | −0.161 [−0.214, −0.103], not met (1, 2, 3) | −0.164 [−0.217, −0.106], not met (1, 2, 3) | −0.163 [−0.215, −0.106], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, random hours | −0.164 [−0.216, −0.105], not met (1, 2, 3) | −0.167 [−0.219, −0.109], not met (1, 2, 3) | −0.166 [−0.218, −0.109], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, random hours | −0.161 [−0.212, −0.102], not met (1, 2, 3) | −0.164 [−0.216, −0.105], not met (1, 2, 3) | −0.163 [−0.215, −0.106], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, random hours | +0.027 [+0.001, +0.051], meets | +0.024 [−0.002, +0.049], not met (1) | +0.025 [−0.001, +0.049], not met (1) |
| validation 2023 (9,762) | C seed 1, random hours | +0.032 [−0.001, +0.066], not met (1) | +0.029 [−0.005, +0.063], not met (1) | +0.030 [−0.003, +0.063], not met (1) |
| validation 2023 (9,762) | C seed 2, random hours | +0.022 [−0.014, +0.059], not met (1) | +0.019 [−0.017, +0.057], not met (1) | +0.020 [−0.016, +0.056], not met (1) |
| validation 2023 (9,762) | C with turbine seed 0, random hours | +0.063 [+0.042, +0.081], meets | +0.060 [+0.040, +0.079], meets | +0.061 [+0.041, +0.079], meets |
| validation 2023 (9,762) | C with turbine seed 1, random hours | +0.057 [+0.030, +0.082], meets | +0.054 [+0.026, +0.079], meets | +0.055 [+0.027, +0.079], meets |
| validation 2023 (9,762) | C with turbine seed 2, random hours | +0.067 [+0.041, +0.089], meets | +0.065 [+0.038, +0.087], meets | +0.066 [+0.039, +0.087], meets |
| primary test (253) | B seed 0, random hours | −0.165 [−0.297, −0.045], not met (1, 2, 3) | −0.168 [−0.299, −0.050], not met (1, 2, 3) | −0.164 [−0.294, −0.045], not met (1, 2, 3) |
| primary test (253) | B seed 1, random hours | −0.155 [−0.287, −0.040], not met (1, 2, 3) | −0.159 [−0.291, −0.044], not met (1, 2, 3) | −0.154 [−0.285, −0.040], not met (1, 2, 3) |
| primary test (253) | B seed 2, random hours | −0.174 [−0.306, −0.055], not met (1, 2, 3) | −0.177 [−0.307, −0.059], not met (1, 2, 3) | −0.173 [−0.300, −0.054], not met (1, 2, 3) |
| primary test (253) | C seed 0, random hours | −0.065 [−0.120, −0.017], not met (1, 2, 3) | −0.068 [−0.123, −0.020], not met (1, 2, 3) | −0.064 [−0.120, −0.015], not met (1, 2, 3) |
| primary test (253) | C seed 1, random hours | −0.068 [−0.129, −0.012], not met (1, 2, 3) | −0.072 [−0.133, −0.015], not met (1, 2, 3) | −0.067 [−0.129, −0.012], not met (1, 2, 3) |
| primary test (253) | C seed 2, random hours | −0.078 [−0.144, −0.018], not met (1, 2, 3) | −0.082 [−0.149, −0.021], not met (1, 2, 3) | −0.078 [−0.143, −0.017], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 0, random hours | +0.011 [−0.037, +0.055], not met (1, 3) | +0.008 [−0.042, +0.051], not met (1, 3) | +0.012 [−0.037, +0.055], not met (1, 3) |
| primary test (253) | C with turbine seed 1, random hours | −0.004 [−0.058, +0.044], not met (1, 2, 3) | −0.007 [−0.061, +0.041], not met (1, 2, 3) | −0.003 [−0.057, +0.045], not met (1, 2, 3) |
| primary test (253) | C with turbine seed 2, random hours | −0.005 [−0.061, +0.046], not met (1, 3) | −0.008 [−0.063, +0.043], not met (1, 3) | −0.004 [−0.058, +0.046], not met (1, 3) |
| Hill of Towie 2025 (194) | B seed 0, random hours | −0.117 [−0.182, −0.046], not met (1, 2, 3) | −0.117 [−0.181, −0.049], not met (1, 2, 3) | −0.117 [−0.180, −0.048], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, random hours | −0.116 [−0.184, −0.044], not met (1, 2, 3) | −0.117 [−0.183, −0.046], not met (1, 2, 3) | −0.116 [−0.182, −0.043], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, random hours | −0.112 [−0.179, −0.040], not met (1, 2, 3) | −0.113 [−0.179, −0.043], not met (1, 2, 3) | −0.112 [−0.177, −0.041], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, random hours | −0.063 [−0.105, −0.023], not met (1, 2, 3) | −0.064 [−0.106, −0.024], not met (1, 2, 3) | −0.063 [−0.106, −0.024], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, random hours | −0.074 [−0.121, −0.033], not met (1, 2, 3) | −0.075 [−0.120, −0.035], not met (1, 2, 3) | −0.074 [−0.120, −0.034], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, random hours | −0.071 [−0.123, −0.030], not met (1, 2, 3) | −0.072 [−0.122, −0.030], not met (1, 2, 3) | −0.071 [−0.121, −0.031], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 0, random hours | +0.009 [−0.022, +0.038], not met (1, 3) | +0.009 [−0.023, +0.037], not met (1, 3) | +0.010 [−0.023, +0.038], not met (1, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours | +0.003 [−0.036, +0.036], not met (1, 3) | +0.002 [−0.036, +0.035], not met (1, 3) | +0.003 [−0.036, +0.036], not met (1, 3) |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours | +0.010 [−0.025, +0.041], not met (1, 3) | +0.009 [−0.025, +0.039], not met (1, 3) | +0.010 [−0.024, +0.041], not met (1, 3) |
| dense 2024 (7,633) | B seed 0, random hours | −0.161 [−0.196, −0.126], not met (1, 2, 3) | −0.166 [−0.202, −0.131], not met (1, 2, 3) | −0.162 [−0.198, −0.127], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, random hours | −0.162 [−0.197, −0.126], not met (1, 2, 3) | −0.167 [−0.203, −0.131], not met (1, 2, 3) | −0.163 [−0.198, −0.127], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, random hours | −0.164 [−0.200, −0.127], not met (1, 2, 3) | −0.169 [−0.205, −0.133], not met (1, 2, 3) | −0.165 [−0.201, −0.129], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, random hours | −0.031 [−0.061, −0.001], not met (1, 2, 3) | −0.036 [−0.066, −0.006], not met (1, 2, 3) | −0.032 [−0.062, −0.002], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, random hours | −0.029 [−0.055, +0.000], not met (1, 2, 3) | −0.033 [−0.059, −0.004], not met (1, 2, 3) | −0.029 [−0.055, −0.001], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, random hours | −0.047 [−0.080, −0.012], not met (1, 2, 3) | −0.051 [−0.084, −0.017], not met (1, 2, 3) | −0.048 [−0.081, −0.013], not met (1, 2, 3) |
| dense 2024 (7,633) | C with turbine seed 0, random hours | +0.010 [−0.018, +0.036], not met (1, 3) | +0.006 [−0.021, +0.032], not met (1, 3) | +0.009 [−0.018, +0.035], not met (1, 3) |
| dense 2024 (7,633) | C with turbine seed 1, random hours | +0.007 [−0.021, +0.034], not met (1, 3) | +0.003 [−0.026, +0.030], not met (1, 3) | +0.006 [−0.023, +0.034], not met (1, 3) |
| dense 2024 (7,633) | C with turbine seed 2, random hours | +0.014 [−0.018, +0.042], not met (1, 3) | +0.010 [−0.022, +0.037], not met (1, 3) | +0.013 [−0.019, +0.041], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours | −0.164 [−0.211, −0.117], not met (1, 2, 3) | −0.168 [−0.215, −0.120], not met (1, 2, 3) | −0.165 [−0.211, −0.118], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, random hours | −0.168 [−0.216, −0.119], not met (1, 2, 3) | −0.172 [−0.221, −0.122], not met (1, 2, 3) | −0.169 [−0.217, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, random hours | −0.164 [−0.212, −0.116], not met (1, 2, 3) | −0.168 [−0.216, −0.119], not met (1, 2, 3) | −0.165 [−0.212, −0.117], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours | −0.063 [−0.104, −0.029], not met (1, 2, 3) | −0.066 [−0.108, −0.032], not met (1, 2, 3) | −0.064 [−0.105, −0.030], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, random hours | −0.077 [−0.119, −0.040], not met (1, 2, 3) | −0.080 [−0.123, −0.045], not met (1, 2, 3) | −0.077 [−0.120, −0.042], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, random hours | −0.087 [−0.132, −0.045], not met (1, 2, 3) | −0.090 [−0.137, −0.048], not met (1, 2, 3) | −0.087 [−0.133, −0.046], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 0, random hours | +0.010 [−0.018, +0.036], not met (1, 3) | +0.007 [−0.021, +0.033], not met (1, 3) | +0.010 [−0.018, +0.036], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 1, random hours | +0.001 [−0.024, +0.023], not met (1, 3) | −0.003 [−0.027, +0.020], not met (1, 3) | +0.000 [−0.024, +0.022], not met (1, 3) |
| dense Hill of Towie 2025 (5,804) | C with turbine seed 2, random hours | −0.010 [−0.047, +0.017], not met (1, 3) | −0.013 [−0.050, +0.015], not met (1, 3) | −0.011 [−0.047, +0.017], not met (1, 3) |

### H: fixed hours, B and C against A

| Windows | Model | against A seed 0 | against A seed 1 | against A seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, fixed hours | −0.261 [−0.329, −0.180], not met (1, 2, 3) | −0.260 [−0.328, −0.179], not met (1, 2, 3) | −0.259 [−0.328, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, fixed hours | −0.261 [−0.328, −0.181], not met (1, 2, 3) | −0.261 [−0.328, −0.181], not met (1, 2, 3) | −0.259 [−0.327, −0.178], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, fixed hours | −0.260 [−0.329, −0.180], not met (1, 2, 3) | −0.260 [−0.328, −0.179], not met (1, 2, 3) | −0.259 [−0.328, −0.177], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, fixed hours | −0.041 [−0.064, −0.018], not met (1, 2, 3) | −0.041 [−0.063, −0.017], not met (1, 2, 3) | −0.040 [−0.063, −0.015], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 1, fixed hours | −0.040 [−0.065, −0.014], not met (1, 2, 3) | −0.039 [−0.064, −0.014], not met (1, 2, 3) | −0.038 [−0.064, −0.012], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 2, fixed hours | −0.035 [−0.059, −0.009], not met (1, 2, 3) | −0.035 [−0.059, −0.008], not met (1, 2, 3) | −0.034 [−0.058, −0.007], not met (1, 2, 3) |
| primary test (253) | B seed 0, fixed hours | −0.229 [−0.375, −0.095], not met (1, 2, 3) | −0.226 [−0.373, −0.092], not met (1, 2, 3) | −0.226 [−0.372, −0.091], not met (1, 2, 3) |
| primary test (253) | B seed 1, fixed hours | −0.214 [−0.351, −0.079], not met (1, 2, 3) | −0.211 [−0.348, −0.079], not met (1, 2, 3) | −0.211 [−0.349, −0.076], not met (1, 2, 3) |
| primary test (253) | B seed 2, fixed hours | −0.235 [−0.383, −0.099], not met (1, 2, 3) | −0.232 [−0.380, −0.095], not met (1, 2, 3) | −0.233 [−0.378, −0.096], not met (1, 2, 3) |
| primary test (253) | C seed 0, fixed hours | −0.169 [−0.231, −0.116], not met (1, 2, 3) | −0.166 [−0.230, −0.112], not met (1, 2, 3) | −0.166 [−0.231, −0.112], not met (1, 2, 3) |
| primary test (253) | C seed 1, fixed hours | −0.185 [−0.256, −0.128], not met (1, 2, 3) | −0.183 [−0.252, −0.126], not met (1, 2, 3) | −0.183 [−0.254, −0.126], not met (1, 2, 3) |
| primary test (253) | C seed 2, fixed hours | −0.169 [−0.229, −0.119], not met (1, 2, 3) | −0.166 [−0.224, −0.116], not met (1, 2, 3) | −0.166 [−0.228, −0.117], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 0, fixed hours | −0.183 [−0.267, −0.107], not met (1, 2, 3) | −0.183 [−0.267, −0.107], not met (1, 2, 3) | −0.182 [−0.266, −0.107], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, fixed hours | −0.182 [−0.266, −0.104], not met (1, 2, 3) | −0.182 [−0.266, −0.104], not met (1, 2, 3) | −0.181 [−0.264, −0.103], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, fixed hours | −0.189 [−0.276, −0.111], not met (1, 2, 3) | −0.190 [−0.278, −0.112], not met (1, 2, 3) | −0.189 [−0.275, −0.111], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, fixed hours | −0.210 [−0.279, −0.145], not met (1, 2, 3) | −0.210 [−0.282, −0.145], not met (1, 2, 3) | −0.209 [−0.279, −0.145], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, fixed hours | −0.215 [−0.289, −0.151], not met (1, 2, 3) | −0.216 [−0.291, −0.151], not met (1, 2, 3) | −0.215 [−0.288, −0.151], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, fixed hours | −0.202 [−0.272, −0.145], not met (1, 2, 3) | −0.203 [−0.275, −0.145], not met (1, 2, 3) | −0.202 [−0.271, −0.144], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 0, fixed hours | −0.208 [−0.252, −0.165], not met (1, 2, 3) | −0.207 [−0.253, −0.164], not met (1, 2, 3) | −0.206 [−0.252, −0.162], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, fixed hours | −0.206 [−0.251, −0.163], not met (1, 2, 3) | −0.206 [−0.251, −0.162], not met (1, 2, 3) | −0.204 [−0.250, −0.159], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, fixed hours | −0.210 [−0.254, −0.166], not met (1, 2, 3) | −0.210 [−0.255, −0.165], not met (1, 2, 3) | −0.208 [−0.254, −0.163], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, fixed hours | −0.098 [−0.122, −0.075], not met (1, 2, 3) | −0.098 [−0.121, −0.075], not met (1, 2, 3) | −0.097 [−0.121, −0.073], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, fixed hours | −0.100 [−0.136, −0.073], not met (1, 2, 3) | −0.099 [−0.136, −0.073], not met (1, 2, 3) | −0.098 [−0.135, −0.071], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, fixed hours | −0.085 [−0.109, −0.061], not met (1, 2, 3) | −0.085 [−0.108, −0.061], not met (1, 2, 3) | −0.084 [−0.107, −0.060], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, fixed hours | −0.250 [−0.312, −0.191], not met (1, 2, 3) | −0.249 [−0.311, −0.188], not met (1, 2, 3) | −0.249 [−0.311, −0.189], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, fixed hours | −0.248 [−0.311, −0.189], not met (1, 2, 3) | −0.247 [−0.310, −0.186], not met (1, 2, 3) | −0.246 [−0.309, −0.186], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, fixed hours | −0.249 [−0.310, −0.189], not met (1, 2, 3) | −0.247 [−0.309, −0.187], not met (1, 2, 3) | −0.247 [−0.308, −0.187], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, fixed hours | −0.180 [−0.227, −0.147], not met (1, 2, 3) | −0.178 [−0.226, −0.145], not met (1, 2, 3) | −0.178 [−0.226, −0.144], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, fixed hours | −0.177 [−0.221, −0.142], not met (1, 2, 3) | −0.175 [−0.220, −0.139], not met (1, 2, 3) | −0.175 [−0.219, −0.140], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, fixed hours | −0.178 [−0.227, −0.142], not met (1, 2, 3) | −0.176 [−0.225, −0.140], not met (1, 2, 3) | −0.176 [−0.225, −0.140], not met (1, 2, 3) |

### H: fixed hours, against A without turbine

| Windows | Model | against A without turbine seed 0 | against A without turbine seed 1 | against A without turbine seed 2 |
|---|---|---|---|---|
| validation 2023 (9,762) | B seed 0, fixed hours | −0.161 [−0.212, −0.105], not met (1, 2, 3) | −0.159 [−0.210, −0.102], not met (1, 2, 3) | −0.160 [−0.212, −0.101], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 1, fixed hours | −0.161 [−0.212, −0.105], not met (1, 2, 3) | −0.159 [−0.210, −0.101], not met (1, 2, 3) | −0.160 [−0.212, −0.101], not met (1, 2, 3) |
| validation 2023 (9,762) | B seed 2, fixed hours | −0.161 [−0.211, −0.105], not met (1, 2, 3) | −0.159 [−0.210, −0.101], not met (1, 2, 3) | −0.159 [−0.211, −0.101], not met (1, 2, 3) |
| validation 2023 (9,762) | C seed 0, fixed hours | +0.041 [+0.020, +0.061], meets | +0.043 [+0.021, +0.063], meets | +0.042 [+0.020, +0.063], meets |
| validation 2023 (9,762) | C seed 1, fixed hours | +0.043 [+0.019, +0.065], meets | +0.044 [+0.020, +0.068], meets | +0.044 [+0.019, +0.067], meets |
| validation 2023 (9,762) | C seed 2, fixed hours | +0.047 [+0.021, +0.068], meets | +0.048 [+0.023, +0.070], meets | +0.048 [+0.022, +0.070], meets |
| primary test (253) | B seed 0, fixed hours | −0.177 [−0.311, −0.057], not met (1, 2, 3) | −0.177 [−0.309, −0.057], not met (1, 2, 3) | −0.176 [−0.309, −0.059], not met (1, 2, 3) |
| primary test (253) | B seed 1, fixed hours | −0.163 [−0.292, −0.044], not met (1, 2, 3) | −0.162 [−0.290, −0.045], not met (1, 2, 3) | −0.162 [−0.291, −0.044], not met (1, 2, 3) |
| primary test (253) | B seed 2, fixed hours | −0.183 [−0.319, −0.061], not met (1, 2, 3) | −0.183 [−0.320, −0.061], not met (1, 2, 3) | −0.183 [−0.316, −0.061], not met (1, 2, 3) |
| primary test (253) | C seed 0, fixed hours | −0.119 [−0.188, −0.060], not met (1, 2, 3) | −0.119 [−0.188, −0.059], not met (1, 2, 3) | −0.119 [−0.188, −0.058], not met (1, 2, 3) |
| primary test (253) | C seed 1, fixed hours | −0.135 [−0.204, −0.071], not met (1, 2, 3) | −0.135 [−0.202, −0.071], not met (1, 2, 3) | −0.135 [−0.203, −0.071], not met (1, 2, 3) |
| primary test (253) | C seed 2, fixed hours | −0.119 [−0.182, −0.059], not met (1, 2, 3) | −0.119 [−0.184, −0.059], not met (1, 2, 3) | −0.118 [−0.184, −0.060], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 0, fixed hours | −0.115 [−0.183, −0.041], not met (1, 2, 3) | −0.116 [−0.184, −0.043], not met (1, 2, 3) | −0.115 [−0.182, −0.044], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 1, fixed hours | −0.113 [−0.183, −0.043], not met (1, 2, 3) | −0.115 [−0.183, −0.043], not met (1, 2, 3) | −0.114 [−0.183, −0.044], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | B seed 2, fixed hours | −0.121 [−0.189, −0.049], not met (1, 2, 3) | −0.122 [−0.190, −0.049], not met (1, 2, 3) | −0.122 [−0.188, −0.050], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 0, fixed hours | −0.140 [−0.202, −0.082], not met (1, 2, 3) | −0.141 [−0.203, −0.084], not met (1, 2, 3) | −0.141 [−0.201, −0.084], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 1, fixed hours | −0.145 [−0.211, −0.091], not met (1, 2, 3) | −0.146 [−0.213, −0.092], not met (1, 2, 3) | −0.146 [−0.211, −0.093], not met (1, 2, 3) |
| Hill of Towie 2025 (194) | C seed 2, fixed hours | −0.133 [−0.196, −0.079], not met (1, 2, 3) | −0.134 [−0.198, −0.081], not met (1, 2, 3) | −0.134 [−0.195, −0.080], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 0, fixed hours | −0.168 [−0.203, −0.132], not met (1, 2, 3) | −0.166 [−0.201, −0.131], not met (1, 2, 3) | −0.166 [−0.201, −0.131], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 1, fixed hours | −0.166 [−0.202, −0.130], not met (1, 2, 3) | −0.165 [−0.201, −0.128], not met (1, 2, 3) | −0.165 [−0.201, −0.128], not met (1, 2, 3) |
| dense 2024 (7,633) | B seed 2, fixed hours | −0.170 [−0.207, −0.134], not met (1, 2, 3) | −0.169 [−0.205, −0.132], not met (1, 2, 3) | −0.169 [−0.205, −0.132], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 0, fixed hours | −0.062 [−0.093, −0.030], not met (1, 2, 3) | −0.061 [−0.091, −0.029], not met (1, 2, 3) | −0.061 [−0.092, −0.029], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 1, fixed hours | −0.064 [−0.104, −0.028], not met (1, 2, 3) | −0.062 [−0.102, −0.027], not met (1, 2, 3) | −0.062 [−0.102, −0.027], not met (1, 2, 3) |
| dense 2024 (7,633) | C seed 2, fixed hours | −0.049 [−0.078, −0.018], not met (1, 2, 3) | −0.048 [−0.076, −0.016], not met (1, 2, 3) | −0.048 [−0.076, −0.017], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 0, fixed hours | −0.171 [−0.220, −0.123], not met (1, 2, 3) | −0.170 [−0.220, −0.121], not met (1, 2, 3) | −0.171 [−0.222, −0.123], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 1, fixed hours | −0.169 [−0.218, −0.120], not met (1, 2, 3) | −0.168 [−0.218, −0.119], not met (1, 2, 3) | −0.169 [−0.219, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | B seed 2, fixed hours | −0.170 [−0.218, −0.120], not met (1, 2, 3) | −0.169 [−0.218, −0.119], not met (1, 2, 3) | −0.170 [−0.218, −0.120], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 0, fixed hours | −0.105 [−0.154, −0.067], not met (1, 2, 3) | −0.104 [−0.152, −0.066], not met (1, 2, 3) | −0.105 [−0.154, −0.067], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 1, fixed hours | −0.102 [−0.142, −0.071], not met (1, 2, 3) | −0.101 [−0.141, −0.070], not met (1, 2, 3) | −0.102 [−0.142, −0.071], not met (1, 2, 3) |
| dense Hill of Towie 2025 (5,804) | C seed 2, fixed hours | −0.103 [−0.149, −0.066], not met (1, 2, 3) | −0.102 [−0.148, −0.065], not met (1, 2, 3) | −0.103 [−0.150, −0.066], not met (1, 2, 3) |

### H: each seed against seed 0

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| primary test (253) | A seed 1, random hours vs A seed 0, random hours | MAE | +0.004 [−0.001, +0.010] tie | +0.004 [+0.001, +0.008] beats | +0.003 [−0.001, +0.006] tie | +0.001 [−0.000, +0.002] tie |
| primary test (253) | A seed 2, random hours vs A seed 0, random hours | MAE | +0.002 [−0.002, +0.007] tie | +0.003 [+0.000, +0.006] beats | +0.002 [−0.001, +0.004] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | A without turbine seed 1, random hours vs A without turbine seed 0, random hours | MAE | +0.003 [−0.001, +0.007] tie | +0.002 [−0.000, +0.005] tie | +0.003 [+0.000, +0.005] beats | +0.001 [+0.000, +0.002] beats |
| primary test (253) | A without turbine seed 2, random hours vs A without turbine seed 0, random hours | MAE | −0.001 [−0.005, +0.003] tie | +0.003 [+0.000, +0.005] beats | +0.003 [+0.001, +0.005] beats | +0.001 [−0.000, +0.002] tie |
| primary test (253) | B seed 1, random hours vs B seed 0, random hours | MAE | +0.008 [−0.012, +0.037] tie | +0.016 [+0.001, +0.035] beats | +0.013 [+0.003, +0.025] beats | +0.002 [−0.003, +0.008] tie |
| primary test (253) | B seed 2, random hours vs B seed 0, random hours | MAE | −0.008 [−0.024, +0.007] tie | −0.004 [−0.015, +0.006] tie | −0.004 [−0.014, +0.006] tie | +0.001 [−0.005, +0.007] tie |
| primary test (253) | C seed 1, random hours vs C seed 0, random hours | MAE | −0.003 [−0.024, +0.019] tie | −0.003 [−0.016, +0.010] tie | +0.001 [−0.009, +0.012] tie | −0.002 [−0.009, +0.007] tie |
| primary test (253) | C seed 2, random hours vs C seed 0, random hours | MAE | −0.013 [−0.036, +0.011] tie | −0.013 [−0.030, +0.003] tie | −0.008 [−0.023, +0.008] tie | −0.010 [−0.020, −0.000] loses |
| primary test (253) | C with turbine seed 1, random hours vs C with turbine seed 0, random hours | MAE | −0.015 [−0.040, +0.010] tie | −0.009 [−0.028, +0.010] tie | −0.011 [−0.028, +0.005] tie | −0.010 [−0.018, −0.002] loses |
| primary test (253) | C with turbine seed 2, random hours vs C with turbine seed 0, random hours | MAE | −0.016 [−0.049, +0.011] tie | −0.012 [−0.036, +0.009] tie | −0.011 [−0.032, +0.008] tie | −0.002 [−0.013, +0.011] tie |
| primary test (253) | A seed 1, fixed hours vs A seed 0, fixed hours | MAE | −0.002 [−0.008, +0.002] tie | −0.000 [−0.003, +0.002] tie | +0.000 [−0.002, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | A seed 2, fixed hours vs A seed 0, fixed hours | MAE | −0.002 [−0.008, +0.004] tie | −0.004 [−0.008, +0.001] tie | −0.002 [−0.005, +0.002] tie | −0.001 [−0.002, +0.001] tie |
| primary test (253) | A without turbine seed 1, fixed hours vs A without turbine seed 0, fixed hours | MAE | −0.000 [−0.005, +0.004] tie | −0.001 [−0.003, +0.002] tie | −0.001 [−0.003, +0.000] tie | −0.001 [−0.002, −0.000] loses |
| primary test (253) | A without turbine seed 2, fixed hours vs A without turbine seed 0, fixed hours | MAE | −0.001 [−0.005, +0.004] tie | −0.000 [−0.003, +0.002] tie | −0.001 [−0.003, +0.001] tie | −0.000 [−0.001, +0.000] tie |
| primary test (253) | B seed 1, fixed hours vs B seed 0, fixed hours | MAE | +0.012 [−0.006, +0.032] tie | +0.009 [−0.003, +0.021] tie | +0.010 [+0.001, +0.019] beats | +0.004 [−0.001, +0.010] tie |
| primary test (253) | B seed 2, fixed hours vs B seed 0, fixed hours | MAE | −0.005 [−0.024, +0.013] tie | −0.007 [−0.023, +0.009] tie | −0.003 [−0.018, +0.013] tie | +0.000 [−0.008, +0.009] tie |
| primary test (253) | C seed 1, fixed hours vs C seed 0, fixed hours | MAE | −0.014 [−0.050, +0.015] tie | −0.009 [−0.042, +0.016] tie | −0.012 [−0.040, +0.009] tie | −0.014 [−0.028, −0.003] loses |
| primary test (253) | C seed 2, fixed hours vs C seed 0, fixed hours | MAE | +0.000 [−0.029, +0.024] tie | +0.004 [−0.013, +0.018] tie | +0.004 [−0.011, +0.018] tie | −0.002 [−0.011, +0.007] tie |
| Hill of Towie 2025 (194) | A seed 1, random hours vs A seed 0, random hours | MAE | +0.001 [−0.003, +0.004] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.002, +0.003] tie | +0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A seed 2, random hours vs A seed 0, random hours | MAE | +0.002 [−0.002, +0.006] tie | +0.001 [−0.001, +0.003] tie | +0.000 [−0.001, +0.002] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, random hours vs A without turbine seed 0, random hours | MAE | +0.001 [−0.002, +0.004] tie | +0.001 [−0.001, +0.003] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, random hours vs A without turbine seed 0, random hours | MAE | −0.000 [−0.003, +0.004] tie | +0.001 [−0.001, +0.003] tie | −0.001 [−0.003, +0.001] tie | −0.001 [−0.002, +0.001] tie |
| Hill of Towie 2025 (194) | B seed 1, random hours vs B seed 0, random hours | MAE | +0.000 [−0.012, +0.012] tie | +0.007 [−0.004, +0.018] tie | +0.003 [−0.007, +0.012] tie | +0.001 [−0.005, +0.007] tie |
| Hill of Towie 2025 (194) | B seed 2, random hours vs B seed 0, random hours | MAE | +0.004 [−0.006, +0.016] tie | +0.004 [−0.005, +0.014] tie | +0.001 [−0.006, +0.008] tie | −0.000 [−0.005, +0.005] tie |
| Hill of Towie 2025 (194) | C seed 1, random hours vs C seed 0, random hours | MAE | −0.011 [−0.032, +0.006] tie | +0.007 [−0.012, +0.025] tie | +0.006 [−0.012, +0.022] tie | +0.010 [−0.001, +0.022] tie |
| Hill of Towie 2025 (194) | C seed 2, random hours vs C seed 0, random hours | MAE | −0.008 [−0.041, +0.028] tie | −0.001 [−0.028, +0.025] tie | −0.008 [−0.034, +0.018] tie | −0.005 [−0.019, +0.009] tie |
| Hill of Towie 2025 (194) | C with turbine seed 1, random hours vs C with turbine seed 0, random hours | MAE | −0.006 [−0.032, +0.017] tie | −0.003 [−0.019, +0.014] tie | −0.006 [−0.018, +0.005] tie | −0.005 [−0.013, +0.001] tie |
| Hill of Towie 2025 (194) | C with turbine seed 2, random hours vs C with turbine seed 0, random hours | MAE | +0.000 [−0.022, +0.021] tie | −0.004 [−0.019, +0.009] tie | −0.002 [−0.014, +0.008] tie | −0.001 [−0.009, +0.006] tie |
| Hill of Towie 2025 (194) | A seed 1, fixed hours vs A seed 0, fixed hours | MAE | +0.000 [−0.004, +0.005] tie | +0.001 [−0.002, +0.004] tie | +0.001 [−0.001, +0.002] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A seed 2, fixed hours vs A seed 0, fixed hours | MAE | −0.000 [−0.004, +0.004] tie | −0.000 [−0.003, +0.003] tie | −0.000 [−0.002, +0.001] tie | −0.001 [−0.002, +0.000] tie |
| Hill of Towie 2025 (194) | A without turbine seed 1, fixed hours vs A without turbine seed 0, fixed hours | MAE | +0.001 [−0.002, +0.004] tie | −0.000 [−0.002, +0.002] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.003] tie |
| Hill of Towie 2025 (194) | A without turbine seed 2, fixed hours vs A without turbine seed 0, fixed hours | MAE | +0.001 [−0.003, +0.005] tie | +0.000 [−0.003, +0.003] tie | −0.000 [−0.002, +0.002] tie | −0.000 [−0.001, +0.001] tie |
| Hill of Towie 2025 (194) | B seed 1, fixed hours vs B seed 0, fixed hours | MAE | +0.001 [−0.010, +0.011] tie | +0.008 [−0.002, +0.017] tie | +0.003 [−0.006, +0.012] tie | +0.004 [−0.002, +0.010] tie |
| Hill of Towie 2025 (194) | B seed 2, fixed hours vs B seed 0, fixed hours | MAE | −0.006 [−0.017, +0.006] tie | +0.005 [−0.007, +0.017] tie | −0.001 [−0.010, +0.009] tie | +0.002 [−0.003, +0.007] tie |
| Hill of Towie 2025 (194) | C seed 1, fixed hours vs C seed 0, fixed hours | MAE | −0.005 [−0.019, +0.011] tie | −0.006 [−0.019, +0.007] tie | +0.001 [−0.013, +0.018] tie | +0.002 [−0.008, +0.015] tie |
| Hill of Towie 2025 (194) | C seed 2, fixed hours vs C seed 0, fixed hours | MAE | +0.006 [−0.013, +0.026] tie | +0.003 [−0.010, +0.017] tie | +0.005 [−0.007, +0.018] tie | +0.002 [−0.006, +0.012] tie |

### H: frozen designs on the same windows

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | frozen B vs frozen A | MAE | −0.259 [−0.327, −0.178] loses | −0.294 [−0.361, −0.220] loses | −0.314 [−0.385, −0.237] loses | −0.354 [−0.430, −0.279] loses |
| validation 2023 (9,762) | frozen B vs frozen A | probabilistic score | −0.267 [−0.329, −0.196] loses | −0.301 [−0.363, −0.234] loses | −0.319 [−0.386, −0.249] loses | −0.358 [−0.432, −0.286] loses |
| validation 2023 (9,762) | frozen C vs frozen A | MAE | −0.038 [−0.059, −0.015] loses | −0.035 [−0.053, −0.017] loses | −0.034 [−0.052, −0.015] loses | −0.032 [−0.050, −0.014] loses |
| validation 2023 (9,762) | frozen C vs frozen A | probabilistic score | −0.036 [−0.054, −0.018] loses | −0.034 [−0.049, −0.018] loses | −0.032 [−0.047, −0.016] loses | −0.030 [−0.045, −0.014] loses |
| validation 2023 (9,762) | frozen A vs weather → fitted curve | MAE | +0.188 [+0.157, +0.213] beats | +0.184 [+0.160, +0.206] beats | +0.182 [+0.158, +0.204] beats | +0.177 [+0.155, +0.198] beats |
| validation 2023 (9,762) | frozen A vs weather → fitted curve | probabilistic score | +0.383 [+0.365, +0.399] beats | +0.380 [+0.366, +0.394] beats | +0.378 [+0.363, +0.392] beats | +0.374 [+0.359, +0.388] beats |
| primary test (253) | frozen B vs frozen A | MAE | −0.202 [−0.342, −0.066] loses | −0.206 [−0.292, −0.122] loses | −0.190 [−0.256, −0.126] loses | −0.050 [−0.082, −0.019] loses |
| primary test (253) | frozen B vs frozen A | probabilistic score | −0.218 [−0.358, −0.074] loses | −0.225 [−0.307, −0.141] loses | −0.207 [−0.269, −0.141] loses | −0.069 [−0.100, −0.040] loses |
| primary test (253) | frozen C vs frozen A | MAE | −0.163 [−0.226, −0.112] loses | −0.118 [−0.153, −0.088] loses | −0.096 [−0.125, −0.070] loses | −0.044 [−0.060, −0.027] loses |
| primary test (253) | frozen C vs frozen A | probabilistic score | −0.166 [−0.227, −0.114] loses | −0.129 [−0.165, −0.095] loses | −0.112 [−0.142, −0.085] loses | −0.075 [−0.092, −0.058] loses |
| primary test (253) | frozen A vs weather → fitted curve | MAE | +0.178 [+0.122, +0.235] beats | +0.134 [+0.095, +0.176] beats | +0.117 [+0.087, +0.149] beats | +0.027 [+0.012, +0.042] beats |
| primary test (253) | frozen A vs weather → fitted curve | probabilistic score | +0.376 [+0.339, +0.415] beats | +0.345 [+0.318, +0.373] beats | +0.329 [+0.308, +0.348] beats | +0.240 [+0.227, +0.252] beats |
| Hill of Towie 2025 (194) | frozen B vs frozen A | MAE | −0.189 [−0.272, −0.114] loses | −0.211 [−0.270, −0.161] loses | −0.179 [−0.224, −0.136] loses | −0.069 [−0.096, −0.042] loses |
| Hill of Towie 2025 (194) | frozen B vs frozen A | probabilistic score | −0.212 [−0.297, −0.130] loses | −0.244 [−0.298, −0.195] loses | −0.211 [−0.250, −0.173] loses | −0.103 [−0.134, −0.071] loses |
| Hill of Towie 2025 (194) | frozen C vs frozen A | MAE | −0.208 [−0.279, −0.141] loses | −0.225 [−0.269, −0.185] loses | −0.201 [−0.234, −0.172] loses | −0.108 [−0.127, −0.090] loses |
| Hill of Towie 2025 (194) | frozen C vs frozen A | probabilistic score | −0.222 [−0.289, −0.156] loses | −0.245 [−0.289, −0.208] loses | −0.225 [−0.254, −0.196] loses | −0.142 [−0.159, −0.125] loses |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | MAE | +0.143 [+0.101, +0.192] beats | +0.144 [+0.112, +0.180] beats | +0.131 [+0.101, +0.161] beats | +0.055 [+0.038, +0.074] beats |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.384] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.321, +0.362] beats | +0.265 [+0.252, +0.281] beats |
| dense 2024 (7,633) | frozen B vs frozen A | MAE | −0.202 [−0.247, −0.158] loses | −0.191 [−0.228, −0.155] loses | −0.161 [−0.197, −0.129] loses | −0.053 [−0.075, −0.030] loses |
| dense 2024 (7,633) | frozen B vs frozen A | probabilistic score | −0.223 [−0.266, −0.184] loses | −0.210 [−0.244, −0.177] loses | −0.178 [−0.209, −0.150] loses | −0.071 [−0.090, −0.053] loses |
| dense 2024 (7,633) | frozen C vs frozen A | MAE | −0.095 [−0.119, −0.072] loses | −0.081 [−0.099, −0.064] loses | −0.068 [−0.082, −0.053] loses | −0.033 [−0.042, −0.022] loses |
| dense 2024 (7,633) | frozen C vs frozen A | probabilistic score | −0.103 [−0.126, −0.081] loses | −0.093 [−0.110, −0.076] loses | −0.085 [−0.100, −0.070] loses | −0.063 [−0.072, −0.052] loses |
| dense 2024 (7,633) | frozen A vs weather → fitted curve | MAE | +0.141 [+0.116, +0.164] beats | +0.121 [+0.100, +0.140] beats | +0.101 [+0.083, +0.119] beats | +0.030 [+0.017, +0.042] beats |
| dense 2024 (7,633) | frozen A vs weather → fitted curve | probabilistic score | +0.353 [+0.338, +0.369] beats | +0.336 [+0.323, +0.350] beats | +0.318 [+0.305, +0.330] beats | +0.242 [+0.233, +0.251] beats |
| dense Hill of Towie 2025 (5,804) | frozen B vs frozen A | MAE | −0.247 [−0.308, −0.188] loses | −0.230 [−0.280, −0.184] loses | −0.197 [−0.239, −0.157] loses | −0.077 [−0.109, −0.042] loses |
| dense Hill of Towie 2025 (5,804) | frozen B vs frozen A | probabilistic score | −0.271 [−0.332, −0.210] loses | −0.254 [−0.300, −0.213] loses | −0.223 [−0.260, −0.190] loses | −0.104 [−0.140, −0.068] loses |
| dense Hill of Towie 2025 (5,804) | frozen C vs frozen A | MAE | −0.176 [−0.221, −0.143] loses | −0.151 [−0.185, −0.123] loses | −0.135 [−0.162, −0.111] loses | −0.078 [−0.091, −0.065] loses |
| dense Hill of Towie 2025 (5,804) | frozen C vs frozen A | probabilistic score | −0.184 [−0.230, −0.148] loses | −0.162 [−0.195, −0.134] loses | −0.151 [−0.177, −0.127] loses | −0.105 [−0.119, −0.091] loses |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | MAE | +0.171 [+0.145, +0.197] beats | +0.144 [+0.120, +0.169] beats | +0.124 [+0.101, +0.146] beats | +0.050 [+0.039, +0.061] beats |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | probabilistic score | +0.373 [+0.355, +0.391] beats | +0.352 [+0.336, +0.370] beats | +0.337 [+0.321, +0.352] beats | +0.262 [+0.252, +0.272] beats |

### H: the shortcut (correlation of each turbine's day-ahead correction with its own validation correction and with that of the owner of its start hour; spread of the corrections, points)

Owners of the Hill of Towie test start hours in the study's training index: 0 UTC: T01; 3 UTC: T04; 7 UTC: T07; 10 UTC: T10; 14 UTC: T13; 17 UTC: T16; 21 UTC: T19.

| Model | Primary test: own | Primary test: owner of start hour | Hill of Towie 2025: own | Hill of Towie 2025: owner of start hour | Spread, dense 2024, Hill of Towie | Spread, dense 2024, Kelmarsh | Spread, dense 2024, Penmanshiel | Spread, dense Hill of Towie 2025 |
|---|---|---|---|---|---|---|---|---|
| frozen A | 0.93 | 0.21 | 0.95 | 0.21 | 14.55 | 6.82 | 2.98 | 17.08 |
| frozen B | 0.31 | 0.02 | 0.48 | 0.24 | 8.84 | 3.66 | 2.75 | 8.92 |
| frozen C | 0.22 | 0.89 | 0.11 | 0.91 | 6.47 | 1.30 | 0.97 | 1.96 |
| fixed A seed0 | 0.93 | 0.21 | 0.94 | 0.21 | 14.56 | 6.83 | 3.02 | 17.11 |
| fixed A_nt seed0 | 0.19 | 0.13 | 0.60 | 0.27 | 6.66 | 2.43 | 0.87 | 5.30 |
| fixed B seed0 | 0.26 | -0.01 | 0.47 | 0.15 | 8.65 | 3.67 | 2.71 | 8.77 |
| fixed C seed0 | 0.19 | 0.88 | 0.10 | 0.91 | 6.74 | 1.14 | 1.11 | 1.88 |
| random A seed0 | 0.93 | 0.21 | 0.94 | 0.23 | 14.44 | 6.68 | 3.12 | 16.80 |
| random A_nt seed0 | 0.21 | 0.12 | 0.61 | 0.26 | 6.53 | 2.41 | 0.81 | 5.25 |
| random B seed0 | 0.23 | -0.03 | 0.48 | 0.14 | 8.63 | 3.61 | 2.56 | 8.95 |
| random C seed0 | 0.81 | -0.11 | 0.74 | 0.08 | 11.95 | 5.68 | 2.56 | 12.74 |
| random C_t seed0 | 0.85 | 0.20 | 0.83 | 0.25 | 14.86 | 6.83 | 3.12 | 18.82 |
| fixed A seed1 | 0.93 | 0.22 | 0.95 | 0.22 | 14.56 | 6.71 | 3.15 | 16.94 |
| fixed A_nt seed1 | 0.19 | 0.13 | 0.59 | 0.26 | 6.45 | 2.35 | 0.82 | 5.19 |
| fixed B seed1 | 0.32 | 0.07 | 0.52 | 0.22 | 8.66 | 3.66 | 2.80 | 9.11 |
| fixed C seed1 | 0.23 | 0.87 | 0.14 | 0.91 | 4.84 | 0.30 | 1.23 | 2.07 |
| random A seed1 | 0.93 | 0.20 | 0.94 | 0.22 | 14.44 | 6.69 | 3.11 | 16.74 |
| random A_nt seed1 | 0.22 | 0.12 | 0.63 | 0.25 | 6.69 | 2.37 | 0.83 | 5.43 |
| random B seed1 | 0.32 | 0.06 | 0.47 | 0.23 | 8.63 | 3.69 | 2.66 | 9.04 |
| random C seed1 | 0.81 | -0.09 | 0.80 | 0.06 | 11.02 | 5.29 | 2.60 | 12.76 |
| random C_t seed1 | 0.86 | 0.12 | 0.85 | 0.26 | 15.55 | 6.75 | 2.90 | 18.56 |
| fixed A seed2 | 0.93 | 0.21 | 0.94 | 0.22 | 14.45 | 6.72 | 3.09 | 16.90 |
| fixed A_nt seed2 | 0.21 | 0.13 | 0.59 | 0.25 | 6.65 | 2.47 | 0.85 | 5.29 |
| fixed B seed2 | 0.24 | -0.04 | 0.49 | 0.24 | 8.87 | 3.43 | 2.79 | 8.89 |
| fixed C seed2 | 0.24 | 0.89 | 0.17 | 0.92 | 6.28 | 1.06 | 1.02 | 1.90 |
| random A seed2 | 0.92 | 0.21 | 0.94 | 0.22 | 14.46 | 6.71 | 3.10 | 16.96 |
| random A_nt seed2 | 0.19 | 0.12 | 0.62 | 0.25 | 6.61 | 2.37 | 0.80 | 5.37 |
| random B seed2 | 0.19 | -0.11 | 0.50 | 0.22 | 8.73 | 3.42 | 2.81 | 8.95 |
| random C seed2 | 0.86 | 0.03 | 0.70 | 0.13 | 11.02 | 5.33 | 2.58 | 12.27 |
| random C_t seed2 | 0.88 | 0.12 | 0.82 | 0.17 | 14.89 | 6.52 | 2.95 | 18.57 |

### H: errors, validation 2023 (9,762) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 8.75 / 6.65 | 8.78 / 6.67 | 8.80 / 6.69 | 8.87 / 6.75 |
| frozen B | 11.02 / 8.42 | 11.36 / 8.68 | 11.57 / 8.83 | 12.01 / 9.16 |
| frozen C | 9.08 / 6.89 | 9.09 / 6.90 | 9.10 / 6.91 | 9.15 / 6.95 |
| weather → fitted curve | 10.77 / 10.77 | 10.76 / 10.76 | 10.76 / 10.76 | 10.78 / 10.78 |
| A seed 0, random hours | 8.76 / 6.66 | 8.78 / 6.68 | 8.80 / 6.70 | 8.86 / 6.75 |
| A seed 1, random hours | 8.73 / 6.65 | 8.76 / 6.67 | 8.78 / 6.69 | 8.84 / 6.74 |
| A seed 2, random hours | 8.75 / 6.65 | 8.77 / 6.67 | 8.79 / 6.69 | 8.85 / 6.74 |
| A without turbine seed 0, random hours | 9.47 / 7.17 | 9.60 / 7.26 | 9.66 / 7.30 | 9.82 / 7.41 |
| A without turbine seed 1, random hours | 9.44 / 7.17 | 9.59 / 7.26 | 9.65 / 7.30 | 9.81 / 7.41 |
| A without turbine seed 2, random hours | 9.45 / 7.16 | 9.58 / 7.25 | 9.65 / 7.30 | 9.81 / 7.40 |
| B seed 0, random hours | 11.00 / 8.42 | 11.34 / 8.66 | 11.54 / 8.81 | 11.98 / 9.14 |
| B seed 1, random hours | 11.02 / 8.43 | 11.36 / 8.67 | 11.55 / 8.81 | 11.97 / 9.13 |
| B seed 2, random hours | 10.99 / 8.41 | 11.34 / 8.67 | 11.56 / 8.82 | 12.01 / 9.16 |
| C seed 0, random hours | 9.22 / 6.94 | 9.26 / 6.98 | 9.31 / 7.02 | 9.37 / 7.08 |
| C seed 1, random hours | 9.17 / 6.92 | 9.21 / 6.95 | 9.25 / 6.98 | 9.32 / 7.05 |
| C seed 2, random hours | 9.27 / 6.97 | 9.29 / 7.00 | 9.33 / 7.03 | 9.40 / 7.10 |
| C with turbine seed 0, random hours | 8.88 / 6.73 | 8.89 / 6.75 | 8.93 / 6.78 | 8.99 / 6.84 |
| C with turbine seed 1, random hours | 8.93 / 6.77 | 8.95 / 6.79 | 8.98 / 6.81 | 9.05 / 6.88 |
| C with turbine seed 2, random hours | 8.83 / 6.70 | 8.84 / 6.71 | 8.86 / 6.73 | 8.92 / 6.78 |
| A seed 0, fixed hours | 8.72 / 6.64 | 8.75 / 6.67 | 8.78 / 6.69 | 8.85 / 6.74 |
| A seed 1, fixed hours | 8.73 / 6.66 | 8.76 / 6.68 | 8.78 / 6.70 | 8.84 / 6.76 |
| A seed 2, fixed hours | 8.73 / 6.65 | 8.76 / 6.67 | 8.78 / 6.69 | 8.84 / 6.75 |
| A without turbine seed 0, fixed hours | 9.47 / 7.17 | 9.60 / 7.26 | 9.67 / 7.30 | 9.83 / 7.41 |
| A without turbine seed 1, fixed hours | 9.49 / 7.17 | 9.61 / 7.26 | 9.67 / 7.31 | 9.82 / 7.41 |
| A without turbine seed 2, fixed hours | 9.48 / 7.17 | 9.61 / 7.26 | 9.67 / 7.30 | 9.82 / 7.41 |
| B seed 0, fixed hours | 11.00 / 8.41 | 11.35 / 8.67 | 11.55 / 8.81 | 11.99 / 9.14 |
| B seed 1, fixed hours | 11.00 / 8.41 | 11.34 / 8.66 | 11.54 / 8.81 | 11.98 / 9.14 |
| B seed 2, fixed hours | 10.99 / 8.42 | 11.35 / 8.68 | 11.56 / 8.83 | 12.00 / 9.16 |
| C seed 0, fixed hours | 9.08 / 6.89 | 9.10 / 6.90 | 9.11 / 6.91 | 9.17 / 6.96 |
| C seed 1, fixed hours | 9.07 / 6.88 | 9.08 / 6.89 | 9.11 / 6.92 | 9.17 / 6.98 |
| C seed 2, fixed hours | 9.03 / 6.86 | 9.03 / 6.86 | 9.03 / 6.86 | 9.08 / 6.91 |

### H: errors, primary test (253) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 8.94 / 6.78 | 9.80 / 7.41 | 10.66 / 8.10 | 15.04 / 11.75 |
| frozen B | 10.74 / 8.26 | 11.81 / 9.07 | 12.68 / 9.78 | 15.79 / 12.56 |
| frozen C | 10.40 / 7.91 | 10.96 / 8.37 | 11.69 / 9.01 | 15.70 / 12.63 |
| weather → fitted curve | 10.87 / 10.87 | 11.31 / 11.31 | 12.07 / 12.07 | 15.45 / 15.45 |
| A seed 0, random hours | 8.96 / 6.79 | 9.83 / 7.42 | 10.68 / 8.11 | 15.05 / 11.75 |
| A seed 1, random hours | 8.92 / 6.78 | 9.79 / 7.42 | 10.66 / 8.11 | 15.03 / 11.75 |
| A seed 2, random hours | 8.94 / 6.79 | 9.80 / 7.42 | 10.66 / 8.11 | 15.05 / 11.76 |
| A without turbine seed 0, random hours | 9.30 / 7.09 | 10.06 / 7.63 | 10.94 / 8.36 | 15.02 / 11.78 |
| A without turbine seed 1, random hours | 9.28 / 7.07 | 10.03 / 7.62 | 10.91 / 8.35 | 15.00 / 11.77 |
| A without turbine seed 2, random hours | 9.31 / 7.08 | 10.03 / 7.62 | 10.91 / 8.35 | 15.00 / 11.77 |
| B seed 0, random hours | 10.84 / 8.32 | 11.89 / 9.14 | 12.73 / 9.82 | 15.76 / 12.53 |
| B seed 1, random hours | 10.75 / 8.27 | 11.71 / 9.04 | 12.56 / 9.71 | 15.73 / 12.50 |
| B seed 2, random hours | 10.92 / 8.40 | 11.94 / 9.19 | 12.78 / 9.84 | 15.75 / 12.52 |
| C seed 0, random hours | 9.91 / 7.44 | 10.45 / 7.89 | 11.25 / 8.60 | 15.38 / 12.29 |
| C seed 1, random hours | 9.94 / 7.52 | 10.49 / 7.97 | 11.24 / 8.63 | 15.40 / 12.33 |
| C seed 2, random hours | 10.03 / 7.57 | 10.59 / 8.03 | 11.34 / 8.68 | 15.53 / 12.42 |
| C with turbine seed 0, random hours | 9.20 / 6.97 | 10.11 / 7.70 | 10.87 / 8.36 | 15.12 / 12.15 |
| C with turbine seed 1, random hours | 9.34 / 7.09 | 10.20 / 7.78 | 11.00 / 8.48 | 15.27 / 12.31 |
| C with turbine seed 2, random hours | 9.35 / 7.09 | 10.23 / 7.80 | 11.00 / 8.47 | 15.14 / 12.18 |
| A seed 0, fixed hours | 8.90 / 6.78 | 9.78 / 7.41 | 10.64 / 8.10 | 15.03 / 11.75 |
| A seed 1, fixed hours | 8.92 / 6.78 | 9.78 / 7.42 | 10.64 / 8.11 | 15.03 / 11.76 |
| A seed 2, fixed hours | 8.92 / 6.78 | 9.81 / 7.42 | 10.65 / 8.10 | 15.04 / 11.75 |
| A without turbine seed 0, fixed hours | 9.30 / 7.08 | 10.05 / 7.62 | 10.92 / 8.35 | 15.02 / 11.78 |
| A without turbine seed 1, fixed hours | 9.30 / 7.07 | 10.06 / 7.62 | 10.94 / 8.35 | 15.04 / 11.78 |
| A without turbine seed 2, fixed hours | 9.30 / 7.07 | 10.06 / 7.62 | 10.94 / 8.34 | 15.03 / 11.77 |
| B seed 0, fixed hours | 10.94 / 8.38 | 11.92 / 9.18 | 12.79 / 9.89 | 15.82 / 12.59 |
| B seed 1, fixed hours | 10.81 / 8.34 | 11.81 / 9.10 | 12.67 / 9.78 | 15.75 / 12.53 |
| B seed 2, fixed hours | 11.00 / 8.45 | 12.00 / 9.23 | 12.83 / 9.87 | 15.81 / 12.58 |
| C seed 0, fixed hours | 10.40 / 7.91 | 10.97 / 8.38 | 11.69 / 9.02 | 15.70 / 12.64 |
| C seed 1, fixed hours | 10.55 / 8.04 | 11.06 / 8.47 | 11.83 / 9.15 | 15.92 / 12.83 |
| C seed 2, fixed hours | 10.40 / 7.90 | 10.93 / 8.37 | 11.64 / 9.00 | 15.73 / 12.66 |

### H: errors, Hill of Towie 2025 (194) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.89 / 8.28 | 11.46 / 8.68 | 12.05 / 9.14 | 16.14 / 12.55 |
| frozen B | 12.95 / 10.03 | 13.88 / 10.80 | 14.21 / 11.07 | 17.26 / 13.84 |
| frozen C | 13.15 / 10.11 | 14.04 / 10.81 | 14.48 / 11.20 | 17.89 / 14.33 |
| weather → fitted curve | 12.72 / 12.72 | 13.39 / 13.39 | 13.87 / 13.87 | 17.08 / 17.08 |
| A seed 0, random hours | 10.94 / 8.28 | 11.49 / 8.69 | 12.07 / 9.14 | 16.15 / 12.56 |
| A seed 1, random hours | 10.93 / 8.28 | 11.49 / 8.69 | 12.06 / 9.14 | 16.15 / 12.55 |
| A seed 2, random hours | 10.91 / 8.28 | 11.48 / 8.69 | 12.07 / 9.15 | 16.16 / 12.56 |
| A without turbine seed 0, random hours | 11.52 / 8.67 | 12.33 / 9.27 | 12.95 / 9.73 | 16.71 / 12.85 |
| A without turbine seed 1, random hours | 11.51 / 8.67 | 12.32 / 9.27 | 12.96 / 9.73 | 16.73 / 12.86 |
| A without turbine seed 2, random hours | 11.52 / 8.67 | 12.32 / 9.27 | 12.97 / 9.73 | 16.73 / 12.86 |
| B seed 0, random hours | 12.86 / 9.97 | 13.86 / 10.80 | 14.17 / 11.05 | 17.26 / 13.84 |
| B seed 1, random hours | 12.86 / 10.00 | 13.76 / 10.72 | 14.13 / 10.99 | 17.24 / 13.82 |
| B seed 2, random hours | 12.81 / 9.95 | 13.80 / 10.75 | 14.16 / 11.03 | 17.27 / 13.86 |
| C seed 0, random hours | 12.25 / 9.35 | 12.95 / 9.89 | 13.45 / 10.29 | 17.10 / 13.53 |
| C seed 1, random hours | 12.38 / 9.41 | 12.86 / 9.79 | 13.37 / 10.21 | 16.93 / 13.40 |
| C seed 2, random hours | 12.34 / 9.46 | 12.96 / 9.94 | 13.56 / 10.42 | 17.18 / 13.59 |
| C with turbine seed 0, random hours | 11.41 / 8.75 | 12.06 / 9.23 | 12.52 / 9.64 | 16.45 / 13.16 |
| C with turbine seed 1, random hours | 11.49 / 8.83 | 12.09 / 9.28 | 12.59 / 9.71 | 16.54 / 13.24 |
| C with turbine seed 2, random hours | 11.41 / 8.75 | 12.11 / 9.28 | 12.54 / 9.63 | 16.47 / 13.12 |
| A seed 0, fixed hours | 10.88 / 8.27 | 11.46 / 8.68 | 12.04 / 9.14 | 16.14 / 12.55 |
| A seed 1, fixed hours | 10.88 / 8.27 | 11.45 / 8.68 | 12.04 / 9.14 | 16.15 / 12.55 |
| A seed 2, fixed hours | 10.89 / 8.27 | 11.46 / 8.68 | 12.05 / 9.14 | 16.15 / 12.56 |
| A without turbine seed 0, fixed hours | 11.55 / 8.68 | 12.34 / 9.27 | 12.96 / 9.73 | 16.71 / 12.85 |
| A without turbine seed 1, fixed hours | 11.54 / 8.68 | 12.34 / 9.27 | 12.95 / 9.72 | 16.69 / 12.85 |
| A without turbine seed 2, fixed hours | 11.54 / 8.68 | 12.34 / 9.27 | 12.96 / 9.73 | 16.71 / 12.86 |
| B seed 0, fixed hours | 12.87 / 9.99 | 13.90 / 10.83 | 14.20 / 11.08 | 17.32 / 13.88 |
| B seed 1, fixed hours | 12.86 / 9.99 | 13.79 / 10.73 | 14.16 / 11.01 | 17.25 / 13.84 |
| B seed 2, fixed hours | 12.95 / 10.07 | 13.83 / 10.78 | 14.20 / 11.08 | 17.28 / 13.87 |
| C seed 0, fixed hours | 13.16 / 10.13 | 14.02 / 10.81 | 14.49 / 11.20 | 17.91 / 14.34 |
| C seed 1, fixed hours | 13.23 / 10.19 | 14.10 / 10.89 | 14.47 / 11.21 | 17.88 / 14.35 |
| C seed 2, fixed hours | 13.09 / 10.05 | 13.97 / 10.75 | 14.41 / 11.13 | 17.87 / 14.31 |

### H: errors, dense 2024 (7,633) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 9.42 / 7.09 | 10.01 / 7.55 | 10.85 / 8.24 | 15.31 / 11.97 |
| frozen B | 11.32 / 8.67 | 11.92 / 9.14 | 12.60 / 9.70 | 16.12 / 12.82 |
| frozen C | 10.31 / 7.82 | 10.82 / 8.26 | 11.59 / 8.94 | 15.81 / 12.71 |
| weather → fitted curve | 10.96 / 10.96 | 11.38 / 11.38 | 12.07 / 12.07 | 15.78 / 15.78 |
| A seed 0, random hours | 9.43 / 7.10 | 10.02 / 7.57 | 10.86 / 8.25 | 15.32 / 11.97 |
| A seed 1, random hours | 9.41 / 7.10 | 10.00 / 7.56 | 10.84 / 8.25 | 15.32 / 11.97 |
| A seed 2, random hours | 9.41 / 7.10 | 10.00 / 7.56 | 10.85 / 8.25 | 15.32 / 11.98 |
| A without turbine seed 0, random hours | 9.71 / 7.36 | 10.32 / 7.83 | 11.14 / 8.48 | 15.40 / 12.04 |
| A without turbine seed 1, random hours | 9.67 / 7.35 | 10.29 / 7.82 | 11.12 / 8.48 | 15.38 / 12.04 |
| A without turbine seed 2, random hours | 9.70 / 7.34 | 10.31 / 7.82 | 11.14 / 8.48 | 15.39 / 12.04 |
| B seed 0, random hours | 11.28 / 8.64 | 11.88 / 9.12 | 12.57 / 9.69 | 16.09 / 12.80 |
| B seed 1, random hours | 11.28 / 8.64 | 11.87 / 9.11 | 12.56 / 9.67 | 16.09 / 12.79 |
| B seed 2, random hours | 11.30 / 8.65 | 11.89 / 9.12 | 12.58 / 9.69 | 16.09 / 12.79 |
| C seed 0, random hours | 10.02 / 7.54 | 10.53 / 7.99 | 11.33 / 8.70 | 15.65 / 12.52 |
| C seed 1, random hours | 9.99 / 7.55 | 10.57 / 8.04 | 11.38 / 8.75 | 15.70 / 12.57 |
| C seed 2, random hours | 10.17 / 7.66 | 10.69 / 8.12 | 11.50 / 8.83 | 15.82 / 12.66 |
| C with turbine seed 0, random hours | 9.62 / 7.28 | 10.16 / 7.75 | 10.98 / 8.47 | 15.32 / 12.33 |
| C with turbine seed 1, random hours | 9.64 / 7.30 | 10.25 / 7.82 | 11.09 / 8.56 | 15.46 / 12.46 |
| C with turbine seed 2, random hours | 9.58 / 7.25 | 10.20 / 7.78 | 11.02 / 8.50 | 15.33 / 12.33 |
| A seed 0, fixed hours | 9.39 / 7.08 | 9.99 / 7.55 | 10.84 / 8.24 | 15.30 / 11.96 |
| A seed 1, fixed hours | 9.39 / 7.10 | 9.99 / 7.57 | 10.83 / 8.25 | 15.31 / 11.97 |
| A seed 2, fixed hours | 9.40 / 7.09 | 9.99 / 7.56 | 10.84 / 8.24 | 15.31 / 11.97 |
| A without turbine seed 0, fixed hours | 9.71 / 7.35 | 10.32 / 7.82 | 11.14 / 8.48 | 15.40 / 12.04 |
| A without turbine seed 1, fixed hours | 9.72 / 7.35 | 10.33 / 7.83 | 11.15 / 8.48 | 15.41 / 12.04 |
| A without turbine seed 2, fixed hours | 9.72 / 7.35 | 10.33 / 7.82 | 11.15 / 8.48 | 15.40 / 12.04 |
| B seed 0, fixed hours | 11.34 / 8.69 | 11.91 / 9.14 | 12.60 / 9.70 | 16.14 / 12.83 |
| B seed 1, fixed hours | 11.33 / 8.68 | 11.90 / 9.14 | 12.58 / 9.69 | 16.10 / 12.80 |
| B seed 2, fixed hours | 11.36 / 8.70 | 11.93 / 9.15 | 12.61 / 9.71 | 16.12 / 12.82 |
| C seed 0, fixed hours | 10.31 / 7.82 | 10.82 / 8.26 | 11.59 / 8.94 | 15.80 / 12.70 |
| C seed 1, fixed hours | 10.33 / 7.83 | 10.89 / 8.31 | 11.68 / 9.01 | 15.95 / 12.85 |
| C seed 2, fixed hours | 10.19 / 7.72 | 10.74 / 8.20 | 11.52 / 8.89 | 15.79 / 12.70 |

### H: errors, dense Hill of Towie 2025 (5,804) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.20 / 7.71 | 11.00 / 8.32 | 11.79 / 8.93 | 15.83 / 12.30 |
| frozen B | 12.71 / 9.80 | 13.53 / 10.43 | 14.11 / 10.92 | 17.04 / 13.58 |
| frozen C | 11.99 / 9.13 | 12.66 / 9.67 | 13.38 / 10.27 | 17.06 / 13.59 |
| weather → fitted curve | 12.30 / 12.30 | 12.85 / 12.85 | 13.46 / 13.46 | 16.67 / 16.67 |
| A seed 0, random hours | 10.22 / 7.72 | 11.01 / 8.33 | 11.80 / 8.93 | 15.84 / 12.30 |
| A seed 1, random hours | 10.21 / 7.72 | 11.01 / 8.32 | 11.80 / 8.93 | 15.84 / 12.30 |
| A seed 2, random hours | 10.21 / 7.72 | 11.01 / 8.32 | 11.80 / 8.93 | 15.84 / 12.31 |
| A without turbine seed 0, random hours | 10.88 / 8.18 | 11.75 / 8.82 | 12.53 / 9.40 | 16.34 / 12.57 |
| A without turbine seed 1, random hours | 10.84 / 8.18 | 11.73 / 8.82 | 12.51 / 9.40 | 16.34 / 12.57 |
| A without turbine seed 2, random hours | 10.87 / 8.18 | 11.74 / 8.82 | 12.52 / 9.40 | 16.35 / 12.58 |
| B seed 0, random hours | 12.66 / 9.77 | 13.49 / 10.41 | 14.08 / 10.90 | 17.02 / 13.57 |
| B seed 1, random hours | 12.70 / 9.78 | 13.53 / 10.43 | 14.12 / 10.92 | 17.06 / 13.59 |
| B seed 2, random hours | 12.66 / 9.76 | 13.49 / 10.41 | 14.08 / 10.90 | 17.03 / 13.58 |
| C seed 0, random hours | 11.56 / 8.77 | 12.27 / 9.32 | 13.02 / 9.93 | 16.66 / 13.15 |
| C seed 1, random hours | 11.71 / 8.87 | 12.36 / 9.39 | 13.04 / 9.94 | 16.48 / 13.03 |
| C seed 2, random hours | 11.82 / 8.98 | 12.44 / 9.47 | 13.13 / 10.03 | 16.68 / 13.17 |
| C with turbine seed 0, random hours | 10.77 / 8.22 | 11.50 / 8.79 | 12.25 / 9.41 | 16.09 / 12.84 |
| C with turbine seed 1, random hours | 10.87 / 8.27 | 11.58 / 8.85 | 12.37 / 9.50 | 16.22 / 12.96 |
| C with turbine seed 2, random hours | 10.99 / 8.36 | 11.67 / 8.90 | 12.40 / 9.50 | 16.19 / 12.88 |
| A seed 0, fixed hours | 10.18 / 7.71 | 10.99 / 8.32 | 11.78 / 8.92 | 15.83 / 12.30 |
| A seed 1, fixed hours | 10.20 / 7.72 | 11.00 / 8.32 | 11.79 / 8.93 | 15.84 / 12.30 |
| A seed 2, fixed hours | 10.20 / 7.72 | 11.00 / 8.33 | 11.79 / 8.93 | 15.84 / 12.31 |
| A without turbine seed 0, fixed hours | 10.87 / 8.18 | 11.75 / 8.83 | 12.52 / 9.41 | 16.34 / 12.58 |
| A without turbine seed 1, fixed hours | 10.88 / 8.19 | 11.76 / 8.83 | 12.52 / 9.40 | 16.35 / 12.58 |
| A without turbine seed 2, fixed hours | 10.87 / 8.19 | 11.76 / 8.83 | 12.53 / 9.41 | 16.34 / 12.58 |
| B seed 0, fixed hours | 12.74 / 9.81 | 13.55 / 10.44 | 14.13 / 10.92 | 17.05 / 13.58 |
| B seed 1, fixed hours | 12.71 / 9.80 | 13.52 / 10.43 | 14.10 / 10.91 | 17.06 / 13.59 |
| B seed 2, fixed hours | 12.72 / 9.81 | 13.53 / 10.44 | 14.12 / 10.92 | 17.04 / 13.58 |
| C seed 0, fixed hours | 12.01 / 9.15 | 12.70 / 9.69 | 13.41 / 10.29 | 17.06 / 13.59 |
| C seed 1, fixed hours | 11.98 / 9.16 | 12.68 / 9.72 | 13.37 / 10.31 | 17.03 / 13.61 |
| C seed 2, fixed hours | 11.99 / 9.12 | 12.63 / 9.64 | 13.35 / 10.24 | 16.98 / 13.50 |

### F: errors, Hill of Towie 2025 (194) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.89 / 8.28 | 11.46 / 8.68 | 12.05 / 9.14 | 16.14 / 12.55 |
| frozen B | 12.95 / 10.03 | 13.88 / 10.80 | 14.21 / 11.07 | 17.26 / 13.84 |
| frozen C | 13.15 / 10.11 | 14.04 / 10.81 | 14.48 / 11.20 | 17.89 / 14.33 |
| weather → fitted curve | 12.72 / 12.72 | 13.39 / 13.39 | 13.87 / 13.87 | 17.08 / 17.08 |
| A seed 0, random hours | 10.94 / 8.28 | 11.49 / 8.69 | 12.07 / 9.14 | 16.15 / 12.56 |
| C seed 0, random hours | 12.25 / 9.35 | 12.95 / 9.89 | 13.45 / 10.29 | 17.10 / 13.53 |
| B seed 0, random hours | 12.86 / 9.97 | 13.86 / 10.80 | 14.17 / 11.05 | 17.26 / 13.84 |
| A issued | 12.15 / 9.02 | 12.40 / 9.21 | 12.93 / 9.58 | 15.92 / 11.74 |
| A mixed | 10.88 / 8.20 | 11.42 / 8.59 | 11.99 / 9.03 | 16.03 / 12.28 |
| C issued | 13.36 / 10.23 | 14.07 / 10.75 | 14.50 / 11.02 | 17.24 / 13.21 |
| C mixed | 12.06 / 9.22 | 12.80 / 9.76 | 13.39 / 10.24 | 16.88 / 13.26 |
| B issued | 18.82 / 14.13 | 20.02 / 14.95 | 20.38 / 15.21 | 21.31 / 15.92 |
| B mixed | 13.21 / 10.10 | 14.00 / 10.76 | 14.31 / 11.01 | 17.15 / 13.51 |

### F: by lead day, Hill of Towie 2025 (194) (MAE / mean error / 5–95% band width / share of hours at or below the 95% quantile)

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen A | 10.89 / −1.25 / 45.5 / 92% | 12.03 / −1.15 / 46.3 / 90% | 13.23 / −1.75 / 45.9 / 87% | 16.31 / −1.76 / 45.7 / 82% | 17.74 / +0.40 / 42.6 / 77% | 20.04 / +2.04 / 40.5 / 72% | 22.77 / −0.09 / 43.3 / 71% |
| frozen B | 12.95 / −0.16 / 33.4 / 89% | 14.80 / +2.47 / 35.7 / 84% | 14.88 / +2.37 / 36.2 / 83% | 17.70 / +1.98 / 36.2 / 79% | 18.10 / +3.83 / 34.5 / 77% | 20.42 / +5.44 / 32.7 / 73% | 21.98 / +5.22 / 33.8 / 70% |
| frozen C | 13.15 / −1.68 / 35.9 / 91% | 14.92 / −1.89 / 36.9 / 87% | 15.37 / −2.21 / 36.4 / 86% | 18.14 / −2.07 / 35.7 / 83% | 18.36 / +0.31 / 33.9 / 80% | 20.91 / +1.62 / 33.7 / 74% | 24.38 / −0.79 / 34.6 / 72% |
| weather → fitted curve | 12.72 / −1.37 / 0.0 / 60% | 14.06 / −1.38 / 0.0 / 58% | 14.83 / −1.86 / 0.0 / 58% | 17.17 / −1.85 / 0.0 / 56% | 18.18 / +0.18 / 0.0 / 55% | 20.03 / +1.66 / 0.0 / 53% | 22.56 / +0.19 / 0.0 / 55% |
| A seed 0, random hours | 10.94 / −1.28 / 45.5 / 93% | 12.05 / −1.09 / 46.4 / 90% | 13.22 / −1.78 / 46.0 / 87% | 16.29 / −1.81 / 45.8 / 82% | 17.77 / +0.36 / 42.7 / 77% | 20.03 / +1.99 / 40.5 / 72% | 22.77 / −0.15 / 43.3 / 70% |
| C seed 0, random hours | 12.25 / −1.38 / 38.9 / 93% | 13.65 / −1.19 / 39.1 / 90% | 14.44 / −2.10 / 38.3 / 89% | 17.07 / −2.21 / 38.8 / 85% | 18.16 / −0.01 / 36.7 / 81% | 19.97 / +1.58 / 36.1 / 76% | 24.15 / −1.10 / 37.5 / 74% |
| B seed 0, random hours | 12.86 / −0.16 / 33.2 / 89% | 14.85 / +2.54 / 35.5 / 84% | 14.79 / +2.32 / 36.4 / 84% | 17.71 / +1.93 / 36.7 / 79% | 18.12 / +3.79 / 34.8 / 77% | 20.50 / +5.50 / 32.9 / 72% | 22.00 / +5.10 / 34.1 / 70% |
| A issued | 12.15 / +1.60 / 44.5 / 90% | 12.65 / +2.19 / 46.9 / 88% | 14.00 / +2.08 / 50.0 / 90% | 16.50 / +2.48 / 53.4 / 90% | 17.34 / +4.89 / 55.4 / 88% | 19.08 / +4.64 / 55.7 / 86% | 19.72 / +3.92 / 59.6 / 87% |
| A mixed | 10.88 / −1.00 / 46.2 / 93% | 11.96 / −0.80 / 47.1 / 91% | 13.14 / −1.42 / 47.2 / 89% | 16.22 / −1.49 / 47.5 / 85% | 17.62 / +0.72 / 45.1 / 82% | 19.89 / +2.28 / 43.8 / 78% | 22.53 / +0.18 / 47.3 / 78% |
| C issued | 13.36 / +3.12 / 41.8 / 90% | 14.78 / +4.36 / 43.3 / 88% | 15.35 / +4.51 / 46.1 / 89% | 17.19 / +5.66 / 48.5 / 88% | 18.53 / +8.31 / 48.1 / 85% | 20.26 / +8.00 / 48.4 / 84% | 21.18 / +7.92 / 49.9 / 83% |
| C mixed | 12.06 / −1.22 / 39.1 / 94% | 13.54 / −0.91 / 40.1 / 91% | 14.56 / −1.26 / 39.7 / 89% | 16.70 / −1.56 / 40.5 / 87% | 18.03 / +0.74 / 38.9 / 83% | 19.94 / +2.32 / 38.8 / 78% | 23.32 / +0.70 / 40.1 / 76% |
| B issued | 18.82 / +0.43 / 54.0 / 90% | 21.22 / +3.99 / 65.1 / 91% | 21.11 / +4.13 / 66.3 / 91% | 21.32 / +4.47 / 66.3 / 90% | 21.70 / +4.13 / 66.4 / 89% | 22.07 / +4.05 / 66.3 / 88% | 22.92 / +5.15 / 66.6 / 88% |
| B mixed | 13.21 / −0.14 / 36.8 / 90% | 14.79 / +2.35 / 40.7 / 87% | 14.94 / +2.41 / 42.2 / 87% | 17.66 / +2.53 / 41.9 / 83% | 18.12 / +3.89 / 40.7 / 80% | 19.94 / +5.34 / 39.3 / 78% | 21.42 / +5.48 / 40.1 / 75% |

### F: errors, dense Hill of Towie 2025 (5,804) (MAE / probabilistic score by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen A | 10.20 / 7.71 | 11.00 / 8.32 | 11.79 / 8.93 | 15.83 / 12.30 |
| frozen B | 12.71 / 9.80 | 13.53 / 10.43 | 14.11 / 10.92 | 17.04 / 13.58 |
| frozen C | 11.99 / 9.13 | 12.66 / 9.67 | 13.38 / 10.27 | 17.06 / 13.59 |
| weather → fitted curve | 12.30 / 12.30 | 12.85 / 12.85 | 13.46 / 13.46 | 16.67 / 16.67 |
| A seed 0, random hours | 10.22 / 7.72 | 11.01 / 8.33 | 11.80 / 8.93 | 15.84 / 12.30 |
| C seed 0, random hours | 11.56 / 8.77 | 12.27 / 9.32 | 13.02 / 9.93 | 16.66 / 13.15 |
| B seed 0, random hours | 12.66 / 9.77 | 13.49 / 10.41 | 14.08 / 10.90 | 17.02 / 13.57 |
| A issued | 11.06 / 8.30 | 11.73 / 8.77 | 12.43 / 9.25 | 15.53 / 11.47 |
| A mixed | 10.15 / 7.67 | 10.94 / 8.24 | 11.71 / 8.82 | 15.70 / 11.97 |
| C issued | 12.73 / 9.67 | 13.36 / 10.16 | 14.03 / 10.66 | 17.06 / 13.05 |
| C mixed | 11.76 / 8.86 | 12.38 / 9.33 | 13.10 / 9.87 | 16.47 / 12.65 |
| B issued | 18.76 / 14.00 | 20.33 / 15.02 | 20.70 / 15.33 | 21.23 / 15.71 |
| B mixed | 12.89 / 9.86 | 13.72 / 10.47 | 14.27 / 10.90 | 16.97 / 13.24 |

### F: by lead day, dense Hill of Towie 2025 (5,804) (MAE / mean error / 5–95% band width / share of hours at or below the 95% quantile)

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen A | 10.20 / −1.41 / 45.3 / 93% | 11.81 / −1.13 / 45.2 / 89% | 13.37 / −1.38 / 45.5 / 86% | 15.18 / −1.26 / 44.6 / 82% | 17.90 / −0.62 / 44.2 / 78% | 20.05 / +0.72 / 41.6 / 73% | 22.30 / +0.70 / 41.5 / 70% |
| frozen B | 12.71 / −0.41 / 34.1 / 88% | 14.34 / +2.01 / 36.3 / 85% | 15.27 / +2.81 / 36.5 / 82% | 16.41 / +3.33 / 36.0 / 80% | 18.48 / +3.15 / 36.5 / 77% | 20.30 / +4.24 / 34.3 / 73% | 21.80 / +5.10 / 33.5 / 70% |
| frozen C | 11.99 / −1.70 / 36.7 / 93% | 13.33 / −1.58 / 36.5 / 90% | 14.82 / −1.86 / 36.7 / 87% | 16.26 / −1.65 / 36.0 / 84% | 19.01 / −1.12 / 35.9 / 80% | 20.80 / +0.14 / 34.2 / 76% | 23.20 / −0.31 / 34.2 / 73% |
| weather → fitted curve | 12.30 / −1.63 / 0.0 / 60% | 13.40 / −1.25 / 0.0 / 59% | 14.67 / −1.42 / 0.0 / 58% | 15.95 / −1.15 / 0.0 / 56% | 18.40 / −0.91 / 0.0 / 56% | 20.03 / +0.45 / 0.0 / 54% | 21.91 / +0.47 / 0.0 / 53% |
| A seed 0, random hours | 10.22 / −1.44 / 45.4 / 93% | 11.81 / −1.17 / 45.2 / 90% | 13.37 / −1.41 / 45.5 / 86% | 15.19 / −1.27 / 44.7 / 82% | 17.89 / −0.63 / 44.2 / 78% | 20.08 / +0.69 / 41.6 / 73% | 22.29 / +0.69 / 41.5 / 70% |
| C seed 0, random hours | 11.56 / −1.33 / 38.5 / 94% | 12.98 / −0.91 / 38.2 / 91% | 14.53 / −1.15 / 38.4 / 88% | 15.78 / −0.72 / 37.9 / 85% | 18.52 / −0.52 / 37.4 / 81% | 20.35 / +0.70 / 35.9 / 77% | 22.90 / +0.33 / 35.9 / 73% |
| B seed 0, random hours | 12.66 / −0.18 / 34.0 / 88% | 14.31 / +2.28 / 36.1 / 85% | 15.28 / +3.03 / 36.2 / 82% | 16.43 / +3.46 / 35.7 / 79% | 18.45 / +3.23 / 36.2 / 77% | 20.24 / +4.36 / 34.2 / 73% | 21.76 / +5.17 / 33.4 / 70% |
| A issued | 11.06 / +1.51 / 44.2 / 91% | 12.39 / +1.99 / 46.0 / 89% | 13.83 / +2.31 / 49.3 / 89% | 15.57 / +2.89 / 52.5 / 89% | 17.33 / +4.48 / 56.3 / 88% | 18.62 / +4.63 / 56.6 / 87% | 19.92 / +3.78 / 59.9 / 88% |
| A mixed | 10.15 / −1.12 / 45.9 / 94% | 11.73 / −0.82 / 45.9 / 91% | 13.26 / −1.04 / 46.7 / 88% | 15.09 / −0.91 / 46.8 / 86% | 17.71 / −0.27 / 47.5 / 83% | 19.87 / +1.06 / 46.9 / 81% | 22.06 / +1.05 / 50.2 / 82% |
| C issued | 12.73 / +3.15 / 42.2 / 91% | 13.99 / +3.93 / 43.4 / 89% | 15.36 / +4.95 / 45.7 / 88% | 16.67 / +6.15 / 47.9 / 87% | 18.46 / +7.55 / 49.7 / 86% | 20.54 / +7.58 / 50.2 / 84% | 21.65 / +6.74 / 50.8 / 83% |
| C mixed | 11.76 / −0.18 / 43.3 / 95% | 13.00 / +0.32 / 43.9 / 93% | 14.53 / +0.30 / 45.2 / 92% | 15.57 / +0.50 / 45.1 / 90% | 18.31 / +1.77 / 45.8 / 86% | 20.17 / +2.83 / 45.4 / 83% | 21.93 / +3.39 / 45.2 / 80% |
| B issued | 18.76 / +0.27 / 53.8 / 90% | 21.90 / +2.27 / 66.6 / 91% | 21.44 / +4.19 / 67.0 / 90% | 21.25 / +4.48 / 67.4 / 90% | 21.75 / +4.15 / 68.2 / 90% | 21.65 / +3.73 / 68.1 / 90% | 21.90 / +3.39 / 68.3 / 90% |
| B mixed | 12.89 / −0.20 / 37.4 / 90% | 14.55 / +2.37 / 40.9 / 87% | 15.38 / +3.21 / 41.5 / 85% | 16.52 / +3.69 / 41.4 / 83% | 18.35 / +3.42 / 42.3 / 81% | 19.83 / +4.34 / 40.5 / 78% | 21.27 / +5.03 / 40.0 / 76% |

### F: against the fitted curve

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| Hill of Towie 2025 (194) | A issued vs weather → fitted curve | MAE | +0.044 [−0.059, +0.125] tie | +0.074 [+0.018, +0.123] beats | +0.068 [+0.006, +0.117] beats | +0.068 [+0.022, +0.105] beats |
| Hill of Towie 2025 (194) | A issued vs weather → fitted curve | probabilistic score | +0.291 [+0.222, +0.347] beats | +0.312 [+0.277, +0.346] beats | +0.309 [+0.270, +0.343] beats | +0.313 [+0.279, +0.339] beats |
| Hill of Towie 2025 (194) | A mixed vs weather → fitted curve | MAE | +0.144 [+0.102, +0.193] beats | +0.147 [+0.115, +0.183] beats | +0.135 [+0.105, +0.166] beats | +0.061 [+0.044, +0.080] beats |
| Hill of Towie 2025 (194) | A mixed vs weather → fitted curve | probabilistic score | +0.355 [+0.324, +0.389] beats | +0.358 [+0.336, +0.382] beats | +0.349 [+0.329, +0.369] beats | +0.281 [+0.267, +0.296] beats |
| Hill of Towie 2025 (194) | C issued vs weather → fitted curve | MAE | −0.051 [−0.127, +0.016] tie | −0.051 [−0.100, −0.001] loses | −0.045 [−0.090, +0.006] tie | −0.009 [−0.051, +0.029] tie |
| Hill of Towie 2025 (194) | C issued vs weather → fitted curve | probabilistic score | +0.196 [+0.133, +0.251] beats | +0.197 [+0.155, +0.238] beats | +0.206 [+0.167, +0.247] beats | +0.226 [+0.190, +0.260] beats |
| Hill of Towie 2025 (194) | C mixed vs weather → fitted curve | MAE | +0.051 [−0.002, +0.109] tie | +0.044 [+0.007, +0.086] beats | +0.035 [−0.007, +0.075] tie | +0.012 [−0.012, +0.038] tie |
| Hill of Towie 2025 (194) | C mixed vs weather → fitted curve | probabilistic score | +0.275 [+0.233, +0.323] beats | +0.271 [+0.240, +0.305] beats | +0.262 [+0.229, +0.295] beats | +0.223 [+0.203, +0.246] beats |
| Hill of Towie 2025 (194) | B issued vs weather → fitted curve | MAE | −0.480 [−0.646, −0.334] loses | −0.495 [−0.617, −0.369] loses | −0.470 [−0.589, −0.352] loses | −0.248 [−0.320, −0.179] loses |
| Hill of Towie 2025 (194) | B issued vs weather → fitted curve | probabilistic score | −0.111 [−0.229, −0.006] loses | −0.116 [−0.208, −0.026] loses | −0.096 [−0.184, −0.010] loses | +0.068 [+0.014, +0.119] beats |
| Hill of Towie 2025 (194) | B mixed vs weather → fitted curve | MAE | −0.039 [−0.111, +0.032] tie | −0.046 [−0.089, −0.000] loses | −0.032 [−0.064, +0.004] tie | −0.004 [−0.035, +0.030] tie |
| Hill of Towie 2025 (194) | B mixed vs weather → fitted curve | probabilistic score | +0.206 [+0.147, +0.265] beats | +0.196 [+0.162, +0.236] beats | +0.206 [+0.181, +0.239] beats | +0.209 [+0.180, +0.240] beats |
| Hill of Towie 2025 (194) | A seed 0, random hours vs weather → fitted curve | MAE | +0.140 [+0.097, +0.189] beats | +0.142 [+0.109, +0.178] beats | +0.130 [+0.100, +0.160] beats | +0.054 [+0.037, +0.073] beats |
| Hill of Towie 2025 (194) | A seed 0, random hours vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.383] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.320, +0.362] beats | +0.265 [+0.252, +0.280] beats |
| Hill of Towie 2025 (194) | C seed 0, random hours vs weather → fitted curve | MAE | +0.037 [−0.018, +0.095] tie | +0.033 [−0.002, +0.074] tie | +0.031 [−0.003, +0.069] tie | −0.001 [−0.026, +0.025] tie |
| Hill of Towie 2025 (194) | C seed 0, random hours vs weather → fitted curve | probabilistic score | +0.265 [+0.220, +0.313] beats | +0.262 [+0.231, +0.297] beats | +0.258 [+0.231, +0.288] beats | +0.208 [+0.187, +0.230] beats |
| Hill of Towie 2025 (194) | B seed 0, random hours vs weather → fitted curve | MAE | −0.012 [−0.075, +0.050] tie | −0.035 [−0.071, +0.005] tie | −0.021 [−0.048, +0.011] tie | −0.011 [−0.041, +0.021] tie |
| Hill of Towie 2025 (194) | B seed 0, random hours vs weather → fitted curve | probabilistic score | +0.216 [+0.162, +0.273] beats | +0.194 [+0.162, +0.231] beats | +0.203 [+0.181, +0.233] beats | +0.189 [+0.161, +0.220] beats |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | MAE | +0.143 [+0.101, +0.192] beats | +0.144 [+0.112, +0.180] beats | +0.131 [+0.101, +0.161] beats | +0.055 [+0.038, +0.074] beats |
| Hill of Towie 2025 (194) | frozen A vs weather → fitted curve | probabilistic score | +0.349 [+0.318, +0.384] beats | +0.351 [+0.328, +0.377] beats | +0.341 [+0.321, +0.362] beats | +0.265 [+0.252, +0.281] beats |
| dense Hill of Towie 2025 (5,804) | A issued vs weather → fitted curve | MAE | +0.100 [+0.044, +0.140] beats | +0.087 [+0.041, +0.120] beats | +0.076 [+0.031, +0.110] beats | +0.068 [+0.025, +0.104] beats |
| dense Hill of Towie 2025 (5,804) | A issued vs weather → fitted curve | probabilistic score | +0.325 [+0.288, +0.354] beats | +0.317 [+0.287, +0.341] beats | +0.312 [+0.282, +0.335] beats | +0.312 [+0.281, +0.338] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs weather → fitted curve | MAE | +0.175 [+0.150, +0.199] beats | +0.149 [+0.126, +0.172] beats | +0.129 [+0.108, +0.151] beats | +0.058 [+0.048, +0.068] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs weather → fitted curve | probabilistic score | +0.376 [+0.359, +0.395] beats | +0.359 [+0.344, +0.375] beats | +0.345 [+0.331, +0.358] beats | +0.282 [+0.272, +0.291] beats |
| dense Hill of Towie 2025 (5,804) | C issued vs weather → fitted curve | MAE | −0.035 [−0.084, +0.006] tie | −0.040 [−0.078, −0.004] loses | −0.043 [−0.083, −0.005] loses | −0.023 [−0.067, +0.019] tie |
| dense Hill of Towie 2025 (5,804) | C issued vs weather → fitted curve | probabilistic score | +0.214 [+0.176, +0.247] beats | +0.209 [+0.177, +0.238] beats | +0.208 [+0.173, +0.240] beats | +0.217 [+0.178, +0.254] beats |
| dense Hill of Towie 2025 (5,804) | C mixed vs weather → fitted curve | MAE | +0.044 [+0.001, +0.085] beats | +0.037 [−0.002, +0.075] tie | +0.027 [−0.014, +0.064] tie | +0.012 [−0.028, +0.045] tie |
| dense Hill of Towie 2025 (5,804) | C mixed vs weather → fitted curve | probabilistic score | +0.279 [+0.246, +0.310] beats | +0.274 [+0.243, +0.304] beats | +0.266 [+0.234, +0.296] beats | +0.241 [+0.206, +0.267] beats |
| dense Hill of Towie 2025 (5,804) | B issued vs weather → fitted curve | MAE | −0.526 [−0.639, −0.410] loses | −0.582 [−0.692, −0.475] loses | −0.538 [−0.639, −0.436] loses | −0.274 [−0.353, −0.201] loses |
| dense Hill of Towie 2025 (5,804) | B issued vs weather → fitted curve | probabilistic score | −0.139 [−0.221, −0.057] loses | −0.169 [−0.243, −0.094] loses | −0.139 [−0.209, −0.069] loses | +0.057 [+0.004, +0.107] beats |
| dense Hill of Towie 2025 (5,804) | B mixed vs weather → fitted curve | MAE | −0.048 [−0.100, +0.007] tie | −0.068 [−0.106, −0.030] loses | −0.061 [−0.092, −0.028] loses | −0.018 [−0.046, +0.014] tie |
| dense Hill of Towie 2025 (5,804) | B mixed vs weather → fitted curve | probabilistic score | +0.198 [+0.152, +0.243] beats | +0.185 [+0.154, +0.215] beats | +0.190 [+0.164, +0.217] beats | +0.206 [+0.180, +0.232] beats |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs weather → fitted curve | MAE | +0.169 [+0.143, +0.195] beats | +0.143 [+0.119, +0.167] beats | +0.123 [+0.100, +0.145] beats | +0.050 [+0.039, +0.060] beats |
| dense Hill of Towie 2025 (5,804) | A seed 0, random hours vs weather → fitted curve | probabilistic score | +0.372 [+0.354, +0.391] beats | +0.352 [+0.336, +0.370] beats | +0.336 [+0.321, +0.352] beats | +0.262 [+0.252, +0.271] beats |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs weather → fitted curve | MAE | +0.060 [+0.026, +0.096] beats | +0.045 [+0.013, +0.079] beats | +0.032 [+0.003, +0.064] beats | +0.000 [−0.021, +0.023] tie |
| dense Hill of Towie 2025 (5,804) | C seed 0, random hours vs weather → fitted curve | probabilistic score | +0.287 [+0.259, +0.316] beats | +0.275 [+0.250, +0.302] beats | +0.262 [+0.241, +0.287] beats | +0.211 [+0.195, +0.229] beats |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs weather → fitted curve | MAE | −0.030 [−0.077, +0.023] tie | −0.050 [−0.083, −0.014] loses | −0.047 [−0.075, −0.017] loses | −0.021 [−0.048, +0.009] tie |
| dense Hill of Towie 2025 (5,804) | B seed 0, random hours vs weather → fitted curve | probabilistic score | +0.206 [+0.164, +0.249] beats | +0.190 [+0.162, +0.219] beats | +0.190 [+0.166, +0.215] beats | +0.186 [+0.163, +0.211] beats |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | MAE | +0.171 [+0.145, +0.197] beats | +0.144 [+0.120, +0.169] beats | +0.124 [+0.101, +0.146] beats | +0.050 [+0.039, +0.061] beats |
| dense Hill of Towie 2025 (5,804) | frozen A vs weather → fitted curve | probabilistic score | +0.373 [+0.355, +0.391] beats | +0.352 [+0.336, +0.370] beats | +0.337 [+0.321, +0.352] beats | +0.262 [+0.252, +0.272] beats |

### F: against the random-hour model of the same design (seed 0)

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| Hill of Towie 2025 (194) | A issued vs A seed 0, random hours | MAE | −0.111 [−0.242, −0.025] loses | −0.079 [−0.148, −0.029] loses | −0.072 [−0.137, −0.020] loses | +0.014 [−0.032, +0.052] tie |
| Hill of Towie 2025 (194) | A issued vs A seed 0, random hours | probabilistic score | −0.090 [−0.201, −0.015] loses | −0.060 [−0.122, −0.012] loses | −0.048 [−0.105, +0.000] tie | +0.065 [+0.023, +0.100] beats |
| Hill of Towie 2025 (194) | A mixed vs A seed 0, random hours | MAE | +0.005 [−0.002, +0.012] tie | +0.006 [+0.002, +0.011] beats | +0.006 [+0.002, +0.011] beats | +0.007 [+0.004, +0.011] beats |
| Hill of Towie 2025 (194) | A mixed vs A seed 0, random hours | probabilistic score | +0.009 [+0.002, +0.016] beats | +0.011 [+0.005, +0.017] beats | +0.012 [+0.007, +0.018] beats | +0.022 [+0.016, +0.028] beats |
| Hill of Towie 2025 (194) | C issued vs C seed 0, random hours | MAE | −0.091 [−0.168, −0.032] loses | −0.087 [−0.139, −0.044] loses | −0.078 [−0.134, −0.029] loses | −0.008 [−0.054, +0.034] tie |
| Hill of Towie 2025 (194) | C issued vs C seed 0, random hours | probabilistic score | −0.093 [−0.172, −0.033] loses | −0.088 [−0.147, −0.039] loses | −0.071 [−0.129, −0.022] loses | +0.023 [−0.026, +0.066] tie |
| Hill of Towie 2025 (194) | C mixed vs C seed 0, random hours | MAE | +0.015 [−0.017, +0.044] tie | +0.011 [−0.012, +0.034] tie | +0.004 [−0.019, +0.026] tie | +0.013 [−0.007, +0.033] tie |
| Hill of Towie 2025 (194) | C mixed vs C seed 0, random hours | probabilistic score | +0.014 [−0.015, +0.042] tie | +0.013 [−0.011, +0.036] tie | +0.006 [−0.020, +0.029] tie | +0.019 [−0.001, +0.040] tie |
| Hill of Towie 2025 (194) | B issued vs B seed 0, random hours | MAE | −0.463 [−0.580, −0.357] loses | −0.445 [−0.540, −0.351] loses | −0.439 [−0.538, −0.349] loses | −0.235 [−0.318, −0.162] loses |
| Hill of Towie 2025 (194) | B issued vs B seed 0, random hours | probabilistic score | −0.417 [−0.536, −0.318] loses | −0.385 [−0.478, −0.301] loses | −0.376 [−0.471, −0.289] loses | −0.150 [−0.228, −0.079] loses |
| Hill of Towie 2025 (194) | B mixed vs B seed 0, random hours | MAE | −0.027 [−0.048, −0.003] loses | −0.010 [−0.028, +0.008] tie | −0.010 [−0.025, +0.003] tie | +0.006 [−0.005, +0.019] tie |
| Hill of Towie 2025 (194) | B mixed vs B seed 0, random hours | probabilistic score | −0.013 [−0.035, +0.013] tie | +0.003 [−0.013, +0.022] tie | +0.004 [−0.011, +0.017] tie | +0.024 [+0.013, +0.038] beats |
| dense Hill of Towie 2025 (5,804) | A issued vs A seed 0, random hours | MAE | −0.082 [−0.155, −0.032] loses | −0.065 [−0.123, −0.020] loses | −0.053 [−0.108, −0.010] loses | +0.019 [−0.028, +0.061] tie |
| dense Hill of Towie 2025 (5,804) | A issued vs A seed 0, random hours | probabilistic score | −0.075 [−0.135, −0.026] loses | −0.053 [−0.104, −0.009] loses | −0.036 [−0.084, +0.006] tie | +0.068 [+0.022, +0.106] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs A seed 0, random hours | MAE | +0.007 [+0.003, +0.011] beats | +0.007 [+0.003, +0.011] beats | +0.007 [+0.004, +0.011] beats | +0.009 [+0.006, +0.012] beats |
| dense Hill of Towie 2025 (5,804) | A mixed vs A seed 0, random hours | probabilistic score | +0.007 [+0.002, +0.014] beats | +0.010 [+0.004, +0.016] beats | +0.013 [+0.007, +0.019] beats | +0.027 [+0.021, +0.033] beats |
| dense Hill of Towie 2025 (5,804) | C issued vs C seed 0, random hours | MAE | −0.101 [−0.161, −0.051] loses | −0.089 [−0.139, −0.044] loses | −0.077 [−0.130, −0.031] loses | −0.024 [−0.073, +0.020] tie |
| dense Hill of Towie 2025 (5,804) | C issued vs C seed 0, random hours | probabilistic score | −0.102 [−0.163, −0.048] loses | −0.091 [−0.146, −0.042] loses | −0.073 [−0.130, −0.024] loses | +0.008 [−0.044, +0.054] tie |
| dense Hill of Towie 2025 (5,804) | C mixed vs C seed 0, random hours | MAE | −0.017 [−0.054, +0.015] tie | −0.009 [−0.044, +0.019] tie | −0.006 [−0.043, +0.022] tie | +0.012 [−0.028, +0.042] tie |
| dense Hill of Towie 2025 (5,804) | C mixed vs C seed 0, random hours | probabilistic score | −0.011 [−0.046, +0.020] tie | −0.001 [−0.036, +0.027] tie | +0.006 [−0.033, +0.034] tie | +0.038 [−0.003, +0.069] tie |
| dense Hill of Towie 2025 (5,804) | B issued vs B seed 0, random hours | MAE | −0.482 [−0.599, −0.366] loses | −0.507 [−0.607, −0.410] loses | −0.470 [−0.564, −0.378] loses | −0.248 [−0.324, −0.178] loses |
| dense Hill of Towie 2025 (5,804) | B issued vs B seed 0, random hours | probabilistic score | −0.434 [−0.550, −0.325] loses | −0.444 [−0.538, −0.350] loses | −0.406 [−0.490, −0.318] loses | −0.158 [−0.226, −0.098] loses |
| dense Hill of Towie 2025 (5,804) | B mixed vs B seed 0, random hours | MAE | −0.018 [−0.033, −0.002] loses | −0.017 [−0.029, −0.005] loses | −0.013 [−0.023, −0.004] loses | +0.003 [−0.005, +0.011] tie |
| dense Hill of Towie 2025 (5,804) | B mixed vs B seed 0, random hours | probabilistic score | −0.010 [−0.024, +0.006] tie | −0.006 [−0.017, +0.004] tie | +0.000 [−0.008, +0.009] tie | +0.024 [+0.015, +0.035] beats |

### T: published WindFM, validation 2023 (9,762) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| published WindFM | 17.98 / 26.10 | 19.99 / 28.75 | 20.69 / 29.70 | 21.71 / 30.85 |
| published WindFM, median of 50, T 1 | 17.93 / 26.04 | 19.98 / 28.74 | 20.68 / 29.68 | 21.73 / 30.88 |
| published WindFM, mean of 50, T 1 | 18.24 / 24.66 | 20.08 / 26.86 | 20.73 / 27.63 | 21.81 / 28.65 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.64 / 26.04 | 19.80 / 29.44 | 20.79 / 31.10 | 21.99 / 32.89 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 17.58 / 25.17 | 19.46 / 27.97 | 20.17 / 29.12 | 21.11 / 30.29 |

### T: published WindFM, validation 2023 (9,762), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| published WindFM | 17.98 | 22.01 | 22.10 | 22.11 | 22.29 | 22.58 | 22.93 |
| published WindFM, median of 50, T 1 | 17.93 | 22.03 | 22.09 | 22.18 | 22.37 | 22.55 | 22.98 |
| published WindFM, mean of 50, T 1 | 18.24 | 21.92 | 22.02 | 22.20 | 22.44 | 22.70 | 23.14 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.64 | 21.96 | 22.78 | 23.17 | 22.99 | 22.80 | 22.58 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 17.58 | 21.34 | 21.60 | 21.62 | 21.63 | 21.88 | 22.11 |

### T: published WindFM, primary test (253) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| published WindFM | 18.14 / 26.26 | 21.16 / 30.18 | 22.00 / 31.37 | 22.43 / 31.52 |
| published WindFM, median of 50, T 1 | 18.28 / 26.91 | 21.72 / 31.04 | 22.60 / 32.22 | 22.74 / 31.92 |
| published WindFM, mean of 50, T 1 | 18.67 / 25.63 | 21.74 / 29.01 | 22.52 / 29.96 | 22.97 / 29.91 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.77 / 26.84 | 21.46 / 31.95 | 22.61 / 33.63 | 22.60 / 33.40 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.05 / 26.30 | 21.20 / 30.52 | 22.08 / 31.78 | 22.11 / 31.36 |

### T: published WindFM, primary test (253), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| published WindFM | 18.14 | 24.18 | 23.69 | 22.16 | 23.16 | 21.90 | 23.75 |
| published WindFM, median of 50, T 1 | 18.28 | 25.15 | 24.38 | 22.45 | 22.88 | 22.19 | 23.82 |
| published WindFM, mean of 50, T 1 | 18.67 | 24.80 | 24.07 | 22.56 | 22.75 | 22.89 | 25.06 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 17.77 | 25.15 | 24.90 | 23.66 | 22.75 | 21.21 | 22.79 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.05 | 24.35 | 23.83 | 22.19 | 22.54 | 21.14 | 22.69 |

### T: published WindFM, Hill of Towie 2025 (194) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| published WindFM | 19.33 / 27.23 | 20.84 / 29.00 | 21.70 / 30.34 | 22.64 / 31.62 |
| published WindFM, median of 50, T 1 | 18.99 / 27.79 | 21.47 / 30.95 | 22.27 / 32.02 | 22.76 / 32.35 |
| published WindFM, mean of 50, T 1 | 19.15 / 25.98 | 21.23 / 28.41 | 22.09 / 29.45 | 23.08 / 30.18 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 18.49 / 27.39 | 21.14 / 31.25 | 21.97 / 32.78 | 22.50 / 33.77 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.51 / 26.54 | 20.72 / 29.56 | 21.55 / 30.86 | 22.06 / 31.44 |

### T: published WindFM, Hill of Towie 2025 (194), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| published WindFM | 19.33 | 22.35 | 23.42 | 23.24 | 23.28 | 23.71 | 23.16 |
| published WindFM, median of 50, T 1 | 18.99 | 23.95 | 23.85 | 23.24 | 23.29 | 22.91 | 23.09 |
| published WindFM, mean of 50, T 1 | 19.15 | 23.31 | 23.81 | 23.27 | 23.61 | 24.23 | 24.14 |
| published WindFM, mean of 20, T 0.6, top-p 0.9 | 18.49 | 23.78 | 23.63 | 23.55 | 23.24 | 22.59 | 22.19 |
| published WindFM, mean of 20, T 0.9, top-p 0.9 | 18.51 | 22.94 | 23.20 | 22.69 | 22.52 | 22.35 | 22.19 |

### T: published WindFM, MAE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | MAE | −0.017 [−0.032, −0.003] loses | −0.005 [−0.021, +0.010] tie | −0.002 [−0.020, +0.014] tie | −0.003 [−0.027, +0.018] tie |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, mean of 50, T 1 | MAE | +0.033 [+0.007, +0.059] beats | +0.014 [−0.016, +0.045] tie | −0.003 [−0.038, +0.033] tie | −0.008 [−0.053, +0.036] tie |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, median of 50, T 1 | MAE | +0.016 [−0.005, +0.038] tie | +0.009 [−0.016, +0.035] tie | −0.005 [−0.032, +0.024] tie | −0.012 [−0.044, +0.022] tie |
| validation 2023 (9,762) | published WindFM, median of 50, T 1 vs published WindFM | MAE | +0.003 [−0.001, +0.007] tie | +0.001 [−0.002, +0.003] tie | +0.000 [−0.002, +0.003] tie | −0.001 [−0.003, +0.001] tie |
| primary test (253) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | MAE | −0.021 [−0.062, +0.014] tie | −0.001 [−0.035, +0.030] tie | +0.004 [−0.028, +0.033] tie | −0.010 [−0.042, +0.020] tie |
| primary test (253) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, mean of 50, T 1 | MAE | +0.048 [−0.019, +0.116] tie | +0.013 [−0.043, +0.069] tie | −0.004 [−0.058, +0.050] tie | +0.016 [−0.042, +0.069] tie |
| primary test (253) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, median of 50, T 1 | MAE | +0.028 [−0.029, +0.078] tie | +0.012 [−0.032, +0.053] tie | −0.000 [−0.044, +0.041] tie | +0.006 [−0.030, +0.040] tie |
| primary test (253) | published WindFM, median of 50, T 1 vs published WindFM | MAE | −0.008 [−0.062, +0.039] tie | −0.026 [−0.059, +0.001] tie | −0.027 [−0.052, −0.002] loses | −0.014 [−0.029, +0.003] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | MAE | −0.008 [−0.049, +0.029] tie | +0.011 [−0.023, +0.044] tie | +0.008 [−0.028, +0.041] tie | −0.014 [−0.042, +0.014] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, mean of 50, T 1 | MAE | +0.035 [−0.012, +0.078] tie | +0.005 [−0.044, +0.052] tie | +0.006 [−0.045, +0.057] tie | +0.025 [−0.036, +0.092] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.6, top-p 0.9 vs published WindFM, median of 50, T 1 | MAE | +0.027 [−0.009, +0.058] tie | +0.016 [−0.013, +0.045] tie | +0.013 [−0.020, +0.049] tie | +0.012 [−0.033, +0.064] tie |
| Hill of Towie 2025 (194) | published WindFM, median of 50, T 1 vs published WindFM | MAE | +0.017 [−0.038, +0.076] tie | −0.031 [−0.065, +0.004] tie | −0.026 [−0.055, +0.001] tie | −0.005 [−0.025, +0.015] tie |

### T: published WindFM, RMSE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | RMSE | +0.053 [+0.044, +0.062] beats | +0.065 [+0.055, +0.074] beats | +0.069 [+0.059, +0.078] beats | +0.072 [+0.059, +0.084] beats |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, mean of 50, T 1 | RMSE | −0.021 [−0.034, −0.007] loses | −0.041 [−0.057, −0.025] loses | −0.054 [−0.072, −0.035] loses | −0.057 [−0.080, −0.035] loses |
| validation 2023 (9,762) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, median of 50, T 1 | RMSE | +0.033 [+0.021, +0.046] beats | +0.027 [+0.013, +0.043] beats | +0.019 [+0.004, +0.036] beats | +0.019 [+0.002, +0.039] beats |
| primary test (253) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | RMSE | +0.048 [+0.022, +0.072] beats | +0.065 [+0.044, +0.083] beats | +0.070 [+0.049, +0.088] beats | +0.063 [+0.044, +0.079] beats |
| primary test (253) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, mean of 50, T 1 | RMSE | −0.026 [−0.067, +0.011] tie | −0.052 [−0.089, −0.020] loses | −0.061 [−0.096, −0.027] loses | −0.048 [−0.075, −0.019] loses |
| primary test (253) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, median of 50, T 1 | RMSE | +0.023 [−0.019, +0.056] tie | +0.017 [−0.021, +0.046] tie | +0.014 [−0.023, +0.044] tie | +0.018 [−0.001, +0.036] tie |
| Hill of Towie 2025 (194) | published WindFM, mean of 50, T 1 vs published WindFM, median of 50, T 1 | RMSE | +0.065 [+0.041, +0.086] beats | +0.082 [+0.064, +0.098] beats | +0.080 [+0.062, +0.095] beats | +0.067 [+0.051, +0.081] beats |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, mean of 50, T 1 | RMSE | −0.022 [−0.047, −0.001] loses | −0.040 [−0.063, −0.019] loses | −0.048 [−0.077, −0.019] loses | −0.042 [−0.074, −0.007] loses |
| Hill of Towie 2025 (194) | published WindFM, mean of 20, T 0.9, top-p 0.9 vs published WindFM, median of 50, T 1 | RMSE | +0.045 [+0.021, +0.067] beats | +0.045 [+0.025, +0.066] beats | +0.036 [+0.012, +0.060] beats | +0.028 [+0.006, +0.053] beats |

### T: B, validation 2023 (9,762) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen B | 11.02 / 17.30 | 11.36 / 17.76 | 11.57 / 18.05 | 12.01 / 18.74 |
| B, median of 50, T 1 | 10.99 / 17.27 | 11.35 / 17.74 | 11.56 / 18.04 | 12.01 / 18.73 |
| B, mean of 50, T 1 | 11.07 / 16.80 | 11.39 / 17.21 | 11.57 / 17.47 | 11.94 / 18.06 |
| B, mean of 20, T 0.6, top-p 0.9 | 11.26 / 17.56 | 11.84 / 18.35 | 12.19 / 18.85 | 12.97 / 19.97 |
| B, mean of 20, T 0.9, top-p 0.9 | 11.13 / 17.17 | 11.54 / 17.74 | 11.79 / 18.11 | 12.31 / 18.90 |

### T: B, validation 2023 (9,762), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen B | 11.02 | 11.71 | 11.98 | 12.12 | 12.27 | 12.39 | 12.60 |
| B, median of 50, T 1 | 10.99 | 11.71 | 11.98 | 12.14 | 12.25 | 12.40 | 12.58 |
| B, mean of 50, T 1 | 11.07 | 11.71 | 11.92 | 12.04 | 12.12 | 12.26 | 12.43 |
| B, mean of 20, T 0.6, top-p 0.9 | 11.26 | 12.42 | 12.89 | 13.21 | 13.46 | 13.64 | 13.89 |
| B, mean of 20, T 0.9, top-p 0.9 | 11.13 | 11.95 | 12.30 | 12.46 | 12.63 | 12.76 | 12.97 |

### T: B, primary test (253) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen B | 10.74 / 16.55 | 11.81 / 18.26 | 12.68 / 19.60 | 15.79 / 23.80 |
| B, median of 50, T 1 | 10.83 / 16.64 | 11.88 / 18.34 | 12.72 / 19.61 | 15.81 / 23.81 |
| B, mean of 50, T 1 | 11.00 / 16.40 | 12.02 / 17.93 | 12.83 / 19.13 | 15.77 / 23.18 |
| B, mean of 20, T 0.6, top-p 0.9 | 10.68 / 16.48 | 12.05 / 18.50 | 13.07 / 19.94 | 15.74 / 23.69 |
| B, mean of 20, T 0.9, top-p 0.9 | 10.71 / 16.32 | 11.94 / 18.20 | 12.84 / 19.50 | 15.64 / 23.37 |

### T: B, primary test (253), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen B | 10.74 | 12.89 | 14.42 | 15.88 | 17.41 | 18.67 | 20.52 |
| B, median of 50, T 1 | 10.83 | 12.93 | 14.41 | 15.87 | 17.45 | 18.71 | 20.43 |
| B, mean of 50, T 1 | 11.00 | 13.03 | 14.46 | 15.74 | 17.33 | 18.62 | 20.23 |
| B, mean of 20, T 0.6, top-p 0.9 | 10.68 | 13.42 | 15.12 | 15.84 | 17.15 | 17.65 | 20.35 |
| B, mean of 20, T 0.9, top-p 0.9 | 10.71 | 13.17 | 14.62 | 15.58 | 17.05 | 18.25 | 20.11 |

### T: B, Hill of Towie 2025 (194) (MAE / RMSE by horizon)

| Method | 24 h | 48 h | 72 h | 168 h |
|---|---|---|---|---|
| frozen B | 12.95 / 21.06 | 13.88 / 21.91 | 14.21 / 22.10 | 17.26 / 26.05 |
| B, median of 50, T 1 | 12.86 / 20.98 | 13.85 / 21.91 | 14.18 / 22.13 | 17.28 / 26.10 |
| B, mean of 50, T 1 | 12.78 / 20.33 | 13.71 / 21.17 | 14.10 / 21.43 | 17.17 / 25.39 |
| B, mean of 20, T 0.6, top-p 0.9 | 12.83 / 20.79 | 13.85 / 21.64 | 14.29 / 21.93 | 17.08 / 25.57 |
| B, mean of 20, T 0.9, top-p 0.9 | 12.81 / 20.52 | 13.77 / 21.42 | 14.19 / 21.71 | 17.10 / 25.52 |

### T: B, Hill of Towie 2025 (194), MAE by lead day

| Method | day 1 | day 2 | day 3 | day 4 | day 5 | day 6 | day 7 |
|---|---|---|---|---|---|---|---|
| frozen B | 12.95 | 14.80 | 14.88 | 17.70 | 18.10 | 20.42 | 21.98 |
| B, median of 50, T 1 | 12.86 | 14.85 | 14.84 | 17.77 | 18.14 | 20.48 | 22.00 |
| B, mean of 50, T 1 | 12.78 | 14.65 | 14.87 | 17.56 | 18.04 | 20.32 | 21.94 |
| B, mean of 20, T 0.6, top-p 0.9 | 12.83 | 14.88 | 15.16 | 17.62 | 17.69 | 20.21 | 21.17 |
| B, mean of 20, T 0.9, top-p 0.9 | 12.81 | 14.74 | 15.02 | 17.52 | 17.86 | 20.27 | 21.45 |

### T: B, MAE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | B, mean of 50, T 1 vs B, median of 50, T 1 | MAE | −0.007 [−0.014, −0.000] loses | −0.003 [−0.010, +0.003] tie | −0.000 [−0.008, +0.007] tie | +0.006 [−0.002, +0.014] tie |
| validation 2023 (9,762) | B, mean of 20, T 0.6, top-p 0.9 vs B, mean of 50, T 1 | MAE | −0.017 [−0.028, −0.006] loses | −0.039 [−0.050, −0.027] loses | −0.054 [−0.066, −0.041] loses | −0.086 [−0.103, −0.069] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.6, top-p 0.9 vs B, median of 50, T 1 | MAE | −0.024 [−0.034, −0.015] loses | −0.043 [−0.053, −0.033] loses | −0.054 [−0.065, −0.044] loses | −0.080 [−0.094, −0.065] loses |
| validation 2023 (9,762) | B, median of 50, T 1 vs frozen B | MAE | +0.002 [−0.001, +0.005] tie | +0.001 [−0.001, +0.003] tie | +0.001 [−0.001, +0.002] tie | +0.000 [−0.001, +0.001] tie |
| primary test (253) | B, mean of 50, T 1 vs B, median of 50, T 1 | MAE | −0.016 [−0.036, +0.002] tie | −0.012 [−0.026, +0.001] tie | −0.008 [−0.021, +0.004] tie | +0.002 [−0.005, +0.009] tie |
| primary test (253) | B, mean of 20, T 0.6, top-p 0.9 vs B, mean of 50, T 1 | MAE | +0.030 [−0.001, +0.059] tie | −0.003 [−0.030, +0.022] tie | −0.019 [−0.046, +0.007] tie | +0.002 [−0.018, +0.020] tie |
| primary test (253) | B, mean of 20, T 0.6, top-p 0.9 vs B, median of 50, T 1 | MAE | +0.014 [−0.012, +0.038] tie | −0.014 [−0.045, +0.009] tie | −0.028 [−0.057, −0.002] loses | +0.004 [−0.014, +0.019] tie |
| primary test (253) | B, median of 50, T 1 vs frozen B | MAE | −0.008 [−0.023, +0.005] tie | −0.006 [−0.018, +0.006] tie | −0.003 [−0.012, +0.005] tie | −0.001 [−0.007, +0.004] tie |
| Hill of Towie 2025 (194) | B, mean of 50, T 1 vs B, median of 50, T 1 | MAE | +0.006 [−0.006, +0.015] tie | +0.010 [+0.000, +0.018] beats | +0.006 [−0.003, +0.014] tie | +0.006 [+0.001, +0.012] beats |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.6, top-p 0.9 vs B, mean of 50, T 1 | MAE | −0.004 [−0.023, +0.015] tie | −0.010 [−0.029, +0.006] tie | −0.014 [−0.035, +0.006] tie | +0.005 [−0.013, +0.023] tie |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.6, top-p 0.9 vs B, median of 50, T 1 | MAE | +0.002 [−0.019, +0.023] tie | −0.000 [−0.020, +0.016] tie | −0.008 [−0.028, +0.011] tie | +0.011 [−0.004, +0.027] tie |
| Hill of Towie 2025 (194) | B, median of 50, T 1 vs frozen B | MAE | +0.007 [−0.006, +0.020] tie | +0.002 [−0.006, +0.009] tie | +0.002 [−0.004, +0.008] tie | −0.001 [−0.004, +0.003] tie |

### T: B, RMSE skills between settings

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | B, mean of 50, T 1 vs B, median of 50, T 1 | RMSE | +0.027 [+0.022, +0.033] beats | +0.030 [+0.024, +0.035] beats | +0.032 [+0.026, +0.037] beats | +0.036 [+0.030, +0.041] beats |
| validation 2023 (9,762) | B, mean of 20, T 0.9, top-p 0.9 vs B, mean of 50, T 1 | RMSE | −0.022 [−0.027, −0.017] loses | −0.030 [−0.036, −0.025] loses | −0.036 [−0.043, −0.030] loses | −0.046 [−0.055, −0.038] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.9, top-p 0.9 vs B, median of 50, T 1 | RMSE | +0.006 [+0.000, +0.011] beats | +0.000 [−0.006, +0.006] tie | −0.004 [−0.011, +0.003] tie | −0.009 [−0.017, −0.001] loses |
| primary test (253) | B, mean of 50, T 1 vs B, median of 50, T 1 | RMSE | +0.014 [−0.001, +0.028] tie | +0.022 [+0.012, +0.032] beats | +0.024 [+0.015, +0.033] beats | +0.026 [+0.022, +0.031] beats |
| primary test (253) | B, mean of 20, T 0.9, top-p 0.9 vs B, mean of 50, T 1 | RMSE | +0.005 [−0.018, +0.029] tie | −0.015 [−0.031, −0.000] loses | −0.019 [−0.035, −0.004] loses | −0.008 [−0.016, −0.001] loses |
| primary test (253) | B, mean of 20, T 0.9, top-p 0.9 vs B, median of 50, T 1 | RMSE | +0.019 [−0.003, +0.044] tie | +0.008 [−0.011, +0.023] tie | +0.006 [−0.012, +0.021] tie | +0.018 [+0.011, +0.025] beats |
| Hill of Towie 2025 (194) | B, mean of 50, T 1 vs B, median of 50, T 1 | RMSE | +0.031 [+0.023, +0.039] beats | +0.034 [+0.028, +0.040] beats | +0.032 [+0.026, +0.038] beats | +0.027 [+0.023, +0.031] beats |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.9, top-p 0.9 vs B, mean of 50, T 1 | RMSE | −0.010 [−0.021, −0.000] loses | −0.012 [−0.024, −0.001] loses | −0.013 [−0.026, −0.002] loses | −0.005 [−0.013, +0.003] tie |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.9, top-p 0.9 vs B, median of 50, T 1 | RMSE | +0.022 [+0.009, +0.032] beats | +0.022 [+0.010, +0.033] beats | +0.019 [+0.006, +0.030] beats | +0.022 [+0.014, +0.031] beats |

### T: B in each setting against A

| Windows | Comparison | Metric | 24 h (97.5%) | 48 h | 72 h | 168 h |
|---|---|---|---|---|---|---|
| validation 2023 (9,762) | frozen B vs frozen A | MAE | −0.259 [−0.327, −0.178] loses | −0.294 [−0.361, −0.220] loses | −0.314 [−0.385, −0.237] loses | −0.354 [−0.430, −0.279] loses |
| validation 2023 (9,762) | B, median of 50, T 1 vs frozen A | MAE | −0.256 [−0.324, −0.176] loses | −0.293 [−0.360, −0.218] loses | −0.313 [−0.384, −0.236] loses | −0.353 [−0.430, −0.278] loses |
| validation 2023 (9,762) | B, mean of 50, T 1 vs frozen A | MAE | −0.265 [−0.333, −0.184] loses | −0.297 [−0.363, −0.224] loses | −0.314 [−0.384, −0.239] loses | −0.345 [−0.419, −0.274] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.6, top-p 0.9 vs frozen A | MAE | −0.287 [−0.361, −0.198] loses | −0.348 [−0.424, −0.263] loses | −0.384 [−0.466, −0.298] loses | −0.462 [−0.551, −0.377] loses |
| validation 2023 (9,762) | B, mean of 20, T 0.9, top-p 0.9 vs frozen A | MAE | −0.271 [−0.341, −0.189] loses | −0.314 [−0.384, −0.236] loses | −0.339 [−0.414, −0.259] loses | −0.388 [−0.468, −0.312] loses |
| primary test (253) | frozen B vs frozen A | MAE | −0.202 [−0.342, −0.066] loses | −0.206 [−0.292, −0.122] loses | −0.190 [−0.256, −0.126] loses | −0.050 [−0.082, −0.019] loses |
| primary test (253) | B, median of 50, T 1 vs frozen A | MAE | −0.212 [−0.353, −0.078] loses | −0.212 [−0.299, −0.128] loses | −0.194 [−0.260, −0.131] loses | −0.051 [−0.084, −0.020] loses |
| primary test (253) | B, mean of 50, T 1 vs frozen A | MAE | −0.232 [−0.376, −0.087] loses | −0.226 [−0.317, −0.135] loses | −0.204 [−0.273, −0.137] loses | −0.049 [−0.080, −0.019] loses |
| primary test (253) | B, mean of 20, T 0.6, top-p 0.9 vs frozen A | MAE | −0.195 [−0.342, −0.058] loses | −0.230 [−0.323, −0.138] loses | −0.227 [−0.302, −0.154] loses | −0.047 [−0.088, −0.011] loses |
| primary test (253) | B, mean of 20, T 0.9, top-p 0.9 vs frozen A | MAE | −0.199 [−0.333, −0.069] loses | −0.219 [−0.305, −0.131] loses | −0.204 [−0.277, −0.137] loses | −0.040 [−0.072, −0.010] loses |
| Hill of Towie 2025 (194) | frozen B vs frozen A | MAE | −0.189 [−0.272, −0.114] loses | −0.211 [−0.270, −0.161] loses | −0.179 [−0.224, −0.136] loses | −0.069 [−0.096, −0.042] loses |
| Hill of Towie 2025 (194) | B, median of 50, T 1 vs frozen A | MAE | −0.180 [−0.269, −0.100] loses | −0.208 [−0.265, −0.161] loses | −0.177 [−0.221, −0.132] loses | −0.070 [−0.099, −0.041] loses |
| Hill of Towie 2025 (194) | B, mean of 50, T 1 vs frozen A | MAE | −0.173 [−0.262, −0.093] loses | −0.196 [−0.256, −0.146] loses | −0.170 [−0.217, −0.122] loses | −0.063 [−0.090, −0.034] loses |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.6, top-p 0.9 vs frozen A | MAE | −0.178 [−0.272, −0.092] loses | −0.209 [−0.275, −0.155] loses | −0.186 [−0.240, −0.135] loses | −0.058 [−0.092, −0.024] loses |
| Hill of Towie 2025 (194) | B, mean of 20, T 0.9, top-p 0.9 vs frozen A | MAE | −0.176 [−0.263, −0.097] loses | −0.201 [−0.259, −0.152] loses | −0.177 [−0.225, −0.131] loses | −0.059 [−0.088, −0.028] loses |
