"""L-BFGS stage options (line_search_fn, history_size, stall_window / stall_rtol, eval_dtype), the
counters lbfgs_function_evals / lbfgs_wall_s, and stage-only training (an Adam-only run continued
by an L-BFGS-only run with init_from). CPU, float64."""

import json
import time
from pathlib import Path

import pytest
import torch
import yaml
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.models.mlp import MLP
from bpinn.optim import OPTIMIZERS
from bpinn.sweep import Sweep
from bpinn.training import trainer
from bpinn.training.trainer import compute_loss, train

REPO = Path(__file__).resolve().parent.parent
TERMS = [{"name": "ch_nonlocal", "weight": 1.0}, {"name": "ch_ic", "weight": 1.0},
         {"name": "ch_bc", "weight": 1.0}]
LBFGS = {"name": "lbfgs", "iters": 6, "max_iter": 5, "tolerance_change": 1e-15, "tolerance_grad": 1e-12}
STAGES = [{"name": "adam", "iters": 20, "lr": 1e-3}, LBFGS]


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def tiny_batch():
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"),
                          {"nl_nt": 6, "nl_nx": 81, "n_ic": 40, "n_bc": 10, "n_f": 50})
    return peakon_field_case(cfg, "cpu")


def tiny_net(seed=0):
    torch.manual_seed(seed)
    return MLP(2, 1, 16, 3, "tanh")


def weights(model):
    return torch.cat([p.detach().reshape(-1) for p in model.parameters()])


def without_time(history):
    return [{k: v for k, v in row.items() if k != "time_s"} for row in history]


def old_train(model, batch, terms, stages, cfg, log_every):
    """The training loop before the R05 options (builder with strong-Wolfe, history 50)."""
    history, global_step, start = [], 0, time.perf_counter()
    for stage in stages:
        if stage["name"] == "lbfgs":
            optim = torch.optim.LBFGS(model.parameters(), lr=stage.get("lr", 1.0), max_iter=stage.get("max_iter", 20),
                                      history_size=stage.get("history_size", 50),
                                      tolerance_grad=stage.get("tolerance_grad", 1e-7),
                                      tolerance_change=stage.get("tolerance_change", 1e-9),
                                      line_search_fn="strong_wolfe")
        else:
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


# ---------------------------------------------------------------- defaults

def test_defaults_are_bitwise_the_old_training(float64):
    batch = tiny_batch()
    a, b, c = tiny_net(), tiny_net(), tiny_net()
    ha = old_train(a, batch, TERMS, STAGES, None, 1)
    stats = {}
    hb = train(b, batch, TERMS, STAGES, None, 1, stats=stats)
    explicit = dict(LBFGS, line_search_fn="strong_wolfe", history_size=50, stall_window=0, stall_rtol=1e-4,
                    eval_dtype=None)
    hc = train(c, batch, TERMS, [STAGES[0], explicit], None, 1)
    assert torch.equal(weights(a), weights(b)) and torch.equal(weights(a), weights(c))
    assert without_time(ha) == without_time(hb) == without_time(hc)
    assert set(stats) == {"lbfgs_function_evals", "lbfgs_wall_s"}
    optim = OPTIMIZERS.get("lbfgs")(tiny_net().parameters(), LBFGS)
    assert optim.defaults["line_search_fn"] == "strong_wolfe" and optim.defaults["history_size"] == 50


def test_peakon_lbfgs_config_is_the_lbfgs_stage_of_peakon():
    peakon = OmegaConf.to_container(OmegaConf.load(REPO / "configs/optim/peakon.yaml"))["stages"]
    adam = OmegaConf.to_container(OmegaConf.load(REPO / "configs/optim/peakon_adam.yaml"))["stages"]
    lbfgs = OmegaConf.to_container(OmegaConf.load(REPO / "configs/optim/peakon_lbfgs.yaml"))["stages"]
    assert adam == peakon[:1]
    defaults = {"line_search_fn": "strong_wolfe", "history_size": 50, "stall_window": 0, "stall_rtol": 1e-4,
                "eval_dtype": None}
    assert lbfgs == [{**peakon[1], **defaults}]


# ---------------------------------------------------------------- stall stop

