"""Unique run folders: claim_run_dir and two bpinn.run processes given the same folder. CPU."""

import json
import subprocess
import sys
from pathlib import Path

from bpinn.tracking.run_dir import CLAIM, claim_run_dir

REPO = Path(__file__).resolve().parent.parent


def test_claim_gives_a_free_folder_each_time(tmp_path):
    base = tmp_path / "runs/x/2026-11-10_10-00-00_m_c_s0"
    got = [claim_run_dir(base) for _ in range(3)]
    assert got == [base, base.with_name(base.name + "_2"), base.with_name(base.name + "_3")]
    assert all((g / CLAIM).exists() for g in got)


def test_claim_keeps_a_resumable_folder_and_skips_old_runs(tmp_path):
    base = tmp_path / "run"
    base.mkdir()
    (base / "meta.json").write_text("{}")                      # a run from before the claim file
    assert claim_run_dir(base) == tmp_path / "run_2"
    (base / "resume.pt").write_bytes(b"")
    assert claim_run_dir(base) == base                           # resuming reuses the folder


def test_two_runs_started_together_get_separate_folders(tmp_path):
    folder = tmp_path / "runs/same_second"
    args = [sys.executable, "-m", "bpinn.run", "family=sandbox", "device=cpu", "tracking.mlflow=false",
            "dtype=float64", "case=peakon1_field_nl", "loss=ch_nonlocal", "model=field_mlp", "optim=peakon_adam",
            "optim.stages.0.iters=2", "case.nl_nt=4", "case.nl_nx=41", "case.n_eval=11", "case.n_x=50",
            "case.n_ic=20", "case.n_bc=10", "case.n_h1=200", "note=t", f"hydra.run.dir={folder}"]
    procs = [subprocess.Popen(args + [f"seed={k}"], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
             for k in range(2)]
    for p in procs:
        assert p.wait(timeout=600) == 0, p.stderr.read().decode()[-2000:]
    metas = [json.loads(m.read_text()) for m in sorted(tmp_path.glob("runs/same_second*/meta.json"))]
    assert len(metas) == 2 and sorted(m["seed"] for m in metas) == [0, 1]
    assert all(m["status"] == "finished" for m in metas)
