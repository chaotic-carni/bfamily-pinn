"""Settings for long local runs: activation checkpointing (model checkpoint_segments), mid-run
resume (ckpt_every, resume.pt, sweep resume), mixed precision (precision: mixed) and the sweep's
out-of-memory retry. CPU, float64."""

import json
import time
from pathlib import Path

import pytest
import torch
import yaml
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.losses import ch_field
from bpinn.models.mlp import MLP
from bpinn.optim import OPTIMIZERS
from bpinn.sweep import Sweep
from bpinn.training import trainer
from bpinn.training.trainer import compute_loss, load_resume, train

REPO = Path(__file__).resolve().parent.parent
TERMS = [{"name": "ch_nonlocal", "weight": 1.0}, {"name": "ch_ic", "weight": 1.0},
         {"name": "ch_bc", "weight": 1.0}]
STAGES = [{"name": "adam", "iters": 30, "lr": 1e-3},
          {"name": "lbfgs", "iters": 10, "max_iter": 5, "tolerance_change": 1e-15, "tolerance_grad": 1e-12}]


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def tiny_batch(**extra):
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"),
                          {"nl_nt": 6, "nl_nx": 81, "n_ic": 40, "n_bc": 10, "n_f": 50, **extra})
    return peakon_field_case(cfg, "cpu")


def tiny_net(seed=0, segments=0):
    torch.manual_seed(seed)
    return MLP(2, 1, 16, 3, "tanh", checkpoint_segments=segments)


def weights(model):
    return torch.cat([p.detach().reshape(-1) for p in model.parameters()])


def without_time(history):
    return [{k: v for k, v in row.items() if k != "time_s"} for row in history]


def old_train(model, batch, terms, stages, cfg, log_every):
    """The training loop as it was before precision / ckpt_every / resume."""
    history, global_step, start = [], 0, time.perf_counter()
    for stage in stages:
        optim = OPTIMIZERS.get(stage["name"])(model.parameters(), stage)
        last = {}

        def closure():
            optim.zero_grad()
            total, parts = compute_loss(model, batch, terms, cfg)
            total.backward()
            last["total"], last["parts"] = total.item(), parts
            return total
        for _ in range(stage["iters"]):
            optim.step(closure)
            if global_step % log_every == 0:
                history.append({"step": global_step, "stage": stage["name"],
                                "time_s": time.perf_counter() - start, "total": last["total"], **last["parts"]})
            global_step += 1
    return history


# ---------------------------------------------------------------- activation checkpointing

def test_checkpoint_segments_give_the_same_outputs_and_gradients(float64):
    batch = tiny_batch()
    plain, ckpt = tiny_net(0), tiny_net(0, segments=2)
    assert torch.equal(weights(plain), weights(ckpt))
    losses, grads = [], []
    for net in (plain, ckpt):
        net.zero_grad()
        total, _ = compute_loss(net, batch, TERMS + [{"name": "ch_pde", "weight": 1.0}], None)
        total.backward()   # ch_nonlocal and ch_pde: derivatives of the network, then the parameters
        losses.append(total.item())
        grads.append(torch.cat([p.grad.reshape(-1) for p in net.parameters()]))
    x = torch.randn(30, 2)
    assert (plain(x) - ckpt(x)).abs().max().item() < 1e-12
    assert abs(losses[0] - losses[1]) < 1e-12 * abs(losses[0])
    assert (grads[0] - grads[1]).abs().max().item() < 1e-12


# ---------------------------------------------------------------- resume

@pytest.mark.parametrize("stop", [25, 35])   # inside the Adam stage, inside the L-BFGS stage
@pytest.mark.parametrize("precision", ["float64", "mixed"])
def test_resume_equals_an_uninterrupted_run(float64, tmp_path, monkeypatch, stop, precision):
    batch = tiny_batch()
    net = tiny_net(1)
    full = train(net, batch, TERMS, STAGES, None, 1, precision=precision)
    full_w = weights(net)

    class Interrupt(Exception):
        pass

    real_save = trainer.save_resume

    def save_then_stop(state, path):
        real_save(state, path)
        raise Interrupt
    monkeypatch.setattr(trainer, "save_resume", save_then_stop)
    path = tmp_path / "resume.pt"
    with pytest.raises(Interrupt):
        train(tiny_net(1), batch, TERMS, STAGES, None, 1, precision=precision, ckpt_every=stop,
              ckpt_path=path, ckpt_extra={"config_hash": "h"})
    monkeypatch.setattr(trainer, "save_resume", real_save)
    state = load_resume(path)
    assert state["global_step"] == stop and state["config_hash"] == "h" and len(state["history"]) == stop
    resumed_net = tiny_net(7)                  # other weights: everything must come from resume.pt
    resumed = train(resumed_net, batch, TERMS, STAGES, None, 1, precision=precision, resume=state)
    assert without_time(resumed) == without_time(full)
    assert torch.equal(weights(resumed_net), full_w)
    assert next(resumed_net.parameters()).dtype == torch.float64


