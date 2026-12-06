"""Design C's model code (docs/study_protocol.md): a small transformer trained
from scratch that outputs 19 quantiles of a correction to the forecast through
a power curve, its pinball loss, training loop and output handling. Pure
torch and numpy; the inputs are built in scripts/study_design_c.py.

Model. The 240 h of history before the origin, cut into patches of
PATCH_HOURS consecutive hours, each patch one token (a linear map of its
hours' values plus a learned position), pass through a transformer encoder.
Each of the 168 forecast hours is one query token (a linear map of that
hour's forecast values plus a learned position, so the lead time is the
position). A transformer decoder lets the queries attend to each other (every
forecast hour is known at the origin, so no causal mask) and to the encoded
history. A linear head maps each query to 19 values, the quantiles 5%, ...,
95% of the residual (measured power - forecast through the curve) / rated
power. The head starts at zero, so an untrained model forecasts the curve.
Pre-norm layers (norm_first) with a final LayerNorm in encoder and decoder.

The target never enters forward(); history and queries are the only inputs.
"""

import math
import time

import numpy as np
import torch
import torch.nn as nn

from src.study.predictions import QUANTILES

HISTORY_HOURS, FORECAST_HOURS = 240, 168
PATCH_HOURS = 6
CLIP = 5.0  # scaled inputs are clipped to +/- CLIP


class TransformerC(nn.Module):
    def __init__(self, n_history: int, n_query: int, d_model: int, n_heads: int, encoder_layers: int,
                 decoder_layers: int, ff_dim: int, dropout: float, patch_hours: int = PATCH_HOURS):
        super().__init__()
        if HISTORY_HOURS % patch_hours:
            raise ValueError(f"{HISTORY_HOURS} h of history do not split into patches of {patch_hours} h")
        self.patch_hours = patch_hours
        self.history_in = nn.Linear(n_history * patch_hours, d_model)
        self.history_pos = nn.Parameter(0.02 * torch.randn(HISTORY_HOURS // patch_hours, d_model))
        self.query_in = nn.Linear(n_query, d_model)
        self.query_pos = nn.Parameter(0.02 * torch.randn(FORECAST_HOURS, d_model))
        kw = {"dim_feedforward": ff_dim, "dropout": dropout, "batch_first": True, "norm_first": True}
        self.encoder = nn.TransformerEncoder(nn.TransformerEncoderLayer(d_model, n_heads, **kw), encoder_layers,
                                             norm=nn.LayerNorm(d_model), enable_nested_tensor=False)
        self.decoder = nn.TransformerDecoder(nn.TransformerDecoderLayer(d_model, n_heads, **kw), decoder_layers,
                                             norm=nn.LayerNorm(d_model))
        self.head = nn.Linear(d_model, len(QUANTILES))
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)

    def forward(self, history: torch.Tensor, query: torch.Tensor) -> torch.Tensor:
        """history (b, 240, k_h) and query (b, 168, k_q), scaled -> residual quantiles (b, 168, 19)."""
        b, hours, k = history.shape
        patches = history.reshape(b, hours // self.patch_hours, self.patch_hours * k)
        memory = self.encoder(self.history_in(patches) + self.history_pos)
        return self.head(self.decoder(self.query_in(query) + self.query_pos, memory))


def n_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def pinball(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    """Mean pinball loss of *pred* (..., 19) against *target* (...) over the 19 levels."""
    q = torch.as_tensor(QUANTILES, dtype=pred.dtype, device=pred.device)
    diff = target[..., None] - pred
    return torch.maximum(q * diff, (q - 1) * diff).mean()


def build(n_history: int, n_query: int, config: dict) -> TransformerC:
    return TransformerC(n_history, n_query, config["d_model"], config["n_heads"], config["encoder_layers"],
                        config["decoder_layers"], config["ff_dim"], config["dropout"], config["patch_hours"])


def fit(history: np.ndarray, query: np.ndarray, target: np.ndarray, config: dict, seed: int = 0,
        log=print) -> tuple[TransformerC, dict, list[dict]]:
    """Train a model of *config* on scaled *history* (n, 240, k_h), *query*
    (n, 168, k_q) and residual *target* (n, 168): AdamW, the learning rate
    warmed up linearly over config["warmup_steps"] and decayed to 0 on a
    cosine, gradient norm clipped, windows in a new random order each epoch.
    Initialisation, order and dropout follow torch seeded with *seed*.
    Returns the model (eval mode), run facts and the state after each epoch."""
    started = time.time()
    torch.manual_seed(seed)
    h, q, y = (torch.from_numpy(np.ascontiguousarray(a, dtype=np.float32)) for a in (history, query, target))
    model = build(h.shape[2], q.shape[2], config).train()
    opt = torch.optim.AdamW(model.parameters(), lr=config["learning_rate"], weight_decay=config["weight_decay"])
    n, size = len(y), config["batch_windows"]
    per_epoch = math.ceil(n / size)
    total, warmup = per_epoch * config["epochs"], config["warmup_steps"]

    def factor(step: int) -> float:
        if step < warmup:
            return (step + 1) / warmup
        return 0.5 * (1 + math.cos(math.pi * (step - warmup) / max(1, total - warmup)))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, factor)
    order = torch.Generator().manual_seed(seed)
    losses, snapshots = [], []
    for epoch in range(config["epochs"]):
        perm = torch.randperm(n, generator=order)
        for b in range(per_epoch):
            idx = perm[b * size:(b + 1) * size]
            loss = pinball(model(h[idx], q[idx]), y[idx])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), config["grad_clip_norm"])
            opt.step()
            sched.step()
            losses.append(loss.item())
            step = epoch * per_epoch + b + 1
            if step % 200 == 0 or step == total:
                log(f"  step {step}/{total}: loss {np.mean(losses[-200:]):.5f}, {time.time() - started:.0f} s")
        snapshots.append({k: v.detach().clone() for k, v in model.state_dict().items()})
    model.eval()
    arr = np.array(losses)
    return model, {"train_windows": n, "steps": total, "parameters": n_parameters(model),
                   "seconds": round(time.time() - started),
                   "train_loss_by_epoch": [float(arr[e * per_epoch:(e + 1) * per_epoch].mean())
                                           for e in range(config["epochs"])],
                   "loss": "mean pinball loss of the residual / rated over the 19 levels, dropout on, "
                           "averaged over the epoch's steps"}, snapshots