def fake_losses(monkeypatch, values):
    """loss_and_backward replaced by a sequence of losses with zero gradient (L-BFGS then makes one
    closure call per outer step); returns the call log."""
    calls = []

    def fake(model, batch, terms, cfg):
        value = values(len(calls))
        calls.append(value)
        for p in model.parameters():
            p.grad = torch.zeros_like(p)
        return torch.tensor(value), {"fake": value}
    monkeypatch.setattr(trainer, "loss_and_backward", fake)
    return calls


@pytest.mark.parametrize("window", [3, 10])
def test_stall_window_stops_on_a_flat_loss(float64, monkeypatch, window):
    calls = fake_losses(monkeypatch, lambda k: 1.0)
    stats = {}
    stage = dict(LBFGS, iters=50, stall_window=window, stall_rtol=1e-4)
    history = train(tiny_net(), tiny_batch(), TERMS, [stage], None, 1, stats=stats)
    assert stats["stopped_early_at"] == window + 1 and len(history) == window + 1
    assert stats["lbfgs_function_evals"] == len(calls) == window + 1


def test_stall_window_does_not_stop_on_a_decreasing_loss(float64, monkeypatch):
    fake_losses(monkeypatch, lambda k: 0.9 ** k)
    stats = {}
    stage = dict(LBFGS, iters=40, stall_window=5, stall_rtol=1e-4)
    history = train(tiny_net(), tiny_batch(), TERMS, [stage], None, 1, stats=stats)
    assert stats["stopped_early_at"] is None and len(history) == 40


def test_stall_rule_is_relative_to_the_window(float64, monkeypatch):
    # losses 1, 1 - 1e-5, 1 - 2e-5, ...: decrease over 4 steps 4e-5 < 1e-4 -> stop; with rtol 1e-5 no stop
    for rtol, stop in ((1e-4, 5), (1e-5, None)):
        fake_losses(monkeypatch, lambda k: 1.0 - 1e-5 * k)
        stats = {}
        train(tiny_net(), tiny_batch(), TERMS, [dict(LBFGS, iters=12, stall_window=4, stall_rtol=rtol)], None, 1,
              stats=stats)
        assert stats["stopped_early_at"] == stop


# ---------------------------------------------------------------- line search, eval dtype, counters

def test_no_line_search_runs_and_decreases_the_loss(float64):
    batch = tiny_batch()
    model = tiny_net()
    train(model, batch, TERMS, [STAGES[0]], None, 1)
    before = compute_loss(model, batch, TERMS, None)[0].item()
    stats = {}
    stage = dict(LBFGS, iters=5, line_search_fn=None)
    train(model, batch, TERMS, [stage], None, 1, stats=stats)
    after = compute_loss(model, batch, TERMS, None)[0].item()
    assert after < before
    assert stats["lbfgs_function_evals"] == 5 * 5 - 5 + 5       # max_iter - 1 re-evaluations + 1 per step


def test_eval_dtype_float32(float64, monkeypatch):
    real = trainer.loss_and_backward
    seen = []

    def spy(model, batch, terms, cfg):
        seen.append((next(model.parameters()).dtype, batch["x_ic"].dtype, batch["nl_w"].dtype))
        return real(model, batch, terms, cfg)
    monkeypatch.setattr(trainer, "loss_and_backward", spy)
    batch = tiny_batch()
    model = tiny_net()
    stats = {}
    train(model, batch, TERMS, [dict(LBFGS, iters=3, eval_dtype="float32")], None, 1, stats=stats)
    assert seen and all(s == (torch.float32, torch.float32, torch.float64) for s in seen)
    assert all(p.dtype == torch.float64 for p in model.parameters())
    assert stats["eval_dtype"] == "float32" and stats["lbfgs_function_evals"] == len(seen)
    # the gradient handed to L-BFGS is float64 and equals the float32 gradient
    monkeypatch.setattr(trainer, "loss_and_backward", real)
    model = tiny_net(1)
    twin = tiny_net(1).float()
    with trainer.default_dtype(torch.float32):
        real(twin, trainer.cast_batch(batch, torch.float32), TERMS, None)
    optim_grads = []

    def step(self, closure):
        loss = closure()
        optim_grads.append([p.grad.clone() for p in self.param_groups[0]["params"]])
        return loss
    monkeypatch.setattr(torch.optim.LBFGS, "step", step)
    train(model, batch, TERMS, [dict(LBFGS, iters=1, eval_dtype="float32")], None, 1)
    g64 = torch.cat([g.reshape(-1) for g in optim_grads[0]])
    g32 = torch.cat([p.grad.reshape(-1) for p in twin.parameters()])
    assert g64.dtype == torch.float64 and torch.equal(g64, g32.double())


