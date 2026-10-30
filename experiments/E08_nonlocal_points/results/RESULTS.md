# E08 results

| id | result |
|---|---|
| P14a | PASS |
| P14b | PASS |
| P14c | FAIL |
| P14d | FAIL |

## Predictions

### P14a: One peak stays accurate on new points. `E08-p1` final `rel_l2_u` and $|\hat q(T)-5|$, threshold: all 3 `rel_l2_u` $<0.05$ and $|\hat q(T)-5|<0.1$

| group | run_name | col_seed | rel_l2_u | q_T | dq |
|---|---|---|---|---|---|
| E08-p1 | E08-p1 j0 | 101 | 0.0111 | 4.9749 | 0.0251 |
| E08-p1 | E08-p1 j1 | 202 | 0.0164 | 4.9749 | 0.0251 |
| E08-p1 | E08-p1 j2 | 303 | 0.0393 | 4.9266 | 0.0734 |

all of:

- `all_lt`: PASS; `rel_l2_u` < 0.05 for every row

- `all_lt`: PASS; `dq` < 0.1 for every row

**PASS**

### P14b: Better than the strong form on the same point set. Final `rel_l2_u` of `E08-p1` vs `E06-p1-soft` and `E08-p2` vs `E06-p2-soft`, paired by `col_seed` (`ratio` = E08 / E06), threshold: every `ratio` $<0.5$

| case | col_seed | e08_rel_l2_u | e06_rel_l2_u | ratio | met |
|---|---|---|---|---|---|
| p1 | 101 | 0.0111 | 0.1965 | 0.0563 | yes |
| p1 | 202 | 0.0164 | 0.1267 | 0.1290 | yes |
| p1 | 303 | 0.0393 | 0.1819 | 0.2162 | yes |
| p2 | 101 | 0.2297 | 0.5897 | 0.3896 | yes |
| p2 | 202 | 0.2022 | 0.7030 | 0.2876 | yes |
| p2 | 303 | 0.2338 | 0.7270 | 0.3216 | yes |

threshold: `ratio` < 0.5 for every row

**PASS**

### P14c: Two peaks stay well below the strong form and do not merge. `E08-p2` final `rel_l2_u` and `frac_missing` $=$ `n_missing` / `n_times` over $t\in[1,7]$, threshold: all 3 `rel_l2_u` $<0.4$ and `frac_missing` $<0.5$

| group | run_name | col_seed | rel_l2_u | n_missing | n_times | frac_missing |
|---|---|---|---|---|---|---|
| E08-p2 | E08-p2 j0 | 101 | 0.2297 | 115 | 301 | 0.3821 |
| E08-p2 | E08-p2 j1 | 202 | 0.2022 | 50 | 301 | 0.1661 |
| E08-p2 | E08-p2 j2 | 303 | 0.2338 | 210 | 301 | 0.6977 |

all of:

- `all_lt`: PASS; `rel_l2_u` < 0.4 for every row

- `all_lt`: FAIL; `frac_missing` < 0.5 for every row

**FAIL**

### P14d: Energy holds. Max relative drift of $E$ (`E_drift`), all `E08` runs, threshold: all $<0.1$

| group | run_name | col_seed | E_drift | E0_rel | M_drift | met |
|---|---|---|---|---|---|---|
| E08-p1 | E08-p1 j0 | 101 | 0.0109 | 1.0003 | 0.0010 | yes |
| E08-p1 | E08-p1 j1 | 202 | 0.0178 | 0.9960 | 0.0011 | yes |
| E08-p1 | E08-p1 j2 | 303 | 0.0215 | 0.9817 | 0.0007 | yes |
| E08-p2 | E08-p2 j0 | 101 | 0.1038 | 0.9772 | 0.0088 | no |
| E08-p2 | E08-p2 j1 | 202 | 0.0795 | 0.9765 | 0.0059 | yes |
| E08-p2 | E08-p2 j2 | 303 | 0.0784 | 0.9787 | 0.0217 | yes |

threshold: `E_drift` < 0.1 for every row

**FAIL**

## Tables

### one peak, soft IC (each run on its own case, 201 times): E08 next to E07 soft and the E06 strong-form soft runs; nl_total = ch_nonlocal + ch_ic + ch_bc

