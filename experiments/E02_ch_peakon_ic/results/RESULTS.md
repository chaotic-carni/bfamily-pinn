# E02 results

| id | result |
|---|---|
| P4a | PASS |
| P4b | FAIL |
| P5a | PASS |
| P5b | FAIL |
| P5c | FAIL |
| P5d | PASS |

## Predictions

### P4a: T4a mean `total` (hard-IC loss), threshold: T2-hard mean $\geq 100\times$ baseline-hard mean

| group | run_name | total | ch_pde | ch_bc | rel_l2_u | h1_rel_max | peak_pos_T | u_0_T | u_5_T |
|---|---|---|---|---|---|---|---|---|---|
| T2-hard | E01-T2-hard s0 | 2.023e+02 | 2.023e+02 | 8.659e-08 | 0.0030 | 0.2095 | 4.9980 | 0.0136 | 0.9888 |
| T2-hard | E01-T2-hard s1 | 2.259e+02 | 2.259e+02 | 1.134e-07 | 0.0035 | 0.2080 | 4.9980 | 0.0167 | 0.9836 |
| T2-hard | E01-T2-hard s2 | 2.109e+02 | 2.109e+02 | 7.596e-08 | 0.0032 | 0.2042 | 4.9990 | 0.0174 | 0.9851 |
| baseline-hard | peakon1_field_hard s0 | 1.069e-08 | 3.134e-09 | 7.555e-09 | 1.1035 | 1.4096 | -0.0000 | 1.0000 | 0.0065 |
| baseline-hard | peakon1_field_hard s1 | 1.459e-08 | 5.218e-09 | 9.370e-09 | 1.1033 | 1.4094 | -0.0000 | 1.0000 | 0.0068 |
| baseline-hard | peakon1_field_hard s2 | 9.537e-09 | 2.770e-09 | 6.768e-09 | 1.1034 | 1.4096 | -0.0000 | 1.0000 | 0.0066 |
| baseline-hard | peakon1_field_hard s3 | 1.016e-08 | 2.386e-09 | 7.776e-09 | 1.1033 | 1.4094 | -0.0000 | 1.0000 | 0.0068 |
| baseline-hard | peakon1_field_hard s4 | 7.232e-09 | 1.399e-09 | 5.833e-09 | 1.1034 | 1.4095 | -0.0000 | 1.0000 | 0.0066 |

threshold: mean of `total` over `group == "T2-hard"` $\geq$ 100 $\times$ mean over `group == "baseline-hard"`

mean over `group == "T2-hard"`: 2.130e+02 (n=3); mean over `group == "baseline-hard"`: 1.044e-08 (n=5); ratio 2.040e+10

**PASS**

### P4b: T4 end state, threshold: all 3 seeds end `peak_pos_T` $<2.5$, $u(0,T)>0.8$ and $u(5,T)<0.2$

| seed | end_peak_pos_T | u_0_T | u_5_T | met |
|---|---|---|---|---|
| 0 | 5.5723 | 0.4794 | 0.7453 | no |
| 1 | 5.7508 | 0.4233 | 0.6745 | no |
| 2 | 5.1408 | 0.6936 | 0.8892 | no |

every row meets all of:

- `all_lt`: FAIL; `end_peak_pos_T` < 2.5 for every row

- `all_gt`: FAIL; `u_0_T` > 0.8 for every row

- `all_lt`: FAIL; `u_5_T` < 0.2 for every row

**FAIL**

### P5a: T5 mean over seeds of $\hat h(0)$ and `ch_pde`, threshold: both increase monotonically over $\lambda_{ic}=0.1\to1000$

| run_name | lambda_ic | seed | h_0 | ch_pde |
|---|---|---|---|---|
| E02-T5-ic0.1 s0 | 0.1 | 0 | 0.8978 | 2.506e-06 |
| E02-T5-ic1 s0 | 1 | 0 | 0.9506 | 3.475e-06 |
| E02-T5-ic10 s0 | 10 | 0 | 0.9648 | 3.142e-05 |
| E02-T5-ic100 s0 | 100 | 0 | 0.9870 | 1.188e-04 |
| E02-T5-ic1000 s0 | 1000 | 0 | 0.9938 | 2.602e-04 |
| E02-T5-ic0.1 s1 | 0.1 | 1 | 0.8900 | 2.494e-06 |
| E02-T5-ic1 s1 | 1 | 1 | 0.9457 | 6.728e-06 |
| E02-T5-ic10 s1 | 10 | 1 | 0.9851 | 1.790e-05 |
| E02-T5-ic100 s1 | 100 | 1 | 0.9856 | 1.553e-04 |
| E02-T5-ic1000 s1 | 1000 | 1 | 0.9932 | 2.853e-04 |

