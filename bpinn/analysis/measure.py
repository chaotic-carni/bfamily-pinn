r"""Post-hoc measurements of finished runs: the sweep's `measure` step.

    measure(select=[{"group": "A", "family": "failure_study", "run_names": ["x s0", "x s1"],
                     "columns": {"seed": 0}}],
            measures=[{"name": "peaks_trajectory", "n_peaks": 2},
                      {"name": "position_at", "t": "T", "columns": ["q1_T", "q2_T"]},
                      {"name": "evaluator", "keys": ["rel_l2_u"]}],
            n_t=401)

Run selection: a list of entries, each with a `family` and either `run_names` (newest finished
run folder per name, in the order given) or `glob` (fnmatch patterns on run_name, sorted by
run_name), an optional `where` ({dotted config key: value}, e.g. {"case.id": "peakon1"}), an
optional `group` label and optional constant `columns`. Missing runs are reported and left out.
An entry {reference: true, case: <case>, [case_overrides: [key=value]]} (case defaults to the
step's case) gives one row, run_name `reference`: the exact solution of that case from its RK
reference, measured like a soft-IC network (bpinn/diagnostics/fields.py, reference_network).

Rows: [group], the constant columns, run_name, run (folder), then the measurement columns in the
order of `measures`. Time series go to a second, long-format table: run_name, then `t` with the
per-time columns (trajectories, conservation) or `step` with the training-curve columns.

Each measurement runs on the run's own case config (case="own", default) or on a named case
config, with the step's case_overrides (key=value) applied to a named case; "T" as a time means
the case's t_max. Times are a uniform grid of n_t points on [0, T].
"""

import fnmatch
import functools
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from omegaconf import OmegaConf

from bpinn.analysis.runs import (RUNS_ROOT, finished_runs, load_config, load_meta, load_metrics,
                                 load_network)
from bpinn.data import CASES, EVALUATORS
from bpinn.data.peakon_field import EVAL_CHUNK, eval_x_grid
from bpinn.diagnostics.conservation import conserved_quantities
from bpinn.diagnostics.fields import reference_network
from bpinn.diagnostics.loss_compare import case_config, repo_relative, u_at_time
from bpinn.diagnostics.loss_eval import as_field, loss_terms_of_field, peak_position
from bpinn.diagnostics.trajectory import peak_trajectory, peaks_trajectory
from bpinn.losses.ch_field import (ch_nonlocal_residual, grid_rep, model_field, nodes_per_time,
                                   nonlocal_weights, trapezoid_cumsum, ut_node_index, ut_rep)
from bpinn.physics.norms import h1_norm_sq
from bpinn.physics.peakons import u_from_peakons
from bpinn.reference.rk_solver import solve_peakons
from bpinn.registry import Registry

REPO = Path(__file__).resolve().parent.parent.parent

# name -> fn(ctx, **params) -> {column: value}; may add per-time columns to ctx.long
MEASURES = Registry("measure")


class RunContext:
    """One run under measurement: its meta, case config, time grid; network and batch on demand."""

    def __init__(self, run, case, device, n_t, case_overrides=()):
        self.run, self.device = Path(run), device
        self.meta = load_meta(run)
        self.cfg = load_config(run).case if case == "own" else case_config(case, case_overrides)
        self.T = float(self.cfg.t_max) if "t_max" in self.cfg else None
        self.t = np.linspace(0.0, self.T, n_t) if self.T is not None else None
        self.long = {}           # per-time columns over self.t
        self.long_tables = []    # other long tables (own index columns)
        self.traj = None         # (q, h) of shape (len(t), n_peaks)
        self.conserved = None    # {"M": M(t), "E": E(t)} over self.t, set by conservation
        self._model = self._batch = None

    @property
    def model(self):
        if self._model is None:
            self._model = load_network(self.run, self.device)
        return self._model

    @property
    def batch(self):
        if self._batch is None:
            self._batch = CASES.get(self.cfg.name)(self.cfg, self.device)
        return self._batch

    @property
    def domain(self):
        return self.batch["x_shift"] - self.batch["x_scale"], self.batch["x_shift"] + self.batch["x_scale"]

    def time(self, t):
        return self.T if t == "T" else float(t)

    def index(self, t):
        """Index of the grid time nearest to t."""
        return int(np.argmin(np.abs(self.t - self.time(t))))

    def long_frame(self):
        parts = []
        if self.long:
            parts.append(pd.DataFrame({"t": self.t, **self.long}))
        parts += self.long_tables
        return pd.concat(parts, ignore_index=True) if parts else None


class FieldContext(RunContext):
    """An analytic field (x, t) -> u, or a network with its case batch, measured without a run
    folder: for checks of the measurements on exact solutions, and for reference rows."""

    def __init__(self, field, case_cfg, n_t, x_min, x_max, batch=None, device="cpu"):
        self.run, self.device, self.meta, self.cfg = None, device, {}, case_cfg
        self.T = float(case_cfg.t_max)
        self.t = np.linspace(0.0, self.T, n_t)
        self.long, self.long_tables, self.traj, self.conserved = {}, [], None, None
        self._model, self._batch, self._domain = field, batch, (x_min, x_max)

    @property
    def batch(self):
        return self._batch

    @property
    def domain(self):
        return self._domain


def reference_context(case_cfg, device, n_t):
    """FieldContext of the exact solution of a peakon_field case (reference rows)."""
    net, cfg, batch = reference_network(case_cfg, device)
    x_min, x_max = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    return FieldContext(net, cfg, n_t, x_min, x_max, batch=batch, device=device)


def _dotted(d, key):
    for part in key.split("."):
        if not isinstance(d, dict) or part not in d:
            return np.nan
        d = d[part]
    return d


def _need_traj(ctx):
    if ctx.traj is None:
        raise ValueError("a trajectory summary needs a peak_trajectory or peaks_trajectory measure before it")
    return ctx.traj


