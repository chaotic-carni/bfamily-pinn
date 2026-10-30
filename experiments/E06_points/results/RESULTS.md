# E06 results

| id | result |
|---|---|
| P12a | PASS |
| P12b | PASS |
| P12c | PASS |
| P12d | FAIL |
| P12e | PASS |
| P12f | PASS |
| P12g | PASS |
| P12h | PASS |
| P12i | PASS |
| P12j | PASS |
| P12k | PASS |
| P12l | PASS |

## Predictions

### P12a: Exact-kink blindness holds on every point set. Scan `ch_pde` at $\varepsilon=0$, all $c$, each point set, threshold: all $<10^{-10}$

| col_seed | c | ch_pde | met |
|---|---|---|---|
| 101 | 0.0 | 1.447e-33 | yes |
| 101 | 0.1 | 1.469e-33 | yes |
| 101 | 0.2 | 1.401e-33 | yes |
| 101 | 0.3 | 1.149e-33 | yes |
| 101 | 0.4 | 1.105e-33 | yes |
| 101 | 0.5 | 1.532e-33 | yes |
| 101 | 0.6 | 1.423e-33 | yes |
| 101 | 0.7 | 1.492e-33 | yes |
| 101 | 0.8 | 1.505e-33 | yes |
| 101 | 0.9 | 1.732e-33 | yes |
| 101 | 1.0 | 1.506e-33 | yes |
| 101 | 1.1 | 1.711e-33 | yes |
| 101 | 1.2 | 1.596e-33 | yes |
| 101 | 1.3 | 1.556e-33 | yes |
| 101 | 1.4 | 1.916e-33 | yes |
| 101 | 1.5 | 1.907e-33 | yes |
| 101 | 1.6 | 1.929e-33 | yes |
| 101 | 1.7 | 1.571e-33 | yes |
| 101 | 1.8 | 1.576e-33 | yes |
| 101 | 1.9 | 1.641e-33 | yes |
| 101 | 2.0 | 1.416e-33 | yes |
| 202 | 0.0 | 1.844e-33 | yes |
| 202 | 0.1 | 1.461e-33 | yes |
| 202 | 0.2 | 1.581e-33 | yes |
| 202 | 0.3 | 1.913e-33 | yes |
| 202 | 0.4 | 1.853e-33 | yes |
| 202 | 0.5 | 1.765e-33 | yes |
| 202 | 0.6 | 1.549e-33 | yes |
| 202 | 0.7 | 1.507e-33 | yes |
| 202 | 0.8 | 1.667e-33 | yes |
| 202 | 0.9 | 2.109e-33 | yes |
| 202 | 1.0 | 1.372e-33 | yes |
| 202 | 1.1 | 1.561e-33 | yes |
| 202 | 1.2 | 1.536e-33 | yes |
| 202 | 1.3 | 1.415e-33 | yes |
| 202 | 1.4 | 1.445e-33 | yes |
| 202 | 1.5 | 1.249e-33 | yes |
| 202 | 1.6 | 1.303e-33 | yes |
| 202 | 1.7 | 1.574e-33 | yes |
| 202 | 1.8 | 1.510e-33 | yes |
| 202 | 1.9 | 1.514e-33 | yes |
| 202 | 2.0 | 1.259e-33 | yes |
| 303 | 0.0 | 1.358e-33 | yes |
| 303 | 0.1 | 1.656e-33 | yes |
| 303 | 0.2 | 1.381e-33 | yes |
| 303 | 0.3 | 1.652e-33 | yes |
| 303 | 0.4 | 1.736e-33 | yes |
| 303 | 0.5 | 1.279e-33 | yes |
| 303 | 0.6 | 1.436e-33 | yes |
| 303 | 0.7 | 1.461e-33 | yes |
| 303 | 0.8 | 1.480e-33 | yes |
| 303 | 0.9 | 1.291e-33 | yes |
| 303 | 1.0 | 1.425e-33 | yes |
| 303 | 1.1 | 1.453e-33 | yes |
| 303 | 1.2 | 1.912e-33 | yes |
| 303 | 1.3 | 1.559e-33 | yes |
| 303 | 1.4 | 1.331e-33 | yes |
| 303 | 1.5 | 1.433e-33 | yes |
| 303 | 1.6 | 1.238e-33 | yes |
| 303 | 1.7 | 1.971e-33 | yes |
| 303 | 1.8 | 1.308e-33 | yes |
| 303 | 1.9 | 1.544e-33 | yes |
| 303 | 2.0 | 2.132e-33 | yes |

threshold: `ch_pde` < 1e-10 for every row

**PASS**

### P12b: The smoothed loss still sees the speed. Scan $\arg\min_c$ `ch_pde` at $\varepsilon\in\{0.1,0.03\}$, each point set, threshold: within $\pm0.25$ of 1

all of:

- `argmin_within`: PASS; $\arg\min$ over `c` of `ch_pde` in [0.75, 1.25] for every `eps`

| eps | argmin c | min ch_pde | within |
|---|---|---|---|
| 0.03 | 1.0 | 3.854e-01 | yes |
| 0.1 | 1.1 | 1.477e-01 | yes |

- `argmin_within`: PASS; $\arg\min$ over `c` of `ch_pde` in [0.75, 1.25] for every `eps`

| eps | argmin c | min ch_pde | within |
|---|---|---|---|
| 0.03 | 1.0 | 1.092e+00 | yes |
| 0.1 | 1.1 | 1.160e-01 | yes |

- `argmin_within`: PASS; $\arg\min$ over `c` of `ch_pde` in [0.75, 1.25] for every `eps`

| eps | argmin c | min ch_pde | within |
|---|---|---|---|
| 0.03 | 1.0 | 7.885e-01 | yes |
| 0.1 | 1.1 | 1.430e-01 | yes |

**PASS**

### P12c: The loss prefers the trained answer over the near-true networks on every point set. Compare: mean `total` of near-true vs the E06 soft run on the same point set, p1 and p2, threshold: near-true $\geq 100\times$ trained, for every point set and both cases

