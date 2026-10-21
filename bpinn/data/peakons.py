"""Case builder and evaluator for peakon problems solved by the ODE-PINN (Milestone 10).

Case config (configs/case/peakon*.yaml):
    name: peakon          # registry key (same for every peakon case)
    id: peakon2_overtake  # human name, used in the run-folder name
    n_peakons: 2
    q0: [0.0, 4.0]        # initial positions
    p0: [2.0, 0.5]        # initial momenta (> 0: no collisions, paper's regime)
    b: 2.0                # b-family parameter
    period: null          # null = real line, a number = circle of that length
    t_max: 8.0
    n_col: 256            # collocation times for the residual
    n_eval: 201           # evaluation times
    n_x: 400              # grid points for the reconstructed wave u(x, t)
"""

import numpy as np
import torch

from bpinn.data.registry import CASES, EVALUATORS
from bpinn.physics.norms import h1_distance, h1_norm_sq
from bpinn.physics.peakons import hamiltonian, total_momentum, u_from_peakons
from bpinn.physics.periodic import periodic_hamiltonian, periodic_u_from_peakons
from bpinn.reference.rk_solver import solve_peakons


def _initial(case_cfg, device, dtype):
    q0 = torch.tensor(list(case_cfg.q0), device=device, dtype=dtype)
    p0 = torch.tensor(list(case_cfg.p0), device=device, dtype=dtype)
    n = case_cfg.n_peakons
    if q0.shape != (n,) or p0.shape != (n,):
        raise ValueError(f"case says n_peakons={n} but q0 has {q0.numel()} and p0 has {p0.numel()} entries")
    return q0, p0


@CASES.register("peakon")
def peakon_case(case_cfg, device):
    """Collocation times on [0, t_max] plus the initial peakons."""
    dtype = torch.get_default_dtype()
    q0, p0 = _initial(case_cfg, device, dtype)
    t_col = torch.linspace(0.0, case_cfg.t_max, case_cfg.n_col, device=device, dtype=dtype)
    return {
        "t_col": t_col.reshape(-1, 1).requires_grad_(True),
        "q0": q0,
        "p0": p0,
        "t_max": float(case_cfg.t_max),
        "b": float(case_cfg.b),
        "period": None if case_cfg.period is None else float(case_cfg.period),
    }


def _relative(err, ref):
    return (torch.linalg.norm(err) / torch.linalg.norm(ref)).item()


@EVALUATORS.register("peakon")
def peakon_eval(model, case_cfg, device):
    """Compare the ODE-PINN with the classical reference solver (float64, DOP853).

    Metrics (all plain floats, stored in meta.json["final"]):
        rel_l2_q, rel_l2_p      relative L2 error of the trajectories over all times
        max_abs_q, max_abs_p    worst pointwise error
        h1_rel_final            ||u_pinn - u_ref||_H1 / ||u_ref||_H1 at t_max (paper's norm)
        h1_rel_max              the same, worst over all evaluation times
        drift_momentum_pinn     max |sum p(t) - sum p(0)| / |sum p(0)| of the PINN
        drift_H_pinn            same for H (only meaningful at b = 2)
    """
    dtype = next(model.parameters()).dtype
    q0, p0 = _initial(case_cfg, device, dtype)
    period = None if case_cfg.period is None else float(case_cfg.period)
    t_eval = np.linspace(0.0, case_cfg.t_max, case_cfg.n_eval)

    ref = solve_peakons(q0.cpu().numpy(), p0.cpu().numpy(), t_eval, b=float(case_cfg.b), period=period)
    if not ref.success:
        raise RuntimeError(f"reference solver failed: {ref.message}")

    t = torch.tensor(t_eval, device=device, dtype=dtype).reshape(-1, 1)
    with torch.no_grad():
        q, p = model.state(t, q0, p0, float(case_cfg.t_max))
    q, p = q.double().cpu(), p.double().cpu()
    q_ref, p_ref = torch.from_numpy(ref.q), torch.from_numpy(ref.p)

    h1_err = h1_distance(q, p, q_ref, p_ref, period)             # (T,)
    h1_ref = torch.sqrt(h1_norm_sq(q_ref, p_ref, period))         # (T,)
    h1_rel = h1_err / h1_ref

    P = total_momentum(p)
    H = hamiltonian(q, p) if period is None else periodic_hamiltonian(q, p, period)
    metrics = {
        "rel_l2_q": _relative(q - q_ref, q_ref),
        "rel_l2_p": _relative(p - p_ref, p_ref),
        "max_abs_q": (q - q_ref).abs().max().item(),
        "max_abs_p": (p - p_ref).abs().max().item(),
        "h1_rel_final": h1_rel[-1].item(),
        "h1_rel_max": h1_rel.max().item(),
        "drift_momentum_pinn": ((P - P[0]).abs().max() / P[0].abs()).item(),
        "drift_H_pinn": ((H - H[0]).abs().max() / H[0].abs()).item(),
    }

    # the reconstructed wave on a grid covering every peak's path, for plots
    pad = 4.0
    if period is None:
        x = torch.linspace(min(q_ref.min(), q.min()).item() - pad,
                           max(q_ref.max(), q.max()).item() + pad, case_cfg.n_x, dtype=torch.float64)
        u, u_ref = u_from_peakons(x, q, p), u_from_peakons(x, q_ref, p_ref)
    else:
        x = torch.linspace(0.0, period, case_cfg.n_x, dtype=torch.float64)
        u, u_ref = periodic_u_from_peakons(x, q, p, period), periodic_u_from_peakons(x, q_ref, p_ref, period)

    arrays = {
        "t": t_eval, "q": q.numpy(), "p": p.numpy(), "q_ref": ref.q, "p_ref": ref.p,
        "h1_rel": h1_rel.numpy(), "x": x.numpy(), "u": u.numpy(), "u_ref": u_ref.numpy(),
    }
    return arrays, metrics
