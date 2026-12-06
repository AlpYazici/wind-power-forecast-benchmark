"""Design B's model code (docs/study_protocol.md): published WindFM with a
forecast input, its training loss, and a fast sampler. The published code
(the WindFM/ submodule) is used unchanged; its modules and weights are
called here.

Forecast input. ForecastWindFM adds to the input of position p, the way
WindFM adds the time embedding, a zero-initialised Linear(k -> d_model) of
k forecast values of hour p + 1 (the hour that position predicts), times a
mask that is 1 only where hour p + 1 is a forecast hour (guard 3: no
weather enters before the origin). With the layer at zero the model is the
published one.

Sampler. WindFM's auto_regressive_inference recomputes the whole sequence
at each of the 168 steps. CachedDecoder keeps the keys and values of every
attention layer, so a step runs only the new position, and takes many
windows (each repeated once per sample) in one batch. Its coarse and fine
logits equal those of the published decode_s1 and decode_s2 on the same
token prefix up to floating-point error (tests/test_study_windfm_b.py).

The fine token. At inference the published decode_s2 conditions the fine
head on the sampled coarse token through a cross-attention whose rotary
embedding is built for a query of length one, i.e. no rotation, over the
context of every position so far. Its training path (WindFM.forward in train
mode) rotates query and keys and masks causally, a different computation.
loss() trains the computation the sampler uses (no rotation, query t sees
positions up to t) and, as the WindFM paper does, conditions the fine head
on a coarse token sampled from the model's own coarse distribution, not
the true one.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

from src.models.windfm_wrapper import CLIP, WindFM, WindFMTokenizer  # noqa: F401  (puts WindFM/ on sys.path)

FEATURES = ["wind_speed", "wind_direction", "power", "density", "temperature", "pressure"]  # WindFMPredictor's
POWER = FEATURES.index("power")
EPS = 1e-6  # WindFMPredictor's: (x - mean) / (std + EPS)


def _heads(x: torch.Tensor, n_heads: int) -> torch.Tensor:
    b, l, d = x.shape
    return x.view(b, l, n_heads, d // n_heads).transpose(1, 2)


def _merge(x: torch.Tensor) -> torch.Tensor:
    b, h, l, hd = x.shape
    return x.transpose(1, 2).reshape(b, l, h * hd)


def _rotate(x: torch.Tensor, rotary, pos: int) -> torch.Tensor:
    """The published RotaryPositionalEmbedding at positions pos, pos + 1, ..."""
    t = torch.arange(pos, pos + x.shape[2], device=x.device).type_as(rotary.inv_freq)
    emb = torch.cat([torch.einsum("i,j->ij", t, rotary.inv_freq)] * 2, dim=-1)
    x1, x2 = x.chunk(2, dim=-1)
    return x * emb.cos() + torch.cat((-x2, x1), dim=-1) * emb.sin()


def block(layer, x: torch.Tensor, pos: int = 0, cache: tuple | None = None) -> torch.Tensor:
    """A published TransformerBlock (pre-norm, causal self-attention with
    rotary positions, SwiGLU feed-forward) on positions pos.. of x. With a
    cache (keys, values: (batch, heads, length, head_dim)) the new keys and
    values are written into it and the queries attend to every cached
    position before them; without one, pos must be 0."""
    attn = layer.self_attn
    h = layer.norm1(x)
    q, k, v = (_heads(p(h), attn.n_heads) for p in (attn.q_proj, attn.k_proj, attn.v_proj))
    q, k = _rotate(q, attn.rotary, pos), _rotate(k, attn.rotary, pos)
    if cache is not None:
        cache[0][:, :, pos:pos + k.shape[2]] = k
        cache[1][:, :, pos:pos + k.shape[2]] = v
        k, v = cache[0][:, :, :pos + k.shape[2]], cache[1][:, :, :pos + k.shape[2]]
    if q.shape[2] > 1 and pos != 0:
        raise ValueError("several new positions are decoded only from position 0")
    out = F.scaled_dot_product_attention(q, k, v, is_causal=q.shape[2] > 1,
                                         dropout_p=attn.attn_dropout_p if attn.training else 0.0)
    x = x + attn.resid_dropout(attn.out_proj(_merge(out)))
    return x + layer.ffn(layer.norm2(x))


class ForecastWindFM(nn.Module):
    """Published WindFM plus the zero-initialised forecast input."""

    def __init__(self, base: WindFM, n_forecast: int):
        super().__init__()
        self.base = base
        self.forecast = nn.Linear(n_forecast, base.d_model)
        nn.init.zeros_(self.forecast.weight)
        nn.init.zeros_(self.forecast.bias)

    def trunk(self, s1, s2, stamp, cov, mask, pos: int = 0, caches: list | None = None) -> torch.Tensor:
        """Normed transformer output (batch, l, d_model) of positions pos..pos+l-1:
        tokens s1, s2 (batch, l), time stamps (batch, l, 5), forecast cov
        (batch, l, k) and its mask (batch, l)."""
        m = self.base
        x = m.embedding([s1, s2]) + m.time_emb(stamp) + mask.unsqueeze(-1) * self.forecast(cov)
        x = m.token_drop(x)
        for i, layer in enumerate(m.transformer):
            x = block(layer, x, pos, None if caches is None else caches[i])
        return m.norm(x)

    def coarse_logits(self, context: torch.Tensor) -> torch.Tensor:
        return self.base.head(context)

    def fine_kv(self, context: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Keys and values of the fine head's cross-attention (no rotation, as at inference)."""
        m = self.base.dep_layer.cross_attn
        return _heads(m.k_proj(context), m.n_heads), _heads(m.v_proj(context), m.n_heads)

    def fine_logits(self, context, s1_next, k, v) -> torch.Tensor:
        """Fine-token logits at each position of *context* (batch, l, d_model)
        given the coarse token s1_next (batch, l) drawn for the next hour; k, v
        hold fine_kv of every position up to the last one of *context*. With
        l > 1 the positions are 0..l-1 and query t sees positions up to t."""
        m = self.base.dep_layer.cross_attn
        q = _heads(m.q_proj(self.base.embedding.emb_s1(s1_next)), m.n_heads)
        out = F.scaled_dot_product_attention(q, k, v, is_causal=q.shape[2] > 1,
                                             dropout_p=m.attn_dropout_p if m.training else 0.0)
        out = m.resid_dropout(m.out_proj(_merge(out)))
        return self.base.head.cond_forward(self.base.dep_layer.norm(context + out))

    def loss(self, s1, s2, stamp, cov, mask, first_target: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Next-token cross-entropy of a batch of whole sequences (batch, L):
        positions 0..L-2 predict 1..L-1; the mean over targets first_target..L-1
        of (coarse CE + fine CE) / 2, the fine head conditioned on a coarse
        token sampled from the model's coarse distribution. Returns (loss,
        coarse CE, fine CE)."""
        context = self.trunk(s1[:, :-1], s2[:, :-1], stamp[:, :-1], cov[:, :-1], mask[:, :-1])
        c_logits = self.coarse_logits(context)
        with torch.no_grad():
            probs = F.softmax(c_logits, dim=-1)
            drawn = torch.multinomial(probs.reshape(-1, probs.shape[-1]), 1).view(probs.shape[:2])
        f_logits = self.fine_logits(context, drawn, *self.fine_kv(context))
        sel = slice(first_target - 1, None)
        ce1 = F.cross_entropy(c_logits[:, sel].reshape(-1, c_logits.shape[-1]), s1[:, first_target:].reshape(-1))
        ce2 = F.cross_entropy(f_logits[:, sel].reshape(-1, f_logits.shape[-1]), s2[:, first_target:].reshape(-1))
        return (ce1 + ce2) / 2, ce1, ce2


class CachedDecoder:
    """Step-by-step decoding of many sequences with a key-value cache.

    s1, s2: context tokens (n, C); stamp, cov, mask: of every position
    (n, T, ...), T >= C. Each sequence is repeated *repeat* times (one row per
    sample). After construction the decoder stands at position C - 1: its
    coarse logits predict position C."""

    def __init__(self, model: ForecastWindFM, s1, s2, stamp, cov, mask, repeat: int = 1):
        self.model, self.repeat = model, repeat
        n, c = s1.shape
        total = stamp.shape[1]
        layers = model.base.transformer
        attn = layers[0].self_attn
        caches = [tuple(torch.zeros(n, attn.n_heads, total, attn.head_dim, device=s1.device) for _ in range(2))
                  for _ in layers]
        context = model.trunk(s1, s2, stamp[:, :c], cov[:, :c], mask[:, :c], 0, caches)
        k, v = model.fine_kv(context)

        def rows(x):
            return x.repeat_interleave(repeat, dim=0)

        self.caches = [tuple(rows(t) for t in pair) for pair in caches]
        dep = model.base.dep_layer.cross_attn
        self.fine = tuple(torch.zeros(n * repeat, dep.n_heads, total, dep.head_dim, device=s1.device)
                          for _ in range(2))
        self.fine[0][:, :, :c], self.fine[1][:, :, :c] = rows(k), rows(v)
        self.stamp, self.cov, self.mask = rows(stamp), rows(cov), rows(mask)
        self.last = rows(context[:, -1:])
        self.pos = c - 1

    def coarse_logits(self) -> torch.Tensor:
        """(rows, vocab) logits of the coarse token of position pos + 1."""
        return self.model.coarse_logits(self.last)[:, 0]

    def fine_logits(self, s1_next: torch.Tensor) -> torch.Tensor:
        """(rows, vocab) logits of the fine token of position pos + 1, given its coarse token (rows,)."""
        end = self.pos + 1
        return self.model.fine_logits(self.last, s1_next[:, None],
                                      self.fine[0][:, :, :end], self.fine[1][:, :, :end])[:, 0]

    def append(self, s1: torch.Tensor, s2: torch.Tensor) -> None:
        """Feed the tokens (rows,) of position pos + 1 and move to it."""
        p = self.pos + 1
        sl = slice(p, p + 1)
        self.last = self.model.trunk(s1[:, None], s2[:, None], self.stamp[:, sl], self.cov[:, sl],
                                     self.mask[:, sl], p, self.caches)
        k, v = self.model.fine_kv(self.last)
        self.fine[0][:, :, sl], self.fine[1][:, :, sl] = k, v
        self.pos = p


@torch.no_grad()
def tokens(tokenizer: WindFMTokenizer, x: torch.Tensor, chunk: int = 256) -> tuple[torch.Tensor, torch.Tensor]:
    """Coarse and fine tokens (n, L) of normalised series x (n, L, 6), clipped
    to +/- CLIP as WindFM does. The tokenizer's encoder is causal, so the
    tokens of the first C hours do not depend on later hours."""
    out = [tokenizer.encode(torch.clip(x[i:i + chunk], -CLIP, CLIP), half=True) for i in range(0, len(x), chunk)]
    return torch.cat([a for a, _ in out]), torch.cat([b for _, b in out])


@torch.no_grad()
def sample(model: ForecastWindFM, tokenizer: WindFMTokenizer, x, stamp, cov, mask, n_samples: int,
           decode_chunk: int = 200) -> torch.Tensor:
    """WindFM's sampling (temperature 1, top-p 1) of the T - C hours after
    the normalised context x (n, C, 6), with stamp (n, T, 5), cov (n, T, k)
    and mask (n, T) of every position. Returns the decoded normalised series
    (n, n_samples, T - C, 6) of the sampled hours, as the published
    auto_regressive_inference does (tokenizer.decode of all T tokens)."""
    n, c, _ = x.shape
    total = stamp.shape[1]
    s1, s2 = tokens(tokenizer, x)
    dec = CachedDecoder(model, s1, s2, stamp, cov, mask, n_samples)
    seq1 = torch.zeros(n * n_samples, total, dtype=s1.dtype, device=x.device)
    seq2 = torch.zeros_like(seq1)
    seq1[:, :c], seq2[:, :c] = s1.repeat_interleave(n_samples, 0), s2.repeat_interleave(n_samples, 0)
    for p in range(c, total):
        t1 = torch.multinomial(F.softmax(dec.coarse_logits(), dim=-1), 1)[:, 0]
        t2 = torch.multinomial(F.softmax(dec.fine_logits(t1), dim=-1), 1)[:, 0]
        seq1[:, p], seq2[:, p] = t1, t2
        if p < total - 1:
            dec.append(t1, t2)
    z = torch.cat([tokenizer.decode([seq1[i:i + decode_chunk], seq2[i:i + decode_chunk]], half=True)
                   for i in range(0, len(seq1), decode_chunk)])
    return z[:, c:].reshape(n, n_samples, total - c, -1)
