"""Residual and loss of arbitrary fields, the data term, warm start, eval tracking, and golden
values showing that every default reproduces the code as it was before E01."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.fields import gaussian_field, peakon_field
from bpinn.diagnostics.loss_eval import loss_terms_of_field, peak_position
from bpinn.losses.ch_field import ch_residual, ch_residual_autograd, ch_residual_of_field, model_field
from bpinn.models import build_model
from bpinn.training.trainer import compute_loss, train

REPO = Path(__file__).resolve().parent.parent
CH_FIELD = [{"name": "ch_pde", "weight": 1.0}, {"name": "ch_ic", "weight": 1.0},
            {"name": "ch_bc", "weight": 1.0}]


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)  # run.py does this from the config's dtype
    yield
    torch.set_default_dtype(old)


def case(name, **overrides):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    for key, value in overrides.items():
        cfg[key] = value
    return cfg


def random_points(n=5000, seed=0):
    gen = torch.Generator().manual_seed(seed)
    x = -8.0 + 21.0 * torch.rand(n, 1, generator=gen, dtype=torch.float64)
    t = 5.0 * torch.rand(n, 1, generator=gen, dtype=torch.float64)
    return x, t


def residual_off_peak(c, p0=1.0):
    x, t = random_points()
    keep = ((x - c * t).abs() > 1e-6)[:, 0]
    x, t = x[keep].requires_grad_(True), t[keep].requires_grad_(True)
    return ch_residual_of_field(peakon_field(c=c, eps=0, p0=p0), x, t)


# 1, 2: the C1 statement
def test_exact_peakon_has_zero_residual_off_the_peak():
    assert residual_off_peak(1.0).abs().max().item() < 1e-10


@pytest.mark.parametrize("c, p0", [(0.0, 1.0), (0.5, 1.0), (2.0, 1.0), (1.0, 0.5)])
def test_wrong_speed_or_height_also_has_zero_residual_off_the_peak(c, p0):
    assert residual_off_peak(c, p0).abs().max().item() < 1e-10


# 3
def test_gaussian_negative_control_has_large_residual():
    x, t = random_points()
    r = ch_residual_of_field(gaussian_field(), x.requires_grad_(True), t.requires_grad_(True))
    assert (r**2).mean().item() > 1e-3


# 4
def test_autograd_residual_matches_finite_differences():
    gen = torch.Generator().manual_seed(1)
    t = 0.5 + 4.0 * torch.rand(50, 1, generator=gen, dtype=torch.float64)
    x = t - 2.0 + 4.0 * torch.rand(50, 1, generator=gen, dtype=torch.float64)
    u = gaussian_field()
    h = 1e-3

    def u_xx(x, t):
        return (u(x + h, t) - 2 * u(x, t) + u(x - h, t)) / h**2

    fd = ch_residual(
        u(x, t),
        (u(x, t + h) - u(x, t - h)) / (2 * h),
        (u(x + h, t) - u(x - h, t)) / (2 * h),
        u_xx(x, t),
        (u(x + 2 * h, t) - 2 * u(x + h, t) + 2 * u(x - h, t) - u(x - 2 * h, t)) / (2 * h**3),
        (u_xx(x, t + h) - u_xx(x, t - h)) / (2 * h),
    )
    ad = ch_residual_of_field(u, x.clone().requires_grad_(True), t.clone().requires_grad_(True))
    assert (torch.linalg.norm(ad - fd) / torch.linalg.norm(ad)).item() < 1e-4


# 5
@pytest.mark.parametrize("name", ["peakon1_field", "peakon1_field_hard"])
def test_refactor_is_exact_on_a_random_network(float64, name):
    batch = peakon_field_case(case(name, n_f=300), "cpu")
    torch.manual_seed(0)
    model = build_model(OmegaConf.load(REPO / "configs/model/field_mlp.yaml"))
    x, t = batch["x_f"], batch["t_f"]
    r_model = ch_residual_autograd(model, x, t, batch)
    r_field = ch_residual_of_field(model_field(model, batch), x, t)
    assert (r_model - r_field).abs().max().item() < 1e-12

    terms = CH_FIELD if name == "peakon1_field" else CH_FIELD[::2]
    total, parts = compute_loss(model, batch, terms, None)
    of_field = loss_terms_of_field(model_field(model, batch), batch, terms)
    for key, value in parts.items():
        assert abs(of_field[key] - value) < 1e-12
    assert abs(of_field["total"] - total.item()) < 1e-12


# 6: golden values recorded from the code before E01 (commit b0239ec), CPU, float64
GOLDEN_BATCH = {  # key: (sum, sum of squares)
    "t_bc": (500.0, 1675.084175084175),
    "t_f": (7558.941146541374, 25564.46042954348),
    "u_ic": (38.00252216898547, 19.017539606790773),
    "x_bc": (500.0000000000001, 23300.0),
    "x_f": (7539.515625218752, 130020.43129353445),
    "x_ic": (1000.0000000000003, 17273.68421052632),
    "p0": (1.0, 1.0),
    "q0": (0.0, 0.0),
}
GOLDEN_SCALARS = {"t_max": 5.0, "x_scale": 10.5, "x_shift": 2.500000000000001}
GOLDEN_LOSS = [
    0.06618187264420847, 0.05974779025619824, 0.054429868226327185, 0.050200713335656094,
    0.046991818974542986, 0.04469153012565798, 0.04315417243607255, 0.042213805694836376,
    0.04170586777352704, 0.041488672958833475, 0.04145532390163566, 0.041533281825259484,
    0.041675391559433186, 0.041848473957228446, 0.04202439851977614, 0.042176085980834825,
    0.04227825477375904, 0.042310729368209114, 0.042261802566164394, 0.0421301549231895,
]


@pytest.mark.parametrize("name, hard", [("peakon1_field", False), ("peakon1_field_hard", True)])
def test_batch_without_n_data_is_unchanged(float64, name, hard):
    batch = peakon_field_case(case(name), "cpu")
    assert set(batch) == set(GOLDEN_BATCH) | set(GOLDEN_SCALARS) | {"hard_ic"}
    assert batch["hard_ic"] is hard
    for key, (s, s2) in GOLDEN_BATCH.items():
        assert batch[key].sum().item() == pytest.approx(s, rel=1e-13, abs=1e-13)
        assert (batch[key] ** 2).sum().item() == pytest.approx(s2, rel=1e-13, abs=1e-13)
    for key, value in GOLDEN_SCALARS.items():
        assert batch[key] == pytest.approx(value, rel=1e-15)
    explicit = peakon_field_case(case(name, n_data=0), "cpu")
    assert set(explicit) == set(batch)
    for key in GOLDEN_BATCH:
        assert torch.equal(explicit[key], batch[key])


def test_training_without_new_keys_is_unchanged(float64):
    batch = peakon_field_case(case("peakon1_field", n_f=200), "cpu")
    stages = [{"name": "adam", "iters": 20, "lr": 1e-3}]
    from bpinn.models.mlp import MLP
    torch.manual_seed(0)
    history = train(MLP(2, 1, 16, 2, "tanh"), batch, CH_FIELD, stages, None, 1)
    assert [row["total"] for row in history] == pytest.approx(GOLDEN_LOSS, rel=1e-12)
    assert all("rel_l2_u" not in row for row in history)
    cfg = OmegaConf.load(REPO / "configs/config.yaml")
    assert cfg.init_from is None and cfg.eval_every == 0


# 7
def test_data_term_matches_the_exact_peakon(float64):
    batch = peakon_field_case(case("peakon1_field", n_data=1000), "cpu")
    x_d, t_d, u_d = batch["x_d"], batch["t_d"], batch["u_d"]
    assert x_d.shape == t_d.shape == u_d.shape == (1000, 1)
    assert (u_d - torch.exp(-(x_d - t_d).abs())).abs().max().item() < 1e-10
    plain = peakon_field_case(case("peakon1_field"), "cpu")
    assert torch.equal(plain["x_f"], batch["x_f"]) and torch.equal(plain["t_f"], batch["t_f"])


# 8
def test_warm_start_loads_and_rejects_a_mismatched_model(float64, tmp_path):
    from bpinn.tracking.run_dir import load_checkpoint, save_checkpoint, save_config

    model_cfg = OmegaConf.load(REPO / "configs/model/field_mlp.yaml")
    torch.manual_seed(0)
    model = build_model(model_cfg)
    save_checkpoint(model, tmp_path)
    save_config(OmegaConf.create({"model": model_cfg}), tmp_path)
    torch.manual_seed(1)
    fresh = build_model(model_cfg)
    load_checkpoint(fresh, tmp_path, model_cfg, "cpu")
    z = torch.randn(100, 2)
    assert torch.equal(model(z), fresh(z))

    wider = OmegaConf.merge(model_cfg, {"width": 32})
    with pytest.raises(ValueError):
        load_checkpoint(build_model(wider), tmp_path, wider, "cpu")


def test_peak_position_of_the_exact_peakon():
    assert peak_position(peakon_field(1.0, 0), 5.0, -8.0, 13.0) == pytest.approx(5.0, abs=1e-3)


def test_cli_warm_start_and_eval_tracking(tmp_path):
    """A tiny T2-style run, then a T3-style run warm-started from it with eval_every."""
    common = [sys.executable, "-m", "bpinn.run", "device=cpu", "tracking.mlflow=false",
              "family=sandbox", "model=field_mlp", "optim=adam", "optim.stages.0.iters=4",
              "log_every=2", "eval_every=2", "dtype=float64", "case.n_f=200", "case.n_eval=11",
              "case.n_h1=200"]
    first, second = tmp_path / "t2", tmp_path / "t3"
    r = subprocess.run(common + ["note=pytest", "case=peakon1_field_data", "case.n_data=300",
                                 "loss=field_data", f"hydra.run.dir={first}"],
                       cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    r = subprocess.run(common + ["note=pytest", "case=peakon1_field", "loss=ch_field",
                                 f"init_from={first}", f"hydra.run.dir={second}"],
                       cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    meta1 = json.loads((first / "meta.json").read_text())
    meta2 = json.loads((second / "meta.json").read_text())
    assert meta2["status"] == "finished" and meta2["init_from"] == str(first)
    for key in ("rel_l2_u", "peak_pos_T"):
        assert meta2["init_eval"][key] == pytest.approx(meta1["end_eval"][key], rel=1e-12)
    assert meta1["end_eval"]["rel_l2_u"] == pytest.approx(meta1["final"]["rel_l2_u"], rel=1e-10)
    header = (second / "metrics.csv").read_text().splitlines()[0].split(",")
    assert {"rel_l2_u", "peak_pos_T"} <= set(header)


def test_git_dirty_ignores_only_experiment_results(tmp_path, monkeypatch):
    from bpinn.tracking.meta import git_info

    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       cwd=tmp_path, check=True, capture_output=True)

    exp = tmp_path / "experiments" / "E01_ch_peakon"
    (exp / "results").mkdir(parents=True)
    (exp / "run_all.sh").write_text("echo a\n")
    (exp / "results" / "kept.csv").write_text("a\n")
    (tmp_path / "bpinn").mkdir()
    (tmp_path / "bpinn" / "code.py").write_text("x = 1\n")
    git("init", "-q")
    git("add", ".")
    git("commit", "-q", "-m", "init")
    monkeypatch.chdir(tmp_path)
    assert git_info()["git_dirty"] is False

    (exp / "results" / "STATUS.md").write_text("running\n")      # untracked result
    (exp / "results" / "kept.csv").write_text("b\n")              # modified result
    assert git_info()["git_dirty"] is False
    monkeypatch.chdir(tmp_path / "bpinn")                         # from a subfolder too
    assert git_info()["git_dirty"] is False
    monkeypatch.chdir(tmp_path)

    for path, text in [(tmp_path / "new.py", "y = 2\n"),                     # untracked .py
                       (tmp_path / "bpinn" / "code.py", "x = 2\n"),          # modified .py
                       (exp / "run_all.sh", "echo b\n"),                     # modified runner
                       (exp / "extra.py", "z = 3\n")]:                       # untracked in experiment
        old = path.read_text() if path.exists() else None
        path.write_text(text)
        assert git_info()["git_dirty"] is True, path
        if old is None:
            path.unlink()
        else:
            path.write_text(old)
        assert git_info()["git_dirty"] is False


# collocation seed (case key col_seed)
@pytest.mark.parametrize("name", ["peakon1_field", "peakon2_field_hard_data"])
def test_col_seed_default_is_the_old_batch(float64, name):
    cfg = case(name)
    assert cfg.col_seed == 12345
    without = OmegaConf.create({k: v for k, v in OmegaConf.to_container(cfg).items() if k != "col_seed"})
    old, new = peakon_field_case(without, "cpu"), peakon_field_case(cfg, "cpu")
    assert set(old) == set(new)
    for key, value in old.items():
        assert torch.equal(value, new[key]) if torch.is_tensor(value) else value == new[key]


@pytest.mark.parametrize("name", ["peakon1_field", "peakon2_field_hard_data"])
def test_col_seed_changes_only_the_collocation_points(float64, name):
    base, other = peakon_field_case(case(name), "cpu"), peakon_field_case(case(name, col_seed=101), "cpu")
    assert set(base) == set(other)
    for key, value in base.items():
        if key in ("x_f", "t_f"):
            assert value.shape == other[key].shape and not torch.equal(value, other[key])
        elif torch.is_tensor(value):
            assert torch.equal(value, other[key]), key
        else:
            assert value == other[key], key
