r"""E01 T3a: the standard soft-IC PINN loss of networks fitted to the truth (E01-T2-soft)
against the trained soft-IC baselines (holden_raynaud, peakon1_field s0..s4), no training.

    python -m bpinn.diagnostics.t3a_loss_comparison

Writes t3a_loss_comparison.csv to experiments/E01_ch_peakon/results/. Run folders are only read.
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
TERMS = [{"name": n, "weight": 1.0} for n in ("ch_pde", "ch_ic", "ch_bc")]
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


def compare(device):
    torch.set_default_dtype(torch.float64)
    cfg = OmegaConf.load(REPO / "configs" / "case" / "peakon1_field.yaml")
    batch = peakon_field_case(cfg, device)
    x_min = batch["x_shift"] - batch["x_scale"]
    x_max = batch["x_shift"] + batch["x_scale"]
    rows = []
    for group, family, names in GROUPS:
        for name in names:
            run = latest_finished(family, name)
            if run is None:
                print(f"missing: {family} / {name}")
                continue
            if load_config(run).case.get("hard_ic", False):
                raise ValueError(f"{run} is a hard-IC run; T3a needs soft-IC networks")
            model = load_network(run, device)
            terms = loss_terms_of_field(model_field(model, batch), batch, TERMS)
            _, metrics = peakon_field_eval(model, cfg, device)
            rows.append({
                "group": group, "run_name": name, "run": str(Path(run).relative_to(REPO)),
                **terms,
                "rel_l2_u": metrics["rel_l2_u"], "h1_rel_max": metrics["h1_rel_max"],
                "peak_pos_T": peak_position(model, float(cfg.t_max), x_min, x_max, batch=batch),
            })
            print(rows[-1])
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="E01 T3a: PINN loss of near-true vs PINN networks.")
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    df = compare(torch.device(args.device))
    df.to_csv(args.out / "t3a_loss_comparison.csv", index=False)
    print(f"wrote {args.out / 't3a_loss_comparison.csv'}")


if __name__ == "__main__":
    main()
