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

Stage options read here (all off by default): stall_window w > 0 with stall_rtol r stops a stage
after an outer step if $(L_{j-w}-L_j)/L_{j-w}<r$, where $L_j$ is the exact loss at the parameters
after j outer steps of the stage, i.e. the value optim.step returns for outer step j+1 (no extra
evaluation; after outer step k the test uses $L_{k-1}$, so the first possible stop is after step
w+1); stats stopped_early_at = k, the number of outer steps done. eval_dtype float32 keeps
the optimiser state and parameters in the stage's dtype and evaluates the loss and gradient in a
float32 twin of the model (accumulations in float64 as always), the gradient cast back. stall_fallback
float64 (with eval_dtype float32; default null) turns the first stall of the stage into a switch: the
closure evaluates in the stage's own dtype from then on, the stall window starts again, and the
stage continues with the same L-BFGS state and outer-step budget; a second stall stops it as usual.
stats switched_to_float64_at = the number of outer steps done at the switch (None if none). stats (a dict
passed to train) receives lbfgs_function_evals (closure calls of L-BFGS stages), lbfgs_wall_s (their
wall time, tracker calls included), stopped_early_at, switched_to_float64_at and eval_dtype where they
apply.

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
          precision="float64", ckpt_every=0, ckpt_path=None, ckpt_extra=None, resume=None, stats=None):
    """Trains the model according to the given stages and returns a global history.

    Optional callback(model) -> dict: if eval_every > 0, called every eval_every global steps
    and its values are added as extra columns to that step's history row.
    precision, ckpt_every, ckpt_path, ckpt_extra (a dict stored in resume.pt), resume (a state
    from load_resume) and stats: see the module docstring."""
    if history is None:
        history = []
    if stats is None:
        stats = {}
    if resume is not None:
        stats.update(resume.get("stats", {}))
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
            losses = []
            if resume is not None and stage_index == first_stage:
                model.load_state_dict(resume["model"])
                optim.load_state_dict(resume["optim"])
                set_rng_states(resume["rng"])
                first_step = resume["step_in_stage"]
                losses = list(resume.get("stage_losses", []))
            last = {}
            is_lbfgs = stage_name == "lbfgs"
            stall_window = int(stage.get("stall_window", 0) or 0)
            stall_rtol = float(stage.get("stall_rtol", 1e-4))
            eval_dtype = stage.get("eval_dtype")
            if eval_dtype not in (None, "float32"):
                raise ValueError(f"eval_dtype must be null or float32, not {eval_dtype!r}")
            stall_fallback = stage.get("stall_fallback")
            if stall_fallback not in (None, "float64"):
                raise ValueError(f"stall_fallback must be null or float64, not {stall_fallback!r}")
            if stall_fallback is not None and eval_dtype != "float32":
                raise ValueError("stall_fallback: float64 needs eval_dtype: float32")
            switched = bool(resume is not None and stage_index == first_stage and resume.get("stage_switched"))
            twin = None
            if eval_dtype == "float32" and not switched:
                with default_dtype(torch.float32):
                    twin = copy.deepcopy(model).to(torch.float32)
                twin_batch = cast_batch(stage_batch, torch.float32)
                stats["eval_dtype"] = "float32"
            if is_lbfgs:
                stats.setdefault("lbfgs_function_evals", 0)
                stats.setdefault("lbfgs_wall_s", 0.0)
            if stall_window > 0:
                stats.setdefault("stopped_early_at", None)
            if stall_fallback is not None:
                stats.setdefault("switched_to_float64_at", None)
            wall_base, stage_t0 = stats.get("lbfgs_wall_s", 0.0), time.perf_counter()

            def stage_wall():
                return wall_base + time.perf_counter() - stage_t0

            def closure():
                optim.zero_grad()
                if twin is None:
                    total, parts = loss_and_backward(model, stage_batch, terms, cfg)
                else:
                    with torch.no_grad():
                        for p32, p in zip(twin.parameters(), model.parameters()):
                            p32.copy_(p)
                    twin.zero_grad(set_to_none=True)
                    with default_dtype(torch.float32):
                        total, parts = loss_and_backward(twin, twin_batch, terms, cfg)
                    for p, p32 in zip(model.parameters(), twin.parameters()):
                        p.grad = p32.grad.to(p.dtype) if p32.grad is not None else torch.zeros_like(p)
                if is_lbfgs:
                    stats["lbfgs_function_evals"] += 1
                last["total"] = total.item()
                last["parts"] = parts
                return total

            for step_in_stage in range(first_step, stage["iters"]):
                step_loss = optim.step(closure)
                stop = False
                if stall_window > 0:
                    losses.append(float(step_loss))
                    if len(losses) > stall_window:
                        before = losses[-1 - stall_window]
                        if (before - losses[-1]) / before < stall_rtol:
                            if stall_fallback is not None and not switched:
                                switched, twin, losses = True, None, []
                                stats["switched_to_float64_at"] = step_in_stage + 1
                            else:
                                stats["stopped_early_at"] = step_in_stage + 1
                                stop = True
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
                if is_lbfgs:
                    stats["lbfgs_wall_s"] = stage_wall()
                if ckpt_every > 0 and global_step % ckpt_every == 0:
                    save_resume({"model": model.state_dict(), "optim": optim.state_dict(),
                                 "stage": stage_index, "step_in_stage": stage["iters"] if stop else step_in_stage + 1,
                                 "global_step": global_step, "history": copy.deepcopy(history),
                                 "rng": rng_states(), "elapsed": time.perf_counter() - start,
                                 "stats": dict(stats), "stage_losses": list(losses), "stage_switched": switched,
                                 **(ckpt_extra or {})}, ckpt_path)
                if stop:
                    break
            if is_lbfgs:
                stats["lbfgs_wall_s"] = stage_wall()
    if precision != "float64":
        model.to(end_dtype)
    return history
