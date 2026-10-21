"""Periodic multipeakons on [0, a): the same physics as peakons.py with a different kernel.

On the line, each peakon is p * exp(-|x - q|). On a circle of length a (period a),
each peakon is p * G(x - q), where G is exp(-|z|) summed over all periodic copies
(Holden-Raynaud, section 4):

    G(z) = cosh(r - a/2) / sinh(a/2),    r = z mod a, in [0, a).

As a -> infinity, G(z) -> exp(-|z|), so these reduce to the functions in peakons.py.

Same conventions as peakons.py: pure torch, batched over leading axes,
q and p have shape (..., n), peaks are always the LAST axis.
"""

import math

import torch


def periodic_kernel(z, period):
    """G(z) = cosh(r - a/2) / sinh(a/2) with r = z mod a. Same shape as z."""
    r = torch.remainder(z, period)
    return torch.cosh(r - period / 2) / math.sinh(period / 2)


def periodic_kernel_slope(z, period):
    """dG/dz = sinh(r - a/2) / sinh(a/2), with the convention dG/dz = 0 at z = 0 mod a.

    G has a corner (the peak) at r = 0, like exp(-|z|) at z = 0. There the slope
    jumps from +1 to -1, and we use the average, 0 — the periodic analogue of
    sgn(0) = 0 in peakon_rhs. It only ever applies to the i = j (self) terms.
    """
    r = torch.remainder(z, period)
    slope = torch.sinh(r - period / 2) / math.sinh(period / 2)
    return torch.where(r == 0, torch.zeros_like(slope), slope)


def periodic_peakon_rhs(q, p, period, b=2.0):
    """Right-hand side of the 2n periodic multipeakon ODEs.

    qdot_i = sum_j p_j G(q_i - q_j)
    pdot_i = -(b - 1) p_i sum_j p_j G'(q_i - q_j)

    On the line G' = -sgn(z) exp(-|z|), which turns this into peakon_rhs exactly.
    q, p: (..., n). Returns (qdot, pdot), each shaped like q.
    """
    q_diff = q[..., :, None] - q[..., None, :]
    G = periodic_kernel(q_diff, period)
    G_slope = periodic_kernel_slope(q_diff, period)
    q_dot = (p[..., None, :] * G).sum(-1)
    p_dot = -(b - 1) * p * (p[..., None, :] * G_slope).sum(-1)
    return q_dot, p_dot


def periodic_hamiltonian(q, p, period):
    """H_per = 1/2 sum_ij p_i p_j G(q_i - q_j). q, p: (..., n) -> (...)."""
    q_diff = q[..., :, None] - q[..., None, :]
    G = periodic_kernel(q_diff, period)
    p_ij = p[..., :, None] * p[..., None, :]
    return 0.5 * (p_ij * G).sum((-2, -1))


def periodic_u_from_peakons(x, q, p, period):
    """u(x) = sum_j p_j G(x - q_j). x: (m,) or (..., m); q, p: (..., n) -> (..., m)."""
    x_minus_q = x[..., :, None] - q[..., None, :]
    return (p[..., None, :] * periodic_kernel(x_minus_q, period)).sum(-1)