@MEASURES.register("meta")
def meta_values(ctx, keys):
    """Values of meta.json by dotted key ({column: "final.rel_l2_u"}); NaN where absent."""
    return {col: _dotted(ctx.meta, key) for col, key in keys.items()}


@MEASURES.register("evaluator")
def evaluator(ctx, keys):
    """Metrics of the case's evaluator (e.g. rel_l2_u, h1_rel_max) on the network."""
    _, metrics = EVALUATORS.get(ctx.cfg.name)(ctx.model, ctx.cfg, ctx.device)
    return {k: metrics[k] for k in keys}


@MEASURES.register("loss_terms")
def loss_terms(ctx, terms=None, loss=None, total=False):
    """Loss terms on the case batch: `terms` (names, weight 1) or `loss` (a loss config name, with
    its weights). Unweighted values; the weighted `total` too if total is true."""
    if loss is not None:
        terms_cfg = OmegaConf.to_container(OmegaConf.load(REPO / "configs" / "loss" / f"{loss}.yaml").terms)
    else:
        terms_cfg = [{"name": n, "weight": 1.0} for n in terms]
    out = loss_terms_of_field(model_field(ctx.model, ctx.batch), ctx.batch, terms_cfg)
    return out if total else {k: v for k, v in out.items() if k != "total"}


@MEASURES.register("u_at")
def u_at(ctx, x, t="T", name=None):
    """u(x, t) at each x; columns u_{x}_T (t = "T") or u_{x}_{t}, or name.format(x=x)."""
    if name is None:
        name = "u_{x:g}_T" if t == "T" else "u_{x:g}_" + f"{float(t):g}"
    return u_at_time(ctx.model, ctx.batch, x, ctx.time(t), name)


@MEASURES.register("peak_position")
def peak_position_at(ctx, t="T", column="peak_pos_T", n=20001):
    """argmax_x u(x, t) on a uniform grid of n points over the case domain."""
    return {column: peak_position(ctx.model, ctx.time(t), *ctx.domain, n=n, batch=ctx.batch)}


def _long_names(long, n_peaks):
    if not long:
        return None
    long = long if isinstance(long, dict) else {"q": "q{i}", "h": "h{i}"}
    return [long["q"].format(i=i + 1) for i in range(n_peaks)], [long["h"].format(i=i + 1) for i in range(n_peaks)]


def _store_traj(ctx, q, h, long):
    ctx.traj = (q, h)
    names = _long_names(long, q.shape[1])
    if names:
        for values, cols in ((q, names[0]), (h, names[1])):
            for i, col in enumerate(cols):
                ctx.long[col] = values[:, i]
    return {}


@MEASURES.register("peak_trajectory")
def peak_traj(ctx, n=20001, long=None):
    """One peak: argmax and max of u(., t) at each grid time. long: {q: name, h: name} adds the
    columns to the long table."""
    q, h = peak_trajectory(ctx.model, ctx.batch, ctx.t, *ctx.domain, n=n)
    return _store_traj(ctx, q[:, None], h[:, None], long)


@MEASURES.register("peaks_trajectory")
def peaks_traj(ctx, n_peaks, n=40001, min_height=0.0, long=None):
    """n_peaks highest local maxima of u(., t) at each grid time, left to right (NaN where
    missing); long: {q: "q{i}", h: "h{i}"} (i from 1) adds the columns to the long table."""
    q, h = peaks_trajectory(ctx.model, ctx.batch, ctx.t, *ctx.domain, n_peaks=n_peaks, n=n,
                            min_height=min_height)
    return _store_traj(ctx, q, h, long)


@MEASURES.register("reference_trajectory")
def reference_trajectory(ctx, long=None):
    r"""Exact peak positions $q_i(t)$ (RK solution for the case's peakons) and tip heights
    $u(q_i,t)=\sum_j p_j e^{-|q_i-q_j|}$ at the grid times into the long table;
    long: {q: "q_ref{i}", h: "h_ref{i}"} (the default; i from 1 in the order of the case's q0)."""
    ref = solve_peakons(list(ctx.cfg.q0), list(ctx.cfg.p0), ctx.t, b=float(ctx.cfg.b))
    h = (ref.p[:, None, :] * np.exp(-np.abs(ref.q[:, :, None] - ref.q[:, None, :]))).sum(2)
    names = _long_names(long or {"q": "q_ref{i}", "h": "h_ref{i}"}, ref.q.shape[1])
    for values, cols in ((ref.q, names[0]), (h, names[1])):
        for i, col in enumerate(cols):
            ctx.long[col] = values[:, i]
    return {}


@MEASURES.register("position_at")
def position_at(ctx, t, columns):
    """Peak positions at the grid time nearest to t, one column per peak."""
    q, _ = _need_traj(ctx)
    return {c: float(q[ctx.index(t), i]) for i, c in enumerate(columns)}


@MEASURES.register("height_at")
def height_at(ctx, t, columns):
    """Peak heights at the grid time nearest to t, one column per peak."""
    _, h = _need_traj(ctx)
    return {c: float(h[ctx.index(t), i]) for i, c in enumerate(columns)}


@MEASURES.register("ic_at_crests")
def ic_at_crests(ctx):
    r"""At each initial crest $q_{0,i}$ (left to right, i = 1, 2, ...): the network's $\hat u(q_{0,i},0)$
    (u0hat_c{i}) and its relative error against $u_0(q_{0,i})$ (u0err_c{i})."""
    q0 = torch.tensor(list(ctx.cfg.q0), dtype=torch.float64)
    p0 = torch.tensor(list(ctx.cfg.p0), dtype=torch.float64)
    q = torch.sort(q0).values
    u0 = u_from_peakons(q, q0, p0)
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    x = q.to(dtype=dtype, device=device).reshape(-1, 1)
    with torch.no_grad():
        u_hat = u_fn(x, torch.zeros_like(x)).double().cpu().reshape(-1)
    out = {}
    for i in range(len(q)):
        out[f"u0hat_c{i + 1}"] = float(u_hat[i])
        out[f"u0err_c{i + 1}"] = float(abs(u_hat[i] / u0[i] - 1))
    return out


