"""Loss comparison of saved networks (options, hard_ic check) and the IC weight override of a run."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
import torch
from omegaconf import OmegaConf

from bpinn.diagnostics.loss_compare import compare
from bpinn.models import build_model
from bpinn.tracking.meta import save_meta
from bpinn.tracking.run_dir import save_checkpoint, save_config

REPO = Path(__file__).resolve().parent.parent
MODEL_CFG = OmegaConf.load(REPO / "configs/model/field_mlp.yaml")


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def case(name, **overrides):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    for key, value in overrides.items():
        cfg[key] = value
    return cfg


def fake_run(root, family, run_name, case_name, seed):
    run = root / family / f"2026-01-01_00-00-0{seed}_mlp_peakon1_s{seed}"
    run.mkdir(parents=True)
    torch.manual_seed(seed)
    save_checkpoint(build_model(MODEL_CFG), run)
    save_config(OmegaConf.create({"model": MODEL_CFG, "case": case(case_name)}), run)
    save_meta({"run_name": run_name, "status": "finished"}, run)
    return run


def test_loss_comparison_options_and_hard_ic_check(float64, tmp_path):
    fake_run(tmp_path, "fam", "hard s0", "peakon1_field_hard", 0)
    fake_run(tmp_path, "fam", "soft s0", "peakon1_field", 1)
    df = compare("cpu", "peakon1_field_hard", "ch_field_hard", [("g", "fam", ["hard s0"])],
                 u_at_T=[0, 5], root=tmp_path)
    row = df.iloc[0]
    assert {"ch_pde", "ch_bc", "total", "u_0_T", "u_5_T"} <= set(df.columns)
    assert "ch_ic" not in df.columns
    assert row.total == pytest.approx(row.ch_pde + row.ch_bc, rel=1e-14)
    with pytest.raises(ValueError, match="hard_ic"):
        compare("cpu", "peakon1_field_hard", "ch_field_hard", [("g", "fam", ["soft s0"])], root=tmp_path)
    with pytest.raises(ValueError, match="hard_ic"):
        compare("cpu", "peakon1_field", "ch_field", [("g", "fam", ["hard s0"])], root=tmp_path)


def test_ic_weight_override_is_saved_and_used(tmp_path):
    assert OmegaConf.load(REPO / "configs/loss/ch_field.yaml").terms[1].name == "ch_ic"
    run_dir = tmp_path / "run"
    cmd = [sys.executable, "-m", "bpinn.run", "note=pytest", "device=cpu", "tracking.mlflow=false",
           "family=sandbox", "case=peakon1_field", "model=field_mlp", "loss=ch_field",
           "loss.terms.1.weight=10", "optim=adam", "optim.stages.0.iters=2", "log_every=1",
           "dtype=float64", "case.n_f=100", "case.n_eval=11", "case.n_h1=200",
           f"hydra.run.dir={run_dir}"]
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    terms = OmegaConf.load(run_dir / "config.yaml").loss.terms
    assert [(t.name, t.weight) for t in terms] == [("ch_pde", 1.0), ("ch_ic", 10), ("ch_bc", 1.0)]
    final = json.loads((run_dir / "meta.json").read_text())["final"]
    expected = final["loss_ch_pde"] + 10 * final["loss_ch_ic"] + final["loss_ch_bc"]
    assert final["loss_total"] == pytest.approx(expected, rel=1e-12)
