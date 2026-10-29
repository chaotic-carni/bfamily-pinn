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
With case nl_nt > 0 also nl_t, nl_x, nl_w (times, x grid and quadrature weights of the nonlocal
term ch_nonlocal).

The nonlocal (first-order) form of the same equation, valid for H^1 solutions, peakons included:

    R = u_t + u u_x + P_x = 0,   P = G * (u^2 + u_x^2 / 2),   G(x) = exp(-|x|) / 2,

and (1 - d_x^2) R is the expanded residual above. ch_nonlocal is the mean of R^2 on the nl_x grid
at the nl_t times, with u, u_t, u_x by autograd (no second derivatives) and P_x by product
integration (nonlocal_weights).
"""

import math

import numpy as np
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


def nonlocal_weights(x_min, x_max, n):
    r"""Weights W (n, n) with $P_x(x_i)\approx\sum_j W_{ij} f_j$, where
    $P_x(x)=\int -\tfrac12\,\mathrm{sgn}(x-y)\,e^{-|x-y|} f(y)\,dy$ over $[x_{min}, x_{max}]$ and
    f_j = f(x_j) on the uniform grid of n points.

    Product integration: f is replaced by its piecewise-linear interpolant and each cell is
    integrated exactly against the kernel. The kernel's jump at y = x_i falls on a grid node, so
    on every cell it is one smooth exponential. Exact for piecewise-linear f.
    """
    h = (x_max - x_min) / (n - 1)
    e = math.exp(-h)
    b = (1.0 - e * (1.0 + h)) / h      # int_0^h e^{-s} s/h ds   (node at the far end of the cell)
    a = (1.0 - e) - b                  # int_0^h e^{-s} (h-s)/h ds (node at the near end)
    i = np.arange(n)[:, None]
    c = np.arange(n - 1)[None, :]      # cell c = [x_c, x_{c+1}]
    w = np.zeros((n, n))
    rows = np.broadcast_to(i, (n, n - 1))
    right = c >= i                     # cell to the right of x_i: kernel +exp(-(y - x_i)) / 2
    m = np.where(right, c - i, 0)
    decay = 0.5 * np.exp(-m * h) * right
    np.add.at(w, (rows, np.broadcast_to(c, (n, n - 1))), decay * a)
    np.add.at(w, (rows, np.broadcast_to(c + 1, (n, n - 1))), decay * b)
    left = c + 1 <= i                  # cell to the left: kernel -exp(-(x_i - y)) / 2
    m = np.where(left, i - (c + 1), 0)
    decay = -0.5 * np.exp(-m * h) * left
    np.add.at(w, (rows, np.broadcast_to(c + 1, (n, n - 1))), decay * a)
    np.add.at(w, (rows, np.broadcast_to(c, (n, n - 1))), decay * b)
    return w


def ch_nonlocal_residual(u_fn, batch):
    """R = u_t + u u_x + P_x of any field on the nonlocal grid: shape (len(nl_t), len(nl_x)).
    u, u_t, u_x by autograd; P_x = (u^2 + u_x^2 / 2) @ nl_w^T at each time."""
    nt, nx = batch["nl_t"].shape[0], batch["nl_x"].shape[0]
    x = batch["nl_x"].reshape(1, nx).expand(nt, nx).reshape(-1, 1).clone().requires_grad_(True)
    t = batch["nl_t"].reshape(nt, 1).expand(nt, nx).reshape(-1, 1).clone().requires_grad_(True)
    u = u_fn(x, t)
    u_t = derivative(u, t)
    u_x = derivative(u, x)
    f = (u ** 2 + 0.5 * u_x ** 2).reshape(nt, nx)
    p_x = f @ batch["nl_w"].T
    return (u_t + u * u_x).reshape(nt, nx) + p_x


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


def ch_nonlocal_of_field(u_fn, batch):
    return (ch_nonlocal_residual(u_fn, batch) ** 2).mean()


FIELD_TERMS = {
    "ch_pde": ch_pde_of_field,
    "ch_nonlocal": ch_nonlocal_of_field,
    "ch_ic": ch_ic_of_field,
    "ch_bc": ch_bc_of_field,
    "field_data": field_data_of_field,
}


@LOSSES.register("ch_pde")
def ch_pde(model, batch, cfg):
    """Mean squared Camassa-Holm residual at the collocation points."""
    return ch_pde_of_field(model_field(model, batch), batch)


@LOSSES.register("ch_nonlocal")
def ch_nonlocal(model, batch, cfg):
    """Mean squared residual of the nonlocal (first-order) CH form on the nl grid (case nl_nt > 0)."""
    return ch_nonlocal_of_field(model_field(model, batch), batch)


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
