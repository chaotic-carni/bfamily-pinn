"""Builder functions that turn a stage config into a torch optimizer"""

import torch

from bpinn.optim.registry import OPTIMIZERS


@OPTIMIZERS.register("adam")
def adam(params, stage):
    """Build torch Adam from a stage dict; reads stage['lr']2580"""
    return torch.optim.Adam(params, lr=stage["lr"])

@OPTIMIZERS.register("lbfgs")
def lbfgs(params,stage):
    """Build torch L-BFGS from a stage dict
    Optional keys, defaults in brackets: lr [1.0], max_iter [20],
    history_size [50], tolerance_grad [1e-7], tolerance_change [1e-9],
    line_search_fn [strong_wolfe; null: no line search, fixed step lr].
    Keys read by the trainer, not here: stall_window, stall_rtol, eval_dtype,
    stall_fallback.
    One trainer step = one optimizer.step() = up to max_iter L-BFGS
    iterations, so iters: 100 with max_iter: 20 is up to 2000 iterations.
    Do not set max_iter to 1: the line search then gets only one function
    evaluation and L-BFGS barely moves.
    """
    return torch.optim.LBFGS(
        params,
        lr=stage.get("lr",1.0),
        max_iter =stage.get("max_iter",20),
        history_size = stage.get("history_size",50),
        tolerance_grad = stage.get("tolerance_grad", 1e-7),
        tolerance_change=stage.get("tolerance_change", 1e-9),
        line_search_fn=stage.get("line_search_fn", "strong_wolfe")
    )