def test_function_eval_counter_matches_a_manual_count(float64, monkeypatch):
    real = trainer.loss_and_backward
    calls = []

    def counting(*args):
        calls.append(1)
        return real(*args)
    monkeypatch.setattr(trainer, "loss_and_backward", counting)
    stats = {}
    t0 = time.perf_counter()
    train(tiny_net(), tiny_batch(), TERMS, STAGES, None, 1, stats=stats)
    wall = time.perf_counter() - t0
    assert stats["lbfgs_function_evals"] == len(calls) - STAGES[0]["iters"]
    assert 0 < stats["lbfgs_wall_s"] < wall
    stats = {}
    train(tiny_net(), tiny_batch(), TERMS, STAGES[:1], None, 1, stats=stats)
    assert stats == {}                                          # no L-BFGS stage, no counters


# ---------------------------------------------------------------- stage-only training through bpinn.run

COMMON = ["family=sandbox", "device=cpu", "tracking.mlflow=false", "dtype=float64", "seed=0",
          "case=peakon1_field_nl", "loss=ch_nonlocal", "model=field_mlp",
          "case.nl_nt=4", "case.nl_nx=41", "case.n_eval=11", "case.n_x=50", "case.n_ic=20",
          "case.n_bc=10", "case.n_h1=200", "log_every=1"]
ADAM = ["optim.stages.0.iters=15"]
LB = ["optim.stages.0.iters=4", "optim.stages.0.max_iter=5"]


@pytest.mark.parametrize("precision", ["float64", "mixed"])
def test_adam_only_then_lbfgs_only_equals_the_combined_run(tmp_path, precision):
    steps = [{"type": "run", "run_name": "both",
              "overrides": ["optim=peakon"] + [o.replace("stages.0", "stages.1") for o in LB] + ADAM},
             {"type": "run", "run_name": "adam", "overrides": ["optim=peakon_adam"] + ADAM},
             {"type": "run", "run_name": "lbfgs", "init_from": {"run_name": "adam"},
              "overrides": ["optim=peakon_lbfgs"] + LB}]
    spec = tmp_path / "spec.yaml"
    spec.write_text(yaml.safe_dump({"name": "T", "common": COMMON + [f"precision={precision}"], "commit": False,
                                    "steps": steps}))
    sweep = Sweep(spec, jobs=1, out=tmp_path / "out", runs_root=tmp_path / "runs")
    assert sweep.run() == {"both": "DONE", "adam": "DONE", "lbfgs": "DONE"}
    folders = {json.loads(p.read_text())["run_name"]: p.parent for p in (tmp_path / "runs/sandbox").glob("*/meta.json")}
    w = {k: torch.load(f / "checkpoint.pt") for k, f in folders.items()}
    for key in w["both"]:
        assert w["both"][key].dtype == torch.float64 and w["lbfgs"][key].dtype == torch.float64
        assert (w["both"][key] - w["lbfgs"][key]).abs().max().item() <= 1e-12, key
    assert not all(torch.equal(w["adam"][k], w["lbfgs"][k]) for k in w["adam"])   # L-BFGS did move
    metas = {k: json.loads((f / "meta.json").read_text()) for k, f in folders.items()}
    assert metas["lbfgs"]["lbfgs_function_evals"] > 0 and metas["lbfgs"]["lbfgs_wall_s"] > 0
    assert "lbfgs_function_evals" not in metas["adam"]
    final, ref = metas["lbfgs"]["final"], metas["both"]["final"]
    assert set(final) == set(ref) and all(final[k] == pytest.approx(ref[k], rel=1e-10, abs=1e-14) for k in ref)


# ---------------------------------------------------------------- stall fallback (R06)

FAST = {"stall_window": 3, "stall_rtol": 1e-4, "eval_dtype": "float32"}


