# R05: faster L-BFGS stage

Brief: `../briefs/R05_brief.md`. Engine features: section 6 of `docs/STRUCTURE.md` ("L-BFGS options and stage-only training").

## Question

Can the L-BFGS stage of `peakon.yaml` be made cheaper (stagnation stop, no line search, float32 evaluation, shorter history) without losing accuracy, and how should local runs use the GPU (`nl_chunk`, parallel processes)?

## Configs

- A = `E10-u-p2 s0`: `case=peakon2_field_nl_dense`, `loss=ch_nonlocal`.
- B = `E10-u-p1h s0`: `case=peakon1p2_field_nl_dense`, `loss=ch_nonlocal`.
- Both as E10 ran them except for the optimiser: `model=field_mlp`, `dtype=float64`, `precision=mixed`, `++case.nl_chunk=120000`, `device_mem_fraction=0.85`, `ckpt_every=250`, seed 0, family `failure_study`.

## Steps

1. **Adam only** (`optim=peakon_adam`: 5000 steps, lr $10^{-3}$, float32 under `mixed`, `eval_every=100`): `R05-adam-A`, `R05-adam-B`.
2. **L-BFGS variants** from the step-1 checkpoints (`init_from`, `optim=peakon_lbfgs`, float64, `eval_every=10`), named `R05-L{n}-A` / `R05-L{n}-B`:

   | variant | L-BFGS stage |
   |---|---|
   | L0 | `peakon.yaml` as E10 ran it: 200 outer steps, `max_iter` 20, strong-Wolfe, history 50 |
   | L1 | L0 + `stall_window` 10, `stall_rtol` $10^{-4}$ |
   | L2 | L0 with `line_search_fn: null` |
   | L3 | L2 + L1's stall settings |
   | L4 | L1 + `eval_dtype: float32` |
   | L5 | L1 + `history_size` 20 |

   12 runs, in the order L0-A, L0-B, L1, L3, L4, L2, L5 (A then B each).
3. **Throughput** (family `sandbox`, `bench.py throughput`): from `R05-adam-A`, L0 for 10 outer steps, `eval_every=0`.
   - (a) `nl_chunk` 120000 vs 240000, one process at a time: s per evaluation (`lbfgs_wall_s` / `lbfgs_function_evals`) and peak memory (`gpu_mem_alloc_peak`, `gpu_mem_reserved_peak`).
   - (b) two identical processes (`nl_chunk` 120000) started together vs the single 120000 run of (a): total evaluations per second (sum of the two processes' evaluations / `lbfgs_wall_s`).

## Measurements (sweep measure steps, `results/`)

Per L-BFGS run (`lbfgs_A.csv`, `lbfgs_B.csv`; 401 times):
- wall time `wall_s` (whole run) and `lbfgs_wall_s` (the L-BFGS stage, tracker calls included);
- `lbfgs_function_evals`, `stopped_early_at`;
- final loss terms (`total`, `ch_nonlocal`, `ch_ic`, `ch_bc`, from `meta.json` `final`);
- `rel_l2_u`, `h1_rel_max` (evaluator);
- `lag_front` (A) / `lag` (B), reference minus network position at $T$;
- `E_drift` (conservation).

Curves (`curves_long.csv`): loss `total` and `rel_l2_u` every 10 outer steps against training time `time_s`; figures `curves_A.png`, `curves_B.png`.

Time to target (`bench.py decide`): first `time_s` at which the logged loss is $\le 1.1\times$ L0's final loss `total` on the same config, or "never".

## V0

`R05-L0-A` and `R05-L0-B` must reproduce `rel_l2_u` 0.2001 and 0.0640 within 0.002; if not, the difference is reported.

## Decision (`bench.py decide`, appended to `results/RESULTS.md`)

- A variant passes if, on both A and B: `rel_l2_u` $\le$ L0's $+\max(0.005,\ 0.05\times$ L0's$)$; `ch_nonlocal` $\le 1.5\times$ L0's; `wall_s` $\le 0.7\times$ L0's. The fastest passing variant by total `wall_s` over A and B is chosen.
- Step 3a: use 240000 if s per evaluation is at least 10% lower ($\le 0.9\times$ the 120000 value) and the reserved peak is $<4500$ MiB; else 120000.
- Step 3b: if two processes give $\ge 1.4\times$ the evaluations per second of one, record "recommend `--jobs 2`".
- Output: `configs/optim/peakon_fast.yaml` (`peakon.yaml` with the chosen variant's L-BFGS keys, the `nl_chunk` choice and the `--jobs` advice in comments), only if a variant passed; otherwise no config.
- Commits: `R05: results`, and `R05: peakon_fast optimiser config` if the config is created.

## Running

Queued by `../R05_chain.sh` in tmux session `r05` (log `../R05_chain.log`, failure file `../R05_chain_failed.txt`): it waits for E11 to finish, merges `r05` into `main`, runs `pytest -q -x`, then

```
python -m bpinn.sweep experiments/R05_lbfgs/spec.yaml --jobs 1
python experiments/R05_lbfgs/bench.py throughput
python experiments/R05_lbfgs/bench.py decide
```

and commits.
