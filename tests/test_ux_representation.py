"""The u_x representation (case field_rep: ux) and the measures ux_reconstruction, right_end and
crest_sharpness. CPU, float64, small sizes."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.analysis.measure import FieldContext, measure_context, reference_context
from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.fields import FieldNetwork, gaussian_field
from bpinn.diagnostics.loss_eval import loss_terms_of_field
from bpinn.losses.ch_field import (ch_nonlocal_of_field, ch_nonlocal_residual, field_u, field_u_grid, model_field, ut_network,
                                   ux_nodes)
from bpinn.models import build_model

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def base_cfg(**extra):
    cfg = OmegaConf.load(REPO / "configs/case/peakon1_field_nl.yaml")   # T = 5, domain [-8, 13]
    return OmegaConf.merge(cfg, {"nl_nx": 201, **extra})


def ux_case(nq, **extra):
    return base_cfg(field_rep="ux", ux_nq=nq, **extra)


def random_net(seed=0):
    torch.manual_seed(seed)
    return build_model(OmegaConf.load(REPO / "configs/model/field_mlp.yaml"))


def g(x, t):
    return torch.exp(-((x - t) ** 2))


def w_gauss(x, t):
    r"""$\partial_x e^{-(x-t)^2}$"""
    return -2 * (x - t) * torch.exp(-((x - t) ** 2))


def domain(batch):
    return batch["ux_x_min"], batch["ux_x_max"]


def test_left_end_is_exactly_zero(float64):
    batch = peakon_field_case(ux_case(400), "cpu")
    t = torch.linspace(0.0, 5.0, 37).reshape(-1, 1)
    x = torch.full_like(t, domain(batch)[0])
    assert torch.equal(field_u(random_net(), x, t, batch), torch.zeros_like(t))
    xb = batch["x_bc"][:len(batch["x_bc"]) // 2]                     # the left boundary points
    assert torch.equal(field_u(random_net(), xb, batch["t_bc"][:len(xb)], batch), torch.zeros_like(xb))


def test_rebuilds_a_smooth_field_to_second_order(float64):
    errs = {}
    for nq in (600, 1200):
        batch = peakon_field_case(ux_case(nq), "cpu")
        a, b = domain(batch)
        gen = torch.Generator().manual_seed(3)
        x = (a + (b - a) * torch.rand(4000, 1, generator=gen))
        t = 5.0 * torch.rand(4000, 1, generator=gen)
        with torch.no_grad():
            u = field_u(FieldNetwork(w_gauss, batch), x, t, batch)
        errs[nq] = (u - g(x, t)).abs().max().item()
    assert errs[1200] < 1e-4
    assert 3.5 < errs[600] / errs[1200] < 4.5                          # second order


def test_ux_at_the_nodes_is_the_network(float64):
    batch = peakon_field_case(ux_case(400), "cpu")
    net = random_net(1)
    y = ux_nodes(batch, torch.float64, "cpu")
    x = y[::7].repeat(3).reshape(-1, 1).clone().requires_grad_(True)
    t = torch.tensor([0.0, 1.3, 5.0]).repeat_interleave(len(y[::7])).reshape(-1, 1)
    u = field_u(net, x, t, batch)
    u_x = torch.autograd.grad(u.sum(), x)[0]
    w = ut_network(net, x.detach(), t, batch)
    assert (u_x - w).abs().max().item() < 1e-12


def test_grouped_evaluation_equals_per_point(float64):
    batch = peakon_field_case(ux_case(200), "cpu")
    net = random_net(2)
    a, b = domain(batch)
    gen = torch.Generator().manual_seed(4)
    y = ux_nodes(batch, torch.float64, "cpu")
    xs = torch.cat([a + (b - a) * torch.rand(30, generator=gen), y[[0, 5, 100, 200]]])
    ts = torch.tensor([0.0, 0.7, 2.5, 5.0])
    x0 = xs.repeat(len(ts)).reshape(-1, 1)
    t0 = ts.repeat_interleave(len(xs)).reshape(-1, 1)

    def values(x, t):
        x, t = x.clone().requires_grad_(True), t.clone().requires_grad_(True)
        u = field_u(net, x, t, batch)
        u_x, u_t = torch.autograd.grad(u.sum(), (x, t))
        return torch.cat([u, u_x, u_t], 1).detach()

    grouped = values(x0, t0)
    single = torch.cat([values(x0[i:i + 1], t0[i:i + 1]) for i in range(len(x0))])
    assert (grouped - single).abs().max().item() < 1e-12
    with torch.no_grad():
        nograd = field_u(net, x0, t0, batch)
    assert (nograd[:, 0] - grouped[:, 0]).abs().max().item() < 1e-12
    u, u_x = field_u_grid(net, xs, ts, batch, with_ux=True, chunk=500)   # several time chunks
    assert (u.reshape(-1) - grouped[:, 0]).abs().max().item() < 1e-12
    assert (u_x.reshape(-1) - grouped[:, 1]).abs().max().item() < 1e-12


def test_nonlocal_loss_of_the_rebuilt_smooth_field(float64):
    batch_u = peakon_field_case(base_cfg(), "cpu")
    batch = peakon_field_case(ux_case(1200), "cpu")
    field = model_field(FieldNetwork(w_gauss, batch), batch)
    nt, nx = batch["nl_t"].shape[0], batch["nl_x"].shape[0]
    x = batch["nl_x"].reshape(1, nx).expand(nt, nx).reshape(-1, 1)
    t = batch["nl_t"].reshape(nt, 1).expand(nt, nx).reshape(-1, 1)
    with torch.no_grad():
        e_u = (field(x, t) - g(x, t)).abs().max().item()                # reconstruction error on the grid
    dR = (ch_nonlocal_residual(field, batch) - ch_nonlocal_residual(g, batch_u)).abs().max().item()
    assert e_u < 1e-4 and dR < 3 * e_u
    own = ch_nonlocal_of_field(g, batch_u).item()
    rebuilt = ch_nonlocal_of_field(field, batch).item()
    assert abs(rebuilt - own) <= 2 * own ** 0.5 * dR + dR ** 2
    chunked = dict(batch, nl_chunk=3000)                                 # nonlocal_fields by time chunks
    value = ch_nonlocal_of_field(model_field(FieldNetwork(w_gauss, batch), chunked), chunked).item()
    assert value == pytest.approx(rebuilt, rel=1e-12)


def test_loss_terms_of_a_ux_network(float64):
    batch = peakon_field_case(ux_case(200, n_f=30), "cpu")
    net = random_net(3)
    terms = [{"name": n, "weight": 1.0} for n in ("ch_pde", "ch_ic", "ch_bc")]
    out = loss_terms_of_field(model_field(net, batch), batch, terms)
    from bpinn.losses.ch_field import ch_pde_of_field
    assert out["ch_pde"] == pytest.approx(ch_pde_of_field(model_field(net, batch), batch).item(), rel=1e-12)


def test_ux_reconstruction_of_a_smooth_field(float64):
    cfg = base_cfg(n_eval=41)
    batch = peakon_field_case(cfg, "cpu")
    a, b = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    ctx = FieldContext(FieldNetwork(gaussian_field(), batch), cfg, 11, a, b, batch=batch)
    out = measure_context(ctx, [{"name": "ux_reconstruction", "nq": [300, 1200]}])
    assert out["rec_rel_l2_nq1200"] < 1e-4 and out["rec_rel_l2_nq300"] > out["rec_rel_l2_nq1200"]
    ux_batch = peakon_field_case(ux_case(400), "cpu")
    with pytest.raises(ValueError):
        measure_context(FieldContext(random_net(), cfg, 11, a, b, batch=ux_batch),
                        [{"name": "ux_reconstruction", "nq": [400]}])


def test_ux_reconstruction_and_right_end_of_the_exact_two_peakon_field(float64):
    cfg = OmegaConf.merge(OmegaConf.load(REPO / "configs/case/peakon2_field_nl_dense_iccrest.yaml"),
                          {"n_eval": 21})
    ctx = reference_context(cfg, "cpu", 21)
    out = measure_context(ctx, [{"name": "ux_reconstruction", "nq": [1200, 4800]}, "right_end"])
    # u_x jumps at the crests, so the trapezoid rule is first order there: a reference row works,
    # with an error that shrinks with the step
    assert 0 < out["rec_rel_l2_nq4800"] < out["rec_rel_l2_nq1200"] < 0.1
    assert 0 < out["right_end"] < 0.01


def test_crest_sharpness_of_the_exact_field(float64):
    delta = 0.05
    cfg = OmegaConf.load(REPO / "configs/case/peakon2_field_nl_dense_iccrest.yaml")
    ctx = reference_context(cfg, "cpu", 41)
    out = measure_context(ctx, [{"name": "peaks_trajectory", "n_peaks": 2, "n": 20001, "min_height": 0.05},
                                {"name": "crest_sharpness", "delta": delta}])
    ratio = ctx.long["jump_ratio"]
    ok = ~np.isnan(ratio)
    assert out["jump_ratio_n"] > 30
    # within the delta effect: e^{-delta} from the crest itself, the other crest's smooth slope
    assert np.all(ratio[ok] < 1.0) and np.all(ratio[ok] > np.exp(-delta) - 0.02)
    assert abs(out["jump_ratio_mean"] - np.exp(-delta)) < 0.01
    for i in (1, 2):
        j, e = ctx.long[f"jump{i}"], ctx.long[f"jump{i}_ex"]
        good = ~np.isnan(j)
        assert np.all(np.abs(j[good] / e[good] - np.exp(-delta)) < 0.03)
    with pytest.raises(ValueError, match="trajectory"):
        measure_context(reference_context(cfg, "cpu", 5), ["crest_sharpness"])


def test_crest_sharpness_runs_on_a_ux_network(float64):
    cfg = ux_case(200)
    batch = peakon_field_case(cfg, "cpu")
    ctx = FieldContext(random_net(4), cfg, 6, *domain(batch), batch=batch)
    ctx.traj = (np.full((6, 1), 2.0), np.ones((6, 1)))
    out = measure_context(ctx, ["crest_sharpness", "right_end"])
    assert np.isfinite(out["jump_ratio_mean"]) and out["jump_ratio_n"] == 5   # t = 1..5 of 0..5
    assert np.isfinite(out["right_end"])


def test_case_checks_and_defaults(float64):
    with pytest.raises(ValueError, match="multiple"):
        peakon_field_case(ux_case(300), "cpu")                               # nl_nx - 1 = 200
    with pytest.raises(ValueError, match="hard_ic"):
        peakon_field_case(ux_case(400, hard_ic=True), "cpu")
    with pytest.raises(ValueError, match="u, ut or ux"):
        peakon_field_case(base_cfg(field_rep="v"), "cpu")
    peakon_field_case(ux_case(300, nl_nt=0), "cpu")                          # no nonlocal grid: no rule
    plain = peakon_field_case(base_cfg(), "cpu")
    assert "field_rep" not in plain and "ux_nq" not in plain


def test_e12_case_configs():
    for name in ("peakon2_field_nl_dense_iccrest", "peakon1p2_field_nl_dense_iccrest"):
        u = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
        ux = OmegaConf.load(REPO / f"configs/case/{name}_ux.yaml")
        assert ux.field_rep == "ux" and ux.ux_nq % (ux.nl_nx - 1) == 0
        rest = {k: v for k, v in OmegaConf.to_container(ux).items() if k not in ("field_rep", "ux_nq")}
        assert rest == OmegaConf.to_container(u)


def test_a_ux_run_and_its_measures_end_to_end(tmp_path):
    """A small ux run through the sweep (mixed precision, the peakon_fast L-BFGS options, two-pass
    gradient), then the E12 measurements on it."""
    import pandas as pd
    import yaml

    from bpinn.sweep import Sweep

    common = ["family=sandbox", "device=cpu", "tracking.mlflow=false", "dtype=float64", "precision=mixed",
              "case=peakon1_field_nl", "loss=ch_nonlocal", "model=field_mlp", "optim=peakon_fast",
              "optim.stages.0.iters=6", "optim.stages.1.iters=3", "optim.stages.1.max_iter=3",
              "case.nl_nt=4", "case.nl_nx=41", "case.n_eval=11", "case.n_x=50", "case.n_ic=20",
              "case.n_bc=10", "case.n_h1=200", "case.n_f=20", "++case.field_rep=ux", "++case.ux_nq=80",
              "++case.nl_chunk=200", "log_every=1", "eval_every=3"]
    measures = [{"name": "evaluator", "keys": ["rel_l2_u", "h1_rel_max"]},
                {"name": "loss_terms", "loss": "ch_field", "total": True},
                {"name": "loss_terms", "terms": ["ch_nonlocal"]},
                {"name": "peak_trajectory", "long": {"q": "q_hat", "h": "h_hat"}},
                {"name": "height_at", "t": 0, "columns": ["h_0"]},
                "ic_at_crests", {"name": "conservation", "long": True},
                {"name": "error_vs_time", "at": [1, 5]}, {"name": "nonlocal_residual_vs_time", "n_t": 11},
                "right_end", "crest_sharpness"]
    steps = [{"type": "run", "run_name": "x", "overrides": ["seed=0"]},
             {"type": "measure", "name": "m", "out": "m.csv", "long_out": "m_long.csv", "n_t": 11,
              "select": [{"family": "sandbox", "run_names": ["x"]}], "measures": measures}]
    spec = tmp_path / "spec.yaml"
    spec.write_text(yaml.safe_dump({"name": "T", "common": common, "commit": False, "steps": steps}))
    sweep = Sweep(spec, jobs=1, out=tmp_path / "out", runs_root=tmp_path / "runs")
    assert sweep.run() == {"x": "DONE", "m": "DONE"}
    row = pd.read_csv(tmp_path / "out/results/m.csv").iloc[0]
    for col in ("rel_l2_u", "ch_pde", "ch_nonlocal", "right_end", "jump_ratio_mean", "E_drift", "R2_dense"):
        assert np.isfinite(row[col]), col
    long = pd.read_csv(tmp_path / "out/results/m_long.csv")
    assert {"jump1", "jump1_ex", "jump_ratio", "E", "err_t"} <= set(long.columns)
