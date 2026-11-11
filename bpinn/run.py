"""Train one run: python -m bpinn.run family=... case=... model=... loss=... optim=... note="..."

Memory: PYTORCH_CUDA_ALLOC_CONF defaults to expandable_segments:True; device_mem_fraction caps this
process's share of GPU memory (going over raises CUDA out-of-memory instead of spilling into
system memory); meta.json records gpu_name, gpu_mem_alloc_peak and gpu_mem_reserved_peak (MiB).
TF32 matmuls are off. precision: float64 | mixed (bpinn/training/trainer.py).

Resume: with ckpt_every > 0 the trainer writes resume.pt every ckpt_every steps. A run started in a
folder that holds a resume.pt (hydra.run.dir=<folder>) continues from it if its config hash
matches (else it refuses), keeps the folder's meta.json and appends the step to resumed_at_steps.
Run folders are unique: if the folder Hydra chose already belongs to another run (two runs started in
the same second), the run writes to <folder>_2, <folder>_3, ... (claim_run_dir).
The environment variable BPINN_OOM_RETRY=1 (set by the sweep runner) records oom_retry: true.
"""

import json
import os
import time
from pathlib import Path

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import hydra  # noqa: E402
import torch  # noqa: E402
from hydra.core.hydra_config import HydraConfig
from omegaconf import OmegaConf

from bpinn.data import CASES, EVALUATORS, TRACKERS
from bpinn.models import build_model
from bpinn.tracking import tracker
from bpinn.tracking.meta import environment_info, git_info, now_iso, save_meta
from bpinn.tracking.run_dir import (claim_run_dir, config_hash, load_checkpoint, save_checkpoint, save_config,
                                    save_metrics, save_arrays)
from bpinn.training.trainer import PRECISIONS, train, compute_loss, load_resume


def resolve_device(name):
    """Turn the config's device setting ('auto','cpu','cuda') into a torch.device"""
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else "cpu"
    return torch.device(name)


def final_evaluation(model, batch, terms, cfg, device):
    """Loss terms of the trained model plus the case's error metrics,
    returns (arrays,final): arrays go to arrays.npz and final goes to meta.json"""
    total, parts = compute_loss(model, batch, terms, cfg)
    arrays, metrics = EVALUATORS.get(cfg.case.name)(model, cfg.case, device)
    final = {
        "loss_total" : total.item(),
        **{f"loss_{name}": value for name, value in parts.items()},
        **metrics
    }
    return arrays, final

@hydra.main(version_base=None, config_path="../configs", config_name="config")
def main(cfg):
    t_start = time.perf_counter()
    print(OmegaConf.to_yaml(cfg))
    run_dir = str(claim_run_dir(HydraConfig.get().runtime.output_dir))
    print(f"run dir: {run_dir}")
    save_config(cfg, run_dir)

    torch.manual_seed(cfg.seed)
    torch.set_default_dtype(getattr(torch, cfg.get("dtype", "float32")))
    torch.backends.cuda.matmul.allow_tf32 = False
    device = resolve_device(cfg.device)
    print(f"device: {device}")
    precision = cfg.get("precision", "float64") or "float64"
    if precision not in PRECISIONS:
        raise ValueError(f"precision {precision!r} not in {PRECISIONS}")
    if precision == "mixed" and cfg.get("dtype", "float32") != "float64":
        raise ValueError("precision=mixed needs dtype=float64")
    mem_fraction = cfg.get("device_mem_fraction")
    if mem_fraction is not None and device.type == "cuda":
        torch.cuda.set_per_process_memory_fraction(
            float(mem_fraction), device.index if device.index is not None else torch.cuda.current_device())
    ckpt_every = int(cfg.get("ckpt_every", 0) or 0)
    chash = config_hash(cfg)
    resume_path = Path(run_dir) / "resume.pt"
    resume = None
    if resume_path.exists():
        resume = load_resume(resume_path)
        if resume.get("config_hash") != chash:
            raise ValueError(f"{resume_path} belongs to another config; not resuming")
        print(f"resuming at step {resume['global_step']}")

    meta = {
        "note": cfg.note,
        "run_name": cfg.get("run_name"),
        "family": cfg.family.name,
        "seed": cfg.seed,
        "dtype": cfg.get("dtype", "float32"),
        "status": "running",
        "start_time": now_iso(),
        **git_info(),
        **environment_info(device),
        "gpu_name": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
    }
    if precision != "float64":
        meta["precision"] = precision
    if os.environ.get("BPINN_OOM_RETRY") == "1":
        meta["oom_retry"] = True
    prior_wall = 0.0
    if resume is not None:
        old = json.loads((Path(run_dir) / "meta.json").read_text())
        meta = {**old, "status": "running",
                "resumed_at_steps": old.get("resumed_at_steps", []) + [resume["global_step"]]}
        prior_wall = resume["elapsed"]
    init_from = cfg.get("init_from")
    eval_every = cfg.get("eval_every", 0) or 0
    if init_from:
        meta["init_from"] = str(init_from)
    if eval_every > 0:
        meta["eval_every"] = eval_every
    save_meta(meta, run_dir)

    use_mlflow = cfg.tracking.mlflow
    if use_mlflow:
        cfg_dict = OmegaConf.to_container(cfg, resolve=True)
        tracker.start_run(cfg_dict, run_dir, cfg.tracking.uri)

    history = []
    stats = {}
    try:
        model = build_model(cfg.model).to(device)
        if init_from:
            load_checkpoint(model, init_from, cfg.model, device)
        batch = CASES.get(cfg.case.name)(cfg.case, device)
        terms = OmegaConf.to_container(cfg.loss.terms)
        stages = OmegaConf.to_container(cfg.optim.stages)

        callback = None
        if eval_every > 0:
            callback = TRACKERS.get(cfg.case.name)(cfg.case, device)
            if resume is None:
                meta["init_eval"] = callback(model)   # before the first optimizer step
        train(model, batch, terms, stages, cfg, cfg.log_every, history=history,
              callback=callback, eval_every=eval_every, precision=precision, ckpt_every=ckpt_every,
              ckpt_path=resume_path, ckpt_extra={"config_hash": chash}, resume=resume,
              stats=stats)
        save_checkpoint(model, run_dir)
        if hasattr(model, "final_meta"):
            meta.update(model.final_meta())   # e.g. kink_beta_final of mlp_kink

        arrays, final = final_evaluation(model ,batch, terms, cfg, device)
        if callback is not None:
            meta["end_eval"] = callback(model)    # after the last optimizer step
        save_arrays(arrays, run_dir)
        meta["final"] = final
        meta["status"] = "finished"
        print(f"final: {final}")
    except KeyboardInterrupt:
        meta["status"] = "interrupted"
        raise
    except Exception as err:
        meta["status"] = "failed"
        meta["error"] = f"{type(err).__name__}: {err}"
        raise
    finally:
        meta.update(stats)   # lbfgs_function_evals, lbfgs_wall_s, stopped_early_at, switched_to_float64_at, eval_dtype
        save_metrics(history, run_dir)
        meta["end_time"] = now_iso()
        meta["wall_s"] = prior_wall + time.perf_counter() - t_start
        if device.type == "cuda":
            for key, value in (("gpu_mem_alloc_peak", torch.cuda.max_memory_allocated(device)),
                               ("gpu_mem_reserved_peak", torch.cuda.max_memory_reserved(device))):
                meta[key] = max(value / 2**20, meta.get(key, 0.0))
        save_meta(meta, run_dir)
        if use_mlflow:
            tracker.finish_run(history, meta.get("final"), run_dir, meta["status"])


if __name__ == "__main__":
    main()
