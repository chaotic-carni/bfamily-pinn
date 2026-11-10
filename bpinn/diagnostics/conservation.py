r"""Conserved quantities of Camassa-Holm along a field or trained network:
mass $M(t)=\int u\,dx$ and energy $E(t)=\int (u^2+u_x^2)\,dx$, both constant for exact solutions.
"""

import numpy as np
import torch

from bpinn.diagnostics.loss_eval import as_field
from bpinn.losses.ch_field import field_u_grid, grid_rep


def conserved_quantities(model_or_field, batch, t_grid, x_min, x_max, n=8001):
    """Arrays M(t), E(t) at each time of t_grid by the trapezoid rule on a uniform grid of n
    points over [x_min, x_max], with u_x by autograd. A network needs the case batch; with the u_t or u_x
    representation it is evaluated on the whole grid at once (field_u_grid)."""
    u_fn, dtype, device = as_field(model_or_field, batch)
    xs = torch.linspace(x_min, x_max, n, dtype=dtype, device=device)
    if isinstance(model_or_field, torch.nn.Module) and grid_rep(batch):
        u, u_x = field_u_grid(model_or_field, xs, t_grid, batch, with_ux=True)
        M = torch.trapezoid(u, xs, dim=1)
        E = torch.trapezoid(u**2 + u_x**2, xs, dim=1)
        return M.double().cpu().numpy(), E.double().cpu().numpy()
    M, E = [], []
    for t in np.asarray(t_grid, dtype=float):
        x = xs.reshape(-1, 1).clone().requires_grad_(True)
        u = u_fn(x, torch.full_like(x, float(t)))
        u_x = torch.autograd.grad(u.sum(), x)[0]
        u, u_x = u.detach()[:, 0], u_x.detach()[:, 0]
        M.append(torch.trapezoid(u, xs).item())
        E.append(torch.trapezoid(u**2 + u_x**2, xs).item())
    return np.array(M), np.array(E)
