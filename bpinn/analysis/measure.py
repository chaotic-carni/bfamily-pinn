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

Rows: [group], the constant columns, run_name, run (folder), then the measurement columns in the
order of `measures`. Time series go to a second, long-format table: run_name, then `t` with the
per-time columns (trajectories, conservation) or `step` with the training-curve columns.

Each measurement runs on the run's own case config (case="own", default) or on a named case
config; "T" as a time means the case's t_max. Times are a uniform grid of n_t points on [0, T].
"""

import fnmatch
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from omegaconf import OmegaConf

from bpinn.analysis.runs import (RUNS_ROOT, finished_runs, load_config, load_meta, load_metrics,
                                 load_network)
from bpinn.data import CASES, EVALUATORS
from bpinn.diagnostics.conservation import conserved_quantities
from bpinn.diagnostics.loss_compare import repo_relative, u_at_time
from bpinn.diagnostics.loss_eval import loss_terms_of_field, peak_position
from bpinn.diagnostics.trajectory import peak_trajectory, peaks_trajectory
from bpinn.losses.ch_field import model_field
from bpinn.physics.norms import h1_norm_sq
from bpinn.reference.rk_solver import solve_peakons
from bpinn.registry import Registry

REPO = Path(__file__).resolve().parent.parent.parent

# name -> fn(ctx, **params) -> {column: value}; may add per-time columns to ctx.long
MEASURES = Registry("measure")


class RunContext:
    """One run under measurement: its meta, case config, time grid; network and batch on demand."""

    def __init__(self, run, case, device, n_t):
        self.run, self.device = Path(run), device
        self.meta = load_meta(run)
        self.cfg = load_config(run).case if case == "own" else \
            OmegaConf.load(REPO / "configs" / "case" / f"{case}.yaml")
        self.T = float(self.cfg.t_max) if "t_max" in self.cfg else None
        self.t = np.linspace(0.0, self.T, n_t) if self.T is not None else None
        self.long = {}           # per-time columns over self.t
        self.long_tables = []    # other long tables (own index columns)
        self.traj = None         # (q, h) of shape (len(t), n_peaks)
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
    """An analytic field (x, t) -> u measured like a network (no run folder, no batch): for
    checks of the trajectory and conservation measurements on exact solutions."""

    def __init__(self, field, case_cfg, n_t, x_min, x_max):
        self.run, self.device, self.meta, self.cfg = None, "cpu", {}, case_cfg
        self.T = float(case_cfg.t_max)
        self.t = np.linspace(0.0, self.T, n_t)
        self.long, self.long_tables, self.traj = {}, [], None
        self._model, self._batch, self._domain = field, None, (x_min, x_max)

    @property
    def batch(self):
        return None

    @property
    def domain(self):
        return self._domain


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


def _reference_positions(cfg, t):
    q0 = torch.tensor(list(cfg.q0), dtype=torch.float64)
    p0 = torch.tensor(list(cfg.p0), dtype=torch.float64)
    return solve_peakons(q0.numpy(), p0.numpy(), [0.0, t], b=float(cfg.b)).q[-1]


@MEASURES.register("position_error_at")
def position_error_at(ctx, t, columns):
    r"""$|\hat q_i(t)-q_i(t)|$ against the RK reference of the case's peakons, one column per peak."""
    q, _ = _need_traj(ctx)
    ref = _reference_positions(ctx.cfg, ctx.time(t))
    k = ctx.index(t)
    return {c: abs(q[k, i] - ref[i]) for i, c in enumerate(columns)}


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
    q0 = torch.tensor(list(ctx.cfg.q0), dtype=torch.float64)
    p0 = torch.tensor(list(ctx.cfg.p0), dtype=torch.float64)
    M_ex, E_ex = 2 * p0.sum().item(), h1_norm_sq(q0, p0).item()
    if long:
        ctx.long["M"], ctx.long["E"] = M, E
    return {"M0_rel": M[0] / M_ex, "E0_rel": E[0] / E_ex,
            "M_drift": float(np.abs(M - M[0]).max() / M[0]),
            "E_drift": float(np.abs(E - E[0]).max() / E[0])}


@MEASURES.register("training_curves")
def training_curves(ctx, columns, dropna=None):
    """Rows of metrics.csv (step and the given columns) into the long table; rows where `dropna`
    is empty are left out."""
    m = load_metrics(ctx.run)
    if dropna is not None:
        m = m.dropna(subset=[dropna]) if dropna in m else m.iloc[0:0]
    ctx.long_tables.append(m.reindex(columns=["step", *columns]).reset_index(drop=True))
    return {}


def _matches(cfg, where):
    for key, value in (where or {}).items():
        if OmegaConf.select(cfg, key) != value:
            return False
    return True


def select_runs(select, root=RUNS_ROOT):
    """[(run_name, folder, {group/constant columns})] in selection order."""
    out = []
    for entry in select:
        found = finished_runs(entry["family"], root)
        if "glob" in entry:
            patterns = [entry["glob"]] if isinstance(entry["glob"], str) else entry["glob"]
            names = sorted(n for n in found if any(fnmatch.fnmatchcase(n, p) for p in patterns))
        else:
            names = entry["run_names"]
        extra = ({"group": entry["group"]} if "group" in entry else {}) | dict(entry.get("columns") or {})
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


def measure(select, measures, n_t=201, case="own", device="cpu", sort_by=None, root=RUNS_ROOT):
    """(rows, long) DataFrames, see the module docstring."""
    torch.set_default_dtype(torch.float64)
    runs = select_runs(select, root)
    if sort_by == "run_name":
        runs = sorted(runs, key=lambda r: r[0])
    has_group = any("group" in extra for _, _, extra in runs)
    rows, longs = [], []
    for name, run, extra in runs:
        ctx = RunContext(run, case, device, n_t)
        row = {"group": extra.get("group")} if has_group else {}
        row |= {k: v for k, v in extra.items() if k != "group"}
        row |= {"run_name": name, "run": repo_relative(run)}
        row |= measure_context(ctx, measures)
        rows.append(row)
        long = ctx.long_frame()
        if long is not None:
            long.insert(0, "run_name", name)
            longs.append(long)
        print(row)
    return pd.DataFrame(rows), (pd.concat(longs, ignore_index=True) if longs else None)
