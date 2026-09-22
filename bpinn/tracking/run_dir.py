"""Writers for the files inside a run folder."""

from pathlib import Path

import pandas as pd
import numpy as np
import torch
from omegaconf import OmegaConf


def save_config(cfg, run_dir):
    """Saves the configuration to run_dir"""
    path = Path(run_dir) / "config.yaml"
    OmegaConf.save(cfg, path)


def save_metrics(history, run_dir):
    """Saves all the run history in a metrics.csv file in run_dir"""
    path = Path(run_dir) / "metrics.csv"
    df = pd.DataFrame(history)
    df.to_csv(path, index=False)


def save_checkpoint(model, run_dir):
    """Save the model's weights (state_dict) to checkpoint.pt in run_dir"""
    path = Path(run_dir) / "checkpoint.pt"
    torch.save(model.state_dict(), path)

def save_arrays(arrays, run_dir):
    """Save a dict of numpy arrays to arrays.npz in run_dir"""
    path = Path(run_dir) / "arrays.npz"
    np.savez(path, **arrays)
