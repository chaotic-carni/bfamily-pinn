"""The ODE-PINN (Milestone 10): a network t -> (q(t), p(t)) for n peakons.

Instead of a classical solver stepping the 2n ODEs, a neural network represents
the whole trajectory q_1(t)..q_n(t), p_1(t)..p_n(t) at once, and is trained so that
its time derivatives obey peakon_rhs (see bpinn/losses/peakon.py).

The initial condition is built in exactly ("hard" IC), so the loss only has to
teach the dynamics:

    q(t) = q0 + t * N_q(t / t_max)
    p(t) = p0 + t * N_p(t / t_max)

At t = 0 the second term vanishes, so q(0) = q0 and p(0) = p0 whatever the
network outputs. N is a plain MLP from 1 input to 2n outputs; the input is
scaled to [0, 1] so the tanh layers see well-sized numbers for any t_max.
"""

from torch import nn

from bpinn.models.mlp import MLP
from bpinn.models.registry import MODELS


@MODELS.register("ode_pinn")
class ODEPINN(nn.Module):
    """MLP body with n_peakons * 2 outputs, plus the hard-IC trajectory map."""

    def __init__(self, n_peakons, width, depth, activation):
        super().__init__()
        if n_peakons < 1:
            raise ValueError(f"n_peakons must be >= 1, got {n_peakons}")
        self.n = n_peakons
        self.body = MLP(1, 2 * n_peakons, width, depth, activation)

    def forward(self, tau):
        """Raw network output for scaled times tau = t / t_max: (T, 1) -> (T, 2n)."""
        return self.body(tau)

    def state(self, t, q0, p0, t_max):
        """Trajectory (q, p) at times t with the IC built in.

        t: (T, 1). q0, p0: (n,). Returns q, p: (T, n) each.
        """
        raw = self.forward(t / t_max)
        q = q0 + t * raw[:, : self.n]
        p = p0 + t * raw[:, self.n :]
        return q, p
