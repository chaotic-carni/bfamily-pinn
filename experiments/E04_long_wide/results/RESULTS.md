# E04 results

| id | result |
|---|---|
| P9a | PASS |
| P9b | PASS |
| P9c | PASS |
| P9d | FAIL |
| P10a | PASS |
| P10b | FAIL |
| P10c | PASS |
| P10d | FAIL |
| P10e | PASS |

## Predictions

### P9a: Longer training lowers the loss (sanity). Mean final total loss under `ch_field`, threshold: `baseline-p2` mean $\geq 1\times$ `E04-L-base` mean

| group | run_name | total | ch_pde | ch_ic | ch_bc |
|---|---|---|---|---|---|
| E04-L-base | E04-L-base s0 | 4.640e-05 | 2.837e-05 | 1.790e-05 | 1.381e-07 |
| E04-L-base | E04-L-base s1 | 9.289e-05 | 6.217e-05 | 3.051e-05 | 2.167e-07 |
| E04-L-base | E04-L-base s2 | 5.810e-05 | 3.657e-05 | 2.137e-05 | 1.589e-07 |
| baseline-p2 | peakon2_field s0 | 7.034e-04 | 4.000e-04 | 3.029e-04 | 3.910e-07 |
| baseline-p2 | peakon2_field s1 | 5.871e-04 | 3.199e-04 | 2.664e-04 | 7.716e-07 |
| baseline-p2 | peakon2_field s2 | 5.735e-04 | 3.354e-04 | 2.378e-04 | 3.005e-07 |
| baseline-p2 | peakon2_field s3 | 4.074e-04 | 2.323e-04 | 1.747e-04 | 3.939e-07 |
| baseline-p2 | peakon2_field s4 | 4.762e-04 | 2.693e-04 | 2.064e-04 | 4.803e-07 |

threshold: mean of `total` over `group == "baseline-p2"` $\geq$ 1 $\times$ mean over `group == "E04-L-base"`

mean over `group == "baseline-p2"`: 5.495e-04 (n=5); mean over `group == "E04-L-base"`: 6.580e-05 (n=3); ratio 8.351e+00

**PASS**

### P9b: Longer training does not fix the answer. Final `rel_l2_u`, threshold: all `E04-L-base` and `E04-L-warm` runs $>0.2$

| group | run_name | rel_l2_u | met |
|---|---|---|---|
| E04-L-base | E04-L-base s0 | 0.7180 | yes |
| E04-L-base | E04-L-base s1 | 0.6653 | yes |
| E04-L-base | E04-L-base s2 | 0.7181 | yes |
| E04-L-warm | E04-L-warm s0 | 0.8802 | yes |
| E04-L-warm | E04-L-warm s1 | 0.2234 | yes |
| E04-L-warm | E04-L-warm s2 | 0.8912 | yes |

threshold: `rel_l2_u` > 0.2 for every row

**PASS**

### P9c: Warm starts still end at different answers. Spread (max − min) of final `rel_l2_u` over the 3 `E04-L-warm` seeds, threshold: $>0.1$

| group | n | max_rel_l2_u | min_rel_l2_u | spread | met |
|---|---|---|---|---|---|
| E04-L-warm | 3 | 0.8912 | 0.2234 | 0.6678 | yes |

threshold: `spread` > 0.1 for every row

**PASS**

### P9d: Long runs still lose energy. Max relative drift of $E$, threshold: all `E04-L-base` and `E04-L-warm` runs $>0.1$

| group | run_name | E_drift | E0_rel | met |
|---|---|---|---|---|
| E04-L-base | E04-L-base s0 | 0.3808 | 0.9565 | yes |
| E04-L-base | E04-L-base s1 | 0.4846 | 0.9568 | yes |
| E04-L-base | E04-L-base s2 | 0.4339 | 0.9491 | yes |
| E04-L-warm | E04-L-warm s0 | 0.8640 | 0.9537 | yes |
| E04-L-warm | E04-L-warm s1 | 0.0625 | 0.9627 | no |
| E04-L-warm | E04-L-warm s2 | 0.7312 | 0.9650 | yes |

threshold: `E_drift` > 0.1 for every row

**FAIL**

### P10a: Width does not change the one-peak answer. `E04-W*-p1` $\hat q(T)$ and $\hat h(0)$, threshold: every run inside [min − 0.05, max + 0.05] of the `baseline-p1` runs for $\hat q(T)$ and inside [min − 0.02, max + 0.02] for $\hat h(0)$

