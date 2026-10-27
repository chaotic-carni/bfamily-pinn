r"""E02 summary: post-hoc measurements from checkpoints and mechanical PASS/FAIL against the
thresholds in experiments/E02_ch_peakon_ic/PLAN.md (section 5). No interpretation.

    python -m bpinn.analysis.e02

Reads t4a_loss_comparison.csv, the finished non-archived E02 runs of runs/failure_study/ (newest
folder per run_name) and the soft baselines (holden_raynaud, peakon1_field s0..s4). Writes
posthoc.csv, trajectories.csv, RESULTS.md and the figures to experiments/E02_ch_peakon_ic/results/.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

from bpinn.analysis.e01 import fmt, table, verdict  # noqa: E402
from bpinn.analysis.runs import load_config, load_meta, load_metrics  # noqa: E402
from bpinn.data.peakon_field import peakon_field_case, peakon_field_eval  # noqa: E402
from bpinn.diagnostics.loss_eval import loss_terms_of_field  # noqa: E402
from bpinn.diagnostics.t3a_loss_comparison import latest_finished, load_network, u_at_time  # noqa: E402
from bpinn.diagnostics.trajectory import peak_trajectory  # noqa: E402
from bpinn.losses.ch_field import model_field  # noqa: E402

REPO = Path(__file__).resolve().parent.parent.parent
RESULTS = REPO / "experiments" / "E02_ch_peakon_ic" / "results"
WEIGHTS = ["0.1", "1", "10", "100", "1000"]
TERMS = [{"name": n, "weight": 1.0} for n in ("ch_pde", "ch_ic", "ch_bc")]
N_T = 201


def expected_runs():
    """(group, lambda_ic or None, seed, family, run_name) of every network measured post hoc."""
    runs = [("T4", None, k, "failure_study", f"E02-T4-hard s{k}") for k in range(3)]
    runs += [("T5", w, k, "failure_study", f"E02-T5-ic{w} s{k}") for k in range(2) for w in WEIGHTS]
    runs += [("baseline", "1", k, "holden_raynaud", f"peakon1_field s{k}") for k in range(5)]
    return runs


def measure(run, device):
    """Post-hoc measurements of one run's checkpoint on its own case. Returns (row, q, h, t)."""
    cfg = load_config(run).case
    batch = peakon_field_case(cfg, device)
    x_lo, x_hi = batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]
    T = float(cfg.t_max)
    t = np.linspace(0.0, T, N_T)
    model = load_network(run, device)
    q, h = peak_trajectory(model, batch, t, x_lo, x_hi)
    i0, i1 = int(np.argmin(np.abs(t - 0.5))), int(np.argmin(np.abs(t - 4.5)))
    terms = loss_terms_of_field(model_field(model, batch), batch, TERMS)
    _, metrics = peakon_field_eval(model, cfg, device)
    row = {
        "v_bar": (q[i1] - q[i0]) / (t[i1] - t[i0]),
        "h_bar": float(h[i0:i1 + 1].mean()),
        "h_0": float(h[0]), "q_T": float(q[-1]),
        "ch_pde": terms["ch_pde"], "ch_ic": terms["ch_ic"], "ch_bc": terms["ch_bc"],
        "rel_l2_u": metrics["rel_l2_u"], "h1_rel_max": metrics["h1_rel_max"],
        **u_at_time(model, batch, [0, 5], T),
    }
    return row, q, h, t


def posthoc(device):
    torch.set_default_dtype(torch.float64)
    rows, traj = [], []
    for group, w, seed, family, name in expected_runs():
        run = latest_finished(family, name)
        if run is None:
            print(f"missing: {family} / {name}")
            continue
        row, q, h, t = measure(run, device)
        rows.append({"group": group, "lambda_ic": w, "seed": seed, "run_name": name,
                     "run": str(Path(run).relative_to(REPO)), **row})
        traj += [{"run_name": name, "t": ti, "q_hat": qi, "h_hat": hi} for ti, qi, hi in zip(t, q, h)]
        print(rows[-1])
    return pd.DataFrame(rows), pd.DataFrame(traj)


