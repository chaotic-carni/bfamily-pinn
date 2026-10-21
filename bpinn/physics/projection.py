"""Turning initial data u0(x) into peakons (Holden-Raynaud, Props 3.2 and 4.1).

Positions are chosen on a uniform grid by the caller; these functions choose the
momenta p so that the peakon sum approximates u0.

- Prop 3.2 (collocation, any admissible u0): choose p so the peakon sum passes
  EXACTLY through u0 at every peak: sum_j p_j K(q_i - q_j) = u0(q_i).
  That is a linear system A p = u0(q), with A_ij = K(q_i - q_j) symmetric
  positive definite. Works even when u0 has a kink (paper's Table 2).

- Prop 4.1 (smooth u0): no linear solve. p_i = (h / 2) * m0(q_i), where
  m0 = u0 - u0_xx and h is the grid spacing. The paper writes it for
  h = 1/n as p_i = m0(q_i) / (2n). Used for the paper's Table 1.
"""

import torch

from bpinn.physics.periodic import periodic_kernel


def collocation_momenta(q, u0_at_q, period=None):
    """Prop 3.2: solve A p = u0(q), A_ij = exp(-|q_i - q_j|) (or G on the circle).

    q, u0_at_q: (n,) tensors. Returns p: (n,).
    """
    q_diff = q[:, None] - q[None, :]
    if period is None:
        A = torch.exp(-torch.abs(q_diff))
    else:
        A = periodic_kernel(q_diff, period)
    return torch.linalg.solve(A, u0_at_q)


def smooth_momenta(m0_at_q, spacing):
    """Prop 4.1: p_i = (spacing / 2) * m0(q_i), with m0 = u0 - u0_xx >= 0."""
    return 0.5 * spacing * m0_at_q
