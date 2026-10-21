"""Tests for bpinn.physics: every check here compares against something independent
(hand-computed numbers, autograd of the Hamiltonian, a known limit, or the paper)."""

import math

import pytest
import torch

from bpinn.physics.exact import KINK_U0_H1_SQ, TravellingWave, kink_u0, single_peakon
from bpinn.physics.norms import h1_distance, h1_error_vs_function, h1_norm_sq
from bpinn.physics.peakons import hamiltonian, peakon_rhs, total_momentum, u_from_peakons
from bpinn.physics.periodic import (
    periodic_hamiltonian,
    periodic_kernel,
    periodic_peakon_rhs,
    periodic_u_from_peakons,
)
from bpinn.physics.projection import collocation_momenta, smooth_momenta

F64 = torch.float64


def t(*values):
    return torch.tensor(values, dtype=F64)


# ---------------------------------------------------------------- peakon_rhs

def test_rhs_two_peakons_hand_values():
    # Worked by hand on 2026-09-23: q = [0, 1], p = [1, 2].
    q_dot, p_dot = peakon_rhs(t(0, 1), t(1, 2))
    e = math.exp(-1)
    assert torch.allclose(q_dot, t(1 + 2 * e, e + 2))
    assert torch.allclose(p_dot, t(-2 * e, 2 * e))


def test_rhs_b_factor_scales_pdot_only():
    q, p = t(0, 1, 3), t(1, 2, 0.5)
    qd2, pd2 = peakon_rhs(q, p, b=2.0)
    qd3, pd3 = peakon_rhs(q, p, b=3.0)
    assert torch.allclose(qd2, qd3)
    assert torch.allclose(pd3, 2 * pd2)


def test_rhs_three_peakons_known_values():
    q_dot, p_dot = peakon_rhs(t(0, 1, 3), t(1, 2, 0.5))
    assert torch.allclose(q_dot, t(1.7607, 2.4355, 0.8205), atol=1e-4)
    assert torch.allclose(p_dot, t(-0.7607, 0.6004, 0.1602), atol=1e-4)


def test_rhs_single_peakon_moves_at_its_height():
    q_dot, p_dot = peakon_rhs(t(0.3), t(1.7), b=3.0)
    assert torch.allclose(q_dot, t(1.7))
    assert torch.allclose(p_dot, t(0.0))


def test_rhs_batched_equals_one_by_one():
    torch.manual_seed(0)
    Q, P = torch.randn(7, 4, dtype=F64), torch.rand(7, 4, dtype=F64)
    qd, pd = peakon_rhs(Q, P)
    assert qd.shape == pd.shape == (7, 4)
    for k in range(7):
        qk, pk = peakon_rhs(Q[k], P[k])
        assert torch.allclose(qd[k], qk) and torch.allclose(pd[k], pk)


def test_rhs_conserves_total_momentum_any_b():
    torch.manual_seed(1)
    Q, P = torch.randn(50, 6, dtype=F64), torch.rand(50, 6, dtype=F64)
    for b in (2.0, 3.0, 0.5):
        _, pd = peakon_rhs(Q, P, b)
        assert pd.sum(-1).abs().max() < 1e-13


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_rhs_is_hamiltonian_at_b2(seed):
    """Route B: autograd of H must reproduce the hand-written RHS (Hamilton's equations)."""
    torch.manual_seed(seed)
    q = torch.randn(5, dtype=F64).requires_grad_()
    p = torch.rand(5, dtype=F64).requires_grad_()
    dH_dq, dH_dp = torch.autograd.grad(hamiltonian(q, p), (q, p))
    q_dot, p_dot = peakon_rhs(q.detach(), p.detach())
    assert torch.allclose(q_dot, dH_dp)
    assert torch.allclose(p_dot, -dH_dq)


# ---------------------------------------------------------------- invariants, reconstruction

