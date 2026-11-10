r"""Peak trajectory of a field or trained network: $\hat q(t)=\arg\max_x u(x,t)$ and
$\hat h(t)=\max_x u(x,t)$ on a fine $x$ grid."""

import numpy as np
import torch

from bpinn.diagnostics.loss_eval import as_field
from bpinn.losses.ch_field import field_u_grid, grid_rep


def _rows(model, batch, u_fn, x, times):
    """u(., t) on x (n, 1) for each time, in order. A network with the u_t or u_x representation is
    evaluated on the whole grid at once (field_u_grid); otherwise one time at a time."""
    if isinstance(model, torch.nn.Module) and grid_rep(batch):
        yield from field_u_grid(model, x, times, batch)[0]
        return
    with torch.no_grad():
        for t in times:
            yield u_fn(x, torch.full_like(x, float(t)))[:, 0]


def peak_trajectory(model, batch, t_grid, x_min, x_max, n=20001):
    r"""Arrays $(\hat q, \hat h)$ at each time of t_grid, on a uniform grid of n points over
    [x_min, x_max] (the same grid as peak_position). model may also be a callable field
    (x, t) -> u, then batch is not used. Evaluated one time at a time to bound memory."""
    u_fn, dtype, device = as_field(model, batch)
    x = torch.linspace(x_min, x_max, n, dtype=dtype, device=device).reshape(-1, 1)
    q, h = [], []
    for u in _rows(model, batch, u_fn, x, np.asarray(t_grid, dtype=float)):
        i = torch.argmax(u)
        q.append(x[i, 0].item())
        h.append(u[i].item())
    return np.array(q), np.array(h)


def peaks_trajectory(model_or_field, batch, t_grid, x_min, x_max, n_peaks, n=40001, min_height=0.0):
    r"""Positions and heights of the n_peaks highest strict local maxima of $u(\cdot, t)$ on a
    uniform grid of n points over [x_min, x_max], ordered left to right.

    Returns q_hat, h_hat of shape (len(t_grid), n_peaks); a row is NaN where fewer than
    n_peaks local maxima are found. model_or_field: a network (needs batch) or a callable field.

    min_height > 0: local maxima with $u<$ min_height are ignored, and a time with fewer than
    n_peaks remaining maxima keeps the ones found (left to right) with NaN after them.
    min_height = 0 (default) applies no filter.
    """
    u_fn, dtype, device = as_field(model_or_field, batch)
    x = torch.linspace(x_min, x_max, n, dtype=dtype, device=device).reshape(-1, 1)
    times = np.asarray(t_grid, dtype=float)
    q = np.full((len(times), n_peaks), np.nan)
    h = np.full((len(times), n_peaks), np.nan)
    for k, u in enumerate(_rows(model_or_field, batch, u_fn, x, times)):
        inner = torch.nonzero((u[1:-1] > u[:-2]) & (u[1:-1] > u[2:]))[:, 0] + 1
        if min_height > 0:
            inner = inner[u[inner] >= min_height]
            if len(inner) == 0:
                continue
        elif len(inner) < n_peaks:
            continue
        top = inner[torch.topk(u[inner], min(n_peaks, len(inner))).indices]
        top = torch.sort(top).values               # grid index order = position order
        q[k, :len(top)] = x[top, 0].cpu().numpy()
        h[k, :len(top)] = u[top].cpu().numpy()
    return q, h
