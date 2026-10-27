"""E02 checks: peak trajectory, tracker heights, the generalised loss comparison, IC weight override."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

import bpinn.diagnostics.t3a_loss_comparison as t3a
from bpinn.analysis.runs import run_folders
from bpinn.data.peakon_field import peakon_field_case, peakon_field_eval, peakon_field_tracker
from bpinn.diagnostics.fields import peakon_field
from bpinn.diagnostics.loss_eval import peak_position
from bpinn.diagnostics.trajectory import peak_trajectory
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


def test_peak_trajectory_of_the_exact_peakon(float64):
    t = np.linspace(0.0, 5.0, 201)
    # default grid of the training domain: position to within the grid spacing
    q, _ = peak_trajectory(peakon_field(1.0, 0), None, t, -8.0, 13.0)
    assert np.abs(q - t).max() <= 21.0 / 20000
    # a grid with spacing 1e-3 contains every t: the height is then exact
    q, h = peak_trajectory(peakon_field(1.0, 0), None, t, -8.0, 13.0, n=21001)
    assert np.abs(q - t).max() <= 1e-3
    assert np.abs(h - 1.0).max() < 1e-6


@pytest.mark.parametrize("name", ["peakon1_field", "peakon1_field_hard"])
def test_peak_trajectory_agrees_with_peak_position_on_a_model(float64, name):
    batch = peakon_field_case(case(name, n_f=50), "cpu")
    torch.manual_seed(0)
    model = build_model(MODEL_CFG)
    q, h = peak_trajectory(model, batch, [0.0, 5.0], -8.0, 13.0)
    assert q[1] == peak_position(model, 5.0, -8.0, 13.0, batch=batch)
    assert q[0] == peak_position(model, 0.0, -8.0, 13.0, batch=batch)
    x = torch.linspace(-8.0, 13.0, 20001).reshape(-1, 1)
    with torch.no_grad():
        u = model(torch.cat([(x - batch["x_shift"]) / batch["x_scale"], torch.zeros_like(x)], 1))
    if name == "peakon1_field":
        assert h[0] == pytest.approx(u.max().item(), rel=1e-14)


def test_tracker_has_heights_and_keeps_its_old_values(float64):
    cfg = case("peakon1_field", n_f=50, n_eval=11, n_h1=200)
    torch.manual_seed(0)
    model = build_model(MODEL_CFG)
    out = peakon_field_tracker(cfg, "cpu")(model)
    assert set(out) == {"rel_l2_u", "peak_pos_T", "peak_height_0", "peak_height_T"}
    batch = peakon_field_case(cfg, "cpu")
    _, metrics = peakon_field_eval(model, cfg, "cpu")
    assert out["rel_l2_u"] == pytest.approx(metrics["rel_l2_u"], rel=1e-12)
    assert out["peak_pos_T"] == peak_position(model, 5.0, -8.0, 13.0, batch=batch)
    _, h = peak_trajectory(model, batch, [0.0, 5.0], -8.0, 13.0)
    assert (out["peak_height_0"], out["peak_height_T"]) == (h[0], h[1])


def fake_run(root, family, run_name, case_name, seed):
    run = root / family / f"2026-01-01_00-00-0{seed}_mlp_peakon1_s{seed}"
    run.mkdir(parents=True)
    torch.manual_seed(seed)
    save_checkpoint(build_model(MODEL_CFG), run)
    save_config(OmegaConf.create({"model": MODEL_CFG, "case": case(case_name)}), run)
    save_meta({"run_name": run_name, "status": "finished"}, run)
    return run


def test_loss_comparison_options_and_hard_ic_check(float64, tmp_path, monkeypatch):
    monkeypatch.setattr(t3a, "run_folders", lambda fam: run_folders(fam, root=tmp_path))
    fake_run(tmp_path, "fam", "hard s0", "peakon1_field_hard", 0)
    fake_run(tmp_path, "fam", "soft s0", "peakon1_field", 1)
    df = t3a.compare("cpu", "peakon1_field_hard", "ch_field_hard", [("g", "fam", ["hard s0"])],
                     u_at_T=[0, 5])
    row = df.iloc[0]
    assert {"ch_pde", "ch_bc", "total", "u_0_T", "u_5_T"} <= set(df.columns)
    assert "ch_ic" not in df.columns
    assert row.total == pytest.approx(row.ch_pde + row.ch_bc, rel=1e-14)
    with pytest.raises(ValueError, match="hard_ic"):
        t3a.compare("cpu", "peakon1_field_hard", "ch_field_hard", [("g", "fam", ["soft s0"])])
    with pytest.raises(ValueError, match="hard_ic"):
        t3a.compare("cpu", "peakon1_field", "ch_field", [("g", "fam", ["hard s0"])])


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
