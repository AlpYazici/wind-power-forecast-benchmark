#!/usr/bin/env python3
"""Post hoc, added after the one scoring: the error that WindFM's tokens alone leave, with no
forecasting model.

Not part of the protocol's plan of the one scoring. Reads the window index, the hourly SCADA and
the published tokenizer (models/windfm-tokenizer/), on the CPU with 2 threads; writes nothing
but its own record.

Design B and the published WindFM forecast tokens, and the forecast is the tokenizer's decoding
of them. Even tokens predicted without error would leave the error of encoding and decoding.
For a sample of the 2023 validation windows (SAMPLE_PER_FARM per farm, drawn with seed 0; the
whole set takes too long on two threads), the measured series of the 240 h before the origin and
of the 168 forecast hours, in WindFM's six channels, is normalised as design B normalises it
(scripts/study_design_b.py: each window's history mean and standard deviation), clipped to
+/- 5 and turned into coarse and fine tokens (src/study/windfm_b.py tokens), decoded again
(the tokenizer's decode of all 408 hours, as B's sampler decodes) and taken back to MW; the power
is clipped to [0, rated] as B's forecasts are. Reported: MAE and RMSE of the decoded power
against the measured power, % of rated power, over the history hours and over forecast hours
1-24 and 1-168, per farm and as the farm average; the same for the clipping alone (normalised,
clipped and taken back without tokens); the share of forecast-hour power values beyond the
clip; and, for scale, B2's and A2's stored validation MAE.

Writes outputs/study/posthoc/tokenizer.json.

Usage (from the repository root):
    python scripts/posthoc_tokenizer.py
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT, PROJECT_ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_design_b as B  # noqa: E402
from src.data import study  # noqa: E402
from src.study import features, posthoc, predictions  # noqa: E402
from src.study import windfm_b as wb  # noqa: E402

OUT = posthoc.POSTHOC_DIR / "tokenizer.json"
THREADS = 2
SEED = 0
SAMPLE_PER_FARM = 300
DECODE_CHUNK = 100
C, H = study.LOOKBACK_HOURS, study.HORIZON_HOURS
SPANS = {"history_hours": slice(0, C), "forecast_hours_1_24": slice(C, C + 24), "forecast_hours_1_168": slice(C, C + H)}


def sample(windows, per_farm: int | None, seed: int = SEED):
    """*per_farm* windows of each farm drawn without replacement (all if None), in index order."""
    if per_farm is None:
        return windows
    rng = np.random.default_rng(seed)
    keep = np.concatenate([rng.choice(np.flatnonzero((windows["farm"] == f).to_numpy()),
                                      min(per_farm, int((windows["farm"] == f).sum())), replace=False)
                           for f in windows["farm"].unique()])
    return windows.iloc[np.sort(keep)].reset_index(drop=True)


def errors(power: np.ndarray, truth: np.ndarray, windows) -> dict:
    """MAE and RMSE (% of rated) of power against truth (n, hours) over each span, per farm and farm average."""
    out = {}
    for name, span in SPANS.items():
        entry = {"mae": {}, "rmse": {}}
        for f in windows["farm"].unique():
            rows = (windows["farm"] == f).to_numpy()
            err = (power[rows, span] - truth[rows, span]) / study.FARMS[f]["rated_mw"]
            entry["mae"][f] = 100 * float(np.abs(err).mean())
            entry["rmse"][f] = 100 * float(np.sqrt((err ** 2).mean()))
        for k in entry:
            entry[k]["farm_average"] = float(np.mean(list(entry[k].values())))
        out[name] = entry
    return out


def round_trip(windows) -> dict:
    hist = B.history(windows, "full")
    s = features.window_scada(windows, "target", wb.FEATURES)
    series = np.concatenate([hist, np.stack([s[c] for c in wb.FEATURES], axis=2)], axis=1)
    mean, std = B.scaling(hist)
    x = B.normalise(series, mean, std)
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None]
    truth = series[..., wb.POWER]

    def to_mw(z: np.ndarray) -> np.ndarray:
        return np.clip(z * (std[:, None, wb.POWER] + wb.EPS) + mean[:, None, wb.POWER], 0.0, rated)

    tokenizer = B.load_tokenizer("cpu")
    s1, s2 = wb.tokens(tokenizer, torch.from_numpy(x))
    with torch.no_grad():
        z = torch.cat([tokenizer.decode([s1[i:i + DECODE_CHUNK], s2[i:i + DECODE_CHUNK]], half=True)
                       for i in range(0, len(s1), DECODE_CHUNK)]).numpy()
    beyond = np.abs(x[:, C:, wb.POWER]) > wb.CLIP
    return {"tokens": errors(to_mw(z[..., wb.POWER]), truth, windows),
            "clipping_only": errors(to_mw(np.clip(x[..., wb.POWER], -wb.CLIP, wb.CLIP)), truth, windows),
            "share_of_forecast_hour_power_beyond_clip": float(beyond.mean())}


def main() -> None:
    torch.set_num_threads(THREADS)
    started = time.time()
    windows = sample(predictions.scored_windows("validation"), SAMPLE_PER_FARM)
    result_rt = round_trip(windows)
    stored = json.loads((study.OUTPUT_DIR / "scores_validation.json").read_text())["errors_pct_rated"]
    tokenizer_files = sorted(B.PUBLISHED_TOKENIZER.glob("*"))
    result = {
        **study.provenance("scripts/posthoc_tokenizer.py",
                           [study.WINDOWS_PATH, study.OUTPUT_DIR / "scores_validation.json", *tokenizer_files], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "windows": {"split": "validation", "per_farm": SAMPLE_PER_FARM, "seed": SEED,
                    "by_farm": {f: int((windows["farm"] == f).sum()) for f in windows["farm"].unique()},
                    "of": {f: int(n) for f, n in predictions.scored_windows("validation")["farm"].value_counts()
                           .sort_index().items()}},
        "device": "cpu", "threads": THREADS, "torch": torch.__version__,
        "round_trip": result_rt,
        "for_scale_stored_validation": {m: {k: stored[k][h][m]["farm_average"] for k in ("mae", "rmse")
                                            for h in ("24",)} | {"mae168": stored["mae"]["168"][m]["farm_average"]}
                                        for m in ("A2", "B2", "C1")},
        "seconds": round(time.time() - started),
        "units": "MAE and RMSE in % of rated power; RMSE pooled over the windows and hours of a farm",
    }
    posthoc.write(OUT, result)
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)} ({result['seconds']} s)")
    for name, e in result_rt["tokens"].items():
        print(name, {k: {f: round(v, 2) for f, v in e[k].items()} for k in e})


if __name__ == "__main__":
    main()