all of:

- `monotone`: PASS; `h_0` strictly increasing over `lambda_ic` taken ascending (means over equal keys)

| lambda_ic | n | mean h_0 |
|---|---|---|
| 0.1 | 2 | 0.8939 |
| 1 | 2 | 0.9481 |
| 10 | 2 | 0.9750 |
| 100 | 2 | 0.9863 |
| 1000 | 2 | 0.9935 |

- `monotone`: PASS; `ch_pde` strictly increasing over `lambda_ic` taken ascending (means over equal keys)

| lambda_ic | n | mean ch_pde |
|---|---|---|
| 0.1 | 2 | 2.500e-06 |
| 1 | 2 | 5.102e-06 |
| 10 | 2 | 2.466e-05 |
| 100 | 2 | 1.371e-04 |
| 1000 | 2 | 2.727e-04 |

**PASS**

### P5b: T5 mean over seeds of $|\hat q(T)-5|$, threshold: decreases monotonically over $\lambda_{ic}=0.1\to100$

| run_name | lambda_ic | seed | q_T | dq_T |
|---|---|---|---|---|
| E02-T5-ic0.1 s0 | 0.1 | 0 | 4.6179 | 0.3821 |
| E02-T5-ic1 s0 | 1 | 0 | 4.7827 | 0.2173 |
| E02-T5-ic10 s0 | 10 | 0 | 4.9318 | 0.0682 |
| E02-T5-ic100 s0 | 100 | 0 | 5.3634 | 0.3634 |
| E02-T5-ic1000 s0 | 1000 | 0 | 4.4415 | 0.5585 |
| E02-T5-ic0.1 s1 | 0.1 | 1 | 4.6095 | 0.3905 |
| E02-T5-ic1 s1 | 1 | 1 | 4.7785 | 0.2215 |
| E02-T5-ic10 s1 | 10 | 1 | 5.0788 | 0.0788 |
| E02-T5-ic100 s1 | 100 | 1 | 5.5387 | 0.5387 |
| E02-T5-ic1000 s1 | 1000 | 1 | 5.5324 | 0.5324 |

threshold: `dq_T` strictly decreasing over `lambda_ic` taken ascending, keys in [0.1, 100] (means over equal keys)

| lambda_ic | n | mean dq_T |
|---|---|---|
| 0.1 | 2 | 0.3863 |
| 1 | 2 | 0.2194 |
| 10 | 2 | 0.0735 |
| 100 | 2 | 0.4510 |

mean $|\hat q(T)-5|$ at $\lambda_{ic}=1000$ (no threshold): 0.5455

**FAIL**

### P5c: $|\bar v-\bar h|/\bar h$ for every T5 run and soft baseline, threshold: $<0.03$ for every run

| run_name | v_bar | h_bar | rel | met |
|---|---|---|---|---|
| E02-T5-ic0.1 s0 | 0.9253 | 0.8952 | 0.0337 | no |
| E02-T5-ic1 s0 | 0.9581 | 0.9408 | 0.0184 | yes |
| E02-T5-ic10 s0 | 0.9904 | 0.9649 | 0.0264 | yes |
| E02-T5-ic100 s0 | 1.0799 | 1.0591 | 0.0196 | yes |
| E02-T5-ic1000 s0 | 0.8767 | 0.8370 | 0.0475 | no |
| E02-T5-ic0.1 s1 | 0.9243 | 0.8894 | 0.0392 | no |
| E02-T5-ic1 s1 | 0.9571 | 0.9359 | 0.0227 | yes |
| E02-T5-ic10 s1 | 1.0190 | 1.0102 | 0.0088 | yes |
| E02-T5-ic100 s1 | 1.1185 | 1.0874 | 0.0286 | yes |
| E02-T5-ic1000 s1 | 1.1203 | 1.0896 | 0.0282 | yes |
| peakon1_field s0 | 0.9581 | 0.9408 | 0.0184 | yes |
| peakon1_field s1 | 0.9571 | 0.9359 | 0.0227 | yes |
| peakon1_field s2 | 0.9673 | 0.9469 | 0.0215 | yes |
| peakon1_field s3 | 0.9621 | 0.9377 | 0.0260 | yes |
| peakon1_field s4 | 0.9697 | 0.9493 | 0.0215 | yes |