| col_seed | group | run_name | loss_form | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | h_0 | q_T | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 101 | E08-p1 | E08-p1 j0 | nonlocal | 0.0111 | 0.1793 | 1.063e+00 | 1.063e+00 | 1.866e-07 | 1.138e-08 | 2.611e-07 | 4.591e-07 | 0.9954 | 4.9749 | 4.9749 | 1.0003 | 0.0109 | 0.0010 | 2140 |
| 101 | E06-p1-soft | E06-p1-soft j0 | strong | 0.1965 | 0.7458 | 1.410e-05 | 7.991e-06 | 5.955e-06 | 1.578e-07 | n/a | n/a | 0.9715 | 4.6158 | 4.6158 | 0.9557 | 0.1374 | 0.0669 | 970 |
| 202 | E08-p1 | E08-p1 j1 | nonlocal | 0.0164 | 0.2023 | 7.196e+00 | 7.196e+00 | 2.001e-07 | 5.828e-08 | 3.262e-07 | 5.847e-07 | 0.9938 | 4.9749 | 4.9749 | 0.9960 | 0.0178 | 0.0011 | 2144 |
| 202 | E06-p1-soft | E06-p1-soft j1 | strong | 0.1267 | 0.5849 | 2.890e-05 | 1.194e-05 | 1.679e-05 | 1.738e-07 | n/a | n/a | 0.9445 | 4.7575 | 4.7575 | 0.9118 | 0.0455 | 0.0152 | 536 |
| 303 | E08-p1 | E08-p1 j2 | nonlocal | 0.0393 | 0.3210 | 8.268e-01 | 8.268e-01 | 1.193e-06 | 1.852e-08 | 7.882e-07 | 2.000e-06 | 0.9824 | 4.9266 | 4.9266 | 0.9817 | 0.0215 | 0.0007 | 3877 |
| 303 | E06-p1-soft | E06-p1-soft j2 | strong | 0.1819 | 0.7226 | 3.739e-05 | 8.563e-06 | 2.874e-05 | 9.185e-08 | n/a | n/a | 0.9474 | 4.6326 | 4.6326 | 0.9114 | 0.1220 | 0.0598 | 511 |
| 12345 | E07-p1-soft | E07-p1-soft s0 | nonlocal | 0.0095 | 0.1685 | 2.978e+00 | 2.978e+00 | 1.113e-07 | 3.189e-08 | 2.126e-07 | 3.558e-07 | 0.9962 | 4.9780 | 4.9780 | 1.0009 | 0.0094 | 0.0018 | 2214 |
| 12345 | E07-p1-soft | E07-p1-soft s1 | nonlocal | 0.0103 | 0.1806 | 4.863e+00 | 4.863e+00 | 1.339e-07 | 2.163e-08 | 2.286e-07 | 3.841e-07 | 0.9958 | 4.9791 | 4.9791 | 0.9996 | 0.0150 | 0.0004 | 2155 |
| 12345 | E07-p1-soft | E07-p1-soft s2 | nonlocal | 0.0144 | 0.1966 | 2.175e+00 | 2.175e+00 | 8.243e-08 | 6.496e-09 | 2.385e-07 | 3.274e-07 | 0.9963 | 4.9707 | 4.9707 | 1.0009 | 0.0154 | 0.0002 | 2868 |

### two peaks, soft IC (each run on its own case, 401 times); nl_total = ch_nonlocal + ch_ic + ch_bc

