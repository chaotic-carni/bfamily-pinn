"""Training utilities: loss combination and the training loop.

Precision (config key `precision`): "float64" (default) trains every stage in the dtype the model
and batch already have. "mixed" runs the Adam stages with the model, the batch and the default
dtype in float32 and every other stage (L-BFGS) in float64; the model is float64 again when
training ends, and the callback always sees a float64 copy. Keys in FLOAT64_KEYS stay float64 in
the float32 batch (accumulations, e.g. the P_x weights of ch_nonlocal).

Mid-run state (config key `ckpt_every` > 0): every ckpt_every optimiser steps `train` writes
resume.pt (save_resume) with the weights, optimiser state, stage index, step within the stage,
global step, history, RNG states and elapsed time; `train(..., resume=state)` continues from it
and gives the same weights and history as an uninterrupted run.

Two-pass terms (registry TWO_PASS, e.g. ch_nonlocal with case nl_chunk > 0): the closure lets such a
term accumulate its own exact gradient (loss_and_backward) and runs the ordinary backward() for
the other terms; the total loss value is the same weighted sum.
"""

import contextlib
import copy
import os
import random
import time

import numpy as np
import torch

from bpinn.losses import LOSSES
from bpinn.losses.registry import TWO_PASS
from bpinn.optim import OPTIMIZERS

PRECISIONS = ("float64", "mixed")
FLOAT64_KEYS = ("nl_w",)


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


def two_pass_terms(terms, batch):
    """Names of the terms that compute their own gradient on this batch."""
    names = set(TWO_PASS.names())
    return {t["name"] for t in terms if t["name"] in names and TWO_PASS.get(t["name"]).active(batch)}


def loss_and_backward(model, batch, terms, cfg):
    """Weighted total and parts like compute_loss, with the gradient of the total accumulated into
    .grad: two-pass terms by their own function, the rest by one backward()."""
    split = two_pass_terms(terms, batch)
    if not split:
        total, parts = compute_loss(model, batch, terms, cfg)
        total.backward()
        return total, parts
    if len(terms) == 0:
        raise ValueError("At least 1 loss term required")
    total = 0
    parts = {}
    for term in terms:
        name, weight = term["name"], term["weight"]
        if weight < 0:
            raise ValueError(f"{name} loss cannot have negative weight, current weight is {weight}")
        if name in split:
            loss = TWO_PASS.get(name)(model, batch, cfg, weight)
        else:
            loss = LOSSES.get(name)(model, batch, cfg)
        total += weight * loss
        parts[name] = loss.item()
    if torch.is_tensor(total) and total.requires_grad:
        total.backward()
    return total.detach(), parts


def stage_dtype(precision, stage):
    """The dtype a stage trains in under `precision`; None: keep the model's dtype."""
    if precision not in PRECISIONS:
        raise ValueError(f"precision {precision!r} not in {PRECISIONS}")
    if precision == "mixed":
        return torch.float32 if stage["name"] == "adam" else torch.float64
    return None


def cast_batch(batch, dtype):
    """A copy of the batch with floating tensors in dtype, except the FLOAT64_KEYS."""
    return {k: (v.to(dtype) if torch.is_tensor(v) and v.is_floating_point() and k not in FLOAT64_KEYS
                else v) for k, v in batch.items()}


@contextlib.contextmanager
def default_dtype(dtype):
    old = torch.get_default_dtype()
    if dtype is not None:
        torch.set_default_dtype(dtype)
    try:
        yield
    finally:
        torch.set_default_dtype(old)


def rng_states():
    return {"torch": torch.get_rng_state(),
            "cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None,
            "numpy": np.random.get_state(), "python": random.getstate()}


def set_rng_states(states):
    torch.set_rng_state(states["torch"])
    if states.get("cuda") is not None and torch.cuda.is_available():
        torch.cuda.set_rng_state_all(states["cuda"])
    np.random.set_state(states["numpy"])
    random.setstate(states["python"])


def save_resume(state, path):
    """Write the mid-run state to path atomically (temp file, then rename)."""
    tmp = f"{path}.tmp"
    torch.save(state, tmp)
    os.replace(tmp, path)


def load_resume(path, device="cpu"):
    return torch.load(path, map_location=device, weights_only=False)


def train(model, batch, terms, stages, cfg, log_every, history=None, callback=None, eval_every=0,
          precision="float64", ckpt_every=0, ckpt_path=None, ckpt_extra=None, resume=None):
    """Trains the model according to the given stages and returns a global history.

    Optional callback(model) -> dict: if eval_every > 0, called every eval_every global steps
    and its values are added as extra columns to that step's history row.
    precision, ckpt_every, ckpt_path, ckpt_extra (a dict stored in resume.pt) and resume (a state
    from load_resume): see the module docstring."""
    if history is None:
        history = []
    global_step, first_stage, elapsed = 0, 0, 0.0
    if resume is not None:
        history[:] = resume["history"]
        global_step, first_stage, elapsed = resume["global_step"], resume["stage"], resume["elapsed"]
    start = time.perf_counter() - elapsed
    end_dtype = next(model.parameters()).dtype if precision == "float64" else torch.float64

    def eval_model():
        if next(model.parameters()).dtype == end_dtype:
            return model
        with default_dtype(end_dtype):
            return copy.deepcopy(model).to(end_dtype)

    for stage_index, stage in enumerate(stages):
        if stage_index < first_stage:
            continue
        stage_name = stage["name"]
        dtype = stage_dtype(precision, stage)
        with default_dtype(dtype):
            if dtype is not None:
                model.to(dtype)
                stage_batch = cast_batch(batch, dtype)
            else:
                stage_batch = batch
            optim = OPTIMIZERS.get(stage_name)(model.parameters(), stage)
            first_step = 0
            if resume is not None and stage_index == first_stage:
                model.load_state_dict(resume["model"])
                optim.load_state_dict(resume["optim"])
                set_rng_states(resume["rng"])
                first_step = resume["step_in_stage"]
            last = {}

            def closure():
                optim.zero_grad()
                total, parts = loss_and_backward(model, stage_batch, terms, cfg)
                last["total"] = total.item()
                last["parts"] = parts
                return total

            for step_in_stage in range(first_step, stage["iters"]):
                optim.step(closure)
                log_now = global_step % log_every == 0
                eval_now = callback is not None and eval_every > 0 and global_step % eval_every == 0
                if log_now or eval_now:
                    row = {
                        "step": global_step,
                        "stage": stage_name,
                        "time_s": time.perf_counter() - start,
                        "total": last["total"],
                        **last["parts"],
                    }
                    if eval_now:
                        with default_dtype(end_dtype if dtype is not None else None):
                            row.update(callback(eval_model()))
                    history.append(row)
                    print(row)
                global_step += 1
                if ckpt_every > 0 and global_step % ckpt_every == 0:
                    save_resume({"model": model.state_dict(), "optim": optim.state_dict(),
                                 "stage": stage_index, "step_in_stage": step_in_stage + 1,
                                 "global_step": global_step, "history": copy.deepcopy(history),
                                 "rng": rng_states(), "elapsed": time.perf_counter() - start,
                                 **(ckpt_extra or {})}, ckpt_path)
    if precision != "float64":
        model.to(end_dtype)
    return history