threshold: `rel` < 0.03 for every row

**FAIL**

### P5d: $\hat q(T)$ of `E02-T5-ic1 s0,s1` versus the 5 baselines, threshold: both inside [min − 0.05, max + 0.05] of the baselines

| group | run_name | q_T | met |
|---|---|---|---|
| T5 | E02-T5-ic1 s0 | 4.7827 | yes |
| T5 | E02-T5-ic1 s1 | 4.7785 | yes |
| baseline | peakon1_field s0 | 4.7827 |  |
| baseline | peakon1_field s1 | 4.7785 |  |
| baseline | peakon1_field s2 | 4.8258 |  |
| baseline | peakon1_field s3 | 4.8006 |  |
| baseline | peakon1_field s4 | 4.8279 |  |

threshold: `q_T` of `group == "T5"` inside [min − 0.05, max + 0.05] of `group == "baseline"`

interval [4.7285, 4.8779]

**PASS**

## Plots

![trajectories](trajectories.png)

![v_vs_h](v_vs_h.png)

![t4_curves](t4_curves.png)

## Run folders used

- `E01-T2-hard s0`: `runs/failure_study/2026-10-27_09-12-20_mlp_peakon1_s0`
- `E01-T2-hard s1`: `runs/failure_study/2026-10-27_09-16-23_mlp_peakon1_s1`
- `E01-T2-hard s2`: `runs/failure_study/2026-10-27_09-19-44_mlp_peakon1_s2`
- `peakon1_field_hard s0`: `runs/holden_raynaud/2026-09-26_15-13-38_mlp_peakon1_s0`
- `peakon1_field_hard s1`: `runs/holden_raynaud/2026-09-26_15-30-15_mlp_peakon1_s1`
- `peakon1_field_hard s2`: `runs/holden_raynaud/2026-09-26_15-46-56_mlp_peakon1_s2`
- `peakon1_field_hard s3`: `runs/holden_raynaud/2026-09-26_16-03-25_mlp_peakon1_s3`
- `peakon1_field_hard s4`: `runs/holden_raynaud/2026-09-26_16-20-04_mlp_peakon1_s4`
- `E02-T4-hard s0`: `runs/failure_study/2026-10-27_10-07-28_mlp_peakon1_s0`
- `E02-T4-hard s1`: `runs/failure_study/2026-10-27_10-17-50_mlp_peakon1_s1`
- `E02-T4-hard s2`: `runs/failure_study/2026-10-27_10-28-33_mlp_peakon1_s2`
- `E02-T5-ic0.1 s0`: `runs/failure_study/2026-10-27_10-38-13_mlp_peakon1_s0`
- `E02-T5-ic1 s0`: `runs/failure_study/2026-10-27_10-47-02_mlp_peakon1_s0`
- `E02-T5-ic10 s0`: `runs/failure_study/2026-10-27_10-56-15_mlp_peakon1_s0`
- `E02-T5-ic100 s0`: `runs/failure_study/2026-10-27_11-05-16_mlp_peakon1_s0`
- `E02-T5-ic1000 s0`: `runs/failure_study/2026-10-27_11-15-11_mlp_peakon1_s0`
- `E02-T5-ic0.1 s1`: `runs/failure_study/2026-10-27_11-24-23_mlp_peakon1_s1`
- `E02-T5-ic1 s1`: `runs/failure_study/2026-10-27_11-33-23_mlp_peakon1_s1`
- `E02-T5-ic10 s1`: `runs/failure_study/2026-10-27_11-42-07_mlp_peakon1_s1`
- `E02-T5-ic100 s1`: `runs/failure_study/2026-10-27_11-50-44_mlp_peakon1_s1`
- `E02-T5-ic1000 s1`: `runs/failure_study/2026-10-27_11-59-54_mlp_peakon1_s1`
- `peakon1_field s0`: `runs/holden_raynaud/2026-09-26_13-45-20_mlp_peakon1_s0`
- `peakon1_field s1`: `runs/holden_raynaud/2026-09-26_14-02-52_mlp_peakon1_s1`
- `peakon1_field s2`: `runs/holden_raynaud/2026-09-26_14-20-26_mlp_peakon1_s2`
- `peakon1_field s3`: `runs/holden_raynaud/2026-09-26_14-37-57_mlp_peakon1_s3`
- `peakon1_field s4`: `runs/holden_raynaud/2026-09-26_14-55-00_mlp_peakon1_s4`
