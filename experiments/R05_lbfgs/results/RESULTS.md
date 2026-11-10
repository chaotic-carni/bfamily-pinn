# R05 results

| id | result |
|---|---|

## Predictions



## Tables

### A (two peaks): L-BFGS variants from R05-adam-A; wall_s = whole run, lbfgs_wall_s = L-BFGS stage; total and terms = final losses on the training batch

| variant | run_name | wall_s | lbfgs_wall_s | lbfgs_function_evals | stopped_early_at | total | ch_nonlocal | ch_ic | ch_bc | rel_l2_u | h1_rel_max | lag_front | lag_rear | E_drift | gpu_mem_reserved_peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L0 | R05-L0-A | 3959 | 3952 | 4600 | n/a | 4.408e-06 | 4.165e-06 | 2.298e-07 | 1.309e-08 | 0.2001 | 0.8314 | 0.4828 | 0.3448 | 0.0804 | 1112 |
| L1 | R05-L1-A | 3962 | 3956 | 4600 | n/a | 4.408e-06 | 4.165e-06 | 2.298e-07 | 1.309e-08 | 0.2001 | 0.8314 | 0.4828 | 0.3448 | 0.0804 | 1112 |
| L2 | R05-L2-A | 3384 | 3377 | 4000 | n/a | 1.098e-04 | 8.317e-05 | 2.640e-05 | 2.373e-07 | 0.4913 | 1.1318 | n/a | -5.0416 | 0.2228 | 1104 |
| L3 | R05-L3-A | 3381 | 3375 | 4000 | n/a | 1.098e-04 | 8.317e-05 | 2.640e-05 | 2.373e-07 | 0.4913 | 1.1318 | n/a | -5.0416 | 0.2228 | 1104 |
| L4 | R05-L4-A | 668 | 661 | 4595 | n/a | 4.502e-06 | 4.212e-06 | 2.774e-07 | 1.271e-08 | 0.2056 | 0.8389 | 0.4959 | 0.3529 | 0.0807 | 604 |
| L5 | R05-L5-A | 4941 | 4933 | 4623 | n/a | 8.319e-06 | 7.595e-06 | 7.066e-07 | 1.744e-08 | 0.2353 | 0.8877 | 0.5840 | 0.4329 | 0.1012 | 1106 |

### B (one peak, p = 2, T = 5): L-BFGS variants from R05-adam-B

| variant | run_name | wall_s | lbfgs_wall_s | lbfgs_function_evals | stopped_early_at | total | ch_nonlocal | ch_ic | ch_bc | rel_l2_u | h1_rel_max | lag | E_drift | gpu_mem_reserved_peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L0 | R05-L0-B | 3765 | 3759 | 4404 | n/a | 7.183e-07 | 6.579e-07 | 4.903e-08 | 1.140e-08 | 0.0640 | 0.4517 | 0.1185 | 0.0199 | 1112 |
| L1 | R05-L1-B | 3757 | 3750 | 4404 | n/a | 7.183e-07 | 6.579e-07 | 4.903e-08 | 1.140e-08 | 0.0640 | 0.4517 | 0.1185 | 0.0199 | 1112 |
| L2 | R05-L2-B | 3927 | 3918 | 4000 | n/a | 1.645e-06 | 1.321e-06 | 2.587e-07 | 6.571e-08 | 0.0752 | 0.4869 | 0.1380 | 0.0243 | 1112 |
| L3 | R05-L3-B | 3412 | 3405 | 4000 | n/a | 1.645e-06 | 1.321e-06 | 2.587e-07 | 6.571e-08 | 0.0752 | 0.4869 | 0.1380 | 0.0243 | 1112 |
| L4 | R05-L4-B | 163 | 156 | 1070 | 54 | 9.789e-07 | 8.931e-07 | 6.954e-08 | 1.625e-08 | 0.0673 | 0.4625 | 0.1237 | 0.0214 | 604 |
| L5 | R05-L5-B | 4105 | 4097 | 4853 | n/a | 8.428e-07 | 7.830e-07 | 4.616e-08 | 1.359e-08 | 0.0654 | 0.4565 | 0.1211 | 0.0202 | 1108 |

## Plots

![curves_A](curves_A.png)

![curves_B](curves_B.png)

## Run folders used

- `R05-L0-A`: `runs/failure_study/2026-11-09_22-16-14_mlp_peakon2_s0`
- `R05-L1-A`: `runs/failure_study/2026-11-10_00-25-19_mlp_peakon2_s0`
- `R05-L2-A`: `runs/failure_study/2026-11-10_04-42-06_mlp_peakon2_s0`
- `R05-L3-A`: `runs/failure_study/2026-11-10_02-34-20_mlp_peakon2_s0`
- `R05-L4-A`: `runs/failure_study/2026-11-10_04-27-54_mlp_peakon2_s0`
- `R05-L5-A`: `runs/failure_study/2026-11-10_06-44-31_mlp_peakon2_s0`
- `R05-L0-B`: `runs/failure_study/2026-11-09_23-22-23_mlp_peakon1p2_s0`
- `R05-L1-B`: `runs/failure_study/2026-11-10_01-31-32_mlp_peakon1p2_s0`
- `R05-L2-B`: `runs/failure_study/2026-11-10_05-38-42_mlp_peakon1p2_s0`
- `R05-L3-B`: `runs/failure_study/2026-11-10_03-30-51_mlp_peakon1p2_s0`
- `R05-L4-B`: `runs/failure_study/2026-11-10_04-39-13_mlp_peakon1p2_s0`
- `R05-L5-B`: `runs/failure_study/2026-11-10_08-07-11_mlp_peakon1p2_s0`

