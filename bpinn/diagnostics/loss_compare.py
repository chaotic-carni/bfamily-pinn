r"""Loss comparison of saved networks on one case and one loss config, no training.

    python -m bpinn.diagnostics.loss_compare --case peakon1_field_hard --loss ch_field_hard \
        --group near failure_study "run a" "run b" \
        --group baseline holden_raynaud "peakon1_field_hard s0" ... --u-at-T 0 5 --out out.csv

One row per network (newest finished run folder with that run_name in the family): the loss terms
(unweighted) and weighted total of the loss config on the case batch, rel_l2_u, h1_rel_max,
peak_pos_T and $u(x,T)$ at each x of --u-at-T. Every network's hard_ic must match the case's
hard_ic. Run folders are only read. The sweep's `compare` step calls compare().

A reference group (family None; in a sweep spec {label: <name>, reference: true}) gives one row,
run_name `reference`: the exact solution of the case built from its RK reference
(bpinn/diagnostics/fields.py, peakon_reference_field), with the same columns. Its loss terms are
on the case batch; the evaluator, peak position and u(x, T) see it as a soft-IC network.
"""

import argparse
from pathlib import Path

import pandas as pd
import torch
from omegaconf import OmegaConf

from bpinn.analysis.runs import RUNS_ROOT, latest_finished, load_config, load_network
from bpinn.data.peakon_field import peakon_field_case, peakon_field_eval
from bpinn.diagnostics.fields import reference_network
from bpinn.diagnostics.loss_eval import loss_terms_of_field, peak_position
from bpinn.losses.ch_field import model_field

REPO = Path(__file__).resolve().parent.parent.parent


def case_config(case, overrides=()):
    """configs/case/<case>.yaml with Hydra-style key=value overrides (e.g. "col_seed=101") applied."""
    cfg = OmegaConf.load(REPO / "configs" / "case" / f"{case}.yaml")
    return OmegaConf.merge(cfg, OmegaConf.from_dotlist(list(overrides))) if overrides else cfg


def repo_relative(run):
    """Run folder as text, relative to the repo when it lies inside it."""
    run = Path(run)
    return str(run.relative_to(REPO) if run.is_relative_to(REPO) else run)


def u_at_time(model, batch, xs, t, name="u_{x:g}_T"):
    """{name.format(x=x): u(x, t)} for each x in xs."""
    if len(xs) == 0:
        return {}
    dev = next(model.parameters()).device
    x = torch.tensor([float(v) for v in xs], dtype=torch.float64, device=dev).reshape(-1, 1)
    with torch.no_grad():
        u = model_field(model, batch)(x, torch.full_like(x, t))[:, 0]
    return {name.format(x=v): u[i].item() for i, v in enumerate(float(v) for v in xs)}


def compare(device, case, loss, groups, u_at_T=(), root=RUNS_ROOT, case_overrides=()):
    """One row per network, see the module docstring. groups: list of (label, family, run_names);
    family None makes a reference group (run_names unused). case_overrides: key=value strings applied to the case config (e.g. "col_seed=101")."""
    torch.set_default_dtype(torch.float64)
    cfg = case_config(case, case_overrides)
    terms_cfg = OmegaConf.to_container(OmegaConf.load(REPO / "configs" / "loss" / f"{loss}.yaml").terms)
    hard = bool(cfg.get("hard_ic", False))
    batch = peakon_field_case(cfg, device)
    x_min = batch["x_shift"] - batch["x_scale"]
    x_max = batch["x_shift"] + batch["x_scale"]
    rows = []
    for group, family, names in groups:
        if family is None:
            net, ref_cfg, ref_batch = reference_network(cfg, device)
            terms = loss_terms_of_field(net.field, batch, terms_cfg)
            _, metrics = peakon_field_eval(net, ref_cfg, device)
            rows.append({
                "group": group, "run_name": "reference", "run": "",
                **terms,
                "rel_l2_u": metrics["rel_l2_u"], "h1_rel_max": metrics["h1_rel_max"],
                "peak_pos_T": peak_position(net, float(cfg.t_max), x_min, x_max, batch=ref_batch),
                **u_at_time(net, ref_batch, u_at_T, float(cfg.t_max)),
            })
            print(rows[-1])
            continue
        for name in names:
            run = latest_finished(family, name, root)
            if run is None:
                print(f"missing: {family} / {name}")
                continue
            if bool(load_config(run).case.get("hard_ic", False)) != hard:
                raise ValueError(f"{run}: hard_ic of the network does not match case {case} (hard_ic={hard})")
            model = load_network(run, device)
            terms = loss_terms_of_field(model_field(model, batch), batch, terms_cfg)
            _, metrics = peakon_field_eval(model, cfg, device)
            rows.append({
                "group": group, "run_name": name, "run": repo_relative(run),
                **terms,
                "rel_l2_u": metrics["rel_l2_u"], "h1_rel_max": metrics["h1_rel_max"],
                "peak_pos_T": peak_position(model, float(cfg.t_max), x_min, x_max, batch=batch),
                **u_at_time(model, batch, u_at_T, float(cfg.t_max)),
            })
            print(rows[-1])
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="PINN loss of saved networks on one case.")
    parser.add_argument("--case", default="peakon1_field", help="case config name")
    parser.add_argument("--loss", default="ch_field", help="loss config name (terms and weights)")
    parser.add_argument("--group", nargs="+", action="append", metavar=("LABEL", "FAMILY"),
                        required=True, help="LABEL FAMILY RUN_NAME [RUN_NAME ...], repeatable")
    parser.add_argument("--u-at-T", nargs="*", type=float, default=[],
                        help="also record u(x, T) at these x")
    parser.add_argument("--out", type=Path, required=True, help="output CSV path")
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()
    if any(len(g) < 3 for g in args.group):
        parser.error("--group needs LABEL FAMILY and at least one RUN_NAME")
    groups = [(g[0], g[1], g[2:]) for g in args.group]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df = compare(torch.device(args.device), args.case, args.loss, groups, args.u_at_T)
    df.to_csv(args.out, index=False)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
