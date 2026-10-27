"""Loss terms for the plain ("vanilla") field PINN baseline (Milestone 11, preliminary).

A network u(x, t) is trained directly on the Camassa-Holm PDE (Holden-Raynaud eq. 1.2, kappa = 0):

    u_t - u_xxt + 3 u u_x - 2 u_x u_xx - u u_xxx = 0

plus the initial condition u(x, 0) = u0(x) (the peakon sum) and u = 0 at the ends of the
x-domain (peakons decay like e^{-|x|}). This is the standard Raissi-style PINN, deliberately
without any of the peakon structure the ODE-PINN uses. At a peak u_x jumps, so u_xx, u_xxx
and u_xxt do not exist there: the pointwise residual is ill-defined exactly where the
solution is most interesting. That weakness is the point of the comparison.

Batch (bpinn/data/peakon_field.py): x_f, t_f (collocation, requires_grad), x_ic, u_ic,
x_bc, t_bc, x_shift, x_scale, t_max, and for the hard-IC variant hard_ic, q0, p0.
With case n_data > 0 also x_d, t_d, u_d (supervised points from the reference, term field_data).
"""

import torch

from bpinn.autodiff import derivative
from bpinn.losses.registry import LOSSES
from bpinn.physics.peakons import u_from_peakons


def field_u(model, x, t, batch):
    """u(x, t) from a plain MLP on normalised inputs (x - shift) / scale and t / t_max.

    Standard (soft IC): u = N(x, t); the initial condition is a loss term (ch_ic).
    Hard IC (batch["hard_ic"] True): u = u0(x) + (t / t_max) N(x, t), so u(x, 0) = u0(x)
    exactly for any weights, the same treatment the ODE-PINN gets. u0 is the initial
    peakon sum, evaluated inside the graph so the PDE residual differentiates it too.
    """
    inputs = torch.cat([(x - batch["x_shift"]) / batch["x_scale"], t / batch["t_max"]], dim=1)
    raw = model(inputs)
    if not batch.get("hard_ic", False):
        return raw
    u0 = u_from_peakons(x[:, 0], batch["q0"], batch["p0"]).unsqueeze(1)
    return u0 + (t / batch["t_max"]) * raw


def ch_residual(u, u_t, u_x, u_xx, u_xxx, u_xxt):
    """Camassa-Holm residual from the derivatives. Pure formula, tested separately."""
    return u_t - u_xxt + 3 * u * u_x - 2 * u_x * u_xx - u * u_xxx


def ch_residual_of_field(u_fn, x, t):
    """The residual of any field $u = $ u_fn(x, t) at (x, t), every derivative by autograd.

    x, t: (n, 1) tensors with requires_grad. u_fn may be a network wrapped by model_field or
    an analytic field (bpinn/diagnostics/fields.py).
    """
    u = u_fn(x, t)
    u_t = derivative(u, t)
    u_x = derivative(u, x)
    u_xx = derivative(u_x, x)
    u_xxx = derivative(u_xx, x)
    u_xxt = derivative(u_xx, t)
    return ch_residual(u, u_t, u_x, u_xx, u_xxx, u_xxt)


def model_field(model, batch):
    """The network as a field: a callable (x, t) -> u, including the hard-IC wrapping."""
    return lambda x, t: field_u(model, x, t, batch)


def ch_residual_autograd(model, x, t, batch):
    """The residual of the network at (x, t) with every derivative taken by autograd."""
    return ch_residual_of_field(model_field(model, batch), x, t)


# Field-level loss terms: (u_fn, batch) -> scalar. The registered terms below call these on the
# wrapped network; bpinn/diagnostics/loss_eval.py calls them on analytic fields.

def ch_pde_of_field(u_fn, batch):
    return (ch_residual_of_field(u_fn, batch["x_f"], batch["t_f"]) ** 2).mean()


def ch_ic_of_field(u_fn, batch):
    t0 = torch.zeros_like(batch["x_ic"])
    return ((u_fn(batch["x_ic"], t0) - batch["u_ic"]) ** 2).mean()


def ch_bc_of_field(u_fn, batch):
    return (u_fn(batch["x_bc"], batch["t_bc"]) ** 2).mean()


def field_data_of_field(u_fn, batch):
    return ((u_fn(batch["x_d"], batch["t_d"]) - batch["u_d"]) ** 2).mean()


FIELD_TERMS = {
    "ch_pde": ch_pde_of_field,
    "ch_ic": ch_ic_of_field,
    "ch_bc": ch_bc_of_field,
    "field_data": field_data_of_field,
}


@LOSSES.register("ch_pde")
def ch_pde(model, batch, cfg):
    """Mean squared Camassa-Holm residual at the collocation points."""
    return ch_pde_of_field(model_field(model, batch), batch)


@LOSSES.register("ch_ic")
def ch_ic(model, batch, cfg):
    """Mean squared error of u(x, 0) against the initial peakon sum."""
    return ch_ic_of_field(model_field(model, batch), batch)


@LOSSES.register("ch_bc")
def ch_bc(model, batch, cfg):
    """Mean squared u at the two ends of the x-domain (the wave has decayed there)."""
    return ch_bc_of_field(model_field(model, batch), batch)


@LOSSES.register("field_data")
def field_data(model, batch, cfg):
    """Mean squared error of u(x_d, t_d) against the exact reference wave u_d (needs case n_data > 0)."""
    return field_data_of_field(model_field(model, batch), batch)
