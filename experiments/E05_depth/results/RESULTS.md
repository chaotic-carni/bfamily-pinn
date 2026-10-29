# E05 results

| id | result |
|---|---|
| P11a | PASS |
| P11b | FAIL |
| P11c | PASS |
| P11d | PASS |

## Predictions

### P11a: Depths 2 and 8 can both fit two interacting peaks from data. `E05-D*-fit` final `rel_l2_u`, threshold: both $<0.05$

| group | run_name | depth | rel_l2_u | met |
|---|---|---|---|---|
| E05-D2-fit | E05-D2-fit s0 | 2 | 0.0140 | yes |
| E05-D8-fit | E05-D8-fit s0 | 8 | 0.0024 | yes |

threshold: `rel_l2_u` < 0.05 for every row

**PASS**

### P11b: Depth does not change the one-peak answer. `E05-D*-p1` $\hat q(T)$ and $\hat h(0)$, threshold: every run inside [min − 0.05, max + 0.05] of the `baseline-p1` runs for $\hat q(T)$ and inside [min − 0.02, max + 0.02] for $\hat h(0)$

| group | run_name | depth | q_T | h_0 |
|---|---|---|---|---|
| E05-D2-p1 | E05-D2-p1 s0 | 2 | 4.7817 | 0.9161 |
| E05-D2-p1 | E05-D2-p1 s1 | 2 | 4.7407 | 0.9099 |
| E05-D2-p1 | E05-D2-p1 s2 | 2 | 4.7827 | 0.9183 |
| E05-D8-p1 | E05-D8-p1 s0 | 8 | 4.7953 | 0.9704 |
| E05-D8-p1 | E05-D8-p1 s1 | 8 | 4.7733 | 0.9759 |
| E05-D8-p1 | E05-D8-p1 s2 | 8 | 4.8877 | 0.9622 |
| baseline-p1 | peakon1_field s0 | 4 | 4.7827 | 0.9506 |
| baseline-p1 | peakon1_field s1 | 4 | 4.7785 | 0.9457 |
| baseline-p1 | peakon1_field s2 | 4 | 4.8258 | 0.9479 |
| baseline-p1 | peakon1_field s3 | 4 | 4.8006 | 0.9381 |
| baseline-p1 | peakon1_field s4 | 4 | 4.8279 | 0.9545 |

all of:

- `within_range_of`: FAIL; `q_T` of `group != "baseline-p1"` inside [min − 0.05, max + 0.05] of `group == "baseline-p1"`

interval [4.7285, 4.8779]

- `within_range_of`: FAIL; `h_0` of `group != "baseline-p1"` inside [min − 0.02, max + 0.02] of `group == "baseline-p1"`

interval [0.9181, 0.9745]

**FAIL**

### P11c: Depth does not fix two peaks. `E05-D*-p2` final `rel_l2_u`, threshold: all $>0.5$

| group | run_name | depth | rel_l2_u | met |
|---|---|---|---|---|
| E05-D2-p2 | E05-D2-p2 s0 | 2 | 0.6894 | yes |
| E05-D2-p2 | E05-D2-p2 s1 | 2 | 0.7024 | yes |
| E05-D2-p2 | E05-D2-p2 s2 | 2 | 0.7094 | yes |
| E05-D8-p2 | E05-D8-p2 s0 | 8 | 0.7246 | yes |
| E05-D8-p2 | E05-D8-p2 s1 | 8 | 0.6893 | yes |
| E05-D8-p2 | E05-D8-p2 s2 | 8 | 0.6874 | yes |

threshold: `rel_l2_u` > 0.5 for every row

**PASS**

### P11d: The two peaks still merge from a fresh start. `E05-D*-p2` `frac_missing` $=$ `n_missing` / `n_times` over $t\in[1,7]$ (times with fewer than 2 peaks of height $\geq 0.05$), threshold: all $>0.5$

