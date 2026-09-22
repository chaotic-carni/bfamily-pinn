"""Training utilities: loss combination and the training loop."""

import time

from bpinn.losses import LOSSES
from bpinn.optim import OPTIMIZERS


def compute_loss(model, batch, terms, cfg):
    """Weighted sum of the listed loss terms. Returns (total, parts),
    where parts holds each term's unweighted value"""
    total = 0
    parts = {}
    if len(terms) == 0:
        raise ValueError("At least 1 loss term required")
    for term in terms:
        loss_name = term["name"]
        weight = term["weight"]
        if weight < 0:
            raise ValueError(
                f"{loss_name} loss cannot have negative weight, current weight is {weight}"
            )
        loss_fn = LOSSES.get(loss_name)
        loss = loss_fn(model, batch, cfg)
        total += weight * loss
        parts[loss_name] = loss.item()
    return total, parts


def train(model, batch, terms, stages, cfg, log_every, history=None):
    """Trains the model according to the given stages and returns a global history"""
    if history is None:
        history = []
    global_step = 0
    start = time.perf_counter()
    for stage in stages:
        stage_name = stage["name"]
        optim = OPTIMIZERS.get(stage_name)(model.parameters(), stage)
        last = {}
        def closure():
            optim.zero_grad()
            total, parts = compute_loss(model, batch, terms, cfg)
            total.backward()
            last["total"] = total.item()
            last["parts"] = parts
            return total
        for _ in range(stage["iters"]):
            optim.step(closure)
            if global_step % log_every == 0:
                row = {
                    "step": global_step,
                    "stage": stage_name,
                    "time_s": time.perf_counter() - start,
                    "total": last["total"],
                    **last["parts"],
                }
                history.append(row)
                print(row)
            global_step += 1
    return history
