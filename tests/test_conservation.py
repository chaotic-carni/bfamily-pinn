"""Conserved quantities $M$, $E$ on exact peakon sums, and detection of a drift."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.conservation import conserved_quantities
from bpinn.diagnostics.fields import peakon_sum_field
from bpinn.physics.norms import h1_norm_sq
from bpinn.reference.rk_solver import solve_peakons

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def reference(name, times):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    batch = peakon_field_case(cfg, "cpu")
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), times, b=float(cfg.b))
    assert ref.success
    x_min, x_max = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    return cfg, ref, x_min, x_max


@pytest.mark.parametrize("name", ["peakon1_field", "peakon2_field"])
def test_conserved_quantities_of_exact_peakons(float64, name):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    times = np.linspace(0.0, float(cfg.t_max), 6)
    _, ref, x_min, x_max = reference(name, times)
    # an exact kink exactly on a grid node gets u_x = sign(0) = 0 from autograd there (an O(delta)
    # error of the test field, not of a smooth network), so the test times keep peaks off the nodes
    cell = (ref.q - x_min) / ((x_max - x_min) / 8000)
    assert np.abs(cell - np.round(cell)).min() > 0.05
    M, E = conserved_quantities(peakon_sum_field(times, ref.q, ref.p), None, times, x_min, x_max)
    p0 = torch.tensor(list(cfg.p0), dtype=torch.float64)
    M_exact = 2 * p0.sum().item()
    E_exact = h1_norm_sq(torch.tensor(list(cfg.q0), dtype=torch.float64), p0).item()
    assert np.abs(M / M_exact - 1).max() < 1e-3
    assert np.abs(E / E_exact - 1).max() < 1e-3


def test_conservation_drift_is_detected(float64):
    times = np.linspace(0.0, 8.0, 9)
    _, ref, x_min, x_max = reference("peakon2_field", times)
    p = ref.p.copy()
    p[times > 4.0] *= 0.9
    M, E = conserved_quantities(peakon_sum_field(times, ref.q, p), None, times, x_min, x_max)
    assert np.abs(M - M[0]).max() / M[0] > 0.05
    assert np.abs(E - E[0]).max() / E[0] > 0.05
