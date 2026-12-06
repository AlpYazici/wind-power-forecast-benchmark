"""src/study/windfm_b.py: the forecast input and the cached sampler against the
published WindFM code, on a small randomly initialised WindFM (no weights)."""

import pytest
import torch

from src.study import windfm_b as B
from model.windfm import auto_regressive_inference  # noqa: E402  (on sys.path through windfm_b)

C, T, K = 12, 20, 3  # context positions, all positions, forecast values


def small_models(seed: int = 0):
    torch.manual_seed(seed)
    base = B.WindFM(s1_bits=4, s2_bits=4, n_layers=2, d_model=32, n_heads=4, ff_dim=64, ffn_dropout_p=0.2,
                    attn_dropout_p=0.1, resid_dropout_p=0.2, token_dropout_p=0.0, learn_te=True).eval()
    tok = B.WindFMTokenizer(d_in=6, d_model=32, n_heads=4, ff_dim=64, n_enc_layers=2, n_dec_layers=2,
                            ffn_dropout_p=0.0, attn_dropout_p=0.0, resid_dropout_p=0.0, s1_bits=4, s2_bits=4,
                            beta=0.05, gamma0=1.0, gamma=1.1, zeta=0.05, group_size=4).eval()
    return base, tok


def inputs(n: int = 2, seed: int = 1):
    g = torch.Generator().manual_seed(seed)
    s1, s2 = (torch.randint(0, 16, (n, T), generator=g) for _ in range(2))
    hours = torch.arange(T, dtype=torch.float32)
    stamp = torch.stack([torch.zeros(T), hours % 24, (hours // 24) % 7, 1 + (hours // 24) % 28, torch.full((T,), 5.0)],
                        dim=-1).expand(n, T, 5).clone()
    cov = torch.randn(n, T, K, generator=g)
    mask = (torch.arange(T) >= C - 1).float().expand(n, T).clone()
    return s1, s2, stamp, cov, mask


def with_forecast(base, seed: int = 2) -> B.ForecastWindFM:
    model = B.ForecastWindFM(base, K).eval()
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        model.forecast.weight.copy_(torch.randn(model.forecast.weight.shape, generator=g))
        model.forecast.bias.copy_(torch.randn(model.forecast.bias.shape, generator=g))
    return model


class PublishedWithForecast:
    """The published decode_s1 / decode_s2, with the forecast term added to
    the time embedding's output (where ForecastWindFM adds it), so the
    reference stays the published code."""

    def __init__(self, model: B.ForecastWindFM, cov, mask):
        self.model, self.cov, self.mask = model, cov, mask

    def logits(self, s1, s2, stamp, s1_next):
        """Published coarse and fine logits of the last position of the prefix."""
        model, cov, mask = self.model, self.cov, self.mask
        hook = model.base.time_emb.register_forward_hook(
            lambda mod, inp, out: out + mask[:, :out.shape[1], None] * model.forecast(cov[:, :out.shape[1]]))
        try:
            c_logits, context = model.base.decode_s1(s1, s2, stamp)
            f_logits = model.base.decode_s2(context, s1_next[:, None])
        finally:
            hook.remove()
        return c_logits[:, -1], f_logits[:, -1]


def test_the_forecast_layer_starts_at_zero_so_the_model_is_the_published_one():
    base, _ = small_models()
    model = B.ForecastWindFM(base, K).eval()
    assert not model.forecast.weight.any() and not model.forecast.bias.any()
    s1, s2, stamp, cov, mask = inputs()
    with torch.no_grad():
        mine = model.trunk(s1, s2, stamp, cov, mask)
        torch.testing.assert_close(mine, model.trunk(s1, s2, stamp, torch.zeros_like(cov), mask), rtol=0, atol=0)
        c_logits, context = base.decode_s1(s1, s2, stamp)
    torch.testing.assert_close(mine, context, rtol=1e-5, atol=1e-5)
    torch.testing.assert_close(model.coarse_logits(mine), c_logits, rtol=1e-5, atol=1e-5)


def test_no_forecast_value_enters_where_the_mask_is_zero():
    base, _ = small_models()
    model = with_forecast(base)
    s1, s2, stamp, cov, mask = inputs()
    changed = cov.clone()
    changed[mask == 0] += 100.0
    with torch.no_grad():
        torch.testing.assert_close(model.trunk(s1, s2, stamp, cov, mask), model.trunk(s1, s2, stamp, changed, mask),
                                   rtol=0, atol=0)


@pytest.mark.parametrize("forecast", [False, True])
def test_cached_logits_equal_the_published_uncached_ones_at_every_step(forecast):
    base, _ = small_models()
    model = with_forecast(base) if forecast else B.ForecastWindFM(base, K).eval()
    s1, s2, stamp, cov, mask = inputs()
    ref = PublishedWithForecast(model, cov, mask)
    with torch.no_grad():
        dec = B.CachedDecoder(model, s1[:, :C], s2[:, :C], stamp, cov, mask)
        for p in range(C, T):
            want_c, want_f = ref.logits(s1[:, :p], s2[:, :p], stamp[:, :p], s1[:, p])
            torch.testing.assert_close(dec.coarse_logits(), want_c, rtol=1e-5, atol=1e-5)
            torch.testing.assert_close(dec.fine_logits(s1[:, p]), want_f, rtol=1e-5, atol=1e-5)
            if p < T - 1:
                dec.append(s1[:, p], s2[:, p])


def test_repeated_rows_carry_their_window():
    base, _ = small_models()
    model = with_forecast(base)
    s1, s2, stamp, cov, mask = inputs(n=2)
    with torch.no_grad():
        dec = B.CachedDecoder(model, s1[:, :C], s2[:, :C], stamp, cov, mask, repeat=3)
        one = B.CachedDecoder(model, s1[1:, :C], s2[1:, :C], stamp[1:], cov[1:], mask[1:])
        torch.testing.assert_close(dec.coarse_logits()[3:], one.coarse_logits().expand(3, -1), rtol=1e-5, atol=1e-5)


def test_sample_draws_what_the_published_sampler_draws():
    """Same seed, one window: the cached sampler consumes the random stream as
    auto_regressive_inference does (a coarse then a fine draw per step for
    all samples), so it draws the same tokens and decodes the same series."""
    base, tok = small_models()
    model = B.ForecastWindFM(base, K).eval()
    _, _, stamp, cov, mask = inputs(n=1)
    x = torch.randn(1, C, 6, generator=torch.Generator().manual_seed(3))
    torch.manual_seed(7)
    want = auto_regressive_inference(tok, base, x, stamp[:, :C], stamp[:, C:], 512, T - C, clip=5, T=1.0,
                                     top_k=0, top_p=1.0, sample_count=40)[:, :, C:]
    torch.manual_seed(7)
    got = B.sample(model, tok, x, stamp, cov, mask, n_samples=40)
    assert got.shape == (1, 40, T - C, 6)
    torch.testing.assert_close(got, torch.from_numpy(want), rtol=1e-4, atol=1e-4)


def test_loss_counts_only_the_targets_from_first_target_on():
    base, _ = small_models()
    model = with_forecast(base)
    s1, s2, stamp, cov, mask = inputs()
    torch.manual_seed(0)
    loss, ce1, ce2 = model.loss(s1, s2, stamp, cov, mask, first_target=C)
    torch.testing.assert_close(loss, (ce1 + ce2) / 2)
    with torch.no_grad():
        context = model.trunk(s1[:, :-1], s2[:, :-1], stamp[:, :-1], cov[:, :-1], mask[:, :-1])
        logits = model.coarse_logits(context)[:, C - 1:]
    want = torch.nn.functional.cross_entropy(logits.reshape(-1, 16), s1[:, C:].reshape(-1))
    torch.testing.assert_close(ce1.detach(), want, rtol=1e-5, atol=1e-5)
    loss.backward()
    assert model.forecast.weight.grad.abs().sum() > 0