def completeness(n, full):
    return "" if n == full else f" (partial: {n}/{full} runs)"


def p4a(t4a):
    if t4a is None:
        return "### P4a\n\nT4a output missing. **MISSING**", "MISSING"
    near, base = t4a[t4a.group == "T2-hard"], t4a[t4a.group == "baseline-hard"]
    v = verdict(near.total.mean() >= 100 * base.total.mean(), len(near) == 3 and len(base) == 5)
    rows = [[r.group, r.run_name, fmt(r.total), fmt(r.ch_pde), fmt(r.ch_bc), fmt(r.rel_l2_u, ".4f"),
             fmt(r.h1_rel_max, ".4f"), fmt(r.peak_pos_T, ".4f"), fmt(r.u_0_T, ".4f"), fmt(r.u_5_T, ".4f")]
            for r in t4a.itertuples()]
    ratio = near.total.mean() / base.total.mean() if len(base) else None
    return ("### P4a: T4a mean `total` (hard-IC loss), threshold: T2-hard mean $\\geq 100\\times$ "
            "baseline-hard mean\n\n"
            + table(["group", "run_name", "total", "ch_pde", "ch_bc", "rel_l2_u", "h1_rel_max",
                     "peak_pos_T", "u(0,T)", "u(5,T)"], rows)
            + f"\n\nT2-hard mean {fmt(near.total.mean())} (n={len(near)}), baseline-hard mean "
            f"{fmt(base.total.mean())} (n={len(base)}), ratio {fmt(ratio)}.\n\n**{v}**"), v


def p4b(ph):
    t4 = ph[ph.group == "T4"] if len(ph) else ph
    rows, oks = [], []
    for r in t4.itertuples():
        run = REPO / r.run
        end = load_meta(run).get("end_eval", {})
        pos = end.get("peak_pos_T")
        ok = pos is not None and pos < 2.5 and r.u_0_T > 0.8 and r.u_5_T < 0.2
        oks.append(ok)
        rows.append([r.seed, fmt(pos, ".4f"), fmt(r.u_0_T, ".4f"), fmt(r.u_5_T, ".4f"),
                     "yes" if ok else "no"])
    v = verdict(all(oks), len(t4) == 3)
    return ("### P4b: T4 end state, threshold: all 3 seeds end `peak_pos_T` $<2.5$, $u(0,T)>0.8$ "
            "and $u(5,T)<0.2$\n\n"
            + table(["seed", "end peak_pos_T", "u(0,T)", "u(5,T)", "all three met"], rows)
            + f"\n\n**{v}**"), v


def t5_means(ph):
    t5 = ph[ph.group == "T5"] if len(ph) else ph
    out = {}
    for w in WEIGHTS:
        d = t5[t5.lambda_ic == w] if len(t5) else t5
        if len(d):
            out[w] = {"n": len(d), "h_0": d.h_0.mean(), "ch_pde": d.ch_pde.mean(),
                      "dq_T": (d.q_T - 5).abs().mean()}
    return out, len(t5)


def monotone(values, increasing):
    pairs = list(zip(values, values[1:]))
    return all(b > a for a, b in pairs) if increasing else all(b < a for a, b in pairs)


def p5a(ph):
    m, n = t5_means(ph)
    ok = len(m) == len(WEIGHTS) and monotone([m[w]["h_0"] for w in WEIGHTS], True) \
        and monotone([m[w]["ch_pde"] for w in WEIGHTS], True)
    v = verdict(ok, len(m) == len(WEIGHTS))
    if v != "MISSING":
        v += completeness(n, 10)
    rows = [[w, m[w]["n"], fmt(m[w]["h_0"], ".4f"), fmt(m[w]["ch_pde"])] for w in WEIGHTS if w in m]
    return ("### P5a: T5 mean over seeds of $\\hat h(0)$ and `ch_pde`, threshold: both increase "
            "monotonically over $\\lambda_{ic}=0.1\\to1000$\n\n"
            + table(["lambda_ic", "seeds", "mean h_0", "mean ch_pde"], rows) + f"\n\n**{v}**"), v