| group | run_name | depth | n_missing | n_times | frac_missing | met |
|---|---|---|---|---|---|---|
| E05-D2-p2 | E05-D2-p2 s0 | 2 | 301 | 301 | 1.0000 | yes |
| E05-D2-p2 | E05-D2-p2 s1 | 2 | 301 | 301 | 1.0000 | yes |
| E05-D2-p2 | E05-D2-p2 s2 | 2 | 301 | 301 | 1.0000 | yes |
| E05-D8-p2 | E05-D8-p2 s0 | 8 | 249 | 301 | 0.8272 | yes |
| E05-D8-p2 | E05-D8-p2 s1 | 8 | 301 | 301 | 1.0000 | yes |
| E05-D8-p2 | E05-D8-p2 s2 | 8 | 301 | 301 | 1.0000 | yes |

threshold: `frac_missing` > 0.5 for every row

**PASS**

## Tables

### one peak (peakon1_field, 201 times), one row per run, by depth

| depth | group | run_name | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | h_0 | q_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | E05-D2-p1 | E05-D2-p1 s0 | 0.1256 | 0.5305 | 8.760e-05 | 4.029e-05 | 4.718e-05 | 1.300e-07 | 0.9161 | 4.7817 | 0.8744 | 0.0117 | 0.0540 | 318 |
| 2 | E05-D2-p1 | E05-D2-p1 s1 | 0.1428 | 0.5744 | 1.009e-04 | 4.614e-05 | 5.446e-05 | 2.918e-07 | 0.9099 | 4.7407 | 0.8655 | 0.0053 | 0.0586 | 267 |
| 2 | E05-D2-p1 | E05-D2-p1 s2 | 0.1243 | 0.5314 | 7.731e-05 | 3.551e-05 | 4.154e-05 | 2.672e-07 | 0.9183 | 4.7827 | 0.8764 | 0.0104 | 0.0483 | 280 |
| 4 | baseline-p1 | peakon1_field s0 | 0.1256 | 0.5941 | 1.499e-05 | 3.475e-06 | 1.140e-05 | 1.130e-07 | 0.9506 | 4.7827 | 0.9205 | 0.0246 | 0.0255 | 1045 |
| 4 | baseline-p1 | peakon1_field s1 | 0.1185 | 0.5633 | 2.167e-05 | 6.728e-06 | 1.484e-05 | 1.110e-07 | 0.9457 | 4.7785 | 0.9137 | 0.0330 | 0.0109 | 1047 |
| 4 | baseline-p1 | peakon1_field s2 | 0.0961 | 0.4981 | 2.140e-05 | 6.739e-06 | 1.465e-05 | 1.483e-08 | 0.9479 | 4.8258 | 0.9155 | 0.0008 | 0.0272 | 1044 |
| 4 | baseline-p1 | peakon1_field s3 | 0.1136 | 0.5298 | 2.946e-05 | 8.691e-06 | 2.073e-05 | 4.332e-08 | 0.9381 | 4.8006 | 0.9010 | 0.0086 | 0.0413 | 1015 |
| 4 | baseline-p1 | peakon1_field s4 | 0.0944 | 0.4992 | 2.281e-05 | 8.390e-06 | 1.439e-05 | 3.195e-08 | 0.9545 | 4.8279 | 0.9257 | 0.0208 | 0.0149 | 1034 |
| 8 | E05-D8-p1 | E05-D8-p1 s0 | 0.1031 | 0.5564 | 8.181e-06 | 4.479e-06 | 3.626e-06 | 7.580e-08 | 0.9704 | 4.7953 | 0.9522 | 0.0652 | 0.0194 | 1102 |
| 8 | E05-D8-p1 | E05-D8-p1 s1 | 0.1128 | 0.5932 | 7.629e-06 | 5.201e-06 | 2.380e-06 | 4.813e-08 | 0.9759 | 4.7733 | 0.9604 | 0.0952 | 0.0423 | 944 |
| 8 | E05-D8-p1 | E05-D8-p1 s2 | 0.0661 | 0.4074 | 1.281e-05 | 6.437e-06 | 6.357e-06 | 1.855e-08 | 0.9622 | 4.8877 | 0.9384 | 0.0103 | 0.0374 | 1021 |

### two peaks (each run on its own case, 401 times), one row per run, by depth

