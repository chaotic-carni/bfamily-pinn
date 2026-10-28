"""Field evaluator: the chunked network pass gives the same metrics as one batch."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import _domain, _ref_u_and_ux, _reference, _x_plot, peakon_field_case
from bpinn.losses.ch_field import field_u
from bpinn.models import build_model
from bpinn.physics.peakons import u_from_peakons

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


# the evaluator before chunking (whole grid in one pass), kept here as the reference
def one_batch_eval(model, case_cfg, device):
    """Compare u(x, t) of the field PINN with the reconstructed reference wave.

    Metrics: rel_l2_u over the whole (t, x) grid (same grid construction as the ODE-PINN
    evaluator: reference extent +- 4), and the relative H^1 error at every evaluation time by
    trapezoid quadrature on n_h1 points (u_x of the network by autograd, of the reference exactly).
    """
    dtype = next(model.parameters()).dtype
    t_eval = np.linspace(0.0, case_cfg.t_max, case_cfg.n_eval)
    q0, p0, ref = _reference(case_cfg, t_eval)
    x_lo, x_hi = _domain(case_cfg, ref)
    batch = peakon_field_case(case_cfg, device)
    q_ref, p_ref = torch.from_numpy(ref.q), torch.from_numpy(ref.p)

    def net(x_grid):
        """u and u_x of the network on x_grid for every evaluation time: (T, m) each."""
        T, m = len(t_eval), len(x_grid)
        x = torch.as_tensor(np.tile(x_grid, T), dtype=dtype, device=device).reshape(-1, 1)
        t = torch.as_tensor(np.repeat(t_eval, m), dtype=dtype, device=device).reshape(-1, 1)
        x.requires_grad_(True)
        u = field_u(model, x, t, batch)
        u_x = torch.autograd.grad(u.sum(), x)[0]
        return u.detach().double().cpu().reshape(T, m), u_x.detach().double().cpu().reshape(T, m)

    x_plot = _x_plot(case_cfg, ref)
    u, _ = net(x_plot)
    u_ref = u_from_peakons(torch.from_numpy(x_plot), q_ref, p_ref)

    # H^1 by quadrature on a fine grid over the whole training domain
    x_h1 = np.linspace(x_lo, x_hi, case_cfg.n_h1)
    u_h, ux_h = net(x_h1)
    ur_h, urx_h = _ref_u_and_ux(torch.from_numpy(x_h1), q_ref, p_ref)
    xs = torch.from_numpy(x_h1)
    err_sq = torch.trapezoid((u_h - ur_h) ** 2 + (ux_h - urx_h) ** 2, xs, dim=1)
    ref_sq = torch.trapezoid(ur_h**2 + urx_h**2, xs, dim=1)
    h1_rel = torch.sqrt(err_sq / ref_sq)

    metrics = {
        "rel_l2_u": (torch.linalg.norm(u - u_ref) / torch.linalg.norm(u_ref)).item(),
        "max_abs_u": (u - u_ref).abs().max().item(),
        "h1_rel_final": h1_rel[-1].item(),
        "h1_rel_max": h1_rel.max().item(),
    }
    arrays = {"t": t_eval, "x": x_plot, "u": u.numpy(), "u_ref": u_ref.numpy(),
              "h1_rel": h1_rel.numpy(), "q_ref": ref.q, "p_ref": ref.p}
    return arrays, metrics


@pytest.mark.parametrize("width", [64, 256])
def test_chunked_evaluator_equals_one_batch(float64, width, monkeypatch):
    # a small grid and a small chunk keep the one-batch reference cheap on CPU; 21 x 2000 points
    # make 6 chunks of 7000, 21 x 400 make one full chunk and a partial one
    import bpinn.data.peakon_field as pf
    monkeypatch.setattr(pf, "EVAL_CHUNK", 7000)
    cfg = OmegaConf.load(REPO / "configs/case/peakon2_field.yaml")
    cfg.n_eval, cfg.n_h1 = 21, 2000
    torch.manual_seed(width)
    model = build_model(OmegaConf.merge(OmegaConf.load(REPO / "configs/model/field_mlp.yaml"),
                                        {"width": width}))
    arrays, metrics = pf.peakon_field_eval(model, cfg, "cpu")
    ref_arrays, ref_metrics = one_batch_eval(model, cfg, "cpu")
    for k in ("rel_l2_u", "max_abs_u", "h1_rel_final", "h1_rel_max"):
        assert metrics[k] == pytest.approx(ref_metrics[k], rel=1e-12, abs=0), k
    assert set(arrays) == set(ref_arrays)
    for k in arrays:
        np.testing.assert_allclose(arrays[k], ref_arrays[k], rtol=1e-12, atol=0)
