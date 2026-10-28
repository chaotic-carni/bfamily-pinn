# E03 results

| id | result |
|---|---|
| P6a | PASS |
| P6b | PASS |
| P6c | PASS |
| P6d | PASS |
| P6e | FAIL |
| P7a | FAIL |
| P7b | PASS |
| P8a | FAIL |
| P8b | PASS |
| P8c | PASS |

## Predictions

### P6a: T6, threshold: all 6 runs `rel_l2_u` $<0.05$ and both $|\hat q_i(8)-q_i(8)|<0.1$

| run_name | rel_l2_u | dq1_T | dq2_T | met |
|---|---|---|---|---|
| E03-T6-soft s0 | 0.0031 | 0.0133 | 0.0052 | yes |
| E03-T6-soft s1 | 0.0031 | 0.0060 | 0.0044 | yes |
| E03-T6-soft s2 | 0.0035 | 0.0101 | 0.0044 | yes |
| E03-T6-hard s0 | 0.0063 | 0.0060 | 0.0011 | yes |
| E03-T6-hard s1 | 0.0056 | 0.0112 | 0.0060 | yes |
| E03-T6-hard s2 | 0.0064 | 0.0019 | 0.0069 | yes |

every row meets all of:

- `all_lt`: PASS; `rel_l2_u` < 0.05 for every row

- `all_lt`: PASS; `dq1_T` < 0.1 for every row

- `all_lt`: PASS; `dq2_T` < 0.1 for every row

**PASS**

### P6b: `t6a_soft` mean `total`, threshold: T6-soft mean $\geq$ baseline mean

| group | run_name | total | ch_pde | ch_ic | ch_bc | rel_l2_u | peak_pos_T |
|---|---|---|---|---|---|---|---|
| T6-soft | E03-T6-soft s0 | 2.008e+01 | 2.008e+01 | 1.513e-06 | 2.430e-08 | 0.0031 | 16.6492 |
| T6-soft | E03-T6-soft s1 | 2.745e+01 | 2.745e+01 | 3.466e-06 | 1.943e-08 | 0.0031 | 16.6508 |
| T6-soft | E03-T6-soft s2 | 4.022e+01 | 4.022e+01 | 3.605e-06 | 4.385e-08 | 0.0035 | 16.6508 |
| baseline | peakon2_field s0 | 7.034e-04 | 4.000e-04 | 3.029e-04 | 3.910e-07 | 0.6758 | 13.8017 |
| baseline | peakon2_field s1 | 5.871e-04 | 3.199e-04 | 2.664e-04 | 7.716e-07 | 0.6728 | 13.7756 |
| baseline | peakon2_field s2 | 5.735e-04 | 3.354e-04 | 2.378e-04 | 3.005e-07 | 0.6851 | 13.6482 |
| baseline | peakon2_field s3 | 4.074e-04 | 2.323e-04 | 1.747e-04 | 3.939e-07 | 0.6851 | 13.9927 |
| baseline | peakon2_field s4 | 4.762e-04 | 2.693e-04 | 2.064e-04 | 4.803e-07 | 0.6572 | 13.8817 |

threshold: mean of `total` over `group == "T6-soft"` $\geq$ 1 $\times$ mean over `group == "baseline"`

mean over `group == "T6-soft"`: 2.925e+01 (n=3); mean over `group == "baseline"`: 5.495e-04 (n=5); ratio 5.323e+04

**PASS**

### P6c: `t6a_hard` mean `total`, threshold: T6-hard mean $\geq 100\times$ baseline-hard mean

| group | run_name | total | ch_pde | ch_bc | rel_l2_u | peak_pos_T |
|---|---|---|---|---|---|---|
| T6-hard | E03-T6-hard s0 | 1.971e+02 | 1.971e+02 | 2.564e-07 | 0.0063 | 16.6524 |
| T6-hard | E03-T6-hard s1 | 2.176e+02 | 2.176e+02 | 2.956e-07 | 0.0056 | 16.6475 |
| T6-hard | E03-T6-hard s2 | 1.811e+02 | 1.811e+02 | 1.671e-07 | 0.0064 | 16.6475 |
| baseline-hard | peakon2_field_hard s0 | 3.635e-08 | 7.801e-09 | 2.855e-08 | 1.2560 | 0.0003 |
| baseline-hard | peakon2_field_hard s1 | 3.987e-08 | 9.734e-09 | 3.013e-08 | 1.2559 | 0.0003 |
| baseline-hard | peakon2_field_hard s2 | 3.138e-08 | 7.774e-09 | 2.360e-08 | 1.2560 | 0.0003 |
| baseline-hard | peakon2_field_hard s3 | 3.328e-08 | 4.514e-09 | 2.876e-08 | 1.2558 | 0.0003 |
| baseline-hard | peakon2_field_hard s4 | 3.172e-08 | 4.812e-09 | 2.691e-08 | 1.2559 | 0.0003 |