| group | run_name | q_T | h_0 |
|---|---|---|---|
| E04-W128-p1 | E04-W128-p1 s0 | 4.7943 | 0.9408 |
| E04-W128-p1 | E04-W128-p1 s1 | 4.8174 | 0.9462 |
| E04-W128-p1 | E04-W128-p1 s2 | 4.7953 | 0.9417 |
| E04-W256-p1 | E04-W256-p1 s0 | 4.7953 | 0.9393 |
| E04-W256-p1 | E04-W256-p1 s1 | 4.7922 | 0.9381 |
| E04-W256-p1 | E04-W256-p1 s2 | 4.8163 | 0.9478 |
| baseline-p1 | peakon1_field s0 | 4.7827 | 0.9506 |
| baseline-p1 | peakon1_field s1 | 4.7785 | 0.9457 |
| baseline-p1 | peakon1_field s2 | 4.8258 | 0.9479 |
| baseline-p1 | peakon1_field s3 | 4.8006 | 0.9381 |
| baseline-p1 | peakon1_field s4 | 4.8279 | 0.9545 |

all of:

- `within_range_of`: PASS; `q_T` of `group != "baseline-p1"` inside [min − 0.05, max + 0.05] of `group == "baseline-p1"`

interval [4.7285, 4.8779]

- `within_range_of`: PASS; `h_0` of `group != "baseline-p1"` inside [min − 0.02, max + 0.02] of `group == "baseline-p1"`

interval [0.9181, 0.9745]

**PASS**

### P10b: The widest network reaches a loss at least as low. Mean final total loss under `ch_field`, threshold: `baseline-p1` mean $\geq 1\times$ `E04-W256-p1` mean

| group | run_name | total | ch_pde | ch_ic | ch_bc |
|---|---|---|---|---|---|
| E04-W256-p1 | E04-W256-p1 s0 | 2.755e-05 | 8.762e-06 | 1.873e-05 | 5.875e-08 |
| E04-W256-p1 | E04-W256-p1 s1 | 3.407e-05 | 1.135e-05 | 2.267e-05 | 3.955e-08 |
| E04-W256-p1 | E04-W256-p1 s2 | 2.044e-05 | 5.381e-06 | 1.498e-05 | 7.561e-08 |
| baseline-p1 | peakon1_field s0 | 1.499e-05 | 3.475e-06 | 1.140e-05 | 1.130e-07 |
| baseline-p1 | peakon1_field s1 | 2.167e-05 | 6.728e-06 | 1.484e-05 | 1.110e-07 |
| baseline-p1 | peakon1_field s2 | 2.140e-05 | 6.739e-06 | 1.465e-05 | 1.483e-08 |
| baseline-p1 | peakon1_field s3 | 2.946e-05 | 8.691e-06 | 2.073e-05 | 4.332e-08 |
| baseline-p1 | peakon1_field s4 | 2.281e-05 | 8.390e-06 | 1.439e-05 | 3.195e-08 |

threshold: mean of `total` over `group == "baseline-p1"` $\geq$ 1 $\times$ mean over `group == "E04-W256-p1"`

mean over `group == "baseline-p1"`: 2.207e-05 (n=5); mean over `group == "E04-W256-p1"`: 2.735e-05 (n=3); ratio 8.069e-01

**FAIL**

### P10c: Width does not fix two peaks. Final `rel_l2_u`, threshold: all `E04-W*-p2` runs $>0.5$

| group | run_name | rel_l2_u | met |
|---|---|---|---|
| E04-W128-p2 | E04-W128-p2 s0 | 0.7105 | yes |
| E04-W128-p2 | E04-W128-p2 s1 | 0.6707 | yes |
| E04-W128-p2 | E04-W128-p2 s2 | 0.6764 | yes |
| E04-W256-p2 | E04-W256-p2 s0 | 0.6667 | yes |
| E04-W256-p2 | E04-W256-p2 s1 | 0.6816 | yes |
| E04-W256-p2 | E04-W256-p2 s2 | 0.6657 | yes |

threshold: `rel_l2_u` > 0.5 for every row

**PASS**

### P10d: The two peaks still merge. `n_missing` (times with fewer than 2 peaks of height $\geq 0.05$) over $t\in[1,7]$, threshold: all `E04-W*-p2`, `E04-L-*` and `baseline-p2` runs more than half of the times in $[1,7]$ (`frac_missing` $= $ `n_missing` / `n_times` $>0.5$)