def test_checkpoint_writes_do_not_change_training(float64, tmp_path):
    batch = tiny_batch()
    a, b = tiny_net(2), tiny_net(2)
    ha = train(a, batch, TERMS, STAGES, None, 1)
    hb = train(b, batch, TERMS, STAGES, None, 1, ckpt_every=7, ckpt_path=tmp_path / "resume.pt")
    assert without_time(ha) == without_time(hb) and torch.equal(weights(a), weights(b))
    assert load_resume(tmp_path / "resume.pt")["global_step"] == 35
    assert not (tmp_path / "resume.pt.tmp").exists()


# ---------------------------------------------------------------- precision

def test_default_precision_is_the_old_training(float64):
    batch = tiny_batch()
    a, b = tiny_net(3), tiny_net(3)
    old = old_train(a, batch, TERMS, STAGES, None, 1)
    new = train(b, batch, TERMS, STAGES, None, 1)
    assert without_time(old) == without_time(new)
    assert torch.equal(weights(a), weights(b))


def test_mixed_precision_dtypes_per_stage(float64, monkeypatch):
    seen = []
    real = trainer.compute_loss

    def spy(model, batch, terms, cfg):
        seen.append((next(model.parameters()).dtype, batch["x_ic"].dtype, batch["nl_w"].dtype,
                     torch.get_default_dtype()))
        return real(model, batch, terms, cfg)
    monkeypatch.setattr(trainer, "compute_loss", spy)
    batch = tiny_batch()
    evals = []
    net = tiny_net(4)
    train(net, batch, TERMS, STAGES, None, 1000, precision="mixed", eval_every=10,
          callback=lambda m: evals.append(next(m.parameters()).dtype) or {})
    f32, f64 = torch.float32, torch.float64
    assert seen[:30] == [(f32, f32, f64, f32)] * 30
    assert len(seen) > 30 and set(seen[30:]) == {(f64, f64, f64, f64)}
    assert evals == [f64] * 4 and next(net.parameters()).dtype == f64
    assert batch["x_ic"].dtype == f64            # the caller's batch is not changed
    assert torch.get_default_dtype() == f64


def test_mixed_precision_accumulates_in_float64(float64, monkeypatch):
    calls = []
    real_cumsum, real_matmul = torch.cumsum, torch.matmul
    monkeypatch.setattr(torch, "cumsum", lambda a, *args, **kw: calls.append(("cumsum", a.dtype))
                        or real_cumsum(a, *args, **kw))
    monkeypatch.setattr(torch, "matmul", lambda a, b: calls.append(("matmul", a.dtype, b.dtype))
                        or real_matmul(a, b))
    batch = tiny_batch(field_rep="ut", ut_nq=20, nl_times="uniform", nl_nt=21)
    net = tiny_net(5)
    train(net, batch, [{"name": "ch_nonlocal", "weight": 1.0}], [{"name": "adam", "iters": 1, "lr": 1e-3}],
          None, 1, precision="mixed")
    assert ("cumsum", torch.float64) in calls and ("matmul", torch.float64, torch.float64) in calls
    assert all(c[1:] in ((torch.float64,), (torch.float64, torch.float64)) for c in calls)
    # float32 in, float32 out, equal to the float64 computation rounded once
    v = torch.randn(3, 9, dtype=torch.float32)
    out = ch_field.trapezoid_cumsum(v, 0.1)
    assert out.dtype == torch.float32
    assert torch.equal(out, ch_field.trapezoid_cumsum(v.double(), 0.1).float())
    r32 = ch_field.ch_nonlocal_residual(lambda x, t: net.float()(torch.cat([x, t], 1)),
                                        trainer.cast_batch(batch, torch.float32))
    assert r32.dtype == torch.float32


# ---------------------------------------------------------------- run.py and the sweep runner

COMMON = ["family=sandbox", "device=cpu", "tracking.mlflow=false", "dtype=float64",
          "case=peakon1_field_nl", "loss=ch_nonlocal", "model=field_mlp", "optim=peakon",
          "optim.stages.0.iters=12", "optim.stages.1.iters=3", "optim.stages.1.max_iter=3",
          "case.nl_nt=4", "case.nl_nx=41", "case.n_eval=11", "case.n_x=50", "case.n_ic=20",
          "case.n_bc=10", "case.n_h1=200", "log_every=1", "ckpt_every=5"]


def sweep_of(tmp, steps, out="out"):
    spec = tmp / "spec.yaml"
    spec.write_text(yaml.safe_dump({"name": "T", "common": COMMON, "commit": False, "steps": steps}))
    return Sweep(spec, jobs=1, out=tmp / out, runs_root=tmp / "runs")


def metas(root):
    return {p.parent: json.loads(p.read_text()) for p in sorted((root / "sandbox").glob("*/meta.json"))}


