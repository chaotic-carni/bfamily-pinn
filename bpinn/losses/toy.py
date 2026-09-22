"""loss term for toy ODE y' = cos(t), y(0)=0"""

import torch

from bpinn.autodiff import derivative
from bpinn.losses.registry import LOSSES


@LOSSES.register("toy_ode")
def toy_ode(model, batch, cfg):
    """toy ode loss"""
    t = batch["t_col"]
    y = model(t)
    dy_dt = derivative(y, t)
    residual = dy_dt - torch.cos(t)
    return pow(residual, 2).mean()


@LOSSES.register("toy_ic")
def toy_ic(model, batch, cfg):
    """toy ic loss"""
    t0 = batch["t0"]
    y0 = batch["y0"]
    return pow((model(t0) - y0), 2).mean()