| group | run_name | n_missing | n_times | frac_missing | met |
|---|---|---|---|---|---|
| E04-L-base | E04-L-base s0 | 301 | 301 | 1.0000 | yes |
| E04-L-base | E04-L-base s1 | 216 | 301 | 0.7176 | yes |
| E04-L-base | E04-L-base s2 | 301 | 301 | 1.0000 | yes |
| E04-L-warm | E04-L-warm s0 | 0 | 301 | 0.0000 | no |
| E04-L-warm | E04-L-warm s1 | 125 | 301 | 0.4153 | no |
| E04-L-warm | E04-L-warm s2 | 47 | 301 | 0.1561 | no |
| E04-W128-p2 | E04-W128-p2 s0 | 301 | 301 | 1.0000 | yes |
| E04-W128-p2 | E04-W128-p2 s1 | 301 | 301 | 1.0000 | yes |
| E04-W128-p2 | E04-W128-p2 s2 | 301 | 301 | 1.0000 | yes |
| E04-W256-p2 | E04-W256-p2 s0 | 301 | 301 | 1.0000 | yes |
| E04-W256-p2 | E04-W256-p2 s1 | 301 | 301 | 1.0000 | yes |
| E04-W256-p2 | E04-W256-p2 s2 | 301 | 301 | 1.0000 | yes |
| baseline-p2 | peakon2_field s0 | 301 | 301 | 1.0000 | yes |
| baseline-p2 | peakon2_field s1 | 301 | 301 | 1.0000 | yes |
| baseline-p2 | peakon2_field s2 | 301 | 301 | 1.0000 | yes |
| baseline-p2 | peakon2_field s3 | 294 | 301 | 0.9767 | yes |
| baseline-p2 | peakon2_field s4 | 301 | 301 | 1.0000 | yes |

threshold: `frac_missing` > 0.5 for every row

**FAIL**

### P10e: Control: the merge measurement does not fire on a near-true network. `n_missing` over $t\in[1,7]$, threshold: all `near-true-p2` runs 0 (`n_missing` $<1$)

| group | run_name | n_missing | n_times | met |
|---|---|---|---|---|
| near-true-p2 | E03-T6-soft s0 | 0 | 301 | yes |
| near-true-p2 | E03-T6-soft s1 | 0 | 301 | yes |
| near-true-p2 | E03-T6-soft s2 | 0 | 301 | yes |

threshold: `n_missing` < 1 for every row

**PASS**

## Tables

### one peak (peakon1_field, 201 times), one row per run

| group | run_name | width | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | h_0 | q_T | E0_rel | E_drift | M_drift | wall_s | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E04-W128-p1 | E04-W128-p1 s0 | 128 | 0.1145 | 0.5419 | 2.574e-05 | 7.654e-06 | 1.806e-05 | 2.641e-08 | 0.9408 | 4.7943 | 0.9048 | 0.0077 | 0.0265 | 4405 | 0.9334 | 0.1145 |
| E04-W128-p1 | E04-W128-p1 s1 | 128 | 0.1047 | 0.5149 | 2.373e-05 | 7.571e-06 | 1.603e-05 | 1.353e-07 | 0.9462 | 4.8174 | 0.9138 | 0.0026 | 0.0202 | 4126 | 0.9269 | 0.1047 |
| E04-W128-p1 | E04-W128-p1 s2 | 128 | 0.1151 | 0.5437 | 2.548e-05 | 5.650e-06 | 1.961e-05 | 2.276e-07 | 0.9417 | 4.7953 | 0.9048 | 0.0008 | 0.0227 | 4304 | 1.1627 | 0.1151 |
| E04-W256-p1 | E04-W256-p1 s0 | 256 | 0.1147 | 0.5407 | 2.755e-05 | 8.762e-06 | 1.873e-05 | 5.875e-08 | 0.9393 | 4.7953 | 0.9026 | 0.0049 | 0.0440 | 13001 | 1.0194 | 0.1147 |
| E04-W256-p1 | E04-W256-p1 s1 | 256 | 0.1181 | 0.5504 | 3.407e-05 | 1.135e-05 | 2.267e-05 | 3.955e-08 | 0.9381 | 4.7922 | 0.9008 | 0.0033 | 0.0189 | 13310 | 0.9877 | 0.1181 |
| E04-W256-p1 | E04-W256-p1 s2 | 256 | 0.1025 | 0.5212 | 2.044e-05 | 5.381e-06 | 1.498e-05 | 7.561e-08 | 0.9478 | 4.8163 | 0.9141 | 0.0016 | 0.0179 | 11471 | 1.0726 | 0.1025 |
| baseline-p1 | peakon1_field s0 | 64 | 0.1256 | 0.5941 | 1.499e-05 | 3.475e-06 | 1.140e-05 | 1.130e-07 | 0.9506 | 4.7827 | 0.9205 | 0.0246 | 0.0255 | 1045 | n/a | n/a |
| baseline-p1 | peakon1_field s1 | 64 | 0.1185 | 0.5633 | 2.167e-05 | 6.728e-06 | 1.484e-05 | 1.110e-07 | 0.9457 | 4.7785 | 0.9137 | 0.0330 | 0.0109 | 1047 | n/a | n/a |
| baseline-p1 | peakon1_field s2 | 64 | 0.0961 | 0.4981 | 2.140e-05 | 6.739e-06 | 1.465e-05 | 1.483e-08 | 0.9479 | 4.8258 | 0.9155 | 0.0008 | 0.0272 | 1044 | n/a | n/a |
| baseline-p1 | peakon1_field s3 | 64 | 0.1136 | 0.5298 | 2.946e-05 | 8.691e-06 | 2.073e-05 | 4.332e-08 | 0.9381 | 4.8006 | 0.9010 | 0.0086 | 0.0413 | 1015 | n/a | n/a |
| baseline-p1 | peakon1_field s4 | 64 | 0.0944 | 0.4992 | 2.281e-05 | 8.390e-06 | 1.439e-05 | 3.195e-08 | 0.9545 | 4.8279 | 0.9257 | 0.0208 | 0.0149 | 1034 | n/a | n/a |

