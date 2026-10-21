"""Reproduce Holden-Raynaud (2006) Tables 1 and 2 with the reference solver.

    python -m bpinn.reference.tables                 # both tables, printed
    python -m bpinn.reference.tables --table 1       # just one
    python -m bpinn.reference.tables --out tables.csv

Table 1: smooth periodic travelling wave (alpha = c = 3, f(0) = 1), Prop 4.1
         initialisation, H^1(0, a) error against the exact wave at t = 0 and t = 2.
Table 2: u0 = 10 / (3 + |x|)^2, Prop 3.2 collocation on a uniform grid over
         [-30, 30]; H^1(R) error against u0 at t = 0 and against the 1001-peakon
         run at t = 10 (the paper's reference).

All H^1 errors are exact finite sums (bpinn.physics.norms), not quadrature.
"""

import argparse
import time

import pandas as pd
import torch

from bpinn.physics.exact import KINK_U0_H1_SQ, TravellingWave, kink_u0
from bpinn.physics.norms import h1_distance, h1_error_vs_function
from bpinn.physics.projection import collocation_momenta, smooth_momenta
from bpinn.reference.rk_solver import solve_peakons

# Values printed in the paper (submitted manuscript, Tables 1 and 2).
PAPER_TABLE1 = {5: (1.48, 1.31), 10: (0.76, 0.68), 20: (0.38, 0.34), 40: (0.20, 0.17)}
PAPER_TABLE2 = {61: (0.27, 0.58), 127: (0.14, 0.18), 251: (0.079, 0.074),
                501: (0.053, 0.028), 1001: (0.045, None)}


def _t(x):
    return torch.as_tensor(x, dtype=torch.float64)


def table1(counts=(5, 10, 20, 40), t_final=2.0):
    """Rows of Table 1: one per peakon count n."""
    wave = TravellingWave(alpha=3.0, c=3.0, f0=1.0)
    a = wave.period
    rows = []
    for n in counts:
        h = a / n
        q0 = torch.arange(n, dtype=torch.float64) * h
        p0 = smooth_momenta(_t(wave.m0(q0.numpy())), h)
        err0 = h1_error_vs_function(q0, p0, _t(wave.f(q0.numpy())), wave.h1_sq, period=a)

        start = time.perf_counter()
        traj = solve_peakons(q0, p0, [0.0, t_final], period=a)
        qT, pT = _t(traj.q[-1]), _t(traj.p[-1])
        errT = h1_error_vs_function(qT, pT, _t(wave.u(qT.numpy(), t_final)), wave.h1_sq, period=a)

        paper0, paperT = PAPER_TABLE1.get(n, (None, None))
        drift = traj.invariant_drift()
        rows.append({
            "table": 1, "peakons": n,
            "err_t0": err0.item(), "paper_t0": paper0,
            "err_tT": errT.item(), "paper_tT": paperT, "t_final": t_final,
            "drift_momentum": drift["momentum"], "drift_H": drift["hamiltonian"],
            "nfev": traj.nfev, "solve_s": time.perf_counter() - start,
        })
    return rows, {"period": a}


def table2(counts=(61, 127, 251, 501), reference=1001, t_final=10.0, half_width=30.0):
    """Rows of Table 2. The reference run doubles as the last row (t = 0 only)."""
    trajs, rows = {}, []
    for N in (*counts, reference):
        q0 = torch.linspace(-half_width, half_width, N, dtype=torch.float64)
        p0 = collocation_momenta(q0, kink_u0(q0))
        err0 = h1_error_vs_function(q0, p0, kink_u0(q0), KINK_U0_H1_SQ)
        start = time.perf_counter()
        trajs[N] = solve_peakons(q0, p0, [0.0, t_final])
        drift = trajs[N].invariant_drift()
        rows.append({
            "table": 2, "peakons": N, "err_t0": err0.item(),
            "drift_momentum": drift["momentum"], "drift_H": drift["hamiltonian"],
            "nfev": trajs[N].nfev, "solve_s": time.perf_counter() - start,
            "t_final": t_final,
        })

    ref = trajs[reference]
    qR, pR = _t(ref.q[-1]), _t(ref.p[-1])
    for row in rows:
        N = row["peakons"]
        paper0, paperT = PAPER_TABLE2.get(N, (None, None))
        row["paper_t0"], row["paper_tT"] = paper0, paperT
        if N == reference:
            row["err_tT"] = None
        else:
            row["err_tT"] = h1_distance(_t(trajs[N].q[-1]), _t(trajs[N].p[-1]), qR, pR).item()
    return rows, {"reference": reference}


def _print(df, title):
    print(f"\n{title}")
    cols = ["peakons", "err_t0", "paper_t0", "err_tT", "paper_tT",
            "drift_momentum", "drift_H", "nfev", "solve_s"]
    with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 120):
        print(df[cols].to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description="Reproduce Holden-Raynaud Tables 1 and 2.")
    parser.add_argument("--table", choices=["1", "2", "all"], default="all")
    parser.add_argument("--out", help="optional CSV path for the combined results")
    args = parser.parse_args()

    frames = []
    if args.table in ("1", "all"):
        rows, info = table1()
        df = pd.DataFrame(rows)
        _print(df, f"Table 1 (travelling wave, period a = {info['period']:.6f}; t_final = 2)")
        frames.append(df)
    if args.table in ("2", "all"):
        rows, info = table2()
        df = pd.DataFrame(rows)
        _print(df, f"Table 2 (u0 = 10/(3+|x|)^2; t_final = 10, reference = {info['reference']} peakons)")
        frames.append(df)

    if args.out:
        pd.concat(frames).to_csv(args.out, index=False)
        print(f"\nsaved {args.out}")


if __name__ == "__main__":
    main()