threshold: mean of `total` over `group == "T6-hard"` $\geq$ 100 $\times$ mean over `group == "baseline-hard"`

mean over `group == "T6-hard"`: 1.986e+02 (n=3); mean over `group == "baseline-hard"`: 3.452e-08 (n=5); ratio 5.753e+09

**PASS**

### P6d: T7 `rel_l2_u` start (`init_eval`) versus end (`end_eval`), threshold: all 3 seeds end $>2\times$ start

| label | start_rel_l2_u | end_rel_l2_u | ratio | met |
|---|---|---|---|---|
| s0 | 0.0031 | 0.4468 | 145.5816 | yes |
| s1 | 0.0031 | 0.2303 | 73.5379 | yes |
| s2 | 0.0035 | 0.8115 | 234.3959 | yes |

threshold: `ratio` > 2 for every row

**PASS**

### P6e: T7 end `rel_l2_u` versus the 5 soft baselines, threshold: all 3 seeds inside [min − 0.1, max + 0.1] of the baselines

| group | run_name | rel_l2_u | met |
|---|---|---|---|
| baseline | peakon2_field s0 | 0.6758 |  |
| baseline | peakon2_field s1 | 0.6728 |  |
| baseline | peakon2_field s2 | 0.6851 |  |
| baseline | peakon2_field s3 | 0.6851 |  |
| baseline | peakon2_field s4 | 0.6572 |  |
| T7 | E03-T7-soft s0 | 0.4468 | no |
| T7 | E03-T7-soft s1 | 0.2303 | no |
| T7 | E03-T7-soft s2 | 0.8115 | no |

threshold: `rel_l2_u` of `group == "T7"` inside [min − 0.1, max + 0.1] of `group == "baseline"`

interval [0.5572, 0.7851]

**FAIL**

### P7a: median per-peak $|\hat v_i-\hat h_i|/\hat h_i$ over $t\in[0.2,7.8]$ (both peaks found), threshold: $<0.05$ for both peaks in every T7, T8 and soft baseline run

| run_name | speed_err_1 | speed_err_2 | n_missing | met |
|---|---|---|---|---|
| E03-T7-soft s0 | 0.0756 | 0.0450 | 140 | no |
| E03-T7-soft s1 | 0.0426 | 0.0422 | 156 | yes |
| E03-T7-soft s2 | 0.1403 | 0.1773 | 0 | no |
| E03-T8-ic1 s0 | -37.7511 | 0.2314 | 79 | no |
| E03-T8-ic10 s0 | 623.2802 | 0.1330 | 217 | no |
| E03-T8-ic100 s0 | 49.6420 | 0.3491 | 63 | no |
| E03-T8-ic10 s1 | 234.9488 | 0.1317 | 131 | no |
| E03-T8-ic100 s1 | 0.0439 | 0.0791 | 288 | no |
| peakon2_field s0 | -37.7511 | 0.2314 | 79 | no |
| peakon2_field s1 | -284.3627 | 0.2308 | 109 | no |
| peakon2_field s2 | 1819.5030 | 0.2118 | 156 | no |
| peakon2_field s3 | 73.1875 | 0.1890 | 102 | no |
| peakon2_field s4 | 10.0751 | 0.1804 | 227 | no |

every row meets all of:

- `all_lt`: FAIL; `speed_err_1` < 0.05 for every row

- `all_lt`: FAIL; `speed_err_2` < 0.05 for every row

**FAIL**

### P7b: soft baselines $E(0)$ relative to exact, threshold: all 5 below exact by more than 1% ($E(0)/E_{exact}<0.99$)

| run_name | E0_rel | M0_rel | met |
|---|---|---|---|
| peakon2_field s0 | 0.8940 | 1.0017 | yes |
| peakon2_field s1 | 0.9214 | 1.0046 | yes |
| peakon2_field s2 | 0.9071 | 1.0017 | yes |
| peakon2_field s3 | 0.9362 | 1.0052 | yes |
| peakon2_field s4 | 0.9536 | 1.0022 | yes |

