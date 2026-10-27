r"""E03 summary: post-hoc two-peak tracking and conservation from checkpoints, and mechanical
PASS/FAIL against the thresholds in experiments/E03_ch_peakon2/PLAN.md (section 5). No
interpretation.

    python -m bpinn.analysis.e03

Reads t6a_soft.csv, t6a_hard.csv, the finished non-archived E03 runs of runs/failure_study/
(newest folder per run_name) and the peakon2 baselines of holden_raynaud. Writes posthoc.csv,
curves.csv, peakon1_conservation.csv, RESULTS.md and the figures to
experiments/E03_ch_peakon2/results/.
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
from bpinn.analysis.runs import load_config, load_meta, load_metrics, run_folders  # noqa: E402
from bpinn.data.peakon_field import peakon_field_case, peakon_field_eval  # noqa: E402
from bpinn.diagnostics.conservation import conserved_quantities  # noqa: E402
from bpinn.diagnostics.loss_eval import loss_terms_of_field  # noqa: E402
from bpinn.diagnostics.t3a_loss_comparison import latest_finished, load_network  # noqa: E402
from bpinn.diagnostics.trajectory import peaks_trajectory  # noqa: E402
from bpinn.losses.ch_field import model_field  # noqa: E402
from bpinn.physics.norms import h1_norm_sq  # noqa: E402
from bpinn.reference.rk_solver import solve_peakons  # noqa: E402

REPO = Path(__file__).resolve().parent.parent.parent
RESULTS = REPO / "experiments" / "E03_ch_peakon2" / "results"
TERMS = [{"name": n, "weight": 1.0} for n in ("ch_pde", "ch_ic", "ch_bc")]
N_T = 401
DT_SPEED = 0.1   # central difference over +- 0.1
T8 = [("1", 0), ("10", 0), ("100", 0), ("10", 1), ("100", 1)]


def expected_runs():
    """(group, label, family, run_name) of every peakon2 network measured post hoc."""
    runs = [(f"T6-{v}", f"s{k}", "failure_study", f"E03-T6-{v} s{k}") for v in ("soft", "hard")
            for k in range(3)]
    runs += [("T7", f"s{k}", "failure_study", f"E03-T7-soft s{k}") for k in range(3)]
    runs += [("T8", f"ic{w} s{k}", "failure_study", f"E03-T8-ic{w} s{k}") for w, k in T8]
    runs += [("baseline", f"s{k}", "holden_raynaud", f"peakon2_field s{k}") for k in range(5)]
    runs += [("baseline-hard", f"s{k}", "holden_raynaud", f"peakon2_field_hard s{k}") for k in range(5)]
    return runs


def exact(cfg):
    """Exact M, E and the reference q(T) of a case."""
    q0 = torch.tensor(list(cfg.q0), dtype=torch.float64)
    p0 = torch.tensor(list(cfg.p0), dtype=torch.float64)
    ref = solve_peakons(q0.numpy(), p0.numpy(), [0.0, float(cfg.t_max)], b=float(cfg.b))
    return 2 * p0.sum().item(), h1_norm_sq(q0, p0).item(), ref.q[-1]


def domain(batch):
    return batch["x_shift"] - batch["x_scale"], batch["x_shift"] + batch["x_scale"]


def conservation_row(model, batch, cfg, t):
    M, E = conserved_quantities(model, batch, t, *domain(batch))
    M_ex, E_ex, _ = exact(cfg)
    return {"M0_rel": M[0] / M_ex, "E0_rel": E[0] / E_ex,
            "M_drift": float(np.abs(M - M[0]).max() / M[0]),
            "E_drift": float(np.abs(E - E[0]).max() / E[0])}, M, E


def measure(run, device):
    """Post-hoc measurements of one peakon2 run on its own case. Returns (row, curves)."""
    cfg = load_config(run).case
    batch = peakon_field_case(cfg, device)
    t = np.linspace(0.0, float(cfg.t_max), N_T)
    model = load_network(run, device)
    q, h = peaks_trajectory(model, batch, t, *domain(batch), n_peaks=2)
    k = int(round(DT_SPEED / (t[1] - t[0])))
    v = np.full_like(q, np.nan)
    v[k:-k] = (q[2 * k:] - q[:-2 * k]) / (t[2 * k:] - t[:-2 * k])[:, None]
    window = (t >= 0.2 - 1e-12) & (t <= 7.8 + 1e-12)
    ok = window & ~np.isnan(v).any(1) & ~np.isnan(h).any(1)
    rel = np.abs(v - h) / h
    _, _, q_ref_T = exact(cfg)
    cons, M, E = conservation_row(model, batch, cfg, t)
    terms = loss_terms_of_field(model_field(model, batch), batch, TERMS)
    _, metrics = peakon_field_eval(model, cfg, device)
    row = {
        "speed_err_1": float(np.median(rel[ok, 0])) if ok.any() else np.nan,
        "speed_err_2": float(np.median(rel[ok, 1])) if ok.any() else np.nan,
        "q1_T": q[-1, 0], "q2_T": q[-1, 1], "h1_T": h[-1, 0], "h2_T": h[-1, 1],
        "dq1_T": abs(q[-1, 0] - q_ref_T[0]), "dq2_T": abs(q[-1, 1] - q_ref_T[1]),
        "n_missing": int(np.isnan(q).any(1).sum()),
        **cons,
        "rel_l2_u": metrics["rel_l2_u"], "h1_rel_max": metrics["h1_rel_max"],
        "ch_pde": terms["ch_pde"], "ch_ic": terms["ch_ic"], "ch_bc": terms["ch_bc"],
    }
    curves = pd.DataFrame({"t": t, "q1": q[:, 0], "q2": q[:, 1], "h1": h[:, 0], "h2": h[:, 1],
                           "M": M, "E": E})
    return row, curves


def posthoc(device):
    rows, curves = [], []
    for group, label, family, name in expected_runs():
        run = latest_finished(family, name)
        if run is None:
            print(f"missing: {family} / {name}")
            continue
        row, c = measure(run, device)
        rows.append({"group": group, "label": label, "run_name": name,
                     "run": str(Path(run).relative_to(REPO)), **row})
        c.insert(0, "run_name", name)
        curves.append(c)
        print(rows[-1])
    return pd.DataFrame(rows), (pd.concat(curves, ignore_index=True) if curves else pd.DataFrame())


def peakon1_conservation(device):
    """M, E of every finished E01/E02 peakon1 run and the 5 peakon1 soft baselines (no threshold)."""
    names = {}
    for run in run_folders("failure_study"):
        meta = load_meta(run)
        name = meta.get("run_name") or ""
        if name[:4] in ("E01-", "E02-") and meta.get("status") == "finished" \
                and load_config(run).case.get("id") == "peakon1":
            names[name] = run
    for k in range(5):
        run = latest_finished("holden_raynaud", f"peakon1_field s{k}")
        if run is not None:
            names[f"peakon1_field s{k}"] = run
    rows = []
    for name, run in sorted(names.items()):
        cfg = load_config(run).case
        batch = peakon_field_case(cfg, device)
        t = np.linspace(0.0, float(cfg.t_max), N_T)
        cons, _, _ = conservation_row(load_network(run, device), batch, cfg, t)
        rows.append({"run_name": name, "run": str(Path(run).relative_to(REPO)), **cons})
        print(rows[-1])
    return pd.DataFrame(rows)


def sel(ph, group):
    return ph[ph.group == group] if len(ph) else ph


def p6a(ph):
    d = pd.concat([sel(ph, "T6-soft"), sel(ph, "T6-hard")]) if len(ph) else ph
    rows, oks = [], []
    for r in d.itertuples():
        ok = r.rel_l2_u < 0.05 and r.dq1_T < 0.1 and r.dq2_T < 0.1
        oks.append(ok)
        rows.append([r.run_name, fmt(r.rel_l2_u, ".4f"), fmt(r.dq1_T, ".4f"), fmt(r.dq2_T, ".4f"),
                     "yes" if ok else "no"])
    v = verdict(all(oks), len(d) == 6)
    return ("### P6a: T6, threshold: all 6 runs `rel_l2_u` $<0.05$ and both "
            "$|\\hat q_i(8)-q_i(8)|<0.1$\n\n"
            + table(["run_name", "rel_l2_u", "abs(q1_hat(8) - q1(8))", "abs(q2_hat(8) - q2(8))",
                     "all met"], rows) + f"\n\n**{v}**"), v


def loss_comparison(df, near, base, factor, pid, title):
    if df is None:
        return f"### {pid}\n\nOutput missing. **MISSING**", "MISSING"
    a, b = df[df.group == near], df[df.group == base]
    v = verdict(a.total.mean() >= factor * b.total.mean(), len(a) == 3 and len(b) == 5)
    cols = [c for c in ("total", "ch_pde", "ch_ic", "ch_bc") if c in df.columns]
    rows = [[r["group"], r["run_name"]] + [fmt(r[c]) for c in cols]
            + [fmt(r["rel_l2_u"], ".4f"), fmt(r["peak_pos_T"], ".4f")] for _, r in df.iterrows()]
    ratio = a.total.mean() / b.total.mean() if len(b) else None
    return (f"### {pid}: {title}\n\n"
            + table(["group", "run_name"] + cols + ["rel_l2_u", "peak_pos_T"], rows)
            + f"\n\n{near} mean {fmt(a.total.mean())} (n={len(a)}), {base} mean "
            f"{fmt(b.total.mean())} (n={len(b)}), ratio {fmt(ratio)}.\n\n**{v}**"), v


def t7_values(ph):
    out = {}
    for r in sel(ph, "T7").itertuples():
        meta = load_meta(REPO / r.run)
        start, end = meta.get("init_eval", {}), meta.get("end_eval", {})
        if "rel_l2_u" in start and "rel_l2_u" in end:
            out[r.label] = (start["rel_l2_u"], end["rel_l2_u"])
    return out


def p6d(ph):
    vals = t7_values(ph)
    oks = [e > 2 * s for s, e in vals.values()]
    v = verdict(all(oks), len(vals) == 3)
    rows = [[k, fmt(s, ".4f"), fmt(e, ".4f"), fmt(e / s, ".4f")] for k, (s, e) in vals.items()]
    return ("### P6d: T7 `rel_l2_u` start (`init_eval`) versus end (`end_eval`), threshold: all 3 "
            "seeds end $>2\\times$ start\n\n"
            + table(["seed", "start", "end", "end/start"], rows) + f"\n\n**{v}**"), v


def p6e(ph):
    vals = t7_values(ph)
    base = sel(ph, "baseline")
    lo, hi = (base.rel_l2_u.min() - 0.1, base.rel_l2_u.max() + 0.1) if len(base) else (None, None)
    ok = len(base) > 0 and all(lo <= e <= hi for _, e in vals.values())
    v = verdict(ok, len(vals) == 3 and len(base) == 5)
    rows = [[r.run_name, fmt(r.rel_l2_u, ".4f")] for r in base.itertuples()]
    rows += [[f"E03-T7-soft {k} (end_eval)", fmt(e, ".4f")] for k, (_, e) in vals.items()]
    return ("### P6e: T7 end `rel_l2_u` versus the 5 soft baselines, threshold: all 3 seeds inside "
            "[min − 0.1, max + 0.1] of the baselines\n\n"
            + table(["run", "rel_l2_u"], rows)
            + f"\n\ninterval [{fmt(lo, '.4f')}, {fmt(hi, '.4f')}].\n\n**{v}**"), v


def p7a(ph):
    d = pd.concat([sel(ph, "T7"), sel(ph, "T8"), sel(ph, "baseline")]) if len(ph) else ph
    rows, oks = [], []
    for r in d.itertuples():
        ok = r.speed_err_1 < 0.05 and r.speed_err_2 < 0.05
        oks.append(ok)
        rows.append([r.run_name, fmt(r.speed_err_1, ".4f"), fmt(r.speed_err_2, ".4f"), r.n_missing,
                     "yes" if ok else "no"])
    v = verdict(all(oks), len(d) == 13)
    return ("### P7a: median per-peak $|\\hat v_i-\\hat h_i|/\\hat h_i$ over $t\\in[0.2,7.8]$ (both "
            "peaks found), threshold: $<0.05$ for both peaks in every T7, T8 and soft baseline run\n\n"
            + table(["run_name", "peak 1", "peak 2", "times with < 2 peaks", "both < 0.05"], rows)
            + f"\n\n**{v}**"), v


def p7b(ph):
    base = sel(ph, "baseline")
    oks = [r.E0_rel < 0.99 for r in base.itertuples()]
    v = verdict(all(oks), len(base) == 5)
    rows = [[r.run_name, fmt(r.E0_rel, ".4f"), fmt(r.M0_rel, ".4f"), "yes" if ok else "no"]
            for r, ok in zip(base.itertuples(), oks)]
    return ("### P7b: soft baselines $E(0)$ relative to exact, threshold: all 5 below exact by more "
            "than 1% ($E(0)/E_{exact}<0.99$)\n\n"
            + table(["run_name", "E(0)/E_exact", "M(0)/M_exact", "< 0.99"], rows) + f"\n\n**{v}**"), v


def t8(ph, label):
    d = sel(ph, "T8")
    d = d[d.label == label] if len(d) else d
    return d.iloc[0] if len(d) else None


def p8a(ph):
    base = sel(ph, "baseline")
    mean = base.rel_l2_u.mean() if len(base) else None
    runs = [t8(ph, f"ic10 s{k}") for k in (0, 1)]
    present = [r for r in runs if r is not None]
    ok = mean is not None and all(r.rel_l2_u < mean for r in present)
    v = verdict(ok, len(present) == 2 and len(base) == 5)
    rows = [[r.run_name, fmt(r.rel_l2_u, ".4f")] for r in present]
    return ("### P8a: T8 ic10 `rel_l2_u` versus the soft baseline mean, threshold: both ic10 runs "
            "below the baseline mean\n\n" + table(["run_name", "rel_l2_u"], rows)
            + f"\n\nbaseline mean {fmt(mean, '.4f')} (n={len(base)}).\n\n**{v}**"), v


def p8b(ph):
    rows, oks, complete = [], [], True
    for k in (0, 1):
        a, b = t8(ph, f"ic10 s{k}"), t8(ph, f"ic100 s{k}")
        if a is None or b is None:
            complete = False
            continue
        oks.append(b.E_drift > a.E_drift)
        rows.append([f"s{k}", fmt(a.E_drift), fmt(b.E_drift), "yes" if oks[-1] else "no"])
    v = verdict(all(oks), complete)
    return ("### P8b: T8 max relative drift of $E$, threshold: for each seed ic100 drift $>$ ic10 "
            "drift\n\n" + table(["seed", "ic10 E drift", "ic100 E drift", "ic100 > ic10"], rows)
            + f"\n\n**{v}**"), v


def p8c(ph):
    a = t8(ph, "ic1 s0")
    base = sel(ph, "baseline")
    b = base[base.label == "s0"].iloc[0] if len(base) and (base.label == "s0").any() else None
    ok = a is not None and b is not None and round(a.rel_l2_u, 4) == round(b.rel_l2_u, 4)
    v = verdict(ok, a is not None and b is not None)
    rows = [[r.run_name, fmt(r.rel_l2_u, ".6f"), fmt(round(r.rel_l2_u, 4), ".4f")]
            for r in (a, b) if r is not None]
    return ("### P8c: `E03-T8-ic1 s0` versus `peakon2_field s0` final `rel_l2_u`, threshold: equal "
            "to 4 decimal places\n\n" + table(["run_name", "rel_l2_u", "rounded"], rows)
            + f"\n\n**{v}**"), v


def hard_positions(ph, curves):
    """Peak positions of the hard baselines at t = 0, 2, 4, 6, 8, with the reference (no threshold)."""
    base = sel(ph, "baseline-hard")
    if not len(base):
        return ""
    times = [0.0, 2.0, 4.0, 6.0, 8.0]
    cfg = load_config(REPO / base.iloc[0].run).case
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), times, b=float(cfg.b))
    rows = [["reference"] + [f"{ref.q[i, 0]:.3f}, {ref.q[i, 1]:.3f}" for i in range(5)]]
    for r in base.itertuples():
        c = curves[curves.run_name == r.run_name]
        cells = []
        for t in times:
            row = c.iloc[int(np.argmin(np.abs(c.t.values - t)))]
            cells.append(f"{fmt(row.q1, '.3f')}, {fmt(row.q2, '.3f')}")
        rows.append([r.run_name] + cells)
    return ("### Hard baselines: peak positions $(\\hat q_1, \\hat q_2)$ (no threshold)\n\n"
            + table(["run"] + [f"t={t:g}" for t in times], rows))


GROUP_COLORS = {"T6-soft": "C0", "T6-hard": "C1", "T7": "C2", "T8": "C3", "baseline": "C4",
                "baseline-hard": "C5"}


def plots(ph, curves, out_dir):
    figs = []
    if not len(ph):
        return figs
    cfg = load_config(REPO / ph.iloc[0].run).case
    t_ref = np.linspace(0.0, float(cfg.t_max), N_T)
    ref = solve_peakons(list(cfg.q0), list(cfg.p0), t_ref, b=float(cfg.b))
    # tip heights u(q_i(t), t) of the reference
    tips = (ref.p[:, None, :] * np.exp(-np.abs(ref.q[:, :, None] - ref.q[:, None, :]))).sum(-1)
    M_ex, E_ex, _ = exact(cfg)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    seen = set()
    for r in ph.itertuples():
        c = curves[curves.run_name == r.run_name]
        lab = r.group if r.group not in seen else None
        seen.add(r.group)
        col = GROUP_COLORS[r.group]
        for i in (1, 2):
            axes[0].plot(c.t, c[f"q{i}"], color=col, lw=0.7, alpha=0.7, label=lab if i == 1 else None)
            axes[1].plot(c.t, c[f"h{i}"], color=col, lw=0.7, alpha=0.7)
    for i in range(2):
        axes[0].plot(t_ref, ref.q[:, i], "k:", lw=1.2, label="reference" if i == 0 else None)
        axes[1].plot(t_ref, tips[:, i], "k:", lw=1.2)
    axes[0].set_ylabel(r"$\hat q_i(t)$")
    axes[1].set_ylabel(r"$\hat h_i(t)$")
    for ax in axes:
        ax.set_xlabel("$t$")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out_dir / "trajectories.png", dpi=150)
    plt.close(fig)
    figs.append("![trajectories](trajectories.png)")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    seen = set()
    for r in ph.itertuples():
        c = curves[curves.run_name == r.run_name]
        lab = r.group if r.group not in seen else None
        seen.add(r.group)
        axes[0].plot(c.t, c.M, color=GROUP_COLORS[r.group], lw=0.7, alpha=0.7, label=lab)
        axes[1].plot(c.t, c.E, color=GROUP_COLORS[r.group], lw=0.7, alpha=0.7)
    axes[0].axhline(M_ex, color="k", ls=":", label="exact")
    axes[1].axhline(E_ex, color="k", ls=":")
    axes[0].set_ylabel("$M(t)$")
    axes[1].set_ylabel("$E(t)$")
    for ax in axes:
        ax.set_xlabel("$t$")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out_dir / "conservation.png", dpi=150)
    plt.close(fig)
    figs.append("![conservation](conservation.png)")

    t7 = {r.label: load_metrics(REPO / r.run) for r in sel(ph, "T7").itertuples()}
    t7 = {k: m.dropna(subset=["rel_l2_u"]) for k, m in t7.items() if "rel_l2_u" in m}
    if t7:
        fig, ax = plt.subplots(figsize=(5.5, 3.4))
        for k, m in t7.items():
            ax.semilogy(m.step, m.rel_l2_u, label=k)
        ax.set_xlabel("step")
        ax.set_ylabel("rel_l2_u")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out_dir / "t7_curves.png", dpi=150)
        plt.close(fig)
        figs.append("![T7 curves](t7_curves.png)")
    return figs


def read_csv(path):
    return pd.read_csv(path) if path.exists() else None


def summarise(out_dir=RESULTS, device=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    torch.set_default_dtype(torch.float64)
    device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    soft, hard = read_csv(out_dir / "t6a_soft.csv"), read_csv(out_dir / "t6a_hard.csv")
    ph, curves = posthoc(device)
    ph.to_csv(out_dir / "posthoc.csv", index=False)
    curves.to_csv(out_dir / "curves.csv", index=False)
    p1 = peakon1_conservation(device)
    p1.to_csv(out_dir / "peakon1_conservation.csv", index=False)

    parts = {
        "P6a": p6a(ph),
        "P6b": loss_comparison(soft, "T6-soft", "baseline", 1, "P6b",
                               "`t6a_soft` mean `total`, threshold: T6-soft mean $\\geq$ baseline mean"),
        "P6c": loss_comparison(hard, "T6-hard", "baseline-hard", 100, "P6c",
                               "`t6a_hard` mean `total`, threshold: T6-hard mean $\\geq 100\\times$ "
                               "baseline-hard mean"),
        "P6d": p6d(ph), "P6e": p6e(ph), "P7a": p7a(ph), "P7b": p7b(ph),
        "P8a": p8a(ph), "P8b": p8b(ph), "P8c": p8c(ph),
    }
    extra = [hard_positions(ph, curves)]
    if len(p1):
        extra.append("### peakon1 conservation, E01/E02 runs and soft baselines (no threshold)\n\n"
                     + table(["run_name", "M(0)/M_exact", "E(0)/E_exact", "max M drift", "max E drift"],
                             [[r.run_name, fmt(r.M0_rel, ".4f"), fmt(r.E0_rel, ".4f"), fmt(r.M_drift),
                               fmt(r.E_drift)] for r in p1.itertuples()]))
    figs = plots(ph, curves, out_dir)
    used = [f"- `{r.run_name}`: `{r.run}`" for r in ph.itertuples()] if len(ph) else []
    body = (["# E03 results", "", table(["id", "result"], [[k, v[1]] for k, v in parts.items()]), "",
             "## Predictions", "", "\n\n".join(v[0] for v in parts.values()), "",
             "## Reported without threshold", "", "\n\n".join(e for e in extra if e), "",
             "## Plots", ""] + figs + ["", "## Run folders used", ""] + used)
    (out_dir / "RESULTS.md").write_text("\n".join(body) + "\n")
    print("\n".join(f"{k}: {v[1]}" for k, v in parts.items()))


def main():
    parser = argparse.ArgumentParser(description="E03 summary with mechanical PASS/FAIL.")
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--device", default=None)
    args = parser.parse_args()
    summarise(args.out, args.device)


if __name__ == "__main__":
    main()
