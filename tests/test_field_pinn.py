"""Tests for the plain field-PINN baseline (M11, preliminary): the PDE residual must be right
before any comparison against it means anything."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.losses.ch_field import ch_residual, ch_residual_autograd
from bpinn.physics.exact import TravellingWave

REPO = Path(__file__).resolve().parent.parent


def test_residual_formula_vanishes_on_the_travelling_wave():
    """u = f(x - ct) with f'' = f - a/(f-c)^2 is an exact CH solution (paper eq. 4.3),
    so the residual built from its exact derivatives must be ~0. This checks that the PDE
    in ch_residual is transcribed correctly (signs and coefficients)."""
    w = TravellingWave()
    x = np.linspace(0, w.period, 200)
    f, fx = w._sol(x)[0], w._sol(x)[1]
    fxx = f - w.alpha / (f - w.c) ** 2
    fxxx = fx + 2 * w.alpha * fx / (f - w.c) ** 3
    c = w.c
    res = ch_residual(*(torch.from_numpy(v) for v in
                        (f, -c * fx, fx, fxx, fxxx, -c * fxxx)))
    assert res.abs().max() < 1e-8


def test_autograd_residual_matches_hand_calculation():
    """For u = sin(x - t) the residual is -2 cos(s) + 6 sin(s) cos(s), s = x - t (by hand)."""
    batch = {"x_shift": 0.0, "x_scale": 1.0, "t_max": 1.0}
    model = lambda z: torch.sin(z[:, :1] - z[:, 1:])  # noqa: E731
    x = torch.linspace(-3, 3, 25, dtype=torch.float64).reshape(-1, 1).requires_grad_(True)
    t = torch.linspace(0, 2, 25, dtype=torch.float64).reshape(-1, 1).requires_grad_(True)
    s = (x - t).detach()
    expected = -2 * torch.cos(s) + 6 * torch.sin(s) * torch.cos(s)
    assert torch.allclose(ch_residual_autograd(model, x, t, batch), expected)


def test_case_batch_shapes_and_initial_condition():
    cfg = OmegaConf.load(REPO / "configs/case/peakon2_field.yaml")
    batch = peakon_field_case(cfg, "cpu")
    assert batch["x_f"].shape == batch["t_f"].shape == (cfg.n_f, 1)
    assert batch["u_ic"].shape == (cfg.n_ic, 1)
    assert batch["x_bc"].shape == (2 * cfg.n_bc, 1)
    # the IC grid does not hit x = 0 exactly, so the sampled max is slightly below u0(0)
    assert abs(batch["u_ic"].max().item() - (2.0 + 0.5 * np.exp(-4.0))) < 0.05


def test_cli_run_end_to_end(tmp_path):
    run_dir = tmp_path / "runs" / "holden_raynaud" / "field"
    cmd = [sys.executable, "-m", "bpinn.run", "note=pytest", "device=cpu", "tracking.mlflow=false",
           "family=holden_raynaud", "case=peakon1_field", "model=field_mlp", "loss=ch_field",
           "optim=adam", "optim.stages.0.iters=5", "log_every=5", "dtype=float64",
           "case.n_f=200", "case.n_eval=11", "case.n_h1=200", f"hydra.run.dir={run_dir}"]
    result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    meta = json.loads((run_dir / "meta.json").read_text())
    assert meta["status"] == "finished"
    assert {"rel_l2_u", "h1_rel_final", "loss_ch_pde"} <= meta["final"].keys()


def test_hard_ic_is_exact_for_any_weights():
    from bpinn.losses.ch_field import ch_ic, field_u
    from bpinn.models.mlp import MLP

    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)  # run.py does this from the config's dtype
    try:
        cfg = OmegaConf.load(REPO / "configs/case/peakon2_field_hard.yaml")
        batch = peakon_field_case(cfg, "cpu")
        assert batch["hard_ic"]
        torch.manual_seed(0)
        model = MLP(2, 1, 16, 2, "tanh")
        x = batch["x_ic"]
        u = field_u(model, x, torch.zeros_like(x), batch)
        assert torch.allclose(u, batch["u_ic"])
        assert ch_ic(model, batch, None).item() < 1e-28
    finally:
        torch.set_default_dtype(old)


def test_soft_ic_is_the_default():
    cfg = OmegaConf.load(REPO / "configs/case/peakon2_field.yaml")
    assert not peakon_field_case(cfg, "cpu")["hard_ic"]
