r"""Loss comparison of saved networks on one case and one loss config, no training.

Default (E01 T3a): the standard soft-IC PINN loss of networks fitted to the truth
(E01-T2-soft) against the trained soft-IC baselines (holden_raynaud, peakon1_field s0..s4):

    python -m bpinn.diagnostics.t3a_loss_comparison

writes experiments/E01_ch_peakon/results/t3a_loss_comparison.csv. Other cases, loss configs and
groups by option, e.g. (E02 T4a)

    python -m bpinn.diagnostics.t3a_loss_comparison --case peakon1_field_hard --loss ch_field_hard \
        --group T2-hard failure_study "E01-T2-hard s0" "E01-T2-hard s1" "E01-T2-hard s2" \
        --group baseline-hard holden_raynaud "peakon1_field_hard s0" ... --u-at-T 0 5 --out t4a.csv

Every network's hard_ic must match the case's hard_ic. Run folders are only read.
"""

import argparse
from pathlib import Path

import pandas as pd
import torch
from omegaconf import OmegaConf

from bpinn.analysis.runs import load_config, load_meta, run_folders
from bpinn.data.peakon_field import peakon_field_case, peakon_field_eval
from bpinn.diagnostics.loss_eval import loss_terms_of_field, peak_position
from bpinn.losses.ch_field import model_field
from bpinn.models import build_model

REPO = Path(__file__).resolve().parent.parent.parent
RESULTS = REPO / "experiments" / "E01_ch_peakon" / "results"
GROUPS = [("T2-soft", "failure_study", [f"E01-T2-soft s{k}" for k in range(3)]),
          ("baseline", "holden_raynaud", [f"peakon1_field s{k}" for k in range(5)])]


def latest_finished(family, run_name):
    """Newest finished, non-archived run folder of a family with this run_name, or None."""
    found = [r for r in run_folders(family)
             if load_meta(r).get("run_name") == run_name and load_meta(r).get("status") == "finished"]
    return found[-1] if found else None


def load_network(run, device):
    model = build_model(load_config(run).model).to(device)
    model.load_state_dict(torch.load(Path(run) / "checkpoint.pt", map_location=device))
    return model


def u_at_time(model, batch, xs, t):
    """{"u_{x}_T": u(x, t)} for each x in xs."""
    if len(xs) == 0:
        return {}
    dev = next(model.parameters()).device
    x = torch.tensor([float(v) for v in xs], dtype=torch.float64, device=dev).reshape(-1, 1)
    with torch.no_grad():
        u = model_field(model, batch)(x, torch.full_like(x, t))[:, 0]
    return {f"u_{v:g}_T": u[i].item() for i, v in enumerate(float(v) for v in xs)}


def compare(device, case="peakon1_field", loss="ch_field", groups=GROUPS, u_at_T=()):
    """One row per network: loss terms (unweighted) and weighted total of the loss config on the
    case batch, rel_l2_u, h1_rel_max, peak_pos_T, and u(x, T) at each x of u_at_T (columns u_{x}_T)."""
    torch.set_default_dtype(torch.float64)
    cfg = OmegaConf.load(REPO / "configs" / "case" / f"{case}.yaml")
    terms_cfg = OmegaConf.to_container(OmegaConf.load(REPO / "configs" / "loss" / f"{loss}.yaml").terms)
    hard = bool(cfg.get("hard_ic", False))
    batch = peakon_field_case(cfg, device)
    x_min = batch["x_shift"] - batch["x_scale"]
    x_max = batch["x_shift"] + batch["x_scale"]
    rows = []
    for group, family, names in groups:
        for name in names:
            run = latest_finished(family, name)
            if run is None:
                print(f"missing: {family} / {name}")
                continue
            if bool(load_config(run).case.get("hard_ic", False)) != hard:
                raise ValueError(f"{run}: hard_ic of the network does not match case {case} (hard_ic={hard})")
            model = load_network(run, device)
            terms = loss_terms_of_field(model_field(model, batch), batch, terms_cfg)
            _, metrics = peakon_field_eval(model, cfg, device)
            rows.append({
                "group": group, "run_name": name, "run": str(Path(run).relative_to(REPO) if Path(run).is_relative_to(REPO) else run),
                **terms,
                "rel_l2_u": metrics["rel_l2_u"], "h1_rel_max": metrics["h1_rel_max"],
                "peak_pos_T": peak_position(model, float(cfg.t_max), x_min, x_max, batch=batch),
                **u_at_time(model, batch, u_at_T, float(cfg.t_max)),
            })
            print(rows[-1])
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="E01 T3a: PINN loss of near-true vs PINN networks.")
    parser.add_argument("--case", default="peakon1_field", help="case config name")
    parser.add_argument("--loss", default="ch_field", help="loss config name (terms and weights)")
    parser.add_argument("--group", nargs="+", action="append", metavar=("LABEL", "FAMILY"),
                        help="LABEL FAMILY RUN_NAME [RUN_NAME ...], repeatable")
    parser.add_argument("--u-at-T", nargs="*", type=float, default=[],
                        help="also record u(x, T) at these x")
    parser.add_argument("--out", type=Path, default=RESULTS / "t3a_loss_comparison.csv",
                        help="output CSV path")
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()
    groups = GROUPS
    if args.group:
        if any(len(g) < 3 for g in args.group):
            parser.error("--group needs LABEL FAMILY and at least one RUN_NAME")
        groups = [(g[0], g[1], g[2:]) for g in args.group]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df = compare(torch.device(args.device), args.case, args.loss, groups, args.u_at_T)
    df.to_csv(args.out, index=False)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
