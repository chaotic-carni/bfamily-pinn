import json
import platform
import socket
import subprocess
from datetime import datetime
from pathlib import Path

import torch


def now_iso():
    """Current local time as an ISO string, e.g. '2026-09-22T18:04:33'."""
    return datetime.now().isoformat(timespec="seconds")


# experiment outputs written while runs are going; they do not count as uncommitted code
DIRTY_EXCLUDE = ":(top,exclude,glob)experiments/*/results/**"


def git_info():
    """returns a dict with git_commit and git_dirty (any change outside experiments/*/results/)"""
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True
    )
    if result.returncode != 0:
        return {"git_commit": None, "git_dirty": None}
    status = subprocess.run(
        ["git", "status", "--porcelain", "--", ":/", DIRTY_EXCLUDE], capture_output=True, text=True
    )
    return {
        "git_commit": result.stdout.strip(),
        "git_dirty": status.stdout.strip() != "",
    }


def environment_info(device):
    """returns a dict with python, torch, cuda, device, gpu, hostname"""
    return {
        "python": platform.python_version(),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "device": str(device),
        "gpu": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "hostname": socket.gethostname(),
    }


def save_meta(meta, run_dir):
    """Write the meta data into meta.json in run_dir"""
    path = Path(run_dir) / "meta.json"
    with open(path, "w") as f:
        json.dump(meta, f, indent=2)
