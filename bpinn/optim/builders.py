"""Builder functions that turn a stage config into a torch optimizer"""

import torch

from bpinn.optim.registry import OPTIMIZERS


@OPTIMIZERS.register("adam")
def adam(params, stage):
    """Build torch Adam from a stage dict; reads stage['lr'].w"""
    return torch.optim.Adam(params, lr=stage["lr"])
