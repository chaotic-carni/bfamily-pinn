"""End-to-end: one short real run through the CLI, then archive / unarchive it."""

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def run_cli(tmp_path, *overrides):
    run_dir = tmp_path / "runs" / "sandbox" / "test_run"
    cmd = [
        sys.executable,
        "-m",
        "bpinn.run",
        "note=pytest",
        "device=cpu",
        "tracking.mlflow=false",
        "optim.stages.0.iters=20",
        "log_every=10",
        f"hydra.run.dir={run_dir}",
        *overrides,
    ]
    result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    return run_dir, result


def test_run_writes_all_files(tmp_path):
    run_dir, result = run_cli(tmp_path)
    assert result.returncode == 0, result.stderr
    for name in [
        "config.yaml",
        "meta.json",
        "metrics.csv",
        "checkpoint.pt",
        "arrays.npz",
    ]:
        assert (run_dir / name).exists(), name
    meta = json.loads((run_dir / "meta.json").read_text())
    assert meta["status"] == "finished"
    assert {"rel_l2", "max_abs_err", "loss_total"} <= meta["final"].keys()


def test_failed_run_is_recorded(tmp_path):
    run_dir, result = run_cli(tmp_path, "optim.stages.0.name=nope")
    assert result.returncode != 0
    meta = json.loads((run_dir / "meta.json").read_text())
    assert meta["status"] == "failed" and "nope" in meta["error"]


def test_missing_note_refuses_to_run(tmp_path):
    cmd = [
        sys.executable,
        "-m",
        "bpinn.run",
        "device=cpu",
        "tracking.mlflow=false",
        f"hydra.run.dir={tmp_path / 'r'}",
    ]
    result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    assert result.returncode != 0


def test_archive_and_undo(tmp_path):
    from bpinn.archive import archive, unarchive

    run_dir, result = run_cli(tmp_path)
    assert result.returncode == 0, result.stderr
    archive(run_dir, "pytest reason")
    archived = run_dir.parent / "_archive" / run_dir.name
    assert archived.exists() and not run_dir.exists()
    meta = json.loads((archived / "meta.json").read_text())
    assert meta["archived"] is True and meta["archive_reason"] == "pytest reason"
    assert meta["status"] == "finished"  # original status is kept
    unarchive(archived)
    assert run_dir.exists()
    assert json.loads((run_dir / "meta.json").read_text())["archived"] is False
