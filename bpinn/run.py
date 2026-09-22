import time

import hydra
import torch
from hydra.core.hydra_config import HydraConfig
from omegaconf import OmegaConf

from bpinn.data import CASES
from bpinn.models import build_model
from bpinn.tracking.run_dir import save_config, save_metrics, save_checkpoint
from bpinn.training.trainer import train
from bpinn.tracking.meta import environment_info, git_info, now_iso, save_meta


def resolve_device(name):
    """Turn the config's device setting ('auto','cpu','cuda') into a torch.device"""
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else "cpu"
    return torch.device(name)


@hydra.main(version_base=None, config_path="../configs", config_name="config")
def main(cfg):
    t_start = time.perf_counter()
    print(OmegaConf.to_yaml(cfg))
    run_dir = HydraConfig.get().runtime.output_dir
    print(f"run dir: {run_dir}")
    save_config(cfg, run_dir)
    torch.manual_seed(cfg.seed)
    device = resolve_device(cfg.device)
    meta = {
        "note":cfg.note,
        "family" : cfg.family.name,
        "run_dir" : run_dir,
        "seed": cfg.seed,
        "status": "running",
        "start_time":now_iso(),
        **git_info(),
        **environment_info(device)
    }
    save_meta(meta, run_dir)
    print(device)
    model = build_model(cfg.model)
    model = model.to(device)
    batch = CASES.get(cfg.case.name)(cfg.case, device)
    terms = OmegaConf.to_container(cfg.loss.terms)
    stages = OmegaConf.to_container(cfg.optim.stages)
    history = train(model, batch, terms, stages, cfg, cfg.log_every)
    save_metrics(history, run_dir)
    save_checkpoint(model, run_dir)
    meta["status"] = "finished"
    meta["end_time"] = now_iso()
    meta["wall_s"] = time.perf_counter() - t_start
    save_meta(meta, run_dir)


if __name__ == "__main__":
    main()
