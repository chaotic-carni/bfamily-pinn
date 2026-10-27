r"""Analytic test fields $u(x, t)$ as callables (x, t) -> u on (n, 1) tensors.

Used to evaluate the field-PINN loss on known fields instead of on a network.
"""

import torch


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


def gaussian_field():
    r"""$u(x,t)=e^{-(x-t)^2}$, not a Camassa-Holm solution (negative control)."""
    return lambda x, t: torch.exp(-((x - t) ** 2))
