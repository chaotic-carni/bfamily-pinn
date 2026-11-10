"""Post-hoc measurements: trajectory and conservation measures on exact 1- and 2-peakon fields,
and run selection, row layout and the long table on fake run folders."""

from pathlib import Path

import numpy as np
import pytest
import torch
from omegaconf import OmegaConf

from bpinn.analysis.measure import FieldContext, measure, measure_context
from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.fields import peakon_field, peakon_sum_field
from bpinn.models import build_model
from bpinn.reference.rk_solver import solve_peakons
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


def case(name):
    cfg = OmegaConf.load(REPO / f"configs/case/{name}.yaml")
    batch = peakon_field_case(cfg, "cpu")
    return cfg, batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]


def two_peakon_context(n_t):
    cfg, x_min, x_max = case("peakon2_field")
    t = np.linspace(0.0, float(cfg.t_max), n_t)
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), t, b=float(cfg.b))
    return FieldContext(peakon_sum_field(t, ref.q, ref.p), cfg, n_t, x_min, x_max), ref


def test_single_peak_measures_on_the_exact_peakon(float64):
    cfg, x_min, x_max = case("peakon1_field")
    ctx = FieldContext(peakon_field(1.0, 0), cfg, 201, x_min, x_max)
    row = measure_context(ctx, [
        {"name": "peak_trajectory", "long": {"q": "q_hat", "h": "h_hat"}},
        {"name": "mean_speed", "t0": 0.5, "t1": 4.5, "column": "v_bar"},
        {"name": "mean_height", "t0": 0.5, "t1": 4.5, "column": "h_bar"},
        {"name": "height_at", "t": 0, "columns": ["h_0"]},
        {"name": "position_at", "t": "T", "columns": ["q_T"]},
        {"name": "position_error_at", "t": "T", "columns": ["dq_T"]},
        {"name": "speed_height_error", "dt": 0.1, "t0": 0.2, "t1": 4.8, "columns": ["err"]},
        "n_missing"])
    delta = (x_max - x_min) / 20000
    assert abs(row["q_T"] - 5.0) <= delta and row["dq_T"] <= delta
    assert abs(row["v_bar"] - 1.0) <= delta / 4.0
    assert 1.0 - delta <= row["h_0"] <= 1.0 and 1.0 - delta <= row["h_bar"] <= 1.0
    assert row["err"] <= delta / 0.2 + delta
    assert row["n_missing"] == 0
    long = ctx.long_frame()
    assert list(long.columns) == ["t", "q_hat", "h_hat"] and len(long) == 201
    assert np.abs(long.q_hat - long.t).max() <= delta


def test_two_peak_measures_on_the_exact_two_peakon_field(float64):
    ctx, ref = two_peakon_context(9)
    row = measure_context(ctx, [
        {"name": "peaks_trajectory", "n_peaks": 2, "long": {"q": "q{i}", "h": "h{i}"}},
        {"name": "position_at", "t": "T", "columns": ["q1_T", "q2_T"]},
        {"name": "height_at", "t": "T", "columns": ["h1_T", "h2_T"]},
        {"name": "position_error_at", "t": "T", "columns": ["dq1_T", "dq2_T"]},
        "n_missing"])
    x_min, x_max = ctx.domain
    delta = (x_max - x_min) / 40000
    assert abs(row["q1_T"] - ref.q[-1, 0]) <= delta + 1e-12 and abs(row["q2_T"] - ref.q[-1, 1]) <= delta + 1e-12
    assert max(row["dq1_T"], row["dq2_T"]) <= delta + 1e-12
    tips = (ref.p[-1][None, :] * np.exp(-np.abs(ref.q[-1][:, None] - ref.q[-1][None, :]))).sum(1)
    assert abs(row["h1_T"] - tips[0]) <= tips.max() * delta / 2 + 1e-12
    assert abs(row["h2_T"] - tips[1]) <= tips.max() * delta / 2 + 1e-12
    assert row["n_missing"] == 0
    assert list(ctx.long_frame().columns) == ["t", "q1", "q2", "h1", "h2"]