| case | col_seed | group | run_name | total | ch_pde | ch_ic | ch_bc | rel_l2_u |
|---|---|---|---|---|---|---|---|---|
| p1 | 101 | near-true | E01-T2-soft s0 | 1.676e+00 | 1.676e+00 | 1.292e-06 | 1.730e-07 | 0.0036 |
| p1 | 101 | near-true | E01-T2-soft s1 | 1.596e+00 | 1.596e+00 | 3.537e-06 | 1.870e-07 | 0.0066 |
| p1 | 101 | near-true | E01-T2-soft s2 | 5.880e-01 | 5.880e-01 | 6.802e-06 | 3.659e-07 | 0.0093 |
| p1 | 101 | trained | E06-p1-soft j0 | 1.410e-05 | 7.991e-06 | 5.955e-06 | 1.578e-07 | 0.1965 |
| p1 | 202 | near-true | E01-T2-soft s0 | 2.181e+00 | 2.181e+00 | 1.292e-06 | 1.730e-07 | 0.0036 |
| p1 | 202 | near-true | E01-T2-soft s1 | 1.550e+00 | 1.550e+00 | 3.537e-06 | 1.870e-07 | 0.0066 |
| p1 | 202 | near-true | E01-T2-soft s2 | 4.991e-01 | 4.991e-01 | 6.802e-06 | 3.659e-07 | 0.0093 |
| p1 | 202 | trained | E06-p1-soft j1 | 2.890e-05 | 1.194e-05 | 1.679e-05 | 1.738e-07 | 0.1267 |
| p1 | 303 | near-true | E01-T2-soft s0 | 1.638e+00 | 1.638e+00 | 1.292e-06 | 1.730e-07 | 0.0036 |
| p1 | 303 | near-true | E01-T2-soft s1 | 1.355e+00 | 1.355e+00 | 3.537e-06 | 1.870e-07 | 0.0066 |
| p1 | 303 | near-true | E01-T2-soft s2 | 4.877e-01 | 4.877e-01 | 6.802e-06 | 3.659e-07 | 0.0093 |
| p1 | 303 | trained | E06-p1-soft j2 | 3.739e-05 | 8.563e-06 | 2.874e-05 | 9.185e-08 | 0.1819 |
| p2 | 101 | near-true | E03-T6-soft s0 | 1.512e+01 | 1.512e+01 | 1.513e-06 | 2.430e-08 | 0.0031 |
| p2 | 101 | near-true | E03-T6-soft s1 | 9.258e+00 | 9.258e+00 | 3.466e-06 | 1.943e-08 | 0.0031 |
| p2 | 101 | near-true | E03-T6-soft s2 | 2.985e+01 | 2.985e+01 | 3.605e-06 | 4.385e-08 | 0.0035 |
| p2 | 101 | trained | E06-p2-soft j0 | 9.859e-04 | 6.068e-04 | 3.783e-04 | 8.299e-07 | 0.5897 |
| p2 | 202 | near-true | E03-T6-soft s0 | 1.673e+01 | 1.673e+01 | 1.513e-06 | 2.430e-08 | 0.0031 |
| p2 | 202 | near-true | E03-T6-soft s1 | 1.996e+01 | 1.996e+01 | 3.466e-06 | 1.943e-08 | 0.0031 |
| p2 | 202 | near-true | E03-T6-soft s2 | 4.158e+01 | 4.158e+01 | 3.605e-06 | 4.385e-08 | 0.0035 |
| p2 | 202 | trained | E06-p2-soft j1 | 5.594e-04 | 3.345e-04 | 2.241e-04 | 7.640e-07 | 0.7030 |
| p2 | 303 | near-true | E03-T6-soft s0 | 9.557e+00 | 9.557e+00 | 1.513e-06 | 2.430e-08 | 0.0031 |
| p2 | 303 | near-true | E03-T6-soft s1 | 1.654e+01 | 1.654e+01 | 3.466e-06 | 1.943e-08 | 0.0031 |
| p2 | 303 | near-true | E03-T6-soft s2 | 3.286e+01 | 3.286e+01 | 3.605e-06 | 4.385e-08 | 0.0035 |
| p2 | 303 | trained | E06-p2-soft j2 | 7.322e-04 | 4.392e-04 | 2.923e-04 | 7.240e-07 | 0.7270 |

all of:

- `mean_ratio_ge`: PASS; mean of `total` over `case == "p1" and col_seed == 101 and group == "near-true"` $\geq$ 100 $\times$ mean over `case == "p1" and col_seed == 101 and group == "trained"`

mean over `case == "p1" and col_seed == 101 and group == "near-true"`: 1.287e+00 (n=3); mean over `case == "p1" and col_seed == 101 and group == "trained"`: 1.410e-05 (n=1); ratio 9.124e+04

- `mean_ratio_ge`: PASS; mean of `total` over `case == "p1" and col_seed == 202 and group == "near-true"` $\geq$ 100 $\times$ mean over `case == "p1" and col_seed == 202 and group == "trained"`

mean over `case == "p1" and col_seed == 202 and group == "near-true"`: 1.410e+00 (n=3); mean over `case == "p1" and col_seed == 202 and group == "trained"`: 2.890e-05 (n=1); ratio 4.878e+04

- `mean_ratio_ge`: PASS; mean of `total` over `case == "p1" and col_seed == 303 and group == "near-true"` $\geq$ 100 $\times$ mean over `case == "p1" and col_seed == 303 and group == "trained"`

mean over `case == "p1" and col_seed == 303 and group == "near-true"`: 1.160e+00 (n=3); mean over `case == "p1" and col_seed == 303 and group == "trained"`: 3.739e-05 (n=1); ratio 3.103e+04

- `mean_ratio_ge`: PASS; mean of `total` over `case == "p2" and col_seed == 101 and group == "near-true"` $\geq$ 100 $\times$ mean over `case == "p2" and col_seed == 101 and group == "trained"`

mean over `case == "p2" and col_seed == 101 and group == "near-true"`: 1.808e+01 (n=3); mean over `case == "p2" and col_seed == 101 and group == "trained"`: 9.859e-04 (n=1); ratio 1.833e+04

- `mean_ratio_ge`: PASS; mean of `total` over `case == "p2" and col_seed == 202 and group == "near-true"` $\geq$ 100 $\times$ mean over `case == "p2" and col_seed == 202 and group == "trained"`

mean over `case == "p2" and col_seed == 202 and group == "near-true"`: 2.609e+01 (n=3); mean over `case == "p2" and col_seed == 202 and group == "trained"`: 5.594e-04 (n=1); ratio 4.664e+04

- `mean_ratio_ge`: PASS; mean of `total` over `case == "p2" and col_seed == 303 and group == "near-true"` $\geq$ 100 $\times$ mean over `case == "p2" and col_seed == 303 and group == "trained"`

mean over `case == "p2" and col_seed == 303 and group == "near-true"`: 1.965e+01 (n=3); mean over `case == "p2" and col_seed == 303 and group == "trained"`: 7.322e-04 (n=1); ratio 2.684e+04

**PASS**

### P12d: One-peak soft answer unchanged. `E06-p1-soft` $\hat q(T)$ and $\hat h(0)$, threshold: all inside the bands $\hat q(T)\in[4.73,4.88]$, $\hat h(0)\in[0.918,0.975]$

| group | run_name | col_seed | q_T | h_0 |
|---|---|---|---|---|
| E06-p1-soft | E06-p1-soft j0 | 101 | 4.6158 | 0.9715 |
| E06-p1-soft | E06-p1-soft j1 | 202 | 4.7575 | 0.9445 |
| E06-p1-soft | E06-p1-soft j2 | 303 | 4.6326 | 0.9474 |

all of:

- `all_gt`: FAIL; `q_T` > 4.73 for every row

- `all_lt`: PASS; `q_T` < 4.88 for every row

- `all_gt`: PASS; `h_0` > 0.918 for every row

- `all_lt`: PASS; `h_0` < 0.975 for every row

**FAIL**

### P12e: Two-peak soft answer unchanged. `E06-p2-soft` final `rel_l2_u` and `frac_missing` $=$ `n_missing` / `n_times` over $t\in[1,7]$, threshold: all `rel_l2_u` $>0.5$ and `frac_missing` $>0.5$

| group | run_name | col_seed | rel_l2_u | n_missing | n_times | frac_missing |
|---|---|---|---|---|---|---|
| E06-p2-soft | E06-p2-soft j0 | 101 | 0.5897 | 301 | 301 | 1.0000 |
| E06-p2-soft | E06-p2-soft j1 | 202 | 0.7030 | 299 | 301 | 0.9934 |
| E06-p2-soft | E06-p2-soft j2 | 303 | 0.7270 | 301 | 301 | 1.0000 |

all of:

- `all_gt`: PASS; `rel_l2_u` > 0.5 for every row

- `all_gt`: PASS; `frac_missing` > 0.5 for every row

**PASS**

### P12f: Hard IC freezes the peaks on every point set. `E06-p*-hard` final `rel_l2_u` and global peak position at $T$ (`peak_pos_T`), threshold: all `rel_l2_u` $>1.0$ and $|$`peak_pos_T`$-0|<0.05$ (tallest initial peak at 0 in both cases)

| group | run_name | col_seed | rel_l2_u | peak_pos_T | dpos |
|---|---|---|---|---|---|
| E06-p1-hard | E06-p1-hard j0 | 101 | 1.1035 | -0.0000 | 0.0000 |
| E06-p1-hard | E06-p1-hard j1 | 202 | 1.1033 | -0.0000 | 0.0000 |
| E06-p1-hard | E06-p1-hard j2 | 303 | 1.1036 | -0.0000 | 0.0000 |
| E06-p2-hard | E06-p2-hard j0 | 101 | 1.2560 | 0.0003 | 0.0003 |
| E06-p2-hard | E06-p2-hard j1 | 202 | 1.2559 | 0.0003 | 0.0003 |
| E06-p2-hard | E06-p2-hard j2 | 303 | 1.2561 | 0.0003 | 0.0003 |