| depth | group | run_name | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | n_missing | n_times | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | E05-D2-fit | E05-D2-fit s0 | 0.0140 | 0.2698 | 2.323e+01 | 2.323e+01 | 2.335e-05 | 1.252e-06 | 19 | 301 | 0.9705 | 0.0321 | 0.0049 | 134 |
| 2 | E05-D2-p2 | E05-D2-p2 s0 | 0.6894 | 1.1877 | 1.567e-03 | 7.105e-04 | 8.549e-04 | 1.440e-06 | 301 | 301 | 0.8605 | 0.3047 | 0.0983 | 579 |
| 2 | E05-D2-p2 | E05-D2-p2 s1 | 0.7024 | 1.1757 | 1.718e-03 | 7.817e-04 | 9.326e-04 | 4.144e-06 | 301 | 301 | 0.8432 | 0.3432 | 0.0955 | 311 |
| 2 | E05-D2-p2 | E05-D2-p2 s2 | 0.7094 | 1.1856 | 1.224e-03 | 6.905e-04 | 5.305e-04 | 3.188e-06 | 301 | 301 | 0.8830 | 0.3271 | 0.1058 | 324 |
| 4 | D4-fit | E03-T6-soft s0 | 0.0031 | 0.1312 | 2.008e+01 | 2.008e+01 | 1.513e-06 | 2.430e-08 | 0 | 301 | 0.9719 | 0.0184 | 0.0018 | 209 |
| 4 | D4-fit | E03-T6-soft s1 | 0.0031 | 0.1435 | 2.745e+01 | 2.745e+01 | 3.466e-06 | 1.943e-08 | 0 | 301 | 0.9699 | 0.0240 | 0.0013 | 263 |
| 4 | D4-fit | E03-T6-soft s2 | 0.0035 | 0.1513 | 4.022e+01 | 4.022e+01 | 3.605e-06 | 4.385e-08 | 0 | 301 | 0.9654 | 0.0290 | 0.0009 | 249 |
| 4 | baseline-p2 | peakon2_field s0 | 0.6758 | 1.1797 | 7.034e-04 | 4.000e-04 | 3.029e-04 | 3.910e-07 | 301 | 301 | 0.8940 | 0.3549 | 0.1317 | 1040 |
| 4 | baseline-p2 | peakon2_field s1 | 0.6728 | 1.1771 | 5.871e-04 | 3.199e-04 | 2.664e-04 | 7.716e-07 | 301 | 301 | 0.9214 | 0.4441 | 0.1421 | 1040 |
| 4 | baseline-p2 | peakon2_field s2 | 0.6851 | 1.1853 | 5.735e-04 | 3.354e-04 | 2.378e-04 | 3.005e-07 | 301 | 301 | 0.9071 | 0.3930 | 0.0715 | 1039 |
| 4 | baseline-p2 | peakon2_field s3 | 0.6851 | 1.1923 | 4.074e-04 | 2.323e-04 | 1.747e-04 | 3.939e-07 | 294 | 301 | 0.9362 | 0.4799 | 0.1405 | 1060 |
| 4 | baseline-p2 | peakon2_field s4 | 0.6572 | 1.1782 | 4.762e-04 | 2.693e-04 | 2.064e-04 | 4.803e-07 | 301 | 301 | 0.9536 | 0.4180 | 0.0803 | 1017 |
| 8 | E05-D8-fit | E05-D8-fit s0 | 0.0024 | 0.1187 | 1.190e+01 | 1.190e+01 | 1.526e-06 | 8.347e-09 | 0 | 301 | 0.9755 | 0.0172 | 0.0015 | 364 |
| 8 | E05-D8-p2 | E05-D8-p2 s0 | 0.7246 | 1.1801 | 1.792e-04 | 1.217e-04 | 5.734e-05 | 1.814e-07 | 249 | 301 | 0.9381 | 0.5253 | 0.2191 | 1232 |
| 8 | E05-D8-p2 | E05-D8-p2 s1 | 0.6893 | 1.1880 | 2.266e-04 | 1.375e-04 | 8.875e-05 | 3.108e-07 | 301 | 301 | 0.9754 | 0.3915 | 0.2164 | 953 |
| 8 | E05-D8-p2 | E05-D8-p2 s2 | 0.6874 | 1.1790 | 6.774e-04 | 4.019e-04 | 2.751e-04 | 3.634e-07 | 301 | 301 | 0.9200 | 0.3881 | 0.1248 | 1073 |

