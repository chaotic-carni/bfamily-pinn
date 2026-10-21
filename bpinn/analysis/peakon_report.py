"""Summary table and figures for a family of ODE-PINN peakon runs.

    python -m bpinn.analysis.peakon_report                        # family holden_raynaud
    python -m bpinn.analysis.peakon_report --family holden_raynaud --out reports/holden_raynaud

Writes (into --out):
    summary.csv       one row per (case, loss): median, mean, std over seeds of every metric,
                      plus how many seeds failed (final loss > FAIL_LOSS)
    runs.csv          one row per run (the raw numbers behind the summary)
    trajectories.png  q_i(t) of the ODE-PINN (solid) vs the reference solver (dashed), one panel per case
    h1_error.png      relative H^1 error of the reconstructed wave over time, all seeds
    wave_<case>.png   u(x, t) at a few times: ODE-PINN vs reference, for the first seed of each case
    scaling.png       trajectory errors against the number of peakons n (every seed + median)
    baseline.csv      ODE-PINN vs plain field PINN on the cases where both were run (medians)
    baseline_<case>.png  u(x, t) at three times: reference, ODE-PINN, plain field PINN
Reads run folders only; archived runs are ignored.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from bpinn.analysis.runs import load_arrays, load_config, summary_table  # noqa: E402

METRICS = ["rel_l2_q", "rel_l2_p", "rel_l2_u", "max_abs_q", "max_abs_p", "h1_rel_final", "h1_rel_max",
           "drift_momentum_pinn", "drift_H_pinn", "loss_total", "wall_s"]
FAIL_LOSS = 1e-3  # stuck runs end at 2e-3..1e-2 (wrong solution, eps_p ~ 0.7); converged ones at 1e-7..2e-4


def peakon_runs(family):
    """Finished ODE-PINN runs of a family, with case id and loss setup as columns."""
    df = summary_table(family)
    if not len(df):
        return df
    df = df[(df["model"] == "ode_pinn") & (df["status"] == "finished")].copy()
    df["loss"] = [
        "+".join(t.name for t in load_config(path).loss.terms) for path in df["path"]
    ]
    df["n_peakons"] = [load_config(path).case.n_peakons for path in df["path"]]
    df["rel_l2_u"] = [_rel_l2_u(path) for path in df["path"]]
    return df


def _rel_l2_u(path):
    """Relative L2 error of the reconstructed wave over the whole (t, x) evaluation grid."""
    a = load_arrays(path)
    return float(np.linalg.norm(a["u"] - a["u_ref"]) / np.linalg.norm(a["u_ref"]))


def field_runs(family):
    """Finished plain field-PINN baseline runs (case builder peakon_field)."""
    df = summary_table(family)
    if not len(df):
        return df
    keep = [(row["status"] == "finished") and load_config(row["path"]).case.name == "peakon_field"
            for _, row in df.iterrows()]
    df = df[keep].copy()
    df["n_peakons"] = [load_config(path).case.n_peakons for path in df["path"]]
    df["variant"] = ["hard IC" if load_config(path).case.get("hard_ic", False) else "soft IC"
                     for path in df["path"]]
    return df


def compare_baseline(ode, field):
    """Median over seeds of the wave errors per shared case: ODE-PINN and each plain-PINN variant."""
    rows = []
    ode = ode[ode["loss"] == "peakon_ode"]
    for case in sorted(set(field["case"]) & set(ode["case"])):
        groups = [("ODE-PINN", ode[ode["case"] == case])]
        for variant in sorted(field["variant"].unique(), reverse=True):  # soft IC, then hard IC
            groups.append((f"plain PINN, {variant}",
                           field[(field["case"] == case) & (field["variant"] == variant)]))
        for method, g in groups:
            if not len(g):
                continue
            rows.append({
                "case": case, "n_peakons": int(g["n_peakons"].iloc[0]), "method": method,
                "seeds": len(g), "rel_l2_u": g["rel_l2_u"].median(),
                "rel_l2_u_min": g["rel_l2_u"].min(), "rel_l2_u_max": g["rel_l2_u"].max(),
                "h1_rel_final": g["h1_rel_final"].median(), "h1_rel_max": g["h1_rel_max"].median(),
                "wall_s": g["wall_s"].median(),
            })
    return pd.DataFrame(rows).sort_values(["n_peakons", "method"], kind="stable")


def plot_scaling(df, out):
    df = df[df["loss"] == "peakon_ode"]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.5))
    for ax, metric, name in [(axes[0], "rel_l2_q", "positions q"), (axes[1], "rel_l2_p", "momenta p")]:
        ax.semilogy(df["n_peakons"], df[metric], "o", color="C0", alpha=0.45, label="one seed")
        med = df.groupby("n_peakons")[metric].median()
        ax.semilogy(med.index, med.values, "-", color="C3", lw=2, label="median over seeds")
        ax.set(xlabel="number of peakons n", ylabel="relative $L^2$ error", title=f"ODE-PINN: {name}")
        ax.set_xticks(sorted(df["n_peakons"].unique()))
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "scaling.png", dpi=150)
    plt.close(fig)


def plot_baseline_waves(ode, field, out):
    """u(x, t) at three times: reference, ODE-PINN and each plain-PINN variant (seed 0 of each)."""
    ode = ode[ode["loss"] == "peakon_ode"]
    styles = {"soft IC": "C3", "hard IC": "C2"}
    for case in sorted(set(field["case"]) & set(ode["case"])):
        a_o = load_arrays(ode[ode["case"] == case].sort_values("seed").iloc[0]["path"])
        T = len(a_o["t"])
        picks = [0, T // 2, T - 1]
        fig, axes = plt.subplots(1, 3, figsize=(12, 3.2), sharey=True)
        for ax, i in zip(axes, picks):
            ax.plot(a_o["x"], a_o["u_ref"][i], "k--", lw=1.2, label="reference")
            ax.plot(a_o["x"], a_o["u"][i], color="C0", lw=1.6, label="ODE-PINN")
            for variant, color in styles.items():
                rows = field[(field["case"] == case) & (field["variant"] == variant)]
                if len(rows):
                    a_f = load_arrays(rows.sort_values("seed").iloc[0]["path"])
                    ax.plot(a_f["x"], a_f["u"][i], color=color, lw=1.4, label=f"plain PINN, {variant}")
            ax.set(title=f"{case}, t = {a_o['t'][i]:.1f}", xlabel="x")
        axes[0].set_ylabel("u")
        axes[0].legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(out / f"baseline_{case}.png", dpi=150)
        plt.close(fig)


def summarise(df):
    """Mean and std over seeds for every (case, loss) group."""
    cols = [c for c in METRICS if c in df.columns]
    grouped = df.groupby(["case", "loss"])
    out = grouped[cols].agg(["median", "mean", "std"])
    out.columns = [f"{metric}_{stat}" for metric, stat in out.columns]
    # a run "failed" if training got stuck: final loss far above the others (checkable without a reference)
    out.insert(0, "failed", grouped["loss_total"].apply(lambda s: int((s > FAIL_LOSS).sum())))
    out.insert(0, "seeds", grouped.size())
    out.insert(0, "n_peakons", grouped["n_peakons"].first())
    return out.reset_index().sort_values(["n_peakons", "loss"])


def _grid(k, height, ncols=3):
    """k panels on rows of at most ncols; returns a flat list of the used axes."""
    nrows = -(-k // ncols)
    fig, axes = plt.subplots(nrows, min(k, ncols), figsize=(4.2 * min(k, ncols), height * nrows),
                             squeeze=False)
    flat = list(axes.flat)
    for ax in flat[k:]:
        ax.set_visible(False)
    return fig, flat[:k]


def plot_trajectories(df, out):
    first = df.sort_values("seed").groupby(["case", "loss"]).head(1)
    first = first[first["loss"] == "peakon_ode"].sort_values("n_peakons")
    fig, axes = _grid(len(first), 3.6)
    for ax, (_, row) in zip(axes, first.iterrows()):
        a = load_arrays(row["path"])
        for k in range(a["q"].shape[1]):
            line, = ax.plot(a["t"], a["q"][:, k], lw=1.8)
            ax.plot(a["t"], a["q_ref"][:, k], "k--", lw=0.9)
        ax.set(title=f"{row['case']} (seed {row['seed']})", xlabel="t", ylabel="peak position q")
    axes[0].plot([], [], "k--", label="reference (DOP853)")
    axes[0].plot([], [], color="C0", label="ODE-PINN")
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "trajectories.png", dpi=150)
    plt.close(fig)


def plot_h1(df, out):
    cases = sorted(df["case"].unique(), key=lambda c: df[df["case"] == c]["n_peakons"].iloc[0])
    fig, axes = _grid(len(cases), 3.4)
    for ax, case in zip(axes, cases):
        for (loss, style) in [("peakon_ode", "-"), ("peakon_ode+peakon_hamiltonian", ":")]:
            rows = df[(df["case"] == case) & (df["loss"] == loss)]
            for i, (_, row) in enumerate(rows.iterrows()):
                a = load_arrays(row["path"])
                ax.semilogy(a["t"][1:], a["h1_rel"][1:], style, color=f"C{int(row['seed'])}", lw=1.2,
                            label=f"{'+H ' if 'hamiltonian' in loss else ''}seed {row['seed']}")
        ax.set(title=case, xlabel="t", ylabel="relative $H^1$ error of u")
        ax.legend(fontsize=6, ncol=2)
    fig.tight_layout()
    fig.savefig(out / "h1_error.png", dpi=150)
    plt.close(fig)


def plot_waves(df, out):
    first = df[df["loss"] == "peakon_ode"].sort_values("seed").groupby("case").head(1)
    for _, row in first.iterrows():
        a = load_arrays(row["path"])
        T = len(a["t"])
        picks = [0, T // 3, 2 * T // 3, T - 1]
        fig, ax = plt.subplots(figsize=(8, 3.4))
        for j, i in enumerate(picks):
            ax.plot(a["x"], a["u_ref"][i], "k--", lw=0.9)
            ax.plot(a["x"], a["u"][i], color=f"C{j}", lw=1.6, label=f"t = {a['t'][i]:.2f}")
        ax.plot([], [], "k--", label="reference")
        ax.set(title=f"{row['case']}: reconstructed wave u(x, t), ODE-PINN vs reference",
               xlabel="x", ylabel="u")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out / f"wave_{row['case']}.png", dpi=150)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Summarise ODE-PINN peakon runs.")
    parser.add_argument("--family", default="holden_raynaud")
    parser.add_argument("--out", default="reports/holden_raynaud")
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    df = peakon_runs(args.family)
    if not len(df):
        print(f"no finished ode_pinn runs in family {args.family}")
        return
    df.drop(columns=["path"]).to_csv(out / "runs.csv", index=False)
    summary = summarise(df)
    summary.to_csv(out / "summary.csv", index=False)

    show = ["case", "loss", "seeds", "failed", "rel_l2_q_median", "rel_l2_p_median",
            "max_abs_q_median", "h1_rel_final_median", "rel_l2_q_mean", "wall_s_mean"]
    with pd.option_context("display.float_format", "{:.3g}".format, "display.width", 160):
        print(summary[[c for c in show if c in summary.columns]].to_string(index=False))

    plot_trajectories(df, out)
    plot_h1(df, out)
    plot_waves(df, out)
    plot_scaling(df, out)
    print(f"\nwrote {out}/: summary.csv, runs.csv, trajectories.png, h1_error.png, wave_*.png, scaling.png")

    field = field_runs(args.family)
    if len(field):
        field["rel_l2_u"] = [_rel_l2_u(path) for path in field["path"]]
        field.drop(columns=["path"]).to_csv(out / "field_runs.csv", index=False)
        base = compare_baseline(df, field)
        base.to_csv(out / "baseline.csv", index=False)
        with pd.option_context("display.float_format", "{:.3g}".format, "display.width", 160):
            print("\nODE-PINN vs plain field PINN, wave errors (medians over seeds)")
            print(base.to_string(index=False))
        plot_baseline_waves(df, field, out)


if __name__ == "__main__":
    main()