def p5b(ph):
    m, n = t5_means(ph)
    upto = WEIGHTS[:-1]
    ok = all(w in m for w in upto) and monotone([m[w]["dq_T"] for w in upto], False)
    v = verdict(ok, all(w in m for w in upto))
    if v != "MISSING":
        v += completeness(sum(m[w]["n"] for w in upto), 8)
    rows = [[w, m[w]["n"], fmt(m[w]["dq_T"], ".4f"), "no threshold" if w == "1000" else ""]
            for w in WEIGHTS if w in m]
    return ("### P5b: T5 mean over seeds of $|\\hat q(T)-5|$, threshold: decreases monotonically "
            "over $\\lambda_{ic}=0.1\\to100$\n\n"
            + table(["lambda_ic", "seeds", "mean abs(q_T - 5)", "note"], rows) + f"\n\n**{v}**"), v


def p5c(ph):
    d = ph[ph.group.isin(["T5", "baseline"])] if len(ph) else ph
    rows, oks = [], []
    for r in d.itertuples():
        rel = abs(r.v_bar - r.h_bar) / r.h_bar
        oks.append(rel < 0.03)
        rows.append([r.run_name, fmt(r.v_bar, ".4f"), fmt(r.h_bar, ".4f"), fmt(rel, ".4f"),
                     "yes" if oks[-1] else "no"])
    v = verdict(all(oks), len(d) > 0)
    if v != "MISSING":
        v += completeness(len(d), 15)
    return ("### P5c: $|\\bar v-\\bar h|/\\bar h$ for every T5 run and soft baseline, threshold: "
            "$<0.03$ for every run\n\n"
            + table(["run_name", "v_bar", "h_bar", "abs(v_bar - h_bar)/h_bar", "< 0.03"], rows)
            + f"\n\n**{v}**"), v


def p5d(ph):
    base = ph[ph.group == "baseline"] if len(ph) else ph
    ic1 = ph[(ph.group == "T5") & (ph.lambda_ic == "1")] if len(ph) else ph
    lo, hi = (base.q_T.min() - 0.05, base.q_T.max() + 0.05) if len(base) else (None, None)
    rows = [[r.run_name, fmt(r.q_T, ".4f")] for r in base.itertuples()]
    rows += [[r.run_name, fmt(r.q_T, ".4f")] for r in ic1.itertuples()]
    ok = len(base) > 0 and all(lo <= q <= hi for q in ic1.q_T)
    v = verdict(ok, len(base) == 5 and len(ic1) == 2)
    return ("### P5d: $\\hat q(T)$ of `E02-T5-ic1 s0,s1` versus the 5 baselines, threshold: both "
            "inside [min − 0.05, max + 0.05] of the baselines\n\n"
            + table(["run_name", "q_T"], rows)
            + f"\n\ninterval [{fmt(lo, '.4f')}, {fmt(hi, '.4f')}].\n\n**{v}**"), v