## Plots

![p1_trajectories](p1_trajectories.png)

![p2_positions](p2_positions.png)

![p2_heights](p2_heights.png)

![p1_energy](p1_energy.png)

![p2_energy](p2_energy.png)

![train_curves](train_curves.png)

## Run folders used

- `E05-D2-p1 s0`: `runs/failure_study/2026-10-29_04-41-52_mlp_peakon1_s0`
- `E05-D2-p1 s1`: `runs/failure_study/2026-10-29_05-36-39_mlp_peakon1_s1`
- `E05-D2-p1 s2`: `runs/failure_study/2026-10-29_06-18-28_mlp_peakon1_s2`
- `E05-D8-p1 s0`: `runs/failure_study/2026-10-29_04-47-19_mlp_peakon1_s0`
- `E05-D8-p1 s1`: `runs/failure_study/2026-10-29_05-41-14_mlp_peakon1_s1`
- `E05-D8-p1 s2`: `runs/failure_study/2026-10-29_06-23-16_mlp_peakon1_s2`
- `peakon1_field s0`: `runs/holden_raynaud/2026-09-26_13-45-20_mlp_peakon1_s0`
- `peakon1_field s1`: `runs/holden_raynaud/2026-09-26_14-02-52_mlp_peakon1_s1`
- `peakon1_field s2`: `runs/holden_raynaud/2026-09-26_14-20-26_mlp_peakon1_s2`
- `peakon1_field s3`: `runs/holden_raynaud/2026-09-26_14-37-57_mlp_peakon1_s3`
- `peakon1_field s4`: `runs/holden_raynaud/2026-09-26_14-55-00_mlp_peakon1_s4`
- `E05-D2-fit s0`: `runs/failure_study/2026-10-29_04-33-19_mlp_peakon2_s0`
- `E05-D8-fit s0`: `runs/failure_study/2026-10-29_04-35-40_mlp_peakon2_s0`
- `E03-T6-soft s0`: `runs/failure_study/2026-10-27_13-25-03_mlp_peakon2_s0`
- `E03-T6-soft s1`: `runs/failure_study/2026-10-27_13-28-38_mlp_peakon2_s1`
- `E03-T6-soft s2`: `runs/failure_study/2026-10-27_13-33-08_mlp_peakon2_s2`
- `E05-D2-p2 s0`: `runs/failure_study/2026-10-29_05-05-54_mlp_peakon2_s0`
- `E05-D2-p2 s1`: `runs/failure_study/2026-10-29_05-57-07_mlp_peakon2_s1`
- `E05-D2-p2 s2`: `runs/failure_study/2026-10-29_06-40-26_mlp_peakon2_s2`
- `E05-D8-p2 s0`: `runs/failure_study/2026-10-29_05-15-51_mlp_peakon2_s0`
- `E05-D8-p2 s1`: `runs/failure_study/2026-10-29_06-02-27_mlp_peakon2_s1`
- `E05-D8-p2 s2`: `runs/failure_study/2026-10-29_06-45-58_mlp_peakon2_s2`
- `peakon2_field s0`: `runs/holden_raynaud/2026-09-26_13-45-30_mlp_peakon2_s0`
- `peakon2_field s1`: `runs/holden_raynaud/2026-09-26_14-02-57_mlp_peakon2_s1`
- `peakon2_field s2`: `runs/holden_raynaud/2026-09-26_14-20-25_mlp_peakon2_s2`
- `peakon2_field s3`: `runs/holden_raynaud/2026-09-26_14-37-52_mlp_peakon2_s3`
- `peakon2_field s4`: `runs/holden_raynaud/2026-09-26_14-55-41_mlp_peakon2_s4`
