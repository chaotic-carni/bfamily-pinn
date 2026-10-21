"""Tests for the ODE-PINN (Milestone 10): model, loss, evaluator, and one CLI run."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakons import peakon_case, peakon_eval
from bpinn.losses.peakon import peakon_hamiltonian, peakon_momentum, peakon_ode, time_derivative
from bpinn.models.ode_pinn import ODEPINN

REPO = Path(__file__).resolve().parent.parent
F64 = torch.float64


def case(**overrides):
    cfg = {"name": "peakon", "id": "test", "n_peakons": 1, "q0": [0.3], "p0": [1.7], "b": 2.0,
           "period": None, "t_max": 4.0, "n_col": 50, "n_eval": 41, "n_x": 60}
    cfg.update(overrides)
    return OmegaConf.create(cfg)


def exact_single_peakon_model(p0):
    """An ODEPINN whose raw output is the constant [p0, 0]: then q = q0 + p0 t, p = p0,
    which is the exact 1-peakon solution. Used to check that loss and evaluator give ~0."""
    model = ODEPINN(1, 8, 1, "tanh").to(F64)
    model.forward = lambda tau: torch.tensor([[p0, 0.0]], dtype=F64).expand(tau.shape[0], 2)
    return model


@pytest.fixture(autouse=True)
def float64_default():
    old = torch.get_default_dtype()
    torch.set_default_dtype(F64)
    yield
    torch.set_default_dtype(old)


def test_initial_condition_is_exact_for_any_weights():
    torch.manual_seed(0)
    model = ODEPINN(3, 16, 2, "tanh")
    q0, p0 = torch.tensor([0.0, 1.0, 2.5]), torch.tensor([1.0, 0.5, 0.2])
    q, p = model.state(torch.zeros(1, 1), q0, p0, 5.0)
    assert torch.equal(q[0], q0) and torch.equal(p[0], p0)
    q, p = model.state(torch.rand(7, 1), q0, p0, 5.0)
    assert q.shape == p.shape == (7, 3)


def test_time_derivative_columnwise():
    t = torch.linspace(0, 2, 11).reshape(-1, 1).requires_grad_(True)
    y = torch.cat([torch.sin(t), t**2], dim=1)
    dy = time_derivative(y, t)
    assert torch.allclose(dy, torch.cat([torch.cos(t), 2 * t], dim=1))


def test_residual_is_zero_on_the_exact_solution():
    cfg = case()
    batch = peakon_case(cfg, "cpu")
    model = exact_single_peakon_model(1.7)
    assert peakon_ode(model, batch, None).item() < 1e-28
    assert peakon_momentum(model, batch, None).item() < 1e-28
    assert peakon_hamiltonian(model, batch, None).item() < 1e-28


def test_residual_of_a_frozen_peakon_is_its_speed_squared():
    # raw output 0 -> q stays at q0; the ODE wants dq/dt = p0, so residual = -p0 everywhere
    batch = peakon_case(case(), "cpu")
    model = ODEPINN(1, 8, 1, "tanh")
    model.forward = lambda tau: torch.zeros(tau.shape[0], 2, dtype=F64) * tau
    assert torch.isclose(peakon_ode(model, batch, None), torch.tensor(1.7**2))


def test_hamiltonian_loss_refuses_b_not_2():
    batch = peakon_case(case(b=3.0), "cpu")
    with pytest.raises(ValueError, match="b = 2"):
        peakon_hamiltonian(exact_single_peakon_model(1.7), batch, None)


def test_case_checks_peakon_count():
    with pytest.raises(ValueError, match="n_peakons"):
        peakon_case(case(n_peakons=2), "cpu")


def test_evaluator_reports_zero_error_for_exact_model():
    arrays, metrics = peakon_eval(exact_single_peakon_model(1.7), case(), "cpu")
    assert metrics["rel_l2_q"] < 1e-12 and metrics["rel_l2_p"] < 1e-12
    assert metrics["h1_rel_max"] < 1e-6
    assert arrays["q"].shape == arrays["q_ref"].shape == (41, 1)
    assert arrays["u"].shape == arrays["u_ref"].shape == (41, 60)


def test_cli_run_end_to_end(tmp_path):
    run_dir = tmp_path / "runs" / "holden_raynaud" / "test_run"
    cmd = [sys.executable, "-m", "bpinn.run", "note=pytest", "device=cpu", "tracking.mlflow=false",
           "family=holden_raynaud", "case=peakon2", "model=ode_pinn", "loss=peakon_ode",
           "optim=adam", "optim.stages.0.iters=20", "log_every=10", "dtype=float64",
           f"hydra.run.dir={run_dir}"]
    result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    meta = json.loads((run_dir / "meta.json").read_text())
    assert meta["status"] == "finished" and meta["dtype"] == "float64"
    assert {"rel_l2_q", "rel_l2_p", "h1_rel_final", "loss_peakon_ode"} <= meta["final"].keys()