def test_hamiltonian_and_momentum_values_and_shapes():
    assert torch.isclose(hamiltonian(t(0, 1), t(1, 2)), t(0.5 * (5 + 4 * math.exp(-1)))[0])
    assert torch.isclose(hamiltonian(t(0, 1, 3), t(1, 2, 0.5)), t(3.5210)[0], atol=1e-4)
    assert total_momentum(t(1, 2, 0.5)).item() == 3.5
    Q, P = torch.randn(5, 3, dtype=F64), torch.rand(5, 3, dtype=F64)
    assert hamiltonian(Q, P).shape == (5,)
    assert total_momentum(P).shape == (5,)


def test_u_from_peakons_values_shapes_and_self_consistency():
    x, q, p = t(-1, 0, 1, 2), t(0, 1, 3), t(1, 2, 0.5)
    assert torch.allclose(u_from_peakons(x, q, p), t(0.6477, 1.7607, 2.4355, 1.0550), atol=1e-4)
    # u at the peaks is exactly the peak velocity qdot
    assert torch.allclose(u_from_peakons(q, q, p), peakon_rhs(q, p)[0])
    Q, P = torch.stack([q, q + 0.5]), torch.stack([p, p])
    assert u_from_peakons(x, Q, P).shape == (2, 4)


# ---------------------------------------------------------------- periodic

def test_periodic_kernel_is_periodic_and_tends_to_line_kernel():
    z = torch.linspace(-3, 3, 13, dtype=F64)
    a = 6.5
    assert torch.allclose(periodic_kernel(z, a), periodic_kernel(z + a, a))
    assert torch.allclose(periodic_kernel(z, 200.0), torch.exp(-z.abs()), atol=1e-12)


def test_periodic_kernel_equals_sum_of_copies():
    z, a = t(0.0, 0.7, 2.9, -1.3), 4.0
    copies = sum(torch.exp(-(z + k * a).abs()) for k in range(-60, 61))
    assert torch.allclose(periodic_kernel(z, a), copies)


def test_periodic_rhs_reduces_to_line_rhs_for_large_period():
    q, p = t(0, 1, 3), t(1, 2, 0.5)
    qd, pd = peakon_rhs(q, p, b=3.0)
    qd_per, pd_per = periodic_peakon_rhs(q, p, period=200.0, b=3.0)
    assert torch.allclose(qd, qd_per) and torch.allclose(pd, pd_per)


def test_periodic_rhs_is_hamiltonian_at_b2():
    torch.manual_seed(3)
    a = 6.0
    q = (torch.rand(6, dtype=F64) * a).requires_grad_()
    p = torch.rand(6, dtype=F64).requires_grad_()
    dH_dq, dH_dp = torch.autograd.grad(periodic_hamiltonian(q, p, a), (q, p))
    qd, pd = periodic_peakon_rhs(q.detach(), p.detach(), a)
    assert torch.allclose(qd, dH_dp) and torch.allclose(pd, -dH_dq)


def test_periodic_u_at_peaks_equals_qdot():
    q, p, a = t(0.5, 2.0, 4.1), t(1.0, 0.3, 0.7), 5.0
    assert torch.allclose(periodic_u_from_peakons(q, q, p, a), periodic_peakon_rhs(q, p, a)[0])


# ---------------------------------------------------------------- H^1 norms

def test_h1_norm_of_one_peakon_matches_integral():
    # u = p e^{-|x|}: int u^2 = p^2, int u_x^2 = p^2, so ||u||^2 = 2 p^2
    assert torch.isclose(h1_norm_sq(t(0.4), t(1.5)), t(2 * 1.5**2)[0])


def test_h1_norms_match_quadrature():
    q, p = t(-1.0, 0.5, 2.0), t(0.8, 1.2, 0.4)
    x = torch.linspace(-40, 40, 800_001, dtype=F64)
    u = u_from_peakons(x, q, p)
    ux = torch.gradient(u, spacing=(x,))[0]
    quad = torch.trapezoid(u**2 + ux**2, x)
    assert torch.isclose(h1_norm_sq(q, p), quad, rtol=1e-4)

    # distance to a smooth function f = kink_u0, via finite sums vs quadrature
    f, fx = kink_u0(x), torch.gradient(kink_u0(x), spacing=(x,))[0]
    quad_err = torch.sqrt(torch.trapezoid((u - f) ** 2 + (ux - fx) ** 2, x))
    exact_err = h1_error_vs_function(q, p, kink_u0(q), KINK_U0_H1_SQ)
    # quadrature misses the tail of u0 beyond |x| = 40 (~1e-3 of the norm)
    assert torch.isclose(exact_err, quad_err, rtol=2e-3)