threshold: `E0_rel` < 0.99 for every row

**PASS**

### P8a: T8 ic10 `rel_l2_u` versus the soft baseline mean, threshold: both ic10 runs below the baseline mean

| group | run_name | rel_l2_u | met |
|---|---|---|---|
| T8 | E03-T8-ic10 s0 | 0.6198 | yes |
| T8 | E03-T8-ic10 s1 | 0.7377 | no |
| baseline | peakon2_field s0 | 0.6758 |  |
| baseline | peakon2_field s1 | 0.6728 |  |
| baseline | peakon2_field s2 | 0.6851 |  |
| baseline | peakon2_field s3 | 0.6851 |  |
| baseline | peakon2_field s4 | 0.6572 |  |

threshold: `rel_l2_u` < mean of `rel_l2_u` where `group == "baseline"` = 0.6752 (n=5) for every row with `group == "T8"`

**FAIL**

### P8b: T8 max relative drift of $E$, threshold: for each seed ic100 drift $>$ ic10 drift

| run_name | lambda_ic | seed | E_drift |
|---|---|---|---|
| E03-T8-ic10 s0 | 10 | 0 | 3.711e-01 |
| E03-T8-ic100 s0 | 100 | 0 | 7.674e-01 |
| E03-T8-ic10 s1 | 10 | 1 | 4.548e-01 |
| E03-T8-ic100 s1 | 100 | 1 | 5.748e-01 |

threshold: `E_drift` strictly increasing over `lambda_ic` taken ascending, for each `seed`

| seed | lambda_ic | E_drift |
|---|---|---|
| 0 | 10 | 3.711e-01 |
| 0 | 100 | 7.674e-01 |
| 1 | 10 | 4.548e-01 |
| 1 | 100 | 5.748e-01 |

**PASS**

### P8c: `E03-T8-ic1 s0` versus `peakon2_field s0` final `rel_l2_u`, threshold: equal to 4 decimal places

threshold: `rel_l2_u` of `run_name == "E03-T8-ic1 s0"` and of `run_name == "peakon2_field s0"` equal to 4 decimal places

| rows | rel_l2_u | rounded |
|---|---|---|
| run_name == "E03-T8-ic1 s0" | 0.675836 | 0.6758 |
| run_name == "peakon2_field s0" | 0.675836 | 0.6758 |

**PASS**

## Plots

![trajectories](trajectories.png)

![conservation](conservation.png)

![t7_curves](t7_curves.png)

## Run folders used

