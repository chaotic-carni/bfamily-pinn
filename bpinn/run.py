import hydra
import torch
from omegaconf import OmegaConf
from bpinn.models import MODELS
from bpinn.data import CASES
from bpinn.training.trainer import train
from hydra.core.hydra_config import HydraConfig
from bpinn.tracking.run_dir import save_config,save_metrics

def resolve_device(name):
    """Turn the config's device setting ('auto','cpu','cuda') into a torch.device"""
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else "cpu"
    return torch.device(name)

@hydra.main(version_base=None, config_path="../configs", config_name="config")
def main(cfg):
    print(OmegaConf.to_yaml(cfg))
    run_dir = HydraConfig.get().runtime.output_dir
    print(f"run dir: {run_dir}")
    save_config(cfg, run_dir)
    torch.manual_seed(cfg.seed)
    device = resolve_device(cfg.device)
    print(device)
    model_kwargs = OmegaConf.to_container(cfg.model)
    model_name = model_kwargs.pop("name")
    model = MODELS.get(model_name)(**model_kwargs)
    model = model.to(device)
    batch = CASES.get(cfg.case.name)(cfg.case, device)
    terms = OmegaConf.to_container(cfg.loss.terms)
    stages = OmegaConf.to_container(cfg.optim.stages)
    history = train(model, batch, terms, stages, cfg, cfg.log_every)
    save_metrics(history, run_dir)

if __name__ == "__main__":
    main()