def _reference_positions(cfg, t):
    q0 = torch.tensor(list(cfg.q0), dtype=torch.float64)
    p0 = torch.tensor(list(cfg.p0), dtype=torch.float64)
    return solve_peakons(q0.numpy(), p0.numpy(), [0.0, t], b=float(cfg.b)).q[-1]


@MEASURES.register("position_error_at")
def position_error_at(ctx, t, columns, signed=False):
    r"""$|\hat q_i(t)-q_i(t)|$ against the RK reference of the case's peakons, one column per peak
    (signed: the lag $q_i(t)-\hat q_i(t)$ instead)."""
    q, _ = _need_traj(ctx)
    ref = _reference_positions(ctx.cfg, ctx.time(t))
    k = ctx.index(t)
    return {c: (ref[i] - q[k, i]) if signed else abs(q[k, i] - ref[i]) for i, c in enumerate(columns)}


@MEASURES.register("mean_speed")
def mean_speed(ctx, t0, t1, column, peak=0):
    r"""$(\hat q(t_1)-\hat q(t_0))/(t_1-t_0)$ at the nearest grid times."""
    q, _ = _need_traj(ctx)
    i0, i1 = ctx.index(t0), ctx.index(t1)
    return {column: (q[i1, peak] - q[i0, peak]) / (ctx.t[i1] - ctx.t[i0])}


@MEASURES.register("mean_height")
def mean_height(ctx, t0, t1, column, peak=0):
    r"""Mean of $\hat h$ over the grid times from nearest-to-t0 to nearest-to-t1."""
    _, h = _need_traj(ctx)
    i0, i1 = ctx.index(t0), ctx.index(t1)
    return {column: float(np.ascontiguousarray(h[i0:i1 + 1, peak]).mean())}


@MEASURES.register("speed_height_error")
def speed_height_error(ctx, dt, t0, t1, columns):
    r"""Per peak: median over grid times in [t0, t1] of $|\hat v_i-\hat h_i|/\hat h_i$, with
    $\hat v_i$ the central difference of $\hat q_i$ over $\pm$dt. Only times where every peak is
    found and has a speed count; NaN if there are none."""
    q, h = _need_traj(ctx)
    t = ctx.t
    k = int(round(dt / (t[1] - t[0])))
    v = np.full_like(q, np.nan)
    v[k:-k] = (q[2 * k:] - q[:-2 * k]) / (t[2 * k:] - t[:-2 * k])[:, None]
    window = (t >= t0 - 1e-12) & (t <= t1 + 1e-12)
    ok = window & ~np.isnan(v).any(1) & ~np.isnan(h).any(1)
    rel = np.abs(v - h) / h
    return {c: float(np.median(rel[ok, i])) if ok.any() else np.nan for i, c in enumerate(columns)}


@MEASURES.register("n_missing")
def n_missing(ctx, column="n_missing", t0=None, t1=None, times_column=None):
    r"""Number of grid times where at least one peak is missing, counting only times in
    $[t_0, t_1]$ (default: the whole grid). times_column: also give the number of grid times
    in the window."""
    q, _ = _need_traj(ctx)
    eps = 1e-9 * ctx.T
    lo = -np.inf if t0 is None else ctx.time(t0) - eps
    hi = np.inf if t1 is None else ctx.time(t1) + eps
    window = (ctx.t >= lo) & (ctx.t <= hi)
    out = {column: int(np.isnan(q[window]).any(1).sum())}
    if times_column:
        out[times_column] = int(window.sum())
    return out


@MEASURES.register("conservation")
def conservation(ctx, n=8001, long=False):
    r"""$M(t)$, $E(t)$ at the grid times: start values relative to the exact values of the case's
    peakons ($M=2\sum p_j$, $E=\|u\|^2_{H^1}$) and maximum relative drift from the start.
    long: true adds columns M and E to the long table."""
    M, E = conserved_quantities(ctx.model, ctx.batch, ctx.t, *ctx.domain, n=n)
    ctx.conserved = {"M": M, "E": E}
    q0 = torch.tensor(list(ctx.cfg.q0), dtype=torch.float64)
    p0 = torch.tensor(list(ctx.cfg.p0), dtype=torch.float64)
    M_ex, E_ex = 2 * p0.sum().item(), h1_norm_sq(q0, p0).item()
    if long:
        ctx.long["M"], ctx.long["E"] = M, E
    return {"M0_rel": M[0] / M_ex, "E0_rel": E[0] / E_ex,
            "M_drift": float(np.abs(M - M[0]).max() / M[0]),
            "E_drift": float(np.abs(E - E[0]).max() / E[0])}


@MEASURES.register("drift_rate")
def drift_rate(ctx, windows, quantity="E"):
    r"""Rate of loss of a conserved quantity Q (M or E, from a conservation measure before it):
    $(Q(t_0)-Q(t_1))/(t_1-t_0)$ for each window {column: [t0, t1]}, at the nearest grid times."""
    if ctx.conserved is None:
        raise ValueError("drift_rate needs a conservation measure before it")
    Q = ctx.conserved[quantity]
    out = {}
    for column, (t0, t1) in windows.items():
        i0, i1 = ctx.index(t0), ctx.index(t1)
        out[column] = float((Q[i0] - Q[i1]) / (ctx.t[i1] - ctx.t[i0]))
    return out


