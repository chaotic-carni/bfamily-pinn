"""The measures energy_budget and tip_width (brief D1). CPU, float64."""

from pathlib import Path

import numpy as np
import pytest
import torch
from scipy.optimize import brentq
from omegaconf import OmegaConf

from bpinn.analysis.measure import (FieldContext, measure_context, reference_context, strip_mask, strip_share,
                                    trapezoid_weights)
from bpinn.data.peakon_field import peakon_field_case
from bpinn.models import build_model

REPO = Path(__file__).resolve().parent.parent
CASE = OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml")   # T = 5, domain [-8, 13]
DOMAIN = (-8.0, 13.0)


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def budget(field, n_t=21, **kw):
    ctx = FieldContext(field, CASE, n_t, *DOMAIN)
    out = measure_context(ctx, [{"name": "energy_budget", "n_t": n_t, **kw}])
    return ctx, out


def test_translating_gaussian_with_the_wrong_speed(float64):
    # R != 0 (speed 0.3, not what the equation gives), but a translating profile keeps E: both
    # rates are 0 analytically; compared on the scale of the integrand 2|m R|
    def field(x, t):
        return torch.exp(-((x + 2.0 - 0.3 * t) ** 2))
    ctx, out = budget(field)
    meas, pred = ctx.long["dEdt_meas"], ctx.long["dEdt_pred"]
    print("translating Gaussian: max |dEdt_meas| =", np.abs(meas).max(), " max |dEdt_pred| =", np.abs(pred).max())
    assert np.abs(meas).max() < 1e-10 and np.abs(pred).max() < 1e-10


def test_gaussian_with_changing_height_meets_the_identity(float64):
    # u = (1 + 0.3 t) exp(-(x + 2 - 0.3 t)^2): E grows like (1 + 0.3 t)^2, quadratic in t, so the
    # central difference is exact; dEdt_pred = 2 int m R must match it
    def field(x, t):
        return (1.0 + 0.3 * t) * torch.exp(-((x - 1.75 - 0.3 * t) ** 2))
    ctx, out = budget(field)
    meas, pred = ctx.long["dEdt_meas"][1:-1], ctx.long["dEdt_pred"][1:-1]
    print("growing Gaussian: max rel |dEdt_pred - dEdt_meas| =", (np.abs(pred - meas) / np.abs(meas)).max(),
          " budget_err =", out["budget_err"])
    assert np.all(np.abs(pred - meas) / np.abs(meas) < 1e-4)
    # mass: int R = dM/dt + P(x_max) - P(x_min) on the truncated domain, and P decays only like
    # e^{-distance} (about 1e-3 relative here); the energy rate has no such term to this order
    m_meas, m_pred = ctx.long["dMdt_meas"][1:-1], ctx.long["dMdt_pred"][1:-1]
    assert np.all(np.abs(m_pred - m_meas) / np.abs(m_meas) < 2e-3)
    assert out["budget_err"] < 1e-4 and out["dEdt_corr"] > 0.999999
    assert out["dE_rel"] == pytest.approx(2.5 ** 2 - 1, rel=1e-6)          # T = 5


def test_exact_one_peakon_keeps_its_energy(float64):
    ctx = reference_context(CASE, "cpu", 41)
    out = measure_context(ctx, [{"name": "energy_budget", "n_t": 41}])
    meas = ctx.long["dEdt_meas"]
    print("exact one peakon: max |dEdt_meas| =", np.abs(meas).max(), " E =", ctx.long["E_b"][0],
          " dE_rel =", out["dE_rel"], " max |dEdt_pred| =", np.abs(ctx.long["dEdt_pred"]).max())
    assert np.abs(meas).max() < 1e-3 * ctx.long["E_b"][0]
    assert ctx.long["E_b"][0] == pytest.approx(2.0, rel=1e-3)   # E = 2 p^2


def test_strip_shares_are_complementary(float64):
    rng = np.random.default_rng(0)
    x = np.linspace(-8, 13, 2001)
    g = rng.normal(size=(5, len(x))) + 1.0
    q = np.array([[0.0, 3.0], [1.0, np.nan], [np.nan, np.nan], [-7.95, 12.99], [2.0, 2.1]])
    wq = trapezoid_weights(x)
    assert wq.sum() == pytest.approx(21.0, rel=1e-14)
    for d in (0.1, 0.2, 0.5):
        mask = strip_mask(x, q, d)
        np.testing.assert_allclose(strip_share(g, mask, wq) + strip_share(g, ~mask, wq), 1.0, rtol=0, atol=1e-12)
        assert not mask[2].any()                                  # no crest, no strip
    ctx, out = budget(lambda x, t: (1.0 + 0.3 * t) * torch.exp(-((x - 1.75 - 0.3 * t) ** 2)))
    for d in (0.1, 0.2, 0.5):
        # one crest inside the domain: the strip is 2 delta wide (to the grid step)
        assert out[f"strip_frac_d{d:g}"] == pytest.approx(2 * d / 21.0, abs=2 * 21.0 / 4800 / 21.0)
        assert 0 < out[f"loss_share_d{d:g}"] < 1
    assert out["loss_share_d0.1"] < out["loss_share_d0.2"] < out["loss_share_d0.5"]


def smoothed_peakon(eps, p=1.0):
    def field(x, t):
        d = x - p * t
        return p * torch.exp(-torch.sqrt(d ** 2 + eps ** 2) + eps)
    return field


def test_tip_width_grows_with_smoothing(float64):
    widths = []
    for eps in (0.0, 0.02, 0.05, 0.1):
        ctx = FieldContext(smoothed_peakon(eps), CASE, 11, *DOMAIN)
        out = measure_context(ctx, [{"name": "peak_trajectory"}, "tip_width"])
        widths.append(out["eps_mean"])
        assert out["eps_n"] == 11
    print("tip_width eps_mean for smoothing 0, 0.02, 0.05, 0.1:", widths)
    assert widths[0] < 0.002 and all(b > a for a, b in zip(widths, widths[1:]))
    # analytic: 2 d with |u_x|(d) = |u_x|(0.3) / 2, |u_x|(d) = d / s e^{-s + e}, s = sqrt(d^2 + e^2)
    for eps, w in zip((0.02, 0.05, 0.1), widths[1:]):
        ux = lambda d: d / np.sqrt(d * d + eps * eps) * np.exp(-np.sqrt(d * d + eps * eps) + eps)
        exact = 2 * brentq(lambda d: ux(d) - 0.5 * ux(0.3), 1e-9, 0.3)
        assert abs(w - exact) < 2e-3


def test_measures_run_on_networks(float64):
    for extra in ({}, {"field_rep": "ux", "ux_nq": 200}):
        cfg = OmegaConf.merge(CASE, {"nl_nx": 201, **extra})
        batch = peakon_field_case(cfg, "cpu")
        torch.manual_seed(4)
        net = build_model(OmegaConf.load(REPO / "configs/model/field_mlp.yaml"))
        ctx = FieldContext(net, cfg, 6, *DOMAIN, batch=batch)
        ctx.traj = (np.full((6, 1), 2.0), np.ones((6, 1)))
        out = measure_context(ctx, [{"name": "energy_budget", "n_t": 6, "nx": 401, "n": 2001}, "tip_width"])
        assert all(np.isfinite(out[k]) for k in ("budget_err", "dEdt_corr", "dE_rel", "dM_rel",
                                                 "loss_share_d0.2", "strip_frac_d0.2"))
        assert set(ctx.long) >= {"eps1", "dEdt_meas", "dEdt_pred", "leak_share_d0.2"}
