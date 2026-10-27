r"""Peak trajectory of a field or trained network: $\hat q(t)=\arg\max_x u(x,t)$ and
$\hat h(t)=\max_x u(x,t)$ on a fine $x$ grid (experiment E02)."""

import numpy as np
import torch

from bpinn.diagnostics.loss_eval import as_field


def peak_trajectory(model, batch, t_grid, x_min, x_max, n=20001):
    r"""Arrays $(\hat q, \hat h)$ at each time of t_grid, on a uniform grid of n points over
    [x_min, x_max] (the same grid as peak_position). model may also be a callable field
    (x, t) -> u, then batch is not used. Evaluated one time at a time to bound memory."""
    u_fn, dtype, device = as_field(model, batch)
    x = torch.linspace(x_min, x_max, n, dtype=dtype, device=device).reshape(-1, 1)
    q, h = [], []
    with torch.no_grad():
        for t in np.asarray(t_grid, dtype=float):
            u = u_fn(x, torch.full_like(x, float(t)))[:, 0]
            i = torch.argmax(u)
            q.append(x[i, 0].item())
            h.append(u[i].item())
    return np.array(q), np.array(h)
