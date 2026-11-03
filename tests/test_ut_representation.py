"""The u_t representation (case field_rep: ut), uniform nonlocal times (nl_times: uniform) and the
ut_reconstruction measure."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.analysis.measure import FieldContext, measure_context
from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.conservation import conserved_quantities
from bpinn.diagnostics.fields import FieldNetwork, gaussian_field
from bpinn.diagnostics.loss_eval import FIELD_TERMS, loss_terms_of_field
from bpinn.diagnostics.trajectory import peak_trajectory
from bpinn.losses.ch_field import ch_nonlocal_of_field, field_u, model_field
from bpinn.models import build_model
from bpinn.physics.peakons import u_from_peakons

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def ut_case(nq, **extra):
    cfg = OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml")   # T = 5
    return OmegaConf.merge(cfg, {"field_rep": "ut", "ut_nq": nq, "nl_nx": 201, **extra})


def random_net(seed=0):
    torch.manual_seed(seed)
    return build_model(OmegaConf.load(REPO / "configs/model/field_mlp.yaml"))


def g(x, t):
    return torch.exp(-((x - t) ** 2))


def v_gauss(x, t):
    r"""$\partial_t e^{-(x-t)^2}$"""
    return 2 * (x - t) * torch.exp(-((x - t) ** 2))


def u0_of(x, batch):
    return u_from_peakons(x[:, 0], batch["q0"], batch["p0"]).unsqueeze(1)


def test_initial_condition_is_exact(float64):
    batch = peakon_field_case(ut_case(50), "cpu")
    x = torch.linspace(-8.0, 13.0, 301).reshape(-1, 1)
    u = field_u(random_net(), x, torch.zeros_like(x), batch)
    assert (u - u0_of(x, batch)).abs().max().item() < 1e-14


def test_rebuilds_an_analytic_field_to_second_order(float64):
    gen = torch.Generator().manual_seed(1)
    x = -2.0 + 9.0 * torch.rand(400, 1, generator=gen)
    t = 5.0 * torch.rand(400, 1, generator=gen)
    x, t = torch.cat([x, x[:50]]), torch.cat([t, torch.linspace(0, 5, 50).reshape(-1, 1)])
    errors = {}
    for nq in (200, 400, 800):
        batch = peakon_field_case(ut_case(nq), "cpu")
        with torch.no_grad():
            u = field_u(FieldNetwork(v_gauss, batch), x, t, batch)
        errors[nq] = (u - u0_of(x, batch) - (g(x, t) - g(x, 0 * t))).abs().max().item()
    assert errors[400] < 1e-4
    assert 3.5 < errors[200] / errors[400] < 4.5 and 3.5 < errors[400] / errors[800] < 4.5


def test_time_derivative_at_the_nodes_is_v(float64):
    nq = 50
    batch = peakon_field_case(ut_case(nq), "cpu")
    model = random_net()
    xs = torch.linspace(-6.0, 10.0, 7)
    s = torch.arange(nq + 1) * (5.0 / nq)
    x = xs.repeat(len(s)).reshape(-1, 1).requires_grad_(True)
    t = s.repeat_interleave(len(xs)).reshape(-1, 1).requires_grad_(True)
    u = field_u(model, x, t, batch)
    u_t = torch.autograd.grad(u.sum(), t)[0]
    with torch.no_grad():
        v = model(torch.cat([(x - batch["x_shift"]) / batch["x_scale"], t / batch["t_max"]], dim=1))
    assert (u_t - v).abs().max().item() < 1e-12


def test_grouped_evaluation_equals_per_point(float64):
    batch = peakon_field_case(ut_case(40), "cpu")
    model = random_net(2)
    x = torch.tensor([0.3, 0.3, 0.3, 1.7, -2.2, -2.2, 4.0, 0.3]).reshape(-1, 1)
    t = torch.tensor([0.0, 0.125, 0.37, 2.5, 5.0, 3.333, 4.9, 5.0]).reshape(-1, 1)  # nodes are k / 8

    def u_and_derivatives(xx, tt):
        xx, tt = xx.clone().requires_grad_(True), tt.clone().requires_grad_(True)
        u = field_u(model, xx, tt, batch)
        u_x, u_t = torch.autograd.grad(u.sum(), (xx, tt), create_graph=True)
        u_xt = torch.autograd.grad(u_x.sum(), tt)[0]
        return torch.cat([u, u_x, u_t, u_xt], dim=1).detach()

    grouped = u_and_derivatives(x, t)
    single = torch.cat([u_and_derivatives(x[i:i + 1], t[i:i + 1]) for i in range(len(x))])
    assert (grouped - single).abs().max().item() < 1e-12
    with torch.no_grad():
        assert (field_u(model, x, t, batch) - grouped[:, :1]).abs().max().item() < 1e-12


def test_nonlocal_loss_of_the_rebuilt_field(float64):
    rel = {}
    for nq in (200, 400):
        batch = peakon_field_case(ut_case(nq, nl_times="uniform", nl_nt=nq + 1), "cpu")
        rebuilt = ch_nonlocal_of_field(model_field(FieldNetwork(v_gauss, batch), batch), batch).item()

        def field(x, t):
            return u0_of(x, batch) + g(x, t) - g(x, 0 * t)

        direct = ch_nonlocal_of_field(field, batch).item()
        rel[nq] = abs(rebuilt / direct - 1)
    # the difference is the reconstruction error: small and second order in the step
    assert rel[200] < 1e-3 and rel[200] / rel[400] > 3
    with pytest.raises(ValueError):
        peakon_field_case(ut_case(200, nl_times="uniform", nl_nt=64), "cpu")
    with pytest.raises(ValueError):
        peakon_field_case(ut_case(200, hard_ic=True), "cpu")


def test_uniform_nonlocal_times_and_default_batches(float64):
    base = OmegaConf.load(REPO / "configs/case/peakon2_field_nl.yaml")
    batch = peakon_field_case(OmegaConf.merge(base, {"nl_times": "uniform", "nl_nt": 9}), "cpu")
    t = batch["nl_t"][:, 0]
    assert t[0].item() == 0.0 and t[-1].item() == 8.0
    assert torch.allclose(torch.diff(t), torch.full((8,), 1.0), atol=1e-14, rtol=0)
    default = peakon_field_case(base, "cpu")
    explicit = peakon_field_case(OmegaConf.merge(base, {"nl_times": "random", "field_rep": "u"}), "cpu")
    assert set(default) == set(explicit) and "field_rep" not in default
    for k, v in default.items():
        if torch.is_tensor(v):
            assert torch.equal(v, explicit[k]), k
        else:
            assert v == explicit[k], k


def test_ut_reconstruction_of_a_smooth_field(float64):
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"), {"n_eval": 41})
    batch = peakon_field_case(cfg, "cpu")
    ctx = FieldContext(FieldNetwork(gaussian_field(), batch), cfg, 11, -8.0, 13.0, batch=batch)
    out = measure_context(ctx, [{"name": "ut_reconstruction", "nq": [100, 400]}])
    assert out["rec_rel_l2_nq400"] < 1e-4 and out["rec_rel_l2_nq100"] > out["rec_rel_l2_nq400"]
    ut_batch = peakon_field_case(ut_case(40), "cpu")
    with pytest.raises(ValueError):
        measure_context(FieldContext(random_net(), cfg, 11, -8.0, 13.0, batch=ut_batch),
                        [{"name": "ut_reconstruction", "nq": [100]}])


def test_grid_measures_of_a_ut_network_match_per_time_evaluation(float64):
    batch = peakon_field_case(ut_case(40, n_f=40), "cpu")
    model = random_net(3)
    times = np.linspace(0.0, 5.0, 9)
    q, h = peak_trajectory(model, batch, times, -8.0, 13.0, n=301)
    M, E = conserved_quantities(model, batch, times, -8.0, 13.0, n=301)
    xs = torch.linspace(-8.0, 13.0, 301)
    for k, t in enumerate(times):
        x = xs.reshape(-1, 1).clone().requires_grad_(True)
        u = field_u(model, x, torch.full_like(x, t), batch)
        u_x = torch.autograd.grad(u.sum(), x)[0]
        u, u_x = u.detach()[:, 0], u_x[:, 0]
        assert h[k] == pytest.approx(u.max().item(), abs=1e-12) and q[k] == xs[torch.argmax(u)].item()
        assert M[k] == pytest.approx(torch.trapezoid(u, xs).item(), abs=1e-12)
        assert E[k] == pytest.approx(torch.trapezoid(u**2 + u_x**2, xs).item(), abs=1e-12)
    terms = [{"name": "ch_pde", "weight": 1.0}]
    chunked = loss_terms_of_field(model_field(model, batch), batch, terms)["ch_pde"]
    whole = FIELD_TERMS["ch_pde"](model_field(model, batch), batch).item()
    assert chunked == pytest.approx(whole, rel=1e-12)
