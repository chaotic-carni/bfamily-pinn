"""Peak tracking: single-peak trajectory, multi-peak tracking with and without a height filter,
and the eval tracker's peak heights, on exact peakon fields and random networks."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case, peakon_field_eval, peakon_field_tracker
from bpinn.diagnostics.fields import peakon_field, peakon_sum_field
from bpinn.diagnostics.loss_eval import peak_position
from bpinn.diagnostics.trajectory import peak_trajectory, peaks_trajectory
from bpinn.models import build_model
from bpinn.physics.peakons import u_from_peakons
from bpinn.reference.rk_solver import solve_peakons

REPO = Path(__file__).resolve().parent.parent
MODEL_CFG = OmegaConf.load(REPO / "configs/model/field_mlp.yaml")


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def case(name, **overrides):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    for key, value in overrides.items():
        cfg[key] = value
    return cfg


def reference(name, times):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    batch = peakon_field_case(cfg, "cpu")
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), times, b=float(cfg.b))
    assert ref.success
    x_min, x_max = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    return cfg, ref, x_min, x_max


def test_peak_trajectory_of_the_exact_peakon(float64):
    t = np.linspace(0.0, 5.0, 201)
    # default grid of the training domain: position to within the grid spacing
    q, _ = peak_trajectory(peakon_field(1.0, 0), None, t, -8.0, 13.0)
    assert np.abs(q - t).max() <= 21.0 / 20000
    # a grid with spacing 1e-3 contains every t: the height is then exact
    q, h = peak_trajectory(peakon_field(1.0, 0), None, t, -8.0, 13.0, n=21001)
    assert np.abs(q - t).max() <= 1e-3
    assert np.abs(h - 1.0).max() < 1e-6


@pytest.mark.parametrize("name", ["peakon1_field", "peakon1_field_hard"])
def test_peak_trajectory_agrees_with_peak_position_on_a_model(float64, name):
    batch = peakon_field_case(case(name, n_f=50), "cpu")
    torch.manual_seed(0)
    model = build_model(MODEL_CFG)
    q, h = peak_trajectory(model, batch, [0.0, 5.0], -8.0, 13.0)
    assert q[1] == peak_position(model, 5.0, -8.0, 13.0, batch=batch)
    assert q[0] == peak_position(model, 0.0, -8.0, 13.0, batch=batch)
    x = torch.linspace(-8.0, 13.0, 20001).reshape(-1, 1)
    with torch.no_grad():
        u = model(torch.cat([(x - batch["x_shift"]) / batch["x_scale"], torch.zeros_like(x)], 1))
    if name == "peakon1_field":
        assert h[0] == pytest.approx(u.max().item(), rel=1e-14)


def test_tracker_has_heights_and_keeps_its_old_values(float64):
    cfg = case("peakon1_field", n_f=50, n_eval=11, n_h1=200)
    torch.manual_seed(0)
    model = build_model(MODEL_CFG)
    out = peakon_field_tracker(cfg, "cpu")(model)
    assert set(out) == {"rel_l2_u", "peak_pos_T", "peak_height_0", "peak_height_T"}
    batch = peakon_field_case(cfg, "cpu")
    _, metrics = peakon_field_eval(model, cfg, "cpu")
    assert out["rel_l2_u"] == pytest.approx(metrics["rel_l2_u"], rel=1e-12)
    assert out["peak_pos_T"] == peak_position(model, 5.0, -8.0, 13.0, batch=batch)
    _, h = peak_trajectory(model, batch, [0.0, 5.0], -8.0, 13.0)
    assert (out["peak_height_0"], out["peak_height_T"]) == (h[0], h[1])


def test_peaks_trajectory_on_the_exact_two_peakon_field(float64):
    times = np.linspace(0.0, 8.0, 9)
    _, ref, x_min, x_max = reference("peakon2_field", times)
    field = peakon_sum_field(times, ref.q, ref.p)
    n = 40001
    q_hat, h_hat = peaks_trajectory(field, None, times, x_min, x_max, n_peaks=2)
    assert q_hat.shape == h_hat.shape == (9, 2)
    delta = (x_max - x_min) / (n - 1)
    assert np.abs(q_hat - ref.q).max() <= delta + 1e-12
    tips = np.stack([u_from_peakons(torch.from_numpy(ref.q[k]), torch.from_numpy(ref.q[k]),
                                    torch.from_numpy(ref.p[k])).numpy() for k in range(9)])
    # the argmax is at most half a grid step from the nearest grid point to the tip, and |u_x| <= u
    assert np.abs(h_hat - tips).max() <= tips.max() * delta / 2 + 1e-12
    # the heights are the field values at the positions found
    at_found = np.stack([u_from_peakons(torch.from_numpy(q_hat[k]), torch.from_numpy(ref.q[k]),
                                        torch.from_numpy(ref.p[k])).numpy() for k in range(9)])
    assert np.abs(h_hat - at_found).max() <= 1e-12


def test_peaks_trajectory_with_one_peak_agrees_with_peak_trajectory(float64):
    times = np.linspace(0.0, 5.0, 11)
    q1, h1 = peaks_trajectory(peakon_field(1.0, 0.1), None, times, -8.0, 13.0, n_peaks=1, n=20001)
    q, h = peak_trajectory(peakon_field(1.0, 0.1), None, times, -8.0, 13.0, n=20001)
    assert np.array_equal(q1[:, 0], q) and np.array_equal(h1[:, 0], h)


def test_peaks_trajectory_fills_nan_when_peaks_are_missing(float64):
    q, h = peaks_trajectory(peakon_field(1.0, 0.1), None, [0.0, 1.0], -8.0, 13.0, n_peaks=2)
    assert np.isnan(q).all() and np.isnan(h).all()


def test_min_height_ignores_a_tiny_wiggle(float64):
    peak = peakon_field(1.0, 0.1)

    def field(x, t):   # one real peak at x = t plus a 1e-4 bump near the right edge
        return peak(x, t) + 1e-4 * torch.exp(-((x - 12.0) / 0.05) ** 2)

    times = [0.0, 1.0, 2.0]
    q, h = peaks_trajectory(field, None, times, -8.0, 13.0, n_peaks=2)
    assert not np.isnan(q).any()                        # without the filter the wiggle is a peak
    assert np.abs(q[:, 1] - 12.0).max() < 0.01 and h[:, 1].max() < 1e-3
    q, h = peaks_trajectory(field, None, times, -8.0, 13.0, n_peaks=2, min_height=0.05)
    assert np.abs(q[:, 0] - np.array(times)).max() <= 21.0 / 40000
    assert np.all(h[:, 0] > 0.9)
    assert np.isnan(q[:, 1]).all() and np.isnan(h[:, 1]).all()
    # default min_height = 0 keeps the unfiltered result exactly
    q0, h0 = peaks_trajectory(field, None, times, -8.0, 13.0, n_peaks=2, min_height=0)
    q1, h1 = peaks_trajectory(field, None, times, -8.0, 13.0, n_peaks=2)
    assert np.array_equal(q0, q1) and np.array_equal(h0, h1)
