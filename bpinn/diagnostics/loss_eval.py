r"""The field-PINN loss and related quantities evaluated on any field $u$ = u_fn(x, t).

The loss terms are the registered ones (bpinn/losses/ch_field.py): both call the same
field-level functions, so the formulas exist once.
"""

import numpy as np
import torch

from bpinn.losses.ch_field import FIELD_TERMS, ch_residual_of_field, field_u, nodes_per_time, ut_rep, ux_rep

PDE_CHUNK = 64  # collocation points per pass of ch_pde for the u_t representation
PDE_NODES = 40_000  # most node values per pass of ch_pde for the u_x representation


def _grad_col(a, like):
    return torch.as_tensor(a, dtype=like.dtype, device=like.device).reshape(-1, 1).requires_grad_(True)


def loss_terms_of_field(u_fn, batch, terms):
    """Loss terms of a field on a case batch. terms: list of {name, weight} as in a loss config.
    Returns {name: unweighted value, ..., "total": weighted sum} as floats. With the u_t
    representation, ch_pde is evaluated PDE_CHUNK points at a time (each point needs its own node
    values, with third derivatives); with the u_x representation, PDE_NODES // (ux_nq + 1) points at
    a time (each point has its own t, so its own row of node values)."""
    out = {}
    total = 0.0
    for term in terms:
        if term["name"] == "ch_pde" and ut_rep(batch):
            value = _ch_pde_chunked(u_fn, batch)
        elif term["name"] == "ch_pde" and ux_rep(batch):
            value = _ch_pde_chunked(u_fn, batch, max(1, PDE_NODES // nodes_per_time(batch)))
        else:
            value = FIELD_TERMS[term["name"]](u_fn, batch)
        out[term["name"]] = value.item()
        total += term["weight"] * value
    out["total"] = total.item()
    return out


def _ch_pde_chunked(u_fn, batch, n=PDE_CHUNK):
    """ch_pde (mean squared strong residual at x_f, t_f) by chunks of n points, detached."""
    x_f, t_f = batch["x_f"].detach(), batch["t_f"].detach()
    total = 0.0
    for i in range(0, len(x_f), n):
        x = x_f[i:i + n].clone().requires_grad_(True)
        t = t_f[i:i + n].clone().requires_grad_(True)
        total += (ch_residual_of_field(u_fn, x, t) ** 2).sum().detach()
    return total / len(x_f)


def dense_grid_pde_loss(u_fn, x_min, x_max, t_max, n_x=400, n_t=400):
    """Mean squared Camassa-Holm residual on a uniform n_x by n_t grid of [x_min, x_max] x [0, t_max]."""
    dtype = torch.get_default_dtype()
    xs = torch.linspace(x_min, x_max, n_x, dtype=dtype)
    ts = torch.linspace(0.0, t_max, n_t, dtype=dtype)
    X, T = torch.meshgrid(xs, ts, indexing="ij")
    x, t = _grad_col(X, X), _grad_col(T, T)
    return (ch_residual_of_field(u_fn, x, t) ** 2).mean().item()


def travelling_residual_integral(c, eps, t0=2.5, d_max=10.0):
    r"""$I(c,\varepsilon)=\int_{-10}^{10} r(d)^2\,dd$ for the travelling field $u_{c,\varepsilon}$.

    Its residual depends only on $d=x-ct$, so it is evaluated at $x=d+ct_0$, $t=t_0$ on a
    uniform $d$-grid with spacing $\min(\varepsilon/50, 10^{-3})$ (for $\varepsilon=0$:
    $10^{-3}$, with $d=0$ dropped), and integrated by the trapezoid rule.
    """
    from bpinn.diagnostics.fields import peakon_field

    h = 1e-3 if eps == 0 else min(eps / 50, 1e-3)
    n = int(round(2 * d_max / h)) + 1
    d = np.linspace(-d_max, d_max, n)
    if eps == 0:
        d = d[np.abs(d) > h / 2]
    dtype = torch.get_default_dtype()
    d_t = torch.as_tensor(d, dtype=dtype)
    x = _grad_col(d_t + c * t0, d_t)
    t = _grad_col(torch.full_like(d_t, t0), d_t)
    r = ch_residual_of_field(peakon_field(c, eps), x, t).detach().double().cpu().numpy()[:, 0]
    return float(np.trapezoid(r**2, d))


def as_field(u_fn_or_model, batch=None):
    """(u_fn, dtype, device) for a network (needs the case batch, for its input scaling and IC
    wrapping) or for a callable field (default dtype, CPU)."""
    if isinstance(u_fn_or_model, torch.nn.Module):
        if batch is None:
            raise ValueError("a model needs the case batch")
        model = u_fn_or_model
        param = next(model.parameters())
        return (lambda x, tt: field_u(model, x, tt, batch)), param.dtype, param.device
    return u_fn_or_model, torch.get_default_dtype(), "cpu"


def peak_position(u_fn_or_model, t, x_min, x_max, n=20001, batch=None):
    r"""The $x$ of $\max_x u(x, t)$ on a uniform grid of n points over [x_min, x_max].
    A network (torch.nn.Module) needs the case batch, for its input scaling and IC wrapping."""
    u_fn, dtype, device = as_field(u_fn_or_model, batch)
    x = torch.linspace(x_min, x_max, n, dtype=dtype, device=device).reshape(-1, 1)
    with torch.no_grad():
        u = u_fn(x, torch.full_like(x, t))
    return x[torch.argmax(u[:, 0]), 0].item()