def test_n_missing_counts_only_the_window(float64):
    ctx, _ = two_peakon_context(9)                       # t = 0, 1, ..., 8
    measure_context(ctx, [{"name": "peaks_trajectory", "n_peaks": 2}])
    q, _ = ctx.traj
    q[[0, 3, 7, 8], 1] = np.nan                           # second peak missing at t = 0, 3, 7, 8
    assert measure_context(ctx, ["n_missing"]) == {"n_missing": 4}
    assert measure_context(ctx, [{"name": "n_missing", "t0": 1, "t1": 7, "times_column": "n_t"}]) == \
        {"n_missing": 2, "n_t": 7}
    assert measure_context(ctx, [{"name": "n_missing", "t0": 4, "t1": "T"}]) == {"n_missing": 2}
    assert measure_context(ctx, [{"name": "n_missing", "t0": 4, "t1": 6}]) == {"n_missing": 0}


def test_reference_trajectory_matches_the_exact_peaks(float64):
    cfg, x_min, x_max = case("peakon1_field")
    ctx = FieldContext(peakon_field(1.0, 0), cfg, 11, x_min, x_max)
    measure_context(ctx, ["reference_trajectory"])
    assert np.allclose(ctx.long["q_ref1"], ctx.t, atol=1e-10) and np.allclose(ctx.long["h_ref1"], 1.0)
    ctx, ref = two_peakon_context(9)
    measure_context(ctx, [{"name": "peaks_trajectory", "n_peaks": 2, "long": True},
                          {"name": "reference_trajectory", "long": {"q": "qr{i}", "h": "hr{i}"}}])
    long = ctx.long_frame()
    assert list(long.columns) == ["t", "q1", "q2", "h1", "h2", "qr1", "qr2", "hr1", "hr2"]
    assert np.array_equal(long[["qr1", "qr2"]].to_numpy(), ref.q)
    x_min, x_max = ctx.domain
    delta = (x_max - x_min) / 40000
    href = long[["hr1", "hr2"]].to_numpy()
    assert np.abs(long[["q1", "q2"]].to_numpy() - ref.q).max() <= delta + 1e-12
    assert np.abs(long[["h1", "h2"]].to_numpy() - href).max() <= href.max() * delta / 2 + 1e-12


@pytest.mark.parametrize("name", ["peakon1_field", "peakon2_field"])
def test_conservation_measure_on_exact_peakons(float64, name):
    # 6 times keep the kinks off the nodes of the conservation grid (see test_conservation.py)
    if name == "peakon1_field":
        cfg, x_min, x_max = case(name)
        ctx = FieldContext(peakon_field(1.0, 0), cfg, 6, x_min, x_max)
    else:
        ctx, _ = two_peakon_context(6)
    row = measure_context(ctx, [{"name": "conservation", "long": True}])
    assert abs(row["M0_rel"] - 1) < 1e-3 and abs(row["E0_rel"] - 1) < 1e-3
    assert row["M_drift"] < 2e-3 and row["E_drift"] < 2e-3
    assert list(ctx.long_frame().columns) == ["t", "M", "E"]


def fake_run(root, family, run_name, case_name, seed, folder, rel=0.5):
    run = root / family / folder
    run.mkdir(parents=True)
    torch.manual_seed(seed)
    save_checkpoint(build_model(MODEL_CFG), run)
    save_config(OmegaConf.create({"model": MODEL_CFG, "case": OmegaConf.load(REPO / f"configs/case/{case_name}.yaml")}), run)
    save_meta({"run_name": run_name, "status": "finished", "final": {"rel_l2_u": rel}}, run)
    return run