| col_seed | group | run_name | loss_form | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | n_missing | n_times | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 101 | E08-p2 | E08-p2 j0 | nonlocal | 0.2297 | 0.8840 | 6.077e+00 | 6.077e+00 | 2.018e-07 | 1.068e-08 | 2.875e-06 | 3.088e-06 | 115 | 301 | 16.0875 | 0.9772 | 0.1038 | 0.0088 | 2095 |
| 101 | E06-p2-soft | E06-p2-soft j0 | strong | 0.5897 | 1.1650 | 9.859e-04 | 6.068e-04 | 3.783e-04 | 8.299e-07 | n/a | n/a | 301 | 301 | 14.7226 | 0.9165 | 0.2363 | 0.0572 | 948 |
| 202 | E08-p2 | E08-p2 j1 | nonlocal | 0.2022 | 0.8331 | 2.929e+00 | 2.929e+00 | 2.009e-07 | 1.238e-08 | 3.055e-06 | 3.268e-06 | 50 | 301 | 16.1708 | 0.9765 | 0.0795 | 0.0059 | 2095 |
| 202 | E06-p2-soft | E06-p2-soft j1 | strong | 0.7030 | 1.1956 | 5.594e-04 | 3.345e-04 | 2.241e-04 | 7.640e-07 | n/a | n/a | 299 | 301 | 13.7642 | 0.9426 | 0.4263 | 0.0721 | 566 |
| 303 | E08-p2 | E08-p2 j2 | nonlocal | 0.2338 | 0.8605 | 2.907e+00 | 2.907e+00 | 1.743e-07 | 7.713e-09 | 2.305e-06 | 2.487e-06 | 210 | 301 | 16.1414 | 0.9787 | 0.0784 | 0.0217 | 3017 |
| 303 | E06-p2-soft | E06-p2-soft j2 | strong | 0.7270 | 1.1745 | 7.322e-04 | 4.392e-04 | 2.923e-04 | 7.240e-07 | n/a | n/a | 301 | 301 | 13.2988 | 0.9278 | 0.4205 | 0.1287 | 565 |
| 12345 | E07-p2-soft | E07-p2-soft s0 | nonlocal | 0.2123 | 0.8544 | 1.920e+00 | 1.920e+00 | 1.899e-07 | 8.255e-09 | 3.344e-06 | 3.543e-06 | 73 | 301 | 16.1332 | 0.9759 | 0.0872 | 0.0046 | 2114 |
| 12345 | E07-p2-soft | E07-p2-soft s1 | nonlocal | 0.1803 | 0.7924 | 4.827e+00 | 4.827e+00 | 2.024e-07 | 5.843e-09 | 3.159e-06 | 3.368e-06 | 53 | 301 | 16.2296 | 0.9780 | 0.0694 | 0.0059 | 2128 |
| 12345 | E07-p2-soft | E07-p2-soft s2 | nonlocal | 0.1878 | 0.8078 | 1.440e+00 | 1.440e+00 | 1.817e-07 | 5.574e-09 | 3.153e-06 | 3.340e-06 | 38 | 301 | 16.2100 | 0.9785 | 0.0741 | 0.0040 | 2627 |

## Plots

![p1_trajectories](p1_trajectories.png)

![p2_positions](p2_positions.png)

![p2_heights](p2_heights.png)

![p1_energy](p1_energy.png)

![p2_energy](p2_energy.png)

![train_curves](train_curves.png)

## Run folders used

- `E08-p1 j0`: `runs/failure_study/2026-10-30_02-15-46_mlp_peakon1_s0`
- `E08-p1 j1`: `runs/failure_study/2026-10-30_03-26-38_mlp_peakon1_s1`
- `E08-p1 j2`: `runs/failure_study/2026-10-30_04-37-36_mlp_peakon1_s2`
- `E07-p1-soft s0`: `runs/failure_study/2026-10-29_11-11-41_mlp_peakon1_s0`
- `E07-p1-soft s1`: `runs/failure_study/2026-10-29_13-50-56_mlp_peakon1_s1`
- `E07-p1-soft s2`: `runs/failure_study/2026-10-29_16-13-10_mlp_peakon1_s2`
- `E08-p2 j0`: `runs/failure_study/2026-10-30_02-51-34_mlp_peakon2_s0`
- `E08-p2 j1`: `runs/failure_study/2026-10-30_04-02-31_mlp_peakon2_s1`
- `E08-p2 j2`: `runs/failure_study/2026-10-30_05-42-29_mlp_peakon2_s2`
- `E07-p2-soft s0`: `runs/failure_study/2026-10-29_11-48-44_mlp_peakon2_s0`
- `E07-p2-soft s1`: `runs/failure_study/2026-10-29_14-26-59_mlp_peakon2_s1`
- `E07-p2-soft s2`: `runs/failure_study/2026-10-29_17-01-13_mlp_peakon2_s2`
- `E06-p1-soft j0`: `runs/failure_study/2026-10-29_09-01-40_mlp_peakon1_s0`
- `E06-p1-soft j1`: `runs/failure_study/2026-10-29_20-15-27_mlp_peakon1_s1`
- `E06-p1-soft j2`: `runs/failure_study/2026-10-29_22-54-43_mlp_peakon1_s2`
- `E06-p2-soft j0`: `runs/failure_study/2026-10-29_09-18-07_mlp_peakon2_s0`
- `E06-p2-soft j1`: `runs/failure_study/2026-10-29_20-24-31_mlp_peakon2_s1`
- `E06-p2-soft j2`: `runs/failure_study/2026-10-29_23-03-23_mlp_peakon2_s2`