all of:

- `all_gt`: PASS; `rel_l2_u` > 1 for every row

- `all_lt`: PASS; `dpos` < 0.05 for every row

**PASS**

### P12g: One-peak warm start leaves the truth and lands in the band. `E06-p1-warm` start vs end `rel_l2_u` (`init_eval`, `end_eval`) and end $\hat q(T)$, threshold: end $>2\times$ start and $\hat q(T)\in[4.73,4.88]$, all 3

| group | run_name | col_seed | start_rel_l2_u | end_rel_l2_u | end_over_start | q_T |
|---|---|---|---|---|---|---|
| E06-p1-warm | E06-p1-warm j0 | 101 | 0.0036 | 0.1077 | 29.746 | 4.8037 |
| E06-p1-warm | E06-p1-warm j1 | 202 | 0.0066 | 0.1257 | 19.157 | 4.7733 |
| E06-p1-warm | E06-p1-warm j2 | 303 | 0.0093 | 0.1217 | 13.029 | 4.7806 |

all of:

- `all_gt`: PASS; `end_over_start` > 2 for every row

- `all_gt`: PASS; `q_T` > 4.73 for every row

- `all_lt`: PASS; `q_T` < 4.88 for every row

**PASS**

### P12h: Two-peak warm start leaves the truth. `E06-p2-warm` start vs end `rel_l2_u` (`init_eval`, `end_eval`), threshold: end $>2\times$ start, all 3

| group | run_name | col_seed | start_rel_l2_u | end_rel_l2_u | end_over_start | met |
|---|---|---|---|---|---|---|
| E06-p2-warm | E06-p2-warm j0 | 101 | 0.0031 | 0.1738 | 56.630 | yes |
| E06-p2-warm | E06-p2-warm j1 | 202 | 0.0031 | 0.4693 | 149.819 | yes |
| E06-p2-warm | E06-p2-warm j2 | 303 | 0.0035 | 0.1539 | 44.460 | yes |

threshold: `end_over_start` > 2 for every row

**PASS**

### P12i: IC weight raises the starting height. `E06-p1-soft`, `-ic10`, `-ic100` mean $\hat h(0)$, threshold: strictly increasing over weights 1 → 10 → 100

| group | run_name | col_seed | ic_w | h_0 |
|---|---|---|---|---|
| E06-p1-soft | E06-p1-soft j0 | 101 | 1 | 0.9715 |
| E06-p1-soft | E06-p1-soft j1 | 202 | 1 | 0.9445 |
| E06-p1-soft | E06-p1-soft j2 | 303 | 1 | 0.9474 |
| E06-p1-ic10 | E06-p1-ic10 j0 | 101 | 10 | 0.9755 |
| E06-p1-ic10 | E06-p1-ic10 j1 | 202 | 10 | 0.9724 |
| E06-p1-ic10 | E06-p1-ic10 j2 | 303 | 10 | 0.9730 |
| E06-p1-ic100 | E06-p1-ic100 j0 | 101 | 100 | 0.9939 |
| E06-p1-ic100 | E06-p1-ic100 j1 | 202 | 100 | 0.9847 |
| E06-p1-ic100 | E06-p1-ic100 j2 | 303 | 100 | 0.9800 |

threshold: `h_0` strictly increasing over `ic_w` taken ascending (means over equal keys)

| ic_w | n | mean h_0 |
|---|---|---|
| 1 | 3 | 0.9545 |
| 10 | 3 | 0.9736 |
| 100 | 3 | 0.9862 |

**PASS**

### P12j: Depth 8 starts sharper than depth 4 on one peak. Mean $\hat h(0)$: `E06-p1-d8` vs `E06-p1-soft`, threshold: d8 mean $>$ soft mean

| n | mean_h0_d8 | mean_h0_soft | diff | met |
|---|---|---|---|---|
| 6 | 0.9562 | 0.9545 | 0.0018 | yes |

threshold: `diff` > 0 for every row

**PASS**

### P12k: Depth 8 and longer training do not fix two peaks. `E06-p2-d8`, `E06-p2-long` final `rel_l2_u`, threshold: all $>0.5$

| group | run_name | col_seed | rel_l2_u | met |
|---|---|---|---|---|
| E06-p2-d8 | E06-p2-d8 j0 | 101 | 0.6900 | yes |
| E06-p2-d8 | E06-p2-d8 j1 | 202 | 0.6141 | yes |
| E06-p2-d8 | E06-p2-d8 j2 | 303 | 0.7119 | yes |
| E06-p2-long | E06-p2-long j0 | 101 | 0.7470 | yes |
| E06-p2-long | E06-p2-long j1 | 202 | 0.7750 | yes |
| E06-p2-long | E06-p2-long j2 | 303 | 0.8870 | yes |

threshold: `rel_l2_u` > 0.5 for every row

**PASS**

### P12l: Longer training lowers the two-peak loss. Mean final `total` under `ch_field`: `E06-p2-long` vs `E06-p2-soft`, threshold: soft mean $\geq$ long mean

| group | run_name | col_seed | total | ch_pde | ch_ic | ch_bc |
|---|---|---|---|---|---|---|
| E06-p2-soft | E06-p2-soft j0 | 101 | 9.859e-04 | 6.068e-04 | 3.783e-04 | 8.299e-07 |
| E06-p2-soft | E06-p2-soft j1 | 202 | 5.594e-04 | 3.345e-04 | 2.241e-04 | 7.640e-07 |
| E06-p2-soft | E06-p2-soft j2 | 303 | 7.322e-04 | 4.392e-04 | 2.923e-04 | 7.240e-07 |
| E06-p2-long | E06-p2-long j0 | 101 | 7.091e-05 | 4.579e-05 | 2.502e-05 | 9.480e-08 |
| E06-p2-long | E06-p2-long j1 | 202 | 7.462e-05 | 3.515e-05 | 3.941e-05 | 6.724e-08 |
| E06-p2-long | E06-p2-long j2 | 303 | 1.084e-04 | 8.390e-05 | 2.419e-05 | 2.989e-07 |

threshold: mean of `total` over `group == "E06-p2-soft"` $\geq$ 1 $\times$ mean over `group == "E06-p2-long"`

mean over `group == "E06-p2-soft"`: 7.592e-04 (n=3); mean over `group == "E06-p2-long"`: 8.464e-05 (n=3); ratio 8.970e+00

**PASS**

## Tables

### one peak, soft IC (each run on its own case and point set, 201 times), one row per run

