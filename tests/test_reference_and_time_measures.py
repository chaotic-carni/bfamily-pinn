"""The exact reference field (compare reference group, measure reference entries), the
time-resolved measures error_vs_time, nonlocal_residual_vs_time and drift_rate, and the case
configs with other peakon data."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.analysis.measure import FieldContext, measure, measure_context, reference_context
from bpinn.data.peakon_field import peakon_field_case, peakon_field_eval
from bpinn.diagnostics.fields import peakon_field, reference_network
from bpinn.losses.ch_field import ch_nonlocal_of_field, ch_nonlocal_residual
from bpinn.models import build_model
from bpinn.physics.peakons import peakon_rhs
from bpinn.reference.rk_solver import solve_peakons

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def case(name):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    batch = peakon_field_case(cfg, "cpu")
    return cfg, batch, batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]


def exact_two_peakon_value(batch):
    """ch_nonlocal of the exact two-peakon field as built in test_nonlocal.test_exact_two_peakons."""
    times = batch["nl_t"][:, 0].numpy()
    order = np.argsort(times)
    ref = solve_peakons(np.array([0.0, 4.0]), np.array([2.0, 0.5]), np.concatenate([[0.0], times[order]]), b=2.0)
    values = []
    for k, i in enumerate(order):
        q, p, tk = torch.tensor(ref.q[k + 1]), torch.tensor(ref.p[k + 1]), float(times[i])
        q_dot, p_dot = peakon_rhs(q, p)

        def u(x, t, q=q, p=p, q_dot=q_dot, p_dot=p_dot, tk=tk):
            qt, pt = q + q_dot * (t - tk), p + p_dot * (t - tk)
            return (pt * torch.exp(-(x - qt).abs())).sum(1, keepdim=True)

        r = ch_nonlocal_residual(u, dict(batch, nl_t=torch.tensor([[tk]])))
        values.append((r ** 2).mean().item())
    return float(np.mean(values))


def test_compare_reference_group_is_the_exact_two_peakon(float64, tmp_path):
    from bpinn.sweep import execute
    step = {"type": "compare", "name": "c", "out": "c.csv", "case": "peakon2_field_nl", "loss": "ch_nonlocal",
            "groups": [{"label": "exact", "reference": True}], "device": "cpu"}
    execute({}, step, tmp_path / "results", tmp_path)
    df = pd.read_csv(tmp_path / "results" / "c.csv")
    assert len(df) == 1 and df.run_name[0] == "reference" and df.group[0] == "exact"
    _, batch, _, _ = case("peakon2_field_nl")
    expected = exact_two_peakon_value(batch)
    assert df.ch_nonlocal[0] == pytest.approx(expected, rel=1e-12)
    assert df.ch_ic[0] == 0.0
    assert df.rel_l2_u[0] < 1e-12
    assert set(df.columns) >= {"ch_nonlocal", "ch_ic", "ch_bc", "total", "rel_l2_u", "h1_rel_max", "peak_pos_T"}


def test_reference_field_ignores_hard_ic_of_the_case(float64):
    cfg = OmegaConf.load(REPO / "configs/case/peakon1_field_nl_hard.yaml")
    net, ref_cfg, batch = reference_network(cfg, "cpu")
    assert ref_cfg.hard_ic is False and batch["hard_ic"] is False
    _, metrics = peakon_field_eval(net, ref_cfg, "cpu")
    assert metrics["rel_l2_u"] < 1e-12


def test_error_vs_time_is_zero_on_the_reference(float64):
    cfg, _, _, _ = case("peakon1_field_nl")
    ctx = reference_context(cfg, "cpu", int(cfg.n_eval))
    out = measure_context(ctx, [{"name": "error_vs_time", "at": [1, 2]}])
    assert set(out) == {"err_t1", "err_t2"}
    assert np.abs(ctx.long["err_t"]).max() < 1e-12


def test_error_vs_time_reproduces_rel_l2_u(float64):
    cfg, batch, x_min, x_max = case("peakon2_field")
    cfg.n_eval = 41
    torch.manual_seed(3)
    model = build_model(OmegaConf.load(REPO / "configs/model/field_mlp.yaml"))
    ctx = FieldContext(model, cfg, int(cfg.n_eval), x_min, x_max, batch=batch)
    measure_context(ctx, ["error_vs_time"])
    from bpinn.data.peakon_field import eval_x_grid
    from bpinn.physics.peakons import u_from_peakons
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), ctx.t, b=2.0)
    u_ref = u_from_peakons(torch.from_numpy(eval_x_grid(cfg)), torch.from_numpy(ref.q), torch.from_numpy(ref.p))
    norms_sq = (torch.linalg.norm(u_ref, dim=1) ** 2).numpy()
    combined = np.sqrt((ctx.long["err_t"] ** 2 * norms_sq).sum() / norms_sq.sum())
    _, metrics = peakon_field_eval(model, cfg, "cpu")
    assert combined == pytest.approx(metrics["rel_l2_u"], rel=1e-10)


def test_nonlocal_residual_vs_time_exact_and_wrong_speed(float64):
    cfg, batch, x_min, x_max = case("peakon1_field_nl")
    exact = FieldContext(peakon_field(1.0, 0.0), cfg, 11, x_min, x_max, batch=batch)
    out = measure_context(exact, ["nonlocal_residual_vs_time"])
    assert (exact.long["R2_t"] < 1e-5).all()
    assert out["R2_train"] == pytest.approx(ch_nonlocal_of_field(peakon_field(1.0, 0.0), batch).item(), rel=1e-12)
    assert out["R2_dense"] == pytest.approx(exact.long["R2_t"].mean(), rel=1e-12)
    assert out["R2_ratio"] == pytest.approx(out["R2_dense"] / out["R2_train"], rel=1e-12)
    wrong = FieldContext(peakon_field(1.5, 0.0), cfg, 11, x_min, x_max, batch=batch)
    measure_context(wrong, ["nonlocal_residual_vs_time"])
    k = wrong.index(2.0)
    assert wrong.t[k] == pytest.approx(2.0)
    length = (batch["nl_x"][-1] - batch["nl_x"][0]).item()
    assert wrong.long["R2_t"][k] * length == pytest.approx(0.25, rel=0.02)
    # another n_t than the grid: a separate long table with its own times
    other = FieldContext(peakon_field(1.0, 0.0), cfg, 11, x_min, x_max, batch=batch)
    measure_context(other, [{"name": "nonlocal_residual_vs_time", "n_t": 6}])
    assert "R2_t" not in other.long and list(other.long_tables[0].t) == list(np.linspace(0, 5, 6))


def test_drift_rate_on_a_linear_quantity():
    cfg = OmegaConf.create({"t_max": 8.0})
    ctx = FieldContext(None, cfg, 81, -1.0, 1.0)
    with pytest.raises(ValueError):
        measure_context(ctx, [{"name": "drift_rate", "windows": {"r": [0, 1]}}])
    ctx.conserved = {"E": 8.0 - 0.09 * ctx.t, "M": 3.0 + 0.5 * ctx.t}
    out = measure_context(ctx, [{"name": "drift_rate", "windows": {"E_all": [0.5, 8], "E_coll": [2.5, 4]}},
                                {"name": "drift_rate", "quantity": "M", "windows": {"M_all": [0, 8]}}])
    assert out["E_all"] == pytest.approx(0.09, rel=1e-12)
    assert out["E_coll"] == pytest.approx(0.09, rel=1e-12)
    assert out["M_all"] == pytest.approx(-0.5, rel=1e-12)


def test_measure_reference_entry(float64, tmp_path):
    select = [{"reference": True, "group": "exact", "case": "peakon1_field_nl", "columns": {"label": "ref"}},
              {"reference": True, "group": "exact-c101", "case": "peakon1_field_nl",
               "case_overrides": ["col_seed=101"]}]
    rows, long = measure(select, [{"name": "conservation", "long": True},
                                  {"name": "drift_rate", "windows": {"E_rate": [0.5, 5]}},
                                  {"name": "loss_terms", "terms": ["ch_nonlocal"]},
                                  {"name": "meta", "keys": {"wall_s": "wall_s"}}],
                         n_t=6, device="cpu", root=tmp_path)
    assert list(rows.run_name) == ["reference", "reference"] and list(rows.run) == ["", ""]
    assert rows.E0_rel[0] == pytest.approx(1.0, abs=1e-3) and abs(rows.E_rate[0]) < 1e-3
    assert rows.ch_nonlocal[0] < 1e-5 and rows.ch_nonlocal[0] != rows.ch_nonlocal[1]
    assert np.isnan(rows.wall_s[0]) and len(long) == 12
    with pytest.raises(ValueError):
        measure([{"reference": True}], ["conservation"], n_t=3, device="cpu", root=tmp_path)


@pytest.mark.parametrize("name, parent, changed", [
    ("peakon2sep_field_nl", "peakon2_field_nl", {"id": "peakon2sep", "p0": [0.5, 2.0]}),
    ("peakon1p2_field_nl", "peakon1_field_nl", {"id": "peakon1p2", "p0": [2.0], "t_max": 5.0}),
    ("peakon1T8_field_nl", "peakon1_field_nl", {"id": "peakon1T8", "p0": [1.0], "t_max": 8.0}),
    ("peakon3_field_nl_dense_iccrest", "peakon2_field_nl_dense_iccrest",
     {"id": "peakon3", "n_peakons": 3, "q0": [0.0, 3.0, 6.0], "p0": [2.0, 1.0, 0.5]}),
])
def test_new_peakon_cases(float64, name, parent, changed):
    new = OmegaConf.to_container(OmegaConf.load(REPO / f"configs/case/{name}.yaml"))
    old = OmegaConf.to_container(OmegaConf.load(REPO / f"configs/case/{parent}.yaml"))
    assert {k: v for k, v in new.items() if k not in changed} == {k: v for k, v in old.items() if k not in changed}
    assert {k: new[k] for k in changed} == changed
    cfg, batch, _, _ = case(name)
    t = np.linspace(0.0, float(cfg.t_max), 801)
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), t, b=float(cfg.b))
    assert ref.success
    if ref.q.shape[1] == 2:
        assert (ref.q[:, 1] - ref.q[:, 0]).min() >= 4.0 - 1e-12
    net, _, _ = reference_network(cfg, "cpu")
    assert ch_nonlocal_of_field(net.field, batch).item() < 1e-5
