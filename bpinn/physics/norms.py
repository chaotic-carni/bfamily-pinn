"""Exact H^1 norms and distances for peakon sums (no quadrature).

The H^1 norm is ||u||^2 = integral of (u^2 + u_x^2) dx. It is the error measure
in Holden-Raynaud's Tables 1 and 2.

For a peakon sum u = sum_j p_j e^{-|x - q_j|}, the momentum m = u - u_xx is
2 sum_j p_j delta(x - q_j) (spikes at the peaks). Integrating by parts,
for any H^1 function f:

    <u, f>_{H^1} = integral of f * m dx = 2 sum_j p_j f(q_j)       (1)
    ||u||^2      = <u, u>_{H^1} = 2 sum_ij p_i p_j e^{-|q_i-q_j|} = 4 H   (2)

(2) is paper eq. (2.12). Both hold on the circle too, with G in place of
e^{-|z|} and H_per in place of H. So errors between peakon sums, or between a
peakon sum and a known function, are exact finite sums:

    ||u - f||^2 = ||u||^2 - 2 <u, f> + ||f||^2
"""

import torch

from bpinn.physics.peakons import hamiltonian
from bpinn.physics.periodic import periodic_hamiltonian


def h1_norm_sq(q, p, period=None):
    """||u||^2_{H^1} = 4 H for the peakon sum (q, p). (..., n) -> (...)."""
    if period is None:
        return 4 * hamiltonian(q, p)
    return 4 * periodic_hamiltonian(q, p, period)


def h1_inner(p, f_at_q):
    """<u, f>_{H^1} = 2 sum_j p_j f(q_j), from eq. (1). (..., n) -> (...)."""
    return 2 * (p * f_at_q).sum(-1)


def h1_error_vs_function(q, p, f_at_q, f_h1_sq, period=None):
    """||u - f||_{H^1} for a peakon sum u and a function f.

    f_at_q:  f evaluated at the peak positions, shape (..., n).
    f_h1_sq: ||f||^2_{H^1}, computed once elsewhere (analytically or by quadrature).
    """
    err_sq = h1_norm_sq(q, p, period) - 2 * h1_inner(p, f_at_q) + f_h1_sq
    return torch.sqrt(torch.clamp(err_sq, min=0.0))


def h1_distance(q1, p1, q2, p2, period=None):
    """||u1 - u2||_{H^1} between two peakon sums, via (2).

    u1 - u2 is itself a peakon sum: the peaks of u1 with momenta p1, together with
    the peaks of u2 with momenta -p2. So its norm is 4 H of the combined list.
    """
    q = torch.cat([q1, q2], dim=-1)
    p = torch.cat([p1, -p2], dim=-1)
    return torch.sqrt(torch.clamp(h1_norm_sq(q, p, period), min=0.0))
