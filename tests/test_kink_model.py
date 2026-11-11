"""The kink-unit model mlp_kink (configs/model/field_mlp_kink.yaml): equal to the MLP with b = 0, a
unit approximates |h|, finite derivatives at the kink, the exact two-pass gradient of ch_nonlocal,
and the kink_beta measure. CPU, float64."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.analysis.measure import kink_beta
from bpinn.data.peakon_field import peakon_field_case
from bpinn.losses.ch_field import ch_nonlocal_of_field, ch_nonlocal_two_pass, model_field
from bpinn.models import build_model
from bpinn.models.mlp import MLP, KinkMLP

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def test_equals_mlp_with_b_zero(float64):
    cfg = OmegaConf.load(REPO / "configs/model/field_mlp_kink.yaml")
    torch.manual_seed(3)
    kink = build_model(cfg)
    torch.manual_seed(3)
    mlp = build_model(OmegaConf.load(REPO / "configs/model/field_mlp.yaml"))
    x = torch.rand(500, 2) * 2 - 1
    assert len(kink.rho) == 8 and torch.allclose(kink.beta, torch.full((8,), 0.3))
    assert torch.equal(kink(x), mlp(x))                     # same seed: same trunk, b = 0
    torch.manual_seed(4)
    other = MLP(2, 1, 64, 4, "tanh")
    kink.net.load_state_dict(other.net.state_dict())        # the same weights, loaded
    assert torch.equal(kink(x), other(x))


def test_unit_approximates_abs(float64):
    model = KinkMLP(2, 1, 8, 2, "tanh", kink_units=1, kink_beta_min=1e-3)
    with torch.no_grad():
        model.rho.fill_(-60.0)                               # beta -> beta_min
    h = torch.linspace(-2, 2, 4001).reshape(-1, 1)
    s = model.kinks(h)
    err = (s - h.abs()).abs().max().item()
    print(f"max |s - |h|| = {err:.3e} (beta_min 1e-3)")
    assert err <= 1e-3 + 1e-15 and (model.beta - 1e-3).abs().item() < 1e-20


def test_finite_derivatives_at_the_kink(float64):
    model = KinkMLP(2, 1, 8, 2, "tanh", kink_units=3)
    with torch.no_grad():
        model.kink.weight.zero_()
        model.kink.bias.zero_()                              # h = 0 everywhere
        model.kink_out.weight.fill_(1.0)
    h = torch.zeros(5, 3, requires_grad=True)
    s = model.kinks(h)
    ds = torch.autograd.grad(s.sum(), h, create_graph=True)[0]
    d2s = torch.autograd.grad(ds.sum(), h)[0]
    assert torch.equal(ds, torch.zeros_like(ds)) and torch.allclose(d2s, 1.0 / model.beta.detach().expand(5, 3))
    x = (torch.rand(50, 2) * 2 - 1).requires_grad_(True)
    u = model(x)
    g = torch.autograd.grad(u.sum(), x, create_graph=True)[0]
    gg = torch.autograd.grad(g[:, 0].sum(), x, create_graph=True)[0]
    (u ** 2 + g ** 2 + gg ** 2).sum().backward()
    assert all(torch.isfinite(p.grad).all() for p in model.parameters())


def test_two_pass_gradient_with_kinks(float64):
    def batch(chunk):
        cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"),
                              {"nl_nx": 81, "nl_nt": 6, "n_ic": 40, "n_bc": 10, "n_f": 50, "nl_chunk": chunk})
        return peakon_field_case(cfg, "cpu")

    def model():
        torch.manual_seed(0)
        m = KinkMLP(2, 1, 16, 3, "tanh", kink_units=4)
        with torch.no_grad():
            m.kink_out.weight.normal_()
        return m

    m = model()
    whole = batch(0)
    (2.5 * ch_nonlocal_of_field(model_field(m, whole), whole)).backward()
    g0 = torch.cat([p.grad.reshape(-1) for p in m.parameters()])
    for chunk in (100, 486, 30):
        m = model()
        ch_nonlocal_two_pass(m, batch(chunk), None, 2.5)
        g = torch.cat([p.grad.reshape(-1) for p in m.parameters()])
        err = ((g - g0).abs().max() / g0.abs().max()).item()
        print(f"kink two-pass chunk {chunk}: rel grad diff {err:.2e}")
        assert err < 1e-10


def test_kink_beta_measure():
    class Ctx:
        meta = {"kink_beta_final": [0.5, 0.01, 0.2, 0.3]}
    assert kink_beta(Ctx()) == {"kink_beta_min": 0.01, "kink_beta_median": 0.25}
    Ctx.meta = {}
    assert all(np.isnan(v) for v in kink_beta(Ctx()).values())