### two peaks (each run on its own case, 401 times), one row per run

| group | run_name | width | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | n_missing | n_times | E0_rel | E_drift | M_drift | wall_s | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E04-L-base | E04-L-base s0 | 64 | 0.7180 | 1.2235 | 4.640e-05 | 2.837e-05 | 1.790e-05 | 1.381e-07 | 301 | 301 | 0.9565 | 0.3808 | 0.2144 | 1689 | 1.0237 | 0.7180 |
| E04-L-base | E04-L-base s1 | 64 | 0.6653 | 1.1989 | 9.289e-05 | 6.217e-05 | 3.051e-05 | 2.167e-07 | 216 | 301 | 0.9568 | 0.4846 | 0.1425 | 5758 | 0.9412 | 0.6653 |
| E04-L-base | E04-L-base s2 | 64 | 0.7181 | 1.2104 | 5.810e-05 | 3.657e-05 | 2.137e-05 | 1.589e-07 | 301 | 301 | 0.9491 | 0.4339 | 0.2385 | 5801 | 1.1260 | 0.7181 |
| E04-L-warm | E04-L-warm s0 | 64 | 0.8802 | 1.0463 | 7.599e-05 | 3.954e-05 | 3.642e-05 | 3.076e-08 | 0 | 301 | 0.9537 | 0.8640 | 0.5098 | 5755 | 0.0031 | 0.8802 |
| E04-L-warm | E04-L-warm s1 | 64 | 0.2234 | 0.8076 | 2.197e-05 | 1.200e-05 | 9.841e-06 | 1.342e-07 | 125 | 301 | 0.9627 | 0.0625 | 0.1167 | 5309 | 0.0031 | 0.2234 |
| E04-L-warm | E04-L-warm s2 | 64 | 0.8912 | 1.0900 | 8.257e-05 | 4.928e-05 | 3.324e-05 | 5.102e-08 | 47 | 301 | 0.9650 | 0.7312 | 0.4158 | 5628 | 0.0035 | 0.8912 |
| E04-W128-p2 | E04-W128-p2 s0 | 128 | 0.7105 | 1.1801 | 2.721e-04 | 1.751e-04 | 9.647e-05 | 5.533e-07 | 301 | 301 | 0.9497 | 0.4361 | 0.2167 | 4641 | 0.9633 | 0.7105 |
| E04-W128-p2 | E04-W128-p2 s1 | 128 | 0.6707 | 1.1803 | 2.758e-04 | 1.813e-04 | 9.384e-05 | 6.546e-07 | 301 | 301 | 0.9430 | 0.3453 | 0.1881 | 4865 | 0.9599 | 0.6707 |
| E04-W128-p2 | E04-W128-p2 s2 | 128 | 0.6764 | 1.1805 | 5.833e-04 | 3.505e-04 | 2.325e-04 | 3.237e-07 | 301 | 301 | 0.9082 | 0.4014 | 0.1453 | 4828 | 1.0840 | 0.6764 |
| E04-W256-p2 | E04-W256-p2 s0 | 256 | 0.6667 | 1.1905 | 6.575e-04 | 3.920e-04 | 2.648e-04 | 7.740e-07 | 301 | 301 | 0.9400 | 0.3652 | 0.1374 | 12585 | 1.0099 | 0.6667 |
| E04-W256-p2 | E04-W256-p2 s1 | 256 | 0.6816 | 1.1932 | 5.562e-04 | 3.130e-04 | 2.425e-04 | 7.259e-07 | 301 | 301 | 0.9240 | 0.3624 | 0.0989 | 13171 | 0.9931 | 0.6816 |
| E04-W256-p2 | E04-W256-p2 s2 | 256 | 0.6657 | 1.1763 | 5.890e-04 | 3.316e-04 | 2.571e-04 | 3.512e-07 | 301 | 301 | 0.9311 | 0.3988 | 0.0842 | 8714 | 1.0388 | 0.6657 |
| baseline-p2 | peakon2_field s0 | 64 | 0.6758 | 1.1797 | 7.034e-04 | 4.000e-04 | 3.029e-04 | 3.910e-07 | 301 | 301 | 0.8940 | 0.3549 | 0.1317 | 1040 | n/a | n/a |
| baseline-p2 | peakon2_field s1 | 64 | 0.6728 | 1.1771 | 5.871e-04 | 3.199e-04 | 2.664e-04 | 7.716e-07 | 301 | 301 | 0.9214 | 0.4441 | 0.1421 | 1040 | n/a | n/a |
| baseline-p2 | peakon2_field s2 | 64 | 0.6851 | 1.1853 | 5.735e-04 | 3.354e-04 | 2.378e-04 | 3.005e-07 | 301 | 301 | 0.9071 | 0.3930 | 0.0715 | 1039 | n/a | n/a |
| baseline-p2 | peakon2_field s3 | 64 | 0.6851 | 1.1923 | 4.074e-04 | 2.323e-04 | 1.747e-04 | 3.939e-07 | 294 | 301 | 0.9362 | 0.4799 | 0.1405 | 1060 | n/a | n/a |
| baseline-p2 | peakon2_field s4 | 64 | 0.6572 | 1.1782 | 4.762e-04 | 2.693e-04 | 2.064e-04 | 4.803e-07 | 301 | 301 | 0.9536 | 0.4180 | 0.0803 | 1017 | n/a | n/a |
| T7 | E03-T7-soft s0 | 64 | 0.4468 | 1.0579 | 6.721e-04 | 2.871e-04 | 3.814e-04 | 3.609e-06 | 140 | 301 | 0.8290 | 0.1111 | 0.1809 | 533 | 0.0031 | 0.4468 |
| T7 | E03-T7-soft s1 | 64 | 0.2303 | 0.7622 | 7.589e-04 | 4.037e-04 | 3.495e-04 | 5.680e-06 | 150 | 301 | 0.8577 | 0.1346 | 0.1968 | 629 | 0.0031 | 0.2303 |
| T7 | E03-T7-soft s2 | 64 | 0.8115 | 1.0594 | 1.968e-04 | 1.279e-04 | 6.885e-05 | 1.071e-07 | 0 | 301 | 0.9586 | 0.6972 | 0.2442 | 519 | 0.0035 | 0.8115 |
| near-true-p2 | E03-T6-soft s0 | 64 | 0.0031 | 0.1312 | 2.008e+01 | 2.008e+01 | 1.513e-06 | 2.430e-08 | 0 | 301 | 0.9719 | 0.0184 | 0.0018 | 209 | 1.0237 | 0.0031 |
| near-true-p2 | E03-T6-soft s1 | 64 | 0.0031 | 0.1435 | 2.745e+01 | 2.745e+01 | 3.466e-06 | 1.943e-08 | 0 | 301 | 0.9699 | 0.0240 | 0.0013 | 263 | 0.9412 | 0.0031 |
| near-true-p2 | E03-T6-soft s2 | 64 | 0.0035 | 0.1513 | 4.022e+01 | 4.022e+01 | 3.605e-06 | 4.385e-08 | 0 | 301 | 0.9654 | 0.0290 | 0.0009 | 249 | 1.1260 | 0.0035 |

