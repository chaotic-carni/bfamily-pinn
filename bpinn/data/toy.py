"""Batch builder for the toy ODE y'= cos(t), y(0)=0."""

import torch

from bpinn.data.registry import CASES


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
