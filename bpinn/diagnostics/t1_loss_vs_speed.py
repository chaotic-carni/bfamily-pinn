r"""E01 T1: the field-PINN loss of the travelling field $u_{c,\varepsilon}$ as a function of the
speed $c$, no training.

    python -m bpinn.diagnostics.t1_loss_vs_speed

Writes t1_loss_vs_speed.csv and t1_loss_vs_speed.png to experiments/E01_ch_peakon/results/.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from omegaconf import OmegaConf  # noqa: E402

from bpinn.data.peakon_field import peakon_field_case  # noqa: E402
from bpinn.diagnostics.fields import peakon_field  # noqa: E402
from bpinn.diagnostics.loss_eval import (dense_grid_pde_loss, loss_terms_of_field,  # noqa: E402
                                         travelling_residual_integral)

REPO = Path(__file__).resolve().parent.parent.parent
RESULTS = REPO / "experiments" / "E01_ch_peakon" / "results"
SPEEDS = [round(0.1 * k, 10) for k in range(21)]
EPSILONS = [0.0, 0.3, 0.1, 0.03, 0.01]
TERMS = [{"name": n, "weight": 1.0} for n in ("ch_pde", "ch_ic", "ch_bc")]


def loss_vs_speed():
    torch.set_default_dtype(torch.float64)
    cfg = OmegaConf.load(REPO / "configs" / "case" / "peakon1_field.yaml")
    batch = peakon_field_case(cfg, "cpu")
    x_min = batch["x_shift"] - batch["x_scale"]
    x_max = batch["x_shift"] + batch["x_scale"]
    x_f, t_f = batch["x_f"].detach(), batch["t_f"].detach()
    rows = []
    for eps in EPSILONS:
        for c in SPEEDS:
            u = peakon_field(c, eps)
            terms = loss_terms_of_field(u, batch, TERMS)
            n_strip = int(((x_f - c * t_f).abs() < 3 * eps).sum()) if eps > 0 else None
            rows.append({
                "eps": eps, "c": c, **terms,
                "dense_pde": dense_grid_pde_loss(u, x_min, x_max, batch["t_max"]),
                "I": travelling_residual_integral(c, eps),
                "n_strip": n_strip,
            })
            print(rows[-1])
    return pd.DataFrame(rows)


def plot(df, path):
    fig, axes = plt.subplots(1, len(EPSILONS), figsize=(3.4 * len(EPSILONS), 3.2))
    for ax, eps in zip(axes, EPSILONS):
        d = df[df.eps == eps]
        ax.semilogy(d.c, d.ch_pde, "o-", ms=3, label="collocation")
        ax.semilogy(d.c, d.dense_pde, "s--", ms=3, label="dense grid")
        ax.axvline(1.0, color="k", lw=0.8)
        ax.set_title(rf"$\varepsilon={eps:g}$")
        ax.set_xlabel("$c$")
    axes[0].set_ylabel("ch_pde")
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="E01 T1: PINN loss against peak speed.")
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    df = loss_vs_speed()
    df.to_csv(args.out / "t1_loss_vs_speed.csv", index=False)
    plot(df, args.out / "t1_loss_vs_speed.png")
    print(f"wrote {args.out / 't1_loss_vs_speed.csv'}")


if __name__ == "__main__":
    main()