## Plots

![p1_trajectories](p1_trajectories.png)

![p2_positions](p2_positions.png)

![p2_heights](p2_heights.png)

![p1_energy](p1_energy.png)

![p2_energy](p2_energy.png)

![train_curves](train_curves.png)

## Run folders used

- `E04-W128-p1 s0`: `runs/failure_study/2026-10-28_15-19-31_mlp_peakon1_s0`
- `E04-W128-p1 s1`: `runs/failure_study/2026-10-28_19-27-07_mlp_peakon1_s1`
- `E04-W128-p1 s2`: `runs/failure_study/2026-10-29_00-07-20_mlp_peakon1_s2`
- `E04-W256-p1 s0`: `runs/failure_study/2026-10-28_15-19-32_mlp_peakon1_s0`
- `E04-W256-p1 s1`: `runs/failure_study/2026-10-28_20-25-18_mlp_peakon1_s1`
- `E04-W256-p1 s2`: `runs/failure_study/2026-10-29_00-15-48_mlp_peakon1_s2`
- `peakon1_field s0`: `runs/holden_raynaud/2026-09-26_13-45-20_mlp_peakon1_s0`
- `peakon1_field s1`: `runs/holden_raynaud/2026-09-26_14-02-52_mlp_peakon1_s1`
- `peakon1_field s2`: `runs/holden_raynaud/2026-09-26_14-20-26_mlp_peakon1_s2`
- `peakon1_field s3`: `runs/holden_raynaud/2026-09-26_14-37-57_mlp_peakon1_s3`
- `peakon1_field s4`: `runs/holden_raynaud/2026-09-26_14-55-00_mlp_peakon1_s4`
- `E04-L-base s0`: `runs/failure_study/2026-10-28_14-26-48_mlp_peakon2_s0`
- `E04-L-base s1`: `runs/failure_study/2026-10-28_17-50-45_mlp_peakon2_s1`
- `E04-L-base s2`: `runs/failure_study/2026-10-28_21-46-57_mlp_peakon2_s2`
- `E04-L-warm s0`: `runs/failure_study/2026-10-28_15-19-30_mlp_peakon2_s0`
- `E04-L-warm s1`: `runs/failure_study/2026-10-28_18-56-27_mlp_peakon2_s1`
- `E04-L-warm s2`: `runs/failure_study/2026-10-28_23-23-54_mlp_peakon2_s2`
- `E04-W128-p2 s0`: `runs/failure_study/2026-10-28_16-33-08_mlp_peakon2_s0`
- `E04-W128-p2 s1`: `runs/failure_study/2026-10-28_20-25-41_mlp_peakon2_s1`
- `E04-W128-p2 s2`: `runs/failure_study/2026-10-29_00-57-58_mlp_peakon2_s2`
- `E04-W256-p2 s0`: `runs/failure_study/2026-10-28_16-55-43_mlp_peakon2_s0`
- `E04-W256-p2 s1`: `runs/failure_study/2026-10-28_20-36-06_mlp_peakon2_s1`
- `E04-W256-p2 s2`: `runs/failure_study/2026-10-29_01-19-14_mlp_peakon2_s2`
- `peakon2_field s0`: `runs/holden_raynaud/2026-09-26_13-45-30_mlp_peakon2_s0`
- `peakon2_field s1`: `runs/holden_raynaud/2026-09-26_14-02-57_mlp_peakon2_s1`
- `peakon2_field s2`: `runs/holden_raynaud/2026-09-26_14-20-25_mlp_peakon2_s2`
- `peakon2_field s3`: `runs/holden_raynaud/2026-09-26_14-37-52_mlp_peakon2_s3`
- `peakon2_field s4`: `runs/holden_raynaud/2026-09-26_14-55-41_mlp_peakon2_s4`
- `E03-T7-soft s0`: `runs/failure_study/2026-10-27_13-49-17_mlp_peakon2_s0`
- `E03-T7-soft s1`: `runs/failure_study/2026-10-27_13-58-18_mlp_peakon2_s1`
- `E03-T7-soft s2`: `runs/failure_study/2026-10-27_14-08-54_mlp_peakon2_s2`
- `E03-T6-soft s0`: `runs/failure_study/2026-10-27_13-25-03_mlp_peakon2_s0`
- `E03-T6-soft s1`: `runs/failure_study/2026-10-27_13-28-38_mlp_peakon2_s1`
- `E03-T6-soft s2`: `runs/failure_study/2026-10-27_13-33-08_mlp_peakon2_s2`