def test_measure_selection_rows_and_columns(float64, tmp_path):
    fake_run(tmp_path, "fam", "b s0", "peakon1_field", 0, "2026-01-01_00-00-00_a")
    fake_run(tmp_path, "fam", "b s0", "peakon1_field", 1, "2026-01-01_00-00-01_a", rel=0.25)  # newer wins
    fake_run(tmp_path, "fam", "a s1", "peakon1_field", 2, "2026-01-01_00-00-02_a")
    fake_run(tmp_path, "fam", "a two", "peakon2_field", 3, "2026-01-01_00-00-03_a")
    select = [{"group": "G", "family": "fam", "run_names": ["b s0", "nope"], "columns": {"seed": 0}},
              {"family": "fam", "glob": "a *", "where": {"case.id": "peakon1"}}]
    rows, long = measure(select, [{"name": "meta", "keys": {"rel": "final.rel_l2_u", "x": "final.none"}},
                                  {"name": "training_curves", "columns": ["loss_total"]}],
                         root=tmp_path)
    assert list(rows.columns) == ["group", "seed", "run_name", "run", "rel", "x"]
    assert list(rows.run_name) == ["b s0", "a s1"]
    assert rows.rel.tolist() == [0.25, 0.5] and rows.x.isna().all()
    assert rows.run.iloc[0].endswith("2026-01-01_00-00-01_a")
    assert long is not None and list(long.columns) == ["run_name", "step", "loss_total"] and len(long) == 0
    rows, _ = measure(select[::-1], [{"name": "u_at", "x": [0, 5]}], sort_by="run_name", root=tmp_path)
    assert list(rows.run_name) == ["a s1", "b s0"]
    assert {"u_0_T", "u_5_T"} <= set(rows.columns)


def test_curve_stats_and_stage_filter(float64, tmp_path):
    run = fake_run(tmp_path, "fam", "c s0", "peakon1_field", 0, "2026-01-01_00-00-00_c")
    rows = [{"step": 0, "stage": "adam", "total": 9.0, "rel_l2_u": 0.9},
            {"step": 5, "stage": "adam", "total": 8.0},
            {"step": 10, "stage": "lbfgs", "total": 3.0, "rel_l2_u": 0.2},
            {"step": 20, "stage": "lbfgs", "total": 2.0, "rel_l2_u": 0.4},
            {"step": 30, "stage": "lbfgs", "total": 1.0, "rel_l2_u": 0.3}]
    import pandas as pd
    pd.DataFrame(rows).to_csv(run / "metrics.csv", index=False)
    rows, long = measure([{"family": "fam", "run_names": ["c s0"]}], [
        {"name": "curve_stats", "column": "rel_l2_u", "stage": "lbfgs",
         "stats": {"r_first": "first", "r_end": "last", "r_max": "max", "r_min": "min", "r_mean": "mean"}},
        {"name": "curve_stats", "column": "rel_l2_u", "stats": {"r_all_max": "max", "r_all_first": "first"}},
        {"name": "curve_stats", "column": "total", "stage": "lbfgs", "stats": {"loss_end": "last"}},
        {"name": "curve_stats", "column": "nope", "stats": {"none": "last"}},
        {"name": "training_curves", "columns": ["rel_l2_u"], "dropna": "rel_l2_u", "stage": "lbfgs"}],
        root=tmp_path)
    r = rows.iloc[0]
    assert (r.r_first, r.r_end, r.r_max, r.r_min) == (0.2, 0.3, 0.4, 0.2)
    assert abs(r.r_mean - 0.3) < 1e-12
    assert (r.r_all_max, r.r_all_first) == (0.9, 0.9)
    assert r.loss_end == 1.0 and np.isnan(r.none)
    assert long.step.tolist() == [10, 20, 30]
    with pytest.raises(ValueError):
        measure([{"family": "fam", "run_names": ["c s0"]}],
                [{"name": "curve_stats", "column": "total", "stats": {"x": "median"}}], root=tmp_path)


def test_named_case_with_case_overrides(float64, tmp_path):
    fake_run(tmp_path, "fam", "d s0", "peakon1_field", 0, "2026-01-01_00-00-00_d")
    sel = [{"family": "fam", "run_names": ["d s0"]}]
    ms = [{"name": "u_at", "x": [0.0], "t": "T"}]
    plain, _ = measure(sel, ms, n_t=5, case="peakon1_field", root=tmp_path)
    over, _ = measure(sel, ms, n_t=5, case="peakon1_field", case_overrides=["t_max=2.0"], root=tmp_path)
    from bpinn.analysis.measure import RunContext
    run = tmp_path / "fam" / "2026-01-01_00-00-00_d"
    assert RunContext(run, "peakon1_field", "cpu", 5, ["t_max=2.0"]).T == 2.0
    assert RunContext(run, "peakon1_field", "cpu", 5).T == float(OmegaConf.load(REPO / "configs/case/peakon1_field.yaml").t_max)
    assert plain.u_0_T.iloc[0] != over.u_0_T.iloc[0]