def predict_residuals(model: TransformerC, history: np.ndarray, query: np.ndarray, batch: int = 256) -> np.ndarray:
    """Residual quantiles (n, 168, 19), as the model outputs them (unsorted)."""
    model.eval()
    out = np.empty((len(history), FORECAST_HOURS, len(QUANTILES)), dtype=np.float64)
    with torch.no_grad():
        for i in range(0, len(history), batch):
            h, q = (torch.from_numpy(np.ascontiguousarray(a[i:i + batch], dtype=np.float32)) for a in (history, query))
            out[i:i + batch] = model(h, q).numpy()
    return out


def mean_loss(model: TransformerC, history: np.ndarray, query: np.ndarray, target: np.ndarray) -> float:
    """The training loss (mean pinball over the 19 levels) in eval mode."""
    pred = torch.from_numpy(predict_residuals(model, history, query))
    return float(pinball(pred, torch.from_numpy(np.asarray(target, dtype=np.float64))))


def to_power(residuals: np.ndarray, baseline: np.ndarray, rated: np.ndarray) -> tuple[np.ndarray, dict]:
    """Quantiles in MW (n, 168, 19) from residual quantiles and the *baseline*
    (n, 168; the forecast through the curve / rated): baseline + residual,
    crossing quantiles sorted, then clipped to [0, 1] and multiplied by
    *rated* (n,). Also how often they crossed or left [0, rated]."""
    raw = np.asarray(baseline, dtype=np.float64)[:, :, None] + residuals
    crossing = (np.diff(raw, axis=2) < 0).any(axis=2)
    values = np.clip(np.sort(raw, axis=2), 0.0, 1.0) * np.asarray(rated, dtype=np.float64)[:, None, None]
    return values, {"hours_with_crossing_quantiles": float(crossing.mean()),
                    "quantiles_below_0": float((raw < 0).mean()), "quantiles_above_rated": float((raw > 1).mean())}
