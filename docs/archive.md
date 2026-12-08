# The archive of stored predictions, inputs and models

The study's stored predictions, its window index and hourly tables, the
weather answers it read and its trained models are too large for git and are
git-ignored ([README, Data and storage layout](../README.md#data-and-storage-layout)).
This page describes the archive prepared for them: with it, every score of
the study can be recomputed without training a model, fetching the weather
or downloading the wind-farm files.

**Status: prepared, not yet published.** The archive has no identifier yet;
`ARCHIVE_ID` in [`scripts/build_archive.py`](../scripts/build_archive.py) is
the one place where it will be set. Until then the files exist only on the
machine that ran the study.

## Parts

The archive is split into parts, so that the small `core` part can be
downloaded alone. Which part holds which file is read from the committed
records under [`outputs/study/`](../outputs/study/): each part takes the files
that given records list as read or written (the table at the end of this
page lists every file). A file belongs to the first part that needs it.

| To do this | Download |
|---|---|
| Recompute the scores of the primary and second-year test sets and of the unseen-farm variants, and the tables of [study.md](study.md) built from them | `core` |
| Recompute the scores of the daily test sets | `core`, `dense` |
| Recompute the validation scores and the recalibrated scores | `core`, `validation` (and `dense` for the daily test sets) |
| Recompute the post hoc server scores of [supplementary.md](supplementary.md) | `core`, `dense`, `posthoc` |
| Recompute the scores of its second round | `core`, `dense`, `validation`, `posthoc`, `posthoc2` |
| Predict again with the frozen models, or run the post hoc time-step analysis | `core`, `weather`, `models` |

Not in the archive: the wind-farm files as published (Zenodo; `python
scripts/download_data.py` fetches them and checks their MD5), the benchmark's
hourly tables (rebuilt from those files), the post hoc models (laptop and
server) and the laptop's post hoc predictions.

## Building it

From a clone with `data/` and `models/` in place:

```bash
python scripts/build_archive.py --dry-run           # list every part's files and sizes; packs nothing
python scripts/build_archive.py OUT_DIR             # every part; --parts core,weather for some
python scripts/build_archive.py --manifest          # the tables below, with every file's MD5
```

`--root DIR` reads `data/` and `models/` from another folder. Before a file is
packed, its MD5 is compared with every MD5 that the records give for it, and
the script stops if it matches none. The window index has two: it was rebuilt
once to add the daily test sets, with its other rows unchanged
([protocol](study_protocol.md), decision 3 of 6 December 2026). The metadata
file beside each prediction file (`<split>.json`) has no recorded MD5 and is
packed as found; the tables mark it "not recorded".

Each part is one uncompressed tar file, `wind-power-forecast-benchmark-<part>.tar`,
whose members are the files under their paths from the repository root and
`archive/MD5SUMS-<part>.txt`. The tar files are deterministic (sorted members,
time 0, owner 0, mode 644), so the same files give the same tar file. Beside
them the script writes each part's `MD5SUMS-<part>.txt`, a `SHA256SUMS` of the
tar files and a `README.txt` with the archive identifier, the repository
address and the commit the archive was built at.

## Using it

Unpack each part at the root of a clone and check it:

```bash
tar -xf wind-power-forecast-benchmark-core.tar
md5sum -c archive/MD5SUMS-core.txt                  # md5sum of GNU coreutils
```

The files land where the scripts read them. The score files are committed, so
scoring again means deleting them first, best in a second clone; [README, Did
my rerun match?](../README.md#did-my-rerun-match) explains this and how
`scripts/compare_rerun.py` compares the result with the committed records.

## Licence

The archive is to be published under the MIT licence. Its inputs keep their own
terms: the wind-farm data (the hourly tables and everything computed from
them) are CC BY 4.0 by their publishers, Open-Meteo's weather answers are
CC BY 4.0, and the published WindFM weights and design B's models, which are
fine-tuned from them, keep WindFM's MIT notice. The credits are in
[README, Licence](../README.md#licence).

## Files

<!-- build_archive: begin (written by scripts/build_archive.py --manifest) -->

| Part | Holds | Files | Bytes |
|---|---|---|---|
| `core` | the window index, the hourly tables and the predictions of the primary and second-year test sets (and of the unseen-farm variants on the primary windows) that the one scoring read | 56 | 234,425,061 |
| `weather` | every Open-Meteo answer the study read: ECMWF IFS analysis and issued runs | 1,488 | 44,998,591 |
| `models` | the frozen designs' model files and the published WindFM weights | 19 | 486,966,614 |
| `dense` | the predictions of the daily test sets | 48 | 2,130,173,653 |
| `validation` | the predictions of the 2023 validation windows, which the validation scores and the recalibrated scores read | 46 | 3,601,618,632 |
| `posthoc` | the predictions of the post hoc models retrained on the server | 84 | 2,985,172,117 |
| `posthoc2` | the predictions of the second round of post hoc models, retrained or sampled on the server | 258 | 13,957,586,404 |

### Part `core`: 56 files, 234,425,061 bytes

| File | Bytes | MD5 |
|---|---|---|
| `data/hill_of_towie/processed/study_hourly.parquet` | 60,921,675 | `6e63748f84636dc8549877ac38a67cbd` |
| `data/kelmarsh/processed/study_hourly.parquet` | 18,093,908 | `d86ad352f7ff32e160b5053a6ba3f720` |
| `data/penmanshiel/processed/study_hourly.parquet` | 33,210,489 | `f791287a34454dcd640adc8ea8b464ec` |
| `data/study/processed/predictions/A/confirmation.json` | 186 | `b07e9f4eb1119c55970cf6c0f85ac12f` (not recorded) |
| `data/study/processed/predictions/A/confirmation.parquet` | 5,232,093 | `67758f8846ff41f226d13353fff592c3` |
| `data/study/processed/predictions/A/test.json` | 178 | `5032719d46fe061675312d753597245f` (not recorded) |
| `data/study/processed/predictions/A/test.parquet` | 6,817,508 | `8434fd9b9b978ea541887f7886324130` |
| `data/study/processed/predictions/A_app/confirmation.json` | 383 | `beabd8612e926f0b5dbeab4d20c99738` (not recorded) |
| `data/study/processed/predictions/A_app/confirmation.parquet` | 5,544,817 | `e85b1ffdb74ecc878f503a7461e27853` |
| `data/study/processed/predictions/A_app/test.json` | 375 | `d90d4fa704c2a4b2f2e145f98cc25dc7` (not recorded) |
| `data/study/processed/predictions/A_app/test.parquet` | 7,114,962 | `f395141732bc7ba2df02187ad203d0a3` |
| `data/study/processed/predictions/A_no_history/confirmation.json` | 213 | `cca151a3b465f5c1b6d2509947d6a4a8` (not recorded) |
| `data/study/processed/predictions/A_no_history/confirmation.parquet` | 5,243,759 | `ec0e69de3794f2a111922d21315d2f8c` |
| `data/study/processed/predictions/A_no_history/test.json` | 205 | `02b959a9df9e2edb0b5ac3fbfd244268` (not recorded) |
| `data/study/processed/predictions/A_no_history/test.parquet` | 6,845,485 | `bd0c708330962988e504ec57cd65a3a0` |
| `data/study/processed/predictions/B/confirmation.json` | 326 | `d8de975e80dcbcdd82e8dacf2422ee62` (not recorded) |
| `data/study/processed/predictions/B/confirmation.parquet` | 4,596,217 | `281f31f6fd2afcd3ac1bf7c57e1a3578` |
| `data/study/processed/predictions/B/test.json` | 318 | `6b5f899a2c010b9de3357366a6c3a013` (not recorded) |
| `data/study/processed/predictions/B/test.parquet` | 6,028,541 | `f464b246e19f6e9669036a4d4059003a` |
| `data/study/processed/predictions/B_app/test.json` | 513 | `c2afd4ed0ad9e09d475ee3795674c8c6` (not recorded) |
| `data/study/processed/predictions/B_app/test.parquet` | 5,749,534 | `7c5f2056e935e8de2b1d21cc4f64b2f8` |
| `data/study/processed/predictions/C/confirmation.json` | 406 | `0c95498593d9302767636235511a1624` (not recorded) |
| `data/study/processed/predictions/C/confirmation.parquet` | 5,637,625 | `544499c105621c8fd7ddc9abb7cd078f` |
| `data/study/processed/predictions/C/test.json` | 396 | `2958f4258218548d828ddb8267e0d7ed` (not recorded) |
| `data/study/processed/predictions/C/test.parquet` | 7,324,461 | `2b29e1fd84d3b65f6f66511056b849c6` |
| `data/study/processed/predictions/C_app/test.json` | 1,025 | `f3e8a4c5ac137f7ae9eefbd1664806cf` (not recorded) |
| `data/study/processed/predictions/C_app/test.parquet` | 6,997,191 | `28b116cf283a99356e7417f4022e1b74` |
| `data/study/processed/predictions/blend/confirmation.json` | 25,976 | `fe77299a64de77c7043eb1a42a8e7e4b` (not recorded) |
| `data/study/processed/predictions/blend/confirmation.parquet` | 5,838,818 | `b929bb704138f964749272222bc280da` |
| `data/study/processed/predictions/blend/test.json` | 32,214 | `59224e3d876ac67fab4fa0ccb8fc1da8` (not recorded) |
| `data/study/processed/predictions/blend/test.parquet` | 7,612,853 | `dca5e0f449163b4e58ce0dd6353c02fb` |
| `data/study/processed/predictions/climatological_distribution/confirmation.json` | 25,998 | `80e175b7476befdd7046680745fd3d2a` (not recorded) |
| `data/study/processed/predictions/climatological_distribution/confirmation.parquet` | 23,171 | `ca4aa27b328ef190b9040f08ec1d5a98` |
| `data/study/processed/predictions/climatological_distribution/test.json` | 32,236 | `1c47a9063110d1f84ed9b9cf0fb65fdf` (not recorded) |
| `data/study/processed/predictions/climatological_distribution/test.parquet` | 28,032 | `15001447603723687de4ae7fd47c14bf` |
| `data/study/processed/predictions/climatology/confirmation.json` | 25,982 | `3d00c1c5f90abf521b122c1a6432b4fd` (not recorded) |
| `data/study/processed/predictions/climatology/confirmation.parquet` | 23,688 | `262eda238b5a587fa25c6c4432faf5ff` |
| `data/study/processed/predictions/climatology/test.json` | 32,220 | `931fe62b2199613ba58df72da5ed6cd4` (not recorded) |
| `data/study/processed/predictions/climatology/test.parquet` | 28,907 | `473bcf52cc4258efee7496c8d9e822d1` |
| `data/study/processed/predictions/nwp_fitted/confirmation.json` | 25,981 | `c638209a959fa7b61038e0e5b658ac3b` (not recorded) |
| `data/study/processed/predictions/nwp_fitted/confirmation.parquet` | 5,635,556 | `a6635aadf309bf46a0ceab448b25eb02` |
| `data/study/processed/predictions/nwp_fitted/test.json` | 32,219 | `3900207ddfb31a0c85f0ba821fe7380b` (not recorded) |
| `data/study/processed/predictions/nwp_fitted/test.parquet` | 7,569,685 | `35e8ef0faa1201ffea9f26c404c61918` |
| `data/study/processed/predictions/nwp_library/confirmation.json` | 25,982 | `fd41a2137d10b23cbd7b9b2dbf1cf13f` (not recorded) |
| `data/study/processed/predictions/nwp_library/confirmation.parquet` | 5,078,171 | `6251781f252fad5e60f3efd72e7aa8c4` |
| `data/study/processed/predictions/nwp_library/test.json` | 32,220 | `3a228cf40ca277b6da016e2e10530673` (not recorded) |
| `data/study/processed/predictions/nwp_library/test.parquet` | 6,596,047 | `b83de5ad138ba4cbba2c9a1c9df621db` |
| `data/study/processed/predictions/persistence/confirmation.json` | 25,982 | `af87cee9199ec3d584292c1c793d92d5` (not recorded) |
| `data/study/processed/predictions/persistence/confirmation.parquet` | 55,962 | `0bde0ddba1fd22ba78400cf6d3dd2c2f` |
| `data/study/processed/predictions/persistence/test.json` | 32,220 | `c706063f8f845afe13bae9901ebf70b8` (not recorded) |
| `data/study/processed/predictions/persistence/test.parquet` | 67,956 | `cf6277c9d924b24be2e16dc9e638a772` |
| `data/study/processed/predictions/published_windfm/confirmation.json` | 161 | `5cbd77996953f2f533e8ff26136fb841` (not recorded) |
| `data/study/processed/predictions/published_windfm/confirmation.parquet` | 3,656,870 | `b8301a8cf8a25bc9816daa06ee6f91b8` |
| `data/study/processed/predictions/published_windfm/test.json` | 153 | `358dbee9960ebb587aa9c82df766d84c` (not recorded) |
| `data/study/processed/predictions/published_windfm/test.parquet` | 5,930,520 | `efa4a528e8a629ca9694f586a2183b47` |
| `data/study/processed/windows.parquet` | 566,492 | `4778d0644cf55a2ee5fed9cc005cd360` |

### Part `weather`: 1,488 files, 44,998,591 bytes

<details><summary>Every file</summary>

| File | Bytes | MD5 |
|---|---|---|
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2017.json` | 677,289 | `bf3e872a76b9db13cb3ee8922f330abf` |
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2018.json` | 673,101 | `abd0d66566a8dd1102ba25f259e6f2f2` |
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2019.json` | 673,947 | `d3bef202b5847ad9d5e4503e6638c461` |
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2020.json` | 678,348 | `0378dbd5138020db52c4aa379f3a2b86` |
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2021.json` | 672,716 | `6f0027028a5ed82c7806d09f92ededb5` |
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2022.json` | 675,586 | `1fffaf091c41f963c84b373a68476d14` |
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2023.json` | 674,362 | `4a88ad27a0ff93c2e634373bc9dfd947` |
| `data/open_meteo/raw/ifs_analysis_52.4015_-0.9431_2024.json` | 676,088 | `da53d859d1841f191a64eebd9f6418cb` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2017.json` | 675,785 | `087d78093e2b6494d92b2a3f8da31171` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2018.json` | 672,158 | `381c9e8dada048e8767357c24e21d7f8` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2019.json` | 672,902 | `1069aa4e53194d4ccb0142a59cce75ea` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2020.json` | 675,697 | `c4e4897d7a1666c3ae51355f3481decb` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2021.json` | 671,588 | `1d628debae0e8799c3e207e6a1c89d53` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2022.json` | 674,522 | `8fbc3291ca6a149d279ab0ac0918bc5d` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2023.json` | 671,309 | `9e9c9638906ecdcdbc5b4fe1cb81795a` |
| `data/open_meteo/raw/ifs_analysis_55.9048_-2.2836_2024.json` | 675,379 | `760114c2bb35998b55419ff979889d1b` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2017.json` | 674,395 | `b602dfc98f0e26f0dfdfb0027da18b86` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2018.json` | 671,311 | `502645c9317600ba9e28eb70e4196a42` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2019.json` | 671,691 | `9132f188a574e4b369350b5c1d935911` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2020.json` | 674,198 | `cbc1af64023c48cdba579d90ff94b5a1` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2021.json` | 670,172 | `9c73660ee3259fa722405e3b2deede99` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2022.json` | 673,879 | `17220d69a4f3ddb0cc894fc9ade423b9` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2023.json` | 670,635 | `6502cb93ddbb77012b07778b6786e25a` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2024.json` | 674,777 | `f4fa87bf9cc9f70eb6d71166a3e57673` |
| `data/open_meteo/raw/ifs_analysis_57.5058_-3.0684_2025.json` | 673,309 | `e9eaba0a5ddf534f634505847d0db21a` |
| `data/open_meteo/raw/ifs_probe_analysis_52.4015_-0.9431_2024-06-01.json` | 4,353 | `c2cc07e2006ca88832b681730c2fdf9a` |
| `data/open_meteo/raw/ifs_probe_issued_run_52.4015_-0.9431_2024-06-01.json` | 4,333 | `33890d4dbf6b20bdbd6533343dc73857` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-14T1200.json` | 19,452 | `017157517c246e7a59c2daf48982bd7c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-15T1200.json` | 19,425 | `790a0e00853f00dc1886678e32e92cd5` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-16T1200.json` | 19,439 | `9b4c8b2faa8be0806443cc850ad6b547` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-17T1200.json` | 19,512 | `073823aea907bbc84dd551e6bf581233` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-18T1200.json` | 19,500 | `60fe1a7e174c7a82fa663aba7c012ce5` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-19T1200.json` | 19,210 | `f0c7e978e74fc8d62adba67b170c99e6` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-20T1200.json` | 19,096 | `e4affa2dd1e2bf95735fee17a9c0514b` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-21T1200.json` | 19,184 | `318efad3fbefa866d67cb3e7ba50db6a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-22T1200.json` | 19,167 | `db2af88e22a9c8c3400d77b5be569a52` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-23T1200.json` | 19,294 | `e3a5b4f717800946bbc36cb564e8d62f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-24T1200.json` | 19,099 | `3ebc45d2c8ead0b425447d1842d02141` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-25T1200.json` | 19,216 | `f4417c6dc8aba375a2b2dc05e2f9e8f8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-26T1200.json` | 19,073 | `7c38e97c74bbf78619cbacb0e6e06dbf` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-27T1200.json` | 19,285 | `6356506059d80df22bb5dd422353fdc2` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-28T1200.json` | 19,264 | `93a0c951e3a75129bf8ed9f4f820eb20` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-29T1200.json` | 19,428 | `f844549cf960d3f0ea913e1508f6014a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-30T1200.json` | 19,245 | `e713f8c41f8fd45f9b707ab816fb49fe` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-03-31T1200.json` | 19,309 | `b2d98c82aecef62123afcb7163fc7202` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-01T1200.json` | 19,351 | `bec2d1ee13794b7646d4e52729357bc8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-02T1200.json` | 19,654 | `df92c180db8252b492d1e2b50f3f93ae` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-03T1200.json` | 19,700 | `5b0a4ea8a764d2a274750003377b2f37` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-04T1200.json` | 19,796 | `d63902cd55d044cee6798cf9acee9a55` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-05T1200.json` | 19,922 | `d404f061e92ae9642a346f058c3ca47b` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-06T1200.json` | 19,671 | `e3040b791e1fb1cce40023354a1f17fc` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-07T1200.json` | 19,696 | `0771076439d0feaee8c3af6239592516` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-08T1200.json` | 19,722 | `19f222715bfc9c27d3324bfd5ab3af4e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-09T1200.json` | 19,627 | `b0d676118b4b740cb17887cfb6263057` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-10T1200.json` | 19,620 | `746a2c7e93faefa441ccfc5cd786439f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-11T1200.json` | 19,479 | `8676b53eb39b0cfe0cc7e18c856b38fa` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-12T1200.json` | 19,410 | `db56bc8044d33aff23a6503405cf7fde` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-13T1200.json` | 19,359 | `f666242b92e1f1917f0881dacf5fc303` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-14T1200.json` | 19,298 | `084bc4c9bea5df4c4298e8e3f286805a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-15T1200.json` | 19,034 | `8bd475f819ef2cafe6e74a08e4485981` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-16T1200.json` | 18,982 | `99fdbac7457aca4bce06a619b94cc160` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-17T1200.json` | 18,981 | `b176fdf056f7ceeb3a87945af06bb50e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-18T1200.json` | 18,897 | `94c04ebd2dc0c9debd202317bd8747ba` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-19T1200.json` | 18,939 | `d2f7c272c509f7c657d6fdac9d1e0386` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-20T1200.json` | 19,005 | `7f9cf96a5c51d516149351e4cb1a3e0a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-21T1200.json` | 19,015 | `6c68b729f8c8bbda6a74484b1d7b0091` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-22T1200.json` | 19,016 | `7019e3dea0876d789635abf9e38ce5d9` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-23T1200.json` | 18,795 | `fe0c8c34cb76c3ea081138ccc4271a53` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-24T1200.json` | 18,743 | `90830252696dcdbdc65d1f1e47710366` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-25T1200.json` | 18,692 | `148ca84975d9792e0178105302c2f929` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-26T1200.json` | 18,859 | `1ffd9e1db79bf58de6824fd77f947cb7` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-27T1200.json` | 19,001 | `8b8226a4bf46b21f4ec61147b599ec00` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-28T1200.json` | 18,981 | `261ca526c28a800e2c1740fef877657a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-29T1200.json` | 19,199 | `fa0647db39e54e50f9958f75d8f0ecc1` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-04-30T1200.json` | 19,156 | `920aff89fc543146e4726ef313859eef` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-01T1200.json` | 18,848 | `987a4a81e37aab7026d4e810dcab45fd` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-02T1200.json` | 19,199 | `539c00208bddb57e76c09283286d2b85` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-03T1200.json` | 19,128 | `678b4d83d750cdc34be9eab93c7ba1a7` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-04T1200.json` | 19,255 | `c2eea821c50085d0011f9ea18806d0ef` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-05T1200.json` | 19,194 | `123493b11f75794b9461bd833c1117c8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-06T1200.json` | 19,137 | `beb18f79c9d03b227199b4b463b72b66` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-07T1200.json` | 19,094 | `9630dd372b4d5cf5c607bfe34568046d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-08T1200.json` | 19,143 | `12faf1eef77f030399cc3517b9bd94bd` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-09T1200.json` | 19,290 | `525748d5b2541c4ab84f378557653428` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-10T1200.json` | 19,191 | `759b52716b9297b8774bccfba70119fb` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-11T1200.json` | 18,924 | `d1c17b9f2262098a7fb75d7624bebc78` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-12T1200.json` | 19,198 | `cfe70b21f037503936fd57fe5de5c41f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-13T1200.json` | 18,915 | `ce7ede872a53ac1ace2ab022ef300caf` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-14T1200.json` | 19,116 | `975d4bb122fa83df7045789e0d44b6fd` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-15T1200.json` | 18,906 | `0ec104bff2db8435ef9dafc494f3bc21` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-16T1200.json` | 18,967 | `e969480b1de19356b4daf792d07d5672` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-17T1200.json` | 19,010 | `d966edae51ab8b96bcd5407603ac8c58` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-18T1200.json` | 19,115 | `e7b0c817de98cfeb80ad1cabd840284a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-19T1200.json` | 19,181 | `4e42b4fa9d23118c0cb78c211645fecd` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-20T1200.json` | 19,212 | `62268de5011d053612b37268981400ef` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-21T1200.json` | 19,415 | `a6164946b29945d522050564d4acdd12` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-22T1200.json` | 19,369 | `24c925e00e2fb9847c392e94ff64fb74` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-23T1200.json` | 19,384 | `537d789d009901c35b31bab3e9d08d48` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-24T1200.json` | 19,181 | `6e4b3cc5d495aa588d50880587d876d0` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-25T1200.json` | 19,036 | `31679c461e370d5e0df9110903cc5cd4` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-26T1200.json` | 19,005 | `fb05622aa153a743149715eabe5d9a48` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-27T1200.json` | 19,179 | `4e9190bf0a9d2e114fb8c148e562e554` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-28T1200.json` | 19,267 | `57f99761cd259b993139aa9c4d798bc1` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-29T1200.json` | 19,341 | `e26fd0f0db0cc3754e0884ade480a59d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-30T1200.json` | 19,303 | `8dbe1a8603419d83c74dc8a492e05c7d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-05-31T1200.json` | 19,198 | `a42930b9be8926279eeceac2d604d9fc` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-01T1200.json` | 19,233 | `cb28204efb1754113c0405124b8d0b1e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-02T1200.json` | 19,290 | `54ea6e824d7b88a8e96ff0fc0527f920` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-03T1200.json` | 19,301 | `4bf82d84d3a759120c565c2426866535` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-04T1200.json` | 19,229 | `bc930933ec562ecb020f76ccf1fb5dee` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-05T1200.json` | 19,250 | `0cf8e3f7037d3993791d46f87c8241ab` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-06T1200.json` | 19,253 | `6b4d9936115977a0bcc8e020abc30c1b` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-07T1200.json` | 19,222 | `ed2884d732bf4e9ce671bf9611950491` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-08T1200.json` | 19,191 | `884b6efcb51c11b0a38501713a219c8b` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-09T1200.json` | 19,272 | `db92a8134dcf3b255dcc56be61308b56` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-10T1200.json` | 19,340 | `26a0876a79253ffefbb98d7e9c42404b` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-11T1200.json` | 19,405 | `465677b72feb5ba6369dd45c68749678` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-12T1200.json` | 19,366 | `815a24872df83c3d4b822551542b7603` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-13T1200.json` | 19,240 | `2c5ce6fe8cd515424c82016f8fdc640f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-14T1200.json` | 19,253 | `9677189d33d13337b19d1bf872bac057` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-15T1200.json` | 18,984 | `8e78c5f5e25e7df9bfa422b187fdb8f8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-16T1200.json` | 19,130 | `9090e56a8b0b7d54bd75b7fa688d53aa` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-17T1200.json` | 19,140 | `9c3f39e6355391553fcfcc587502babd` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-18T1200.json` | 19,104 | `74687dcef338fcd8f0823246a2d7dd86` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-19T1200.json` | 19,183 | `7765b83af3e0b21af2c8d5c6da4c78ab` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-20T1200.json` | 19,308 | `1fe423d89f7be237d162c397058aae06` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-21T1200.json` | 19,365 | `8bfac0fbbf868c3f190aa2936279f459` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-22T1200.json` | 19,186 | `f1920b2d009b904852746f44fd188c87` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-23T1200.json` | 19,308 | `0465f927b0b6f4bb5e9c4c3bc488d440` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-24T1200.json` | 19,206 | `5a7047e0b28f5f264fb45bf6a8bb9840` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-25T1200.json` | 19,293 | `74c10514642d2301fe1b915a5b373a81` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-26T1200.json` | 19,427 | `a8ac4b4754c0ccccbba0139b18441dc5` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-27T1200.json` | 19,401 | `67e5bf9f8e108d0b335aa204afeaf30e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-28T1200.json` | 19,388 | `f656b1fb794213c9c8eb5b83f7f7780e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-29T1200.json` | 19,437 | `04e1a2fdae8e662ca86b9eab3f541cb1` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-06-30T1200.json` | 19,377 | `a05fd74dcb24e24ba28589d75e18e9c0` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-01T1200.json` | 19,498 | `ed55dedf427b33df2d75462f9cdf21ce` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-02T1200.json` | 19,408 | `9e47e5b18bf08770643e9c8b7ddc492a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-03T1200.json` | 19,293 | `c6b97112ecebd9afd02ef972ec9d2afa` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-04T1200.json` | 19,354 | `bf2dc24001a3c546f41dcdf60b37298d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-05T1200.json` | 19,092 | `a9cb637398e7239a37c7be942b9867d7` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-06T1200.json` | 19,190 | `eb3d587385ab93fe3b7e8918ae31eddf` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-07T1200.json` | 19,176 | `68b14ca325ce98f58a1e41d9e65a0ac3` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-08T1200.json` | 19,192 | `1e2dc1eec4245900c4c40faf4b169265` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-09T1200.json` | 19,309 | `def570e9355a1d030bd5b7fb5ee817b8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-10T1200.json` | 19,270 | `2bbd36378c58862dcc7cb90d7853a70d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-11T1200.json` | 19,272 | `722b36535a4e0963a46dfd1dc1e453ba` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-12T1200.json` | 19,421 | `e7d24368d4550d6a0fca385e84586fee` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-13T1200.json` | 19,431 | `5c569d675f32b159a34ea4fd92c63ea9` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-14T1200.json` | 19,351 | `f54ce8dfd4be6a85973e9400dc4bbfc4` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-15T1200.json` | 19,363 | `22b4c9a09c1be6783e529f5006b9ec85` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-16T1200.json` | 19,410 | `158b99394ccdb625097200cb65bdb8cb` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-17T1200.json` | 19,406 | `e6be97370e3a2a04673c493a7fe61dae` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-18T1200.json` | 19,270 | `6cc2be81f69e45c65b4a669fb9224b6f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-19T1200.json` | 19,366 | `8584aeeeeb47f5fbd9749d3ae6b7a094` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-20T1200.json` | 19,186 | `f73741b85c858d7d8d7b4f508dbbec66` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-21T1200.json` | 19,353 | `dd158ea9d3659c084bda34192be76c54` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-22T1200.json` | 19,259 | `291c0bb348c5d8d9031efb745b4c7523` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-23T1200.json` | 19,378 | `2baa3e16adeacac124cca7bd9e35c6b4` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-24T1200.json` | 19,257 | `b92f583d2a9f69dcf9713aceb7a90e12` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-25T1200.json` | 19,281 | `5440e1c22cb33d99e82dc09c59e7e99c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-26T1200.json` | 19,295 | `b631c286eb4f51c69f8848826b00dce0` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-27T1200.json` | 19,139 | `c4585a399566afde25cf074da896261c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-28T1200.json` | 19,263 | `10bc3784aa4e6fca19286d58ef38bc17` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-29T1200.json` | 19,222 | `b0c5997fdeb91c0d00fcd826a4bb1a60` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-30T1200.json` | 19,215 | `4c3ef23995d64f4abef20f56888c4c21` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-07-31T1200.json` | 19,360 | `d880564154c03613e5d5110a64b99a48` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-01T1200.json` | 19,322 | `e1e3a45170377e7eaa763f0ed6af21b2` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-02T1200.json` | 19,335 | `a86993494fae69a4bf57a747015da968` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-03T1200.json` | 19,432 | `41a64f586d107d6e8540776daddfda8d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-04T1200.json` | 19,509 | `f1894cabf729ac7b7857f2da5c354173` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-05T1200.json` | 19,511 | `43819a347d9e855ec21ae81880074e4d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-06T1200.json` | 19,489 | `db7cb8007820f25ee3b208d09c7591a2` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-07T1200.json` | 19,503 | `0c025605107c1c1f4df4cbf63e4ba216` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-08T1200.json` | 19,411 | `9ee49c47cd4119c9340421b7940d405e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-09T1200.json` | 19,483 | `3c54fea617af28dbcb48a78b2e7d22cf` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-10T1200.json` | 19,355 | `341a9b1071b7eccf890ef2fc20cd6e33` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-11T1200.json` | 19,386 | `46363b0c7a084146fd177b150ea3c330` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-12T1200.json` | 19,365 | `bd1eda64c5954f2fd9b7b5872bf1a150` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-13T1200.json` | 19,306 | `92a9e5941250ed6b98420f45f67b3a83` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-14T1200.json` | 19,521 | `93cc22e78627dc6db0a2fbe11da79b0c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-15T1200.json` | 19,542 | `2cf2f05d1e2fff24b4e4d9fa24bb2358` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-16T1200.json` | 19,627 | `8efb0845f3ed8e89648c3596417d82bf` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-17T1200.json` | 19,603 | `e1572f7796571cc8e508cd4afdf06e06` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-18T1200.json` | 19,506 | `c7ea3a21adc01e49f20e807631750d7f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-19T1200.json` | 19,593 | `fa45dcc9ab4626774345bd5bdeed9ec2` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-20T1200.json` | 19,460 | `d39e2c04b4cc983e3d5df134526c39b8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-21T1200.json` | 19,445 | `2cf316c2274ebe2bde0a78902c4ab244` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-22T1200.json` | 19,467 | `70c303990fb295db5a38e5f5508db87d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-23T1200.json` | 19,440 | `742747a28a786e917209a68c53e40180` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-24T1200.json` | 19,433 | `eccf457de6be155116d9efc15245b706` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-25T1200.json` | 19,431 | `e6e7c5f75a062f622dd54703137b9e2d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-26T1200.json` | 19,255 | `3cb0a187d4a968c964ececd1c75baee5` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-27T1200.json` | 19,083 | `e1f03829ddda2c595c8d5fcf1f740288` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-28T1200.json` | 19,087 | `bc1cb1dd84d4fc98cf58c41ddc5f66fb` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-29T1200.json` | 19,069 | `18130f44892b0b7043c2f0f6602100fc` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-30T1200.json` | 19,086 | `b283108da8a704c59649bcc6d597625d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-08-31T1200.json` | 18,926 | `bcab7e428b235a9364d47222709a62c0` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-01T1200.json` | 19,241 | `2acf6b45043001981380e2d386cc1eae` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-02T1200.json` | 18,987 | `4c41a2e394db9db06112baac22709146` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-03T1200.json` | 18,976 | `a26c1266cf392e1cc70b27455d7c6a08` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-04T1200.json` | 19,242 | `07a16624fc23e289f836451b7bb137d9` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-05T1200.json` | 19,244 | `6a82131b9a57c96e62da36702047b98d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-06T1200.json` | 19,250 | `2adba1b3661f3b0f4d913413d134e820` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-07T1200.json` | 19,318 | `74877d1193b2cac1fda8f9e9ed1d7dd0` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-08T1200.json` | 19,414 | `01adda99b1237d588aa04fd550ca6fe8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-09T1200.json` | 19,301 | `8a52a1ef319c3179d5756da0b7c04b3b` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-10T1200.json` | 19,290 | `e7066e7da210c1e3df451c3df311f055` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-11T1200.json` | 19,161 | `4e29f9d7650c7c122fd56a697ad663e8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-12T1200.json` | 19,016 | `c7eb734f73754227eae2e0e950846e5d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-13T1200.json` | 18,967 | `91f4a547779533e027ddbe229b1ea35c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-14T1200.json` | 18,976 | `5e033a980da7ef9f4194d0ed2b505efb` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-15T1200.json` | 18,828 | `bb5a62a409c74f11c21f473e1ab199b6` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-16T1200.json` | 18,912 | `8cbbc72fddb6a888abac01751521164f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-17T1200.json` | 18,955 | `c2ece5fa706520faa2aa95302e488a9a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-18T1200.json` | 19,004 | `153c5285cd865afa43bfaa9e574edb68` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-19T1200.json` | 19,043 | `85c52c43ce8908adffe399fd6db62745` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-20T1200.json` | 19,008 | `3f61d8f42269b90dabd30f316518127f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-21T1200.json` | 19,237 | `dc26c237943829afa3cec69019c33bd8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-22T1200.json` | 19,076 | `94aba3b2d1f87c559a57f56d9170d1ba` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-23T1200.json` | 19,420 | `49821fa646e502d2bc3b1a28417cc9cc` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-24T1200.json` | 19,481 | `7adb12f6b7387839d7bf061f8a722c67` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-25T1200.json` | 19,257 | `7e44d6a5bd5d99c205055917ea330f7f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-26T1200.json` | 19,480 | `1e69308fc5aa8b045704dbd9a3050066` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-27T1200.json` | 19,295 | `87989c231745e7e114f0212c02803715` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-28T1200.json` | 19,434 | `a7bb1359f0c54c1a66a2cc015ef4e096` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-29T1200.json` | 19,295 | `c05ef9ee988ddc417ccd3b057ce07428` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-09-30T1200.json` | 19,265 | `a1afdca8b23e01ea711588ba652e87f6` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-01T1200.json` | 19,402 | `fb923433b7ada404c77f5b9756487eb5` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-02T1200.json` | 19,279 | `6a13bff78c790568c48347425a18d840` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-03T1200.json` | 19,447 | `80369cbf1f99a7d16f5766b231d4e0de` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-04T1200.json` | 19,122 | `b1aad255a41289f4b59aa3f9fafa1e77` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-05T1200.json` | 19,288 | `a60025ee933648e127eaa84c0edf9514` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-06T1200.json` | 19,224 | `27bbdda9d278e19797ab228633f4afc1` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-07T1200.json` | 19,184 | `0a31a7f88fd7c61dd72b08a255cf59af` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-08T1200.json` | 19,119 | `78587b2bf026e277c76922a2b9c19293` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-09T1200.json` | 19,243 | `a2baa41fa9f5580e380d343e8c1ddb95` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-10T1200.json` | 19,329 | `cf7fdc2598ffdf4e2c67055569e01d63` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-11T1200.json` | 19,357 | `0700b285178a77c8a85715252c3f3c51` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-12T1200.json` | 19,504 | `6202177def928d459cd1f6976a566303` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-13T1200.json` | 19,501 | `544b5c0ba7ce691c63ed72ac8a831f56` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-14T1200.json` | 19,373 | `0e54351a9444446575412e90c4aa3191` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-15T1200.json` | 19,600 | `9dd2d271ba6153f8b8f4dd83e8f12944` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-16T1200.json` | 19,618 | `19fabb3a63c68f557a0333304226990f` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-17T1200.json` | 19,229 | `3367335543ab178eeb3a467f37c82017` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-18T1200.json` | 19,544 | `78e2962a6fbd2021577e250f6ad5402a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-19T1200.json` | 19,437 | `8e3b32f36e3ac87758222c4eb6e915f8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-20T1200.json` | 19,365 | `7ad97d82ac35f1b51920a6ad0e17ce1d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-21T1200.json` | 19,404 | `ec12d5ca6e6453de85775079c214493a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-22T1200.json` | 19,209 | `1e819f81d063ab0eda068e48f56cbe59` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-23T1200.json` | 19,363 | `c7bb534176cecf61907d591f84994e77` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-24T1200.json` | 19,229 | `883f38152afb4cd4de7732a834de3c37` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-25T1200.json` | 19,332 | `4b6c9521be0683fcba2e1472ca4e2883` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-26T1200.json` | 19,335 | `f0914d6b8cac53f07ed078f3aa4f1a9e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-27T1200.json` | 19,237 | `9b8ae5adb64c16d21d9791cb7192243d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-28T1200.json` | 19,234 | `d918952fcf0557d26bf442013e6fcae6` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-29T1200.json` | 19,122 | `b03250f4e17fcd13fdbbde7a29a3f6f3` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-30T1200.json` | 19,115 | `6290200dbee4ae1a82f91bfcd7037a17` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-10-31T1200.json` | 19,286 | `647e78b53242c1a7d1f50a108ccf914c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-01T1200.json` | 19,181 | `ee013341b9a8ec56354a3f6feb44923d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-02T1200.json` | 19,247 | `b4166e0d4fda804932b73c603d101fa7` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-03T1200.json` | 19,125 | `3548c6081d45aa7d4f4540729bcb8a16` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-04T1200.json` | 19,070 | `76bd858713ccdbda68061b8a1bb212e7` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-05T1200.json` | 19,121 | `aa2805ea73442647a259beec30cc6111` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-06T1200.json` | 19,046 | `846d12c84f8f14508d723f0b8cab6d08` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-07T1200.json` | 18,813 | `8d3e5ca95943fb25bca259c1c448cd9e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-08T1200.json` | 18,960 | `274807bb1a3dfcb746f647bcaa1d2e72` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-09T1200.json` | 19,019 | `0e493d2ba92f374e6f8cfda224b743dd` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-10T1200.json` | 19,068 | `732af0f44324292347af7ccadbb5eca3` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-11T1200.json` | 19,230 | `d84a2d1e915d3b99a63470336bbb0e7c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-12T1200.json` | 19,187 | `03ed73170ecbc819f7b74f2f4df1c2fc` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-13T1200.json` | 19,287 | `99b382c62e9243329a3bbcb8d196133a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-14T1200.json` | 19,315 | `4d4872880f22c18481c326d4d7a86de0` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-15T1200.json` | 18,972 | `383c2c0527deecec515f707e466cbe2a` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-16T1200.json` | 19,412 | `06b36b5dda898477b3219371a7d80db8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-17T1200.json` | 19,207 | `2c6ab4b698f42586758a2c488460f284` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-18T1200.json` | 19,297 | `1395897e340b0873acc412608510dc4c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-19T1200.json` | 19,312 | `427680e420c16b6673cf7c8ebc977f30` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-20T1200.json` | 19,340 | `36b2420b8e9d8b91fd1e9b321ae2bcc6` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-21T1200.json` | 19,451 | `c0e33c2d759c83852d568548da84be19` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-22T1200.json` | 19,662 | `701518a35a05ccd1aa3ad3f32d222af6` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-23T1200.json` | 19,432 | `3840684cc206e0f08eed5a08dfb14036` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-24T1200.json` | 19,247 | `947127d9d220f3920e09034fd5f9fa97` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-25T1200.json` | 19,249 | `9f8c033210f44a5afa0d679515fa1af8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-26T1200.json` | 19,216 | `9a0554e004675bf8e1b7eb20c21eb8de` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-27T1200.json` | 19,199 | `3739d99ddb7f06e97f6778ce8a7f0113` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-28T1200.json` | 19,469 | `9e0294ab6865c2fdff2b1e7a97505419` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-29T1200.json` | 19,690 | `f936a88f4c0b0296d88a7fac8b1e7dcd` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-11-30T1200.json` | 19,508 | `7387f3e8859d2463bb43ab71c881f515` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-01T1200.json` | 19,268 | `8b53cbf5018cab4962bff555e83be646` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-02T1200.json` | 19,413 | `3ca03e620b1754ce1165cc7e2b3fa095` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-03T1200.json` | 19,367 | `16bf524c208397d67a0ab9d4abb0f46d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-04T1200.json` | 19,481 | `388b6583d056b198e9e06d0003a54e4c` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-05T1200.json` | 19,326 | `b647f8baa6bd74c563d3ce3f10ec1b40` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-06T1200.json` | 19,353 | `bb5f7174aaceb494274bd2c754ee3f17` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-07T1200.json` | 19,380 | `cb933fa005e74ca1e95a558a8197d15d` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-08T1200.json` | 19,173 | `8f7275e322a865a6d355cc00908da658` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-09T1200.json` | 19,186 | `0bb0b75ab789e32b475e239b3b5d3693` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-10T1200.json` | 19,190 | `12012705c0855a07f0bd472ae03b96be` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-11T1200.json` | 19,477 | `945c0d6c2facac7d18a8f0a88aa4d222` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-12T1200.json` | 19,497 | `6f185a6dfc8b1d3ac6595664b8514d43` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-13T1200.json` | 19,664 | `70e1019a6291f8ac4b661bd70cec74d8` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-14T1200.json` | 19,764 | `aec0fba67fec8de849979676ddfa552e` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-15T1200.json` | 19,810 | `974d042c4bca509f6d41cd288fc081f4` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-16T1200.json` | 19,640 | `057a8a655b4fc7db36ba072661f0d534` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-17T1200.json` | 19,587 | `891c8a93b645c03ca91c273b1e0c5868` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-18T1200.json` | 19,570 | `c66a61bfcc8d3f6737b122db82b21119` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-19T1200.json` | 19,454 | `43c290d310a13617fc8761fb635db867` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-20T1200.json` | 19,448 | `20d636597718bbd0d2bbdc0ebaab23eb` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-21T1200.json` | 19,320 | `53102efb9c022a225791a460ce816427` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-22T1200.json` | 19,451 | `4c33881cbb5aaa6fd2f90db15d18770b` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-23T1200.json` | 19,393 | `62e5685153ac8e896acffb1c954baa02` |
| `data/open_meteo/raw/ifs_run_52.4015_-0.9431_2024-12-24T1200.json` | 19,550 | `1b1c1fe5982e96a047b59a22d635c70f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-14T1200.json` | 19,433 | `a16f2899dd3c6c7cfe3b15ae4d02e0a5` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-15T1200.json` | 19,435 | `f794891488e22120dc0df85af831938c` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-16T1200.json` | 19,467 | `2caf6d3997c7c9273d6e5e76bd778d52` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-17T1200.json` | 19,617 | `abb7d6d8ff9c35fd305a00452ee0e595` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-18T1200.json` | 19,593 | `38f3c7e4580567c4d6c7eb8011f839cc` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-19T1200.json` | 19,305 | `803f3a6c1c7575b88bf9bbf6f1ea9f1e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-20T1200.json` | 19,398 | `d3ab3e3abfc833595306d27b22588f07` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-21T1200.json` | 19,451 | `04df2d8049d847f3277586542c7f60d1` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-22T1200.json` | 19,188 | `efc5f5c647492f51d31c48e1a3db0a8f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-23T1200.json` | 19,231 | `907971b399aaef8452b1e670fb531d9f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-24T1200.json` | 18,972 | `3e45f242b0acfdccd9caf73eafa2cf0d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-25T1200.json` | 19,014 | `c64d8f58ad4f63b647a93a35ee9bc21d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-26T1200.json` | 18,737 | `371158392cb1681954e4b8935d1e6438` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-27T1200.json` | 18,990 | `704f9f44ac2b4afbf4f4ea7aa274e576` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-28T1200.json` | 18,954 | `2fac0a1592d5df03731c085d13b1c597` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-29T1200.json` | 18,996 | `ed370f78cd87f474b1e8ccb9908904a0` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-30T1200.json` | 19,045 | `6a610ff7df0476f7b883b4582b789032` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-03-31T1200.json` | 18,931 | `3cdda2fced7c5eea4afb2d5c5eff478d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-01T1200.json` | 19,138 | `ce81bc387b53fdec93304affa94d891d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-02T1200.json` | 19,448 | `5fae7206c2b036124de962be4f510ebc` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-03T1200.json` | 19,558 | `b4de33ae7886c16a66e41fa7f3b42805` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-04T1200.json` | 19,576 | `f1e2ccd520ac15bb79c36232f1fcb33a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-05T1200.json` | 19,845 | `13fff397bbae791737d91b7f9e42e4ef` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-06T1200.json` | 19,776 | `06cf000ecadbae605d002472db809710` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-07T1200.json` | 19,807 | `13d2ce14b1e7a8e385ca4102a257b056` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-08T1200.json` | 19,633 | `479727a4d8e6d39feb5382d2c21c1ca3` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-09T1200.json` | 19,577 | `0c48cb1c5f1a264e768b5a0151bb596e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-10T1200.json` | 19,640 | `9a1536d1950e3bdcddfab589c06378cd` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-11T1200.json` | 19,501 | `81a5a5f12c9efd6a279cd5c1321473e9` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-12T1200.json` | 19,415 | `827de218a1e5bcb067d2d53c671736e7` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-13T1200.json` | 19,369 | `8929523f46727489debc727cec85d4fb` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-14T1200.json` | 19,273 | `17fe47fb56c5e0cfa24f6098af774fde` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-15T1200.json` | 19,148 | `54afbd83eeb0ff66c0c7588d964cb496` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-16T1200.json` | 19,032 | `a12bc57e9e49651688da073a71173a6d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-17T1200.json` | 19,103 | `293818fc0dc5c1d454534ced67070b49` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-18T1200.json` | 18,919 | `14c7542717bdd73826226919ddb30852` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-19T1200.json` | 18,770 | `dcff2e5934c67cde5cd0e000ed426435` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-20T1200.json` | 18,922 | `6cb1804df759b2ee94628cf4c3314d04` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-21T1200.json` | 18,774 | `3d450a8a38703e7b0d16541bd5449f40` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-22T1200.json` | 19,006 | `aa6a5f278cea2594268089224327f069` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-23T1200.json` | 18,707 | `df08cdc73acb28f9fed9c56e3b967634` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-24T1200.json` | 18,785 | `b1ff1c7bbf51cf9a58e49cdc6ee2d66a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-25T1200.json` | 18,671 | `1a2dc30745e0e90cd93cdb73bb15c298` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-26T1200.json` | 18,793 | `771515c4c3052303526f5a917fac91b6` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-27T1200.json` | 18,858 | `b11eed2f54527e89c5e4054646d25d99` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-28T1200.json` | 18,843 | `8c32851332ca6c07c448855c3741397f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-29T1200.json` | 19,013 | `62158588a272dd4fd9ee228a478c615c` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-04-30T1200.json` | 19,025 | `ee60f5ce7b8249870ecb153ffa9e4c50` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-01T1200.json` | 18,817 | `cb08827ca49edbc134b6f0d9207221cc` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-02T1200.json` | 19,086 | `2ed54d1f03b1140e53a7eceb84f5ff2f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-03T1200.json` | 19,052 | `b5b0c80bb5d84b405b3186ae83b88617` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-04T1200.json` | 19,057 | `c3f36cc430e0b1493580aeb9fa458f2b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-05T1200.json` | 19,115 | `45a9aca6e6f10ee28a35e01a90fc50cc` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-06T1200.json` | 18,979 | `95a417f872e3bdb8328fdd98fd499db4` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-07T1200.json` | 19,130 | `eb785daf493361f2e397d4035d4194ec` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-08T1200.json` | 18,830 | `7ffa6c5089b167549e993d9b8c289c3c` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-09T1200.json` | 19,085 | `6f242cc706fcadaf45408aac2926b0f9` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-10T1200.json` | 19,005 | `152124fdd94d7801b079c1ba9b56c7ae` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-11T1200.json` | 18,770 | `2397d67f132053c0cec1a99b67f56007` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-12T1200.json` | 18,964 | `4fdea87a68de7b9a4ebac6426ec4a961` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-13T1200.json` | 18,799 | `7d61f913e6a0c92e94491fa43551b0ab` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-14T1200.json` | 18,880 | `732cb56ae60ecf33c99705629e018633` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-15T1200.json` | 18,760 | `9a98cc7cb9b14dae294907dbe05d8d60` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-16T1200.json` | 18,862 | `b9348d8ff8a072a3adc6680e09a2d32c` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-17T1200.json` | 18,782 | `df695d0dd60b7bb0e9b013d7674e6402` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-18T1200.json` | 19,014 | `97b53a5496b4d39eae393c4fb990e0c1` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-19T1200.json` | 19,115 | `563f478025f69a60e96c3148ce527b50` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-20T1200.json` | 19,160 | `22f82486ce6a49f9d0b0fce8f03bfa96` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-21T1200.json` | 19,069 | `777ebf252a8ec467dbf1a52c44261a83` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-22T1200.json` | 19,246 | `d7aa62e9ff838eea2c1b9bf1be5eeb86` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-23T1200.json` | 19,377 | `c0bafd8816c64504ce1c0e37f7d122e2` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-24T1200.json` | 19,214 | `246653f49ff907de07b749982a80befb` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-25T1200.json` | 19,026 | `12d12594dd2735d230e8c2091e1b905e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-26T1200.json` | 19,052 | `ffa6e3cdaf5089f5d77f585509c7e0e3` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-27T1200.json` | 19,236 | `60147f4d980a3a10e0bbe94622abfbed` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-28T1200.json` | 19,324 | `6a7deac8c3a424a2dcc11a34335243de` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-29T1200.json` | 19,283 | `120aacdb257dffc67ac5f6af5bedd769` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-30T1200.json` | 19,400 | `b6cfc5b376b732582776ed4b1dffeb59` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-05-31T1200.json` | 19,509 | `77b89a7cbc849838c3bd2d5333798c98` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-01T1200.json` | 19,487 | `b62f451b9f3ae5c683b99c5c2c851d2f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-02T1200.json` | 19,519 | `4842e1d6b9b7af58f6aa078c88b72625` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-03T1200.json` | 19,595 | `ae74ddd92b488ea5416f1c3bd5d1bf64` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-04T1200.json` | 19,425 | `a15ea3b48e54cc667c9cfca410c4a400` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-05T1200.json` | 19,381 | `9acdac995ebd134c4a9488f231e492b4` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-06T1200.json` | 19,203 | `8ddc44891b8b60f4c464778f6828abde` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-07T1200.json` | 19,163 | `a99a56d4fb16516ee1887187d67f780e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-08T1200.json` | 19,047 | `47058e9d195638abc33f0a166b7e52a2` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-09T1200.json` | 18,952 | `f5022d3bcda5e48f72873eb04db39574` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-10T1200.json` | 19,060 | `d544f49bb3b68e0b84874e1e428990ee` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-11T1200.json` | 18,986 | `489e5a32bec93a0ee7dd6da7fc66e249` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-12T1200.json` | 19,075 | `9bf9888c8e2d8e792ca81e92161cb8b0` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-13T1200.json` | 19,023 | `83e4feefd1fc7ea2dbeb85f0a5888137` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-14T1200.json` | 18,991 | `ecf3fd85ee6bd9f2deef1ecf70868f4a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-15T1200.json` | 19,105 | `56956b10e79239977bdbc115e18b72f5` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-16T1200.json` | 19,181 | `ef83c8c7881d4d264b728678eb3c3665` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-17T1200.json` | 19,166 | `0cb629ec3b6de65316d4fdfbe6ff91ba` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-18T1200.json` | 19,158 | `0ee68903183e1cd81ddf25730fc17af1` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-19T1200.json` | 19,149 | `52c032b88d274279bc6222fd74fc85a6` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-20T1200.json` | 19,360 | `d3975c64a220a56327bfe9217a1dae2f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-21T1200.json` | 19,370 | `fe5be1c9e6191f3d12a9e63c6396771c` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-22T1200.json` | 19,193 | `042a588eef789a9bb2410416bceca11e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-23T1200.json` | 19,270 | `4dfd0dce3a52961ad180ce0e103f77ce` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-24T1200.json` | 19,409 | `ce0fa2511b52fb8f32e12f267d1d28b5` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-25T1200.json` | 19,414 | `804b70ba90b311f499a08816b2399af1` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-26T1200.json` | 19,556 | `ce7ef248c7451e9d783add98da9d28cd` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-27T1200.json` | 19,480 | `f8fedf6349a1dd3bb9f631caec816a3f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-28T1200.json` | 19,521 | `6fcf74583aa35b2d265d260286f173ea` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-29T1200.json` | 19,456 | `8e5189f77385491761faa30e4aaa967d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-06-30T1200.json` | 19,422 | `9cc30e7dbc6103a9fa6620266b1a931f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-01T1200.json` | 19,544 | `e2279f3244ce9ab1e774a78ce9e30f4d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-02T1200.json` | 19,358 | `51a3e38d01b392104f1615eda6a23223` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-03T1200.json` | 19,179 | `1f40f2386e156d350f15bcb27688a2a8` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-04T1200.json` | 19,254 | `c60e97f6c99e2ed8f24bc6683e2bcb84` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-05T1200.json` | 18,899 | `8e7109d82c38d75ee41a4caabd4f5fe9` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-06T1200.json` | 18,907 | `864e76c8992706e30e330cb7b65d2ad4` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-07T1200.json` | 19,006 | `bce51c77cb17f77b644e5c6fcc3afa06` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-08T1200.json` | 19,058 | `018cd895b930fffe99f9fa79ff3940aa` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-09T1200.json` | 19,086 | `c15bb2d955ca9962084fae0ecca1b844` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-10T1200.json` | 19,099 | `b1edc93024b3ccf7ecc6db5e3d7eaeae` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-11T1200.json` | 19,097 | `54a8b1965b425cc500758cd645f6b692` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-12T1200.json` | 19,366 | `ee4bcadd0ba7f95d227f289ff089ae7a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-13T1200.json` | 19,384 | `ff5a25c83c9a9c08f3f9dea4c466a8c4` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-14T1200.json` | 19,377 | `c97719ad3ba81759761051cc7578b52d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-15T1200.json` | 19,400 | `602f59759ba529dfd069bbfaedd16dcd` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-16T1200.json` | 19,334 | `63debdae7fecb98a56ea26f9603288ae` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-17T1200.json` | 19,236 | `05bd102fd6d7b048b2781b51789c1914` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-18T1200.json` | 19,212 | `36d2f0c45d318cb6b07c2f34e9ade922` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-19T1200.json` | 19,287 | `8124355b506990a46038fd3aee12e98d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-20T1200.json` | 19,229 | `13d207401b8dc441c2ddd883ede67691` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-21T1200.json` | 19,243 | `d19bfa7b9075c9308c32de048cb655c8` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-22T1200.json` | 19,195 | `d2e7773d640e9974bc5ea7ff57cf823a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-23T1200.json` | 19,364 | `17a6dd5e2cf537e4533b9547e5bf77bb` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-24T1200.json` | 19,230 | `0f57b2263be1feb8280cc7b73681d0a7` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-25T1200.json` | 19,316 | `689785bc9cefb7643de637e84119ae5f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-26T1200.json` | 19,302 | `80fc55ead135d29e56a721462552a2f7` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-27T1200.json` | 19,268 | `8b848c308fe44c1caf673b4c54d2eca5` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-28T1200.json` | 19,396 | `b802daecdd61b4127c9def4843d0276d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-29T1200.json` | 19,424 | `cf561a5e1345f17ca37f945d0285b85f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-30T1200.json` | 19,533 | `d7172c1945cd01c2599fd1961e235b2b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-07-31T1200.json` | 19,662 | `a5708ce7ff7add96caf31bf575b6a70c` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-01T1200.json` | 19,614 | `9d5645fb596a2b5976f8eae5bb8c3c00` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-02T1200.json` | 19,591 | `66e7342fe1fc50c771427f30ed945b03` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-03T1200.json` | 19,589 | `635d02a970a3eabcf48b6c6f8430e7ef` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-04T1200.json` | 19,726 | `820ff95f045c31734539d64d4f36c1d3` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-05T1200.json` | 19,580 | `666bdccbc9c7b7dfdff523e967f8b255` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-06T1200.json` | 19,666 | `8664c4b8ada4b80c30a3c3da59d16508` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-07T1200.json` | 19,626 | `c608a7c142c8b0d58f37cb618d4b2417` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-08T1200.json` | 19,605 | `e50a92299f4d390b27172381ed3eb1cc` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-09T1200.json` | 19,740 | `35f0e3ee80280de34da1bfcd48d359dc` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-10T1200.json` | 19,520 | `22ceffa3ac7a89b0eb5dfbac91710703` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-11T1200.json` | 19,589 | `62511a65af39851af34c64a8c4092356` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-12T1200.json` | 19,433 | `57ffb71f10300ccaeba360c6b33ab67c` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-13T1200.json` | 19,373 | `a5cc2e8e69eea32980d7c8eec77868b6` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-14T1200.json` | 19,594 | `f76122e68509b20dcb36650bc7c1f118` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-15T1200.json` | 19,735 | `f4730ab8bc8b519b39c2da98290a6266` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-16T1200.json` | 19,807 | `f56a122171aaa5c88da2eb1009df4cd6` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-17T1200.json` | 19,593 | `0caca5d42c451a6c86ce8a2a1656008d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-18T1200.json` | 19,580 | `0f96fb065d39bb4c7de7f16d060d9c59` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-19T1200.json` | 19,643 | `26a3d03d246acacc35a2adc1fe75e7c8` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-20T1200.json` | 19,689 | `52ab0d8de32f722285fdb39e0ee72657` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-21T1200.json` | 19,561 | `e8cebf17ed5d36b0c53e4554d4a9ca8a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-22T1200.json` | 19,453 | `8b546484c46f93ffa7a7c8775de55504` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-23T1200.json` | 19,522 | `d0a6b2e9d49f998ea79e7f8e31bb93c6` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-24T1200.json` | 19,512 | `9815f0ca00fbca235e5ebd93991b40df` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-25T1200.json` | 19,459 | `bd9095e9c524d4c79b4cbf561cd7ec45` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-26T1200.json` | 19,475 | `15556f2c7865a169c3034f8d2e1e3320` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-27T1200.json` | 19,336 | `1fc5a8cd23533b7aa2470913d49c2a92` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-28T1200.json` | 19,076 | `02c3d5580c8d1bfc73c96c2b1b6c423e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-29T1200.json` | 19,050 | `7a72b49f16f7088642ea2b2ee8f80fbf` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-30T1200.json` | 19,187 | `e89a769ac5bb548c0d5b591980e8a9a7` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-08-31T1200.json` | 18,792 | `9b4f81a400c4341d6977a03e31ffd8a5` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-01T1200.json` | 19,215 | `99a450700e19d73815ecc1b36b4068af` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-02T1200.json` | 18,886 | `6888b8601f57dda3bde19601829461c9` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-03T1200.json` | 18,849 | `ea0968319e90fe1c0afd05f76ff6f4c9` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-04T1200.json` | 18,738 | `2224b26636bfc3307d0b9cc71b630b0b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-05T1200.json` | 19,033 | `83e460cc3d2e2f3de343a8b2070f84d2` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-06T1200.json` | 19,310 | `a892fadf12a681f80fd817c4293f3f12` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-07T1200.json` | 19,513 | `a492b27dd062180b2e34eb85c909272b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-08T1200.json` | 19,382 | `e5c8533e429acb014d6941cbc7ca4992` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-09T1200.json` | 19,392 | `a16009253550bad46452b136476802cb` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-10T1200.json` | 19,415 | `a5fbf341c26b6f11692dd27142f1a52d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-11T1200.json` | 19,384 | `b975abe77cbbc70462fe35f1fbb27b43` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-12T1200.json` | 19,173 | `8741eef2f366e556813892e5df4da2ac` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-13T1200.json` | 19,163 | `e85e9f6093e99ecf2bf096f8b37fd048` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-14T1200.json` | 19,077 | `757ad9fa62d8ee50db9007f4de4b4442` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-15T1200.json` | 18,985 | `434b482dc5418cd53a73967e5feafc1e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-16T1200.json` | 18,975 | `8a08d638365beb55e9f881de5a1cdaa1` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-17T1200.json` | 18,944 | `906f1142601c41d7b07a3050e8907cd2` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-18T1200.json` | 18,948 | `04f2433b2a87db15c743b26e6d4d06af` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-19T1200.json` | 18,804 | `f7ba216f142447c683e8997e9d6af270` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-20T1200.json` | 18,703 | `09b3d09005f96053907f4daae17a37f9` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-21T1200.json` | 18,892 | `b59594a4b6ed5573e87d541806b5cf64` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-22T1200.json` | 18,905 | `a1197712b038bb4dba00808eb01450e6` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-23T1200.json` | 19,130 | `4cd5b166f35c25b10126c49e6f224945` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-24T1200.json` | 19,359 | `735840c39fb119fa6a72dad5f865e8fd` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-25T1200.json` | 19,060 | `0cc9d77c728fd6f94e86fc6f4a3d3e89` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-26T1200.json` | 19,279 | `13ceaf73f190c48ae8bc86d91d7fbd2b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-27T1200.json` | 18,917 | `a1a416584cc3680a393941c1ba17959e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-28T1200.json` | 19,116 | `792957ee1761d646155be3cb511fd178` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-29T1200.json` | 19,021 | `63bcc1383ba359cb1bcc0ecf8f359b15` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-09-30T1200.json` | 18,956 | `ef8be4bcc1f18f12d36b621ec033bb4f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-01T1200.json` | 19,015 | `744207ca5922cbd5497f0363513fcd4b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-02T1200.json` | 19,005 | `4e5204255365169e4625705e0dd02a7d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-03T1200.json` | 19,287 | `7b0bef59b540bcd0768bcfda4ecccbec` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-04T1200.json` | 19,094 | `bccc701b6ea0f4e6f6c78769c00eade4` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-05T1200.json` | 19,217 | `7b8ed8ddd2f1f4df13285ae43ee14c45` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-06T1200.json` | 19,262 | `fe5b8ebd3cd7fb0216aaf1f041112e47` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-07T1200.json` | 19,186 | `b8d261a5df0a8bd1a6e10ea93d6e2056` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-08T1200.json` | 19,436 | `a3bafea531045ec56477471bee61514b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-09T1200.json` | 19,368 | `d26f22d984a5697928b41800498e50bb` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-10T1200.json` | 19,314 | `ab87342f499534d47ba5334563b23299` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-11T1200.json` | 19,472 | `8eea4dd82e8f6026163830df2668d926` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-12T1200.json` | 19,571 | `97071cc4b83d2450060e120aaf4308ed` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-13T1200.json` | 19,422 | `2f85ed76694e00cc998e93bbb17bb552` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-14T1200.json` | 19,733 | `0e2fef3b7ec27e3edadbd45d0bfba409` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-15T1200.json` | 19,750 | `110ff365fa623d16f4e29d06ab75827e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-16T1200.json` | 19,823 | `6b5e457a9da277f63c9e5cf309b21908` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-17T1200.json` | 19,480 | `4314d548a06ae21d7e8ef0cd04999de3` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-18T1200.json` | 19,633 | `3f3e7c13bc06a1098c583646b3ff9f97` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-19T1200.json` | 19,596 | `e078bfc4487ad8d9f9dd2c347c54069b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-20T1200.json` | 19,633 | `e5ec008bd6622062b6024dcf618118a5` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-21T1200.json` | 19,561 | `be127407cb1dcd054af1ccdeceb1ecfa` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-22T1200.json` | 19,287 | `e94d28bec1fd96a031843e130083a2ca` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-23T1200.json` | 19,376 | `a9fe598daf60aa99522e5585b1826afe` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-24T1200.json` | 19,417 | `3465a5a85247e98ba9d9ec353148f8d2` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-25T1200.json` | 19,421 | `bf6d093ebcbd2856ea202fd62327c989` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-26T1200.json` | 19,381 | `0ba91e6f13a81a2b95584e065f34f25b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-27T1200.json` | 19,336 | `670eb20e77d803c974991d30869647ce` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-28T1200.json` | 19,294 | `90c0af4881f331ecadf4f46d8d0ee1ce` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-29T1200.json` | 19,330 | `2c77b458beee0d54824566c3a088116d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-30T1200.json` | 19,356 | `31362bb961f3c375eff7158b17445c14` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-10-31T1200.json` | 19,328 | `321ba2c1f3bfe09ad991b88a14a24d75` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-01T1200.json` | 19,226 | `d129f8faf8b0e93c176149589fcd32a1` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-02T1200.json` | 19,453 | `b05df697542104e4b2fedef01904eadc` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-03T1200.json` | 19,276 | `f706d46383900842ed89931e46ec8b18` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-04T1200.json` | 19,191 | `75f8320e393f1578763fee7d8d406e80` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-05T1200.json` | 19,189 | `2eeb19c448a90ce528516aff57b9900b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-06T1200.json` | 19,040 | `71c08cc6e28bb8edae767c9cb8bc3dc4` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-07T1200.json` | 18,891 | `85a10353bc34a0fee42c12fb2a7df55b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-08T1200.json` | 19,144 | `44b953ec5d4288fd4abf9dc3f3f330fe` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-09T1200.json` | 19,336 | `597c400c0c4089212a0583d9f3e5601d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-10T1200.json` | 19,347 | `026448358c703ec49bfd062863074670` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-11T1200.json` | 19,276 | `f8e53c056eb22cce029822e78f270aa3` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-12T1200.json` | 19,493 | `54b87662770e090aa149ecec4acff271` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-13T1200.json` | 19,729 | `5891822e53d39ae7b6b5a3037def1787` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-14T1200.json` | 19,594 | `d6abdbafbd41e2df473539c0cb7d73b0` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-15T1200.json` | 19,325 | `7d16f374b963627c6b2c9399e8485660` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-16T1200.json` | 19,643 | `e2be162b2be5d102bdadf613f258b2a2` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-17T1200.json` | 19,516 | `2097c3e5c188ecc38b7751ebee600c22` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-18T1200.json` | 19,737 | `b8693d5bfad7832f4ba7968f86440c3f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-19T1200.json` | 19,685 | `90e60f0ceda08b69374ccffde9383966` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-20T1200.json` | 19,621 | `a67fdbf14484bffc8c3e73713ca24623` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-21T1200.json` | 19,589 | `a3045af0c85d69967193ec2047a93c97` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-22T1200.json` | 19,583 | `bcc40d54fd24b098e4d9edc606791e94` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-23T1200.json` | 19,560 | `6182a1bf3bab39a31f022c73e4619884` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-24T1200.json` | 19,307 | `b284b6c7578eda00b427408bf1b28626` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-25T1200.json` | 19,441 | `d252b9389b484c13642d53ba870ef9ad` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-26T1200.json` | 19,329 | `8dddc5b0152774789b556c1a996f019d` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-27T1200.json` | 19,423 | `31e9aaffb20db688428d72409a10f8fa` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-28T1200.json` | 19,639 | `159de0e14a72f301ec7edeb63465a8de` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-29T1200.json` | 19,677 | `efb27fbd74f918edc4ad700e9229bd5a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-11-30T1200.json` | 19,613 | `6148d1378921fc462d2aba804ed4f414` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-01T1200.json` | 19,303 | `c41fc01ad277f37d138cf43dbede6e28` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-02T1200.json` | 19,162 | `bb09b93fb1b3abe58f981e03426f6269` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-03T1200.json` | 19,377 | `6336b84878bab9402a75eea02ecd6c5a` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-04T1200.json` | 19,409 | `e9bcd92f562d993c2a650f1ada690fb0` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-05T1200.json` | 19,239 | `cd72c73bf8fbb6085c3a037ce903dd07` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-06T1200.json` | 19,445 | `e57282f0aeb82bf846d839ad89a668d0` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-07T1200.json` | 19,439 | `046cce92f0d92644010618a1a05467cf` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-08T1200.json` | 19,323 | `26c2ed5ec8942f509412646afb82a7c8` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-09T1200.json` | 19,359 | `9e316c399fd6a4576dda2b2128b6d488` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-10T1200.json` | 19,484 | `a00184c8c12bc0e768b4769c73825ce3` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-11T1200.json` | 19,728 | `f5ebf7d9b8c14f79730da255158a95b9` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-12T1200.json` | 19,772 | `5374de981e619fa0ec99e62c3908fe1b` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-13T1200.json` | 19,884 | `9bb87250d933461e02f33b7d28ed18be` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-14T1200.json` | 19,845 | `80ab1ef049d2c719a2eab292f49022e2` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-15T1200.json` | 19,910 | `8285a9fcbb17598b2c345aa526766d53` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-16T1200.json` | 19,936 | `abec327af390c32f04747635af9ecb71` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-17T1200.json` | 19,866 | `1231cf54c8c7894d1dda6ccbaaef760e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-18T1200.json` | 19,846 | `48546dd9b07913c656188e545da4f8d5` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-19T1200.json` | 19,736 | `ec2e40cf9fc20e5e7befa640eb79da12` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-20T1200.json` | 19,810 | `ff9c893eba878783690db2763c0f373e` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-21T1200.json` | 19,528 | `24907cf1746e9063f1016359d03ae714` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-22T1200.json` | 19,734 | `f29461053ab5dcd2afb23ad790a0dd6f` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-23T1200.json` | 19,744 | `a09b630a2fec7f4ce30e066394be6ae4` |
| `data/open_meteo/raw/ifs_run_55.9048_-2.2836_2024-12-24T1200.json` | 19,791 | `c2d8ca7d5f521e29c585e43461c2e090` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-14T1200.json` | 19,379 | `6ec8acabb4e50426e21a6f0864f754f4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-15T0000.json` | 19,445 | `cdc1fcee05c91b88dab8017ed7d4ec23` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-15T1200.json` | 19,426 | `d93f5eb0a675f9412619613ac821245c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-16T0000.json` | 19,451 | `8fd4c5406b10615180d803acff58677a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-16T1200.json` | 19,373 | `b2e79ed407b1ed0b0151f7b738e0c4fe` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-17T1200.json` | 19,524 | `1cf4fef15cc30aaf315d71556a135492` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-18T1200.json` | 19,536 | `0190503a7e0430bb5d09781a9c8a12a9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-19T0000.json` | 19,396 | `7b8a4ef6afc27ebdc9ea16266b0427a2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-19T1200.json` | 19,356 | `8d000a1ddd3de5d693c69f721c1e3837` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-20T1200.json` | 19,475 | `a4ac82be2f4ec5a66a7908d17dfe7186` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-21T1200.json` | 19,551 | `e367c6ca5eb5765811a9d7f21bd4e722` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-22T0000.json` | 19,247 | `18e7dc47237fb11ccdcac9baedefc106` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-22T1200.json` | 19,240 | `3588ca6778ef593b5773cc637c89f90f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-23T1200.json` | 18,965 | `5315f3125b721ebb43de13fdd0ba6a38` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-24T1200.json` | 18,901 | `721aae9966ed15156865b8ba4fcaef1e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-25T0000.json` | 18,884 | `5fed815fdfcc26b73db01301c5f56dc7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-25T1200.json` | 18,812 | `7d27056b98acc18f6915c548857a42e8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-26T0000.json` | 18,851 | `942c8d495f256c75f50691962161042b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-26T1200.json` | 18,664 | `086c329bb5fedf76c187ba593a6f26ab` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-27T1200.json` | 18,794 | `d3ba1b67974b56dc7f2a9bcbac534843` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-28T1200.json` | 18,837 | `624140fca951ed8db0f4c40778570bf4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-29T0000.json` | 18,929 | `6063dca0808d54879269d59d866d42a1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-29T1200.json` | 18,961 | `3db02bd65f02542b7ec46022bdaa362d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-30T1200.json` | 18,952 | `c3aaeddedfe7c8b8de4088f6328be429` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-03-31T1200.json` | 18,757 | `5e6191b0abf8053bf1fc4ba01cefcc92` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-01T0000.json` | 18,922 | `0ff94d20f8a42d208c6610f6fe6e8a7e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-01T1200.json` | 18,976 | `d17b736a0c1d98680da236130ee48adf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-02T1200.json` | 19,239 | `7de20a0d94528fd8442f5d5f5dcec2db` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-03T1200.json` | 19,414 | `36afd1259c8e38742c98a0c79c87aa47` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-04T0000.json` | 19,419 | `02cd05095661e39b4e2ee4759e116dcb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-04T1200.json` | 19,454 | `46409c3671ad0ea5c43e68152ea45da2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-05T0000.json` | 19,499 | `d397a5dee0843159e4e6a65af8e9afed` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-05T1200.json` | 19,721 | `1bf806e2aa4710776b55b7a906abbd7b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-06T1200.json` | 19,745 | `df39dc4c8bae8ff428b5c42ad45d6eaa` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-07T1200.json` | 19,633 | `d35ed1b27c22705d3a794284dadc19f0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-08T0000.json` | 19,592 | `774fca35c30415bf096abb1f853a76cd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-08T1200.json` | 19,503 | `423ca7a7d48a3981ff4772d0067f6605` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-09T1200.json` | 19,574 | `02a3d3aa96385f2237eefc1709de0fd7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-10T1200.json` | 19,486 | `7ba848a974a965c05ec54f4870ff5933` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-11T0000.json` | 19,375 | `1bb08ab22841683b144edd858a0a87b2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-11T1200.json` | 19,431 | `a67db6602155324a39c6b17ca1692e30` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-12T1200.json` | 19,302 | `70b354d7c6e3435b2c3d9dbe46a6a485` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-13T1200.json` | 19,281 | `aa8d060bcff6910b38449d557c2ab561` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-14T0000.json` | 19,265 | `6f982f3a9a90de19d9b9018cc2e83bb5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-14T1200.json` | 19,248 | `f651291537e65eb5a37ff14717218676` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-15T0000.json` | 19,031 | `bab99e449bda9105a79445e8e7d1dcab` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-15T1200.json` | 19,168 | `ce1850c414182bf09466a49a0e556457` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-16T1200.json` | 19,052 | `1ab998126e3863013a1bb12b68cd5d10` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-17T1200.json` | 19,148 | `64afa7520a50d4a440b7ff3347ae81a2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-18T0000.json` | 19,086 | `567a3891d8d008e8f384153f54f6029b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-18T1200.json` | 19,032 | `b9ae9db60580f4c9572693b8073de9ef` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-19T1200.json` | 18,949 | `125f3fca9fb2ebda24b3825514ca7f41` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-20T1200.json` | 19,071 | `1c40a44bbdf59f62c8ad58303a9a2dd9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-21T0000.json` | 18,908 | `d0c02d8eb3423c5788a9d59f8147ba8b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-21T1200.json` | 18,887 | `2f1c1e8607ac65489644313b746727eb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-22T1200.json` | 19,104 | `c885713e211d0bc5b7ad59f4a5e2d3a6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-23T1200.json` | 18,824 | `7ae1ce5f8e0e59feb7c04e4f4674f6e0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-24T0000.json` | 18,660 | `7844456cba2177264540fa9d17efc2da` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-24T1200.json` | 18,952 | `f30261661531fd88dbc57edc7032dffa` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-25T0000.json` | 18,786 | `64c91d01830092f907e7645778b044c2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-25T1200.json` | 18,718 | `244e6642c8c6b7876d743edfef7abcf9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-26T1200.json` | 18,985 | `27d988e0b5d2b746d6c24ec9347ef6bb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-27T1200.json` | 18,934 | `091bb56d52f7438c4a260cb896a1409b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-28T0000.json` | 19,066 | `ab6195e25d951b3b8ce6fea76ac3646e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-28T1200.json` | 19,088 | `44bff746aacc9f6bafe1558332626cd6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-29T1200.json` | 19,121 | `d2038aaa087df9e8cb22b1e036f831f3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-04-30T1200.json` | 19,060 | `9383f0196dcdd4cacc4d3b4b0152bea3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-01T0000.json` | 18,920 | `6cd3a3c09a6a78a5e93cb479da2e7a92` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-01T1200.json` | 18,987 | `6827c9625a81916bb36b6e2c7af74975` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-02T1200.json` | 19,027 | `f9c13c0ac7d42be11cab5bdec022d1fb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-03T1200.json` | 19,049 | `3d6cd11e2cbc7a0343db83711a2278a8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-04T0000.json` | 19,005 | `d1d3b8afc46ad8e440f9d4cae719afa6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-04T1200.json` | 19,058 | `98d0fd4e54c06f657b5e0e798c0f4eb5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-05T0000.json` | 19,008 | `c8f3890d3fecf8d0ec59739068f0b7bc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-05T1200.json` | 19,162 | `942901e597aee9c6875e74a3bf63f98c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-06T1200.json` | 19,027 | `74935364c078794c861b21ca06ab6434` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-07T1200.json` | 19,232 | `8419ad124627c92aebf351e4ca01f38e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-08T0000.json` | 19,290 | `745ac49041500ba3261ebec2649a3531` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-08T1200.json` | 19,122 | `a591a2f48f745f780f25c166c5d2ad0c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-09T1200.json` | 19,230 | `7f2fb428f00780a0a734b9134f9ba431` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-10T1200.json` | 19,225 | `3ea896569499973afb0df12945e4fd17` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-11T0000.json` | 19,027 | `1df3bfcb6b5250aba8857fe8da6ae776` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-11T1200.json` | 19,018 | `86825f470a0f17e68ca1bcb45ef5aba5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-12T1200.json` | 19,273 | `6fb521d7887a0ad57fdde8ddc3ff759d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-13T1200.json` | 19,081 | `51f63eba09648e9bada0487c087a19f0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-14T0000.json` | 19,109 | `e0aa15d96fb96ccc46ae29ac721c805b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-14T1200.json` | 19,036 | `3ee05a8db0567d69c4c16f3725f3ea87` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-15T0000.json` | 18,941 | `0d27e256ba356a532823efe10ab9e944` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-15T1200.json` | 19,010 | `d4646dc946133ec417f1a8fce9472a01` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-16T1200.json` | 18,972 | `a86a02b5f11d2ec0fe03f59c20974906` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-17T1200.json` | 19,028 | `74018cd057a3f33473eb466a85bc1373` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-18T0000.json` | 19,152 | `d60c19ff55ab34c23737d86eb076952e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-18T1200.json` | 19,099 | `c08267a0c99b6490e26b6a7c361e91af` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-19T1200.json` | 19,162 | `2db1c333ba8e7290cbaa33822000861b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-20T1200.json` | 19,105 | `df14091c58b8aa623de698f4a75f7219` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-21T0000.json` | 19,191 | `3ebfcd4454c0f0f79d4f7d30d545dc52` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-21T1200.json` | 19,152 | `ca5cfb1f5d27d90549d21e07025848be` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-22T1200.json` | 19,181 | `c47171fca617d05168e0f2d7bf64312c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-23T1200.json` | 19,151 | `7d8b6832640d464dcd1fdfd98a4494cf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-24T0000.json` | 19,192 | `0920cda2efee490b3422aa6df20c637d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-24T1200.json` | 19,205 | `7be25917889d830d0363b1771166ecbe` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-25T0000.json` | 19,127 | `5825e910db3814f56b7b75023801c5d3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-25T1200.json` | 19,133 | `615ab365e728900a8a389c0388c599a1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-26T1200.json` | 19,145 | `21ed76f7c37687e6bafe6fc11715f70c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-27T1200.json` | 19,329 | `283ddf7e86f48a823f637bd5785233f2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-28T0000.json` | 19,418 | `76af6b74bcfe8e328e0ae34e2461b6b4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-28T1200.json` | 19,237 | `6e5b7fec26c4e1739c0c7ed4eb2b03b8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-29T1200.json` | 19,251 | `5423a656865bfe633c5bb51281beed41` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-30T1200.json` | 19,407 | `00777e67627b4548711483af87722559` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-31T0000.json` | 19,246 | `3af041085efd162ab10b07c3e0edf8ea` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-05-31T1200.json` | 19,488 | `b5db8502e38f4dc8da7530b2dbf11bd9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-01T1200.json` | 19,309 | `b17449d5caba2ee76e4fa8e478372d92` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-02T1200.json` | 19,307 | `0aedc44ed70d3afcc36ecee18c54e084` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-03T0000.json` | 19,354 | `25b53558e3c618e5bcf07899b2aee41d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-03T1200.json` | 19,369 | `664ab678a85dedc663e2afc29bd28b1f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-04T0000.json` | 19,434 | `668c7c92eaafedc2fa2fcd933c1d6c9f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-04T1200.json` | 19,359 | `21465c9a0af4b7c2b4763d1f739ec691` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-05T1200.json` | 19,361 | `d6304a7062cbf1d7ce55c293f3ad5985` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-06T1200.json` | 19,179 | `833fc91bfbfe310498095582781876f5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-07T0000.json` | 19,137 | `a36efde7489dddcda713239a8539e5cf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-07T1200.json` | 19,104 | `003ccbc639b6e7adf98483067e4edc4f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-08T1200.json` | 19,094 | `0713209c79a717f220ccb7e123ffb9cf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-09T1200.json` | 19,003 | `19801c36e126e3fe02bca017dc083ed1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-10T0000.json` | 19,007 | `ffef8bab663cb215559798e4bde27125` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-10T1200.json` | 18,993 | `0d0893703042c77c120d5a4d70f69bc6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-11T1200.json` | 18,999 | `03b3aad95b7f707d35f8dc73a28fe4ea` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-12T1200.json` | 18,915 | `3c283fa138b312f6cdf4d62d2937ea96` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-13T0000.json` | 19,091 | `afaab88285324ecb74e0376ff4615604` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-13T1200.json` | 19,030 | `0d9045709f663081aa58943c144b103c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-14T0000.json` | 19,091 | `f04e5426974f5eb906d066b6600c7795` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-14T1200.json` | 19,036 | `6a353f6c4fcc4a3f6fabaa18cb4ca12e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-15T1200.json` | 19,089 | `4d8962389390b619c635f3cab91a678d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-16T1200.json` | 19,158 | `847f159e2260592f52a1891c04253577` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-17T0000.json` | 19,180 | `2f83e0247572724f4ec511a484454ac1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-17T1200.json` | 19,221 | `8b4cad7026b0c08147d2dc48a51567f0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-18T1200.json` | 19,133 | `271fa4796a7dcdf312bcae92e8a9a995` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-19T1200.json` | 19,151 | `02792c06478b621694bf10e1ca63ab30` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-20T0000.json` | 19,171 | `a9a05fe5b5d51ffac3b48431596b7ebd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-20T1200.json` | 19,213 | `ad011b86b82e6e9fe2e2560f5dc21389` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-21T1200.json` | 19,296 | `fba819525e52c4ac7bd3c3a1452d398c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-22T1200.json` | 19,173 | `e1d500f8e049dcb8fbb6f95829b99bf5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-23T0000.json` | 19,332 | `126a0a5f9f5a0508f02755c484ab8a9a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-23T1200.json` | 19,356 | `e9495a035b4fa2a4387e3cb7c1d1b791` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-24T0000.json` | 19,264 | `db4e9171cad08c84876c1925dda39c33` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-24T1200.json` | 19,394 | `08329b75ff7ad62d6459bec613b9af52` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-25T1200.json` | 19,351 | `009ba6b8b274234eaad2cfa52fa39978` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-26T1200.json` | 19,467 | `78a077e37fbdbf1ac492e243a7b32e85` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-27T0000.json` | 19,429 | `475cc0a4a9f3d67e6d1fc674591b910a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-27T1200.json` | 19,411 | `ea6a06e16c892f85c7057bfccbef25a6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-28T1200.json` | 19,318 | `437d35cbb0716ddd38e128461c1a8a3c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-29T1200.json` | 19,307 | `4ae4b32f5628889c579a8c79d6701c6d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-30T0000.json` | 19,214 | `89e5c2336731fea4ab9770be068530ae` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-06-30T1200.json` | 19,325 | `a1b5ebf6d637c6b7e99b52bd3ee60aa5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-01T1200.json` | 19,344 | `533829140a680a33c9c232805f0d14d9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-02T1200.json` | 19,229 | `b57e0e4bf95a7d17254c08ca3bb5da0c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-03T0000.json` | 19,140 | `1cd27e8e834cfec91fed61ba65b88e0b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-03T1200.json` | 19,119 | `2d63c4a8469f44f3cdd418d6212e2992` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-04T0000.json` | 19,062 | `be971ea7ac4cec167113bfc1f3485150` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-04T1200.json` | 19,136 | `0e616e39f687e521f6b29f1758e834cf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-05T1200.json` | 18,994 | `2c8a3940fbac0489266b8abd14e450e2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-06T1200.json` | 19,074 | `9cd8a1163000383fd7ecf3adc7d2fcd8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-07T0000.json` | 19,027 | `84f61d317626b23a0e25dbf6811bfb58` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-07T1200.json` | 19,048 | `ebcabf43a263201e271dbcaf997c32ed` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-08T1200.json` | 18,927 | `d38a3b16e1837215abc7f79499b8fbd3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-09T1200.json` | 19,155 | `f245ae34bd26ea9eff0e07f3dd7bb493` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-10T0000.json` | 19,157 | `04e557e2e209224b0ccca52217810612` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-10T1200.json` | 19,158 | `896d3cc46efde21a72e07b8e7283add5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-11T1200.json` | 19,138 | `18e8b60369856013413b4fc5485a800d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-12T1200.json` | 19,231 | `5b7456e233db78a8385562301e20fbc4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-13T0000.json` | 19,052 | `d3a51a6f97c72e2503a6a71082d1d0fe` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-13T1200.json` | 19,148 | `d99faf774cdd958378d9317ddf24b745` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-14T0000.json` | 19,201 | `e750bfeaec419528d8cb0dea9ed7d617` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-14T1200.json` | 19,278 | `8e0349d26180cb11822ebf66ca62e6e6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-15T1200.json` | 19,325 | `c843c0dbc95d09a02b7834365f4d1690` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-16T1200.json` | 19,246 | `2a72719a88e8d39d8b8dc06308ea79a6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-17T0000.json` | 19,177 | `22315f7a1f19947e28b5182c94371296` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-17T1200.json` | 19,178 | `9fb465baa19e5f11927ad85b5447875b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-18T1200.json` | 19,193 | `8e9b3fcbc74f0816f64bccfbb4637494` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-19T1200.json` | 19,198 | `9fab500f17074eaa3cea14b5aafd8f14` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-20T0000.json` | 19,190 | `d8a1d40849ee968b18374260a255c630` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-20T1200.json` | 19,181 | `7e2342da43f2b46073e1f6745f9260a6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-21T1200.json` | 19,277 | `5f251a5633a40296f424bb9f4cace2d3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-22T1200.json` | 19,237 | `58a5bbb2db73aad8f3858ade247b3970` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-23T0000.json` | 19,259 | `c82e7b72e052d5fcafef18914820f075` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-23T1200.json` | 19,223 | `bffa4ec9653fba91e392c435ba241277` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-24T0000.json` | 19,216 | `7f32389643db1563cf25e6ea76eb173e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-24T1200.json` | 19,221 | `777c1d2e444b06e6182cdb4ed6ed6acd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-25T1200.json` | 19,197 | `25e8ceda11583a2d4da6fca702a34156` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-26T1200.json` | 19,222 | `741d543a0d22cb624148581149f61b9f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-27T0000.json` | 19,238 | `edbea0a2936b602528d9536e43d5c2b7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-27T1200.json` | 19,216 | `b2e837fd928077a564b2b8e208b5d396` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-28T1200.json` | 19,320 | `5ff5960fe86ac82e3ec525af0502f151` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-29T1200.json` | 19,293 | `13dce83e093e6fbcf3be91d22bc05eb4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-30T0000.json` | 19,343 | `24c2ab62698a3fec91fc34c3a9d7fe41` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-30T1200.json` | 19,384 | `19997820c25967d9e6336608929daf0a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-07-31T1200.json` | 19,452 | `e893e4ef6a25ef9ffcc91d9b1f8e8322` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-01T1200.json` | 19,398 | `a5a935f3a8e430db011b32d5e5d6ccc8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-02T0000.json` | 19,424 | `497ee482a1f329267b47e68398009cec` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-02T1200.json` | 19,403 | `5ed366e9c37bbbf3e7a6e622fe5fc377` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-03T0000.json` | 19,421 | `bae22280a785872ed99ce460e7ece725` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-03T1200.json` | 19,378 | `c3474bf7b83f725014fd8776bf332ef2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-04T1200.json` | 19,455 | `3ee6911c864b91fef3e7c737a157e56a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-05T1200.json` | 19,428 | `0ccc28fb8e8b634c8a897c7215e1b848` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-06T0000.json` | 19,475 | `6a30619e5600d2a4c8c89f18614b215b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-06T1200.json` | 19,632 | `0d52ff315e732971d406958b449fa14d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-07T1200.json` | 19,612 | `45a7efa4c9196a94e80a537c6c43e4d7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-08T1200.json` | 19,538 | `bf9853be006625bca78f2099b4cbf8df` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-09T0000.json` | 19,639 | `b8763656e7379e2c0f51a2bca15ad254` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-09T1200.json` | 19,589 | `b5fa6c843d7f207fd7aa1b249df21ddc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-10T1200.json` | 19,443 | `b4ae6999efe306aa5c41335d12bd6922` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-11T1200.json` | 19,413 | `d7986a76440901a0e83353314152b25c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-12T0000.json` | 19,394 | `57f0db6bbfe659546c49a740d62cae17` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-12T1200.json` | 19,373 | `a1cf9c8419d16c8fdcf6949d9d1836e9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-13T0000.json` | 19,610 | `dd8e262266eabfccdd03a17f0e30d238` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-13T1200.json` | 19,397 | `16e1ce4d7b785379f88451e330dc534c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-14T1200.json` | 19,482 | `a4f7858f76e5718a328e584f906d312e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-15T1200.json` | 19,557 | `807d49e618784bfcce995e28cd476090` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-16T0000.json` | 19,573 | `928ba756a5476385ab6ae345cebc64ec` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-16T1200.json` | 19,681 | `400b867bc4399b701f1c7ad532080ee6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-17T1200.json` | 19,426 | `c5afdd25d81d687d4aff47de95f87f82` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-18T1200.json` | 19,449 | `4bd48c076188f0973262331ebbb0d86b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-19T0000.json` | 19,508 | `120bdbcdfee7ea794ac6258b8a975c76` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-19T1200.json` | 19,388 | `f3ec16627ffe797da3e731060fe8ed2e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-20T1200.json` | 19,489 | `bb2efc96ca43642797d391132f1dcfb5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-21T1200.json` | 19,481 | `f895478c4bace0dd66fff447a8775843` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-22T0000.json` | 19,469 | `89aa6dbb98c16309be5f7b992fc832e3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-22T1200.json` | 19,326 | `ac91953ac55bf7ed74537833c0491cb1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-23T0000.json` | 19,294 | `6249cad9e6a54451df6d561c4cb2256b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-23T1200.json` | 19,363 | `12ff61f1ac1aea8e246f759cb1ab693c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-24T1200.json` | 19,368 | `4651ad86281ce1e5ccb72a73e5cb3278` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-25T1200.json` | 19,266 | `a0c67e66dc7fe9dc074649b03b2cc097` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-26T0000.json` | 19,347 | `9b6d91f1f0a474d4988662d71444c5c8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-26T1200.json` | 19,400 | `fb670ba3d870ac4d65595bd47e1d1d4c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-27T1200.json` | 19,232 | `122672fa56c4ed94ca61a1f9070010dc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-28T1200.json` | 19,084 | `391efbe131c5b940bb32e3521b571159` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-29T0000.json` | 19,275 | `974b4d67374093150027bb7e9a68f065` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-29T1200.json` | 19,192 | `fa1075e08f61a4b5f8fecdd607275571` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-30T1200.json` | 19,152 | `fe375a578c322034cfd1f091cf69ed91` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-08-31T1200.json` | 19,003 | `b56c4f8abff1c7b6f9d744e3e1c50919` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-01T0000.json` | 19,117 | `4f1c0558632530b701580ae951f3a894` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-01T1200.json` | 19,207 | `00b6be5c07da7faf4ebfd9b404a239ea` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-02T0000.json` | 19,025 | `344bb9f718f80158012e6ede79e49f32` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-02T1200.json` | 18,930 | `0fb51523538f31e41cc97fcfba73f15b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-03T1200.json` | 19,113 | `3cb1c682329e64630eb5305c48c1d900` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-04T1200.json` | 18,929 | `0b4ab8b502e7851ff80232d6c03f35bb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-05T0000.json` | 19,221 | `d0cc3fcb5bbed9b79e2d26c2c00ea203` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-05T1200.json` | 19,239 | `30165984cf96c913e9895a8a1cfe45b0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-06T1200.json` | 19,353 | `3e7937bf0402163213a8802e34b47a4f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-07T1200.json` | 19,411 | `3aa87ccb02415c26ae1618302687c6c5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-08T0000.json` | 19,367 | `bc0f07e796f629fe917c976a280deb8e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-08T1200.json` | 19,379 | `12485f10ab101d6efc343735c33ba60d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-09T1200.json` | 19,319 | `f5e3f395c341fe0a00740517d70bfc66` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-10T1200.json` | 19,281 | `a0224c8cf3e26c86d95777dd66086c8e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-11T0000.json` | 19,168 | `188d817088b078a128fbccdf85d81612` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-11T1200.json` | 19,238 | `9c81e0265ce5c642a9c2f937618934fc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-12T0000.json` | 19,229 | `1e7db2eff76e18dd2d7e563aed79726e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-12T1200.json` | 19,186 | `490346cbf0aee399fdbda6438392cc70` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-13T1200.json` | 19,129 | `e5b3d5dd45a565b46811ef1dd9f09f29` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-14T1200.json` | 19,180 | `4d7f436aff1a095b481249ea5aecfd43` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-15T0000.json` | 19,069 | `6c7b259913ca9395dd533f50ee50e8fa` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-15T1200.json` | 18,861 | `78f244ae9cb3c84483a45fe7c2ffdeac` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-16T1200.json` | 19,092 | `6448d15bd3cccdf56891bcc43d860c20` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-17T1200.json` | 19,080 | `db017a3166bc288d08e1cc5cef112a9d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-18T0000.json` | 19,014 | `daf86239e7706af239ed09fe6ee61e35` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-18T1200.json` | 18,920 | `802457f6fbcecda953b5de185480f220` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-19T1200.json` | 18,861 | `6b8bb0267d1adfc51001e312dc2a3672` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-20T1200.json` | 18,867 | `3e252d2b6d8cec4031c8f29d581753d8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-21T0000.json` | 18,922 | `61da2f82a725a44bc5d94d46ea3ec71c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-21T1200.json` | 19,046 | `479fa1768c28c5308c4952ea726092ee` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-22T0000.json` | 18,963 | `a61ee14d3261c05d21c5eb29cb386683` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-22T1200.json` | 18,962 | `43ff435e804b9a72ace1d4d3a6dfe110` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-23T1200.json` | 18,988 | `273e946f12514185e4051b0047f8417f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-24T1200.json` | 19,213 | `c0bf3e59b026161ba1786e2816339500` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-25T0000.json` | 19,202 | `cc4204be2d973fa3953a388207c57a15` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-25T1200.json` | 18,944 | `1e2da87cf0b92351dba6fdd5b0adceab` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-26T1200.json` | 19,148 | `3347c475d945ab32041ef3547687bdd8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-27T1200.json` | 18,887 | `b1bb2da106160f28252585019950935f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-28T0000.json` | 18,825 | `eda851123e5ff4e23f8aaec432c3ba63` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-28T1200.json` | 19,008 | `d43509db9aa69dfd8bd9ca104caec887` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-29T1200.json` | 18,823 | `37765768f7edad2896102682c3febb50` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-09-30T1200.json` | 19,004 | `4f0c73018cd8ce97f3493961b912198f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-01T0000.json` | 18,812 | `5e38be7176c02b55018009f1467e2fdf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-01T1200.json` | 18,957 | `16b89e4b519182bcc98795889671427b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-02T0000.json` | 18,930 | `70dee9b7e862d4d8bc30b4d553655010` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-02T1200.json` | 18,917 | `269942be4d68e090fe95105fb8f98108` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-03T1200.json` | 19,130 | `fd15215f723ecb0c40a66c6ee3cf8e2c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-04T1200.json` | 19,093 | `c74f5d65051a91e1ccc7a6df6dffcfb0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-05T0000.json` | 19,331 | `03f70c9f5d67182717caaaefd9235bcd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-05T1200.json` | 19,249 | `024af9df75f0dddb2e7b1b084d66a882` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-06T1200.json` | 19,216 | `6898368ae22ac791ddfbee79425c6180` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-07T1200.json` | 19,032 | `29ca289d8e957a188933c37acbcfb9b5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-08T0000.json` | 19,073 | `e18c3d5de8684d8e9db4a9eb8fb7115d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-08T1200.json` | 19,301 | `654ce6454a348f86edb5efccca99741c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-09T1200.json` | 19,386 | `14e63e45b7ec16d2cbe85f34dde647aa` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-10T1200.json` | 19,297 | `374a4b182dc05ba62451bfe83c5df428` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-11T0000.json` | 19,403 | `3028017553d73ed555b15d92a129c7f1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-11T1200.json` | 19,327 | `be9c6857a92e1333868c60db2b9e8b24` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-12T0000.json` | 19,369 | `f4b253280282ea684ae5231cbdd24ffb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-12T1200.json` | 19,560 | `910b4906a8c41f6261fd93021fe2317b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-13T1200.json` | 19,495 | `9b48c06e34af5c1a44bc8e54d1728203` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-14T1200.json` | 19,662 | `3ba94cd54badba0d33ede546dd7ffbe3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-15T0000.json` | 19,651 | `3622f452fe96092c6cc38eac842d3dfb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-15T1200.json` | 19,756 | `db406d618581f51f37b3e8bb596e5624` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-16T1200.json` | 19,609 | `e645191e708a27260a76c3636ded53fd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-17T1200.json` | 19,326 | `8e4d5723bd7d171558aa5e0efde1932f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-18T0000.json` | 19,455 | `270240eae9add08fc8ac7220f2a09709` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-18T1200.json` | 19,436 | `ad7262d8b2b46861541e639703b3ffa9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-19T1200.json` | 19,540 | `0cef925b60d92d5054413320d7fb5166` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-20T1200.json` | 19,538 | `e25eeb3861dd57191bd2cc89f31442c3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-21T0000.json` | 19,534 | `7dacba8089ef3ac68f9832fdbf065414` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-21T1200.json` | 19,604 | `ad501ffc0ac74b7337dac15e06a600f0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-22T0000.json` | 19,400 | `490e7f93c1af95a2699ca0ca57ae75ca` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-22T1200.json` | 19,282 | `45a53a7a305ce26b69099ff16d446a92` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-23T1200.json` | 19,427 | `4ad8dd1992806e6aa80f1cab68bd6e99` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-24T1200.json` | 19,325 | `bbc85dd368c0af6e0f66e8dfffe83c7c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-25T0000.json` | 19,241 | `56930018986c417a907284273857a7f7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-25T1200.json` | 19,336 | `ae68b581eb07a42b1750839bec0b996a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-26T1200.json` | 19,167 | `d88e13dd14639738e0216cadb25dc158` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-27T1200.json` | 19,187 | `6563c20e5f30689a56343260f88c15dd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-28T0000.json` | 19,195 | `940206269c23af4fcc80279291b6fa51` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-28T1200.json` | 19,203 | `c8fd9cce5ea30bce1f47486afbc67b39` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-29T1200.json` | 19,231 | `c44b30e0e3489768419ced338afb1afe` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-30T1200.json` | 19,202 | `5ababee24668247317969608c777693a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-31T0000.json` | 19,201 | `7c0c9bd5321b4416624fa64cee514f2f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-10-31T1200.json` | 19,214 | `66dd61a7e3a271c135d7729d493d25d1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-01T0000.json` | 19,179 | `f0952560e88aea3747393d2637d9da94` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-01T1200.json` | 19,131 | `a8ecd952ccd7bda52b929b3874328c4c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-02T1200.json` | 19,259 | `63c3539b22593dd08ba1c98fa9ee1ac0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-03T1200.json` | 19,172 | `a68173ceda57799ac5884ddfb36f9879` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-04T0000.json` | 19,213 | `cc8f1dfe5c1453c4fc68802ea4a7f076` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-04T1200.json` | 19,157 | `71d76809bb5afaf664d47e4fc115af89` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-05T1200.json` | 19,035 | `ed6ecc5c80933b7f8b1474dae843fc63` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-06T1200.json` | 19,093 | `b0f0259c7d693294d7c44e6e7a238a99` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-07T0000.json` | 18,907 | `4aba1ede8760b92cb8840ab123e4ed7c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-07T1200.json` | 18,920 | `d7d0bf9f9d7d645f53e6c0a45535f8f9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-08T1200.json` | 19,140 | `d1baa6eb10f0f6921e75e71b91b3d9f5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-09T1200.json` | 19,235 | `c7d36337d23c838a6b76d7411326afee` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-10T0000.json` | 19,226 | `05c0eea7f8d0d474262e94110cd060af` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-10T1200.json` | 19,377 | `32455c1821e4839924c0ecb0449d6485` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-11T0000.json` | 19,269 | `67d96aa7f985b010b5912caeea7e4831` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-11T1200.json` | 19,239 | `4b04c48d1b2071311c4d00f624161c73` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-12T1200.json` | 19,415 | `14f3053fcaeb17ed3048b8690340f1b7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-13T1200.json` | 19,569 | `3c91f36be8381ef20e969c8bed94f545` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-14T0000.json` | 19,581 | `4a524485fd5bfd1e9cc5c51f8aad160c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-14T1200.json` | 19,468 | `c619c9acce0a36f62ffa9e7f6906b1c9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-15T1200.json` | 19,495 | `a1deef382f58d30a3de7707368567356` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-16T1200.json` | 19,591 | `8bbc7806091da99ee38140fa2c54e7f2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-17T0000.json` | 19,400 | `0ff86bd1c82b1bb8f1550bd1ff7b66c4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-17T1200.json` | 19,474 | `46d520869ac5fdd135bda07d600ef51f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-18T1200.json` | 19,589 | `a4713e0a1c6f41b4e334759f17e65f3c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-19T1200.json` | 19,547 | `3816faf22e3e188568463c9503110ea9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-20T0000.json` | 19,581 | `45dde57aa1fa160d112ef6cb4247c835` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-20T1200.json` | 19,573 | `0379de8f96fd4a30b7f5a3b60b7837e3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-21T0000.json` | 19,491 | `9d7d38d032f9bb1970577a5ba4bb9e35` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-21T1200.json` | 19,643 | `e36e109158c0250e7d0599694a885ded` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-22T1200.json` | 19,477 | `366457a1e23af251d03cb3ba2404071e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-23T1200.json` | 19,551 | `ebf1beab781313a5b93334897e15c45f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-24T0000.json` | 19,423 | `00d228568b6b084769bf69440dbe6f44` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-24T1200.json` | 19,356 | `c84d0d23e87cc1b4f8b3c713a2fdd1ff` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-25T1200.json` | 19,533 | `ed7d7edde9316150a6c0edf97bda6984` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-26T1200.json` | 19,382 | `0fc5b2526033d0902b67225976f6de7d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-27T0000.json` | 19,401 | `88baf3a13ff8c921648c60edbcc2cb2c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-27T1200.json` | 19,390 | `f46c2be3467734102fab89f9010b2e9c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-28T1200.json` | 19,584 | `ba7e766cdafb3b5b400ce98af6273b50` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-29T1200.json` | 19,601 | `a086f56963d8b64496e1732c311f2f78` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-30T0000.json` | 19,490 | `68de9d5cc985d1cb71b0490efbe83c32` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-11-30T1200.json` | 19,516 | `11ded8983c0e41dabedb7a451774f8ae` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-01T0000.json` | 19,337 | `3122676f14c4e3ecd5ad8ca046311195` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-01T1200.json` | 19,299 | `6f281c745f84492d4804d49f91289a6b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-02T1200.json` | 19,140 | `2e7b15cc5783e739fcde9a0924a5ad49` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-03T1200.json` | 19,302 | `7ebed6b958be4d9c5049dda71c71122f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-04T0000.json` | 19,266 | `73045ee66df50025ef06e2e0689eae39` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-04T1200.json` | 19,319 | `5d0fe2f4a61025a6869c7dcba5a3a69e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-05T1200.json` | 19,293 | `346d4f4ccd858c8a16e1fdad393e2be4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-06T1200.json` | 19,346 | `dfa565dee8ebc6faa59aab1a107fbeab` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-07T0000.json` | 19,333 | `1f5d8b89dd2d723c11c72799e01bf55c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-07T1200.json` | 19,345 | `eb9f01484b84c40386f593f2406bba63` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-08T1200.json` | 19,323 | `9b0fcc2169c090111e641e005e4b3a55` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-09T1200.json` | 19,411 | `a642884580d9306614821dde2b2cc5e0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-10T0000.json` | 19,274 | `0319650771f773b74c4c6a6a0d78a926` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-10T1200.json` | 19,288 | `fd8ed9feeee806941b9ee8f98e5577bf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-11T0000.json` | 19,542 | `7cde3e43ea4f2803d883d4d09de2d362` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-11T1200.json` | 19,510 | `f430998d8d2e962c73716746d9c7a4a4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-12T1200.json` | 19,607 | `7dcccca3ace29dad313d54fbacbb6da1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-13T1200.json` | 19,656 | `45736141eb16227d892e1768f6c60f35` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-14T0000.json` | 19,718 | `f9c18b6ebb46c8d7967cb176263bceda` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-14T1200.json` | 19,621 | `caa906f677968eb05e767e4f31745811` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-15T1200.json` | 19,767 | `54c7fd6ff4207f1cfb7c6d4dacdf8188` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-16T1200.json` | 19,738 | `cc2f7403fd409cea95efbb2543cdf891` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-17T0000.json` | 19,726 | `c22eabc0549b656a707315d568af96ad` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-17T1200.json` | 19,652 | `ac84cae74054d1ddd00d73705745f3da` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-18T1200.json` | 19,811 | `220a50e8dddf483b7b81cf7542b7a2e2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-19T1200.json` | 19,692 | `02125d2908c67b965452fe872ee3b827` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-20T0000.json` | 19,596 | `8b3cf4f194fea4778e5fb6b56fa01f0e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-20T1200.json` | 19,679 | `0883ed25c7bf3b2409fce9e5eff6f422` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-21T0000.json` | 19,439 | `2a8cdc3d829fb7ae1a06cdd8aa905ed1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-21T1200.json` | 19,434 | `a3208637034a528f5cf2d5c29d3bc8b5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-22T1200.json` | 19,581 | `07b412049d78f563b46ff748c2aeb52c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-23T1200.json` | 19,648 | `1fbb891850727f765600eb094184d464` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-24T0000.json` | 19,444 | `0db96cd56b9c2521ffdb8b1153cecf35` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2024-12-24T1200.json` | 19,485 | `b50d080b1338b12e546d33cef90f092f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-10T1200.json` | 19,617 | `a3cb1ad5fe2fcb482044e126699a8602` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-11T1200.json` | 19,543 | `c62e4e3b28e543f5babb3c48ea525800` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-12T0000.json` | 19,534 | `18dc2798369448fd60b3831baf5f9eea` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-12T1200.json` | 19,394 | `44425f53f00878e49c9b390b3b6ed3b0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-13T1200.json` | 19,341 | `ddcbaafbc8f9004ed4026c4af50ce96b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-14T1200.json` | 19,267 | `a3900e1a9708a1db6360d5ffe99ce826` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-15T0000.json` | 19,280 | `6091f3689929b9ef5e6146dc25f3d8c9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-15T1200.json` | 19,205 | `387759600385cfa1c6719ed55e102ec1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-16T0000.json` | 19,115 | `2709e630c658813145dcf5209e66d4b8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-16T1200.json` | 19,079 | `9fbf8bf0681e5a38dd7c4bee9a0f0e8d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-17T1200.json` | 19,285 | `346ae2df510d27b49baa584699fac3a5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-18T1200.json` | 19,312 | `390989d10c20d3af2701c7eb0b5491ba` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-19T0000.json` | 19,311 | `1f12e29332325c3c2fd6155792af6af1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-19T1200.json` | 19,451 | `8ccb77c4e3933e6f3d94433d7da04950` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-20T1200.json` | 19,409 | `0e0addec267ef3e227bee9a8df578e30` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-21T1200.json` | 19,520 | `dc893d05536edcc8bf88651b506f7f94` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-22T0000.json` | 19,428 | `60a5a9f7e60ba27ddd8c1ac882d4f0fb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-22T1200.json` | 19,452 | `35224dced4ea54e690b7ec7f2a4aa3cf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-23T1200.json` | 19,572 | `a5cc646f894769f2217de8ebc1456acb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-24T1200.json` | 19,470 | `c562ed52131446f70de4c5a4303aeb10` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-25T0000.json` | 19,611 | `ec6d509999814236fc6396e1d0b15011` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-25T1200.json` | 19,375 | `e58e3a1faf6a96c6a3b963b0f2777363` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-26T0000.json` | 19,256 | `97933d3cd89978da9aeeeb7e16de4c42` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-26T1200.json` | 19,509 | `a326a29a727eb941f1a0752efe4cacb9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-27T1200.json` | 19,374 | `38ba8a7bd9cf47a93d34a8178b0f2863` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-28T1200.json` | 19,423 | `c8df6d167e0f93c51f50fc7f0fad51da` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-29T0000.json` | 19,312 | `23fdaae448663a871e2007f72af40f0e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-29T1200.json` | 19,485 | `5e1ec8cbdffb3c96493a6079b499b96d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-30T1200.json` | 19,455 | `82f3af506823e68ca6365400ca01cc6c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-01-31T1200.json` | 19,434 | `61adfafcf3fe0f992712e83aa929ca9a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-01T0000.json` | 19,444 | `3ce8875870b994c5eccf73c29074440d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-01T1200.json` | 19,366 | `17408394ef135110eb4157354a401f1b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-02T1200.json` | 19,387 | `9a110ac63cea80e5264f5587aba3d4d4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-03T1200.json` | 19,310 | `11d159ccfd83a1d744e7fc1ef0fe3058` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-04T0000.json` | 19,459 | `16214ee60918808279202591aa90159c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-04T1200.json` | 19,216 | `2c11db73574f5b1db044b37e321a76b7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-05T0000.json` | 19,299 | `a55e2a78d66502af432fc3b490f79914` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-05T1200.json` | 19,321 | `3f02f117d84df27672300151735a5cc5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-06T1200.json` | 19,014 | `8351b0228085800e6e9da49f8de3f2a0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-07T1200.json` | 19,066 | `194a4f86f9ce95d2508ebfd29d06fd25` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-08T0000.json` | 19,060 | `b6afaaa8b93cac61eff3044bf4e20ca9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-08T1200.json` | 19,018 | `31bd475dfe08f34e37abddea6de9c471` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-09T1200.json` | 19,217 | `0de8b35c8217af7e290a2871517ade78` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-10T1200.json` | 19,044 | `fb13accaa4cc4fb15e83ac02dfcdb939` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-11T0000.json` | 19,067 | `befdf7e3a63a9af827cdffc233d670e6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-11T1200.json` | 18,975 | `00b1645427608827f8a76292cd83fb54` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-12T1200.json` | 19,330 | `b21970e181d014a6154a33f52f3926ab` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-13T1200.json` | 19,423 | `69035fb0526018147d4f388054fd561f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-14T0000.json` | 19,577 | `be14fd4f64bd4fe0de64c9ced0da03bb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-14T1200.json` | 19,576 | `1cc51f5399b49bef68f5d29f8e94e4cc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-15T0000.json` | 19,427 | `eb1af67ad303ffc5cbb4cc267124825d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-15T1200.json` | 19,604 | `f1dd94e4203b2b48330ff92c3a870532` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-16T1200.json` | 19,713 | `f123fa7b8b7374c14cc6e979deff4f9b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-17T1200.json` | 19,620 | `cd78ed870b3c3d9be218c807783431b6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-18T0000.json` | 19,679 | `a8a3a91ab89902fdf1794b3b2d6bcad9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-18T1200.json` | 19,681 | `81253f7051d52d9eb88d86ecd7197b95` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-19T1200.json` | 19,657 | `5aee96d52bcbd266e75e5587f1060f84` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-20T1200.json` | 19,591 | `b0c641585cc28f279ef1c9e1747647a6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-21T0000.json` | 19,496 | `f5cdc3413f5000eeee0af792837ec0e9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-21T1200.json` | 19,549 | `167403998ee90ddf09576fc0e4b268e9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-22T1200.json` | 19,480 | `0400d7df89f7109fd838b804a3ca1189` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-23T1200.json` | 19,447 | `7e07272b581d670e3b4c24dbe8cba77e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-24T0000.json` | 19,318 | `1128c70c64a9d9fe101b0fe271d376f3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-24T1200.json` | 19,369 | `19929389a1d5daf272b9b41275c7a979` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-25T0000.json` | 19,297 | `28ba6f2c6bbf5532d5bb19dc223f9d33` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-25T1200.json` | 19,312 | `39d8a7c13392cb5ffcac8ebe52f79606` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-26T1200.json` | 19,280 | `cc846bae57f8c33c64c1ce3bbe65eff8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-27T1200.json` | 19,437 | `8cb300516e5271f7d6eb0cb5953e6b2f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-28T0000.json` | 19,250 | `ce1513c287dfa17257bbcd3943a5a5d4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-02-28T1200.json` | 19,372 | `5cc5df87f4c971fc3f95c44b28857441` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-01T1200.json` | 19,196 | `b10e91dd2d6c94a7963153aad88b7d7e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-02T1200.json` | 19,109 | `458e741dd1afdd843d72936121ffb929` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-03T0000.json` | 19,150 | `0d518d186132663d42b0772c9ca73c9c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-03T1200.json` | 18,962 | `6bc9a5229e56bee621d9fb73dbe6e511` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-04T1200.json` | 19,081 | `a78b45b5962c9befaf3d827de7fa5797` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-05T1200.json` | 19,064 | `54a22d12ca88c1a4a9f9106c2c065359` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-06T0000.json` | 19,014 | `bae426219ab2897161384037a7549035` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-06T1200.json` | 19,004 | `8c49a0747a70d5601930d77b7b251eff` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-07T0000.json` | 18,718 | `d54c1fad215a4fd335351c8eb5811838` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-07T1200.json` | 18,695 | `942647e03c9eb462a78a2f5ae94ab2fc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-08T1200.json` | 18,781 | `9a5ab9d07c8195886287ec2bfac82e0a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-09T1200.json` | 18,988 | `b5e8aa8753cb380b27b17df90d246342` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-10T0000.json` | 18,933 | `6449863f98af3745a724113b05eec1de` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-10T1200.json` | 19,075 | `42fb89f01d7d971923a12221ede53ee2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-11T1200.json` | 19,272 | `2160271777273c53a6957207dec4fe63` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-12T1200.json` | 19,119 | `452e52a6932d0d203e5637bb01088fa9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-13T0000.json` | 19,004 | `90e5489f5a0c209b1af5dbf4d56b2f9c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-13T1200.json` | 19,021 | `a1f1dc786d833fb52f1063735193d0a2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-14T1200.json` | 19,063 | `5e49188223af18709932541078dac672` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-15T1200.json` | 19,099 | `6d31a807f787d5df987365142eea0140` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-16T0000.json` | 19,068 | `e6abd3e7ea6d93591d9762bd66b6e656` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-16T1200.json` | 18,981 | `bac9aa213f3b760526c7f84b8ad08653` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-17T0000.json` | 19,132 | `3914a2dbcff5cc2d3af3e34c342cff0a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-17T1200.json` | 18,976 | `4e725579cd4b081c001a4bfe0b774a17` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-18T1200.json` | 19,184 | `f5b8e1624a78aa96578a0714b2c9b5ed` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-19T1200.json` | 19,188 | `2bea99309bd52e2bc3870dc035dfde59` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-20T0000.json` | 19,332 | `f8280725368efa0ecc2a4b6f42c8d706` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-20T1200.json` | 19,214 | `0ef2b144c09c3f09c16caf38f9d780d7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-21T1200.json` | 19,281 | `53d582b2d0bdd0b4c75aedef967e6386` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-22T1200.json` | 19,433 | `6d4a876d3e936dce78ccbc4423cc1128` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-23T0000.json` | 19,343 | `cace123929497e1e7b9ff0e4cc18b0af` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-23T1200.json` | 19,219 | `fd624e153adeb5abaf789bd6f8425047` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-24T1200.json` | 19,077 | `fbfffaa6ca72382d3ed6f89e5440658f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-25T1200.json` | 19,286 | `745bc5e4bb5f3cc0211871951673fbc2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-26T0000.json` | 19,311 | `5cd4139d6268817985493a9c3bf7a89c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-26T1200.json` | 19,294 | `fcb2c5eb144836444fb9215b5fd9d9db` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-27T0000.json` | 19,287 | `5d2fb5c1302459d864540e867ad80bc8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-27T1200.json` | 19,230 | `b051951d4324ee1488c14ba21fe87420` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-28T1200.json` | 19,081 | `ae9d14b0766731e62c3c6b362d9f5ed7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-29T1200.json` | 19,059 | `49e8fe611e745871d6cc1c51c3e44b17` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-30T0000.json` | 18,985 | `db12ac87e07c40fcf5a6168455681e7a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-30T1200.json` | 18,808 | `87ddd3e249721ce08ffab3c0fb1f6522` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-03-31T1200.json` | 18,770 | `804dbffdfd0d6d0a80dd023f9b5c5639` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-01T1200.json` | 18,918 | `9444c17d6dde43d32d9a4fd693e43224` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-02T0000.json` | 19,074 | `080f617632831dffcf43fd54a94c3df2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-02T1200.json` | 19,064 | `395435acd5cd9fb1eef1fe90366ff3fb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-03T1200.json` | 18,816 | `e64cd3c0c5cdce557bba2c5b0d5f25ca` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-04T1200.json` | 18,779 | `b3eee63bdd0c5fca48d415ffced71058` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-05T0000.json` | 18,998 | `b58e240f573090d371deb992c3e87a3d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-05T1200.json` | 18,925 | `8bddfec6f9a377835b6f9a1664711dfd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-06T0000.json` | 18,966 | `ec54651658a9973f7ebefa173ae07fc3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-06T1200.json` | 18,921 | `c14bf2790e7b7b85a4626005a48c609f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-07T1200.json` | 18,887 | `2e4cc4524cf93bfb233dfa75d90f41ff` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-08T1200.json` | 18,929 | `27e6523687306b4a360c338b1b929923` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-09T0000.json` | 19,012 | `9a21b94b2e6cf2f28631af2551bed1fb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-09T1200.json` | 18,991 | `9230b88d9b8e7229b27ec585f10402f7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-10T1200.json` | 19,159 | `371deb81032ce614118b869c40c6b510` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-11T1200.json` | 19,000 | `fe50302ef83964918c6e5a017e06f544` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-12T0000.json` | 18,790 | `022e41571e862152ec9c6e126d2db4ab` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-12T1200.json` | 18,804 | `a0751c785be491d837a80b1da0988557` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-13T1200.json` | 18,955 | `eaf828178a9b189ff3cf4cf2b6b585cd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-14T1200.json` | 18,665 | `a0d03d325987b59eebe1215f4d630293` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-15T0000.json` | 18,657 | `75495d934b9b15b9f68937b943ba3813` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-15T1200.json` | 18,815 | `7ca49890e1ae51836d7ce40880ebcdd0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-16T0000.json` | 18,694 | `f318222e41b9b3d839c0ce22f69bfbd4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-16T1200.json` | 19,012 | `5e87931130b904b78364af2b013701b1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-17T1200.json` | 18,941 | `90706faaa5dd755a50573c4d1bf35db9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-18T1200.json` | 18,854 | `6721ca87a3e0bb515af17f143c4d6f09` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-19T0000.json` | 18,815 | `d4784b30184ba2693768ada01a10e3be` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-19T1200.json` | 18,705 | `0904e2db4425f63d9de472ed673607c7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-20T1200.json` | 18,971 | `da681b2c673030d216cda42f0a6cd374` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-21T1200.json` | 19,083 | `004534bec5f902d68890cf48b0d8c829` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-22T0000.json` | 19,092 | `afd5cd4fda5ccc132e0abe231b2f80d5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-22T1200.json` | 19,151 | `812cc3d0ceb06a3f4bfde160a201b26b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-23T1200.json` | 19,183 | `535bdbef855b4dfe403470c465d1c623` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-24T1200.json` | 19,253 | `5a5f5a8053d12cb28b82ddbdfdf1b06a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-25T0000.json` | 19,214 | `fb6634798c210986205f5929ef26b073` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-25T1200.json` | 19,354 | `f9f95da749d22efa784619071e658af1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-26T0000.json` | 19,401 | `99ccab37959d79e5b47740269a75078e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-26T1200.json` | 19,192 | `5b91d4420552b5992dc090e252f04fa5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-27T1200.json` | 19,207 | `b3b03894ddf73cb50325fb873e673307` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-28T1200.json` | 19,251 | `5af02de35af9221f3265825872fb1051` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-29T0000.json` | 19,397 | `dca99313b33be87ed145ee0a372aa571` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-29T1200.json` | 19,300 | `c221960d791ab254be8e4427e042477e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-04-30T1200.json` | 18,969 | `b43672af3e68be586ec2ecf6e058b79f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-01T1200.json` | 18,960 | `2cb9ec0b38f2aa4a4c995ae5b8878aff` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-02T0000.json` | 18,958 | `aa0ffc1b1fcaded4e24acdd54eccb880` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-02T1200.json` | 19,094 | `bba39362a13cd6ba71723bad44b53129` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-03T1200.json` | 18,964 | `3140cc94c00ff8c7f963ed2ea5892043` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-04T1200.json` | 18,884 | `dd65426761de844c756fd6756bfbf7f2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-05T0000.json` | 18,838 | `ce0082c403101c4c3c877b0de0d80abe` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-05T1200.json` | 18,874 | `36912ec6d0bd44764e454c0ef3406458` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-06T0000.json` | 18,936 | `8ee15364510fd8bf64f2b082b015431b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-06T1200.json` | 18,924 | `da3e083e4f5acdd6d85e6aa97052fd2f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-07T1200.json` | 18,845 | `d90f74edf2278aae3dbe2b9798c4a9d7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-08T1200.json` | 18,871 | `9203613b19372d1fb9fd6de6cceebb60` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-09T0000.json` | 18,875 | `f7be659ebfa98f194ae969086679b1e3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-09T1200.json` | 18,961 | `33cba051041ffc986df3909c6dd6df61` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-10T1200.json` | 18,790 | `7add8f4b855723814dddd27320ca0d8f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-11T1200.json` | 18,769 | `4e0506128e021d5f54e8f87fc582ddcb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-12T0000.json` | 18,828 | `3e7f52c1ea605a85aed66a499b79a8d6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-12T1200.json` | 18,779 | `95ce7ba3957e56f311462affa46a7530` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-13T1200.json` | 18,599 | `5111d8abb9c58b77651c93819b656ab9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-14T1200.json` | 18,720 | `6545ed9d901e99769386bc6ad6b17236` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-15T0000.json` | 18,767 | `ef62b737570c3ee980e22074bcebefae` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-15T1200.json` | 18,835 | `9a1dc843b80a7aaa30f54a037a5b811a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-16T0000.json` | 18,893 | `59af0f10148427a8c2ecd565354737f0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-16T1200.json` | 18,909 | `0f8d8667aaabc55c345e59a0055db78a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-17T1200.json` | 18,942 | `39580372e1302931e66c243d005cfe0c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-18T1200.json` | 18,991 | `64b327925e82a9376a7fd7808a100086` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-19T0000.json` | 19,177 | `f5aa20f48e04eff082ad5ecabf2fb1a4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-19T1200.json` | 19,054 | `eaf250f312f6cad0f34af536d4ed4a6e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-20T1200.json` | 19,211 | `a561c75965d0109828112049c7c846ab` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-21T1200.json` | 19,142 | `2796e51596438a7fc3cde1e9e2a34bdc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-22T0000.json` | 19,342 | `63fdda3aff272eda1821d280eae781c8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-22T1200.json` | 19,264 | `e3eb1a36f20a45bbbf7fe4a16828de20` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-23T1200.json` | 19,352 | `79032be1c0f739319cfc3067c20340eb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-24T1200.json` | 19,367 | `0998e31121f6b5078aa43d81ea3b5e73` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-25T0000.json` | 19,249 | `6a95f53701ae18326cd3c0547f75a6f8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-25T1200.json` | 19,369 | `11ee73eab2f92761d823353394f40115` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-26T0000.json` | 19,269 | `cf656499589fcdb7b0d4c4746607b584` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-26T1200.json` | 19,211 | `cd4dce0f7f5b9b588e44f22c29422840` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-27T1200.json` | 19,368 | `0b55046e2850c64b36a9ed25be5dd827` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-28T1200.json` | 19,401 | `22777cb5d7d8724fcfa81b8443fc5703` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-29T0000.json` | 19,338 | `9e95f3780b65b2b95565100c785c577e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-29T1200.json` | 19,312 | `7a3129da5d019c6f319610261aba18b8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-30T1200.json` | 19,440 | `b6df0f411ea65d9f10a54e72cf2216c0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-05-31T1200.json` | 19,333 | `bb4c242de08a3877e8753be50674a36f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-01T0000.json` | 19,360 | `94dcc565e9961f883e1c86b0eb584401` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-01T1200.json` | 19,344 | `6315d28ad70883516acb4e3a1cf83963` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-02T1200.json` | 19,378 | `cce6ecd4afb9de03dcdbaf5a9522044b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-03T1200.json` | 19,381 | `06f9ba29aff6f0c3e17843e20211b7da` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-04T0000.json` | 19,378 | `887857720d82f02344394b8c9ae5f0e6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-04T1200.json` | 19,214 | `79b093da39e948ce23383dc19c157b2d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-05T0000.json` | 19,258 | `88662fc1062e43e05f52b9413189bc1f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-05T1200.json` | 19,278 | `50c7db8f6bc6309588545042bd157db7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-06T1200.json` | 19,167 | `efda736cb3e07f5bc65c6c991b6a79ed` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-07T1200.json` | 19,216 | `31d26eec17846f21853ced1377e078ba` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-08T0000.json` | 19,415 | `ae6a19c20d9694d290a03dc314dce04b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-08T1200.json` | 19,244 | `a766166e8c942d28220b0d072a3543e0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-09T1200.json` | 19,400 | `4388cecb0cfe8283c8675bcb4245a04e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-10T1200.json` | 19,357 | `71ca22d07e17eb482debc0dc8288b0b0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-11T0000.json` | 19,333 | `f42b5f39055704243cc2bc550159404a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-11T1200.json` | 19,318 | `c79ef6762938b1774255e9911e81a28a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-12T1200.json` | 19,409 | `99ab2063a779ea34d93ea81978df359e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-13T1200.json` | 19,417 | `a3486a97acf32bdede81700b8240c93f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-14T0000.json` | 19,309 | `d2be5a6a6bfe3b57735fa872ea09092e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-14T1200.json` | 19,233 | `5f2477c23d3972a13d43cede3b32bd44` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-15T0000.json` | 19,248 | `e1fd996ccfdae3b9bd11e971283fbf20` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-15T1200.json` | 19,222 | `2c46ead371abb0c28212bf7f8eeecd73` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-16T1200.json` | 19,189 | `0e14b25d0702b959c96eee0166ca914f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-17T1200.json` | 19,349 | `dc623b7463e8de5bca5eeaeaabd81ae7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-18T0000.json` | 19,367 | `bf0cdb6454c89ce6bfce89c3f72f9d4f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-18T1200.json` | 19,369 | `f9b651f411f22f717cf8770a17bb2c5a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-19T1200.json` | 19,491 | `ccbe0a3166e89faa6c06d06adadef7e7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-20T1200.json` | 19,599 | `46582942052b2fb9c67737e9252562d8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-21T0000.json` | 19,346 | `938d20b886f254ca323905275050f7ec` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-21T1200.json` | 19,453 | `654f9dec368a50d2e2a33efd0182324f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-22T1200.json` | 19,538 | `0e6d75179e7b39b38b699eafb58b74a3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-23T1200.json` | 19,518 | `4c5b97aa11606a8ed4432f6c4dce7449` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-24T0000.json` | 19,370 | `f214a2ad34d53cc4312be39b6953e8e3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-24T1200.json` | 19,416 | `ff97423643ca25d76b39802a2e62bafb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-25T0000.json` | 19,355 | `b7c0a341bc05ee74e4d6bd1da8fa660e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-25T1200.json` | 19,339 | `6e4cdd87321ecc8eb4a31d83dd9c827d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-26T1200.json` | 19,418 | `e0e34208d655986ffe6f154ebf440659` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-27T1200.json` | 19,261 | `c7e5c74dd1bde6d70bc428bc975f6633` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-28T0000.json` | 19,305 | `f823c2f1f2d2262d16789da31d0cb961` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-28T1200.json` | 19,313 | `4404d0083b4df743736b0183e10914b1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-29T1200.json` | 19,133 | `dbd6d4ec8311065964c4b0674aace7f5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-06-30T1200.json` | 19,393 | `b18dd497610b9cdc6366a70171bc8f99` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-01T0000.json` | 19,361 | `20c3da84d499556fce1410a962840ec1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-01T1200.json` | 19,295 | `93faab748b8ecdbcd358d15b6e87b9b0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-02T1200.json` | 19,440 | `cbe6a80cbe72f848ed24a77c60495b2e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-03T1200.json` | 19,541 | `730220c64f12c9afaebb568ca3485fe8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-04T0000.json` | 19,404 | `7e1138d3f6aa46d49da576352a710819` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-04T1200.json` | 19,303 | `6bada6b7ac0060f9f92d8653fad60bd3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-05T0000.json` | 19,360 | `f4a2c00e991defb79fc2225f1aa7baee` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-05T1200.json` | 19,291 | `32e082bf9fbf5a8dde00fa890b66dfa1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-06T1200.json` | 19,267 | `63bea921aa975c8acc2ea0cb9ffb669f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-07T1200.json` | 19,171 | `77d81f2a2be2d4add33751fde4c3446f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-08T0000.json` | 19,206 | `c34ae9275ddf6a9c9cc9819913e69a4c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-08T1200.json` | 19,268 | `e2c84b91846da27d4b2fb8f3851ed782` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-09T1200.json` | 19,222 | `794dbe51e8c543e6d2d730fcaf559acc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-10T1200.json` | 19,213 | `a5a49866ea80c49e34ad3521733f8c76` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-11T0000.json` | 19,267 | `d2b7d59cddc62fb5d077daf0e1a7dda3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-11T1200.json` | 19,118 | `83d52e4bdae847671a722d120c0c3c61` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-12T1200.json` | 19,250 | `9ee2804129f485f3f3f29756557204db` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-13T1200.json` | 19,139 | `bcdee6cdbfc0b6b34a835630b5f51630` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-14T0000.json` | 19,157 | `a1779ba8dc43439cc833c19a0f334c64` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-14T1200.json` | 19,091 | `28ba11218bf9d004d4a6c8408f0876ec` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-15T0000.json` | 19,250 | `2675746f418b89cc635e405015513ef5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-15T1200.json` | 19,152 | `30172b68e19ecb4f8569e27dff5f5141` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-16T1200.json` | 19,243 | `86956dcf4533612100e5b3c4675cfe92` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-17T1200.json` | 19,229 | `54bded653bfb270791fb93c7e892089b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-18T0000.json` | 19,180 | `9f2c29d7c3198ed3138a7defe3bd74d7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-18T1200.json` | 19,264 | `46436c3fd333220702a43bf2233b12f9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-19T1200.json` | 19,324 | `1c39ec1ed26209a0a0f007b1e7629be4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-20T1200.json` | 19,257 | `36e0b272210b1eb8973333671a7c7d05` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-21T0000.json` | 19,327 | `725c203b7106f6fce7e16859d019563b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-21T1200.json` | 19,439 | `1969fd9733f0c530d7b5a17ef532deff` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-22T1200.json` | 19,333 | `68cc2bc9498ed0e830ad9a3097ead331` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-23T1200.json` | 19,308 | `6a69ca41e62c10176d5359b1812e4e53` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-24T0000.json` | 19,070 | `f3348f4ffbe154f28f1335c85bc2e546` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-24T1200.json` | 19,249 | `e3a18889108dd95ecbc7465411c6117b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-25T0000.json` | 19,053 | `c409813d006f5ba0ebecee74099c1a08` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-25T1200.json` | 19,101 | `0df02b5ab6f1a0be848d1a2312d6b752` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-26T1200.json` | 19,294 | `fdbc03d167b4557845fb5c968f26f6cc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-27T1200.json` | 19,327 | `aebf92f2ee26af26258555b7ab3b2d62` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-28T0000.json` | 19,345 | `8e956beb77ed3f08a7dc70bcc83648e1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-28T1200.json` | 19,309 | `cc4b0b07af3e5f63400de70f98280979` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-29T1200.json` | 19,267 | `869d4c1deb7d061b0d528d97c10bbecc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-30T1200.json` | 19,429 | `04c00e4e8571ad19ad1b47585a19e0a7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-31T0000.json` | 19,289 | `d8bdd721748cba3e13ccdb8b7fc85cf6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-07-31T1200.json` | 19,440 | `007ee11e6ce8a55568921f32ff2b1d36` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-01T1200.json` | 19,661 | `c5e87c5640ba71054700eda7b3c6bf32` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-02T1200.json` | 19,683 | `c16aebbdcb8a10d127d612245d36e0cd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-03T0000.json` | 19,853 | `15ba8f4fde677cb98c40a473fa99f2cc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-03T1200.json` | 19,687 | `5e923f4d81d9d6cf13dd3c494ecfa889` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-04T0000.json` | 19,614 | `42058396042108e6b5e8924bed3010b9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-04T1200.json` | 19,713 | `10fe665f3cc03ec359311b0f59cc7029` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-05T1200.json` | 19,501 | `680c273c4520ca5307d8c62bfc57715f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-06T1200.json` | 19,486 | `324bb48a9cffa9f21195d3335c50addc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-07T0000.json` | 19,510 | `681defcd4c1acdb2c96668034ccbdae2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-07T1200.json` | 19,488 | `f5093fb203ed50967c5a5dca738e5728` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-08T1200.json` | 19,356 | `24755b65cce387cddffefef32f82f2cf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-09T1200.json` | 19,100 | `7a5dbab373ce9b74c4167218ca713cfc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-10T0000.json` | 19,001 | `3a5e2b3362398294038fbbcd21a922cb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-10T1200.json` | 19,056 | `99114667f1fa6550e0db07f33a5d3805` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-11T1200.json` | 18,966 | `877fcfce46a67c11c155217fb752767f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-12T1200.json` | 19,012 | `61250edd60f88e5a32ce825a2e78257f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-13T0000.json` | 18,998 | `ff4d4602035c790cb6d56741f989fd94` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-13T1200.json` | 19,003 | `5b091aa3b06ec79f4cc7836e335e98c2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-14T0000.json` | 18,989 | `a537d199b0e49595cb25db1ab039bd5a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-14T1200.json` | 18,926 | `9ef3d2363b0ff65aa8cd60d98170f4d9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-15T1200.json` | 18,807 | `3e4e58a2cb5817788e19a4c5714bd3e0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-16T1200.json` | 18,919 | `8187e0fee9a6995b7b7f6eaed522df27` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-17T0000.json` | 19,007 | `9df89df03ad2de07492d1a564e63bf72` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-17T1200.json` | 18,958 | `1ce4fb1e4a8e5ace3eabce8ed8981a8f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-18T1200.json` | 18,862 | `c96c2ebcaeeff619657e8075842584d0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-19T1200.json` | 19,018 | `1d0adaca01fb7074b009f22bfb0845c4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-20T0000.json` | 19,049 | `076a6f220c7a131f0d444cb12c8fbc98` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-20T1200.json` | 19,159 | `78e7ed0eb74791dbf69bab27a68bee49` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-21T1200.json` | 18,966 | `e544fcac7fd1a8ccd63a3e1c573e7f37` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-22T1200.json` | 19,179 | `7c933a30290b8c29f45d91d64c0c5a1b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-23T0000.json` | 19,212 | `9a7b5800c70b01951fdb9d0aa1d00f23` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-23T1200.json` | 19,237 | `3625674938302a427619044c8aee26ad` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-24T0000.json` | 19,230 | `611d971c7a05ca12e5f23e57dcbce571` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-24T1200.json` | 19,239 | `a3ea17871300991f97331d99a4789d6a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-25T1200.json` | 19,307 | `9ff372f81decf3238b8a7bd594777b90` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-26T1200.json` | 19,410 | `8e601268f03b9e62fbf026ad30c7b69d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-27T0000.json` | 19,312 | `db0cbc995ce49fc429fb593e82af6970` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-27T1200.json` | 19,333 | `005176812c0c5192e26a02458b1e55f8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-28T1200.json` | 19,422 | `61bbdaf411c296e03714c3925f1fdb74` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-29T1200.json` | 19,425 | `0c4376c179add0bd6c4f255688bb4c16` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-30T0000.json` | 19,429 | `0058d0a7bd030d2b4d414ba7b1120ec3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-30T1200.json` | 19,495 | `7dcbf521559a8676452cd53570da729b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-08-31T1200.json` | 19,362 | `141d0b096cc31a4341be01b79a8124bb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-01T1200.json` | 19,369 | `73f8b569b6dbf1f75c4a341a3dd0a6db` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-02T0000.json` | 19,359 | `d160ffbec90f15b64ac4f9b45e71437b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-02T1200.json` | 19,331 | `20f3021d582dabf7d5f19a80cabfe173` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-03T0000.json` | 19,437 | `d1efe21bbb6693a6b3b2964eeb5d95d2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-03T1200.json` | 19,446 | `aaeacf1ec1c5db8ec8f9333aa1291325` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-04T1200.json` | 19,428 | `931e4152e49d8efba99b86cdbafdad7e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-05T1200.json` | 19,526 | `6e8fb809d33a33a0b4e1a99dc9a3a3ef` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-06T0000.json` | 19,559 | `863eeb862e152cbd93632d4a93926b55` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-06T1200.json` | 19,460 | `4a9b94e63822276325b10c002c6e5baa` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-07T1200.json` | 19,563 | `683c5280ee34b635b837919033256fc4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-08T1200.json` | 19,543 | `e29e5e4b94509439beb5baa1c469eb1e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-09T0000.json` | 19,334 | `48410e146cca2393b2e260cb7c663659` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-09T1200.json` | 19,310 | `aa58010e0341018e03f169e843f02cf2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-10T1200.json` | 19,212 | `bec65395262e3c5224d438ddc875960a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-11T1200.json` | 19,487 | `ecca9a5f2eb74e2c164e116e8dd8db16` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-12T0000.json` | 19,383 | `84b5038ae70d9fe19e127c468e8b992a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-12T1200.json` | 19,537 | `9547ac57b791e34fb184a3976ddfc2b2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-13T0000.json` | 19,303 | `9c9e2a36a1f22abe38683edeb862d8e3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-13T1200.json` | 19,210 | `edbc4c9d9994a946e67cd88c02d51f43` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-14T1200.json` | 19,254 | `837eb463a44fc405f85255e0196e2ffa` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-15T1200.json` | 19,021 | `6ea819fea55c67238c8d8e2f5060bb86` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-16T0000.json` | 19,091 | `191b346632ba2f5c40095758ef35f4bf` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-16T1200.json` | 18,943 | `65c4f8ec26bf9c8729f1528ae8e5c7b0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-17T1200.json` | 19,181 | `4cd0a945e1b9a080bf40b9fdf50dc68e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-18T1200.json` | 19,315 | `ab0c5963b441d43b2e6ec26999c19568` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-19T0000.json` | 19,357 | `fb3e6c6a90ac25b8d5ee59d69f15cf13` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-19T1200.json` | 19,232 | `c110fc945870cb808ffe21b09e92e3f0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-20T1200.json` | 19,242 | `884dc66932bc54eaca482e87b2500aaa` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-21T1200.json` | 19,350 | `f5a2c457d3ae3c5193b2fa730210a178` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-22T0000.json` | 19,270 | `0b26d5709e1cfb616b011bb7692b564f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-22T1200.json` | 19,225 | `382aa7159e5abffc0c56b33122f7fd42` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-23T0000.json` | 19,241 | `2602ec5f18a1649b85699d64bb8d12ce` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-23T1200.json` | 19,298 | `6c4215649c86843e09e01b7997354b98` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-24T1200.json` | 19,339 | `7ceafc26efebfe7fb835b42aab21d95d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-25T1200.json` | 19,482 | `2ee193a390e9639df3df6eccff10c478` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-26T0000.json` | 19,594 | `a103813e1f2b2a4542ec80cb5f4380b1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-26T1200.json` | 19,471 | `e643a22e4626adf2a6035d66d2903c97` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-27T1200.json` | 19,444 | `fb889f4eb338b4af7f45ec3234e996f1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-28T1200.json` | 19,629 | `72c86c8d4f1f6479b62d2b83840e9522` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-29T0000.json` | 19,583 | `5f5e7cdd2f14aec71530a08833109b76` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-29T1200.json` | 19,692 | `20ee93cbf8499bdd47c24a396dd39b04` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-09-30T1200.json` | 19,636 | `5cd05b99c4628447850f5842a7242c51` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-01T1200.json` | 19,659 | `52c1923513a37e6526baf039230ae124` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-02T0000.json` | 19,814 | `f71135bac965f6bcec59f1c7db794c80` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-02T1200.json` | 19,728 | `8609e14f5729892557e8ee9f07f29ee0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-03T0000.json` | 19,489 | `0d7fa5f63244c2a2c0c88b34d4983635` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-03T1200.json` | 19,653 | `d975f9ad432bb1aaa54d320aff4a80dc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-04T1200.json` | 19,536 | `0062073f574ce3beba3d6d4b64c120dc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-05T1200.json` | 19,406 | `b0c9a8911d35cbe3b17808f0586f512c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-06T0000.json` | 19,325 | `0ccff22e41315a4f3eda2dde5ad83be0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-06T1200.json` | 19,470 | `8943aef6f9ef0df0b23b8b2e788c24ac` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-07T1200.json` | 19,290 | `ea0ffd251611c0fd8f60d1e78d732a7f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-08T1200.json` | 19,067 | `94a9dcded835b633a620bcf37221865b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-09T0000.json` | 19,201 | `ffb5b99a3ed5327439ce08dc094afed6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-09T1200.json` | 19,110 | `8593eac44ddc81ff4eb0cc9984e9a220` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-10T1200.json` | 19,066 | `375b266642267309aaefd3cd37030278` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-11T1200.json` | 19,022 | `bbff211161f9ed2e36e69218fbe0ea22` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-12T0000.json` | 19,006 | `9da33057fd9d39e1f0d92a0282be2625` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-12T1200.json` | 18,921 | `0d683a081f1fc23d63e31140210ddc0c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-13T0000.json` | 18,947 | `6a84041b07d47d076a48f4f251a55304` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-13T1200.json` | 18,944 | `3f010dfcba2ce61416136d60205394e1` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-14T1200.json` | 19,028 | `a5723da35219400275f28794289ed8d3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-15T1200.json` | 19,277 | `5ff6e84c326512cd7c79785cc35ed058` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-16T0000.json` | 19,273 | `17e2c3cbacb1588a6624e4223c48e9f9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-16T1200.json` | 19,303 | `bb755da9f8fc740710ac567548f7a6e7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-17T1200.json` | 19,245 | `44434f1ee29bbac03ecc2655bc593c6b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-18T1200.json` | 19,356 | `af2deb2e3049959b1222cc5a653c249a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-19T0000.json` | 19,277 | `d31ba4e982201e3b07a3b0a695ee36fb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-19T1200.json` | 19,363 | `280b553de96cd6c2c854934b6eb48859` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-20T1200.json` | 19,322 | `d42339467ba936cacbc7a3acc63aefb3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-21T1200.json` | 19,467 | `7702ade1239180776db5f7a5c768476f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-22T0000.json` | 19,486 | `eafdc1a93122da5c2ccc5462605aa8f4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-22T1200.json` | 19,439 | `feb1420725c5d40f8361f248770c02f5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-23T0000.json` | 19,319 | `5d5a13189a616b918d6427e4989bc03f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-23T1200.json` | 19,585 | `03b050ca686024edfbe8de53482fcf3d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-24T1200.json` | 19,333 | `be5c05914124a081494c252f20c3f9ce` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-25T1200.json` | 19,416 | `355884c5d1f1ef8c23b016a94c04be0b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-26T0000.json` | 19,369 | `de24c8c5937ffcaf8da7f10166c915a2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-26T1200.json` | 19,423 | `a20ac0eecaa0f90c8c9c0fb669301f36` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-27T1200.json` | 19,063 | `6ba1bab952a267be5aafac2acb7e62d5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-28T1200.json` | 19,554 | `d0115c2471d8bd1244d358a3ce3ca4ec` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-29T0000.json` | 19,530 | `32176e1f164d54953830d89537c1902a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-29T1200.json` | 19,489 | `1592c1130bb5d0360539fc2d853a3925` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-30T1200.json` | 19,335 | `9a202dda5b17bcdf732666aacb2f6925` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-10-31T1200.json` | 19,317 | `1f7617ae74f7a2125869c372ffd8fa62` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-01T0000.json` | 19,322 | `626818b4bd376cc9b3896e16a53bf058` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-01T1200.json` | 19,181 | `62a26321b168d07dd707f9485f51ff29` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-02T0000.json` | 19,197 | `dffa35c5fd0fa3e1dc51e1837043c51d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-02T1200.json` | 19,225 | `d742985317be43aa63848e8ff3d57cfc` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-03T1200.json` | 19,114 | `0606511afdde414eec82c3c4e00996a9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-04T1200.json` | 18,971 | `af1ae2fb037f418c71c7aacaefa03049` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-05T0000.json` | 19,043 | `397bd4e3357d2569d469d00d861126e8` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-05T1200.json` | 18,976 | `65fb40f9062c10450dd9332a3e784436` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-06T1200.json` | 18,907 | `439042fdce8476b1ff6c03c76bad30e0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-07T1200.json` | 18,914 | `ddec24f76fc900a79dac5551c6a341d0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-08T0000.json` | 18,882 | `06672e070fe2944220af4823f0d55bc6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-08T1200.json` | 18,837 | `d4dcdcb39c814318bfedd722fe158b55` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-09T1200.json` | 18,913 | `c1440a8b28482cac342c7976ce072e82` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-10T1200.json` | 18,876 | `85f5826ece097950bd770d14cc796693` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-11T0000.json` | 18,970 | `2b20593dba0efecd1ba877af06b52c49` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-11T1200.json` | 19,017 | `1aa934b3b350f555be2e2d9b16b4bff6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-12T0000.json` | 18,845 | `214c96cfba5caf08775823554b84e22c` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-12T1200.json` | 18,980 | `df56395461a06f3761515c97bd4b9a37` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-13T1200.json` | 19,141 | `67cac72b06c20aef7077f8eeff878539` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-14T1200.json` | 19,087 | `3346a144d921a4917b70f67166a80e15` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-15T0000.json` | 19,274 | `ad682f9603b37e5628ac3025cbce15fd` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-15T1200.json` | 19,124 | `68930a9b345dbb74d731937036e27bc9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-16T1200.json` | 19,186 | `ef105f0bbdbe81d76f3152edd412d1d5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-17T1200.json` | 19,195 | `cf8841cb3287e09d2df465d55d428a34` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-18T0000.json` | 19,238 | `bffbc384e794fb25e7cc46374aff2705` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-18T1200.json` | 19,289 | `095d6cc868f502257fd5e428eb7ead26` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-19T1200.json` | 19,072 | `eb12474107a176836a84cc72b24b3e0b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-20T1200.json` | 19,183 | `f5870858c341f3637afdfba76da1c0a0` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-21T0000.json` | 19,332 | `91ef6ba984d539fd23ec051d346f1896` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-21T1200.json` | 19,326 | `86145ec1fede352f998a940ba364cb9e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-22T0000.json` | 19,282 | `1f25a6760a0511f35903bcb221b1b616` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-22T1200.json` | 19,289 | `e9152b32ebb8a5cf56129ade98fbca79` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-23T1200.json` | 19,324 | `442859d30c8298e6c26b44f4bbac1441` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-24T1200.json` | 19,346 | `bab6f42f78ed3d872ede4e85bc76f694` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-25T0000.json` | 19,397 | `e0744afe4b87b2948614024164bbbad4` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-25T1200.json` | 19,343 | `cd625cf5977c9127013dd3921de54665` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-26T1200.json` | 19,469 | `c8e3a7826f25679092e7fb4a90aeca84` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-27T1200.json` | 19,388 | `170e2d514f73833674b96208f7e8c8a5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-28T0000.json` | 19,313 | `6dd4aad89917ef3fc9c6d55d63189657` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-28T1200.json` | 19,276 | `017155fd631b369eae62b47b157e9aa2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-29T1200.json` | 19,153 | `7ff03b9328a2a6174b3f787dc7206e3d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-11-30T1200.json` | 19,212 | `7c31a2061ec31126b38ad2d73c290804` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-01T0000.json` | 19,238 | `f4fb5ba8fb5090fd3241155399f41686` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-01T1200.json` | 19,361 | `dd663d3a1e82f5cf83cec56fd7593998` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-02T0000.json` | 19,224 | `d7348ce6e950da88b6c33b5dca5f2d50` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-02T1200.json` | 19,269 | `8498221023dec7e14491f5a6ffc26df7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-03T1200.json` | 19,254 | `817028947ec28023965cbdb9e0fbb1ac` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-04T1200.json` | 19,256 | `d296a852dacfdbbd9566da0224e42655` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-05T0000.json` | 19,403 | `2b655353b0da2e853daa21d3c14c2fac` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-05T1200.json` | 19,418 | `3a0b9d20bfa58408ae5a5db0bb928d31` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-06T1200.json` | 19,524 | `88568cba69b0ecbafbfe755156859a51` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-07T1200.json` | 19,603 | `881d91f8d35efdb94d6c6f2631c5e4ed` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-08T0000.json` | 19,763 | `42b6bfb86e3fd7778a6d4402a2e97510` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-08T1200.json` | 19,558 | `f05ceaa8fd75923a341bf0e8e471455f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-09T1200.json` | 19,711 | `7a7bbfd65abb15993d05cfbdce92508e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-10T1200.json` | 19,638 | `1a91bbbb97d1fc76e867af47518dcba3` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-11T0000.json` | 19,387 | `84bc05da3ea26a464096debf2bed0ab7` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-11T1200.json` | 19,383 | `e5f1e83d7ece3d55ffc82987818953e6` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-12T0000.json` | 19,441 | `fe3cc3d6451ab72c89a57edb9424da26` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-12T1200.json` | 19,406 | `0489eb5654fece4361e61b5264916feb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-13T1200.json` | 19,373 | `4c53c17086a7f67f9f0336318017f228` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-14T1200.json` | 19,152 | `b40366eaf45fcf7ae5364db62a985b4f` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-15T0000.json` | 19,362 | `bb2b52acce28a0e9fc8e78b3e7d951e2` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-15T1200.json` | 19,125 | `2df08514c405663a01eac33235215291` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-16T1200.json` | 19,257 | `b5b0d4520386f52716c2f1a12b28428e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-17T1200.json` | 19,188 | `dfd4a26860c50e561d081025624c943d` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-18T0000.json` | 19,003 | `b9069842b277a9c085d9b3d67a47878e` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-18T1200.json` | 19,283 | `cf618dc825a6892aa961c3c7efbf406b` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-19T1200.json` | 19,095 | `0782b0951c6e05b6dfaeae1df6cd0b88` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-20T1200.json` | 19,316 | `b3c830d4660b266238a647b9f0a20ac5` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-21T0000.json` | 19,060 | `432dfcba9ce5a32e77ac097ceaaf9e8a` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-21T1200.json` | 19,020 | `bf80756ef16302a932c110e126aac2de` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-22T0000.json` | 19,077 | `b1c0fdf3fb529c3fec7173a5b7adc1e9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-22T1200.json` | 19,140 | `922052656854709fd095ac6fd764dbf9` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-23T1200.json` | 19,164 | `eacc43ae48bb5f3b391c4f2a276f27fb` |
| `data/open_meteo/raw/ifs_run_57.5058_-3.0684_2025-12-24T1200.json` | 19,040 | `a3967949050c36456c4050a7cb194a3c` |

</details>

### Part `models`: 19 files, 486,966,614 bytes

| File | Bytes | MD5 |
|---|---|---|
| `models/study/A/A2.pkl` | 82,047,857 | `9d2bb917462916d60a49f5c30186440f` |
| `models/study/A/A_app_without_hill_of_towie.pkl` | 77,372,697 | `5495072c2820974f21f22c45888d39f8` |
| `models/study/A/A_app_without_kelmarsh.pkl` | 73,277,240 | `c320fdfa06e7e9bff565c4501ec4d5c8` |
| `models/study/A/A_app_without_penmanshiel.pkl` | 73,283,168 | `c0cf592a5fad0b62e66b54fdbd6f9140` |
| `models/study/A/A_no_history.pkl` | 82,050,535 | `fa12ee334155437436a9756517421b96` |
| `models/study/B/B2.pt` | 16,432,101 | `84cef614b8e5a3a74f3cd0943b74a96a` |
| `models/study/B/B_app_without_hill_of_towie.pt` | 16,440,247 | `8bcbc084447488e9a49612a381d7dd4c` |
| `models/study/B/B_app_without_kelmarsh.pt` | 16,439,757 | `c7d30f53e57f5fdf69dcff237628113d` |
| `models/study/B/B_app_without_penmanshiel.pt` | 16,440,051 | `89cba6db5ddd46475268e518ab953ef5` |
| `models/study/C/C1.pt` | 227,589 | `295fa8b86ddd92985c57fc0d3d186f99` |
| `models/study/C/C_app_without_hill_of_towie.pt` | 234,211 | `5c59a530b890d64de3bd6bc54afe3bf2` |
| `models/study/C/C_app_without_kelmarsh.pt` | 233,821 | `b6932d41eb2e6f390239dfea150fa8f6` |
| `models/study/C/C_app_without_penmanshiel.pt` | 234,055 | `a9457a42935fea2eb20624f4a73026f0` |
| `models/windfm-tokenizer/README.md` | 192 | `93a8d51666f37341ca355c1a757b620b` |
| `models/windfm-tokenizer/config.json` | 301 | `06f3135cc3822e10e6edd49b42bc3132` |
| `models/windfm-tokenizer/model.safetensors` | 15,842,376 | `cf55bc8cff392fca553f45c2ae6591a5` |
| `models/windfm/README.md` | 191 | `17d37f08d1b9d5edca3ff101e2667a95` |
| `models/windfm/config.json` | 225 | `81e6f92b3bad77fc54c6f7e1603f4a7d` |
| `models/windfm/model.safetensors` | 16,410,000 | `4b879ef1acb6fe4fc919558edada507b` |

### Part `dense`: 48 files, 2,130,173,653 bytes

| File | Bytes | MD5 |
|---|---|---|
| `data/study/processed/predictions/A/confirmation_dense.json` | 192 | `d256b3a12a9dab2f17914204c45b83b1` (not recorded) |
| `data/study/processed/predictions/A/confirmation_dense.parquet` | 133,225,560 | `58f50ddd944712edaac0381e4608bd7e` |
| `data/study/processed/predictions/A/test_dense.json` | 184 | `c8867e286868468f0541bc70bcc7029c` (not recorded) |
| `data/study/processed/predictions/A/test_dense.parquet` | 177,978,669 | `affae4bf7ff9e3e5637ce11497c0d976` |
| `data/study/processed/predictions/A_app/confirmation_dense.json` | 389 | `9c5c828b3bb900eed01011a921b1d329` (not recorded) |
| `data/study/processed/predictions/A_app/confirmation_dense.parquet` | 42,072,879 | `f28a2417035cbb63bd941ece89a06113` |
| `data/study/processed/predictions/A_app/test_dense.json` | 381 | `2208bcf434579607c5c118636d9af36e` (not recorded) |
| `data/study/processed/predictions/A_app/test_dense.parquet` | 72,732,997 | `34e2bfabf89ea64203b28062c2c4b569` |
| `data/study/processed/predictions/A_no_history/confirmation_dense.json` | 219 | `4b3e14dd89258b8170271e42e71d54c1` (not recorded) |
| `data/study/processed/predictions/A_no_history/confirmation_dense.parquet` | 133,412,832 | `052065fd493d0f75d0b01ae31b5bf153` |
| `data/study/processed/predictions/A_no_history/test_dense.json` | 211 | `f6086f54480876fb26e2ff4b0c4f48f8` (not recorded) |
| `data/study/processed/predictions/A_no_history/test_dense.parquet` | 178,443,721 | `db2623ac39fcabefee44c1a83f13b72a` |
| `data/study/processed/predictions/B/confirmation_dense.json` | 334 | `a32410589b5dd10d17e8fd41de3be5da` (not recorded) |
| `data/study/processed/predictions/B/confirmation_dense.parquet` | 111,109,701 | `7365d5d266934c2822df479119ba1182` |
| `data/study/processed/predictions/B/test_dense.json` | 326 | `35992a01ecc5def03486607fc6338c1b` (not recorded) |
| `data/study/processed/predictions/B/test_dense.parquet` | 150,179,130 | `d77eeceef35a656a13ed40a422679b89` |
| `data/study/processed/predictions/B_app/test_dense.json` | 521 | `3bd14640e967534e6d21c79ff288527c` (not recorded) |
| `data/study/processed/predictions/B_app/test_dense.parquet` | 143,540,142 | `2333c0a76d5ea540b8d4550a98aa22b3` |
| `data/study/processed/predictions/C/confirmation_dense.json` | 413 | `9641608e526daf0ab2fc6a71ec34501c` (not recorded) |
| `data/study/processed/predictions/C/confirmation_dense.parquet` | 143,423,007 | `67be3fbb462b5757c66e91d26027c805` |
| `data/study/processed/predictions/C/test_dense.json` | 403 | `4e2717b0982b5f81eb397de56407e36b` (not recorded) |
| `data/study/processed/predictions/C/test_dense.parquet` | 191,351,366 | `315e21850901a261e9d7608507ba674d` |
| `data/study/processed/predictions/C_app/test_dense.json` | 1,035 | `11364512eac69f57f5ffe162b5927898` (not recorded) |
| `data/study/processed/predictions/C_app/test_dense.parquet` | 66,771,561 | `688b76f428fa59e165094524e63c2711` |
| `data/study/processed/predictions/blend/confirmation_dense.json` | 39,238 | `d405225538eadca2103e3f5ad2d5a2b6` (not recorded) |
| `data/study/processed/predictions/blend/confirmation_dense.parquet` | 149,309,543 | `25c8bbbee3cd893255ecc7e573a2016a` |
| `data/study/processed/predictions/blend/test_dense.json` | 82,788 | `bc6107765b3f22b4b437b91eb73feb35` (not recorded) |
| `data/study/processed/predictions/blend/test_dense.parquet` | 198,693,251 | `93853f69986246bcefcc405f5dc9b68e` |
| `data/study/processed/predictions/climatological_distribution/confirmation_dense.json` | 39,260 | `a6db9adb4c997521cc52a237efab899f` (not recorded) |
| `data/study/processed/predictions/climatological_distribution/confirmation_dense.parquet` | 183,276 | `b9c87b33ec333dca736e3d3870464eb1` |
| `data/study/processed/predictions/climatological_distribution/test_dense.json` | 82,810 | `e27b9cd920aa21bc75b4a1e368ae8f18` (not recorded) |
| `data/study/processed/predictions/climatological_distribution/test_dense.parquet` | 243,488 | `a519fd91e310dc784d0ea01b305620a5` |
| `data/study/processed/predictions/climatology/confirmation_dense.json` | 39,244 | `f3a447e302b3c2443b9ac1912f1dc132` (not recorded) |
| `data/study/processed/predictions/climatology/confirmation_dense.parquet` | 183,801 | `92a5f2d0bcd0ebcfbec6924ba94b7919` |
| `data/study/processed/predictions/climatology/test_dense.json` | 82,794 | `ba9777f203ec2c466751b1bb24c485c6` (not recorded) |
| `data/study/processed/predictions/climatology/test_dense.parquet` | 244,379 | `477c647fc0a52d0a9e03589bb080809c` |
| `data/study/processed/predictions/nwp_fitted/confirmation_dense.json` | 39,243 | `ea38db3c90f1a257645b1e3d8ad91e65` (not recorded) |
| `data/study/processed/predictions/nwp_fitted/confirmation_dense.parquet` | 44,111,933 | `56875e6468d48379ada350c3ab4b5388` |
| `data/study/processed/predictions/nwp_fitted/test_dense.json` | 82,793 | `e291940578bc5ad69f401b33acf3998f` (not recorded) |
| `data/study/processed/predictions/nwp_fitted/test_dense.parquet` | 78,485,857 | `807ea9f8bb7ee36f91dfaca75139f159` |
| `data/study/processed/predictions/nwp_library/confirmation_dense.json` | 39,244 | `67a287861595be31a29cb22dd1547f5f` (not recorded) |
| `data/study/processed/predictions/nwp_library/confirmation_dense.parquet` | 40,513,523 | `3cd44854ce0c824fa07a95abd48116f5` |
| `data/study/processed/predictions/nwp_library/test_dense.json` | 82,794 | `f31aadfc72ebac600823c86950a4e597` (not recorded) |
| `data/study/processed/predictions/nwp_library/test_dense.parquet` | 70,344,034 | `163b48a394c1751beff2408debf87ad6` |
| `data/study/processed/predictions/persistence/confirmation_dense.json` | 39,244 | `58b26207cc3d5ed535548e47df09931c` (not recorded) |
| `data/study/processed/predictions/persistence/confirmation_dense.parquet` | 1,222,898 | `186ca336889a9569bc227616da98422d` |
| `data/study/processed/predictions/persistence/test_dense.json` | 82,794 | `579f0f7ad8c3afca358a9081eab7968b` (not recorded) |
| `data/study/processed/predictions/persistence/test_dense.parquet` | 1,659,251 | `dc48ad88c919c063040388d557a0f2a5` |

### Part `validation`: 46 files, 3,601,618,632 bytes

| File | Bytes | MD5 |
|---|---|---|
| `data/study/processed/predictions/A1/validation.json` | 185 | `a1f431158f206816901726cb6414c73c` (not recorded) |
| `data/study/processed/predictions/A1/validation.parquet` | 197,930,952 | `f5bd8be886da6975320d248afc16a59d` |
| `data/study/processed/predictions/A2/validation.json` | 185 | `fc75c1125c8b0547e043d536db7c0455` (not recorded) |
| `data/study/processed/predictions/A2/validation.parquet` | 211,327,413 | `e28cf3dedc7f356b9ad32e4852217ed2` |
| `data/study/processed/predictions/A3/validation.json` | 185 | `e2ad8929af599c53c41ed1e6ffd9e824` (not recorded) |
| `data/study/processed/predictions/A3/validation.parquet` | 188,696,236 | `e9562e3d42928b84d56a1e839f1e5d09` |
| `data/study/processed/predictions/A_app/validation.json` | 445 | `cd5eef45fed36a5148e7181d423ee1bd` (not recorded) |
| `data/study/processed/predictions/A_app/validation.parquet` | 71,264,306 | `b11b80a982c0980b485f54c874ed9736` |
| `data/study/processed/predictions/A_no_history/validation.json` | 211 | `fd13daae177b9ac09ff2a8edb2226900` (not recorded) |
| `data/study/processed/predictions/A_no_history/validation.parquet` | 50,312,600 | `57a52e375e6d2699f48e0118ceea2854` |
| `data/study/processed/predictions/B1/validation.json` | 309 | `27383b8d2025673196ca53b160b90838` (not recorded) |
| `data/study/processed/predictions/B1/validation.parquet` | 193,098,608 | `6aa59ac431e95c1bab3efe6b71ceed8a` |
| `data/study/processed/predictions/B2/validation.json` | 309 | `c43cf9a2545f1a382e725cec5ea71f09` (not recorded) |
| `data/study/processed/predictions/B2/validation.parquet` | 191,086,049 | `2afc2a25af63b18e2511de0a25b07e66` |
| `data/study/processed/predictions/B3/validation.json` | 309 | `82b0754a23816e1f89a36d270b5778a9` (not recorded) |
| `data/study/processed/predictions/B3/validation.parquet` | 191,003,105 | `b450a846191e34cd445d8b491823275b` |
| `data/study/processed/predictions/B_app/validation.json` | 567 | `9e7a68233346db32abafe78b92f4254e` (not recorded) |
| `data/study/processed/predictions/B_app/validation.parquet` | 189,819,147 | `2f4ae2d4f9ff826be76fb5c0e36119ad` |
| `data/study/processed/predictions/B_shuffled_forecast/validation.json` | 393 | `e020eab9f6ba9507a0e9d39da213cfae` (not recorded) |
| `data/study/processed/predictions/B_shuffled_forecast/validation.parquet` | 191,686,199 | `7d52b6faf6947d752d70dd2cae75f3f3` |
| `data/study/processed/predictions/C1/validation.json` | 184 | `04d317e1f6c8615ce158deda57d7a876` (not recorded) |
| `data/study/processed/predictions/C1/validation.parquet` | 238,675,397 | `df62dcdf8ff9bf8d75a67ad89f5e0d50` |
| `data/study/processed/predictions/C2/validation.json` | 184 | `9e089a2ae886d911babf8ed32bcba391` (not recorded) |
| `data/study/processed/predictions/C2/validation.parquet` | 238,287,228 | `5a0bfe2970721e996f8c87643aba3824` |
| `data/study/processed/predictions/C3/validation.json` | 184 | `f58c9fe79de28ac27e7ef9d467831f7b` (not recorded) |
| `data/study/processed/predictions/C3/validation.parquet` | 240,315,728 | `db9d9e2d879856bf28b36030772e3494` |
| `data/study/processed/predictions/C_app/validation.json` | 442 | `cd5f24ba868ab76d29be105d4d44540a` (not recorded) |
| `data/study/processed/predictions/C_app/validation.parquet` | 230,998,890 | `b354cbfa8b75401c619d0a7b2b109663` |
| `data/study/processed/predictions/C_shuffled_forecast/validation.json` | 301 | `a4b0a52677e1e53e7df7589bb5b8ef28` (not recorded) |
| `data/study/processed/predictions/C_shuffled_forecast/validation.parquet` | 237,648,305 | `a164ba7d229d55daff75f19588567c78` |
| `data/study/processed/predictions/C_shuffled_history/validation.json` | 300 | `6758589e44b11e9a56ebe127aaa76604` (not recorded) |
| `data/study/processed/predictions/C_shuffled_history/validation.parquet` | 239,259,814 | `af218e8c464b3c3d909512823e1b848d` |
| `data/study/processed/predictions/blend/validation.json` | 5,408 | `0b2386135b736eb3f9ce6f0517d893aa` (not recorded) |
| `data/study/processed/predictions/blend/validation.parquet` | 250,650,613 | `48281672f0d61aec09db5f4a87cb54dc` |
| `data/study/processed/predictions/climatological_distribution/validation.json` | 5,430 | `d7f483c337f1b600c5c0028fd426b30b` (not recorded) |
| `data/study/processed/predictions/climatological_distribution/validation.parquet` | 367,894 | `a51a80b70af74eba376cf72a4eddaea4` |
| `data/study/processed/predictions/climatology/validation.json` | 5,414 | `da6bd1990c93bc41089e9f1d3e36ec98` (not recorded) |
| `data/study/processed/predictions/climatology/validation.parquet` | 368,698 | `51b50b3897f52adece892f6f446a22ca` |
| `data/study/processed/predictions/nwp_fitted/validation.json` | 5,413 | `958e158df1253c36e40b6aae5be47436` (not recorded) |
| `data/study/processed/predictions/nwp_fitted/validation.parquet` | 17,887,389 | `f8d71802329c703b7de8cb8047086bad` |
| `data/study/processed/predictions/nwp_library/validation.json` | 5,414 | `0be47ce287d454191a0673e97aca10e6` (not recorded) |
| `data/study/processed/predictions/nwp_library/validation.parquet` | 19,052,698 | `4b0f073f3f9b0a8061da81a7a1071eb1` |
| `data/study/processed/predictions/persistence/validation.json` | 5,414 | `4d28cdd842f6b90430cca3ce60a6198f` (not recorded) |
| `data/study/processed/predictions/persistence/validation.parquet` | 2,200,413 | `3a069443117ccdb33ad7a4e72c78ef5f` |
| `data/study/processed/predictions/published_windfm/validation.json` | 305 | `9970954dec493d11215e3a180a7520ab` (not recorded) |
| `data/study/processed/predictions/published_windfm/validation.parquet` | 209,643,459 | `bf6729a992c68dceed4508cfd248cdc3` |

### Part `posthoc`: 84 files, 2,985,172,117 bytes

| File | Bytes | MD5 |
|---|---|---|
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/confirmation.json` | 307 | `1e8b08e7459b17b3f9e3abee6fcfef30` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/confirmation.parquet` | 5,253,884 | `7abe6e8812fcd71c28b33f0509943d67` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/confirmation_dense.json` | 313 | `83401fb84d0914f24c6b22b85174d3dc` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/confirmation_dense.parquet` | 130,066,582 | `dd2434e5435a60efea345242eadb368b` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/test.json` | 299 | `0efb535b2b04117d95cf19ec914ce503` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/test.parquet` | 6,853,081 | `710497eba12fd3ef7eb44fd77be0fba8` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/test_dense.json` | 305 | `9bc38da3e53ea22ed0b090cf2ca30bf4` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed0/test_dense.parquet` | 171,453,110 | `ab47de45b7a1c769f7b160a3e682130e` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/confirmation.json` | 307 | `cb57ed795d33f3e0f5b434b02b0c79fc` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/confirmation.parquet` | 5,250,340 | `ea7a94e5b345ed74334f507a4c1aa956` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/confirmation_dense.json` | 313 | `b7a65ba4237e2acacc3e5b87b36c78f4` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/confirmation_dense.parquet` | 130,328,526 | `a7da5858d70c455048510edc05860493` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/test.json` | 299 | `8cbc874446e43431981fe620177bf077` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/test.parquet` | 6,848,922 | `5ea037fa9d105462f46d2e6dde9ab041` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/test_dense.json` | 305 | `fa62afb2b81818d1f134a197734f9d64` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed1/test_dense.parquet` | 171,681,097 | `a85f7f6561e8c02b843f916406d337e1` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/confirmation.json` | 307 | `67bad5ed4534f651f0331363330e7583` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/confirmation.parquet` | 5,257,107 | `2e97be089c4988a927e06953ad4fb5dd` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/confirmation_dense.json` | 313 | `5f383e432da7c59e94b9ad72a5544f1c` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/confirmation_dense.parquet` | 130,250,317 | `fd4e1f415e1a6e40d294f1dca1e2b3d9` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/test.json` | 299 | `19bf6b5d63cbe1d31bbb908ca5f93ceb` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/test.parquet` | 6,856,021 | `6972f1b185936aee3c52b666613b4660` |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/test_dense.json` | 305 | `5c79b058371f922ebdaa6c21d764466c` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_no_turbine_seed2/test_dense.parquet` | 171,854,545 | `003b180e06f4c01c7083d7e923ce8c0f` |
| `data/study/processed/predictions/S_srv_A2_seed0/confirmation.json` | 279 | `44cdd450dc525c537b5abebf222fe043` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed0/confirmation.parquet` | 5,233,045 | `58e9c7a82449d36e58d8b65cb412edbc` |
| `data/study/processed/predictions/S_srv_A2_seed0/confirmation_dense.json` | 285 | `b12eae8cd5d628203473ab12b4c7106e` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed0/confirmation_dense.parquet` | 133,263,511 | `78001420815f55048edcf4ef6457fd97` |
| `data/study/processed/predictions/S_srv_A2_seed0/test.json` | 271 | `0d7576f9d1a4c554a7a704cd86ce94a6` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed0/test.parquet` | 6,813,414 | `ee842c358c4626922808a2e51f13e92c` |
| `data/study/processed/predictions/S_srv_A2_seed0/test_dense.json` | 277 | `b04e22e8bde6849fbaef4516bedac13a` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed0/test_dense.parquet` | 177,974,470 | `342fd069638b584d7e6de6648a8394ff` |
| `data/study/processed/predictions/S_srv_A2_seed1/confirmation.json` | 279 | `d3ed0cf1523a7659622d5cfa32bdadaa` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed1/confirmation.parquet` | 5,226,637 | `a13384e028db2cfb3453f1c14fb6d588` |
| `data/study/processed/predictions/S_srv_A2_seed1/confirmation_dense.json` | 285 | `27dd8f63ba79dcc776e9253e6a02f086` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed1/confirmation_dense.parquet` | 133,194,027 | `172a7ee0994fef4aaef968ef8836761d` |
| `data/study/processed/predictions/S_srv_A2_seed1/test.json` | 271 | `def33bd6af4c316531ae6e016b1d2084` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed1/test.parquet` | 6,802,826 | `3069d1bdffeb931305edbd6c5236cc45` |
| `data/study/processed/predictions/S_srv_A2_seed1/test_dense.json` | 277 | `0c328baf6e7e513a50ecb1eba79843f4` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed1/test_dense.parquet` | 177,797,554 | `b9200872a2ea45c6a8b27033d4f46a3c` |
| `data/study/processed/predictions/S_srv_A2_seed2/confirmation.json` | 279 | `ba53b7d5f42fc25a0ab9f58e556986bc` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed2/confirmation.parquet` | 5,225,710 | `cb2a40f5fdcb4ba89452ff1fa09ee0e1` |
| `data/study/processed/predictions/S_srv_A2_seed2/confirmation_dense.json` | 285 | `6e9615fbc21c0e6eda8f9fe5d48fa518` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed2/confirmation_dense.parquet` | 133,128,417 | `70fe9addc1f5b4472cee0812c70cb66b` |
| `data/study/processed/predictions/S_srv_A2_seed2/test.json` | 271 | `24ae83558bc159ac51b073912e12ed88` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed2/test.parquet` | 6,803,124 | `c537e5804d775c46c8ae5c6924cb71ce` |
| `data/study/processed/predictions/S_srv_A2_seed2/test_dense.json` | 277 | `ba79d8f072cff368827764ec60334fd7` (not recorded) |
| `data/study/processed/predictions/S_srv_A2_seed2/test_dense.parquet` | 177,842,487 | `af345132924fc344a23265232d107dcb` |
| `data/study/processed/predictions/S_srv_B2_seed0/confirmation.json` | 278 | `c8a38c6d039097e055f36e85d3534733` (not recorded) |
| `data/study/processed/predictions/S_srv_B2_seed0/confirmation.parquet` | 4,600,735 | `9774d91f2aa20c5bc7f5a99a8eeb1e5c` |
| `data/study/processed/predictions/S_srv_B2_seed0/test.json` | 270 | `de4e4c72ce5313600d5b524b254d6989` (not recorded) |
| `data/study/processed/predictions/S_srv_B2_seed0/test.parquet` | 6,030,211 | `f8636d7b8173817efebbf4472731afd8` |
| `data/study/processed/predictions/S_srv_B2_seed1/confirmation.json` | 278 | `2199c334b5c40bbcb39248df90512f83` (not recorded) |
| `data/study/processed/predictions/S_srv_B2_seed1/confirmation.parquet` | 4,605,900 | `cb7f493644aae334fa55c1db016396fe` |
| `data/study/processed/predictions/S_srv_B2_seed1/test.json` | 270 | `b2ea8f671e0cd6dc06dd04616bb90dad` (not recorded) |
| `data/study/processed/predictions/S_srv_B2_seed1/test.parquet` | 6,033,290 | `823e66647f81f2638765c6691635a9ff` |
| `data/study/processed/predictions/S_srv_B2_seed2/confirmation.json` | 278 | `075414cd36c209a679e268388c741fdd` (not recorded) |
| `data/study/processed/predictions/S_srv_B2_seed2/confirmation.parquet` | 4,599,647 | `151b62a247ff0b088538ab279bac5a07` |
| `data/study/processed/predictions/S_srv_B2_seed2/test.json` | 270 | `f79c78f93b4970b71f75e8c1742bd20b` (not recorded) |
| `data/study/processed/predictions/S_srv_B2_seed2/test.parquet` | 6,028,253 | `2550f8c1339d473b0f28ec18f03e03d4` |
| `data/study/processed/predictions/S_srv_C1_seed0/confirmation.json` | 278 | `cb15b1a6484613f5cb286c44334ba198` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed0/confirmation.parquet` | 5,634,840 | `c7c62d4903e897680dfbe6505d7feb5e` |
| `data/study/processed/predictions/S_srv_C1_seed0/confirmation_dense.json` | 284 | `b32354331792732b447c36d3261fa41d` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed0/confirmation_dense.parquet` | 143,516,295 | `96c207041dcc089c4f239cf8ca2c1812` |
| `data/study/processed/predictions/S_srv_C1_seed0/test.json` | 270 | `68abd10db1e50b0b7519674cd575fc50` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed0/test.parquet` | 7,324,943 | `f7edcde9fc78eb4cae0292908fdc4555` |
| `data/study/processed/predictions/S_srv_C1_seed0/test_dense.json` | 276 | `7ca0310b80fb9fc38d470da928f0e330` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed0/test_dense.parquet` | 191,067,614 | `db49a4c4f982b2126b2ed776cddae091` |
| `data/study/processed/predictions/S_srv_C1_seed1/confirmation.json` | 278 | `3d41b95f934be57dba7ff8ff1c261171` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed1/confirmation.parquet` | 5,642,562 | `10fa179f5e80eb892f7aa656d6d73cf4` |
| `data/study/processed/predictions/S_srv_C1_seed1/confirmation_dense.json` | 284 | `48032e8a2a643134abb3572a76741c2b` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed1/confirmation_dense.parquet` | 143,532,599 | `007c63c1f9717984e5d8267d1ee69a71` |
| `data/study/processed/predictions/S_srv_C1_seed1/test.json` | 270 | `7ba3e617528d690d9b9e0fad175ef816` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed1/test.parquet` | 7,295,611 | `9d00a155970828c065f3edc21f2fe37c` |
| `data/study/processed/predictions/S_srv_C1_seed1/test_dense.json` | 276 | `d8e9b1f7943f3e2305f339e42d76b0ef` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed1/test_dense.parquet` | 190,320,408 | `ebda1308be86d81a4dd4df56d535bede` |
| `data/study/processed/predictions/S_srv_C1_seed2/confirmation.json` | 278 | `e563ef99e0bbd885cb5f87dc033e5fef` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed2/confirmation.parquet` | 5,603,403 | `21afad1e6055730f3b62b92d6a8b309d` |
| `data/study/processed/predictions/S_srv_C1_seed2/confirmation_dense.json` | 284 | `0af9c4840e60b16d82397313488ce0eb` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed2/confirmation_dense.parquet` | 143,315,831 | `f4caee48d3865f6a05ee4370924ded30` |
| `data/study/processed/predictions/S_srv_C1_seed2/test.json` | 270 | `b0ea2c2f324c632a42edc073e80a0b4e` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed2/test.parquet` | 7,328,441 | `2e241e4aeff645de6dc97716d57e5e1f` |
| `data/study/processed/predictions/S_srv_C1_seed2/test_dense.json` | 276 | `738faf764b3b577cffab203277e6727b` (not recorded) |
| `data/study/processed/predictions/S_srv_C1_seed2/test_dense.parquet` | 191,420,804 | `58532c880ff373b8866476d17b1bf100` |

### Part `posthoc2`: 258 files, 13,957,586,404 bytes

| File | Bytes | MD5 |
|---|---|---|
| `data/study/processed/predictions/S_r2_A2_issued/confirmation.json` | 279 | `a4d3cdfd22cf274dffed4ea1b505892d` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_issued/confirmation.parquet` | 5,279,101 | `c2af2e089250756da068367eb05e981d` |
| `data/study/processed/predictions/S_r2_A2_issued/confirmation_dense.json` | 285 | `f3a79d87a1675793a8a0d4f05e28b81f` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_issued/confirmation_dense.parquet` | 133,927,035 | `55b2ddd89eaa397bd909f3db8af43350` |
| `data/study/processed/predictions/S_r2_A2_mixed/confirmation.json` | 277 | `0cfc42a5e5e6f1294c3f6b04617677a5` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_mixed/confirmation.parquet` | 5,234,445 | `2b7d77048084e8ae16998701d65e565a` |
| `data/study/processed/predictions/S_r2_A2_mixed/confirmation_dense.json` | 283 | `8e02abbcf3da4f95806f8e08090ae159` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_mixed/confirmation_dense.parquet` | 133,090,868 | `5f3dba0bf026548de1fff4f6229c7504` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/confirmation.json` | 305 | `02a8d3f0d1302567976d06242f617db4` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/confirmation.parquet` | 5,253,132 | `3a5102d20438453a64a4b27de0784c31` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/confirmation_dense.json` | 311 | `122a5213b8741496b915467a6017f1f0` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/confirmation_dense.parquet` | 130,788,400 | `a1e0304a7149e87ee2f95ad89937264a` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/test.json` | 297 | `59c344b8b2a24a36a1225b63d4bc4cdd` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/test.parquet` | 6,846,573 | `94b8971d542faef8d464606c47e50d1d` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/test_dense.json` | 303 | `ca71beec6d6702023ee9ba48e6516462` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/test_dense.parquet` | 172,611,427 | `a9426283d48bec6362adcad30b2eb940` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/validation.json` | 303 | `f3f17d0b648e7afa4533e53f1348a6b0` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed0/validation.parquet` | 217,881,175 | `07ccf53b658f7d266cd6cb1593de932e` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/confirmation.json` | 305 | `51a11ff0fa3f9a758cd4b167f03b0f3a` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/confirmation.parquet` | 5,251,918 | `84e526aa2f78c8e9385964c18a3096ed` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/confirmation_dense.json` | 311 | `3a8e219daac3b9801f16a3a052b2a632` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/confirmation_dense.parquet` | 130,827,942 | `d7c17b99b9d135dc4ff41e0e193ecd98` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/test.json` | 297 | `29212959ea82f65694970e31995b09fb` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/test.parquet` | 6,849,405 | `0afaa3e13a3b80e7151b737f47deab66` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/test_dense.json` | 303 | `fa8c2c4c25d1db667008814b5fc1235f` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/test_dense.parquet` | 172,806,123 | `97e511d159b7e5d85952afabc1987c92` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/validation.json` | 303 | `6d22c620fe2beecece999e82006bd3a0` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed1/validation.parquet` | 218,272,194 | `a78e02b471a3cb95cd9fc66ca4d4e8e3` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/confirmation.json` | 305 | `0303a63a60d09813567de48a3cb4dded` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/confirmation.parquet` | 5,253,625 | `8fb3c63b50d3268ae2c73d0a7668694c` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/confirmation_dense.json` | 311 | `a86cc082fdfe2751aac8e8243988c9a0` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/confirmation_dense.parquet` | 130,672,799 | `679437d88eb0f88a9578b284df2170e6` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/test.json` | 297 | `a84ce6f0bbbd64179ef2c89b626f6603` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/test.parquet` | 6,852,664 | `5c102d2d6955792f72ed38601a2790d3` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/test_dense.json` | 303 | `b582dbe30fdcace052060e858ecf29de` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/test_dense.parquet` | 172,477,224 | `2282e1f49108e61c1f8b8f4915d04aae` |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/validation.json` | 303 | `e399289ad85cd155e943ab40fa31021b` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_no_turbine_seed2/validation.parquet` | 217,416,983 | `f2b637609b9ca29d58d6e49a4c91165d` |
| `data/study/processed/predictions/S_r2_A2_seed0/confirmation.json` | 277 | `c53b5044eae74e17361be80ee8cad2aa` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed0/confirmation.parquet` | 5,226,909 | `094398faf29f5b4bb2f9a20cb77f8361` |
| `data/study/processed/predictions/S_r2_A2_seed0/confirmation_dense.json` | 283 | `5236399cae8013e040e0b443b0156fe4` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed0/confirmation_dense.parquet` | 133,154,747 | `1066b3bd48344c504b2c3e2a9ad2cfd4` |
| `data/study/processed/predictions/S_r2_A2_seed0/test.json` | 269 | `7e60f3ec37ec95c485be12dfaca82383` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed0/test.parquet` | 6,806,021 | `b23317bcf85682bd8e00dcda9accfdfb` |
| `data/study/processed/predictions/S_r2_A2_seed0/test_dense.json` | 275 | `48b68c347fa16b22bf9f9906bf49a368` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed0/test_dense.parquet` | 177,842,066 | `c595307ed84f7db196a1c9c3629b8986` |
| `data/study/processed/predictions/S_r2_A2_seed0/validation.json` | 275 | `26ef24f387e2d9cfeafc56a25ef05b19` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed0/validation.parquet` | 203,598,742 | `d1b0b9fbf1de05f4d4bcb7b681f5d82a` |
| `data/study/processed/predictions/S_r2_A2_seed1/confirmation.json` | 277 | `5b6894c16e899c51070c5393b2d078e0` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed1/confirmation.parquet` | 5,231,061 | `18dbea81180d5d472e5f42a68e7f3c8c` |
| `data/study/processed/predictions/S_r2_A2_seed1/confirmation_dense.json` | 283 | `86d06e4a05bb0057b7a61c9d19b00d54` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed1/confirmation_dense.parquet` | 133,233,646 | `76438ec2c8e135ec3a902fa9a0726c56` |
| `data/study/processed/predictions/S_r2_A2_seed1/test.json` | 269 | `6a0401f7f2ca0fb4d17e500607555e5e` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed1/test.parquet` | 6,814,098 | `ebef977833f8808d989c231cae4c5c38` |
| `data/study/processed/predictions/S_r2_A2_seed1/test_dense.json` | 275 | `59e1f2988cca2264ad14dece18b1ba7f` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed1/test_dense.parquet` | 177,910,676 | `ee16c1b629010466c7653cd094e9c122` |
| `data/study/processed/predictions/S_r2_A2_seed1/validation.json` | 275 | `0902089cab5072a25c1bc0f0a7340eaa` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed1/validation.parquet` | 205,513,496 | `06283c26da98336093307ebb3876c4f6` |
| `data/study/processed/predictions/S_r2_A2_seed2/confirmation.json` | 277 | `d32392dce41d6243bb55d8c52019a0b8` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed2/confirmation.parquet` | 5,229,901 | `2c5e0e5d25e67a59adc92675f907248d` |
| `data/study/processed/predictions/S_r2_A2_seed2/confirmation_dense.json` | 283 | `81767850e492d457acc78ff91bf5da87` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed2/confirmation_dense.parquet` | 133,195,452 | `1fd725b5edc2298be2f2536c12e7c9bb` |
| `data/study/processed/predictions/S_r2_A2_seed2/test.json` | 269 | `f255b3b6c6e28da7776e89ad9053479e` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed2/test.parquet` | 6,814,558 | `96cceb15ffe5cfc2bacba342dc12ef76` |
| `data/study/processed/predictions/S_r2_A2_seed2/test_dense.json` | 275 | `03b4d66207df3d6eb1b597c9fc74f3c9` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed2/test_dense.parquet` | 177,990,739 | `3b17cdc6f46aff3aa692ebbc7d77bdee` |
| `data/study/processed/predictions/S_r2_A2_seed2/validation.json` | 275 | `058750dcf240e13048398720e9dffe52` (not recorded) |
| `data/study/processed/predictions/S_r2_A2_seed2/validation.parquet` | 202,324,699 | `9622d9519cfb70d1b195b7c733fee268` |
| `data/study/processed/predictions/S_r2_B2_issued/confirmation.json` | 278 | `9f34691b6e7b688a9a957b341345c1cd` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_issued/confirmation.parquet` | 4,631,401 | `afa1abc90574de29e78a1631d500392a` |
| `data/study/processed/predictions/S_r2_B2_issued/confirmation_dense.json` | 284 | `b0e0301a76f645afd8b16887551e8f6b` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_issued/confirmation_dense.parquet` | 112,553,300 | `8476abfb76fffcec37171c293b1f687b` |
| `data/study/processed/predictions/S_r2_B2_mixed/confirmation.json` | 276 | `aa4c2e966b4374b9f93d34f3e8529c6d` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_mixed/confirmation.parquet` | 4,654,021 | `4cf408b1d51ef855043c4ed3a5748a5d` |
| `data/study/processed/predictions/S_r2_B2_mixed/confirmation_dense.json` | 282 | `23b479bf9f6b1c9d94b80385bc44464b` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_mixed/confirmation_dense.parquet` | 112,253,936 | `1dd5b7e794ff2ac50881623135500d4f` |
| `data/study/processed/predictions/S_r2_B2_seed0/confirmation.json` | 276 | `5aa920359e2a41d8c3f1231d1e07d73c` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed0/confirmation.parquet` | 4,612,091 | `6f6f205d7dc458b61a99d145342dbcf5` |
| `data/study/processed/predictions/S_r2_B2_seed0/confirmation_dense.json` | 282 | `0d4f61d00117bee6081b68a00ff2b849` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed0/confirmation_dense.parquet` | 111,258,640 | `8d9e11d0e1f4fd0c6153bdc95150aa9f` |
| `data/study/processed/predictions/S_r2_B2_seed0/test.json` | 268 | `481b96447224578e7d8cb29d40098ced` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed0/test.parquet` | 6,041,127 | `ff67980b9e4a073174921b9bdca233c7` |
| `data/study/processed/predictions/S_r2_B2_seed0/test_dense.json` | 274 | `02cf73ed60730f585935901365e342c9` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed0/test_dense.parquet` | 150,190,799 | `6a821fe3765801c68075edd226e502c3` |
| `data/study/processed/predictions/S_r2_B2_seed0/validation.json` | 274 | `d0a2d77d4f42cb53bad6f0f43d70ac86` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed0/validation.parquet` | 191,400,257 | `c98b714ac9ee5449b63398d4b77abb1a` |
| `data/study/processed/predictions/S_r2_B2_seed1/confirmation.json` | 276 | `4687334db6605cad77b368018188878b` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed1/confirmation.parquet` | 4,615,014 | `0b8907ab94544e57e3c2f342467bac08` |
| `data/study/processed/predictions/S_r2_B2_seed1/confirmation_dense.json` | 282 | `4efce9c693863160d49e2d05f38161aa` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed1/confirmation_dense.parquet` | 111,331,714 | `4bb89def5f183f07898768f8ee5024a5` |
| `data/study/processed/predictions/S_r2_B2_seed1/test.json` | 268 | `8b779c464d2482ee9c9ffed13bab4980` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed1/test.parquet` | 6,045,430 | `dc8a007bae8e65eb241f354f7506a738` |
| `data/study/processed/predictions/S_r2_B2_seed1/test_dense.json` | 274 | `22578cb6f879f7beaf7561c6dd05401a` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed1/test_dense.parquet` | 150,361,794 | `c65d6e503c0a0c66c0c3016c97c114a3` |
| `data/study/processed/predictions/S_r2_B2_seed1/validation.json` | 274 | `71443c426f1aeee3dd5a66ea359d2cbe` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed1/validation.parquet` | 191,633,016 | `9bfee74f54d20cbc9689f2b984ecd6e8` |
| `data/study/processed/predictions/S_r2_B2_seed2/confirmation.json` | 276 | `6bc0a90588354e93d37ca4987f11818b` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed2/confirmation.parquet` | 4,598,857 | `422ec9a2dbe01985ecdd38e0d2b621d3` |
| `data/study/processed/predictions/S_r2_B2_seed2/confirmation_dense.json` | 282 | `67453145a171e78e051ca8910bd61038` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed2/confirmation_dense.parquet` | 111,027,955 | `2c610f60ab743be5e15981e7aa7c035b` |
| `data/study/processed/predictions/S_r2_B2_seed2/test.json` | 268 | `0453ffd4d3790444b7f95ff6f56f5b88` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed2/test.parquet` | 6,026,252 | `010cfc5f3e833c8f64ac15d9df874cab` |
| `data/study/processed/predictions/S_r2_B2_seed2/test_dense.json` | 274 | `c3f1aceeb7502d93931c5834c295a795` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed2/test_dense.parquet` | 150,148,847 | `a35949df75a6765af51721cbdae53636` |
| `data/study/processed/predictions/S_r2_B2_seed2/validation.json` | 274 | `0600f152adb27078831c2d264d73a207` (not recorded) |
| `data/study/processed/predictions/S_r2_B2_seed2/validation.parquet` | 191,181,531 | `bdfda81a9a9f8d8f34e35e73069e4b44` |
| `data/study/processed/predictions/S_r2_C1_issued/confirmation.json` | 278 | `e2672c3333d21b672baeaa0e3224f9e4` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_issued/confirmation.parquet` | 5,353,350 | `2d8ea5be3b320ff6fe67ab6b6166b822` |
| `data/study/processed/predictions/S_r2_C1_issued/confirmation_dense.json` | 284 | `4f39c9ba6260aba1ad9c101e0882d8b5` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_issued/confirmation_dense.parquet` | 137,100,705 | `54d827d391932245fce4315caa4bd35a` |
| `data/study/processed/predictions/S_r2_C1_mixed/confirmation.json` | 276 | `94b3aed65d9d0f15218aab3dec0e3528` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_mixed/confirmation.parquet` | 5,653,530 | `6e4cad305e16be7e676896a39280bece` |
| `data/study/processed/predictions/S_r2_C1_mixed/confirmation_dense.json` | 282 | `621f80de53abb06154e59a7278d6163e` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_mixed/confirmation_dense.parquet` | 142,665,041 | `6c6aa3dbf8aca13f1ba7106369d2e26c` |
| `data/study/processed/predictions/S_r2_C1_seed0/confirmation.json` | 276 | `4036b78d0921aee4742affb23e93ee59` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed0/confirmation.parquet` | 5,603,977 | `3a6ac01ac3efad674389c09289f5c177` |
| `data/study/processed/predictions/S_r2_C1_seed0/confirmation_dense.json` | 282 | `2deaccfaa2e57cfd8b485216a157ab6a` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed0/confirmation_dense.parquet` | 142,878,291 | `8074df7ef840c3e85952bcf5d838f7b3` |
| `data/study/processed/predictions/S_r2_C1_seed0/test.json` | 268 | `29a4983981d4d818f83155aa3a3a2004` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed0/test.parquet` | 7,257,790 | `b4d23d95fe78306d11a46cdd8a337b5b` |
| `data/study/processed/predictions/S_r2_C1_seed0/test_dense.json` | 274 | `8ef54ca1724efacde336ab450f27570e` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed0/test_dense.parquet` | 189,762,245 | `c55c365ffda27905a0fb531be9414295` |
| `data/study/processed/predictions/S_r2_C1_seed0/validation.json` | 274 | `59ad9dd7d5122a40641a4b2c5adc2671` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed0/validation.parquet` | 237,921,644 | `df60daac47bdbdc389cce2742935894e` |
| `data/study/processed/predictions/S_r2_C1_seed1/confirmation.json` | 276 | `350912dd01cb263b12f99c4e59bf6396` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed1/confirmation.parquet` | 5,616,454 | `3cbfbec322600088a5f385cfe0075f66` |
| `data/study/processed/predictions/S_r2_C1_seed1/confirmation_dense.json` | 282 | `7e516d5caa18579a5f0e401a594dd77f` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed1/confirmation_dense.parquet` | 142,726,253 | `c240459c7c3098bf03ab922ad0083930` |
| `data/study/processed/predictions/S_r2_C1_seed1/test.json` | 268 | `fc39ce1f922dc73814a5f82849bcd513` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed1/test.parquet` | 7,258,728 | `ff0ad4be40e011f254fe325545fd969c` |
| `data/study/processed/predictions/S_r2_C1_seed1/test_dense.json` | 274 | `7b6240917639ef0150bba3059c3d8f04` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed1/test_dense.parquet` | 189,610,504 | `d64b77b79354ff7367b3eba24ac4da46` |
| `data/study/processed/predictions/S_r2_C1_seed1/validation.json` | 274 | `e685841a9ca960d62e0e319446b312a4` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed1/validation.parquet` | 238,332,775 | `39902b14716d9fd0c7e9a934a8edd86b` |
| `data/study/processed/predictions/S_r2_C1_seed2/confirmation.json` | 276 | `42cfbac93e035b3595f5fc503248c805` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed2/confirmation.parquet` | 5,619,009 | `33d796c91fd53748da2890990fa34ce7` |
| `data/study/processed/predictions/S_r2_C1_seed2/confirmation_dense.json` | 282 | `c7eaf9c7ae4bdacf0d49dff85b7453fb` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed2/confirmation_dense.parquet` | 143,183,213 | `0606a10d264531e1d0cbba0b3843d1f1` |
| `data/study/processed/predictions/S_r2_C1_seed2/test.json` | 268 | `53b75734f5fa36d01357d94c8757ad8b` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed2/test.parquet` | 7,278,466 | `b083df17ef9d6de27d19e804b394a64a` |
| `data/study/processed/predictions/S_r2_C1_seed2/test_dense.json` | 274 | `c5ff27d342c5dfdf22b11317d40f2be0` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed2/test_dense.parquet` | 190,193,918 | `7be0abb3999d0f45ed796cec2164cd3f` |
| `data/study/processed/predictions/S_r2_C1_seed2/validation.json` | 274 | `f06227201ab9cd47ceda9ec3c641378d` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_seed2/validation.parquet` | 238,191,357 | `12b0288f8a8b79ae317c699d6abef21e` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/confirmation.json` | 295 | `26576ec7f526121fa5239e32f9232b32` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/confirmation.parquet` | 5,564,787 | `da598bfe92de08464e8944b88614ca94` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/confirmation_dense.json` | 301 | `4b134252c46e991e63d0dcade3ce35d6` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/confirmation_dense.parquet` | 142,031,683 | `635398ff13b88ae932a82541e3bcefdf` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/test.json` | 287 | `7fc60ff73a51dcea3035be7fce2f39b4` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/test.parquet` | 7,268,238 | `6cfb376ad3802b7a619864a0a39ea090` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/test_dense.json` | 293 | `d6fb9d674cecbe53198a3680041d32ce` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/test_dense.parquet` | 189,922,153 | `c95b4216d2d4b19e1d5391018147ca39` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/validation.json` | 293 | `521ea6d5751dfd03db6ec73c4504808c` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed0/validation.parquet` | 238,951,730 | `d4dddb9b36acd2af7d2b2afec514c9b5` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/confirmation.json` | 295 | `54e8851400c398c6a71a313d075a4007` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/confirmation.parquet` | 5,617,646 | `e5a7397646f57d375820d9d62eb2a4c5` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/confirmation_dense.json` | 301 | `2ef17614f0b2a5a185896b23391d696c` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/confirmation_dense.parquet` | 142,282,360 | `a2917cbaed965f483c8acd650892bd47` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/test.json` | 287 | `d21da5c1ac2b8ae35de53a6fd7b18e47` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/test.parquet` | 7,317,173 | `c102dcb0ca6af5990c6d1c2673914574` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/test_dense.json` | 293 | `16801c83c812874b70d12fff9ff1c085` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/test_dense.parquet` | 189,991,407 | `3ea7a095fdceb1eae422f4fd23c33fd0` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/validation.json` | 293 | `c8a96eee3487f699dc9f9dee577c261b` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed1/validation.parquet` | 239,696,985 | `55ee1c603754d446b009b54b6c845897` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/confirmation.json` | 295 | `55c9ca1f0b665879657be4d7911f0326` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/confirmation.parquet` | 5,561,959 | `a0aa6085d2d1f43d3043412627d5fc0d` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/confirmation_dense.json` | 301 | `c7bbb3a5d8597f74d0baff5e4fa046a7` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/confirmation_dense.parquet` | 141,434,976 | `da9264190074dedd6c8d95c7a44bc15e` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/test.json` | 287 | `36a094e81122c6b5436ba0011c2c3513` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/test.parquet` | 7,286,415 | `585c993994b3bb5df9e942273fc46a50` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/test_dense.json` | 293 | `27a5fd13ffcad9d4741c911ce29db151` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/test_dense.parquet` | 189,686,451 | `ec060c7bab01604ed7102a469d52b843` |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/validation.json` | 293 | `2dd252b0516ba0f1563b5b54580c5e72` (not recorded) |
| `data/study/processed/predictions/S_r2_C1_turbine_seed2/validation.parquet` | 239,104,891 | `59381a81a827028031158aa2c1dcfa7b` |
| `data/study/processed/predictions/S_r2_T_B2_mae/confirmation.json` | 545 | `17f1621418e3acb527476a8f030d6e34` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_mae/confirmation.parquet` | 4,698,303 | `18ee921c336426e167aaf611dd8f0522` |
| `data/study/processed/predictions/S_r2_T_B2_mae/test.json` | 537 | `5774143065448b5bd2bdb833ded63559` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_mae/test.parquet` | 6,115,423 | `fc2ceb5448c91c8e9a83816fe863f5ee` |
| `data/study/processed/predictions/S_r2_T_B2_mae/validation.json` | 543 | `7298b61cb887fd20203b2eadda05dcdc` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_mae/validation.parquet` | 193,102,364 | `f7f2ac45f8196760163fb0da4b928b05` |
| `data/study/processed/predictions/S_r2_T_B2_mean/confirmation.json` | 546 | `de3a9555bbc002bda69d887bece38c91` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_mean/confirmation.parquet` | 5,084,498 | `e91f8a904d87890f84e2d49c3f6faf2e` |
| `data/study/processed/predictions/S_r2_T_B2_mean/test.json` | 538 | `ea93031e274bed799f1c9c578188ef98` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_mean/test.parquet` | 6,673,815 | `8e466aebef5e7668caeb8f9d68f5d853` |
| `data/study/processed/predictions/S_r2_T_B2_mean/validation.json` | 544 | `115c0edad0f77cce1dc1be1f08df27b1` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_mean/validation.parquet` | 211,945,772 | `1c1573af09e39e48edd7fa254604ed0c` |
| `data/study/processed/predictions/S_r2_T_B2_median/confirmation.json` | 548 | `a2c914b19f65593860ec05e0744cc94e` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_median/confirmation.parquet` | 4,599,575 | `abf07f85e6c603ddc0698856925ebae0` |
| `data/study/processed/predictions/S_r2_T_B2_median/test.json` | 540 | `e79623869957cd2ebf2158bb380a4c80` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_median/test.parquet` | 6,026,566 | `dfa7dd5285b11ef1213a1ddf4ffe0e12` |
| `data/study/processed/predictions/S_r2_T_B2_median/validation.json` | 546 | `02b83529a3f978003c7045fa9a8e5002` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_median/validation.parquet` | 191,103,354 | `37b9f5eb593165e57264aab422a014bd` |
| `data/study/processed/predictions/S_r2_T_B2_rmse/confirmation.json` | 546 | `d3744bcdc54d8cb8f09366a6fd42045c` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_rmse/confirmation.parquet` | 4,819,827 | `ff1022ce9cf53d04c6fbf0db36f543a9` |
| `data/study/processed/predictions/S_r2_T_B2_rmse/test.json` | 538 | `d74741df94520630bf88ea2a66751283` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_rmse/test.parquet` | 6,298,469 | `9ce18e41a92101a2ffc8dce51046a06a` |
| `data/study/processed/predictions/S_r2_T_B2_rmse/validation.json` | 544 | `89b8bb5d76f915943523c4f781433763` (not recorded) |
| `data/study/processed/predictions/S_r2_T_B2_rmse/validation.parquet` | 197,857,914 | `57737401b7ebd05b9c5dc6e2e32c11c0` |
| `data/study/processed/predictions/S_r2_T_pub_mae/confirmation.json` | 484 | `d9bf72a47f749ee065527d43bcda392f` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_mae/confirmation.parquet` | 5,160,935 | `0f97fbb7215b1910a9c00f4ac3c2889e` |
| `data/study/processed/predictions/S_r2_T_pub_mae/test.json` | 476 | `8204708b6541ec5c1ea9fdb624428439` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_mae/test.parquet` | 6,798,436 | `8b16c6430338d3d1a52e0d82de2a3d00` |
| `data/study/processed/predictions/S_r2_T_pub_mae/validation.json` | 482 | `6620910e42059c6b82f319a12b31e21a` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_mae/validation.parquet` | 208,814,857 | `cc2d26e6e9cbccc6cfadad91e19ecd13` |
| `data/study/processed/predictions/S_r2_T_pub_mean/confirmation.json` | 485 | `57f281079598a5c1493ba5eee337d553` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_mean/confirmation.parquet` | 5,355,059 | `f6a84bad84e5337f8a69f7edeba5b504` |
| `data/study/processed/predictions/S_r2_T_pub_mean/test.json` | 477 | `1f8d974c7bffdf9426a768e7636a8455` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_mean/test.parquet` | 7,043,118 | `8685531da980c19ac1627478ac266b4b` |
| `data/study/processed/predictions/S_r2_T_pub_mean/validation.json` | 483 | `f10b5b90bb0c5f51459bb3a4bbe8b801` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_mean/validation.parquet` | 217,311,194 | `e5637354616c7c6d874b1bab1d00f146` |
| `data/study/processed/predictions/S_r2_T_pub_median/confirmation.json` | 487 | `68ffcb402846284f1fb897371e734fdb` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_median/confirmation.parquet` | 5,198,721 | `3d8ff045f9a2d1fbf63b98a9a126f92c` |
| `data/study/processed/predictions/S_r2_T_pub_median/test.json` | 479 | `b94381dce233b7a49873d9f2089edaa7` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_median/test.parquet` | 6,837,887 | `fe27b69a8c0c643f334f41244274710b` |
| `data/study/processed/predictions/S_r2_T_pub_median/validation.json` | 485 | `b82e767d3175af7583d7e2dced7d3609` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_median/validation.parquet` | 209,659,984 | `65b4731c66ffde5f5af801b02005626d` |
| `data/study/processed/predictions/S_r2_T_pub_rmse/confirmation.json` | 485 | `2aa8fabd73bdb3a1cca94eb5ce0c7417` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_rmse/confirmation.parquet` | 5,158,161 | `c1a164d4bbc705f533abb1bdfe1eaaff` |
| `data/study/processed/predictions/S_r2_T_pub_rmse/test.json` | 477 | `ba61bd129fc05bdf1a87b1bd5f662c7f` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_rmse/test.parquet` | 6,796,099 | `3ec9b1a3f4910952256c65c8ada75b0d` |
| `data/study/processed/predictions/S_r2_T_pub_rmse/validation.json` | 483 | `d03aac0b7ba82829e40014c4121395eb` (not recorded) |
| `data/study/processed/predictions/S_r2_T_pub_rmse/validation.parquet` | 207,927,671 | `2d641ddeab603e6fbb8302ac0b076518` |
| `data/study/processed/predictions/S_r2_fixed_A2_no_turbine_seed0/validation.json` | 331 | `2fd5a47850a9d794e033142ddac244c0` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_A2_no_turbine_seed0/validation.parquet` | 216,413,858 | `cc8b703efbe25d86d0d96cbfc6748c1f` |
| `data/study/processed/predictions/S_r2_fixed_A2_no_turbine_seed1/validation.json` | 331 | `55d0a8dffbd4127ccea94a8078347ae7` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_A2_no_turbine_seed1/validation.parquet` | 215,990,115 | `0b9434b6f947796408af681703bc2b72` |
| `data/study/processed/predictions/S_r2_fixed_A2_no_turbine_seed2/validation.json` | 331 | `dbe269c65bb39abc7bc0520b9e30a192` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_A2_no_turbine_seed2/validation.parquet` | 216,862,178 | `b44bceb471e8d8a58517ff442a473b8d` |
| `data/study/processed/predictions/S_r2_fixed_A2_seed0/validation.json` | 303 | `c3e7f48c1016a7653f87876315a459a5` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_A2_seed0/validation.parquet` | 211,444,548 | `ca6aff9b33519ad78b97e8f348d0baea` |
| `data/study/processed/predictions/S_r2_fixed_A2_seed1/validation.json` | 303 | `0733e6c9285ff242a3cdadb49226a097` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_A2_seed1/validation.parquet` | 208,092,010 | `d6e14cf38afc042e34ed05ec464cccd2` |
| `data/study/processed/predictions/S_r2_fixed_A2_seed2/validation.json` | 303 | `e0601fa97793f483f433c479a39cd728` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_A2_seed2/validation.parquet` | 207,562,096 | `74846caca32939255fdb5441d7aa0bb1` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed0/confirmation_dense.json` | 310 | `00b196e9be597f877ab356865db14412` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed0/confirmation_dense.parquet` | 111,200,293 | `f92cd6db2fde5e5b8556bede7868c057` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed0/test_dense.json` | 302 | `36fe80fff43734d15111309ee9a85424` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed0/test_dense.parquet` | 150,244,429 | `06608577f06b0338a15e1d715c47c4a2` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed0/validation.json` | 302 | `68a5461629bb0b6312850253cffa1e36` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed0/validation.parquet` | 191,143,193 | `addd1251f1961291393f128c9a0700da` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed1/confirmation_dense.json` | 310 | `42416e5b96f17928b0284cea8eb6a9da` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed1/confirmation_dense.parquet` | 111,270,724 | `6ce37200fe897ac42b2c0b274cceeabc` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed1/test_dense.json` | 302 | `1c872032c904ac4c45d644347b1cc9fc` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed1/test_dense.parquet` | 150,458,656 | `b460a6be5612fa5338484af9b6806d02` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed1/validation.json` | 302 | `6bc63ca99f498b2ba03cc43c0c9fd8e6` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed1/validation.parquet` | 191,207,937 | `36905dc2488ec5b88e3b582353d2313d` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed2/confirmation_dense.json` | 310 | `1e870b9b0f1fb2c2aa24a3ce59775e02` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed2/confirmation_dense.parquet` | 111,095,760 | `c1c630e8ab8e6ba4e460b5b9c8f9f09e` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed2/test_dense.json` | 302 | `389bd504950b6ff51dba72e5821935ee` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed2/test_dense.parquet` | 150,298,990 | `922331748c65cf632f7d422dd7e7b730` |
| `data/study/processed/predictions/S_r2_fixed_B2_seed2/validation.json` | 302 | `3a7abce9b8799a632cdcdf24203e2203` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_B2_seed2/validation.parquet` | 191,129,035 | `bff0dbf222ac169d4fcb7d5d87c8d96a` |
| `data/study/processed/predictions/S_r2_fixed_C1_seed0/validation.json` | 302 | `0eed4edf816e05fb0e54b3f5962861b4` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_C1_seed0/validation.parquet` | 238,573,494 | `429fb0e56ad3786f9d7c02aad1a9c496` |
| `data/study/processed/predictions/S_r2_fixed_C1_seed1/validation.json` | 302 | `9be6050d74c39aef37974dd2f45a1615` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_C1_seed1/validation.parquet` | 238,625,869 | `e0018d8ca0eda9e5bd99e79e3999a562` |
| `data/study/processed/predictions/S_r2_fixed_C1_seed2/validation.json` | 302 | `5393c656cac28911af80aafcad56f25d` (not recorded) |
| `data/study/processed/predictions/S_r2_fixed_C1_seed2/validation.parquet` | 238,570,730 | `091fe44ec30634f9aef23ad980d8e1e4` |

<!-- build_archive: end -->