def write_step10_state(folder, overrides, monkeypatch):
    """resume.pt of the same run interrupted after step 10, trained in this process exactly as
    bpinn.run does it (same config hash, seed, model and batch)."""
    from hydra import compose, initialize_config_dir
    from bpinn.data import CASES
    from bpinn.models import build_model
    from bpinn.tracking.run_dir import config_hash
    with initialize_config_dir(config_dir=str(REPO / "configs"), version_base=None):
        cfg = compose("config", overrides)
    old = torch.get_default_dtype()
    torch.manual_seed(cfg.seed)
    torch.set_default_dtype(torch.float64)
    model = build_model(cfg.model)
    batch = CASES.get(cfg.case.name)(cfg.case, torch.device("cpu"))
    real = trainer.save_resume

    def save_then_stop(state, path):
        real(state, path)
        raise KeyboardInterrupt
    monkeypatch.setattr(trainer, "save_resume", save_then_stop)
    try:
        with pytest.raises(KeyboardInterrupt):
            train(model, batch, OmegaConf.to_container(cfg.loss.terms), OmegaConf.to_container(cfg.optim.stages),
                  cfg, 1, ckpt_every=10, ckpt_path=folder / "resume.pt", ckpt_extra={"config_hash": config_hash(cfg)})
    finally:
        monkeypatch.setattr(trainer, "save_resume", real)
        torch.set_default_dtype(old)


def test_sweep_resumes_an_interrupted_run(tmp_path, monkeypatch):
    import pandas as pd
    steps = [{"type": "run", "run_name": "a", "overrides": ["seed=0"]}]
    sweep = sweep_of(tmp_path, steps)
    assert sweep.run() == {"a": "DONE"}
    (folder, meta), = metas(sweep.runs_root).items()
    assert meta["status"] == "finished" and "resumed_at_steps" not in meta and meta["gpu_name"] is None
    final = meta["final"]
    metrics = pd.read_csv(folder / "metrics.csv").drop(columns="time_s")
    assert load_resume(folder / "resume.pt")["global_step"] == 15
    # make it look killed after step 10: the step-10 resume.pt and status running
    write_step10_state(folder, COMMON + ["run_name=a", "note=T a", "seed=0"], monkeypatch)
    meta["status"] = "running"
    (folder / "meta.json").write_text(json.dumps(meta))
    again = sweep_of(tmp_path, steps, out="out2")
    assert again.run() == {"a": "DONE"}
    after = metas(sweep.runs_root)
    assert list(after) == [folder]                     # same folder, no new one
    assert after[folder]["status"] == "finished" and after[folder]["resumed_at_steps"] == [10]
    assert after[folder]["final"] == final
    pd.testing.assert_frame_equal(pd.read_csv(folder / "metrics.csv").drop(columns="time_s"), metrics)
    assert "RESUME a" in (again.logs / "runner.log").read_text()


def test_sweep_does_not_resume_another_config(tmp_path):
    sweep = sweep_of(tmp_path, [{"type": "run", "run_name": "a", "overrides": ["seed=0"]}])
    sweep.run()
    (folder, meta), = metas(sweep.runs_root).items()
    meta["status"] = "running"
    (folder / "meta.json").write_text(json.dumps(meta))
    other = sweep_of(tmp_path, [{"type": "run", "run_name": "a", "overrides": ["seed=1"]}], out="out2")
    assert other.run() == {"a": "DONE"}
    assert len(metas(sweep.runs_root)) == 2
    assert "NO RESUME a" in (other.logs / "runner.log").read_text()


def test_oom_retry_once_with_checkpointing(tmp_path, monkeypatch):
    sweep = sweep_of(tmp_path, [{"type": "run", "run_name": "a", "overrides": ["seed=0"]}])
    # the first attempt "runs out of memory": a run whose meta.json error says so
    real = sweep.try_run
    attempts = []

    def fake_oom(step, retry=False):
        attempts.append(retry)
        if not retry:
            step = dict(step, overrides=step["overrides"] + ["optim.stages.0.name=nope"])
        return real(step, retry)
    monkeypatch.setattr(sweep, "try_run", fake_oom)
    monkeypatch.setattr(sweep, "out_of_memory", lambda folder: "nope" in json.loads(
        (Path(folder) / "meta.json").read_text()).get("error", ""))
    assert sweep.run() == {"a": "DONE"}
    assert attempts == [False, True]
    runs = metas(sweep.runs_root)
    assert [m["status"] for m in runs.values()] == ["failed", "finished"]
    retried_folder, retried = list(runs.items())[1]
    assert retried["oom_retry"] is True and "oom_retry" not in list(runs.values())[0]
    cfg = OmegaConf.load(retried_folder / "config.yaml")
    assert cfg.model.checkpoint_segments == 2 and cfg.seed == 0
    assert "oom_retry" in (sweep.results / "STATUS.md").read_text()
