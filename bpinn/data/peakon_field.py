"""Case builder and evaluator for the plain field PINN on peakon problems (M11, preliminary).

Uses the SAME physical cases as the ODE-PINN (same q0, p0, b, t_max; same `id`), so both
methods land in the same family and can be compared case by case. Extra keys:
    name: peakon_field
    x_pad: 8.0      # x-domain = [min q - x_pad, max q_ref(t_max) + x_pad]
    n_f: 3000       # PDE collocation points (uniform random in the space-time box)
    n_ic: 400       # initial-condition points
    n_bc: 100       # boundary points per side
    n_h1: 4000      # x-points for the H^1 quadrature in the evaluator
    hard_ic: false  # true: u = u0(x) + (t/T) N(x, t), initial condition built in (same as ODE-PINN)
    n_data: 0       # > 0: add x_d, t_d, u_d, supervised points from the exact reference (term field_data)
    nl_times: random  # times of the nonlocal term: random (seed col_seed + 1) or uniform (0 and T included)
    field_rep: u    # ut: the network predicts u_t, u rebuilt by the trapezoid rule on ut_nq steps;
                    # ux: the network predicts u_x, u rebuilt from x_min by the trapezoid rule on ux_nq
                    # x steps over the training domain (ux_nq a multiple of nl_nx - 1)
    erate_nt: 81    # times of the ch_erate term (batch key erate_nt; with nl_nt > 0 the batch also holds
                    # erate_E0, the exact energy of the initial peakon sum)
"""

import numpy as np
import torch

from bpinn.data.registry import CASES, EVALUATORS, TRACKERS
from bpinn.losses.ch_field import field_u, field_u_grid, grid_rep, nonlocal_weights, peakon_energy
from bpinn.physics.peakons import u_from_peakons
from bpinn.reference.rk_solver import solve_peakons

EVAL_CHUNK = 50_000  # most points per network pass in the evaluator


def _reference(case_cfg, times):
    q0, p0 = np.array(list(case_cfg.q0), float), np.array(list(case_cfg.p0), float)
    ref = solve_peakons(q0, p0, times, b=float(case_cfg.b))
    if not ref.success:
        raise RuntimeError(f"reference solver failed: {ref.message}")
    return q0, p0, ref


def _domain(case_cfg, ref):
    x_min = float(ref.q.min()) - case_cfg.x_pad
    x_max = float(ref.q.max()) + case_cfg.x_pad
    return x_min, x_max