- `E03-T6-soft s0`: `runs/failure_study/2026-10-27_13-25-03_mlp_peakon2_s0`
- `E03-T6-soft s1`: `runs/failure_study/2026-10-27_13-28-38_mlp_peakon2_s1`
- `E03-T6-soft s2`: `runs/failure_study/2026-10-27_13-33-08_mlp_peakon2_s2`
- `peakon2_field s0`: `runs/holden_raynaud/2026-09-26_13-45-30_mlp_peakon2_s0`
- `peakon2_field s1`: `runs/holden_raynaud/2026-09-26_14-02-57_mlp_peakon2_s1`
- `peakon2_field s2`: `runs/holden_raynaud/2026-09-26_14-20-25_mlp_peakon2_s2`
- `peakon2_field s3`: `runs/holden_raynaud/2026-09-26_14-37-52_mlp_peakon2_s3`
- `peakon2_field s4`: `runs/holden_raynaud/2026-09-26_14-55-41_mlp_peakon2_s4`
- `E03-T6-hard s0`: `runs/failure_study/2026-10-27_13-37-24_mlp_peakon2_s0`
- `E03-T6-hard s1`: `runs/failure_study/2026-10-27_13-41-08_mlp_peakon2_s1`
- `E03-T6-hard s2`: `runs/failure_study/2026-10-27_13-44-58_mlp_peakon2_s2`
- `peakon2_field_hard s0`: `runs/holden_raynaud/2026-09-26_15-13-44_mlp_peakon2_s0`
- `peakon2_field_hard s1`: `runs/holden_raynaud/2026-09-26_15-30-21_mlp_peakon2_s1`
- `peakon2_field_hard s2`: `runs/holden_raynaud/2026-09-26_15-46-52_mlp_peakon2_s2`
- `peakon2_field_hard s3`: `runs/holden_raynaud/2026-09-26_16-03-29_mlp_peakon2_s3`
- `peakon2_field_hard s4`: `runs/holden_raynaud/2026-09-26_16-20-08_mlp_peakon2_s4`
- `E03-T7-soft s0`: `runs/failure_study/2026-10-27_13-49-17_mlp_peakon2_s0`
- `E03-T7-soft s1`: `runs/failure_study/2026-10-27_13-58-18_mlp_peakon2_s1`
- `E03-T7-soft s2`: `runs/failure_study/2026-10-27_14-08-54_mlp_peakon2_s2`
- `E03-T8-ic1 s0`: `runs/failure_study/2026-10-27_14-17-41_mlp_peakon2_s0`
- `E03-T8-ic10 s0`: `runs/failure_study/2026-10-27_14-27-30_mlp_peakon2_s0`
- `E03-T8-ic100 s0`: `runs/failure_study/2026-10-27_14-36-30_mlp_peakon2_s0`
- `E03-T8-ic10 s1`: `runs/failure_study/2026-10-27_14-45-52_mlp_peakon2_s1`
- `E03-T8-ic100 s1`: `runs/failure_study/2026-10-27_14-54-47_mlp_peakon2_s1`
- `E01-T2-hard s0`: `runs/failure_study/2026-10-27_09-12-20_mlp_peakon1_s0`
- `E01-T2-hard s1`: `runs/failure_study/2026-10-27_09-16-23_mlp_peakon1_s1`
- `E01-T2-hard s2`: `runs/failure_study/2026-10-27_09-19-44_mlp_peakon1_s2`
- `E01-T2-soft s0`: `runs/failure_study/2026-10-27_09-02-53_mlp_peakon1_s0`
- `E01-T2-soft s1`: `runs/failure_study/2026-10-27_09-06-46_mlp_peakon1_s1`
- `E01-T2-soft s2`: `runs/failure_study/2026-10-27_09-09-30_mlp_peakon1_s2`
- `E01-T3-soft s0`: `runs/failure_study/2026-10-27_09-23-26_mlp_peakon1_s0`
- `E01-T3-soft s1`: `runs/failure_study/2026-10-27_09-32-52_mlp_peakon1_s1`
- `E01-T3-soft s2`: `runs/failure_study/2026-10-27_09-41-45_mlp_peakon1_s2`
- `E02-T4-hard s0`: `runs/failure_study/2026-10-27_10-07-28_mlp_peakon1_s0`
- `E02-T4-hard s1`: `runs/failure_study/2026-10-27_10-17-50_mlp_peakon1_s1`
- `E02-T4-hard s2`: `runs/failure_study/2026-10-27_10-28-33_mlp_peakon1_s2`
- `E02-T5-ic0.1 s0`: `runs/failure_study/2026-10-27_10-38-13_mlp_peakon1_s0`
- `E02-T5-ic0.1 s1`: `runs/failure_study/2026-10-27_11-24-23_mlp_peakon1_s1`
- `E02-T5-ic1 s0`: `runs/failure_study/2026-10-27_10-47-02_mlp_peakon1_s0`
- `E02-T5-ic1 s1`: `runs/failure_study/2026-10-27_11-33-23_mlp_peakon1_s1`
- `E02-T5-ic10 s0`: `runs/failure_study/2026-10-27_10-56-15_mlp_peakon1_s0`
- `E02-T5-ic10 s1`: `runs/failure_study/2026-10-27_11-42-07_mlp_peakon1_s1`
- `E02-T5-ic100 s0`: `runs/failure_study/2026-10-27_11-05-16_mlp_peakon1_s0`
- `E02-T5-ic100 s1`: `runs/failure_study/2026-10-27_11-50-44_mlp_peakon1_s1`
- `E02-T5-ic1000 s0`: `runs/failure_study/2026-10-27_11-15-11_mlp_peakon1_s0`
- `E02-T5-ic1000 s1`: `runs/failure_study/2026-10-27_11-59-54_mlp_peakon1_s1`
- `peakon1_field s0`: `runs/holden_raynaud/2026-09-26_13-45-20_mlp_peakon1_s0`
- `peakon1_field s1`: `runs/holden_raynaud/2026-09-26_14-02-52_mlp_peakon1_s1`
- `peakon1_field s2`: `runs/holden_raynaud/2026-09-26_14-20-26_mlp_peakon1_s2`
- `peakon1_field s3`: `runs/holden_raynaud/2026-09-26_14-37-57_mlp_peakon1_s3`
- `peakon1_field s4`: `runs/holden_raynaud/2026-09-26_14-55-00_mlp_peakon1_s4`
