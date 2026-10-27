"""Read finished run folders (no training, no MLflow): used by the explorer notebook."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from omegaconf import OmegaConf

import bpinn

RUNS_ROOT = Path(bpinn.__file__).resolve().parent.parent / "runs"
ARCHIVE = "_archive"


def families(root=RUNS_ROOT):
    """Names of the family folders under runs/."""
    if not Path(root).exists():
        return []
    return sorted(p.name for p in Path(root).iterdir() if p.is_dir())


def run_folders(family, include_archived=False, root=RUNS_ROOT):
    """Run folders of one family (a run folder = a folder containing config.yaml)."""
    base = Path(root) / family
    folders = [p for p in base.iterdir() if (p / "config.yaml").exists()]
    if include_archived and (base / ARCHIVE).exists():
        folders += [
            p for p in (base / ARCHIVE).iterdir() if (p / "config.yaml").exists()
        ]
    return sorted(folders, key=lambda p: p.name)


def load_meta(run):
    """meta.json of a run as a dict; {} if the run has none."""
    path = Path(run) / "meta.json"
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)


def load_config(run):
    """config.yaml of a run."""
    return OmegaConf.load(Path(run) / "config.yaml")


def load_metrics(run):
    """metrics.csv of a run as a DataFrame; empty if the run logged nothing."""
    path = Path(run) / "metrics.csv"
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame()
    return pd.read_csv(path)


def load_arrays(run):
    """arrays.npz of a run as a dict of numpy arrays; {} if the run has none."""
    path = Path(run) / "arrays.npz"
    if not path.exists():
        return {}
    with np.load(path) as data:
        return {k: data[k] for k in data.files}


def _text(value):
    """The value if it is real text, else None (pandas uses NaN for empty cells)."""
    if isinstance(value, str) and value.strip():
        return value
    return None


def label_for(row):
    """Short human label for a run: its name, else its note, else the folder name."""
    label = _text(row.get("name")) or _text(row.get("note")) or row["run"]
    return f"{label} ({row['run'][:19]})"


def summary_table(family, include_archived=False, root=RUNS_ROOT):
    """One row per run: identity, key settings, outcome and final metrics."""
    rows = []
    for run in run_folders(family, include_archived, root):
        meta = load_meta(run)
        cfg = load_config(run)
        row = {
            "run": run.name,
            "note": meta.get("note", cfg.get("note")),
            "name": meta.get("run_name") or cfg.get("run_name"),
            "status": meta.get("status", "unknown"),
            "archived": run.parent.name == ARCHIVE,
            "model": cfg.model.name,
            "case": cfg.case.get("id", cfg.case.name),
            "seed": cfg.seed,
            "optim": "+".join(s.name for s in cfg.optim.stages),
            "device": meta.get("device"),
            "wall_s": meta.get("wall_s"),
            "git_dirty": meta.get("git_dirty"),
            **meta.get("final", {}),
            "path": str(run),
        }
        rows.append(row)
    return pd.DataFrame(rows)


def finished_runs(family, root=RUNS_ROOT):
    """{run_name: newest finished, non-archived run folder} of a family ({} if it has no folder)."""
    if not (Path(root) / family).exists():
        return {}
    found = {}
    for run in run_folders(family, root=root):   # sorted by folder name = start time: newest wins
        meta = load_meta(run)
        if meta.get("status") == "finished" and meta.get("run_name"):
            found[meta["run_name"]] = run
    return found


def latest_finished(family, run_name, root=RUNS_ROOT):
    """Newest finished, non-archived run folder of a family with this run_name, or None."""
    return finished_runs(family, root).get(run_name)


def load_network(run, device):
    """The trained network of a run folder (its model config and checkpoint.pt), on device."""
    import torch

    from bpinn.models import build_model

    model = build_model(load_config(run).model).to(device)
    model.load_state_dict(torch.load(Path(run) / "checkpoint.pt", map_location=device))
    return model