| group | run_name | col_seed | ic_w | depth | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | h_0 | q_T | peak_pos_T | start_rel_l2_u | end_rel_l2_u | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E06-p1-soft | E06-p1-soft j0 | 101 | 1 | 4 | 0.1965 | 0.7458 | 1.410e-05 | 7.991e-06 | 5.955e-06 | 1.578e-07 | 0.9715 | 4.6158 | 4.6158 | 1.0483 | 0.1965 | 0.9557 | 0.1374 | 0.0669 | 970 |
| E06-p1-soft | E06-p1-soft j1 | 202 | 1 | 4 | 0.1267 | 0.5849 | 2.890e-05 | 1.194e-05 | 1.679e-05 | 1.738e-07 | 0.9445 | 4.7575 | 4.7575 | 0.8951 | 0.1267 | 0.9118 | 0.0455 | 0.0152 | 536 |
| E06-p1-soft | E06-p1-soft j2 | 303 | 1 | 4 | 0.1819 | 0.7226 | 3.739e-05 | 8.563e-06 | 2.874e-05 | 9.185e-08 | 0.9474 | 4.6326 | 4.6326 | 1.2496 | 0.1819 | 0.9114 | 0.1220 | 0.0598 | 511 |
| E06-p1-warm | E06-p1-warm j0 | 101 | 1 | 4 | 0.1077 | 0.5298 | 2.210e-05 | 6.929e-06 | 1.513e-05 | 3.832e-08 | 0.9559 | 4.8037 | 4.8037 | 0.0036 | 0.1077 | 0.9302 | 0.0317 | 0.0102 | 595 |
| E06-p1-warm | E06-p1-warm j1 | 202 | 1 | 4 | 0.1257 | 0.5841 | 2.389e-05 | 4.672e-06 | 1.915e-05 | 6.736e-08 | 0.9430 | 4.7733 | 4.7733 | 0.0066 | 0.1257 | 0.9070 | 0.0164 | 0.0045 | 560 |
| E06-p1-warm | E06-p1-warm j2 | 303 | 1 | 4 | 0.1217 | 0.5695 | 2.711e-05 | 6.514e-06 | 2.052e-05 | 7.585e-08 | 0.9397 | 4.7806 | 4.7806 | 0.0093 | 0.1217 | 0.9013 | 0.0093 | 0.0181 | 503 |
| E06-p1-ic10 | E06-p1-ic10 j0 | 101 | 10 | 4 | 0.0516 | 0.2931 | 3.859e-05 | 3.426e-05 | 3.495e-06 | 8.357e-07 | 0.9755 | 4.9339 | 4.9339 | 1.0483 | 0.0516 | 0.9631 | 0.0110 | 0.0614 | 665 |
| E06-p1-ic10 | E06-p1-ic10 j1 | 202 | 10 | 4 | 0.0354 | 0.2201 | 1.866e-05 | 1.528e-05 | 3.246e-06 | 1.368e-07 | 0.9724 | 4.9675 | 4.9675 | 0.8951 | 0.0354 | 0.9567 | 0.0309 | 0.0217 | 518 |
| E06-p1-ic10 | E06-p1-ic10 j2 | 303 | 10 | 4 | 0.1223 | 0.6207 | 1.867e-05 | 1.509e-05 | 3.468e-06 | 1.112e-07 | 0.9730 | 4.7470 | 4.7470 | 1.2496 | 0.1223 | 0.9587 | 0.1292 | 0.0577 | 506 |
| E06-p1-ic100 | E06-p1-ic100 j0 | 101 | 100 | 4 | 0.0693 | 0.4570 | 3.298e-05 | 3.238e-05 | 4.891e-07 | 1.152e-07 | 0.9939 | 4.8657 | 4.8657 | 1.0483 | 0.0693 | 0.9947 | 0.0628 | 0.0086 | 682 |
| E06-p1-ic100 | E06-p1-ic100 j1 | 202 | 100 | 4 | 0.1535 | 0.6795 | 6.395e-05 | 6.149e-05 | 1.073e-06 | 1.384e-06 | 0.9847 | 5.2678 | 5.2678 | 0.8951 | 0.1535 | 0.9774 | 0.1659 | 0.0762 | 519 |
| E06-p1-ic100 | E06-p1-ic100 j2 | 303 | 100 | 4 | 0.0851 | 0.5339 | 7.581e-05 | 7.212e-05 | 1.753e-06 | 1.941e-06 | 0.9800 | 4.8100 | 4.8100 | 1.2496 | 0.0851 | 0.9710 | 0.1169 | 0.0572 | 508 |
| E06-p1-d8 | E06-p1-d8 j0 | 101 | 1 | 8 | 0.1862 | 0.7139 | 2.142e-05 | 9.626e-06 | 1.161e-05 | 1.835e-07 | 0.9637 | 4.6462 | 4.6462 | 1.2109 | 0.1862 | 0.9420 | 0.1132 | 0.0463 | 1233 |
| E06-p1-d8 | E06-p1-d8 j1 | 202 | 1 | 8 | 0.1234 | 0.5981 | 1.769e-05 | 3.381e-06 | 1.419e-05 | 1.181e-07 | 0.9523 | 4.7649 | 4.7649 | 1.3943 | 0.1234 | 0.9203 | 0.0486 | 0.0259 | 987 |
| E06-p1-d8 | E06-p1-d8 j2 | 303 | 1 | 8 | 0.1763 | 0.7241 | 1.802e-05 | 3.913e-06 | 1.406e-05 | 4.745e-08 | 0.9527 | 4.6231 | 4.6231 | 0.9899 | 0.1763 | 0.9225 | 0.1682 | 0.0681 | 987 |
| old-p1 | peakon1_field s0 | 12345 | 1 | 4 | 0.1256 | 0.5941 | 1.499e-05 | 3.475e-06 | 1.140e-05 | 1.130e-07 | 0.9506 | 4.7827 | 4.7827 | n/a | n/a | 0.9205 | 0.0246 | 0.0255 | 1045 |
| old-p1 | peakon1_field s1 | 12345 | 1 | 4 | 0.1185 | 0.5633 | 2.167e-05 | 6.728e-06 | 1.484e-05 | 1.110e-07 | 0.9457 | 4.7785 | 4.7785 | n/a | n/a | 0.9137 | 0.0330 | 0.0109 | 1047 |
| old-p1 | peakon1_field s2 | 12345 | 1 | 4 | 0.0961 | 0.4981 | 2.140e-05 | 6.739e-06 | 1.465e-05 | 1.483e-08 | 0.9479 | 4.8258 | 4.8258 | n/a | n/a | 0.9155 | 0.0008 | 0.0272 | 1044 |
| old-p1 | peakon1_field s3 | 12345 | 1 | 4 | 0.1136 | 0.5298 | 2.946e-05 | 8.691e-06 | 2.073e-05 | 4.332e-08 | 0.9381 | 4.8006 | 4.8006 | n/a | n/a | 0.9010 | 0.0086 | 0.0413 | 1015 |
| old-p1 | peakon1_field s4 | 12345 | 1 | 4 | 0.0944 | 0.4992 | 2.281e-05 | 8.390e-06 | 1.439e-05 | 3.195e-08 | 0.9545 | 4.8279 | 4.8279 | n/a | n/a | 0.9257 | 0.0208 | 0.0149 | 1034 |

### two peaks, soft IC (each run on its own case and point set, 401 times), one row per run; includes E06-p2-longwarm

