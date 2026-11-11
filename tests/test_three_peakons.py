r"""The three-peakon case peakon3_field_nl_dense_iccrest on its exact field: RK reference, training
domain, ch_erate, and the crest measures with three crests (trajectory, heights, lags, IC at the
crests, crest sharpness and tip width of the tallest crest, energy-budget strips). CPU, float64."""

import math
from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.analysis.measure import measure_context, reference_context
from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.fields import reference_network
from bpinn.losses.ch_field import ch_erate_of_field, energy_rate_of_field, erate_E0, erate_rows, peakon_energy
from bpinn.reference.rk_solver import solve_peakons

REPO = Path(__file__).resolve().parent.parent
CASE = REPO / "configs/case/peakon3_field_nl_dense_iccrest.yaml"


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def test_reference_and_domain(float64):
    cfg = OmegaConf.load(CASE)
    t = np.linspace(0.0, float(cfg.t_max), 8001)
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), t, b=float(cfg.b))
    assert ref.success
    gaps = np.diff(ref.q, axis=1)
    print(f"min gaps {gaps.min(0)} at t {t[gaps.argmin(0)]}; q(T) {ref.q[-1]}; p(T) {ref.p[-1]}")
    assert gaps.min() > 1.0                                   # order kept, crests apart
    assert np.argmax(ref.p[-1]) == 2                          # the tall peakon ends in front
    H = [(p[:, None] * p[None, :] * np.exp(-np.abs(q[:, None] - q[None, :]))).sum() for q, p in zip(ref.q, ref.p)]
    assert np.ptp(H) < 1e-8
    batch = peakon_field_case(cfg, "cpu")
    x_min, x_max = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    print(f"domain [{x_min:.4f}, {x_max:.4f}]")
    assert x_min == pytest.approx(min(cfg.q0) - cfg.x_pad) and x_max == pytest.approx(ref.q[-1].max() + cfg.x_pad, abs=1e-3)
    assert len(erate_rows(batch)) == 81


def test_exact_field_energy_rate(float64):
    cfg = OmegaConf.load(CASE)
    batch = peakon_field_case(cfg, "cpu")
    net, _, _ = reference_network(cfg, "cpu")
    E0 = 2 * sum(pi * pj * math.exp(-abs(qi - qj)) for qi, pi in zip(cfg.q0, cfg.p0) for qj, pj in zip(cfg.q0, cfg.p0))
    assert erate_E0(batch) == pytest.approx(E0, rel=1e-14) and peakon_energy(list(cfg.q0), list(cfg.p0)) == pytest.approx(E0)
    value = ch_erate_of_field(net.field, batch).item()
    print(f"exact field: ch_erate = {value:.3e}, max |2 int m R dx| = {energy_rate_of_field(net.field, batch).abs().max().item():.3e}")
    assert value < 1e-12


def test_three_crest_measures_on_the_exact_field(float64):
    cfg = OmegaConf.load(CASE)
    ctx = reference_context(cfg, "cpu", 41)
    out = measure_context(ctx, [
        {"name": "peaks_trajectory", "n_peaks": 3, "min_height": 0.05, "long": {"q": "q{i}", "h": "h{i}"}},
        {"name": "reference_trajectory", "long": {"q": "q{i}_ref", "h": "h{i}_ref"}},
        {"name": "height_at", "t": 0, "columns": ["h0_1", "h0_2", "h0_3"]},
        {"name": "position_error_at", "t": "T", "signed": True, "columns": ["lag1", "lag2", "lag3"]},
        {"name": "n_missing", "times_column": "n_times"}, "ic_at_crests",
        {"name": "crest_sharpness", "delta": 0.05, "t0": 0.5}, "tip_width",
        {"name": "energy_budget", "n_t": 21, "nx": 2401, "deltas": [0.1, 0.5], "min_height": 0.05}])
    print({k: round(v, 6) for k, v in out.items()})
    assert out["n_missing"] == 0 and out["n_times"] == 41
    assert all(abs(out[f"lag{i}"]) < 1e-3 for i in (1, 2, 3))
    assert all(out[f"u0err_c{i}"] < 1e-12 for i in (1, 2, 3))
    for i in (1, 2, 3):
        assert np.abs(ctx.long[f"h{i}"] - ctx.long[f"h{i}_ref"]).max() < 2e-3
        assert np.abs(ctx.long[f"jump{i}"] / ctx.long[f"jump{i}_ex"] - math.exp(-0.05)).max() < 0.05   # neighbours add up to ~0.03
    assert out["jump_ratio_mean"] == pytest.approx(math.exp(-0.05), abs=0.02) and out["jump_ratio_n"] == int((ctx.t >= 0.5).sum())
    assert out["eps_mean"] < 0.01 and out["eps_n"] == 41
    assert all(0.0 < out[f"strip_frac_d{d:g}"] < 0.2 for d in (0.1, 0.5))