def plots(ph, traj, out_dir):
    figs = []
    if len(ph) and (ph.group == "T5").any():
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
        cmap = plt.get_cmap("viridis")
        for r in ph[ph.group == "T5"].itertuples():
            d = traj[traj.run_name == r.run_name]
            color = cmap(WEIGHTS.index(r.lambda_ic) / (len(WEIGHTS) - 1))
            ls = "-" if r.seed == 0 else "--"
            axes[0].plot(d.t, d.q_hat, ls, color=color, label=f"λ={r.lambda_ic} s{r.seed}")
            axes[1].plot(d.t, d.h_hat, ls, color=color)
        t = np.linspace(0, 5, 2)
        axes[0].plot(t, t, "k:", label="true $q=t$")
        axes[1].axhline(1.0, color="k", ls=":")
        axes[0].set_ylabel(r"$\hat q(t)$")
        axes[1].set_ylabel(r"$\hat h(t)$")
        for ax in axes:
            ax.set_xlabel("$t$")
        axes[0].legend(fontsize=6, ncol=2)
        fig.tight_layout()
        fig.savefig(out_dir / "trajectories.png", dpi=150)
        plt.close(fig)
        figs.append("![trajectories](trajectories.png)")
    if len(ph):
        fig, ax = plt.subplots(figsize=(4.6, 4))
        for group, marker in [("T5", "o"), ("baseline", "s"), ("T4", "^")]:
            d = ph[ph.group == group]
            ax.scatter(d.h_bar, d.v_bar, marker=marker, label=group, s=18)
        lim = [min(ph.h_bar.min(), ph.v_bar.min()) - 0.02, max(ph.h_bar.max(), ph.v_bar.max()) + 0.02]
        ax.plot(lim, lim, "k:", label=r"$\bar v=\bar h$")
        ax.set_xlabel(r"$\bar h$")
        ax.set_ylabel(r"$\bar v$")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out_dir / "v_vs_h.png", dpi=150)
        plt.close(fig)
        figs.append("![v against h](v_vs_h.png)")
    curves = {}
    for r in (ph[ph.group == "T4"].itertuples() if len(ph) else []):
        m = load_metrics(REPO / r.run)
        if "rel_l2_u" in m:
            curves[r.seed] = m.dropna(subset=["rel_l2_u"])
    if curves:
        fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4))
        for s, d in curves.items():
            axes[0].plot(d.step, d.peak_pos_T, label=f"s{s}")
            axes[1].semilogy(d.step, d.rel_l2_u, label=f"s{s}")
        axes[0].axhline(5.0, color="k", lw=0.8)
        axes[0].set_ylabel("peak_pos_T")
        axes[1].set_ylabel("rel_l2_u")
        for ax in axes:
            ax.set_xlabel("step")
            ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out_dir / "t4_curves.png", dpi=150)
        plt.close(fig)
        figs.append("![T4 curves](t4_curves.png)")
    return figs


def summarise(out_dir=RESULTS, device=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    t4a_path = out_dir / "t4a_loss_comparison.csv"
    t4a = pd.read_csv(t4a_path) if t4a_path.exists() else None
    ph, traj = posthoc(device)
    ph.to_csv(out_dir / "posthoc.csv", index=False)
    traj.to_csv(out_dir / "trajectories.csv", index=False)

    parts = {"P4a": p4a(t4a), "P4b": p4b(ph), "P5a": p5a(ph), "P5b": p5b(ph), "P5c": p5c(ph),
             "P5d": p5d(ph)}
    figs = plots(ph, traj, out_dir)
    used = [f"- `{r.run_name}`: `{r.run}`" for r in ph.itertuples()] if len(ph) else []
    if t4a is not None:
        used += [f"- `{r.run_name}` (T4a): `{r.run}`" for r in t4a.itertuples()]
    body = (["# E02 results", "", table(["id", "result"], [[k, v[1]] for k, v in parts.items()]), "",
             "## Predictions", "", "\n\n".join(v[0] for v in parts.values()), "", "## Plots", ""]
            + figs + ["", "## Run folders used", ""] + used)
    (out_dir / "RESULTS.md").write_text("\n".join(body) + "\n")
    print("\n".join(f"{k}: {v[1]}" for k, v in parts.items()))


def main():
    parser = argparse.ArgumentParser(description="E02 summary with mechanical PASS/FAIL.")
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--device", default=None)
    args = parser.parse_args()
    summarise(args.out, args.device)


if __name__ == "__main__":
    main()