## R05 decision (bench.py)

### V0: L0 reproduces E10

`rel_l2_u` of `R05-L0-A` / `R05-L0-B` against `E10-u-p2 s0` / `E10-u-p1h s0`; tolerance 0.002.

| config | run | rel_l2_u | E10 | difference | V0 |
|---|---|---|---|---|---|
| A | R05-L0-A | 0.2001 | 0.2001 | +0.0000 | PASS |
| B | R05-L0-B | 0.0640 | 0.0640 | -0.0000 | PASS |

### Variants against L0

Pass on a config: `rel_l2_u` $\le$ L0's $+\max(0.005, 0.05\times$ L0's$)$; `ch_nonlocal` $\le 1.5\times$ L0's; `wall_s` (whole run) $\le 0.7\times$ L0's. Time to target: first training time `time_s` (curves, every 10 outer steps) at which the logged loss $\le 1.1\times$ L0's final loss (`total`) on the same config, else never.

| variant | config | wall_s | lbfgs_wall_s | evals | stopped_early_at | rel_l2_u | rel_l2_u limit | ch_nonlocal | ch_nonlocal / L0 | wall / L0 | lag | time to target (s) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L0 | A | 3959 | 3952 | 4600 | n/a | 0.2001 | 0.2102 | 4.165e-06 | 1.000 | 1.000 | 0.4828 | 3770 | - |
| L0 | B | 3765 | 3759 | 4404 | n/a | 0.0640 | 0.0690 | 6.579e-07 | 1.000 | 1.000 | 0.1185 | 1010 | - |
| L1 | A | 3962 | 3956 | 4600 | n/a | 0.2001 | 0.2102 | 4.165e-06 | 1.000 | 1.001 | 0.4828 | 3775 | FAIL |
| L1 | B | 3757 | 3750 | 4404 | n/a | 0.0640 | 0.0690 | 6.579e-07 | 1.000 | 0.998 | 0.1185 | 1011 | FAIL |
| L2 | A | 3384 | 3377 | 4000 | n/a | 0.4913 | 0.2102 | 8.317e-05 | 19.970 | 0.855 | n/a | never | FAIL |
| L2 | B | 3927 | 3918 | 4000 | n/a | 0.0752 | 0.0690 | 1.321e-06 | 2.007 | 1.043 | 0.1380 | never | FAIL |
| L3 | A | 3381 | 3375 | 4000 | n/a | 0.4913 | 0.2102 | 8.317e-05 | 19.970 | 0.854 | n/a | never | FAIL |
| L3 | B | 3412 | 3405 | 4000 | n/a | 0.0752 | 0.0690 | 1.321e-06 | 2.007 | 0.906 | 0.1380 | never | FAIL |
| L4 | A | 668 | 661 | 4595 | n/a | 0.2056 | 0.2102 | 4.212e-06 | 1.011 | 0.169 | 0.4959 | 632 | PASS |
| L4 | B | 163 | 156 | 1070 | 54 | 0.0673 | 0.0690 | 8.931e-07 | 1.357 | 0.043 | 0.1237 | never | PASS |
| L5 | A | 4941 | 4933 | 4623 | n/a | 0.2353 | 0.2102 | 7.595e-06 | 1.824 | 1.248 | 0.5840 | never | FAIL |
| L5 | B | 4105 | 4097 | 4853 | n/a | 0.0654 | 0.0690 | 7.830e-07 | 1.190 | 1.090 | 0.1211 | never | FAIL |

`lag` is `lag_front` for A and `lag` for B; `E_drift` and the other terms are in the tables above.

### Step 3: throughput (sandbox, from `R05-adam-A`, L0 for 10 outer steps, `eval_every=0`)

s per evaluation = `lbfgs_wall_s` / `lbfgs_function_evals`; memory = `gpu_mem_alloc_peak` / `gpu_mem_reserved_peak` (MiB, `torch.cuda` peaks over the run). Two processes: the sum of the two processes' evaluations per second (both started together).

| run | nl_chunk | processes | status | evals | lbfgs_wall_s | s / eval | evals / s | alloc peak | reserved peak | folder |
|---|---|---|---|---|---|---|---|---|---|---|
| c120k | 120000 | 1 | finished | 222 | 190.1 | 0.8561 | 1.168 | 1062 | 1132 | runs/sandbox/2026-11-10_09-17-55_mlp_peakon2_s0 |
| c240k | 240000 | 1 | finished | 223 | 191.7 | 0.8598 | 1.163 | 2064 | 2188 | runs/sandbox/2026-11-10_09-21-17_mlp_peakon2_s0 |
| par1 | 120000 | 2 | finished | 222 | 543.1 | 2.4465 | 0.409 | 1062 | 1132 | runs/sandbox/2026-11-10_09-24-40_mlp_peakon2_s0 |
| par2 | 120000 | 2 | finished | 222 | 543.1 | 2.4465 | 0.409 | 1062 | 1132 | runs/sandbox/2026-11-10_09-24-40_mlp_peakon2_s0 |

- 3a: s/eval 240000 / 120000 = 1.004 (rule: $\le 0.9$), reserved peak at 240000 = 2188 MiB (rule: $<4500$): use `nl_chunk` 120000.
- 3b: two processes / one = 0.817 / 1.168 = 0.700 evaluations per second (rule: $\ge 1.4$): keep `--jobs 1`.

### Decision

Passing variants (total `wall_s` over A and B): L4 831 s.
Chosen: **L4** (fastest passing), written to `configs/optim/peakon_fast.yaml` with `nl_chunk` 120000 noted.

Not passing: L1, L2, L3, L5.