def test_h1_distance_is_zero_for_identical_and_symmetric():
    q, p = t(0, 1, 3), t(1, 2, 0.5)
    assert h1_distance(q, p, q, p).item() < 1e-7
    q2, p2 = t(0.1, 1.2), t(1.1, 2.3)
    assert torch.isclose(h1_distance(q, p, q2, p2), h1_distance(q2, p2, q, p))


def test_kink_u0_h1_constant_matches_quadrature():
    from scipy.integrate import quad

    # integrand on x >= 0 (u0 is even); u0_x = -20 / (3 + x)^3 there
    value, _ = quad(lambda x: 100 / (3 + x) ** 4 + 400 / (3 + x) ** 6, 0, math.inf)
    assert math.isclose(KINK_U0_H1_SQ, 2 * value, rel_tol=1e-10)


# ---------------------------------------------------------------- initialisation (Props 3.2, 4.1)

def test_collocation_interpolates_u0_at_peaks():
    q = torch.linspace(-30, 30, 61, dtype=F64)
    p = collocation_momenta(q, kink_u0(q))
    assert torch.allclose(u_from_peakons(q, q, p), kink_u0(q))
    assert (p > 0).all()  # m0 >= 0 -> no antipeakons (paper Thm 3.1 regime)


def test_collocation_periodic_interpolates():
    a = 6.0
    q = torch.arange(12, dtype=F64) * a / 12
    f = 1.5 + 0.3 * torch.cos(2 * math.pi * q / a)
    p = collocation_momenta(q, f, period=a)
    assert torch.allclose(periodic_u_from_peakons(q, q, p, a), f)


def test_smooth_momenta_formula():
    assert torch.allclose(smooth_momenta(t(2.0, 4.0), 0.5), t(0.5, 1.0))


def test_paper_table2_t0_errors():
    """Holden-Raynaud Table 2, t = 0 row: 0.27, 0.14 (collocation on [-30, 30])."""
    for N, paper in [(61, 0.27), (127, 0.14)]:
        q = torch.linspace(-30, 30, N, dtype=F64)
        p = collocation_momenta(q, kink_u0(q))
        err = h1_error_vs_function(q, p, kink_u0(q), KINK_U0_H1_SQ).item()
        assert round(err, 2) == paper


# ---------------------------------------------------------------- exact solutions

def test_single_peakon_formula():
    q, p = single_peakon(t(0.0, 1.0, 2.5), 0.3, 1.7)
    assert q.shape == p.shape == (3, 1)
    assert torch.allclose(q[:, 0], t(0.3, 2.0, 4.55))
    assert torch.allclose(p[:, 0], t(1.7, 1.7, 1.7))


def test_travelling_wave_period_and_turning_points():
    w = TravellingWave()
    # period from an independent quadrature of the energy integral (see guide): 6.4695469424
    assert math.isclose(w.period, 6.469546942, rel_tol=1e-8)
    assert math.isclose(float(w.f(0.0)), 1.0, abs_tol=1e-10)
    assert math.isclose(float(w.f(w.period / 2)), 2.0, abs_tol=1e-9)  # max of f is exactly 2
    assert math.isclose(float(w.f(1.3)), float(w.f(1.3 + w.period)), abs_tol=1e-10)


def test_paper_table1_t0_errors():
    """Holden-Raynaud Table 1, t = 0 row: 1.48, 0.76, 0.38 (Prop 4.1 on the wave)."""
    w = TravellingWave()
    a = w.period
    for n, paper in [(5, 1.48), (10, 0.76), (20, 0.38)]:
        q = torch.arange(n, dtype=F64) * a / n
        p = smooth_momenta(torch.from_numpy(w.m0(q.numpy())), a / n)
        err = h1_error_vs_function(q, p, torch.from_numpy(w.f(q.numpy())), w.h1_sq, period=a)
        assert round(err.item(), 2) == paper