def _ic_points(case_cfg, q0, x_min, x_max, dtype):
    """IC points (n, 1). ic_points uniform (default): n_ic evenly spaced over the training domain.
    crests: those plus, for each initial crest q0_i, ic_crest_n points (default 41) evenly spaced on
    [q0_i - h, q0_i + h], h = ic_crest_halfwidth (default 0.5), with q0_i itself exactly when
    ic_crest_n is odd; clipped to the domain, merged and sorted (duplicates kept)."""
    x_ic = torch.linspace(x_min, x_max, case_cfg.n_ic, dtype=dtype)
    kind = case_cfg.get("ic_points", "uniform")
    if kind == "crests":
        n, h = int(case_cfg.get("ic_crest_n", 41)), float(case_cfg.get("ic_crest_halfwidth", 0.5))
        offsets = torch.linspace(-1.0, 1.0, n, dtype=dtype)
        if n % 2 == 1:
            offsets[n // 2] = 0.0
        clusters = [float(q) + h * offsets for q in q0]
        pts = torch.cat([x_ic, *clusters])
        pts = pts[(pts >= x_min) & (pts <= x_max)]
        x_ic = torch.sort(pts).values
    elif kind != "uniform":
        raise ValueError(f"ic_points must be uniform or crests, not {kind}")
    return x_ic.reshape(-1, 1)


@CASES.register("peakon_field")
def peakon_field_case(case_cfg, device):
    if case_cfg.period is not None:
        raise ValueError("the field PINN baseline only supports the real line (period: null)")
    dtype = torch.get_default_dtype()
    q0, p0, ref = _reference(case_cfg, np.linspace(0.0, case_cfg.t_max, 41))
    x_min, x_max = _domain(case_cfg, ref)

    def tensor(a):
        return torch.as_tensor(a, dtype=dtype, device=device).reshape(-1, 1)

    # collocation points: own generator (case key col_seed, default 12345), independent of the model seed
    gen = torch.Generator().manual_seed(int(case_cfg.get("col_seed", 12345)))
    x_f = x_min + (x_max - x_min) * torch.rand(case_cfg.n_f, 1, generator=gen, dtype=dtype)
    t_f = case_cfg.t_max * torch.rand(case_cfg.n_f, 1, generator=gen, dtype=dtype)
    x_ic = _ic_points(case_cfg, q0, x_min, x_max, dtype)
    u_ic = u_from_peakons(x_ic[:, 0].double(), torch.from_numpy(q0), torch.from_numpy(p0))
    t_bc = torch.linspace(0.0, case_cfg.t_max, case_cfg.n_bc, dtype=dtype)
    x_bc = torch.cat([torch.full_like(t_bc, x_min), torch.full_like(t_bc, x_max)])
    batch = {
        "x_f": x_f.to(device).requires_grad_(True),
        "t_f": t_f.to(device).requires_grad_(True),
        "x_ic": x_ic.to(device),
        "u_ic": tensor(u_ic.numpy()),
        "x_bc": x_bc.reshape(-1, 1).to(device),
        "t_bc": torch.cat([t_bc, t_bc]).reshape(-1, 1).to(device),
        "x_shift": 0.5 * (x_min + x_max),
        "x_scale": 0.5 * (x_max - x_min),
        "t_max": float(case_cfg.t_max),
        "hard_ic": bool(case_cfg.get("hard_ic", False)),
        "q0": torch.as_tensor(q0, dtype=dtype, device=device),
        "p0": torch.as_tensor(p0, dtype=dtype, device=device),
    }
    if case_cfg.get("n_data", 0) > 0:
        batch.update(_data_points(case_cfg, x_min, x_max, q0, p0, dtype, device))
    if case_cfg.get("nl_nt", 0) > 0:
        batch.update(_nonlocal_points(case_cfg, x_min, x_max, dtype, device))
        chunk = int(case_cfg.get("nl_chunk", 0) or 0)
        if chunk > 0:
            batch["nl_chunk"] = chunk
        batch["erate_E0"] = peakon_energy(q0, p0)
        if case_cfg.get("erate_nt") is not None:
            batch["erate_nt"] = int(case_cfg.erate_nt)
    rep = case_cfg.get("field_rep", "u")
    if rep not in ("u", "ut", "ux"):
        raise ValueError(f"field_rep must be u, ut or ux, not {rep}")
    if rep == "ux":
        if batch["hard_ic"]:
            raise ValueError("field_rep ux takes the initial condition as a loss term; hard_ic must be false")
        nq = int(case_cfg.ux_nq)
        if case_cfg.get("nl_nt", 0) > 0 and nq % (int(case_cfg.nl_nx) - 1) != 0:
            raise ValueError(f"field_rep ux needs ux_nq to be a multiple of nl_nx - 1 (ux_nq {nq}, "
                             f"nl_nx {case_cfg.nl_nx}), so every nonlocal grid point is a node")
        batch.update({"field_rep": "ux", "ux_nq": nq, "ux_x_min": x_min, "ux_x_max": x_max})
    if rep == "ut":
        if batch["hard_ic"]:
            raise ValueError("field_rep ut has the initial condition built in; hard_ic must be false")
        nq = int(case_cfg.ut_nq)
        if case_cfg.get("nl_times", "random") == "uniform" and case_cfg.get("nl_nt", 0) > 0 \
                and int(case_cfg.nl_nt) - 1 != nq:
            raise ValueError(f"field_rep ut with uniform nl_times needs nl_nt - 1 == ut_nq "
                             f"(nl_nt {case_cfg.nl_nt}, ut_nq {nq}), so the nonlocal times are the nodes")
        batch.update({"field_rep": "ut", "ut_nq": nq})
    return batch


def _nonlocal_points(case_cfg, x_min, x_max, dtype, device):
    """nl_nt times (nl_times random: uniformly distributed in [0, T], own generator, seed
    col_seed + 1; uniform: equally spaced, 0 and T included), the uniform x grid of nl_nx points over
    the training domain and its quadrature weights (term ch_nonlocal)."""
    kind = case_cfg.get("nl_times", "random")
    if kind == "random":
        gen = torch.Generator().manual_seed(int(case_cfg.get("col_seed", 12345)) + 1)
        nl_t = case_cfg.t_max * torch.rand(case_cfg.nl_nt, 1, generator=gen, dtype=torch.float64)
    elif kind == "uniform":
        nl_t = torch.linspace(0.0, float(case_cfg.t_max), case_cfg.nl_nt, dtype=torch.float64).reshape(-1, 1)
    else:
        raise ValueError(f"nl_times must be random or uniform, not {kind}")
    nl_x = torch.linspace(x_min, x_max, case_cfg.nl_nx, dtype=torch.float64).reshape(-1, 1)
    nl_w = torch.from_numpy(nonlocal_weights(x_min, x_max, case_cfg.nl_nx))
    return {k: v.to(dtype=dtype, device=device) for k, v in
            {"nl_t": nl_t, "nl_x": nl_x, "nl_w": nl_w}.items()}


def _data_points(case_cfg, x_min, x_max, q0, p0, dtype, device):
    """n_data points uniform in the space-time box with u_d from the RK reference wave.
    Own generator (seed 54321), so the collocation points and the model seed are untouched."""
    gen = torch.Generator().manual_seed(54321)
    n = case_cfg.n_data
    x_d = x_min + (x_max - x_min) * torch.rand(n, generator=gen, dtype=torch.float64)
    t_d = case_cfg.t_max * torch.rand(n, generator=gen, dtype=torch.float64)
    times, inverse = np.unique(t_d.numpy(), return_inverse=True)
    if times[0] > 0.0:  # the solver starts at t_eval[0], which must be t = 0
        times, inverse = np.concatenate([[0.0], times]), inverse + 1
    ref = solve_peakons(q0, p0, times, b=float(case_cfg.b))
    if not ref.success:
        raise RuntimeError(f"reference solver failed: {ref.message}")
    q = torch.from_numpy(ref.q[inverse])                   # (n, n_peakons)
    p = torch.from_numpy(ref.p[inverse])
    u_d = u_from_peakons(x_d[:, None], q, p)[:, 0]          # one snapshot per point

    def col(a):
        return a.to(dtype=dtype, device=device).reshape(-1, 1)

    return {"x_d": col(x_d), "t_d": col(t_d), "u_d": col(u_d)}


def _ref_u_and_ux(x, q, p):
    """Reference u and u_x on x (m,) for each time: q, p (T, n) -> (T, m) each. Exact formulas."""
    d = x[None, :, None] - q[:, None, :]                  # (T, m, n)
    e = torch.exp(-d.abs()) * p[:, None, :]
    return e.sum(-1), (-torch.sign(d) * e).sum(-1)


def _x_plot(case_cfg, ref):
    """Plotting / L2 grid: same construction as the ODE-PINN evaluator."""
    return np.linspace(float(ref.q.min()) - 4.0, float(ref.q.max()) + 4.0, case_cfg.n_x)


def eval_x_grid(case_cfg):
    """The evaluator's x grid of rel_l2_u (reference extent over its n_eval times, +- 4)."""
    _, _, ref = _reference(case_cfg, np.linspace(0.0, case_cfg.t_max, case_cfg.n_eval))
    return _x_plot(case_cfg, ref)


@EVALUATORS.register("peakon_field")
def peakon_field_eval(model, case_cfg, device):
    """Compare u(x, t) of the field PINN with the reconstructed reference wave.

    Metrics: rel_l2_u over the whole (t, x) grid (same grid construction as the ODE-PINN
    evaluator: reference extent +- 4), and the relative H^1 error at every evaluation time by
    trapezoid quadrature on n_h1 points (u_x of the network by autograd, of the reference exactly).
    """
    dtype = next(model.parameters()).dtype
    t_eval = np.linspace(0.0, case_cfg.t_max, case_cfg.n_eval)
    q0, p0, ref = _reference(case_cfg, t_eval)
    x_lo, x_hi = _domain(case_cfg, ref)
    batch = peakon_field_case(case_cfg, device)
    q_ref, p_ref = torch.from_numpy(ref.q), torch.from_numpy(ref.p)

    def net(x_grid):
        """u and u_x of the network on x_grid for every evaluation time: (T, m) each, in chunks
        of at most EVAL_CHUNK points (autograd per chunk) to bound memory. The u_t and u_x
        representations evaluate the grid with field_u_grid (node values once per chunk)."""
        if grid_rep(batch):
            u, u_x = field_u_grid(model, torch.as_tensor(x_grid, dtype=dtype, device=device), t_eval,
                                  batch, with_ux=True)
            return u.double().cpu(), u_x.double().cpu()
        T, m = len(t_eval), len(x_grid)
        x_all = torch.as_tensor(np.tile(x_grid, T), dtype=dtype, device=device).reshape(-1, 1)
        t_all = torch.as_tensor(np.repeat(t_eval, m), dtype=dtype, device=device).reshape(-1, 1)
        us, uxs = [], []
        for i in range(0, len(x_all), EVAL_CHUNK):
            x = x_all[i:i + EVAL_CHUNK].clone().requires_grad_(True)
            u = field_u(model, x, t_all[i:i + EVAL_CHUNK], batch)
            u_x = torch.autograd.grad(u.sum(), x)[0]
            us.append(u.detach().double().cpu())
            uxs.append(u_x.detach().double().cpu())
        return torch.cat(us).reshape(T, m), torch.cat(uxs).reshape(T, m)

    x_plot = _x_plot(case_cfg, ref)
    u, _ = net(x_plot)
    u_ref = u_from_peakons(torch.from_numpy(x_plot), q_ref, p_ref)

    # H^1 by quadrature on a fine grid over the whole training domain
    x_h1 = np.linspace(x_lo, x_hi, case_cfg.n_h1)
    u_h, ux_h = net(x_h1)
    ur_h, urx_h = _ref_u_and_ux(torch.from_numpy(x_h1), q_ref, p_ref)
    xs = torch.from_numpy(x_h1)
    err_sq = torch.trapezoid((u_h - ur_h) ** 2 + (ux_h - urx_h) ** 2, xs, dim=1)
    ref_sq = torch.trapezoid(ur_h**2 + urx_h**2, xs, dim=1)
    h1_rel = torch.sqrt(err_sq / ref_sq)

    metrics = {
        "rel_l2_u": (torch.linalg.norm(u - u_ref) / torch.linalg.norm(u_ref)).item(),
        "max_abs_u": (u - u_ref).abs().max().item(),
        "h1_rel_final": h1_rel[-1].item(),
        "h1_rel_max": h1_rel.max().item(),
    }
    arrays = {"t": t_eval, "x": x_plot, "u": u.numpy(), "u_ref": u_ref.numpy(),
              "h1_rel": h1_rel.numpy(), "q_ref": ref.q, "p_ref": ref.p}
    return arrays, metrics


@TRACKERS.register("peakon_field")
def peakon_field_tracker(case_cfg, device):
    r"""Build a callback model -> {rel_l2_u, peak_pos_T, peak_height_0, peak_height_T} for
    tracking during training.

    rel_l2_u has the evaluator's definition (same (t, x) grid, same reference); peak_pos_T is
    the $x$ of $\max_x u(x, T)$ on a fine grid over the training domain, and peak_height_0,
    peak_height_T are $\max_x u(x, 0)$ and $\max_x u(x, T)$ on the same grid. The reference
    and the grids are built once here, so each call only evaluates the network.
    """
    from bpinn.diagnostics.loss_eval import peak_position
    from bpinn.diagnostics.trajectory import peak_trajectory

    dtype = torch.get_default_dtype()
    t_eval = np.linspace(0.0, case_cfg.t_max, case_cfg.n_eval)
    _, _, ref = _reference(case_cfg, t_eval)
    x_lo, x_hi = _domain(case_cfg, ref)
    batch = peakon_field_case(case_cfg, device)
    x_plot = _x_plot(case_cfg, ref)
    u_ref = u_from_peakons(torch.from_numpy(x_plot), torch.from_numpy(ref.q), torch.from_numpy(ref.p))
    T, m = len(t_eval), len(x_plot)
    x = torch.as_tensor(np.tile(x_plot, T), dtype=dtype, device=device).reshape(-1, 1)
    t = torch.as_tensor(np.repeat(t_eval, m), dtype=dtype, device=device).reshape(-1, 1)

    def callback(model):
        with torch.no_grad():
            u = field_u(model, x, t, batch).double().cpu().reshape(T, m)
        out = {
            "rel_l2_u": (torch.linalg.norm(u - u_ref) / torch.linalg.norm(u_ref)).item(),
            "peak_pos_T": peak_position(model, float(case_cfg.t_max), x_lo, x_hi, batch=batch),
        }
        _, heights = peak_trajectory(model, batch, [0.0, float(case_cfg.t_max)], x_lo, x_hi)
        out["peak_height_0"], out["peak_height_T"] = float(heights[0]), float(heights[1])
        return out

    return callback