@MEASURES.register("error_vs_time")
def error_vs_time(ctx, at=(), column="err_t"):
    r"""$e(t)=\|\hat u(\cdot,t)-u(\cdot,t)\|_{L^2}/\|u(\cdot,t)\|_{L^2}$ at each grid time, on the
    evaluator's x grid against the RK reference wave: long column `column`, and `column`{t}
    (e.g. err_t2) at the grid time nearest each t in `at`. With the grid times equal to the
    evaluator's, $\sqrt{\sum_t\|\hat u-u\|^2/\sum_t\|u\|^2}$ is its rel_l2_u."""
    x = eval_x_grid(ctx.cfg)
    ref = solve_peakons(list(ctx.cfg.q0), list(ctx.cfg.p0), ctx.t, b=float(ctx.cfg.b))
    u_ref = u_from_peakons(torch.from_numpy(x), torch.from_numpy(ref.q), torch.from_numpy(ref.p))
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    T, m = len(ctx.t), len(x)
    x_all = torch.as_tensor(np.tile(x, T), dtype=dtype, device=device).reshape(-1, 1)
    t_all = torch.as_tensor(np.repeat(ctx.t, m), dtype=dtype, device=device).reshape(-1, 1)
    with torch.no_grad():
        u = torch.cat([u_fn(x_all[i:i + EVAL_CHUNK], t_all[i:i + EVAL_CHUNK]).double().cpu()
                       for i in range(0, len(x_all), EVAL_CHUNK)]).reshape(T, m)
    err = (torch.linalg.norm(u - u_ref, dim=1) / torch.linalg.norm(u_ref, dim=1)).numpy()
    ctx.long[column] = err
    return {f"{column}{ctx.time(t):g}": float(err[ctx.index(t)]) for t in at}


@MEASURES.register("nonlocal_residual_vs_time")
def nonlocal_residual_vs_time(ctx, n_t=None, chunk=32):
    r"""Mean $R^2$ of the nonlocal form (term ch_nonlocal, case nl_nt > 0) on the case's nonlocal
    x grid at each of n_t uniform times in [0, T] (default: the grid times): long column R2_t
    (a separate long table with its own t if n_t differs from the grid). Scalars: R2_dense (mean
    over those times), R2_train (mean over the batch's own nl_t, the value ch_nonlocal uses) and
    R2_ratio = R2_dense / R2_train."""
    batch = ctx.batch
    if batch is None or "nl_t" not in batch:
        raise ValueError("nonlocal_residual_vs_time needs a case with nl_nt > 0")
    times = ctx.t if n_t is None else np.linspace(0.0, ctx.T, n_t)
    u_fn, dtype, device = as_field(ctx.model, batch)
    r2 = []
    for i in range(0, len(times), chunk):
        tt = torch.as_tensor(times[i:i + chunk], dtype=dtype, device=device).reshape(-1, 1)
        r = ch_nonlocal_residual(u_fn, dict(batch, nl_t=tt)).detach()
        r2.append((r ** 2).mean(1).double().cpu().numpy())
    r2 = np.concatenate(r2)
    train = (ch_nonlocal_residual(u_fn, batch).detach() ** 2).mean().item()
    if len(times) == len(ctx.t):
        ctx.long["R2_t"] = r2
    else:
        ctx.long_tables.append(pd.DataFrame({"t": times, "R2_t": r2}))
    dense = float(r2.mean())
    return {"R2_dense": dense, "R2_train": train, "R2_ratio": dense / train}


@MEASURES.register("ut_reconstruction")
def ut_reconstruction(ctx, nq):
    r"""How well the trapezoid rule of the u_t representation rebuilds a network that predicts u
    (field_rep u) or a reference row. For each n in nq: $v=\partial_t u$ by autograd at the nodes
    $s_j=jT/n$ and at the evaluator times, $\tilde u=u(x,0)+$ the cumulative trapezoid sum of
    the representation (bpinn/losses/ch_field.py) on the evaluator's (t, x) grid, and
    rec_rel_l2_nq{n} $=\|\tilde u-u\|/\|u\|$ over all evaluator times, rec_max_nq{n} $=\max|\tilde u-u|$."""
    if ut_rep(ctx.batch):
        raise ValueError("ut_reconstruction is for a network that predicts u (field_rep u)")
    x = eval_x_grid(ctx.cfg)
    t_eval = np.linspace(0.0, ctx.T, int(ctx.cfg.n_eval))
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    m = len(x)

    def u_and_ut(times):
        x_all = torch.as_tensor(np.tile(x, len(times)), dtype=dtype, device=device).reshape(-1, 1)
        t_all = torch.as_tensor(np.repeat(times, m), dtype=dtype, device=device).reshape(-1, 1)
        us, uts = [], []
        for i in range(0, len(x_all), EVAL_CHUNK):
            tt = t_all[i:i + EVAL_CHUNK].clone().requires_grad_(True)
            u = u_fn(x_all[i:i + EVAL_CHUNK], tt)
            u_t = torch.autograd.grad(u.sum(), tt)[0]
            us.append(u.detach().double().cpu())
            uts.append(u_t.detach().double().cpu())
        return torch.cat(us).reshape(len(times), m), torch.cat(uts).reshape(len(times), m)

    u, v_eval = u_and_ut(t_eval)
    out = {}
    for n in nq:
        n = int(n)
        delta = ctx.T / n
        _, V = u_and_ut(np.linspace(0.0, ctx.T, n + 1))
        C = trapezoid_cumsum(V.T, delta).T                   # (n + 1, m)
        k, at_node = ut_node_index(torch.from_numpy(t_eval), n, ctx.T)
        w = torch.where(at_node[:, None], V[k], v_eval)
        rec = u[0] + C[k] + 0.5 * (torch.from_numpy(t_eval) - k * delta)[:, None] * (V[k] + w)
        out[f"rec_rel_l2_nq{n}"] = (torch.linalg.norm(rec - u) / torch.linalg.norm(u)).item()
        out[f"rec_max_nq{n}"] = (rec - u).abs().max().item()
    return out


