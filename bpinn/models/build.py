"""Build a model from its config section"""

from omegaconf import OmegaConf

from bpinn.models.registry import MODELS


def build_model(model_cfg):
    """BUild a model from cfg.model : look up 'name' in MODELS ,
    pass the other keys as arguments."""
    model_kwargs = OmegaConf.to_container(model_cfg, resolve=True)
    model_name = model_kwargs.pop("name")
    return MODELS.get(model_name)(**model_kwargs)