| group | run_name | col_seed | depth | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | n_missing | n_times | peak_pos_T | start_rel_l2_u | end_rel_l2_u | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E06-p2-soft | E06-p2-soft j0 | 101 | 4 | 0.5897 | 1.1650 | 9.859e-04 | 6.068e-04 | 3.783e-04 | 8.299e-07 | 301 | 301 | 14.7226 | 1.0237 | 0.5897 | 0.9165 | 0.2363 | 0.0572 | 948 |
| E06-p2-soft | E06-p2-soft j1 | 202 | 4 | 0.7030 | 1.1956 | 5.594e-04 | 3.345e-04 | 2.241e-04 | 7.640e-07 | 299 | 301 | 13.7642 | 0.9412 | 0.7030 | 0.9426 | 0.4263 | 0.0721 | 566 |
| E06-p2-soft | E06-p2-soft j2 | 303 | 4 | 0.7270 | 1.1745 | 7.322e-04 | 4.392e-04 | 2.923e-04 | 7.240e-07 | 301 | 301 | 13.2988 | 1.1260 | 0.7270 | 0.9278 | 0.4205 | 0.1287 | 565 |
| E06-p2-warm | E06-p2-warm j0 | 101 | 4 | 0.1738 | 0.6797 | 1.358e-04 | 8.824e-05 | 4.726e-05 | 3.246e-07 | 153 | 301 | 16.2916 | 0.0031 | 0.1738 | 0.9398 | 0.0312 | 0.1221 | 677 |
| E06-p2-warm | E06-p2-warm j1 | 202 | 4 | 0.4693 | 1.0553 | 2.369e-04 | 9.709e-05 | 1.395e-04 | 3.504e-07 | 213 | 301 | 15.5716 | 0.0031 | 0.4693 | 0.9257 | 0.0972 | 0.1302 | 493 |
| E06-p2-warm | E06-p2-warm j2 | 303 | 4 | 0.1539 | 0.4453 | 3.691e-04 | 2.516e-04 | 1.138e-04 | 3.673e-06 | 52 | 301 | 16.8516 | 0.0035 | 0.1539 | 0.8916 | 0.2291 | 0.2773 | 562 |
| E06-p2-d8 | E06-p2-d8 j0 | 101 | 8 | 0.6900 | 1.1822 | 9.039e-04 | 5.994e-04 | 3.038e-04 | 7.570e-07 | 301 | 301 | 13.6286 | 1.1077 | 0.6900 | 0.9387 | 0.3821 | 0.1141 | 1135 |
| E06-p2-d8 | E06-p2-d8 j1 | 202 | 8 | 0.6141 | 1.1709 | 7.333e-04 | 3.388e-04 | 3.937e-04 | 9.046e-07 | 301 | 301 | 14.4401 | 1.2031 | 0.6141 | 0.9544 | 0.3576 | 0.1891 | 1034 |
| E06-p2-d8 | E06-p2-d8 j2 | 303 | 8 | 0.7119 | 1.1994 | 8.946e-04 | 5.792e-04 | 3.143e-04 | 1.067e-06 | 301 | 301 | 13.7429 | 0.9955 | 0.7119 | 0.9307 | 0.3484 | 0.1262 | 1142 |
| E06-p2-long | E06-p2-long j0 | 101 | 4 | 0.7470 | 1.2207 | 7.091e-05 | 4.579e-05 | 2.502e-05 | 9.480e-08 | 301 | 301 | 13.4523 | 1.0237 | 0.7470 | 0.9550 | 0.3795 | 0.1989 | 1641 |
| E06-p2-long | E06-p2-long j1 | 202 | 4 | 0.7750 | 1.1977 | 7.462e-05 | 3.515e-05 | 3.941e-05 | 6.724e-08 | 128 | 301 | 12.9870 | 0.9412 | 0.7750 | 0.9586 | 0.5893 | 0.2547 | 1594 |
| E06-p2-long | E06-p2-long j2 | 303 | 4 | 0.8870 | 1.0928 | 1.084e-04 | 8.390e-05 | 2.419e-05 | 2.989e-07 | 292 | 301 | 10.5003 | 1.1260 | 0.8870 | 0.9577 | 0.6513 | 0.3512 | 1546 |
| E06-p2-longwarm | E06-p2-longwarm j0 | 101 | 4 | 0.6022 | 1.0937 | 5.698e-05 | 3.815e-05 | 1.866e-05 | 1.641e-07 | 229 | 301 | 17.8231 | 0.0031 | 0.6022 | 0.9499 | 0.8129 | 0.3088 | 1582 |
| E06-p2-longwarm | E06-p2-longwarm j1 | 202 | 4 | 0.8838 | 1.1175 | 3.110e-05 | 1.601e-05 | 1.503e-05 | 6.913e-08 | 0 | 301 | 11.1616 | 0.0031 | 0.8838 | 0.9633 | 0.6383 | 0.2818 | 1638 |
| E06-p2-longwarm | E06-p2-longwarm j2 | 303 | 4 | 0.9996 | 1.4021 | 7.986e-05 | 4.986e-05 | 2.912e-05 | 8.837e-07 | 149 | 301 | 19.7693 | 0.0035 | 0.9996 | 0.9457 | 0.6678 | 0.4416 | 1512 |
| old-p2 | peakon2_field s0 | 12345 | 4 | 0.6758 | 1.1797 | 7.034e-04 | 4.000e-04 | 3.029e-04 | 3.910e-07 | 301 | 301 | 13.8017 | n/a | n/a | 0.8940 | 0.3549 | 0.1317 | 1040 |
| old-p2 | peakon2_field s1 | 12345 | 4 | 0.6728 | 1.1771 | 5.871e-04 | 3.199e-04 | 2.664e-04 | 7.716e-07 | 301 | 301 | 13.7756 | n/a | n/a | 0.9214 | 0.4441 | 0.1421 | 1040 |
| old-p2 | peakon2_field s2 | 12345 | 4 | 0.6851 | 1.1853 | 5.735e-04 | 3.354e-04 | 2.378e-04 | 3.005e-07 | 301 | 301 | 13.6482 | n/a | n/a | 0.9071 | 0.3930 | 0.0715 | 1039 |
| old-p2 | peakon2_field s3 | 12345 | 4 | 0.6851 | 1.1923 | 4.074e-04 | 2.323e-04 | 1.747e-04 | 3.939e-07 | 294 | 301 | 13.9927 | n/a | n/a | 0.9362 | 0.4799 | 0.1405 | 1060 |
| old-p2 | peakon2_field s4 | 12345 | 4 | 0.6572 | 1.1782 | 4.762e-04 | 2.693e-04 | 2.064e-04 | 4.803e-07 | 301 | 301 | 13.8817 | n/a | n/a | 0.9536 | 0.4180 | 0.0803 | 1017 |

### one peak, hard IC (201 times), one row per run

| group | run_name | col_seed | rel_l2_u | h1_rel_max | total | ch_pde | ch_bc | h_0 | q_T | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E06-p1-hard | E06-p1-hard j0 | 101 | 1.1035 | 1.4096 | 1.096e-08 | 3.397e-09 | 7.567e-09 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0001 | 0.0015 | 519 |
| E06-p1-hard | E06-p1-hard j1 | 202 | 1.1033 | 1.4094 | 1.438e-08 | 5.008e-09 | 9.376e-09 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0002 | 0.0007 | 532 |
| E06-p1-hard | E06-p1-hard j2 | 303 | 1.1036 | 1.4098 | 1.575e-08 | 5.428e-09 | 1.032e-08 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0002 | 0.0018 | 517 |
| old-p1-hard | peakon1_field_hard s0 | 12345 | 1.1035 | 1.4096 | 1.069e-08 | 3.134e-09 | 7.555e-09 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0001 | 0.0014 | 989 |
| old-p1-hard | peakon1_field_hard s1 | 12345 | 1.1033 | 1.4094 | 1.459e-08 | 5.218e-09 | 9.370e-09 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0003 | 0.0007 | 994 |
| old-p1-hard | peakon1_field_hard s2 | 12345 | 1.1034 | 1.4096 | 9.537e-09 | 2.770e-09 | 6.768e-09 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0001 | 0.0010 | 981 |
| old-p1-hard | peakon1_field_hard s3 | 12345 | 1.1033 | 1.4094 | 1.016e-08 | 2.386e-09 | 7.776e-09 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0000 | 0.0002 | 992 |
| old-p1-hard | peakon1_field_hard s4 | 12345 | 1.1034 | 1.4095 | 7.232e-09 | 1.399e-09 | 5.833e-09 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0000 | 0.0007 | 992 |

### two peaks, hard IC (401 times), one row per run

| group | run_name | col_seed | rel_l2_u | h1_rel_max | total | ch_pde | ch_bc | n_missing | n_times | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E06-p2-hard | E06-p2-hard j0 | 101 | 1.2560 | 1.4144 | 3.667e-08 | 8.037e-09 | 2.863e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0002 | 0.0021 | 572 |
| E06-p2-hard | E06-p2-hard j1 | 202 | 1.2559 | 1.4142 | 4.055e-08 | 9.751e-09 | 3.080e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0002 | 0.0007 | 464 |
| E06-p2-hard | E06-p2-hard j2 | 303 | 1.2561 | 1.4145 | 4.557e-08 | 1.104e-08 | 3.453e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0002 | 0.0024 | 611 |
| old-p2-hard | peakon2_field_hard s0 | 12345 | 1.2560 | 1.4144 | 3.635e-08 | 7.801e-09 | 2.855e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0002 | 0.0019 | 991 |
| old-p2-hard | peakon2_field_hard s1 | 12345 | 1.2559 | 1.4142 | 3.987e-08 | 9.734e-09 | 3.013e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0002 | 0.0008 | 983 |
| old-p2-hard | peakon2_field_hard s2 | 12345 | 1.2560 | 1.4144 | 3.138e-08 | 7.774e-09 | 2.360e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0001 | 0.0019 | 990 |
| old-p2-hard | peakon2_field_hard s3 | 12345 | 1.2558 | 1.4141 | 3.328e-08 | 4.514e-09 | 2.876e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0001 | 0.0002 | 994 |
| old-p2-hard | peakon2_field_hard s4 | 12345 | 1.2559 | 1.4143 | 3.172e-08 | 4.812e-09 | 2.691e-08 | 0 | 301 | 0.0003 | 1.0000 | 0.0000 | 0.0014 | 1006 |