def test_peakon_fast2_is_peakon_fast_plus_the_fallback():
    fast = OmegaConf.to_container(OmegaConf.load(REPO / "configs/optim/peakon_fast.yaml"))["stages"]
    fast2 = OmegaConf.to_container(OmegaConf.load(REPO / "configs/optim/peakon_fast2.yaml"))["stages"]
    assert fast2 == [fast[0], {**fast[1], "stall_fallback": "float64"}]
    assert "stall_fallback" not in fast[1]


def test_fallback_without_a_stall_is_bitwise_the_same(float64):
    batch = tiny_batch()
    a, b = tiny_net(), tiny_net()
    sa, sb = {}, {}
    stage = dict(LBFGS, iters=6, stall_window=3, stall_rtol=1e-12, eval_dtype="float32")
    ha = train(a, batch, TERMS, [STAGES[0], stage], None, 1, stats=sa)
    hb = train(b, batch, TERMS, [STAGES[0], dict(stage, stall_fallback="float64")], None, 1, stats=sb)
    assert torch.equal(weights(a), weights(b)) and without_time(ha) == without_time(hb)
    assert sa["stopped_early_at"] is None and sb["switched_to_float64_at"] is None
    assert {k: v for k, v in sb.items() if k not in ("switched_to_float64_at", "lbfgs_wall_s")} == \
        {k: v for k, v in sa.items() if k != "lbfgs_wall_s"}


def test_fallback_switches_on_a_flat_loss_then_stops(float64, monkeypatch):
    seen = []

    def fake(model, batch, terms, cfg):
        seen.append(next(model.parameters()).dtype)
        for p in model.parameters():
            p.grad = torch.zeros_like(p)
        return torch.tensor(1.0), {"fake": 1.0}
    monkeypatch.setattr(trainer, "loss_and_backward", fake)
    stats = {}
    stage = dict(LBFGS, iters=50, **FAST, stall_fallback="float64")
    history = train(tiny_net(), tiny_batch(), TERMS, [stage], None, 1, stats=stats)
    assert stats["switched_to_float64_at"] == 4 and stats["stopped_early_at"] == 8 and len(history) == 8
    assert seen == [torch.float32] * 4 + [torch.float64] * 4
    stats = {}
    train(tiny_net(), tiny_batch(), TERMS, [dict(LBFGS, iters=50, **FAST)], None, 1, stats=stats)
    assert stats["stopped_early_at"] == 4 and "switched_to_float64_at" not in stats


def test_fallback_keeps_the_lbfgs_state(float64, monkeypatch):
    real_step = torch.optim.LBFGS.step
    log = []

    def step(self, closure):
        state = self.state[self._params[0]]
        log.append((id(self), len(state.get("old_dirs", [])), state.get("n_iter", 0)))
        return real_step(self, closure)
    monkeypatch.setattr(torch.optim.LBFGS, "step", step)
    real = trainer.loss_and_backward
    dtypes = []

    def spy(model, batch, terms, cfg):
        dtypes.append(next(model.parameters()).dtype)
        return real(model, batch, terms, cfg)
    monkeypatch.setattr(trainer, "loss_and_backward", spy)
    stats = {}
    # stall_rtol 10: every window counts as a stall -> switch after step 4, stop after step 8
    stage = dict(LBFGS, iters=20, stall_window=3, stall_rtol=10.0, eval_dtype="float32", stall_fallback="float64")
    train(tiny_net(), tiny_batch(), TERMS, [STAGES[0], stage], None, 1, stats=stats)
    assert stats["switched_to_float64_at"] == 4 and stats["stopped_early_at"] == 8
    assert len({entry[0] for entry in log}) == 1                     # one optimiser object
    assert log[4][1] >= log[3][1] > 0 and log[4][2] > log[3][2]       # history and counter carried on
    lb = dtypes[STAGES[0]["iters"]:]
    assert torch.float32 in lb and lb[-1] == torch.float64 and lb == sorted(lb, key=lambda d: d == torch.float64)


def test_fallback_needs_float32_evaluations(float64):
    for bad in (dict(LBFGS, stall_fallback="float64"), dict(LBFGS, eval_dtype="float32", stall_fallback="float16")):
        with pytest.raises(ValueError, match="stall_fallback"):
            train(tiny_net(), tiny_batch(), TERMS, [bad], None, 1)
