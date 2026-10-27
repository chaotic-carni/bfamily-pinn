r"""Analytic test fields $u(x, t)$ as callables (x, t) -> u on (n, 1) tensors.

Used to evaluate the field-PINN loss on known fields instead of on a network.
"""

import numpy as np
import torch

from bpinn.registry import Registry

# name -> factory(**params) -> callable field (x, t) -> u, used by the field scan
FIELDS = Registry("field")


@FIELDS.register("peakon_field")
def peakon_field(c, eps, q0=0.0, p0=1.0):
    r"""Smoothed travelling peakon $u_{c,\varepsilon}(x,t)=p_0\exp(-\sqrt{(x-q_0-ct)^2+\varepsilon^2}+\varepsilon)$.

    eps = 0 gives the exact kink $p_0 e^{-|x-q_0-ct|}$, written with abs (the gradient of
    sqrt(d**2) is NaN at d = 0).
    """
    def u(x, t):
        d = x - q0 - c * t
        if eps == 0:
            return p0 * torch.exp(-d.abs())
        return p0 * torch.exp(-torch.sqrt(d**2 + eps**2) + eps)

    return u


@FIELDS.register("gaussian_field")
def gaussian_field():
    r"""$u(x,t)=e^{-(x-t)^2}$, not a Camassa-Holm solution (negative control)."""
    return lambda x, t: torch.exp(-((x - t) ** 2))


@FIELDS.register("peakon_sum_field")
def peakon_sum_field(times, q, p):
    r"""The peakon sum $u(x,t)=\sum_j p_j(t)e^{-|x-q_j(t)|}$ from snapshots q, p of shape
    (len(times), n) (e.g. the RK reference). A call at time t uses the snapshot at the nearest
    time in times; meant for evaluation at those times."""
    from bpinn.physics.peakons import u_from_peakons

    times = np.asarray(times, dtype=float)
    q, p = torch.as_tensor(np.asarray(q)), torch.as_tensor(np.asarray(p))

    def u(x, t):
        k = int(np.argmin(np.abs(times - float(t.reshape(-1)[0]))))
        qk, pk = q[k].to(x.dtype).to(x.device), p[k].to(x.dtype).to(x.device)
        return u_from_peakons(x[:, 0], qk, pk).unsqueeze(1)

    return u
