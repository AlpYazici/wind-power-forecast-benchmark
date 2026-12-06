"""src/study/transformer_c.py: Design C's model, loss, training loop and output handling (random data only)."""

import numpy as np
import pytest
import torch

from src.study import transformer_c as tc

TINY = {"d_model": 16, "n_heads": 2, "encoder_layers": 1, "decoder_layers": 1, "ff_dim": 32, "dropout": 0.1,
        "patch_hours": 6, "batch_windows": 8, "epochs": 2, "learning_rate": 1e-3, "warmup_steps": 2,
        "weight_decay": 0.01, "grad_clip_norm": 1.0}
K_H, K_Q = 9, 10


def random_data(n: int = 20, seed: int = 0):
    rng = np.random.default_rng(seed)
    return (rng.normal(size=(n, 240, K_H)).astype(np.float32), rng.normal(size=(n, 168, K_Q)).astype(np.float32),
            rng.normal(scale=0.2, size=(n, 168)).astype(np.float32))


def test_shapes_and_an_untrained_model_forecasts_the_baseline():
    torch.manual_seed(0)
    model = tc.build(K_H, K_Q, TINY).eval()
    h, q, _ = random_data(3)
    out = model(torch.from_numpy(h), torch.from_numpy(q))
    assert out.shape == (3, 168, 19)
    assert model.history_pos.shape == (240 // 6, 16) and model.query_pos.shape == (168, 16)
    assert not out.any()  # zero head: residual 0, so the forecast is the curve
    assert tc.predict_residuals(model, h, q, batch=2).shape == (3, 168, 19)


def test_patches_are_consecutive_hours_of_one_window_and_windows_do_not_mix():
    torch.manual_seed(0)
    model = tc.build(K_H, K_Q, TINY).eval()
    torch.nn.init.normal_(model.head.weight)
    h, q, _ = random_data(2)
    seen = []
    hook = model.history_in.register_forward_hook(lambda mod, inp, out: seen.append(inp[0]))
    base = model(torch.from_numpy(h), torch.from_numpy(q))
    hook.remove()
    assert seen[0].shape == (2, 40, 6 * K_H)
    np.testing.assert_array_equal(seen[0][0, 1].numpy(), h[0, 6:12].ravel())
    h2 = h.copy()
    h2[0, 6:12] += 1.0  # the second patch of window 0
    out = model(torch.from_numpy(h2), torch.from_numpy(q))
    assert not torch.equal(out[0], base[0]) and torch.equal(out[1], base[1])
    with pytest.raises(ValueError, match="patches"):
        tc.build(K_H, K_Q, {**TINY, "patch_hours": 7})


def test_pinball_loss():
    pred = torch.zeros(1, 19, dtype=torch.float64)
    expected = float(np.mean(tc.QUANTILES))  # target 1 above every quantile: q * 1
    assert float(tc.pinball(pred, torch.ones(1, dtype=torch.float64))) == pytest.approx(expected)
    assert float(tc.pinball(pred, -torch.ones(1, dtype=torch.float64))) == pytest.approx(1 - expected)


def test_output_is_baseline_plus_residual_sorted_then_clipped_to_rated():
    residuals = np.zeros((1, 168, 19))
    residuals[0, 0] = np.linspace(-0.2, 0.2, 19)
    residuals[0, 0, [3, 4]] = residuals[0, 0, [4, 3]]  # a crossing pair
    baseline = np.full((1, 168), 0.9)
    values, facts = tc.to_power(residuals, baseline, np.array([2.05]))
    expected = np.clip(0.9 + np.linspace(-0.2, 0.2, 19), 0, 1) * 2.05
    np.testing.assert_allclose(values[0, 0], expected)
    np.testing.assert_allclose(values[0, 1], 0.9 * 2.05)
    assert (np.diff(values, axis=2) >= 0).all() and values.max() == pytest.approx(2.05)
    assert facts["hours_with_crossing_quantiles"] == pytest.approx(1 / 168)
    assert facts["quantiles_above_rated"] == pytest.approx(5 / (168 * 19))  # 0.9 + 0.11 .. 0.2
    low, _ = tc.to_power(-residuals, np.full((1, 168), 0.05), np.array([2.3]))
    assert low.min() == 0.0


def test_training_is_deterministic_with_seed_0_and_learns():
    h, q, y = random_data()
    m1, facts1, snaps1 = tc.fit(h, q, y, TINY, seed=0, log=lambda s: None)
    m2, facts2, snaps2 = tc.fit(h, q, y, TINY, seed=0, log=lambda s: None)
    assert facts1["train_loss_by_epoch"] == facts2["train_loss_by_epoch"]
    assert len(snaps1) == TINY["epochs"]
    for k, v in m1.state_dict().items():
        assert torch.equal(v, m2.state_dict()[k]) and torch.equal(v, snaps1[-1][k])
    np.testing.assert_array_equal(tc.predict_residuals(m1, h, q), tc.predict_residuals(m2, h, q))
    m3, facts3, _ = tc.fit(h, q, y, TINY, seed=1, log=lambda s: None)
    assert facts3["train_loss_by_epoch"] != facts1["train_loss_by_epoch"]
    assert facts1["steps"] == 2 * 3 and facts1["parameters"] == tc.n_parameters(m1)
    assert not m1.training
    assert tc.mean_loss(m1, h, q, y) < tc.mean_loss(tc.build(K_H, K_Q, TINY), h, q, y)
