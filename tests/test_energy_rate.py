r"""The energy-rate term ch_erate: $2\int mR\,dx$ against an analytic $dE/dt$, the exact peakon, the exact
row-chunked gradient, and a short CLI run with it (and the kink model) under mixed precision. CPU."""

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.fields import peakon_field
from bpinn.losses.ch_field import (ch_erate_chunked, ch_erate_of_field, energy_rate_of_field, erate_E0, energy_rate_rows,
                                   erate_rows, model_field, nonlocal_weights, peakon_energy)
from bpinn.models.mlp import MLP, KinkMLP
from bpinn.training.trainer import loss_and_backward

REPO = Path(__file__).resolve().parent.parent
SMALL = {"nl_nx": 41, "nl_nt": 9, "nl_times": "uniform", "erate_nt": 5, "n_ic": 40, "n_bc": 10, "n_f": 50}


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def grid_batch(x_min, x_max, nx, T, nt, E0):
    return {"nl_x": torch.linspace(x_min, x_max, nx).reshape(-1, 1),
            "nl_t": torch.linspace(0.0, T, nt).reshape(-1, 1),
            "nl_w": torch.from_numpy(nonlocal_weights(x_min, x_max, nx)),
            "t_max": T, "erate_E0": E0, "erate_nt": nt}


def test_energy_rate_equals_analytic_dE_dt_on_gaussians(float64):
    # A(t) exp(-(x - c(t))^2): E = A^2 sqrt(2 pi), so dE/dt = 2 A A' sqrt(2 pi) (independent of D1's measure)
    T, nt = 2.0, 5
    b = grid_batch(-10.0, 14.0, 4801, T, nt, 1.0)
    t = b["nl_t"][:, 0].numpy()
    grow = lambda x, t: (1.0 + 0.3 * t) * torch.exp(-(x - 1.75 - 0.3 * t) ** 2)
    rate = energy_rate_rows(grow, b, list(range(nt))).numpy()
    exact = 2.0 * (1.0 + 0.3 * t) * 0.3 * math.sqrt(2.0 * math.pi)
    print(f"growing Gaussian: max rel diff {np.abs(rate / exact - 1).max():.2e}")
    assert np.abs(rate / exact - 1).max() < 1e-4
    # the brief's control field e^{-(x - s t)^2} with s = 0.7 (not its speed): a translating shape keeps
    # its energy, so the exact rate is 0 although R != 0; the term is 0 to rounding
    shift = lambda x, t: torch.exp(-(x - 0.7 * t) ** 2)
    rate0 = energy_rate_rows(shift, b, list(range(nt))).numpy()
    print(f"translating Gaussian: max |2 int m R dx| = {np.abs(rate0).max():.2e}")
    assert np.abs(rate0).max() < 1e-8


def test_exact_peakon_has_zero_energy_rate(float64):
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"),
                          {"nl_times": "uniform", "nl_nt": 81})
    batch = peakon_field_case(cfg, "cpu")
    assert "erate_E0" not in batch and erate_E0(batch) == pytest.approx(2.0)   # 2 p^2, p = 1
    assert len(erate_rows(batch)) == 81
    value = ch_erate_of_field(peakon_field(1.0, 0), batch).item()
    rates = energy_rate_of_field(peakon_field(1.0, 0), batch)
    print(f"exact peakon: ch_erate = {value:.3e}, max |2 int m R dx| = {rates.abs().max().item():.3e}")
    assert value < 1e-12


def test_peakon_energy_and_time_checks(float64):
    assert peakon_energy([0.0, 4.0], [2.0, 0.5]) == pytest.approx(2 * (4 + 0.25 + 2 * 1.0 * math.exp(-4)))
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"), SMALL)
    assert erate_rows(peakon_field_case(cfg, "cpu")) == [0, 2, 4, 6, 8]
    for bad in ({"erate_nt": 4}, {"nl_times": "random"}):
        with pytest.raises(ValueError):
            erate_rows(peakon_field_case(OmegaConf.merge(cfg, bad), "cpu"))


def small_batch(chunk):
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"), SMALL, {"nl_chunk": chunk})
    return peakon_field_case(cfg, "cpu")


def models(seed=0):
    torch.manual_seed(seed)
    mlp = MLP(2, 1, 16, 3, "tanh")
    torch.manual_seed(seed)
    kink = KinkMLP(2, 1, 16, 3, "tanh", kink_units=4)
    with torch.no_grad():
        kink.kink_out.weight.normal_()       # kinks switched on
        kink.rho.uniform_(-3.0, 0.0)
    return {"mlp": mlp, "kink": kink}


def flat_grad(model):
    return torch.cat([p.grad.reshape(-1) for p in model.parameters()])


@pytest.mark.parametrize("arch", ["mlp", "kink"])
def test_chunked_gradient_equals_single_graph(float64, arch):
    whole = small_batch(0)
    model = models()[arch]
    loss = ch_erate_of_field(model_field(model, whole), whole)
    (0.7 * loss).backward()
    g0 = flat_grad(model)
    for chunk in (41 * 2, 41 * 5, 100):      # 2, 5 and 2 time rows per chunk
        model = models()[arch]
        value = ch_erate_chunked(model, small_batch(chunk), None, 0.7)
        g = flat_grad(model)
        err = ((g - g0).abs().max() / g0.abs().max()).item()
        print(f"{arch} chunk {chunk}: rel grad diff {err:.2e}, value {value.item():.6e} vs {loss.item():.6e}")
        assert err < 1e-10
        assert abs(value.item() - loss.item()) <= 1e-12 * abs(loss.item())
    # through the trainer, with ch_nonlocal's two-pass gradient alongside
    terms = [{"name": "ch_nonlocal", "weight": 1.0}, {"name": "ch_ic", "weight": 1.0}, {"name": "ch_erate", "weight": 0.7}]
    grads = []
    for chunk in (0, 82):
        model = models()[arch]
        loss_and_backward(model, small_batch(chunk), terms, None)
        grads.append(flat_grad(model))
    assert ((grads[1] - grads[0]).abs().max() / grads[0].abs().max()).item() < 1e-10


def test_short_cli_run_with_erate_and_kinks(tmp_path):
    run_dir = tmp_path / "runs" / "sandbox" / "erate_kink"
    cmd = [sys.executable, "-m", "bpinn.run", "note=pytest", "device=cpu", "tracking.mlflow=false",
           "case=peakon1_field_nl", "model=field_mlp_kink", "loss=ch_nonlocal_erate01", "optim=peakon_fast2",
           "precision=mixed", "dtype=float64", "optim.stages.0.iters=4", "optim.stages.1.iters=2",
           "optim.stages.1.max_iter=3", "log_every=1", "case.nl_nx=81", "case.nl_nt=9", "++case.nl_times=uniform",
           "++case.erate_nt=5", "++case.nl_chunk=200", "case.n_f=50", f"hydra.run.dir={run_dir}"]
    result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr[-3000:]
    meta = json.loads((run_dir / "meta.json").read_text())
    assert meta["status"] == "finished"
    assert len(meta["kink_beta_final"]) == 8 and all(b > 1e-3 for b in meta["kink_beta_final"])
    metrics = (run_dir / "metrics.csv").read_text().splitlines()
    assert "ch_erate" in metrics[0].split(",")
