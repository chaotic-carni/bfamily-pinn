r"""Loss terms for the plain ("vanilla") field PINN baseline (Milestone 11, preliminary).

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

Representation of u (case key field_rep, batch keys field_rep and ut_nq; default "u"): with "ut"
the network gives $v\approx u_t$ and
$u(x,t)=u_0(x)+\sum_{j<k}\tfrac{\Delta}{2}(v(x,s_j)+v(x,s_{j+1}))+\tfrac{t-s_k}{2}(v(x,s_k)+v(x,t))$
on the nodes $s_j=j\Delta$, $\Delta=T/$ut_nq, $k=\lfloor t/\Delta\rfloor$ in [0, ut_nq - 1]
(field_u, _ut_field). A time on a node $s_m$ (m = 0..ut_nq, T included) uses $k=m$, so $u_t=v(x,s_m)$
there.

With "ux" the network gives $w\approx u_x$ and
$u(x,t)=\sum_{j<k}\tfrac{\Delta}{2}(w(y_j,t)+w(y_{j+1},t))+\tfrac{x-y_k}{2}(w(y_k,t)+w(x,t))$
on the nodes $y_j=x_{min}+j\Delta$ of the training domain, $\Delta=(x_{max}-x_{min})/$ux_nq,
$k=\lfloor (x-x_{min})/\Delta\rfloor$ in [0, ux_nq - 1] (batch keys ux_nq, ux_x_min, ux_x_max;
field_u, _ux_field). An x on a node $y_m$ (m = 0..ux_nq, $x_{max}$ included) uses $k=m$, so
$u(x_{min},t)=0$ exactly and $u_x=w(y_m,t)$ there. The points of a call are grouped by unique t: w is
evaluated once on (unique t) x (nodes), summed cumulatively along x and gathered.

Chunking (case key nl_chunk, batch key nl_chunk, default 0: one graph over the whole grid). With
nl_chunk > 0, ch_nonlocal_residual (and every value of ch_nonlocal) evaluates $U=u$, $U_x$, $U_t$ in
x-chunks of at most nl_chunk points, detached (nonlocal_fields), and training uses the exact
two-pass gradient ch_nonlocal_two_pass (registry TWO_PASS, called by the trainer): pass 1 computes
$U,U_x,U_t$ (for field_rep ut: $V=v$, $V_x$ at the nodes, then $U=u_0+AV$, $U_x=u_0'+AV_x$ by the
cumulative trapezoid sum $A$, $U_t=V$), makes them leaves and gets $g=\partial(wL_{nl})/\partial(\cdot)$ by
autograd on these grid arrays; pass 2 recomputes the chunks with the graph and back-propagates
$\sum(g_Uu+g_{U_x}u_x+g_{U_t}u_t)$ (or $\sum(g_Vv+g_{V_x}v_x)$) chunk by chunk into .grad.
For field_rep ux every nl_x is a node (ux_nq a multiple of nl_nx - 1): pass 1 computes $W=w$ and
$W_t$ at (nl_t) x (nodes), then on each time row $U=A_xW$, $U_x=W$, $U_t=A_xW_t$ ($A_x$ the cumulative
trapezoid sum in x, taken at the nl_x nodes), so $g_W=A_x^\top g_U+g_{U_x}$, $g_{W_t}=A_x^\top g_{U_t}$
by autograd; pass 2 back-propagates $\sum(g_Ww+g_{W_t}w_t)$ over node chunks. Evaluated without
the two-pass gradient (nonlocal_fields), the ux representation is chunked over times, not x.

Energy-rate term ch_erate (field_rep u only). For a field decaying at the ends,
$dE/dt=2\int m\,R\,dx$ with $m=u-u_{xx}$ and R the residual above, $E=\int(u^2+u_x^2)dx$. The term is
$L_E=\frac1{n_t}\sum_k\big(2\int m R\,dx|_{t_k}/E_0\big)^2$ over erate_nt (batch key, case key
erate_nt, default 81) uniform times taken from the nonlocal times (which must be uniform, with
nl_nt - 1 a multiple of erate_nt - 1), on the nl_x grid (trapezoid in x, P_x by nl_w); u, u_x, u_t,
u_xx by autograd, the products, P_x and the integral in float64. $E_0$ is the exact energy of the initial
data, $2\sum_{ij}p_ip_je^{-|q_i-q_j|}$ for the peakon sum of batch keys q0, p0 (whole line; batch key
erate_E0 overrides it). Each
time's contribution depends on that time's row only, so with nl_chunk > 0 the term is evaluated in
chunks of whole time rows (at most nl_chunk points, at least one row) and trained with
ch_erate_chunked (registry TWO_PASS): every chunk's part is back-propagated on its own, which is the
exact gradient; values without the gradient are computed chunk by chunk and detached.
"""

