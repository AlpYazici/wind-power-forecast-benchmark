#!/usr/bin/env python3
"""Post hoc, added after the one scoring: how far the fine-token head of the
published WindFM differs between its full-sequence forward pass and its
sampling path, on the published weights.

Not part of the protocol's plan of the one scoring. Reads the published
weights, the window index and the hourly SCADA of 2023; runs on the CPU and
stores no prediction.

In the released code (WindFM/ submodule) the fine token of an hour is
predicted from the transformer's output and the embedding of the hour's
coarse token by a cross-attention with rotary position embedding.
WindFM.forward, the full-sequence forward pass, gives the cross-attention one
query per position, so queries and keys are rotated by position;
auto_regressive_inference, the sampler, calls WindFM.decode_s2 with one
query, for which the rotation is built for a single position and rotates
nothing. At the last position both attend to the same keys (the causal mask
of training mode removes only later ones), so they differ in the rotation
alone.

1. Small model. A randomly initialised small WindFM with dropout off: the
   coarse logits of both paths, the fine logits at the last position, the
   fine logits when the sampling path is given the whole sequence of coarse
   tokens (so its query is rotated by position as in the forward pass), and
   in training mode whether a single query reads keys other than the first.
2. Published weights. Every 2023 validation window of the study: the 240
   hours before the origin, normalised by their own mean and standard
   deviation and clipped as WindFMPredictor does, and the first forecast
   hour, tokenised together (the tokenizer's encoder is causal, which is
   checked). With the true coarse token of that hour given, the two paths'
   fine-token distributions at the last position are compared: negative
   log-likelihood of the true fine token, Kullback-Leibler divergence of the
   sampling path from the forward pass, agreement of their most likely fine
   token, and the largest coarse-logit difference. The mean NLL difference
   has a naive standard error and a block-bootstrap 95% interval (14-day
   blocks of origins drawn separately per farm, 2,000 resamples, seed 0),
   since windows of one turbine overlap and turbines share weather.

What this does not measure: the cost in forecast error, and which path the
published weights were trained through (no training script is released).

Writes outputs/study/posthoc/windfm_fine_head.json.

Usage (from the repository root):
    python scripts/posthoc_windfm_fine_head.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT, PROJECT_ROOT / "WindFM"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from model.windfm import WindFM, WindFMTokenizer, calc_time_stamps  # noqa: E402
from src.data import study  # noqa: E402
from src.data.scada import WINDFM_FEATURES  # noqa: E402
from src.models.windfm_wrapper import CLIP  # noqa: E402
from src.study import posthoc, predictions  # noqa: E402

OUT = study.OUTPUT_DIR / "posthoc" / "windfm_fine_head.json"
MODEL, TOKENIZER = PROJECT_ROOT / "models" / "windfm", PROJECT_ROOT / "models" / "windfm-tokenizer"
SEED, BATCH, RESAMPLES, BLOCK_HOURS = 0, 64, 2000, 336
CONTEXT = study.LOOKBACK_HOURS


def two_paths(model, s1, s2, stamp, s1_next):
    """Coarse and fine logits at the last position: full-sequence forward pass (F) and sampling path (D).
    s1, s2: input tokens (B, L); s1_next: the coarse token of the hour after each position (B, L)."""
    f1, f2 = model(s1, s2, stamp, use_teacher_forcing=True, s1_targets=s1_next)
    d1, context = model.decode_s1(s1, s2, stamp)
    d2 = model.decode_s2(context, s1_next[:, -1:])
    return f1[:, -1], f2[:, -1], d1[:, -1], d2[:, -1], context


def small_model() -> dict:
    torch.manual_seed(SEED)
    m = WindFM(s1_bits=4, s2_bits=4, n_layers=2, d_model=32, n_heads=4, ff_dim=64, ffn_dropout_p=0.0,
               attn_dropout_p=0.0, resid_dropout_p=0.0, token_dropout_p=0.0, learn_te=True)
    b, n = 3, 20
    s1, s2, nxt = (torch.randint(0, 16, (b, n)) for _ in range(3))
    stamp = torch.zeros(b, n, 5)
    stamp[..., 1] = torch.arange(n) % 24
    stamp[..., 3] = stamp[..., 4] = 1
    out = {}
    for mode in ("eval", "train"):
        getattr(m, mode)()
        with torch.no_grad():
            f1, f2, d1, d2, context = two_paths(m, s1, s2, stamp, nxt)
            rotated = m.decode_s2(context, nxt)[:, -1]  # one query per position, as in the forward pass
        out[mode] = {"coarse_max_abs_diff": float((f1 - d1).abs().max()),
                     "fine_max_abs_diff": float((f2 - d2).abs().max()),
                     "fine_logit_sd": float(f2.std()),
                     "fine_max_abs_diff_sampling_path_with_rotation": float((f2 - rotated).abs().max())}
    m.train()
    with torch.no_grad():
        _, context = m.decode_s1(s1, s2, stamp)
        changed = context.clone()
        changed[:, 1:-1] += 1.0  # every key but the first and the last (the last enters through the residual)
        a, c = m.decode_s2(context, nxt[:, -1:])[:, -1], m.decode_s2(changed, nxt[:, -1:])[:, -1]
    out["train"]["single_query_change_when_keys_1_to_L-2_change"] = float((a - c).abs().max())
    m.eval()
    with torch.no_grad():
        a, c = m.decode_s2(context, nxt[:, -1:])[:, -1], m.decode_s2(changed, nxt[:, -1:])[:, -1]
    out["eval"]["single_query_change_when_keys_1_to_L-2_change"] = float((a - c).abs().max())
    return out


def window_arrays(windows: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Normalised inputs (n, CONTEXT + 1, 6) and time stamps (n, CONTEXT + 1, 5) of every window."""
    xs, stamps = [], []
    for farm, g in windows.groupby("farm", sort=False):
        hourly = {t: h.set_index("time").sort_index() for t, h in study.read_hourly(farm).groupby("TurbID")}
        for turbine, origin in zip(g["turbine"], g["origin"]):
            rows = hourly[turbine].loc[origin - pd.Timedelta(hours=CONTEXT): origin]
            if len(rows) != CONTEXT + 1:
                raise ValueError(f"{farm} {turbine} {origin}: not {CONTEXT + 1} consecutive hours")
            x = rows[WINDFM_FEATURES].to_numpy(np.float32)
            mean, sd = x[:CONTEXT].mean(axis=0), x[:CONTEXT].std(axis=0)
            xs.append(np.clip((x - mean) / (sd + 1e-6), -CLIP, CLIP))
            stamps.append(calc_time_stamps(pd.Series(rows.index.tz_localize(None))).to_numpy(np.float32))
    return np.stack(xs), np.stack(stamps)