def _u_and_ux(ctx, x, times, extra=0):
    """u and u_x (autograd) of the run's field at x (m,) for each of times: (len(times), m) float64
    CPU arrays each, time-major in chunks of about EVAL_CHUNK points (`extra` network points per time
    added to the count, e.g. node values)."""
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    m = len(x)
    step = max(1, EVAL_CHUNK // (m + extra))
    xs = torch.as_tensor(np.asarray(x, dtype=float), dtype=dtype, device=device)
    us, uxs = [], []
    for i in range(0, len(times), step):
        tc = torch.as_tensor(np.asarray(times[i:i + step], dtype=float), dtype=dtype, device=device)
        xx = xs.repeat(len(tc)).reshape(-1, 1).clone().requires_grad_(True)
        u = u_fn(xx, tc.repeat_interleave(m).reshape(-1, 1))
        u_x = torch.autograd.grad(u.sum(), xx)[0]
        us.append(u.detach().double().cpu().reshape(len(tc), m))
        uxs.append(u_x.detach().double().cpu().reshape(len(tc), m))
    return torch.cat(us), torch.cat(uxs)


@MEASURES.register("ux_reconstruction")
def ux_reconstruction(ctx, nq):
    r"""How well the trapezoid rule of the u_x representation rebuilds a network that predicts u
    (field_rep u) or a reference row. For each n in nq: $w=\partial_x u$ by autograd at the nodes
    $y_j=x_{min}+j(x_{max}-x_{min})/n$ of the training domain and on the evaluator's x grid, at the
    evaluator times; $\tilde u$ = the cumulative trapezoid sum of the representation
    (bpinn/losses/ch_field.py) from $\tilde u(x_{min},t)=0$ on the evaluator's (t, x) grid, and
    rec_rel_l2_nq{n} $=\|\tilde u-u\|/\|u\|$ over all evaluator times, rec_max_nq{n} $=\max|\tilde u-u|$."""
    if grid_rep(ctx.batch):
        raise ValueError("ux_reconstruction is for a network that predicts u (field_rep u)")
    x = eval_x_grid(ctx.cfg)
    t_eval = np.linspace(0.0, ctx.T, int(ctx.cfg.n_eval))
    a, b = ctx.domain
    u, w_eval = _u_and_ux(ctx, x, t_eval)
    out = {}
    for n in nq:
        n = int(n)
        delta = (b - a) / n
        y = a + np.arange(n + 1) * delta
        y[-1] = b
        _, W = _u_and_ux(ctx, y, t_eval)                     # (len(t_eval), n + 1)
        C = trapezoid_cumsum(W, delta)
        k, at_node = ut_node_index(torch.from_numpy(x - a), n, b - a)
        w = torch.where(at_node[None, :], W[:, k], w_eval)
        rec = C[:, k] + 0.5 * torch.from_numpy(x - y[k.numpy()])[None, :] * (W[:, k] + w)
        out[f"rec_rel_l2_nq{n}"] = (torch.linalg.norm(rec - u) / torch.linalg.norm(u)).item()
        out[f"rec_max_nq{n}"] = (rec - u).abs().max().item()
    return out


@MEASURES.register("right_end")
def right_end(ctx, column="right_end"):
    r"""$\max_t|u(x_{max},t)|$ over the grid times, $x_{max}$ the right end of the training domain
    (the boundary condition there)."""
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    t = torch.as_tensor(ctx.t, dtype=dtype, device=device).reshape(-1, 1)
    x = torch.full_like(t, ctx.domain[1])
    with torch.no_grad():
        u = torch.cat([u_fn(x[i:i + EVAL_CHUNK], t[i:i + EVAL_CHUNK]).double().cpu()
                       for i in range(0, len(t), EVAL_CHUNK)])
    return {column: u.abs().max().item()}


@MEASURES.register("crest_sharpness")
def crest_sharpness(ctx, delta=0.05, t0=0.5, column="jump"):
    r"""Jump of $u_x$ across each tracked crest (peak_trajectory / peaks_trajectory before it),
    $u_x(\hat q_i-\delta,t)-u_x(\hat q_i+\delta,t)$ (autograd), against the exact $2p_i(t)$ of the RK
    reference (crests and reference peakons both left to right). Long columns {column}{i} (measured),
    {column}{i}_ex ($2p_i$) and {column}_ratio (measured / exact for the tallest crest, the one with
    the largest exact $p_i(t)$); NaN at times where a crest is missing. Scalars: jump_ratio_mean, the
    mean of {column}_ratio over the grid times in $[t_0,T]$ (NaN times left out), and jump_ratio_n,
    the number of times averaged. The exact field gives a ratio slightly below 1 ($\approx e^{-\delta}$)."""
    q, _ = _need_traj(ctx)
    ref = solve_peakons(list(ctx.cfg.q0), list(ctx.cfg.p0), ctx.t, b=float(ctx.cfg.b))
    order = np.argsort(ref.q, axis=1)
    p = np.take_along_axis(ref.p, order, axis=1)
    if p.shape[1] != q.shape[1]:
        raise ValueError(f"crest_sharpness needs a trajectory of {p.shape[1]} crests, not {q.shape[1]}")
    n_t, n_c = q.shape
    missing = np.isnan(q).any(1)
    qq = np.where(missing[:, None], 0.0, q)
    pts = np.stack([qq - delta, qq + delta], axis=2).reshape(n_t, 2 * n_c)
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    extra = nodes_per_time(ctx.batch) if ctx.batch is not None else 0
    step = max(1, EVAL_CHUNK // (2 * n_c + extra))
    ux = []
    for i in range(0, n_t, step):
        xx = torch.as_tensor(pts[i:i + step], dtype=dtype, device=device).reshape(-1, 1).requires_grad_(True)
        tt = torch.as_tensor(np.repeat(ctx.t[i:i + step], 2 * n_c), dtype=dtype, device=device).reshape(-1, 1)
        u = u_fn(xx, tt)
        ux.append(torch.autograd.grad(u.sum(), xx)[0].detach().double().cpu().numpy().reshape(-1, n_c, 2))
    ux = np.concatenate(ux)
    jump = ux[:, :, 0] - ux[:, :, 1]
    jump[missing] = np.nan
    exact = 2.0 * p
    tall = np.argmax(p, axis=1)
    ratio = jump[np.arange(n_t), tall] / exact[np.arange(n_t), tall]
    for i in range(n_c):
        ctx.long[f"{column}{i + 1}"] = jump[:, i]
        ctx.long[f"{column}{i + 1}_ex"] = exact[:, i]
    ctx.long[f"{column}_ratio"] = ratio
    window = (ctx.t >= ctx.time(t0) - 1e-9 * ctx.T) & ~np.isnan(ratio)
    return {"jump_ratio_mean": float(ratio[window].mean()) if window.any() else np.nan,
            "jump_ratio_n": int(window.sum())}


def _u_derivs(ctx, x, times, extra=0):
    """u, u_x, u_t, u_xx (autograd) of the run's field at x (m,) for each of times: (len(times), m)
    float64 CPU arrays each, time-major in chunks of about EVAL_CHUNK points (`extra` network points
    per time added to the count, e.g. node values)."""
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    m = len(x)
    step = max(1, EVAL_CHUNK // (m + extra))
    xs = torch.as_tensor(np.asarray(x, dtype=float), dtype=dtype, device=device)
    out = [[], [], [], []]
    for i in range(0, len(times), step):
        tc = torch.as_tensor(np.asarray(times[i:i + step], dtype=float), dtype=dtype, device=device)
        xx = xs.repeat(len(tc)).reshape(-1, 1).clone().requires_grad_(True)
        tt = tc.repeat_interleave(m).reshape(-1, 1).clone().requires_grad_(True)
        u = u_fn(xx, tt)
        u_x, u_t = torch.autograd.grad(u.sum(), (xx, tt), create_graph=True)
        u_xx = torch.autograd.grad(u_x.sum(), xx)[0]
        for lst, arr in zip(out, (u, u_x, u_t, u_xx)):
            lst.append(arr.detach().double().cpu().numpy().reshape(len(tc), m))
    return tuple(np.concatenate(lst) for lst in out)


@functools.lru_cache(maxsize=2)
def _weights(a, b, n):
    return nonlocal_weights(a, b, n)


def trapezoid_weights(x):
    """Trapezoid weights of a uniform grid x (n,): $\\int g\\,dx\\approx\\sum_j w_jg_j$."""
    w = np.full(len(x), (x[-1] - x[0]) / (len(x) - 1))
    w[0] = w[-1] = 0.5 * w[1]
    return w


def strip_mask(x, q, delta):
    r"""(len(q), len(x)) mask of $S_\delta=\{x:|x-q_i|<\delta$ for some tracked crest $q_i\}$ at each
    time; q (n_t, n_crests) with NaN for missing crests (not in the strip)."""
    q = np.asarray(q, dtype=float)
    with np.errstate(invalid="ignore"):
        return (np.abs(np.asarray(x)[None, None, :] - q[:, :, None]) < delta).any(axis=1)


def strip_share(g, mask, wq):
    r"""Share $\int_{S}g\,dx/\int g\,dx$ at each time: g, mask (n_t, n), wq trapezoid weights (n,);
    NaN where $\int g\,dx=0$."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return ((g * mask) @ wq) / (g @ wq)


def _exact_p_left_to_right(ctx):
    """Exact p_i(t) at the grid times (RK reference), crests left to right."""
    ref = solve_peakons(list(ctx.cfg.q0), list(ctx.cfg.p0), ctx.t, b=float(ctx.cfg.b))
    return np.take_along_axis(ref.p, np.argsort(ref.q, axis=1), axis=1)


@MEASURES.register("energy_budget")
def energy_budget(ctx, n_t=161, nx=4801, deltas=(0.1, 0.2, 0.5), min_height=0.05, n=40001, t0=0.25, t1=None):
    r"""Energy and mass budget of the field at n_t uniform times in [0, T] on the uniform grid of nx
    points over the training domain: $E=\int(u^2+u_x^2)dx$, $M=\int u\,dx$ (trapezoid; u, u_x, u_t,
    u_xx by autograd), dEdt_meas, dMdt_meas = their differences in t (np.gradient: central inside,
    one-sided at 0 and T), and with $R=u_t+uu_x+P_x$ ($P_x$ by the product integration of ch_nonlocal,
    nonlocal_weights, on this grid) and $m=u-u_{xx}$: dEdt_pred $=2\int mR\,dx$, dMdt_pred $=\int R\,dx$.
    Strips $S_\delta$ around the crests tracked by peaks_trajectory (as many crests as the case's q0,
    min_height) at these times: leak_share_d{δ} (share of $2\int mR$ from $S_\delta$),
    loss_share_d{δ} (share of $\int R^2$), strip_frac_d{δ} (width of $S_\delta$ / domain length).
    Long columns at these times (a separate long table with its own t unless n_t equals the grid):
    E_b, M_b, the four rates, and the shares. Scalars: budget_err
    $=|\int_{t_0}^{t_1}(\mathrm{dEdt\_meas}-\mathrm{dEdt\_pred})dt|/|E(t_1)-E(t_0)|$ (t1 default T - 0.25;
    trapezoid in t), dEdt_corr (Pearson correlation of meas and pred over the times in $[t_0,t_1]$),
    dE_rel $=|E(T)-E(0)|/E(0)$, dM_rel $=|M(T)-M(0)|/|M(0)|$, and the time means (all n_t times, NaN
    left out) of each share and strip fraction under the same names as the long columns."""
    a, b = ctx.domain
    a, b = float(a), float(b)
    times = np.linspace(0.0, ctx.T, n_t)
    x = np.linspace(a, b, nx)
    extra = nodes_per_time(ctx.batch) if ctx.batch is not None else 0
    u, u_x, u_t, u_xx = _u_derivs(ctx, x, times, extra)
    p_x = (u ** 2 + 0.5 * u_x ** 2) @ _weights(a, b, nx).T
    R = u_t + u * u_x + p_x
    leak = 2.0 * (u - u_xx) * R
    wq = trapezoid_weights(x)
    E, M = (u ** 2 + u_x ** 2) @ wq, u @ wq
    cols = {"E_b": E, "M_b": M, "dEdt_meas": np.gradient(E, times), "dEdt_pred": leak @ wq,
            "dMdt_meas": np.gradient(M, times), "dMdt_pred": R @ wq}
    # Eq. (4) of the paper: |2 int m R dx| <= ||2m||_L2 ||R||_L2 (Cauchy-Schwarz, same quadrature)
    cols["norm_2m"] = np.sqrt((2.0 * (u - u_xx)) ** 2 @ wq)
    cols["norm_R"] = np.sqrt(R ** 2 @ wq)
    cols["leak_bound"] = cols["norm_2m"] * cols["norm_R"]
    cols["leak_bound_ratio"] = np.abs(cols["dEdt_pred"]) / cols["leak_bound"]
    q, _ = peaks_trajectory(ctx.model, ctx.batch, times, a, b, n_peaks=len(ctx.cfg.q0), n=n,
                            min_height=min_height)
    for d in deltas:
        mask = strip_mask(x, q, d)
        cols[f"leak_share_d{d:g}"] = strip_share(leak, mask, wq)
        cols[f"loss_share_d{d:g}"] = strip_share(R ** 2, mask, wq)
        cols[f"strip_frac_d{d:g}"] = (mask @ wq) / (b - a)
    if len(times) == len(ctx.t):
        ctx.long.update(cols)
    else:
        ctx.long_tables.append(pd.DataFrame({"t": times, **cols}))
    t1 = ctx.T - 0.25 if t1 is None else ctx.time(t1)
    tol = 1e-9 * ctx.T
    win = (times >= t0 - tol) & (times <= t1 + tol)
    i0, i1 = np.flatnonzero(win)[[0, -1]]
    diff = cols["dEdt_meas"][win] - cols["dEdt_pred"][win]
    out = {"budget_err": float(abs(np.trapezoid(diff, times[win])) / abs(E[i1] - E[i0])),
           "dEdt_corr": float(np.corrcoef(cols["dEdt_meas"][win], cols["dEdt_pred"][win])[0, 1]),
           "dE_rel": float(abs(E[-1] - E[0]) / E[0]), "dM_rel": float(abs(M[-1] - M[0]) / abs(M[0])),
           "norm_2m_mean": float(np.mean(cols["norm_2m"])), "norm_R_mean": float(np.mean(cols["norm_R"])),
           "leak_bound_mean": float(np.mean(cols["leak_bound"])),
           "abs_leak_mean": float(np.mean(np.abs(cols["dEdt_pred"]))),
           "drift_allowed": float(np.trapezoid(cols["leak_bound"], times) / E[0]),
           "drift_leak": float(np.trapezoid(np.abs(cols["dEdt_pred"]), times) / E[0]),
           "leak_bound_ratio_mean": float(np.mean(cols["leak_bound_ratio"])),
           "leak_bound_ratio_max": float(np.max(cols["leak_bound_ratio"]))}
    for d in deltas:
        for kind in ("leak_share", "loss_share", "strip_frac"):
            out[f"{kind}_d{d:g}"] = float(np.nanmean(cols[f"{kind}_d{d:g}"]))
    return out


@MEASURES.register("tip_width")
def tip_width(ctx, side=0.3, n=1201, t0=0.0, column="eps"):
    r"""Width of each tracked crest's tip (peak_trajectory / peaks_trajectory before it): with the
    one-sided limits $L_\mp=|u_x(\hat q_i\mp\,$side$)|$, $\varepsilon_i(t)$ = the distance between the
    points nearest $\hat q_i$ on each side where $|u_x|$ (autograd, on n points spanning
    $\hat q_i\pm$ side) first reaches $L_\mp/2$; NaN where a crest is missing or a side never reaches
    it. Long columns {column}{i}; scalars eps_mean = the mean of $\varepsilon$ of the tallest crest
    (largest exact $p_i(t)$, crests left to right) over the grid times in $[t_0,T]$ (NaN left out) and
    eps_n, the number of times averaged."""
    q, _ = _need_traj(ctx)
    n = int(n) | 1                                     # odd: the middle point is q_hat
    p = _exact_p_left_to_right(ctx)
    if p.shape[1] != q.shape[1]:
        raise ValueError(f"tip_width needs a trajectory of {p.shape[1]} crests, not {q.shape[1]}")
    n_t, n_c = q.shape
    missing = np.isnan(q)
    off = np.linspace(-side, side, n)
    pts = np.where(missing, 0.0, q)[:, :, None] + off[None, None, :]
    u_fn, dtype, device = as_field(ctx.model, ctx.batch)
    extra = nodes_per_time(ctx.batch) if ctx.batch is not None else 0
    step = max(1, EVAL_CHUNK // (n_c * n + extra))
    g = []
    for i in range(0, n_t, step):
        xx = torch.as_tensor(pts[i:i + step], dtype=dtype, device=device).reshape(-1, 1).requires_grad_(True)
        tt = torch.as_tensor(np.repeat(ctx.t[i:i + step], n_c * n), dtype=dtype, device=device).reshape(-1, 1)
        u = u_fn(xx, tt)
        g.append(torch.autograd.grad(u.sum(), xx)[0].detach().abs().double().cpu().numpy().reshape(-1, n_c, n))
    g = np.concatenate(g)
    c0, h = n // 2, off[1] - off[0]

    def reach(side_values, limit):                     # side_values outward from q_hat
        hit = side_values >= 0.5 * limit[..., None]
        return np.where(hit.any(-1), hit.argmax(-1) * h, np.nan)

    eps = reach(g[..., c0::-1], g[..., 0]) + reach(g[..., c0:], g[..., -1])
    eps[missing] = np.nan
    for i in range(n_c):
        ctx.long[f"{column}{i + 1}"] = eps[:, i]
    tall = eps[np.arange(n_t), np.argmax(p, axis=1)]
    window = (ctx.t >= ctx.time(t0) - 1e-9 * ctx.T) & ~np.isnan(tall)
    return {"eps_mean": float(tall[window].mean()) if window.any() else np.nan, "eps_n": int(window.sum())}


def _stage_rows(m, stage):
    if stage is None:
        return m
    return m[m["stage"] == stage] if "stage" in m else m.iloc[0:0]


@MEASURES.register("training_curves")
def training_curves(ctx, columns, dropna=None, stage=None):
    """Rows of metrics.csv (step and the given columns) into the long table; rows where `dropna`
    is empty are left out, and with `stage` (e.g. lbfgs) only that stage's rows are kept."""
    m = _stage_rows(load_metrics(ctx.run), stage)
    if dropna is not None:
        m = m.dropna(subset=[dropna]) if dropna in m else m.iloc[0:0]
    ctx.long_tables.append(m.reindex(columns=["step", *columns]).reset_index(drop=True))
    return {}


@MEASURES.register("kink_beta")
def kink_beta(ctx):
    """kink_beta_min and kink_beta_median of meta.json kink_beta_final (models with kink units);
    NaN for other runs and reference rows."""
    beta = (ctx.meta or {}).get("kink_beta_final")
    if not beta:
        return {"kink_beta_min": np.nan, "kink_beta_median": np.nan}
    return {"kink_beta_min": float(np.min(beta)), "kink_beta_median": float(np.median(beta))}


CURVE_STATS = ("first", "last", "min", "max", "mean")


@MEASURES.register("curve_stats")
def curve_stats(ctx, column, stats, stage=None):
    """Scalars of one metrics.csv column over the rows where it is set (optionally one `stage`):
    stats {out_column: first|last|min|max|mean}; first / last in step order. NaN if no row has it."""
    for fn in stats.values():
        if fn not in CURVE_STATS:
            raise ValueError(f"curve_stats: {fn!r} not in {CURVE_STATS}")
    m = _stage_rows(load_metrics(ctx.run), stage)
    v = m.sort_values("step")[column].dropna().to_numpy(dtype=float) if column in m else np.array([])
    if v.size == 0:
        return {out: np.nan for out in stats}
    f = {"first": v[0], "last": v[-1], "min": v.min(), "max": v.max(), "mean": v.mean()}
    return {out: float(f[fn]) for out, fn in stats.items()}


def _matches(cfg, where):
    for key, value in (where or {}).items():
        if OmegaConf.select(cfg, key) != value:
            return False
    return True


def select_runs(select, root=RUNS_ROOT):
    """[(run_name, folder, {group/constant columns})] in selection order; a reference entry gives
    ("reference", {case, case_overrides}, columns)."""
    out = []
    for entry in select:
        extra = ({"group": entry["group"]} if "group" in entry else {}) | dict(entry.get("columns") or {})
        if entry.get("reference"):
            out.append(("reference", {"case": entry.get("case"),
                                      "case_overrides": list(entry.get("case_overrides") or [])}, extra))
            continue
        found = finished_runs(entry["family"], root)
        if "glob" in entry:
            patterns = [entry["glob"]] if isinstance(entry["glob"], str) else entry["glob"]
            names = sorted(n for n in found if any(fnmatch.fnmatchcase(n, p) for p in patterns))
        else:
            names = entry["run_names"]
        for name in names:
            run = found.get(name)
            if run is None:
                print(f"missing: {entry['family']} / {name}")
                continue
            if not _matches(load_config(run), entry.get("where")):
                continue
            out.append((name, run, extra))
    return out


def measure_context(ctx, measures):
    """{column: value} of the measurements, in order, on one run or field context."""
    row = {}
    for m in measures:
        m = {"name": m} if isinstance(m, str) else dict(m)
        row.update(MEASURES.get(m.pop("name"))(ctx, **m))
    return row


def measure(select, measures, n_t=201, case="own", device="cpu", sort_by=None, root=RUNS_ROOT,
            case_overrides=()):
    """(rows, long) DataFrames, see the module docstring."""
    torch.set_default_dtype(torch.float64)
    runs = select_runs(select, root)
    if sort_by == "run_name":
        runs = sorted(runs, key=lambda r: r[0])
    has_group = any("group" in extra for _, _, extra in runs)
    rows, longs = [], []
    for name, run, extra in runs:
        if isinstance(run, dict):  # reference entry
            ref_case = run["case"] or (None if case == "own" else case)
            if ref_case is None:
                raise ValueError("a reference entry needs a case (in the entry or the step)")
            ctx = reference_context(case_config(ref_case, run["case_overrides"]), device, n_t)
            folder = ""
        else:
            ctx = RunContext(run, case, device, n_t, case_overrides)
            folder = repo_relative(run)
        row = {"group": extra.get("group")} if has_group else {}
        row |= {k: v for k, v in extra.items() if k != "group"}
        row |= {"run_name": name, "run": folder}
        row |= measure_context(ctx, measures)
        rows.append(row)
        long = ctx.long_frame()
        if long is not None:
            long.insert(0, "run_name", name)
            longs.append(long)
        print(row)
    return pd.DataFrame(rows), (pd.concat(longs, ignore_index=True) if longs else None)
