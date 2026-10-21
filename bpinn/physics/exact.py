"""Exact (or reference-quality) solutions used to validate the solver and the PINNs.

- single_peakon: the one case with a closed form for any b.
- kink_u0: Holden-Raynaud Table 2 initial data, with its exact H^1 norm.
- TravellingWave: Holden-Raynaud Table 1 smooth periodic travelling wave
  u(x, t) = f(x - c t), from a high-precision solve of f_xx = f - alpha / (f - c)^2.

The travelling wave uses scipy (numpy in, numpy out); nothing here is
differentiated by autograd.
"""

import numpy as np
import torch
from scipy.integrate import solve_ivp


def single_peakon(t, q0, p0):
    """Exact 1-peakon motion for any b: q(t) = q0 + p0 t, p(t) = p0.

    With one peak there are no neighbours: qdot = p (own height), pdot = 0
    (sgn(0) = 0). t: (T,) tensor. Returns (q, p), each (T, 1).
    """
    q = q0 + p0 * t
    p = torch.full_like(t, p0)
    return q[:, None], p[:, None]


# ---------------------------------------------------------------------------
# Table 2 initial data: u0(x) = 10 / (3 + |x|)^2  (kink at 0, m0 >= 0)
# ---------------------------------------------------------------------------

def kink_u0(x):
    """u0(x) = 10 / (3 + |x|)^2. Works on tensors or numpy arrays."""
    ax = x.abs() if isinstance(x, torch.Tensor) else np.abs(x)
    return 10.0 / (3.0 + ax) ** 2


# ||u0||^2_{H^1} = int u0^2 + int u0_x^2, both in closed form:
#   int u0^2   = 2 int_0^inf 100 (3+x)^-4 dx = 200 / 81
#   int u0_x^2 = 2 int_0^inf 400 (3+x)^-6 dx = 800 / 1215   (u0_x = -20 sgn(x) (3+|x|)^-3)
KINK_U0_H1_SQ = 200.0 / 81.0 + 800.0 / 1215.0


# ---------------------------------------------------------------------------
# Table 1: smooth periodic travelling wave
# ---------------------------------------------------------------------------

class TravellingWave:
    """Periodic travelling wave u(x, t) = f(x - c t) of Camassa-Holm.

    f solves f_xx = f - alpha / (f - c)^2 with f(0) = f0, f_x(0) = 0 (paper eq. 4.3).
    Paper values: alpha = c = 3, f0 = 1, period a ~ 6.4723.

    Attributes after construction:
        period: a, found as twice the distance from the minimum (x = 0) to the maximum.
        h1_sq:  ||f||^2_{H^1(0, a)} = int_0^a (f^2 + f_x^2) dx, integrated alongside f.
    """

    def __init__(self, alpha=3.0, c=3.0, f0=1.0, rtol=1e-13, atol=1e-13):
        self.alpha, self.c = alpha, c

        def ode(x, y):
            f, fx, _ = y
            return [fx, f - alpha / (f - c) ** 2, f * f + fx * fx]

        # f0 is a minimum (f_xx(0) > 0), so f_x first returns to 0 at the maximum,
        # half a period later. By symmetry the full period is twice that.
        def at_max(x, y):
            return y[1]

        at_max.terminal = True
        at_max.direction = -1  # f_x goes from + to -

        half = solve_ivp(ode, (0.0, 100.0), [f0, 0.0, 0.0], method="DOP853",
                         events=at_max, rtol=rtol, atol=atol)
        if half.status != 1:
            raise RuntimeError(f"no travelling-wave maximum found: {half.message}")
        self.period = 2.0 * half.t_events[0][0]

        full = solve_ivp(ode, (0.0, self.period), [f0, 0.0, 0.0], method="DOP853",
                         dense_output=True, rtol=rtol, atol=atol)
        self._sol = full.sol
        self.h1_sq = full.y[2, -1]

    def f(self, x):
        """Profile f at any x (periodic). numpy in, numpy out."""
        return self._sol(np.mod(np.asarray(x, dtype=np.float64), self.period))[0]

    def m0(self, x):
        """m = f - f_xx = alpha / (f - c)^2 (positive), used by Prop 4.1."""
        return self.alpha / (self.f(x) - self.c) ** 2

    def u(self, x, t):
        """Exact solution u(x, t) = f(x - c t)."""
        return self.f(np.asarray(x, dtype=np.float64) - self.c * t)
