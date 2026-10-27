r"""E01 summary: measured values and mechanical PASS/FAIL against the thresholds in
experiments/E01_ch_peakon/PLAN.md (section 5). No interpretation.

    python -m bpinn.analysis.e01

Reads the T1 and T3a CSVs and the finished, non-archived runs of runs/failure_study/ whose
run_name starts with "E01-" (newest folder per run_name). Writes RESULTS.md and
t3_curves.png to experiments/E01_ch_peakon/results/.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from bpinn.analysis.runs import load_meta, load_metrics, run_folders  # noqa: E402

REPO = Path(__file__).resolve().parent.parent.parent
RESULTS = REPO / "experiments" / "E01_ch_peakon" / "results"
FAMILY = "failure_study"
EPS_POS = [0.3, 0.1, 0.03, 0.01]
SEEDS = [0, 1, 2]


def e01_runs(root=None):
    """{run_name: newest finished non-archived run folder} for run_names starting with E01-."""
    kwargs = {} if root is None else {"root": root}
    base = Path(kwargs.get("root", REPO / "runs")) / FAMILY
    if not base.exists():
        return {}
    runs = {}
    for run in run_folders(FAMILY, **kwargs):
        meta = load_meta(run)
        name = meta.get("run_name") or ""
        if name.startswith("E01-") and meta.get("status") == "finished":
            runs[name] = run  # run_folders is sorted by folder name (= start time), so newest wins
    return runs


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def fmt(v, spec=".3e"):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "n/a"
    return format(v, spec)


def verdict(ok, complete=True):
    if not complete:
        return "MISSING"
    return "PASS" if ok else "FAIL"


def p1(t1):
    """P1a-P1d from the T1 table. Returns (sections, verdicts)."""
    out, verdicts = [], {}
    if t1 is None:
        for pid in ("P1a", "P1b", "P1c", "P1d"):
            out.append(f"### {pid}\n\nT1 output missing. **MISSING**")
            verdicts[pid] = "MISSING"
        return out, verdicts

    k = t1[t1.eps == 0.0].sort_values("c")
    ok = bool((k.ch_pde < 1e-10).all() and (k.dense_pde < 1e-10).all())
    verdicts["P1a"] = verdict(ok, len(k) == 21)
    out.append("### P1a: `ch_pde` at $\\varepsilon=0$, threshold: all $< 10^{-10}$\n\n"
               + table(["c", "ch_pde (collocation)", "ch_pde (dense grid)"],
                       [[f"{r.c:.1f}", fmt(r.ch_pde), fmt(r.dense_pde)] for r in k.itertuples()])
               + f"\n\nmax collocation {fmt(k.ch_pde.max())}, max dense {fmt(k.dense_pde.max())}: "
               f"**{verdicts['P1a']}**")

    rows, oks, K_I, K_col = [], [], {}, {}
    for eps in EPS_POS:
        d = t1[t1.eps == eps].sort_values("c")
        c_min = float(d.c.iloc[int(np.argmin(d.I.values))])
        oks.append(abs(c_min - 1.0) <= 0.25)
        rows.append([f"{eps:g}", f"{c_min:.1f}", fmt(d.I.min()), "yes" if oks[-1] else "no"])
        K_I[eps] = float(d.I[d.c == 0.0].iloc[0] / d.I.min())
        K_col[eps] = float(d.ch_pde[d.c == 0.0].iloc[0] / d.ch_pde.min())
    verdicts["P1b"] = verdict(all(oks))
    out.append("### P1b: $\\arg\\min_c I(c,\\varepsilon)$, threshold: within $\\pm 0.25$ of 1 "
               "for every $\\varepsilon>0$\n\n"
               + table(["eps", "argmin_c I", "min_c I", "within ±0.25"], rows)
               + f"\n\n**{verdicts['P1b']}**")

    seq = [K_I[e] for e in EPS_POS]
    ok = all(b > a for a, b in zip(seq, seq[1:]))
    verdicts["P1c"] = verdict(ok)
    out.append("### P1c: $K_I(\\varepsilon)=I(0,\\varepsilon)/\\min_c I(c,\\varepsilon)$, "
               "threshold: increases monotonically as $\\varepsilon$ goes 0.3 → 0.01\n\n"
               + table(["eps", "K_I"], [[f"{e:g}", fmt(K_I[e])] for e in EPS_POS])
               + f"\n\n**{verdicts['P1c']}**")

    ratio = {e: K_col[e] / K_I[e] for e in EPS_POS}
    ok = abs(ratio[0.3] - 1) < 0.5 and abs(ratio[0.01] - 1) > 0.5
    verdicts["P1d"] = verdict(ok)
    out.append("### P1d: $K_{col}/K_I$, threshold: $|K_{col}/K_I-1|<0.5$ at $\\varepsilon=0.3$ "
               "and $>0.5$ at $\\varepsilon=0.01$\n\n"
               + table(["eps", "K_col", "K_I", "K_col/K_I", "|K_col/K_I - 1|"],
                       [[f"{e:g}", fmt(K_col[e]), fmt(K_I[e]), fmt(ratio[e], ".4f"),
                         fmt(abs(ratio[e] - 1), ".4f")] for e in EPS_POS])
               + f"\n\n**{verdicts['P1d']}**")
    return out, verdicts


def t2_values(runs, variant):
    vals = {}
    for s in SEEDS:
        run = runs.get(f"E01-T2-{variant} s{s}")
        if run is not None:
            meta = load_meta(run)
            vals[s] = (meta["final"]["rel_l2_u"], meta.get("end_eval", {}).get("peak_pos_T"))
    return vals


def p2(runs):
    out, verdicts = [], {}
    hard = t2_values(runs, "hard")
    verdicts["P2a"] = verdict(all(v[0] > 0.3 for v in hard.values()), len(hard) == 3)
    out.append("### P2a: `E01-T2-hard`, threshold: all 3 seeds `rel_l2_u` $> 0.3$\n\n"
               + table(["seed", "rel_l2_u", "peak_pos_T"],
                       [[s, fmt(v[0], ".4f"), fmt(v[1], ".4f")] for s, v in hard.items()])
               + f"\n\n**{verdicts['P2a']}**")
    soft = t2_values(runs, "soft")
    ok = all(v[0] < 0.05 and v[1] is not None and abs(v[1] - 5) < 0.1 for v in soft.values())
    verdicts["P2b"] = verdict(ok, len(soft) == 3)
    out.append("### P2b: `E01-T2-soft`, threshold: all 3 seeds `rel_l2_u` $< 0.05$ and "
               "$|$`peak_pos_T`$-5|<0.1$\n\n"
               + table(["seed", "rel_l2_u", "peak_pos_T", "|peak_pos_T - 5|"],
                       [[s, fmt(v[0], ".4f"), fmt(v[1], ".4f"),
                         fmt(abs(v[1] - 5) if v[1] is not None else None, ".4f")]
                        for s, v in soft.items()])
               + f"\n\n**{verdicts['P2b']}**")
    return out, verdicts


def p3a(t3a, t1):
    if t3a is None:
        return ["### P3a\n\nT3a output missing. **MISSING**"], {"P3a": "MISSING"}
    soft, base = t3a[t3a.group == "T2-soft"], t3a[t3a.group == "baseline"]
    v = verdict(soft.total.mean() >= base.total.mean(), len(soft) == 3 and len(base) == 5)
    rows = [[r.group, r.run_name, fmt(r.total), fmt(r.ch_pde), fmt(r.ch_ic), fmt(r.ch_bc),
             fmt(r.rel_l2_u, ".4f"), fmt(r.h1_rel_max, ".4f"), fmt(r.peak_pos_T, ".4f")]
            for r in t3a.itertuples()]
    kink = None
    if t1 is not None:
        k = t1[(t1.eps == 0.0) & (np.isclose(t1.c, 1.0))]
        kink = float(k.ch_pde.iloc[0]) if len(k) else None
    text = ("### P3a: mean total soft-IC PINN loss, threshold: T2-soft mean $\\geq$ baseline mean\n\n"
            + table(["group", "run_name", "total", "ch_pde", "ch_ic", "ch_bc", "rel_l2_u",
                     "h1_rel_max", "peak_pos_T"], rows)
            + f"\n\nT2-soft mean total {fmt(soft.total.mean())} (n={len(soft)}), "
            f"baseline mean total {fmt(base.total.mean())} (n={len(base)}). "
            f"`ch_pde` of the exact kink $u^*$ (T1, $c=1$, $\\varepsilon=0$): {fmt(kink)}.\n\n**{v}**")
    return [text], {"P3a": v}


def p3b(runs, out_dir):
    vals, curves = {}, {}
    for s in SEEDS:
        run = runs.get(f"E01-T3-soft s{s}")
        if run is None:
            continue
        meta = load_meta(run)
        start, end = meta.get("init_eval"), meta.get("end_eval")
        if start and end:
            vals[s] = (start, end)
        m = load_metrics(run)
        if "rel_l2_u" in m:
            curves[s] = m.dropna(subset=["rel_l2_u"])
    oks = [abs(e["peak_pos_T"] - 5) > 0.5 or e["rel_l2_u"] > 2 * st["rel_l2_u"]
           for st, e in vals.values()]
    v = verdict(all(oks), len(vals) == 3)
    rows = [[s, fmt(st["peak_pos_T"], ".4f"), fmt(e["peak_pos_T"], ".4f"),
             fmt(st["rel_l2_u"], ".4f"), fmt(e["rel_l2_u"], ".4f"),
             fmt(abs(e["peak_pos_T"] - 5), ".4f"), fmt(e["rel_l2_u"] / st["rel_l2_u"], ".4f")]
            for s, (st, e) in vals.items()]
    figure = ""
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
        fig.savefig(out_dir / "t3_curves.png", dpi=150)
        plt.close(fig)
        figure = "\n\n![T3 curves](t3_curves.png)"
    text = ("### P3b: `E01-T3-soft` start (warm-start network, before step 0) versus end, threshold: "
            "all 3 seeds $|$end `peak_pos_T`$-5|>0.5$ or end `rel_l2_u` $>2\\times$ start\n\n"
            + table(["seed", "peak_pos_T start", "peak_pos_T end", "rel_l2_u start", "rel_l2_u end",
                     "|end peak_pos_T - 5|", "end/start rel_l2_u"], rows)
            + f"\n\n**{v}**" + figure)
    return [text], {"P3b": v}


def t1_tables(t1):
    if t1 is None:
        return ""
    def pivot(col, spec):
        p = t1[t1.eps > 0].pivot(index="c", columns="eps", values=col)[EPS_POS]
        return table(["c"] + [f"eps={e:g}" for e in EPS_POS],
                     [[f"{c:.1f}"] + [fmt(v, spec) for v in row] for c, row in p.iterrows()])
    return ("## T1 tables\n\n$I(c,\\varepsilon)$\n\n" + pivot("I", ".3e")
            + "\n\n`n_strip` (collocation points with $|x-ct|<3\\varepsilon$)\n\n"
            + pivot("n_strip", ".0f") + "\n\n![T1](t1_loss_vs_speed.png)")


def read_csv(path):
    return pd.read_csv(path) if path.exists() else None


def summarise(out_dir=RESULTS, root=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t1 = read_csv(out_dir / "t1_loss_vs_speed.csv")
    t3a = read_csv(out_dir / "t3a_loss_comparison.csv")
    runs = e01_runs(root)

    sections, verdicts = [], {}
    for part in (p1(t1), p2(runs), p3a(t3a, t1), p3b(runs, out_dir)):
        sections += part[0]
        verdicts.update(part[1])

    head = ["# E01 results", ""]
    if verdicts["P2b"] == "FAIL":
        head += ["**P2b failed: T3 and P3a are not interpretable as planned.**", ""]
    head += [table(["id", "result"], [[k, v] for k, v in verdicts.items()]), "",
             "## Predictions", ""]
    used = [f"- `{name}`: `{Path(run).relative_to(REPO) if root is None else run}`"
            for name, run in sorted(runs.items())]
    if t3a is not None:
        used += [f"- `{r.run_name}` ({r.group}, T3a): `{r.run}`"
                 for r in t3a.itertuples() if r.group == "baseline"]
    body = head + ["\n\n".join(sections), "", t1_tables(t1), "", "## Run folders used", ""] + used
    (out_dir / "RESULTS.md").write_text("\n".join(body) + "\n")
    print("\n".join(f"{k}: {v}" for k, v in verdicts.items()))
    return verdicts


def main():
    parser = argparse.ArgumentParser(description="E01 summary with mechanical PASS/FAIL.")
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    summarise(args.out)


if __name__ == "__main__":
    main()
