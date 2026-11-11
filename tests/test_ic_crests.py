"""IC point layouts (case key ic_points) and the measure ic_at_crests. CPU, float64."""

from pathlib import Path

import pytest
import torch
from omegaconf import OmegaConf

from bpinn.analysis.measure import measure_context, reference_context
from bpinn.data.peakon_field import peakon_field_case
from bpinn.physics.peakons import u_from_peakons

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def load(name, **extra):
    return OmegaConf.merge(OmegaConf.load(REPO / f"configs/case/{name}.yaml"), extra)


def batches_equal(a, b):
    assert set(a) == set(b)
    for k in a:
        if torch.is_tensor(a[k]):
            assert torch.equal(a[k], b[k]), k
        else:
            assert a[k] == b[k], k


@pytest.mark.parametrize("name", ["peakon2_field_nl_dense", "peakon1p2_field_nl_dense", "peakon2_field"])
def test_uniform_layout_is_the_old_batch(float64, name):
    default = peakon_field_case(load(name), "cpu")
    batches_equal(default, peakon_field_case(load(name, ic_points="uniform"), "cpu"))
    import numpy as np
    from bpinn.data.peakon_field import _domain, _reference
    cfg = load(name)
    _, _, ref = _reference(cfg, np.linspace(0.0, cfg.t_max, 41))   # the domain as the case builds it
    x_min, x_max = _domain(cfg, ref)
    assert torch.equal(default["x_ic"], torch.linspace(x_min, x_max, cfg.n_ic).reshape(-1, 1))


@pytest.mark.parametrize("name", ["peakon2_field_nl_dense_iccrest", "peakon1p2_field_nl_dense_iccrest",
                                  "peakon3_field_nl_dense_iccrest"])
def test_crest_layout(float64, name):
    cfg = load(name)
    batch = peakon_field_case(cfg, "cpu")
    x = batch["x_ic"][:, 0]
    q0 = list(cfg.q0)
    for q in q0:
        assert (x == q).sum().item() >= 1                        # every crest exactly
        near = x[(x >= q - 0.5) & (x <= q + 0.5)]
        assert len(near) >= 41
    assert len(x) == cfg.n_ic + 41 * len(q0)                     # nothing clipped on these cases
    assert torch.all(x[1:] >= x[:-1])                            # sorted
    u0 = u_from_peakons(x, torch.tensor(q0), torch.tensor(list(cfg.p0)))
    assert torch.equal(batch["u_ic"][:, 0], u0)
    uniform = peakon_field_case(load(name, ic_points="uniform"), "cpu")
    for k in batch:                                              # only the IC points change
        if k not in ("x_ic", "u_ic"):
            assert (torch.equal(batch[k], uniform[k]) if torch.is_tensor(batch[k]) else batch[k] == uniform[k]), k


def test_crest_clusters_are_clipped_and_bad_layout_raises(float64):
    cfg = load("peakon1p2_field_nl_dense", ic_points="crests", ic_crest_halfwidth=50.0)
    batch = peakon_field_case(cfg, "cpu")
    x = batch["x_ic"][:, 0]
    x_min, x_max = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    assert x.min().item() >= x_min and x.max().item() <= x_max and len(x) < cfg.n_ic + 41
    with pytest.raises(ValueError):
        peakon_field_case(load("peakon2_field_nl_dense", ic_points="nope"), "cpu")


def test_icdense_configs(float64):
    for case in ("peakon2", "peakon1p2"):
        base = OmegaConf.to_container(load(f"{case}_field_nl_dense"))
        crest = OmegaConf.to_container(load(f"{case}_field_nl_dense_iccrest"))
        dense = OmegaConf.to_container(load(f"{case}_field_nl_dense_icdense"))
        assert crest == {**base, "ic_points": "crests"}
        assert dense == {**base, "n_ic": 4000}


@pytest.mark.parametrize("name", ["peakon2_field_nl_dense", "peakon1p2_field_nl_dense"])
def test_ic_at_crests_on_the_exact_field(float64, name):
    cfg = load(name)
    ctx = reference_context(cfg, "cpu", 11)
    out = measure_context(ctx, ["ic_at_crests"])
    n = len(cfg.q0)
    assert set(out) == {f"u0hat_c{i}" for i in range(1, n + 1)} | {f"u0err_c{i}" for i in range(1, n + 1)}
    assert all(out[f"u0err_c{i}"] < 1e-12 for i in range(1, n + 1))
    if n == 2:
        assert out["u0hat_c1"] == pytest.approx(2.009157819444367, rel=1e-12)
        assert out["u0hat_c2"] == pytest.approx(0.5366312777774683, rel=1e-12)