### E06-p2-longwarm (no prediction), one row per run

| run_name | col_seed | start_rel_l2_u | end_rel_l2_u | rel_l2_u | total | ch_pde | ch_ic | ch_bc | n_missing | n_times | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E06-p2-longwarm j0 | 101 | 0.0031 | 0.6022 | 0.6022 | 5.698e-05 | 3.815e-05 | 1.866e-05 | 1.641e-07 | 229 | 301 | 1582 |
| E06-p2-longwarm j1 | 202 | 0.0031 | 0.8838 | 0.8838 | 3.110e-05 | 1.601e-05 | 1.503e-05 | 6.913e-08 | 0 | 301 | 1638 |
| E06-p2-longwarm j2 | 303 | 0.0035 | 0.9996 | 0.9996 | 7.986e-05 | 4.986e-05 | 2.912e-05 | 8.837e-07 | 149 | 301 | 1512 |

### scans: ch_pde and n_strip per point set

| col_seed | eps | c | ch_pde | n_strip |
|---|---|---|---|---|
| 101 | 0 | 0.0 | 1.447e-33 | n/a |
| 101 | 0 | 0.1 | 1.469e-33 | n/a |
| 101 | 0 | 0.2 | 1.401e-33 | n/a |
| 101 | 0 | 0.3 | 1.149e-33 | n/a |
| 101 | 0 | 0.4 | 1.105e-33 | n/a |
| 101 | 0 | 0.5 | 1.532e-33 | n/a |
| 101 | 0 | 0.6 | 1.423e-33 | n/a |
| 101 | 0 | 0.7 | 1.492e-33 | n/a |
| 101 | 0 | 0.8 | 1.505e-33 | n/a |
| 101 | 0 | 0.9 | 1.732e-33 | n/a |
| 101 | 0 | 1.0 | 1.506e-33 | n/a |
| 101 | 0 | 1.1 | 1.711e-33 | n/a |
| 101 | 0 | 1.2 | 1.596e-33 | n/a |
| 101 | 0 | 1.3 | 1.556e-33 | n/a |
| 101 | 0 | 1.4 | 1.916e-33 | n/a |
| 101 | 0 | 1.5 | 1.907e-33 | n/a |
| 101 | 0 | 1.6 | 1.929e-33 | n/a |
| 101 | 0 | 1.7 | 1.571e-33 | n/a |
| 101 | 0 | 1.8 | 1.576e-33 | n/a |
| 101 | 0 | 1.9 | 1.641e-33 | n/a |
| 101 | 0 | 2.0 | 1.416e-33 | n/a |
| 101 | 0.03 | 0.0 | 2.271e+03 | 28 |
| 101 | 0.03 | 0.1 | 1.583e+03 | 21 |
| 101 | 0.03 | 0.2 | 1.009e+03 | 22 |
| 101 | 0.03 | 0.3 | 8.195e+02 | 21 |
| 101 | 0.03 | 0.4 | 7.107e+02 | 24 |
| 101 | 0.03 | 0.5 | 5.830e+02 | 24 |
| 101 | 0.03 | 0.6 | 2.736e+02 | 26 |
| 101 | 0.03 | 0.7 | 1.793e+02 | 25 |
| 101 | 0.03 | 0.8 | 6.721e+01 | 27 |
| 101 | 0.03 | 0.9 | 2.989e+01 | 20 |
| 101 | 0.03 | 1.0 | 3.854e-01 | 20 |
| 101 | 0.03 | 1.1 | 1.300e+01 | 33 |
| 101 | 0.03 | 1.2 | 6.049e+01 | 28 |
| 101 | 0.03 | 1.3 | 3.082e+02 | 42 |
| 101 | 0.03 | 1.4 | 3.226e+02 | 29 |
| 101 | 0.03 | 1.5 | 7.066e+02 | 33 |
| 101 | 0.03 | 1.6 | 6.429e+02 | 28 |
| 101 | 0.03 | 1.7 | 7.174e+02 | 18 |
| 101 | 0.03 | 1.8 | 1.222e+03 | 26 |
| 101 | 0.03 | 1.9 | 1.409e+03 | 24 |
| 101 | 0.03 | 2.0 | 2.163e+03 | 27 |
| 101 | 0.1 | 0.0 | 6.931e+01 | 88 |
| 101 | 0.1 | 0.1 | 5.574e+01 | 74 |
| 101 | 0.1 | 0.2 | 4.066e+01 | 78 |
| 101 | 0.1 | 0.3 | 3.248e+01 | 82 |
| 101 | 0.1 | 0.4 | 2.644e+01 | 75 |
| 101 | 0.1 | 0.5 | 1.649e+01 | 72 |
| 101 | 0.1 | 0.6 | 1.270e+01 | 85 |
| 101 | 0.1 | 0.7 | 8.088e+00 | 77 |
| 101 | 0.1 | 0.8 | 4.419e+00 | 87 |
| 101 | 0.1 | 0.9 | 1.329e+00 | 87 |
| 101 | 0.1 | 1.0 | 1.765e-01 | 86 |
| 101 | 0.1 | 1.1 | 1.477e-01 | 91 |
| 101 | 0.1 | 1.2 | 1.484e+00 | 97 |
| 101 | 0.1 | 1.3 | 5.997e+00 | 100 |
| 101 | 0.1 | 1.4 | 8.531e+00 | 100 |
| 101 | 0.1 | 1.5 | 1.486e+01 | 118 |
| 101 | 0.1 | 1.6 | 2.094e+01 | 107 |
| 101 | 0.1 | 1.7 | 1.991e+01 | 78 |
| 101 | 0.1 | 1.8 | 3.508e+01 | 83 |
| 101 | 0.1 | 1.9 | 4.430e+01 | 83 |
| 101 | 0.1 | 2.0 | 6.136e+01 | 94 |
| 202 | 0 | 0.0 | 1.844e-33 | n/a |
| 202 | 0 | 0.1 | 1.461e-33 | n/a |
| 202 | 0 | 0.2 | 1.581e-33 | n/a |
| 202 | 0 | 0.3 | 1.913e-33 | n/a |
| 202 | 0 | 0.4 | 1.853e-33 | n/a |
| 202 | 0 | 0.5 | 1.765e-33 | n/a |
| 202 | 0 | 0.6 | 1.549e-33 | n/a |
| 202 | 0 | 0.7 | 1.507e-33 | n/a |
| 202 | 0 | 0.8 | 1.667e-33 | n/a |
| 202 | 0 | 0.9 | 2.109e-33 | n/a |
| 202 | 0 | 1.0 | 1.372e-33 | n/a |
| 202 | 0 | 1.1 | 1.561e-33 | n/a |
| 202 | 0 | 1.2 | 1.536e-33 | n/a |
| 202 | 0 | 1.3 | 1.415e-33 | n/a |
| 202 | 0 | 1.4 | 1.445e-33 | n/a |
| 202 | 0 | 1.5 | 1.249e-33 | n/a |
| 202 | 0 | 1.6 | 1.303e-33 | n/a |
| 202 | 0 | 1.7 | 1.574e-33 | n/a |
| 202 | 0 | 1.8 | 1.510e-33 | n/a |
| 202 | 0 | 1.9 | 1.514e-33 | n/a |
| 202 | 0 | 2.0 | 1.259e-33 | n/a |
| 202 | 0.03 | 0.0 | 3.628e+03 | 28 |
| 202 | 0.03 | 0.1 | 2.436e+03 | 29 |
| 202 | 0.03 | 0.2 | 2.260e+03 | 34 |
| 202 | 0.03 | 0.3 | 1.005e+03 | 21 |
| 202 | 0.03 | 0.4 | 9.620e+02 | 36 |
| 202 | 0.03 | 0.5 | 6.135e+02 | 30 |
| 202 | 0.03 | 0.6 | 2.352e+02 | 19 |
| 202 | 0.03 | 0.7 | 1.390e+02 | 24 |
| 202 | 0.03 | 0.8 | 1.097e+02 | 27 |
| 202 | 0.03 | 0.9 | 3.370e+01 | 37 |
| 202 | 0.03 | 1.0 | 1.092e+00 | 32 |
| 202 | 0.03 | 1.1 | 1.966e+01 | 24 |
| 202 | 0.03 | 1.2 | 5.246e+01 | 25 |
| 202 | 0.03 | 1.3 | 1.149e+02 | 29 |
| 202 | 0.03 | 1.4 | 4.163e+02 | 23 |
| 202 | 0.03 | 1.5 | 5.408e+02 | 34 |
| 202 | 0.03 | 1.6 | 5.819e+02 | 30 |
| 202 | 0.03 | 1.7 | 5.458e+02 | 26 |
| 202 | 0.03 | 1.8 | 2.002e+03 | 25 |
| 202 | 0.03 | 1.9 | 1.525e+03 | 25 |
| 202 | 0.03 | 2.0 | 1.907e+03 | 20 |
| 202 | 0.1 | 0.0 | 7.513e+01 | 99 |
| 202 | 0.1 | 0.1 | 6.073e+01 | 90 |
| 202 | 0.1 | 0.2 | 5.314e+01 | 91 |
| 202 | 0.1 | 0.3 | 3.587e+01 | 96 |
| 202 | 0.1 | 0.4 | 3.808e+01 | 105 |
| 202 | 0.1 | 0.5 | 2.507e+01 | 103 |
| 202 | 0.1 | 0.6 | 9.137e+00 | 77 |
| 202 | 0.1 | 0.7 | 7.924e+00 | 71 |
| 202 | 0.1 | 0.8 | 4.562e+00 | 93 |
| 202 | 0.1 | 0.9 | 2.433e+00 | 106 |
| 202 | 0.1 | 1.0 | 2.100e-01 | 98 |
| 202 | 0.1 | 1.1 | 1.160e-01 | 86 |
| 202 | 0.1 | 1.2 | 1.480e+00 | 86 |
| 202 | 0.1 | 1.3 | 4.607e+00 | 89 |
| 202 | 0.1 | 1.4 | 4.717e+00 | 88 |
| 202 | 0.1 | 1.5 | 1.738e+01 | 83 |
| 202 | 0.1 | 1.6 | 2.201e+01 | 97 |
| 202 | 0.1 | 1.7 | 2.910e+01 | 85 |
| 202 | 0.1 | 1.8 | 3.236e+01 | 89 |
| 202 | 0.1 | 1.9 | 4.573e+01 | 78 |
| 202 | 0.1 | 2.0 | 4.371e+01 | 88 |
| 303 | 0 | 0.0 | 1.358e-33 | n/a |
| 303 | 0 | 0.1 | 1.656e-33 | n/a |
| 303 | 0 | 0.2 | 1.381e-33 | n/a |
| 303 | 0 | 0.3 | 1.652e-33 | n/a |
| 303 | 0 | 0.4 | 1.736e-33 | n/a |
| 303 | 0 | 0.5 | 1.279e-33 | n/a |
| 303 | 0 | 0.6 | 1.436e-33 | n/a |
| 303 | 0 | 0.7 | 1.461e-33 | n/a |
| 303 | 0 | 0.8 | 1.480e-33 | n/a |
| 303 | 0 | 0.9 | 1.291e-33 | n/a |
| 303 | 0 | 1.0 | 1.425e-33 | n/a |
| 303 | 0 | 1.1 | 1.453e-33 | n/a |
| 303 | 0 | 1.2 | 1.912e-33 | n/a |
| 303 | 0 | 1.3 | 1.559e-33 | n/a |
| 303 | 0 | 1.4 | 1.331e-33 | n/a |
| 303 | 0 | 1.5 | 1.433e-33 | n/a |
| 303 | 0 | 1.6 | 1.238e-33 | n/a |
| 303 | 0 | 1.7 | 1.971e-33 | n/a |
| 303 | 0 | 1.8 | 1.308e-33 | n/a |
| 303 | 0 | 1.9 | 1.544e-33 | n/a |
| 303 | 0 | 2.0 | 2.132e-33 | n/a |
| 303 | 0.03 | 0.0 | 9.201e+02 | 21 |
| 303 | 0.03 | 0.1 | 2.375e+03 | 23 |
| 303 | 0.03 | 0.2 | 9.629e+02 | 23 |
| 303 | 0.03 | 0.3 | 7.613e+02 | 26 |
| 303 | 0.03 | 0.4 | 1.049e+03 | 38 |
| 303 | 0.03 | 0.5 | 1.018e+03 | 32 |
| 303 | 0.03 | 0.6 | 2.592e+02 | 21 |
| 303 | 0.03 | 0.7 | 1.341e+02 | 25 |
| 303 | 0.03 | 0.8 | 5.845e+01 | 16 |
| 303 | 0.03 | 0.9 | 1.320e+01 | 19 |
| 303 | 0.03 | 1.0 | 7.885e-01 | 26 |
| 303 | 0.03 | 1.1 | 1.082e+01 | 30 |
| 303 | 0.03 | 1.2 | 9.807e+01 | 28 |
| 303 | 0.03 | 1.3 | 1.819e+02 | 29 |
| 303 | 0.03 | 1.4 | 1.794e+02 | 26 |
| 303 | 0.03 | 1.5 | 5.019e+02 | 20 |
| 303 | 0.03 | 1.6 | 5.655e+02 | 24 |
| 303 | 0.03 | 1.7 | 7.297e+02 | 30 |
| 303 | 0.03 | 1.8 | 1.432e+03 | 30 |
| 303 | 0.03 | 1.9 | 2.079e+03 | 29 |
| 303 | 0.03 | 2.0 | 2.125e+03 | 32 |
| 303 | 0.1 | 0.0 | 6.821e+01 | 77 |
| 303 | 0.1 | 0.1 | 4.781e+01 | 69 |
| 303 | 0.1 | 0.2 | 4.521e+01 | 80 |
| 303 | 0.1 | 0.3 | 4.131e+01 | 91 |
| 303 | 0.1 | 0.4 | 3.785e+01 | 92 |
| 303 | 0.1 | 0.5 | 2.415e+01 | 90 |
| 303 | 0.1 | 0.6 | 1.026e+01 | 72 |
| 303 | 0.1 | 0.7 | 8.048e+00 | 79 |
| 303 | 0.1 | 0.8 | 3.046e+00 | 77 |
| 303 | 0.1 | 0.9 | 1.119e+00 | 72 |
| 303 | 0.1 | 1.0 | 2.014e-01 | 75 |
| 303 | 0.1 | 1.1 | 1.430e-01 | 83 |
| 303 | 0.1 | 1.2 | 1.303e+00 | 94 |
| 303 | 0.1 | 1.3 | 3.936e+00 | 95 |
| 303 | 0.1 | 1.4 | 7.493e+00 | 85 |
| 303 | 0.1 | 1.5 | 9.915e+00 | 75 |
| 303 | 0.1 | 1.6 | 1.794e+01 | 82 |
| 303 | 0.1 | 1.7 | 3.445e+01 | 94 |
| 303 | 0.1 | 1.8 | 4.000e+01 | 97 |
| 303 | 0.1 | 1.9 | 4.961e+01 | 99 |
| 303 | 0.1 | 2.0 | 6.156e+01 | 98 |

