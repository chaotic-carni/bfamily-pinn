"""Loss terms for the ODE-PINN: the 2n peakon ODEs as a residual.

All three share the batch built by bpinn/data/peakons.py:
    t_col (T, 1) requires_grad, q0 (n,), p0 (n,), t_max, b, period.
"""

import torch

from bpinn.autodiff import derivative
from bpinn.losses.registry import LOSSES
from bpinn.physics.peakons import hamiltonian, peakon_rhs, total_momentum
from bpinn.physics.periodic import periodic_hamiltonian, periodic_peakon_rhs


def trajectory(model, batch):
    """The model's (q, p) at the collocation times, each (T, n)."""
    return model.state(batch["t_col"], batch["q0"], batch["p0"], batch["t_max"])


def time_derivative(y, t):
    """dy/dt column by column: y (T, k) with row i depending only on t[i] -> (T, k).

    derivative(y[:, k], t) differentiates the SUM of column k over all rows; because
    row i only depends on t[i], entry i of the result is exactly d y[i, k] / d t[i].
    One autograd call per column (2n calls for q and p together).
    """
    cols = [derivative(y[:, k : k + 1], t) for k in range(y.shape[1])]
    return torch.cat(cols, dim=1)


def rhs(q, p, batch):
    """peakon_rhs on the line, or its periodic version if the case has a period."""
    if batch["period"] is None:
        return peakon_rhs(q, p, batch["b"])
    return periodic_peakon_rhs(q, p, batch["period"], batch["b"])


@LOSSES.register("peakon_ode")
def peakon_ode(model, batch, cfg):
    """Mean squared residual of the 2n ODEs:  (dq/dt - qdot_rhs)^2 and (dp/dt - pdot_rhs)^2."""
    t = batch["t_col"]
    q, p = trajectory(model, batch)
    q_dot, p_dot = rhs(q, p, batch)
    res_q = time_derivative(q, t) - q_dot
    res_p = time_derivative(p, t) - p_dot
    return (res_q**2).mean() + (res_p**2).mean()


@LOSSES.register("peakon_momentum")
def peakon_momentum(model, batch, cfg):
    """Optional: sum(p) must stay at its initial value (true for every b)."""
    _, p = trajectory(model, batch)
    return ((total_momentum(p) - batch["p0"].sum()) ** 2).mean()


@LOSSES.register("peakon_hamiltonian")
def peakon_hamiltonian(model, batch, cfg):
    """Optional: H must stay at its initial value. Only an invariant at b = 2."""
    if batch["b"] != 2.0:
        raise ValueError(f"peakon_hamiltonian is only conserved at b = 2, case has b = {batch['b']}")
    q, p = trajectory(model, batch)
    if batch["period"] is None:
        H, H0 = hamiltonian(q, p), hamiltonian(batch["q0"], batch["p0"])
    else:
        H = periodic_hamiltonian(q, p, batch["period"])
        H0 = periodic_hamiltonian(batch["q0"], batch["p0"], batch["period"])
    return ((H - H0) ** 2).mean()
