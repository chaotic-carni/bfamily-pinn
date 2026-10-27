import time

import hydra
import torch
from hydra.core.hydra_config import HydraConfig
from omegaconf import OmegaConf

from bpinn.data import CASES, EVALUATORS, TRACKERS
from bpinn.models import build_model
from bpinn.tracking import tracker
from bpinn.tracking.meta import environment_info, git_info, now_iso, save_meta
from bpinn.tracking.run_dir import (load_checkpoint, save_checkpoint, save_config, save_metrics,
                                    save_arrays)
from bpinn.training.trainer import train, compute_loss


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
    run_dir = HydraConfig.get().runtime.output_dir
    print(f"run dir: {run_dir}")
    save_config(cfg, run_dir)

    torch.manual_seed(cfg.seed)
    torch.set_default_dtype(getattr(torch, cfg.get("dtype", "float32")))
    device = resolve_device(cfg.device)
    print(f"device: {device}")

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
    }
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
            meta["init_eval"] = callback(model)   # before the first optimizer step
        train(model, batch, terms, stages, cfg, cfg.log_every, history=history,
              callback=callback, eval_every=eval_every)
        save_checkpoint(model, run_dir)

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
        save_metrics(history, run_dir)
        meta["end_time"] = now_iso()
        meta["wall_s"] = time.perf_counter() - t_start
        save_meta(meta, run_dir)
        if use_mlflow:
            tracker.finish_run(history, meta.get("final"), run_dir, meta["status"])


if __name__ == "__main__":
    main()