import math

import numpy as np
import torch

from bpinn.autodiff import derivative
from bpinn.losses.registry import LOSSES, TWO_PASS
from bpinn.physics.peakons import u_from_peakons


def field_u(model, x, t, batch):
    """u(x, t) from a plain MLP on normalised inputs (x - shift) / scale and t / t_max.

    Standard (soft IC): u = N(x, t); the initial condition is a loss term (ch_ic).
    Hard IC (batch["hard_ic"] True): u = u0(x) + (t / t_max) N(x, t), so u(x, 0) = u0(x)
    exactly for any weights, the same treatment the ODE-PINN gets. u0 is the initial
    peakon sum, evaluated inside the graph so the PDE residual differentiates it too.
    """
    if batch.get("field_rep", "u") == "ut":
        return _ut_field(model, x, t, batch)
    if batch.get("field_rep", "u") == "ux":
        return _ux_field(model, x, t, batch)
    inputs = torch.cat([(x - batch["x_shift"]) / batch["x_scale"], t / batch["t_max"]], dim=1)
    raw = model(inputs)
    if not batch.get("hard_ic", False):
        return raw
    u0 = u_from_peakons(x[:, 0], batch["q0"], batch["p0"]).unsqueeze(1)
    return u0 + (t / batch["t_max"]) * raw


UT_CHUNK = 200_000  # most network points per pass of the u_t representation when no graph is kept


def ut_rep(batch):
    """True if the batch's network predicts u_t (case field_rep: ut)."""
    return batch is not None and batch.get("field_rep", "u") == "ut"


def ux_rep(batch):
    """True if the batch's network predicts u_x (case field_rep: ux)."""
    return batch is not None and batch.get("field_rep", "u") == "ux"


def grid_rep(batch):
    """True for the representations that rebuild u from node values (field_rep ut or ux), which
    are evaluated on whole grids with field_u_grid."""
    return ut_rep(batch) or ux_rep(batch)


def nodes_per_time(batch):
    """Network points the ux representation adds per distinct time (its node values), else 0."""
    return int(batch["ux_nq"]) + 1 if ux_rep(batch) else 0


def ux_nodes(batch, dtype, device):
    r"""The x nodes $y_j=x_{min}+j\Delta$, j = 0..ux_nq, of the ux representation ($y_N=x_{max}$),
    computed in float64."""
    nq, a, b = int(batch["ux_nq"]), batch["ux_x_min"], batch["ux_x_max"]
    y = a + torch.arange(nq + 1, dtype=torch.float64) * ((b - a) / nq)
    y[-1] = b
    return y.to(dtype=dtype, device=device)


def ut_node_index(t, nq, t_max):
    r"""Node index k of each time (tensor) and whether the time is a node: $k=\lfloor t/\Delta\rfloor$
    clamped to [0, nq - 1], except that a time within $10^{-9}\Delta$ of a node $s_m$ (m = 0..nq)
    gets k = m ($10^{-3}\Delta$ for times in a lower precision than float64, whose rounding is larger;
    computed in float64)."""
    tol = 1e-9 if t.dtype == torch.float64 else 1e-3
    r = t.detach().reshape(-1).to(torch.float64) / (t_max / nq)
    m = torch.round(r)
    at_node = (r - m).abs() <= tol
    k = torch.where(at_node, m.clamp(0, nq), torch.floor(r).clamp(0, nq - 1))
    return k.long(), at_node


def trapezoid_cumsum(v, delta):
    r"""$C_m=\sum_{j<m}\tfrac{\Delta}{2}(v_j+v_{j+1})$ along the last axis ($C_0=0$). Accumulated in
    float64 (a float32 v is cast up and the sums back down)."""
    w = v.to(torch.float64)
    inc = 0.5 * delta * (w[..., :-1] + w[..., 1:])
    return torch.cat([torch.zeros_like(w[..., :1]), torch.cumsum(inc, dim=-1)], dim=-1).to(v.dtype)


