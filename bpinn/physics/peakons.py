"""Multipeakon physics for the b-family: 2n ODEs, reconstruction, invariants.
Convention: q and p will have the shape (..., n), n = number of peakons"""

import torch

def peakon_rhs(q, p, b=2.0):
    """Right-hand side of the 2n multipeakon ODEs (Holden-Raynaud eq. 1.3 at b=2).

    q, p: (..., n) tensors of peak positions and momenta.
    b:    b-family parameter (2 = Camassa-Holm, 3 = Degasperis-Procesi).

    Returns (qdot, pdot), each shaped like q.
    """
    q_diff = q[..., :, None] - q[..., None, :]
    E = torch.exp(-torch.abs(q_diff))
    q_dot = (p[..., None, :] * E ).sum(-1)

    S = torch.sign(q_diff) * E
    p_dot = (b-1) * p *((p[..., None, :]*S).sum(-1))
    return q_dot,p_dot

