"""The exact two-pass chunked gradient of ch_nonlocal and the chunked nonlocal evaluation (case key
nl_chunk), for both representations of u. CPU, float64, small grids."""

from pathlib import Path

import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.losses.ch_field import ch_nonlocal_of_field, ch_nonlocal_residual, ch_nonlocal_two_pass, model_field
from bpinn.models.mlp import MLP
from bpinn.training.trainer import loss_and_backward, train

REPO = Path(__file__).resolve().parent.parent
TERMS = [{"name": "ch_nonlocal", "weight": 2.5}, {"name": "ch_ic", "weight": 1.0}, {"name": "ch_bc", "weight": 1.0}]
U_REP = {"nl_nt": 6}                                                         # 6 x 81 = 486 grid points
UT_REP = {"field_rep": "ut", "ut_nq": 20, "nl_times": "uniform", "nl_nt": 21}  # 81 x 21 = 1701 node points
UX_REP = {"field_rep": "ux", "ux_nq": 160, "nl_nt": 6}                       # 6 x 161 = 966 node points
CHUNKS = {"u": (U_REP, [100, 486, 30]), "ut": (UT_REP, [100, 1701, 500]),
          "ux": (UX_REP, [100, 966, 500])}                                     # 100 divides none


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def batch_of(extra, chunk=0):
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml"),
                          {"nl_nx": 81, "n_ic": 40, "n_bc": 10, "n_f": 50, **extra, "nl_chunk": chunk})
    return peakon_field_case(cfg, "cpu")


def net(seed=0):
    torch.manual_seed(seed)
    return MLP(2, 1, 16, 3, "tanh")


def grad_and_loss(extra, chunk, terms=TERMS):
    model = net()
    total, parts = loss_and_backward(model, batch_of(extra, chunk), terms, None)
    return torch.cat([p.grad.reshape(-1) for p in model.parameters()]), total.item(), parts


def rel(a, b):
    return ((a - b).abs().max() / b.abs().max()).item()


@pytest.mark.parametrize("rep", ["u", "ut", "ux"])
def test_two_pass_gradient_equals_the_single_graph(float64, rep):
    extra, chunks = CHUNKS[rep]
    for terms in (TERMS, TERMS[:1]):
        g0, total0, parts0 = grad_and_loss(extra, 0, terms)
        for chunk in chunks:
            g, total, parts = grad_and_loss(extra, chunk, terms)
            assert rel(g, g0) < 1e-12, (rep, chunk)
            assert total == pytest.approx(total0, rel=1e-14, abs=0)
            assert parts["ch_nonlocal"] == pytest.approx(parts0["ch_nonlocal"], rel=1e-14, abs=0)


@pytest.mark.parametrize("rep", ["u", "ut", "ux"])
def test_training_with_chunks_equals_training_without(float64, rep):
    extra, chunks = CHUNKS[rep]
    stages = [{"name": "adam", "iters": 20, "lr": 1e-3},
              {"name": "lbfgs", "iters": 3, "max_iter": 5, "tolerance_change": 1e-15, "tolerance_grad": 1e-12}]
    a, b = net(1), net(1)
    ha = train(a, batch_of(extra, 0), TERMS, stages, None, 1)
    hb = train(b, batch_of(extra, chunks[0]), TERMS, stages, None, 1)
    wa = torch.cat([p.detach().reshape(-1) for p in a.parameters()])
    wb = torch.cat([p.detach().reshape(-1) for p in b.parameters()])
    assert (wa - wb).abs().max().item() < 1e-10
    assert [r["total"] for r in hb] == pytest.approx([r["total"] for r in ha], rel=1e-10)


@pytest.mark.parametrize("extra", [U_REP, UT_REP, {**UT_REP, "nl_times": "random", "nl_nt": 7}, UX_REP,
                                   {**UX_REP, "nl_times": "uniform", "nl_nt": 9}])
def test_chunked_evaluation_equals_the_single_graph(float64, extra):
    model = net(2)
    b0, b1 = batch_of(extra, 0), batch_of(extra, 150)
    r0 = ch_nonlocal_residual(model_field(model, b0), b0).detach()
    r1 = ch_nonlocal_residual(model_field(model, b1), b1)
    assert not r1.requires_grad and r1.shape == r0.shape
    assert rel(r1, r0) < 1e-12
    v0 = ch_nonlocal_of_field(model_field(model, b0), b0).item()
    assert ch_nonlocal_of_field(model_field(model, b1), b1).item() == pytest.approx(v0, rel=1e-12)


def test_defaults_and_errors(float64):
    plain = batch_of(U_REP)
    assert "nl_chunk" not in plain and not ch_nonlocal_two_pass.active(plain)
    assert batch_of(U_REP, 100)["nl_chunk"] == 100
    random_ut = batch_of({**UT_REP, "nl_times": "random", "nl_nt": 7}, 100)
    with pytest.raises(ValueError, match="node"):
        loss_and_backward(net(), random_ut, TERMS, None)


def test_float32_times_are_nodes(float64):
    from bpinn.losses.ch_field import ut_node_index
    from bpinn.training.trainer import cast_batch
    b = cast_batch(batch_of(UT_REP), torch.float32)
    k, at_node = ut_node_index(b["nl_t"], 20, b["t_max"])
    assert bool(at_node.all()) and k.tolist() == list(range(21))


def test_mixed_precision_with_chunks(float64):
    stages = [{"name": "adam", "iters": 5, "lr": 1e-3},
              {"name": "lbfgs", "iters": 2, "max_iter": 3, "tolerance_change": 1e-15, "tolerance_grad": 1e-12}]
    for extra in (U_REP, UT_REP):
        a, b = net(3), net(3)
        ha = train(a, batch_of(extra, 0), TERMS, stages, None, 1, precision="mixed")
        hb = train(b, batch_of(extra, 100), TERMS, stages, None, 1, precision="mixed")
        assert next(b.parameters()).dtype == torch.float64
        assert [r["total"] for r in hb] == pytest.approx([r["total"] for r in ha], rel=1e-4)
