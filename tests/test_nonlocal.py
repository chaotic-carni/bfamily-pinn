"""The nonlocal (first-order) Camassa-Holm term ch_nonlocal: exact peakons, wrong speeds, sharpness,
agreement with the strong form on a smooth field, quadrature, and unchanged default batches."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.fields import peakon_field
from bpinn.losses.ch_field import (ch_nonlocal_of_field, ch_nonlocal_residual, ch_residual_of_field,
                                   nonlocal_weights)
from bpinn.physics.peakons import peakon_rhs
from bpinn.reference.rk_solver import solve_peakons

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def batch_of(name):
    return peakon_field_case(OmegaConf.load(REPO / f"configs/case/{name}.yaml"), "cpu")


def test_weights_exact_for_linear_and_exponential_f():
    # f = 1 on [a, b]: P_x(x) = -(1 - e^{-(x-a)})/2 + (1 - e^{-(b-x)})/2, exact for piecewise-linear f
    a, b, n = -3.0, 4.0, 301
    x = np.linspace(a, b, n)
    w = nonlocal_weights(a, b, n)
    exact = -0.5 * (1 - np.exp(-(x - a))) + 0.5 * (1 - np.exp(-(b - x)))
    assert np.abs(w @ np.ones(n) - exact).max() < 1e-13
    f = 2.0 + 0.5 * x
    # int -1/2 sgn(x-y) e^{-|x-y|} (2 + y/2) dy, by parts on each side
    left = -0.5 * ((2 + 0.5 * x - 0.5) - (2 + 0.5 * a - 0.5) * np.exp(-(x - a)))
    right = 0.5 * ((2 + 0.5 * x + 0.5) - (2 + 0.5 * b + 0.5) * np.exp(-(b - x)))
    assert np.abs(w @ f - (left + right)).max() < 1e-12


def test_exact_one_peakon(float64):
    batch = batch_of("peakon1_field_nl")
    assert ch_nonlocal_of_field(peakon_field(1.0, 0.0), batch).item() < 1e-5


def test_exact_two_peakons(float64):
    batch = batch_of("peakon2_field_nl")
    times = batch["nl_t"][:, 0].numpy()
    order = np.argsort(times)
    ref = solve_peakons(np.array([0.0, 4.0]), np.array([2.0, 0.5]), np.concatenate([[0.0], times[order]]), b=2.0)
    values = []
    for k, i in enumerate(order):
        q, p, tk = torch.tensor(ref.q[k + 1]), torch.tensor(ref.p[k + 1]), float(times[i])
        q_dot, p_dot = peakon_rhs(q, p)

        def u(x, t, q=q, p=p, q_dot=q_dot, p_dot=p_dot, tk=tk):
            # the peakon sum with q, p linear in t around tk: value and u_t exact at t = tk
            qt, pt = q + q_dot * (t - tk), p + p_dot * (t - tk)
            return (pt * torch.exp(-(x - qt).abs())).sum(1, keepdim=True)

        r = ch_nonlocal_residual(u, dict(batch, nl_t=torch.tensor([[tk]])))
        values.append((r ** 2).mean().item())
    assert np.mean(values) < 1e-5


@pytest.mark.parametrize("s", [0.0, 0.5, 1.5])
def test_wrong_speed(float64, s):
    batch = dict(batch_of("peakon1_field_nl"), nl_t=torch.tensor([[2.0]]))
    length = (batch["nl_x"][-1] - batch["nl_x"][0]).item()
    integral = (ch_nonlocal_residual(peakon_field(s, 0.0), batch) ** 2).mean().item() * length
    assert integral == pytest.approx((s - 1) ** 2, rel=0.02)


def test_sharper_peak_at_true_speed_has_lower_residual(float64):
    batch = batch_of("peakon1_field_nl")
    values = [ch_nonlocal_of_field(peakon_field(1.0, eps), batch).item() for eps in (0.1, 0.03, 0.01)]
    assert values[0] > values[1] > values[2]


def test_agrees_with_strong_form_on_a_smooth_field(float64):
    batch = batch_of("peakon1_field_nl")
    u = lambda x, t: torch.exp(-((x - t) ** 2))
    r = ch_nonlocal_residual(u, batch).detach()
    h = (batch["nl_x"][1] - batch["nl_x"][0]).item()
    lr = r[:, 1:-1] - (r[:, 2:] - 2 * r[:, 1:-1] + r[:, :-2]) / h ** 2     # (1 - d_x^2) R
    nt, nx = r.shape
    x = batch["nl_x"][1:-1].reshape(1, -1).expand(nt, -1).reshape(-1, 1).clone().requires_grad_(True)
    t = batch["nl_t"].reshape(-1, 1).expand(-1, nx - 2).reshape(-1, 1).clone().requires_grad_(True)
    strong = ch_residual_of_field(u, x, t).detach().reshape(nt, nx - 2)
    assert ((lr - strong).abs().max() / strong.abs().max()).item() < 1e-3


def test_batch_keys_and_defaults_unchanged(float64):
    cfg = OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml")
    plain, nl = batch_of("peakon1_field"), peakon_field_case(cfg, "cpu")
    assert not any(k.startswith("nl_") for k in plain)
    assert set(nl) - set(plain) == {"nl_t", "nl_x", "nl_w"}
    for key, value in plain.items():
        assert torch.equal(value, nl[key]) if torch.is_tensor(value) else value == nl[key]
    gen = torch.Generator().manual_seed(12345 + 1)
    assert torch.equal(nl["nl_t"], 5.0 * torch.rand(64, 1, generator=gen, dtype=torch.float64))
    x_min, x_max = plain["x_shift"] - plain["x_scale"], plain["x_shift"] + plain["x_scale"]
    assert nl["nl_x"].shape == (1201, 1) and nl["nl_w"].shape == (1201, 1201)
    assert nl["nl_x"][0].item() == pytest.approx(x_min) and nl["nl_x"][-1].item() == pytest.approx(x_max)
    cfg.col_seed = 101
    assert not torch.equal(peakon_field_case(cfg, "cpu")["nl_t"], nl["nl_t"])


def test_registered_term_and_loss_configs():
    from bpinn.losses.registry import LOSSES
    assert "ch_nonlocal" in LOSSES.names()
    soft = OmegaConf.load(REPO / "configs/loss/ch_nonlocal.yaml").terms
    hard = OmegaConf.load(REPO / "configs/loss/ch_nonlocal_hard.yaml").terms
    assert [(t.name, t.weight) for t in soft] == [("ch_nonlocal", 1.0), ("ch_ic", 1.0), ("ch_bc", 1.0)]
    assert [(t.name, t.weight) for t in hard] == [("ch_nonlocal", 1.0), ("ch_bc", 1.0)]
    for name in ("peakon1_field", "peakon2_field", "peakon1_field_hard", "peakon2_field_hard"):
        a = OmegaConf.to_container(OmegaConf.load(REPO / f"configs/case/{name}.yaml"))
        b = OmegaConf.to_container(OmegaConf.load(REPO / f"configs/case/{name.replace('_field', '_field_nl')}.yaml"))
        assert {k: v for k, v in b.items() if k not in ("nl_nt", "nl_nx")} == a
        assert (b["nl_nt"], b["nl_nx"]) == (64, 1201)
