r"""Scan of an analytic field family over a parameter grid: field-PINN loss terms and related
quantities of each field on a case's collocation batch, no training. The sweep's `scan` step.

    scan(case="peakon1_field", field="peakon_field",
         grid={"eps": [0.0, 0.1], "c": [0.0, 0.5, 1.0]},
         quantities=[{"name": "loss_terms", "terms": ["ch_pde", "ch_ic", "ch_bc"]},
                     "dense_pde", "travelling_I", {"name": "n_strip", "width": 3}])

The grid is the product of its lists, first key outermost; each grid point's values (plus `fixed`)
are passed to the field factory of the FIELDS registry by keyword. `case_overrides` (key=value strings, e.g.
["col_seed=101"]) are applied to the case config first. One row per grid point: the grid
values, then the quantity columns in order.

Quantities (a name, or a dict with `name`, its parameters and an optional `column`):
- `loss_terms`: `terms` (names, weight 1) or `loss` (a loss config name, with its weights);
  one column per term plus `total` (weighted sum).
- `dense_pde`: mean squared residual on a uniform `n_x` by `n_t` grid of the case domain.
- `travelling_I`: $I(c,\varepsilon)$ of the travelling peakon (column `I`), from params c, eps.
- `n_strip`: collocation points with $|x-q_0-ct|<$ width $\cdot\,\varepsilon$ (empty at
  $\varepsilon=0$), from params c, eps and q0 (default 0).
"""

import itertools
from pathlib import Path

import pandas as pd
import torch
from omegaconf import OmegaConf

from bpinn.data.peakon_field import peakon_field_case
from bpinn.diagnostics.fields import FIELDS
from bpinn.diagnostics.loss_compare import case_config
from bpinn.diagnostics.loss_eval import (dense_grid_pde_loss, loss_terms_of_field,
                                         travelling_residual_integral)

REPO = Path(__file__).resolve().parent.parent.parent


def _loss_terms(u, params, ctx, terms=None, loss=None):
    if loss is not None:
        cfg = OmegaConf.load(REPO / "configs" / "loss" / f"{loss}.yaml")
        terms_cfg = OmegaConf.to_container(cfg.terms)
    else:
        terms_cfg = [{"name": n, "weight": 1.0} for n in terms]
    return loss_terms_of_field(u, ctx["batch"], terms_cfg)


def _dense_pde(u, params, ctx, n_x=400, n_t=400, column="dense_pde"):
    return {column: dense_grid_pde_loss(u, ctx["x_min"], ctx["x_max"], ctx["batch"]["t_max"], n_x, n_t)}


def _travelling_I(u, params, ctx, column="I"):
    return {column: travelling_residual_integral(params["c"], params["eps"])}


def _n_strip(u, params, ctx, width, column="n_strip"):
    eps = params["eps"]
    if eps == 0:
        return {column: None}
    d = ctx["x_f"] - params.get("q0", 0.0) - params["c"] * ctx["t_f"]
    return {column: int((d.abs() < width * eps).sum())}


QUANTITIES = {"loss_terms": _loss_terms, "dense_pde": _dense_pde,
              "travelling_I": _travelling_I, "n_strip": _n_strip}


def grid_points(grid):
    """Product of the grid lists as dicts, first key outermost."""
    keys = list(grid)
    return [dict(zip(keys, values)) for values in itertools.product(*(grid[k] for k in keys))]


def scan(case, field, grid, quantities, fixed=None, device="cpu", case_overrides=()):
    torch.set_default_dtype(torch.float64)
    cfg = case_config(case, case_overrides)
    batch = peakon_field_case(cfg, device)
    ctx = {"batch": batch,
           "x_min": batch["x_shift"] - batch["x_scale"], "x_max": batch["x_shift"] + batch["x_scale"],
           "x_f": batch["x_f"].detach(), "t_f": batch["t_f"].detach()}
    factory = FIELDS.get(field)
    rows = []
    for point in grid_points(grid):
        params = {**(fixed or {}), **point}
        u = factory(**params)
        row = dict(point)
        for q in quantities:
            q = {"name": q} if isinstance(q, str) else dict(q)
            row.update(QUANTITIES[q.pop("name")](u, params, ctx, **q))
        rows.append(row)
        print(row)
    return pd.DataFrame(rows)