## Plots

![p1_trajectories](p1_trajectories.png)

![p1_hard_trajectories](p1_hard_trajectories.png)

![p2_positions](p2_positions.png)

![p2_heights](p2_heights.png)

![p2_hard_positions](p2_hard_positions.png)

![p2_hard_heights](p2_hard_heights.png)

![p1_energy](p1_energy.png)

![p2_energy](p2_energy.png)

![p1_hard_energy](p1_hard_energy.png)

![p2_hard_energy](p2_hard_energy.png)

![train_curves](train_curves.png)

## Run folders used

- `E01-T2-soft s0`: `runs/failure_study/2026-10-27_09-02-53_mlp_peakon1_s0`
- `E01-T2-soft s1`: `runs/failure_study/2026-10-27_09-06-46_mlp_peakon1_s1`
- `E01-T2-soft s2`: `runs/failure_study/2026-10-27_09-09-30_mlp_peakon1_s2`
- `E06-p1-soft j0`: `runs/failure_study/2026-10-29_09-01-40_mlp_peakon1_s0`
- `E06-p1-soft j1`: `runs/failure_study/2026-10-29_20-15-27_mlp_peakon1_s1`
- `E06-p1-soft j2`: `runs/failure_study/2026-10-29_22-54-43_mlp_peakon1_s2`
- `E03-T6-soft s0`: `runs/failure_study/2026-10-27_13-25-03_mlp_peakon2_s0`
- `E03-T6-soft s1`: `runs/failure_study/2026-10-27_13-28-38_mlp_peakon2_s1`
- `E03-T6-soft s2`: `runs/failure_study/2026-10-27_13-33-08_mlp_peakon2_s2`
- `E06-p2-soft j0`: `runs/failure_study/2026-10-29_09-18-07_mlp_peakon2_s0`
- `E06-p2-soft j1`: `runs/failure_study/2026-10-29_20-24-31_mlp_peakon2_s1`
- `E06-p2-soft j2`: `runs/failure_study/2026-10-29_23-03-23_mlp_peakon2_s2`
- `E06-p1-warm j0`: `runs/failure_study/2026-10-29_09-52-45_mlp_peakon1_s0`
- `E06-p1-warm j1`: `runs/failure_study/2026-10-29_20-51-01_mlp_peakon1_s1`
- `E06-p1-warm j2`: `runs/failure_study/2026-10-29_23-32-03_mlp_peakon1_s2`
- `E06-p1-ic10 j0`: `runs/failure_study/2026-10-29_10-14-28_mlp_peakon1_s0`
- `E06-p1-ic10 j1`: `runs/failure_study/2026-10-29_21-08-52_mlp_peakon1_s1`
- `E06-p1-ic10 j2`: `runs/failure_study/2026-10-29_23-50-06_mlp_peakon1_s2`
- `E06-p1-ic100 j0`: `runs/failure_study/2026-10-29_10-25-49_mlp_peakon1_s0`
- `E06-p1-ic100 j1`: `runs/failure_study/2026-10-29_21-17-38_mlp_peakon1_s1`
- `E06-p1-ic100 j2`: `runs/failure_study/2026-10-29_23-58-40_mlp_peakon1_s2`
- `E06-p1-d8 j0`: `runs/failure_study/2026-10-29_10-37-27_mlp_peakon1_s0`
- `E06-p1-d8 j1`: `runs/failure_study/2026-10-29_21-26-26_mlp_peakon1_s1`
- `E06-p1-d8 j2`: `runs/failure_study/2026-10-30_00-07-18_mlp_peakon1_s2`
- `peakon1_field s0`: `runs/holden_raynaud/2026-09-26_13-45-20_mlp_peakon1_s0`
- `peakon1_field s1`: `runs/holden_raynaud/2026-09-26_14-02-52_mlp_peakon1_s1`
- `peakon1_field s2`: `runs/holden_raynaud/2026-09-26_14-20-26_mlp_peakon1_s2`
- `peakon1_field s3`: `runs/holden_raynaud/2026-09-26_14-37-57_mlp_peakon1_s3`
- `peakon1_field s4`: `runs/holden_raynaud/2026-09-26_14-55-00_mlp_peakon1_s4`
- `E06-p2-warm j0`: `runs/failure_study/2026-10-29_10-02-56_mlp_peakon2_s0`
- `E06-p2-warm j1`: `runs/failure_study/2026-10-29_21-00-30_mlp_peakon2_s1`
- `E06-p2-warm j2`: `runs/failure_study/2026-10-29_23-40-35_mlp_peakon2_s2`
- `E06-p2-d8 j0`: `runs/failure_study/2026-10-29_19-02-12_mlp_peakon2_s0`
- `E06-p2-d8 j1`: `runs/failure_study/2026-10-29_21-43-02_mlp_peakon2_s1`
- `E06-p2-d8 j2`: `runs/failure_study/2026-10-30_00-23-54_mlp_peakon2_s2`
- `E06-p2-long j0`: `runs/failure_study/2026-10-29_19-21-16_mlp_peakon2_s0`
- `E06-p2-long j1`: `runs/failure_study/2026-10-29_22-00-25_mlp_peakon2_s1`
- `E06-p2-long j2`: `runs/failure_study/2026-10-30_00-43-04_mlp_peakon2_s2`
- `E06-p2-longwarm j0`: `runs/failure_study/2026-10-29_19-48-52_mlp_peakon2_s0`
- `E06-p2-longwarm j1`: `runs/failure_study/2026-10-29_22-27-12_mlp_peakon2_s1`
- `E06-p2-longwarm j2`: `runs/failure_study/2026-10-30_01-09-04_mlp_peakon2_s2`
- `peakon2_field s0`: `runs/holden_raynaud/2026-09-26_13-45-30_mlp_peakon2_s0`
- `peakon2_field s1`: `runs/holden_raynaud/2026-09-26_14-02-57_mlp_peakon2_s1`
- `peakon2_field s2`: `runs/holden_raynaud/2026-09-26_14-20-25_mlp_peakon2_s2`
- `peakon2_field s3`: `runs/holden_raynaud/2026-09-26_14-37-52_mlp_peakon2_s3`
- `peakon2_field s4`: `runs/holden_raynaud/2026-09-26_14-55-41_mlp_peakon2_s4`
- `E06-p1-hard j0`: `runs/failure_study/2026-10-29_09-34-09_mlp_peakon1_s0`
- `E06-p1-hard j1`: `runs/failure_study/2026-10-29_20-34-06_mlp_peakon1_s1`
- `E06-p1-hard j2`: `runs/failure_study/2026-10-29_23-12-58_mlp_peakon1_s2`
- `peakon1_field_hard s0`: `runs/holden_raynaud/2026-09-26_15-13-38_mlp_peakon1_s0`
- `peakon1_field_hard s1`: `runs/holden_raynaud/2026-09-26_15-30-15_mlp_peakon1_s1`
- `peakon1_field_hard s2`: `runs/holden_raynaud/2026-09-26_15-46-56_mlp_peakon1_s2`
- `peakon1_field_hard s3`: `runs/holden_raynaud/2026-09-26_16-03-25_mlp_peakon1_s3`
- `peakon1_field_hard s4`: `runs/holden_raynaud/2026-09-26_16-20-04_mlp_peakon1_s4`
- `E06-p2-hard j0`: `runs/failure_study/2026-10-29_09-42-59_mlp_peakon2_s0`
- `E06-p2-hard j1`: `runs/failure_study/2026-10-29_20-43-07_mlp_peakon2_s1`
- `E06-p2-hard j2`: `runs/failure_study/2026-10-29_23-21-43_mlp_peakon2_s2`
- `peakon2_field_hard s0`: `runs/holden_raynaud/2026-09-26_15-13-44_mlp_peakon2_s0`
- `peakon2_field_hard s1`: `runs/holden_raynaud/2026-09-26_15-30-21_mlp_peakon2_s1`
- `peakon2_field_hard s2`: `runs/holden_raynaud/2026-09-26_15-46-52_mlp_peakon2_s2`
- `peakon2_field_hard s3`: `runs/holden_raynaud/2026-09-26_16-03-29_mlp_peakon2_s3`
- `peakon2_field_hard s4`: `runs/holden_raynaud/2026-09-26_16-20-08_mlp_peakon2_s4`
