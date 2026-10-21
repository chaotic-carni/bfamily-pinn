"""Tests for the classical reference solver (bpinn.reference.rk_solver)."""

import numpy as np
import torch

from bpinn.physics.exact import TravellingWave, kink_u0, single_peakon
from bpinn.physics.norms import h1_distance, h1_error_vs_function
from bpinn.physics.projection import collocation_momenta, smooth_momenta
from bpinn.reference.rk_solver import solve_peakons

F64 = torch.float64


def test_single_peakon_matches_exact_solution():
    times = np.linspace(0, 5, 11)
    for b in (2.0, 3.0):
        traj = solve_peakons([0.3], [1.7], times, b=b)
        q_exact, p_exact = single_peakon(torch.from_numpy(times), 0.3, 1.7)
        assert traj.success
        assert np.abs(traj.q - q_exact.numpy()).max() < 1e-12
        assert np.abs(traj.p - p_exact.numpy()).max() < 1e-12


def test_invariants_conserved_and_order_kept():
    # 4 positive peakons: sum(p) and H conserved at b=2, peaks never cross (paper Lemma 2.3)
    traj = solve_peakons([-3.0, -1.0, 0.5, 4.0], [2.0, 0.4, 1.1, 0.3], np.linspace(0, 20, 41))
    drift = traj.invariant_drift()
    assert drift["momentum"] < 1e-13
    assert drift["hamiltonian"] < 1e-8
    assert (np.diff(traj.q, axis=1) > 0).all()
    assert (traj.p > 0).all()


def test_momentum_conserved_for_b3_but_not_H():
    traj = solve_peakons([-2.0, 0.0, 1.5], [1.5, 0.5, 1.0], np.linspace(0, 6, 13), b=3.0)
    drift = traj.invariant_drift()
    assert drift["momentum"] < 1e-13
    assert drift["hamiltonian"] > 1e-4  # the CH Hamiltonian is NOT an invariant at b=3


def test_two_peakon_overtaking_transfers_momentum():
    # Tall peakon behind a short one: they never cross; the momenta end up exchanged
    traj = solve_peakons([0.0, 5.0], [2.0, 0.5], np.linspace(0, 20, 5))
    assert traj.q[-1, 0] < traj.q[-1, 1]
    assert np.allclose(traj.p[-1], [0.5, 2.0], atol=0.01)


def test_solution_converges_as_tolerance_tightens():
    q0, p0 = [-2.0, 0.0, 1.0], [1.0, 2.0, 0.7]
    loose = solve_peakons(q0, p0, [0.0, 8.0], rtol=1e-6, atol=1e-8)
    tight = solve_peakons(q0, p0, [0.0, 8.0], rtol=1e-12, atol=1e-14)
    tighter = solve_peakons(q0, p0, [0.0, 8.0], rtol=1e-13, atol=1e-15)
    err_loose = np.abs(loose.q[-1] - tighter.q[-1]).max()
    err_tight = np.abs(tight.q[-1] - tighter.q[-1]).max()
    assert err_tight < 1e-10 < err_loose * 10  # tightening the tolerance actually helps


def test_accepts_tensors():
    traj = solve_peakons(torch.tensor([0.0, 1.0], dtype=F64), torch.tensor([1.0, 2.0], dtype=F64),
                         torch.tensor([0.0, 1.0], dtype=F64))
    assert traj.q.shape == (2, 2)


def test_paper_table1_t2_errors():
    """Holden-Raynaud Table 1, t = 2 row: 1.31, 0.68 (travelling wave, periodic)."""
    w = TravellingWave()
    a = w.period
    for n, paper in [(5, 1.31), (10, 0.68)]:
        q0 = torch.arange(n, dtype=F64) * a / n
        p0 = smooth_momenta(torch.from_numpy(w.m0(q0.numpy())), a / n)
        traj = solve_peakons(q0, p0, [0.0, 2.0], period=a)
        qT, pT = torch.from_numpy(traj.q[-1]), torch.from_numpy(traj.p[-1])
        err = h1_error_vs_function(qT, pT, torch.from_numpy(w.u(qT.numpy(), 2.0)), w.h1_sq, period=a)
        assert round(err.item(), 2) == paper


def test_paper_table2_t10_first_entry():
    """Holden-Raynaud Table 2, t = 10: 61 peakons vs a fine reference gives ~0.58.

    Uses a 501-peakon reference to keep the test fast (the full table uses 1001).
    """
    def final(N):
        q0 = torch.linspace(-30, 30, N, dtype=F64)
        traj = solve_peakons(q0, collocation_momenta(q0, kink_u0(q0)), [0.0, 10.0])
        return torch.from_numpy(traj.q[-1]), torch.from_numpy(traj.p[-1])

    err = h1_distance(*final(61), *final(501)).item()
    assert abs(err - 0.58) < 0.02
