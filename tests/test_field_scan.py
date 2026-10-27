"""Field scan: grid order, columns and values against the loss functions called directly."""

from pathlib import Path

import pytest
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.field_scan import scan
from bpinn.diagnostics.fields import FIELDS, peakon_field
from bpinn.diagnostics.loss_eval import dense_grid_pde_loss, loss_terms_of_field, travelling_residual_integral

REPO = Path(__file__).resolve().parent.parent
TERMS = [{"name": n, "weight": 1.0} for n in ("ch_pde", "ch_ic", "ch_bc")]


@pytest.fixture
def float64():
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    yield
    torch.set_default_dtype(old)


def test_fields_registry():
    assert FIELDS.names() == ["gaussian_field", "peakon_field", "peakon_sum_field"]


def test_scan_matches_direct_evaluation(float64):
    df = scan("peakon1_field", "peakon_field", {"eps": [0.0, 0.3], "c": [0.5, 1.0]},
              [{"name": "loss_terms", "terms": ["ch_pde", "ch_ic", "ch_bc"]}, "dense_pde", "travelling_I",
               {"name": "n_strip", "width": 3}])
    assert list(df.columns) == ["eps", "c", "ch_pde", "ch_ic", "ch_bc", "total", "dense_pde", "I", "n_strip"]
    assert df[["eps", "c"]].values.tolist() == [[0.0, 0.5], [0.0, 1.0], [0.3, 0.5], [0.3, 1.0]]
    batch = peakon_field_case(OmegaConf.load(REPO / "configs/case/peakon1_field.yaml"), "cpu")
    x_min, x_max = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    row = df.iloc[3]
    u = peakon_field(1.0, 0.3)
    terms = loss_terms_of_field(u, batch, TERMS)
    assert row.ch_pde == terms["ch_pde"] and row.total == terms["total"]
    assert row.dense_pde == dense_grid_pde_loss(u, x_min, x_max, batch["t_max"])
    assert row.I == travelling_residual_integral(1.0, 0.3)
    x_f, t_f = batch["x_f"].detach(), batch["t_f"].detach()
    assert row.n_strip == int(((x_f - t_f).abs() < 0.9).sum())
    assert df.n_strip.iloc[:2].isna().all()
