"""Batch builder for the toy ODE y'= cos(t), y(0)=0."""

import torch

from bpinn.data.registry import CASES, EVALUATORS


@CASES.register("toy_sin")
def toy_sin(case_cfg, device):
    """Collocation times on [t_min, t_max] and the IC at t_min."""
    t_col = torch.linspace(
        case_cfg.t_min, case_cfg.t_max, case_cfg.n_col, device=device
    )
    t_col = t_col.reshape(-1, 1).requires_grad_(True)
    t0 = torch.full((1, 1), case_cfg.t_min, device=device)
    y0 = torch.zeros((1, 1), device=device)
    return {"t_col": t_col, "t0": t0, "y0": y0}


@EVALUATORS.register("toy_sin")
def toy_sin_eval(model, case_cfg, device):
    """Compare the model with the exact solution y = sin t on a dense grid.

    Returns (arrays, metrics): arrays are numpy arrays for arrays.npz,
    metrics are plain floats for meta.json.
    """
    t = torch.linspace(case_cfg.t_min, case_cfg.t_max, case_cfg.n_eval, device=device).reshape(-1, 1)
    with torch.no_grad():
        pred = model(t)
    exact = torch.sin(t)
    err = pred - exact
    metrics = {
        "max_abs_err": err.abs().max().item(),
        "rel_l2": (torch.linalg.norm(err) / torch.linalg.norm(exact)).item(),
    }
    arrays = {
        "t": t.cpu().numpy(),
        "pred": pred.cpu().numpy(),
        "exact": exact.cpu().numpy(),
    }
    return arrays, metrics
