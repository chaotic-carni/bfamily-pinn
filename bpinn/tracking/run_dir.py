"""Writers for the files inside a run folder."""

import hashlib
import json
from pathlib import Path

import pandas as pd
import numpy as np
import torch
from omegaconf import OmegaConf


def save_config(cfg, run_dir):
    """Saves the configuration to run_dir"""
    path = Path(run_dir) / "config.yaml"
    OmegaConf.save(cfg, path)


def config_hash(cfg):
    """sha256 of the resolved config (the run's identity for resuming)."""
    container = OmegaConf.to_container(cfg, resolve=True)
    return hashlib.sha256(json.dumps(container, sort_keys=True, default=str).encode()).hexdigest()


def save_metrics(history, run_dir):
    """Saves all the run history in a metrics.csv file in run_dir"""
    path = Path(run_dir) / "metrics.csv"
    df = pd.DataFrame(history)
    df.to_csv(path, index=False)


def save_checkpoint(model, run_dir):
    """Save the model's weights (state_dict) to checkpoint.pt in run_dir"""
    path = Path(run_dir) / "checkpoint.pt"
    torch.save(model.state_dict(), path)

def load_checkpoint(model, run_dir, model_cfg, device):
    """Load checkpoint.pt of the run in run_dir into model (warm start, config key init_from).
    Raises ValueError if that run's model config differs from model_cfg."""
    run_dir = Path(run_dir)
    other = OmegaConf.to_container(OmegaConf.load(run_dir / "config.yaml").model, resolve=True)
    mine = OmegaConf.to_container(model_cfg, resolve=True) if not isinstance(model_cfg, dict) else model_cfg
    if other != mine:
        raise ValueError(f"init_from model config {other} does not match current model config {mine}")
    state = torch.load(run_dir / "checkpoint.pt", map_location=device)
    model.load_state_dict(state)
    return model


def save_arrays(arrays, run_dir):
    """Save a dict of numpy arrays to arrays.npz in run_dir"""
    path = Path(run_dir) / "arrays.npz"
    np.savez(path, **arrays)