def _ut_field(model, x, t, batch):
    r"""u of the u_t representation (module docstring) at the points (x, t).

    Points are grouped by unique x: v is evaluated once on (unique x) x (nodes $s_0..s_K$, K the
    largest node index needed) and its cumulative trapezoid sum is gathered per point. The step
    from $s_k$ to t needs v(x, t) at each point off the nodes; on a node, the node value is used
    ($u_t=v(x,s_k)$ there). $u_0$ is the initial peakon sum, inside the graph.

    Derivatives in x: a point whose x is shared with others gets the node part as a first-order
    expansion around the group's first point (node values and their x-derivatives), so u, $u_x$,
    $u_t$ and $u_{xt}$ are exact there; higher x-derivatives are exact only at unshared x (e.g. the
    collocation points). Without autograd (torch.no_grad) the node grid is evaluated in chunks.
    """
    nq, t_max = int(batch["ut_nq"]), batch["t_max"]
    delta = t_max / nq
    k, at_node = ut_node_index(t, nq, t_max)
    xu, inv = torch.unique(x.detach()[:, 0], return_inverse=True)
    n_u = len(xu)
    first = torch.full((n_u,), len(x), dtype=torch.long, device=x.device)
    first = first.scatter_reduce(0, inv, torch.arange(len(x), device=x.device), reduce="amin")
    xr = x[first]                                            # (n_u, 1), in the graph
    n_nodes = int(k.max()) + 1
    s = torch.arange(n_nodes, dtype=x.dtype, device=x.device) * delta
    grad = torch.is_grad_enabled()
    jet = grad and x.requires_grad and n_u < len(x)

    def v_net(xx, tt):
        return model(torch.cat([(xx - batch["x_shift"]) / batch["x_scale"], tt / t_max], dim=1))

    def nodes(rows):
        X = xr[rows].expand(-1, n_nodes).reshape(-1, 1)
        S = s.repeat(len(X) // n_nodes).reshape(-1, 1)
        V = v_net(X, S).reshape(-1, n_nodes)
        if not jet:
            return V, None
        V_x = torch.autograd.grad(V.sum(), X, create_graph=True)[0].reshape(-1, n_nodes)
        return V, V_x

    if grad:
        V, V_x = nodes(slice(None))
    else:
        step = max(1, UT_CHUNK // n_nodes)
        V = torch.cat([nodes(slice(i, i + step))[0] for i in range(0, n_u, step)])
        V_x = None
    C = trapezoid_cumsum(V, delta)
    c, v = C[inv, k].unsqueeze(1), V[inv, k].unsqueeze(1)
    if jet:
        d = x - xr[inv]                                      # zero, carries the derivative in x
        C_x = trapezoid_cumsum(V_x, delta)
        c = c + d * C_x[inv, k].unsqueeze(1)
        v = v + d * V_x[inv, k].unsqueeze(1)
    w = v
    off = torch.nonzero(~at_node)[:, 0]
    if len(off) > 0:
        if grad:
            w_off = v_net(x[off], t[off])
        else:
            w_off = torch.cat([v_net(x[off[i:i + UT_CHUNK]], t[off[i:i + UT_CHUNK]])
                               for i in range(0, len(off), UT_CHUNK)])
        w = v.index_put((off,), w_off)
    u0 = u_from_peakons(x[:, 0], batch["q0"], batch["p0"]).unsqueeze(1)
    return u0 + c + 0.5 * (t - s[k].unsqueeze(1)) * (v + w)


def _ux_field(model, x, t, batch):
    r"""u of the u_x representation (module docstring) at the points (x, t).

    Points are grouped by unique t: w is evaluated once on (unique t) x (nodes $y_0..y_K$, K the
    largest node index needed) and its cumulative trapezoid sum along x is gathered per point. The
    step from $y_k$ to x needs w(x, t) at each point off the nodes; on a node, the node value is
    used ($u_x=w(y_k,t)$ there).

    Derivatives in t: a point whose t is shared with others gets the node part as a first-order
    expansion around the group's first point (node values and their t-derivatives), so u, $u_t$ and
    every x-derivative are exact there (the node part does not depend on x); higher t-derivatives
    are exact only at unshared t. Without autograd (torch.no_grad) the node grid is evaluated in
    chunks.
    """
    nq, a, b = int(batch["ux_nq"]), batch["ux_x_min"], batch["ux_x_max"]
    delta = (b - a) / nq
    k, at_node = ut_node_index(x - a, nq, b - a)
    tu, inv = torch.unique(t.detach()[:, 0], return_inverse=True)
    n_u = len(tu)
    first = torch.full((n_u,), len(t), dtype=torch.long, device=t.device)
    first = first.scatter_reduce(0, inv, torch.arange(len(t), device=t.device), reduce="amin")
    tr = t[first]                                            # (n_u, 1), in the graph
    n_nodes = int(k.max()) + 1
    y = ux_nodes(batch, x.dtype, x.device)[:n_nodes]
    grad = torch.is_grad_enabled()
    jet = grad and t.requires_grad and n_u < len(t)

    def w_net(xx, tt):
        return model(torch.cat([(xx - batch["x_shift"]) / batch["x_scale"], tt / batch["t_max"]], dim=1))

    def nodes(rows):
        T = tr[rows].expand(-1, n_nodes).reshape(-1, 1)
        X = y.repeat(len(T) // n_nodes).reshape(-1, 1)
        W = w_net(X, T).reshape(-1, n_nodes)
        if not jet:
            return W, None
        W_t = torch.autograd.grad(W.sum(), T, create_graph=True)[0].reshape(-1, n_nodes)
        return W, W_t

    if grad:
        W, W_t = nodes(slice(None))
    else:
        step = max(1, UT_CHUNK // n_nodes)
        W = torch.cat([nodes(slice(i, i + step))[0] for i in range(0, n_u, step)])
        W_t = None
    C = trapezoid_cumsum(W, delta)
    c, wk = C[inv, k].unsqueeze(1), W[inv, k].unsqueeze(1)
    if jet:
        d = t - tr[inv]                                      # zero, carries the derivative in t
        C_t = trapezoid_cumsum(W_t, delta)
        c = c + d * C_t[inv, k].unsqueeze(1)
        wk = wk + d * W_t[inv, k].unsqueeze(1)
    w = wk
    off = torch.nonzero(~at_node)[:, 0]
    if len(off) > 0:
        if grad:
            w_off = w_net(x[off], t[off])
        else:
            w_off = torch.cat([w_net(x[off[i:i + UT_CHUNK]], t[off[i:i + UT_CHUNK]])
                               for i in range(0, len(off), UT_CHUNK)])
        w = wk.index_put((off,), w_off)
    return c + 0.5 * (x - y[k].unsqueeze(1)) * (wk + w)


def field_u_grid(model, x, times, batch, with_ux=False, chunk=UT_CHUNK):
    """u (and u_x by autograd if with_ux) of the network on the grid x (m,) at each time of
    times: detached (len(times), m) tensors (u_x None without with_ux). The points go to field_u
    in x-chunks covering all times, so the u_t representation evaluates its node grid once per
    chunk instead of once per time. The u_x representation is chunked over times instead (its node
    values are per time), each chunk covering all x."""
    x = x.reshape(-1)
    times = torch.as_tensor(times, dtype=x.dtype, device=x.device).reshape(-1)
    n_t, m = len(times), len(x)
    if ux_rep(batch):
        return _field_u_grid_by_time(model, x, times, batch, with_ux, chunk)
    per_x = n_t + (int(batch["ut_nq"]) + 1 if ut_rep(batch) else 0)
    step = max(1, chunk // per_x)
    us, uxs = [], []
    for i in range(0, m, step):
        xc = x[i:i + step]
        xx = xc.repeat(n_t).reshape(-1, 1)
        tt = times.repeat_interleave(len(xc)).reshape(-1, 1)
        if with_ux:
            xx.requires_grad_(True)
            u = field_u(model, xx, tt, batch)
            ux = torch.autograd.grad(u.sum(), xx)[0]
            uxs.append(ux.detach().reshape(n_t, -1))
        else:
            with torch.no_grad():
                u = field_u(model, xx, tt, batch)
        us.append(u.detach().reshape(n_t, -1))
    return torch.cat(us, dim=1), (torch.cat(uxs, dim=1) if with_ux else None)


def _field_u_grid_by_time(model, x, times, batch, with_ux, chunk):
    """field_u_grid in chunks of times (each chunk: all x at those times, about `chunk` points
    including the node values)."""
    n_t, m = len(times), len(x)
    step = max(1, chunk // (m + nodes_per_time(batch)))
    us, uxs = [], []
    for i in range(0, n_t, step):
        tc = times[i:i + step]
        xx = x.repeat(len(tc)).reshape(-1, 1)
        tt = tc.repeat_interleave(m).reshape(-1, 1)
        if with_ux:
            xx.requires_grad_(True)
            u = field_u(model, xx, tt, batch)
            ux = torch.autograd.grad(u.sum(), xx)[0]
            uxs.append(ux.detach().reshape(len(tc), m))
        else:
            with torch.no_grad():
                u = field_u(model, xx, tt, batch)
        us.append(u.detach().reshape(len(tc), m))
    return torch.cat(us), (torch.cat(uxs) if with_ux else None)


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


def nl_chunk(batch):
    """The batch's nl_chunk (0: no chunking)."""
    return int(batch.get("nl_chunk", 0) or 0) if batch is not None else 0


def _nl_x_chunks(batch, chunk):
    """(start, stop) of the x-chunks of the nonlocal grid: each covers all nl_t times (plus the
    node values of the u_t representation) with at most about `chunk` network points."""
    nt, nx = batch["nl_t"].shape[0], batch["nl_x"].shape[0]
    per_x = nt + (int(batch["ut_nq"]) + 1 if ut_rep(batch) else 0)
    step = max(1, chunk // per_x)
    return [(i, min(i + step, nx)) for i in range(0, nx, step)]


def _nl_points(batch, a, b):
    """Points (x, t) of the x-chunk [a, b) at all nl_t times, time-major, with requires_grad."""
    nt = batch["nl_t"].shape[0]
    xc = batch["nl_x"][a:b, 0].detach()
    x = xc.repeat(nt).reshape(-1, 1).clone().requires_grad_(True)
    t = batch["nl_t"][:, 0].detach().repeat_interleave(b - a).reshape(-1, 1).clone().requires_grad_(True)
    return x, t


def _nl_points_t(batch, a, b):
    """Points (x, t) of the nl_t rows [a, b) at all nl_x, time-major, with requires_grad."""
    nx = batch["nl_x"].shape[0]
    x = batch["nl_x"][:, 0].detach().repeat(b - a).reshape(-1, 1).clone().requires_grad_(True)
    t = batch["nl_t"][a:b, 0].detach().repeat_interleave(nx).reshape(-1, 1).clone().requires_grad_(True)
    return x, t


def nonlocal_fields(u_fn, batch, chunk):
    """U = u, U_x, U_t of a field on the nonlocal grid, (len(nl_t), len(nl_x)) each, detached,
    evaluated in x-chunks (_nl_x_chunks) with autograd per chunk; for the u_x representation in
    chunks of times (all nl_x and the node values, about `chunk` points each)."""
    nt = batch["nl_t"].shape[0]
    out = [[], [], []]
    if ux_rep(batch):
        nx = batch["nl_x"].shape[0]
        step = max(1, chunk // (nx + nodes_per_time(batch)))
        for a in range(0, nt, step):
            b = min(a + step, nt)
            x, t = _nl_points_t(batch, a, b)
            u = u_fn(x, t)
            u_x, u_t = torch.autograd.grad(u.sum(), (x, t))
            for lst, arr in zip(out, (u, u_x, u_t)):
                lst.append(arr.detach().reshape(b - a, nx))
        return tuple(torch.cat(lst, dim=0) for lst in out)
    for a, b in _nl_x_chunks(batch, chunk):
        x, t = _nl_points(batch, a, b)
        u = u_fn(x, t)
        u_x, u_t = torch.autograd.grad(u.sum(), (x, t))
        for lst, arr in zip(out, (u, u_x, u_t)):
            lst.append(arr.detach().reshape(nt, b - a))
    return tuple(torch.cat(lst, dim=1) for lst in out)


def nonlocal_residual_of(U, U_x, U_t, batch):
    """R = U_t + U U_x + P_x from the grid arrays (len(nl_t), len(nl_x)); P_x in float64."""
    f = U ** 2 + 0.5 * U_x ** 2
    p_x = torch.matmul(f.to(torch.float64), batch["nl_w"].to(torch.float64).T).to(f.dtype)
    return (U_t + U * U_x) + p_x


def ch_nonlocal_residual(u_fn, batch):
    """R = u_t + u u_x + P_x of any field on the nonlocal grid: shape (len(nl_t), len(nl_x)).
    u, u_t, u_x by autograd; P_x = (u^2 + u_x^2 / 2) @ nl_w^T at each time, in float64 (a float32
    f is cast up and P_x back down). With batch nl_chunk > 0: evaluated in x-chunks and detached."""
    if nl_chunk(batch) > 0:
        return nonlocal_residual_of(*nonlocal_fields(u_fn, batch, nl_chunk(batch)), batch)
    nt, nx = batch["nl_t"].shape[0], batch["nl_x"].shape[0]
    x = batch["nl_x"].reshape(1, nx).expand(nt, nx).reshape(-1, 1).clone().requires_grad_(True)
    t = batch["nl_t"].reshape(nt, 1).expand(nt, nx).reshape(-1, 1).clone().requires_grad_(True)
    u = u_fn(x, t)
    u_t = derivative(u, t)
    u_x = derivative(u, x)
    f = (u ** 2 + 0.5 * u_x ** 2).reshape(nt, nx)
    p_x = torch.matmul(f.to(torch.float64), batch["nl_w"].to(torch.float64).T).to(f.dtype)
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


def ut_network(model, x, t, batch):
    """v(x, t): the network of the u_t representation on the normalised inputs (as in _ut_field)."""
    return model(torch.cat([(x - batch["x_shift"]) / batch["x_scale"], t / batch["t_max"]], dim=1))


def _node_points(batch):
    """x and s of the node grid (len(nl_x) x (ut_nq + 1)), x-major, as in _ut_field."""
    nq = int(batch["ut_nq"])
    xs = batch["nl_x"][:, 0].detach()
    s = torch.arange(nq + 1, dtype=xs.dtype, device=xs.device) * (batch["t_max"] / nq)
    return xs.repeat_interleave(nq + 1), s.repeat(len(xs)), s


def _node_values(model, batch, chunk, gV=None, gVx=None):
    """Pass 1 (gV None): v and v_x at the node grid, detached, (len(nl_x), ut_nq + 1) each.
    Pass 2: back-propagate sum(gV v + gVx v_x) chunk by chunk into the parameters' .grad."""
    X, S, _ = _node_points(batch)
    shape = (batch["nl_x"].shape[0], int(batch["ut_nq"]) + 1)
    gV = gV.reshape(-1, 1) if gV is not None else None
    gVx = gVx.reshape(-1, 1) if gVx is not None else None
    vs, vxs = [], []
    for a in range(0, len(X), chunk):
        x = X[a:a + chunk].reshape(-1, 1).clone().requires_grad_(True)
        v = ut_network(model, x, S[a:a + chunk].reshape(-1, 1), batch)
        v_x = torch.autograd.grad(v.sum(), x, create_graph=gV is not None)[0]
        if gV is None:
            vs.append(v.detach())
            vxs.append(v_x.detach())
        else:
            torch.autograd.backward((gV[a:a + chunk] * v + gVx[a:a + chunk] * v_x).sum())
    if gV is None:
        return torch.cat(vs).reshape(shape), torch.cat(vxs).reshape(shape)
    return None


def _ut_grid_from_nodes(V, V_x, batch):
    r"""U, U_x, U_t on the nonlocal grid from the node arrays (all nl_t on nodes): the formula of
    _ut_field, $U=u_0+C_k+	frac{t-s_k}{2}(v_k+v_k)$, $U_x=u_0'+C^x_k+	frac{t-s_k}{2}(v^x_k+v^x_k)$,
    $U_t=	frac12(v_k+v_k)$, with C the cumulative trapezoid sum (float64)."""
    nq, t_max = int(batch["ut_nq"]), batch["t_max"]
    delta = t_max / nq
    k, at_node = ut_node_index(batch["nl_t"], nq, t_max)
    if not bool(at_node.all()):
        raise ValueError("the two-pass gradient of field_rep ut needs every nl_t on a node "
                         "(nl_times: uniform, nl_nt = ut_nq + 1)")
    xx = batch["nl_x"][:, 0].detach().clone().requires_grad_(True)
    u0 = u_from_peakons(xx, batch["q0"], batch["p0"])
    u0_x = torch.autograd.grad(u0.sum(), xx)[0].detach()
    u0 = u0.detach()
    _, _, s = _node_points(batch)
    dt = (batch["nl_t"][:, 0].detach() - s[k]).reshape(-1, 1)
    C, C_x = trapezoid_cumsum(V, delta), trapezoid_cumsum(V_x, delta)
    v, v_x = V[:, k].T, V_x[:, k].T
    U = u0.reshape(1, -1) + C[:, k].T + 0.5 * dt * (v + v)
    U_x = u0_x.reshape(1, -1) + C_x[:, k].T + 0.5 * dt * (v_x + v_x)
    U_t = 0.5 * (v + v)
    return U, U_x, U_t


def _ux_node_values(model, batch, chunk, gW=None, gWt=None):
    """Pass 1 (gW None): w and w_t at (nl_t) x (ux nodes), detached, (len(nl_t), ux_nq + 1) each.
    Pass 2: back-propagate sum(gW w + gWt w_t) chunk by chunk into the parameters' .grad."""
    ts = batch["nl_t"][:, 0].detach()
    y = ux_nodes(batch, ts.dtype, ts.device)
    shape = (len(ts), len(y))
    X, T = y.repeat(len(ts)), ts.repeat_interleave(len(y))
    gW = gW.reshape(-1, 1) if gW is not None else None
    gWt = gWt.reshape(-1, 1) if gWt is not None else None
    ws, wts = [], []
    for a in range(0, len(X), chunk):
        t = T[a:a + chunk].reshape(-1, 1).clone().requires_grad_(True)
        w = ut_network(model, X[a:a + chunk].reshape(-1, 1), t, batch)
        w_t = torch.autograd.grad(w.sum(), t, create_graph=gW is not None)[0]
        if gW is None:
            ws.append(w.detach())
            wts.append(w_t.detach())
        else:
            torch.autograd.backward((gW[a:a + chunk] * w + gWt[a:a + chunk] * w_t).sum())
    if gW is None:
        return torch.cat(ws).reshape(shape), torch.cat(wts).reshape(shape)
    return None


def _ux_grid_from_nodes(W, W_t, batch):
    r"""U, U_x, U_t on the nonlocal grid from the node arrays (every nl_x on a node):
    $U=A_xW$, $U_x=W$, $U_t=A_xW_t$ at the nl_x nodes, with $A_x$ the cumulative trapezoid sum (float64)."""
    nq, a, b = int(batch["ux_nq"]), batch["ux_x_min"], batch["ux_x_max"]
    k, at_node = ut_node_index(batch["nl_x"][:, 0] - a, nq, b - a)
    if not bool(at_node.all()):
        raise ValueError("the two-pass gradient of field_rep ux needs every nl_x on a node "
                         "(ux_nq a multiple of nl_nx - 1)")
    delta = (b - a) / nq
    C, C_t = trapezoid_cumsum(W, delta), trapezoid_cumsum(W_t, delta)
    return C[:, k], W[:, k], C_t[:, k]


def _mean_sq(R):
    return (R.to(torch.float64) ** 2).mean()


def ch_nonlocal_two_pass(model, batch, cfg, weight):
    """Exact gradient of weight * ch_nonlocal in two passes (module docstring), accumulated into the
    parameters' .grad; returns the unweighted loss value (detached, float64)."""
    chunk = nl_chunk(batch)
    if ux_rep(batch):
        W, W_t = _ux_node_values(model, batch, chunk)
        W.requires_grad_(True)
        W_t.requires_grad_(True)
        loss = _mean_sq(nonlocal_residual_of(*_ux_grid_from_nodes(W, W_t, batch), batch))
        gW, gWt = torch.autograd.grad(weight * loss, (W, W_t))
        _ux_node_values(model, batch, chunk, gW, gWt)
        return loss.detach()
    if ut_rep(batch):
        V, V_x = _node_values(model, batch, chunk)
        V.requires_grad_(True)
        V_x.requires_grad_(True)
        loss = _mean_sq(nonlocal_residual_of(*_ut_grid_from_nodes(V, V_x, batch), batch))
        gV, gVx = torch.autograd.grad(weight * loss, (V, V_x))
        _node_values(model, batch, chunk, gV, gVx)
        return loss.detach()
    u_fn = model_field(model, batch)
    U, U_x, U_t = (a.requires_grad_(True) for a in nonlocal_fields(u_fn, batch, chunk))
    loss = _mean_sq(nonlocal_residual_of(U, U_x, U_t, batch))
    gU, gUx, gUt = torch.autograd.grad(weight * loss, (U, U_x, U_t))
    for a, b in _nl_x_chunks(batch, chunk):
        x, t = _nl_points(batch, a, b)
        u = u_fn(x, t)
        u_x, u_t = torch.autograd.grad(u.sum(), (x, t), create_graph=True)
        col = slice(a, b)
        s = (gU[:, col].reshape(-1, 1) * u + gUx[:, col].reshape(-1, 1) * u_x
             + gUt[:, col].reshape(-1, 1) * u_t).sum()
        torch.autograd.backward(s)
    return loss.detach()


ch_nonlocal_two_pass.active = lambda batch: nl_chunk(batch) > 0
TWO_PASS.add("ch_nonlocal", ch_nonlocal_two_pass)


ERATE_NT = 81  # default number of ch_erate times


def peakon_energy(q, p):
    r"""$E=\int(u^2+u_x^2)dx$ over the real line of $u=\sum_ip_ie^{-|x-q_i|}$: $2\sum_{ij}p_ip_je^{-|q_i-q_j|}$."""
    q, p = np.asarray(q, dtype=float), np.asarray(p, dtype=float)
    return float(2.0 * (p[:, None] * p[None, :] * np.exp(-np.abs(q[:, None] - q[None, :]))).sum())


def erate_rows(batch):
    """Indices into nl_t of the erate_nt uniform times of ch_erate."""
    if grid_rep(batch):
        raise ValueError("ch_erate supports field_rep u only")
    t_in = batch["nl_t"][:, 0].detach()
    t = t_in.to(torch.float64).cpu().numpy()
    nt, n = len(t), int(batch.get("erate_nt", ERATE_NT))
    tol = (1e-9 if t_in.dtype == torch.float64 else 1e-5) * batch["t_max"]
    uniform = np.allclose(t, np.linspace(0.0, batch["t_max"], nt), rtol=0.0, atol=tol)
    if not uniform or n < 2 or (nt - 1) % (n - 1) != 0:
        raise ValueError(f"ch_erate needs uniform nl_times with nl_nt - 1 a multiple of erate_nt - 1 "
                         f"(nl_nt {nt}, erate_nt {n})")
    return list(range(0, nt, (nt - 1) // (n - 1)))


def _row_chunks(rows, batch, chunk):
    step = max(1, chunk // batch["nl_x"].shape[0]) if chunk > 0 else len(rows)
    return [rows[i:i + step] for i in range(0, len(rows), step)]


def trapezoid_weights_t(x):
    """Trapezoid weights of a uniform grid x (1-D tensor), float64."""
    h = (x[-1] - x[0]).to(torch.float64) / (len(x) - 1)
    w = torch.full((len(x),), 1.0, dtype=torch.float64, device=x.device) * h
    w[0] = w[-1] = 0.5 * h
    return w


def energy_rate_rows(u_fn, batch, rows, create_graph=False):
    r"""$2\int m R\,dx$ (float64) at the nl_t rows `rows`, on the nl_x grid: one graph over these rows
    (kept for the parameters if create_graph, else detached)."""
    nx = batch["nl_x"].shape[0]
    x = batch["nl_x"][:, 0].detach().repeat(len(rows)).reshape(-1, 1).clone().requires_grad_(True)
    t = batch["nl_t"][rows, 0].detach().repeat_interleave(nx).reshape(-1, 1).clone().requires_grad_(True)
    u = u_fn(x, t)
    u_x, u_t = torch.autograd.grad(u.sum(), (x, t), create_graph=True)
    u_xx = torch.autograd.grad(u_x.sum(), x, create_graph=create_graph)[0]
    U, U_x, U_t, U_xx = (a.reshape(len(rows), nx).to(torch.float64) for a in (u, u_x, u_t, u_xx))
    if not create_graph:
        U, U_x, U_t = U.detach(), U_x.detach(), U_t.detach()
    R = nonlocal_residual_of(U, U_x, U_t, batch)
    return 2.0 * ((U - U_xx) * R) @ trapezoid_weights_t(batch["nl_x"][:, 0].detach())


def erate_E0(batch):
    return float(batch["erate_E0"]) if "erate_E0" in batch else peakon_energy(
        batch["q0"].detach().cpu().double().numpy(), batch["p0"].detach().cpu().double().numpy())


def energy_rate_of_field(u_fn, batch):
    r"""$2\int mR\,dx$ at the ch_erate times (float64, detached), evaluated in row chunks."""
    rows = erate_rows(batch)
    return torch.cat([energy_rate_rows(u_fn, batch, r) for r in _row_chunks(rows, batch, nl_chunk(batch))])


def ch_erate_of_field(u_fn, batch):
    """ch_erate of a field: one graph (kept) without nl_chunk, else in row chunks, detached."""
    if nl_chunk(batch) > 0:
        rates = energy_rate_of_field(u_fn, batch)
    else:
        rates = energy_rate_rows(u_fn, batch, erate_rows(batch), create_graph=True)
    return ((rates / erate_E0(batch)) ** 2).mean()


def ch_erate_chunked(model, batch, cfg, weight):
    """Exact gradient of weight * ch_erate, row chunk by row chunk (module docstring), accumulated into
    the parameters' .grad; returns the unweighted value (detached, float64)."""
    u_fn, rows, E0 = model_field(model, batch), erate_rows(batch), erate_E0(batch)
    total = 0.0
    for r in _row_chunks(rows, batch, nl_chunk(batch)):
        part = ((energy_rate_rows(u_fn, batch, r, create_graph=True) / E0) ** 2).sum() / len(rows)
        torch.autograd.backward(weight * part)
        total = total + part.detach()
    return total


ch_erate_chunked.active = lambda batch: nl_chunk(batch) > 0
TWO_PASS.add("ch_erate", ch_erate_chunked)


FIELD_TERMS = {
    "ch_pde": ch_pde_of_field,
    "ch_nonlocal": ch_nonlocal_of_field,
    "ch_ic": ch_ic_of_field,
    "ch_bc": ch_bc_of_field,
    "field_data": field_data_of_field,
    "ch_erate": ch_erate_of_field,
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


@LOSSES.register("ch_erate")
def ch_erate(model, batch, cfg):
    r"""Mean over the erate times of $(2\int m R\,dx/E_0)^2$ (module docstring; case nl_nt > 0)."""
    return ch_erate_of_field(model_field(model, batch), batch)