def published(windows: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    torch.manual_seed(SEED)
    tokenizer = WindFMTokenizer.from_pretrained(str(TOKENIZER)).eval()
    model = WindFM.from_pretrained(str(MODEL)).eval()
    x, stamp = (torch.from_numpy(a) for a in window_arrays(windows))
    rows = []
    causal_max_diff = 0
    with torch.no_grad():
        for i in range(0, len(x), BATCH):
            sl = slice(i, i + BATCH)
            t1, t2 = tokenizer.encode(x[sl], half=True)
            c1, c2 = tokenizer.encode(x[sl, :CONTEXT], half=True)
            causal_max_diff = max(causal_max_diff, int((t1[:, :CONTEXT] != c1).sum() + (t2[:, :CONTEXT] != c2).sum()))
            f1, f2, d1, d2, _ = two_paths(model, t1[:, :CONTEXT], t2[:, :CONTEXT], stamp[sl, :CONTEXT], t1[:, 1:])
            lf, ld = F.log_softmax(f2, -1), F.log_softmax(d2, -1)
            y = t2[:, CONTEXT:CONTEXT + 1]
            rows.append(pd.DataFrame({
                "nll_forward": -lf.gather(1, y)[:, 0].numpy(), "nll_sampling": -ld.gather(1, y)[:, 0].numpy(),
                "kl_forward_sampling": (lf.exp() * (lf - ld)).sum(-1).numpy(),
                "top1_agrees": (f2.argmax(-1) == d2.argmax(-1)).numpy(),
                "coarse_max_abs_diff": (f1 - d1).abs().max(-1).values.numpy()}))
    per_window = pd.concat(rows, ignore_index=True)
    per_window[["farm", "origin"]] = windows[["farm", "origin"]].to_numpy()
    facts = {"windows_differing_tokens_when_encoded_without_the_forecast_hour": causal_max_diff,
             "fine_vocabulary": int(2 ** model.s2_bits), "model_in_training_mode": bool(model.training),
             "parameters": int(sum(p.numel() for p in model.parameters()))}
    return facts, per_window


def block_interval(per_window: pd.DataFrame) -> list[float]:
    """95% interval of the mean NLL difference, 14-day blocks of origins resampled per farm."""
    rng = np.random.default_rng(SEED)
    start = study.SPLITS["validation"][0]
    diff = (per_window["nll_sampling"] - per_window["nll_forward"]).to_numpy()
    groups = []
    for _, g in per_window.groupby("farm", sort=False):
        block = ((pd.to_datetime(g["origin"]) - start) // pd.Timedelta(hours=BLOCK_HOURS)).to_numpy()
        groups.append([diff[g.index[block == b]] for b in np.unique(block)])
    means = []
    for _ in range(RESAMPLES):
        drawn = [np.concatenate([blocks[j] for j in rng.integers(0, len(blocks), len(blocks))]) for blocks in groups]
        means.append(np.concatenate(drawn).mean())
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def summary(per_window: pd.DataFrame) -> dict:
    diff = per_window["nll_sampling"] - per_window["nll_forward"]
    return {"windows": int(len(per_window)),
            "nll_forward": float(per_window["nll_forward"].mean()),
            "nll_sampling": float(per_window["nll_sampling"].mean()),
            "nll_difference_sampling_minus_forward": float(diff.mean()),
            "relative_difference": float(diff.mean() / per_window["nll_forward"].mean()),
            "kl_forward_sampling_mean": float(per_window["kl_forward_sampling"].mean()),
            "kl_forward_sampling_median": float(per_window["kl_forward_sampling"].median()),
            "top1_agreement": float(per_window["top1_agrees"].mean()),
            "coarse_max_abs_diff": float(per_window["coarse_max_abs_diff"].max())}


def main() -> None:
    torch.set_num_threads(8)
    windows = predictions.scored_windows("validation")
    facts, per_window = published(windows)
    diff = per_window["nll_sampling"] - per_window["nll_forward"]
    result = {
        **study.provenance("scripts/posthoc_windfm_fine_head.py",
                           [study.WINDOWS_PATH, *sorted(MODEL.glob("*")), *sorted(TOKENIZER.glob("*"))], []),
        "post_hoc": True,
        "what": " ".join(__doc__.split("\n\n")[0].split()),
        "windfm_code": "WindFM/ submodule at commit f0fc5ec",
        "device": "cpu", "torch": torch.__version__,
        "small_model": small_model(),
        "published": {**facts, **summary(per_window),
                      "naive_standard_error": float(diff.std(ddof=1) / np.sqrt(len(diff))),
                      "block_bootstrap_ci95": block_interval(per_window),
                      "uniform_nll": float(np.log(facts["fine_vocabulary"])),
                      "by_farm": {f: summary(g) for f, g in per_window.groupby("farm", sort=False)}},
        "units": "negative log-likelihood and divergence in nats; agreement as a share of windows",
    }
    posthoc.write(OUT, result)
    p = result["published"]
    print(f"wrote {OUT.relative_to(PROJECT_ROOT)}: NLL forward {p['nll_forward']:.4f}, sampling {p['nll_sampling']:.4f}, "
          f"difference {p['nll_difference_sampling_minus_forward']:+.4f} {p['block_bootstrap_ci95']}, "
          f"KL {p['kl_forward_sampling_mean']:.4f}, top-1 {p['top1_agreement']:.3f}")


if __name__ == "__main__":
    main()
