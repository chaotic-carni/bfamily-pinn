# E12 results

| id | result |
|---|---|
| P18a | PASS |
| P18b | PASS |
| P18c | FAIL |
| P18d | FAIL |
| P18e | FAIL |

## Predictions

### P18a: The chosen $x$ step rebuilds trained networks accurately. T0 `rec_rel_l2_nq{M}` of the six `E11-crest` networks, threshold: all $<0.005$

| group | run_name | rec_M | met |
|---|---|---|---|
| E11-crest-p2 | E11-crest-p2 s0 | 3.937e-04 | yes |
| E11-crest-p2 | E11-crest-p2 s1 | 3.330e-04 | yes |
| E11-crest-p2 | E11-crest-p2 s2 | 3.305e-04 | yes |
| E11-crest-p1h | E11-crest-p1h s0 | 5.475e-04 | yes |
| E11-crest-p1h | E11-crest-p1h s1 | 4.215e-04 | yes |
| E11-crest-p1h | E11-crest-p1h s2 | 5.577e-04 | yes |

threshold: `rec_M` < 0.005 for every row

**PASS**

### P18b: The right-end condition holds. `right_end` $=\max_t|u(x_{max},t)|$, all `E12-ux` runs, threshold: all $<0.01$

| group | run_name | right_end | met |
|---|---|---|---|
| E12-ux-p2 | E12-ux-p2 s0 | 4.709e-03 | yes |
| E12-ux-p2 | E12-ux-p2 s1 | 2.194e-03 | yes |
| E12-ux-p2 | E12-ux-p2 s2 | 3.179e-03 | yes |
| E12-ux-p1h | E12-ux-p1h s0 | 1.892e-03 | yes |
| E12-ux-p1h | E12-ux-p1h s1 | 9.237e-04 | yes |
| E12-ux-p1h | E12-ux-p1h s2 | 4.253e-04 | yes |

threshold: `right_end` < 0.01 for every row

**PASS**

### P18c: Predicting $u_x$ keeps the tall crest sharper. `jump_ratio_mean`, `ux` vs control, paired by seed, both cases, threshold: all 6 `ux` closer to 1 than control (`closer` = $|$ux$-1|-|$control$-1|<0$)

| case_id | seed | ux | control | closer | met |
|---|---|---|---|---|---|
| peakon1p2 | 0 | 0.6819 | 0.5757 | -0.1062 | yes |
| peakon1p2 | 1 | 0.6693 | 0.9565 | 0.2872 | no |
| peakon1p2 | 2 | 0.7755 | 0.9514 | 0.1760 | no |
| peakon2 | 0 | 0.4882 | 0.7172 | 0.2290 | no |
| peakon2 | 1 | 0.5352 | 0.7319 | 0.1966 | no |
| peakon2 | 2 | 0.4494 | 0.7434 | 0.2940 | no |

threshold: `closer` < 0 for every row

**FAIL**

### P18d: It reduces the in-run energy loss. `E_drift`, `ux` / control, paired by seed, two peaks, threshold: all 3 $<0.8$

| case_id | seed | ux | control | ratio | met |
|---|---|---|---|---|---|
| peakon2 | 0 | 0.2952 | 0.0683 | 4.3201 | no |
| peakon2 | 1 | 0.2765 | 0.0784 | 3.5281 | no |
| peakon2 | 2 | 0.2026 | 0.0654 | 3.0961 | no |

threshold: `ratio` < 0.8 for every row

**FAIL**

### P18e: It lowers the error. `rel_l2_u` ratio `ux` / control, paired by seed, both cases, threshold: all 6 $<0.8$

| case_id | seed | ux | control | ratio | met |
|---|---|---|---|---|---|
| peakon1p2 | 0 | 0.0882 | 0.1341 | 0.6581 | yes |
| peakon1p2 | 1 | 0.1054 | 0.0265 | 3.9736 | no |
| peakon1p2 | 2 | 0.0793 | 0.0556 | 1.4258 | no |
| peakon2 | 0 | 0.5704 | 0.1492 | 3.8217 | no |
| peakon2 | 1 | 0.5471 | 0.1587 | 3.4465 | no |
| peakon2 | 2 | 0.5164 | 0.1425 | 3.6228 | no |

threshold: `ratio` < 0.8 for every row

**FAIL**

## Tables

### T0: trapezoid rebuild in x of the E11 crest networks and the exact two-peakon field (rule D2 uses the six networks)

| group | label | run_name | rec_rel_l2_nq1200 | rec_max_nq1200 | rec_rel_l2_nq2400 | rec_max_nq2400 | rec_rel_l2_nq4800 | rec_max_nq4800 |
|---|---|---|---|---|---|---|---|---|
| exact | exact | reference | 5.114e-02 | 6.691e-02 | 2.465e-02 | 3.290e-02 | 1.261e-02 | 1.589e-02 |
| E11-crest-p2 | s0 | E11-crest-p2 s0 | 3.937e-04 | 5.744e-03 | 2.637e-04 | 1.507e-03 | 2.534e-04 | 5.065e-04 |
| E11-crest-p2 | s1 | E11-crest-p2 s1 | 3.330e-04 | 5.604e-03 | 1.695e-04 | 1.610e-03 | 1.536e-04 | 6.284e-04 |
| E11-crest-p2 | s2 | E11-crest-p2 s2 | 3.305e-04 | 6.802e-03 | 1.007e-04 | 1.825e-03 | 6.377e-05 | 5.708e-04 |
| E11-crest-p1h | s0 | E11-crest-p1h s0 | 5.475e-04 | 5.342e-03 | 4.369e-04 | 1.729e-03 | 4.289e-04 | 8.638e-04 |
| E11-crest-p1h | s1 | E11-crest-p1h s1 | 4.215e-04 | 5.388e-03 | 2.044e-04 | 1.487e-03 | 1.823e-04 | 5.514e-04 |
| E11-crest-p1h | s2 | E11-crest-p1h s2 | 5.577e-04 | 7.333e-03 | 2.409e-04 | 1.932e-03 | 2.174e-04 | 7.117e-04 |

### two peaks (each on its own case, 401 times): accuracy, losses, starting heights, IC at the crests, lag at T, right end, crest sharpness; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | total | h0_front | h0_rear | u0hat_c1 | u0err_c1 | u0hat_c2 | u0err_c2 | q1_T | q2_T | lag_front | lag_rear | n_missing | n_times | peak_pos_T | right_end | jump_ratio_mean | jump_ratio_n | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E12-ux-p2 | E12-ux-p2 s0 | 0.5704 | 1.1808 | 1.084e+02 | 1.070e-04 | 2.413e-06 | 2.596e-04 | 3.690e-04 | 1.084e+02 | 1.93344 | 0.47124 | 1.93310 | 3.785e-02 | 0.47107 | 1.222e-01 | 14.6001 | n/a | n/a | -4.4538 | 295 | 301 | 14.6001 | 4.709e-03 | 0.4882 | 31 | 1523 |
| E12-ux-p2 | E12-ux-p2 s1 | 0.5471 | 1.1841 | 3.383e+02 | 3.789e-05 | 4.616e-07 | 1.794e-04 | 2.178e-04 | 3.383e+02 | 1.94619 | 0.49054 | 1.94556 | 3.165e-02 | 0.49013 | 8.665e-02 | 14.8164 | n/a | n/a | -4.6701 | 295 | 301 | 14.8156 | 2.194e-03 | 0.5352 | 23 | 1781 |
| E12-ux-p2 | E12-ux-p2 s2 | 0.5164 | 1.1751 | 1.660e+02 | 5.736e-05 | 1.081e-06 | 2.054e-04 | 2.639e-04 | 1.660e+02 | 1.92923 | 0.49028 | 1.92907 | 3.986e-02 | 0.49016 | 8.660e-02 | 8.5492 | 15.0899 | 1.5645 | 1.5971 | 282 | 301 | 15.0899 | 3.179e-03 | 0.4494 | 94 | 1531 |
| E12-u-p2 | E12-u-p2 s0 | 0.1492 | 0.7309 | 1.068e+01 | 1.199e-06 | 6.502e-09 | 3.551e-06 | 4.756e-06 | 1.068e+01 | 1.99351 | 0.52565 | 1.99351 | 7.788e-03 | 0.52559 | 2.057e-02 | 9.8407 | 16.3104 | 0.3440 | 0.3056 | 33 | 301 | 16.3096 | 1.136e-04 | 0.7172 | 343 | 1834 |
| E12-u-p2 | E12-u-p2 s1 | 0.1587 | 0.7532 | 2.870e+00 | 1.390e-06 | 8.368e-09 | 3.488e-06 | 4.887e-06 | 2.870e+00 | 1.99209 | 0.52464 | 1.99206 | 8.508e-03 | 0.52461 | 2.241e-02 | 9.8562 | 16.2851 | 0.3693 | 0.2901 | 20 | 301 | 16.2851 | 3.496e-04 | 0.7319 | 356 | 1389 |
| E12-u-p2 | E12-u-p2 s2 | 0.1425 | 0.7203 | 1.205e+01 | 9.635e-07 | 7.038e-09 | 2.684e-06 | 3.655e-06 | 1.205e+01 | 1.99696 | 0.52582 | 1.99691 | 6.096e-03 | 0.52580 | 2.019e-02 | 9.8913 | 16.3283 | 0.3261 | 0.2550 | 25 | 301 | 16.3275 | 1.680e-04 | 0.7434 | 351 | 1379 |

### two peaks: time-resolved measures (error at chosen times, nonlocal residual at 401 times vs training times, energy)

| group | run_name | err_t1 | err_t2 | err_t4 | err_t6 | err_t8 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all | E_rate_pre | E_rate_coll | E_rate_post |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E12-ux-p2 | E12-ux-p2 s0 | 0.0978 | 0.1982 | 0.4615 | 0.7973 | 1.0111 | 2.596e-04 | 2.596e-04 | 1.0000 | 0.9504 | 0.2952 | 0.0276 | 0.2204 | 0.5940 | 0.2908 | 0.0072 |
| E12-ux-p2 | E12-ux-p2 s1 | 0.0887 | 0.1842 | 0.4354 | 0.7683 | 0.9713 | 1.794e-04 | 1.794e-04 | 1.0000 | 0.9555 | 0.2765 | 0.0290 | 0.1852 | 0.5715 | 0.2466 | -0.0310 |
| E12-ux-p2 | E12-ux-p2 s2 | 0.0840 | 0.1764 | 0.4100 | 0.7231 | 0.9207 | 2.054e-04 | 2.054e-04 | 1.0000 | 0.9472 | 0.2026 | 0.0735 | 0.1413 | 0.4957 | 0.1838 | -0.0518 |
| E12-u-p2 | E12-u-p2 s0 | 0.0102 | 0.0311 | 0.0938 | 0.2059 | 0.3105 | 3.551e-06 | 3.551e-06 | 1.0000 | 0.9908 | 0.0683 | 0.0044 | 0.0749 | 0.1577 | 0.0703 | 0.0352 |
| E12-u-p2 | E12-u-p2 s1 | 0.0166 | 0.0407 | 0.1030 | 0.2164 | 0.3308 | 3.488e-06 | 3.488e-06 | 1.0000 | 0.9899 | 0.0784 | 0.0023 | 0.0771 | 0.1207 | 0.0660 | 0.0594 |
| E12-u-p2 | E12-u-p2 s2 | 0.0115 | 0.0318 | 0.0897 | 0.1956 | 0.2974 | 2.684e-06 | 2.684e-06 | 1.0000 | 0.9930 | 0.0654 | 0.0028 | 0.0661 | 0.1253 | 0.0615 | 0.0383 |

### one peak, p = 2, T = 5 (401 times): accuracy, losses, starting height, IC at the crest, lag at T, right end, crest sharpness; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | total | h_0 | u0hat_c1 | u0err_c1 | q_T | lag | peak_pos_T | right_end | jump_ratio_mean | jump_ratio_n | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E12-ux-p1h | E12-ux-p1h s0 | 0.0882 | 0.5064 | 1.386e+03 | 9.271e-06 | 1.144e-07 | 2.353e-05 | 3.292e-05 | 1.386e+03 | 1.95072 | 1.95072 | 2.464e-02 | 9.8425 | 0.1575 | 9.8425 | 1.892e-03 | 0.6819 | 361 | 1161 |
| E12-ux-p1h | E12-ux-p1h s1 | 0.1054 | 0.5603 | 9.572e+02 | 1.520e-05 | 6.325e-08 | 2.473e-05 | 4.000e-05 | 9.572e+02 | 1.94236 | 1.94232 | 2.884e-02 | 9.8048 | 0.1952 | 9.8048 | 9.237e-04 | 0.6693 | 361 | 1002 |
| E12-ux-p1h | E12-ux-p1h s2 | 0.0793 | 0.4789 | 2.136e+03 | 6.478e-06 | 2.990e-08 | 1.965e-05 | 2.616e-05 | 2.136e+03 | 1.95610 | 1.95567 | 2.217e-02 | 9.8607 | 0.1393 | 9.8607 | 4.253e-04 | 0.7755 | 361 | 1311 |
| E12-u-p1h | E12-u-p1h s0 | 0.1341 | 0.6386 | 7.023e+00 | 1.193e-05 | 1.519e-08 | 8.726e-06 | 2.067e-05 | 7.023e+00 | 1.94848 | 1.94823 | 2.588e-02 | 9.7307 | 0.2693 | 9.7307 | 2.439e-04 | 0.5757 | 361 | 1335 |
| E12-u-p1h | E12-u-p1h s1 | 0.0265 | 0.2937 | 3.850e+01 | 5.072e-07 | 5.894e-09 | 6.054e-07 | 1.119e-06 | 3.850e+01 | 1.98719 | 1.98719 | 6.404e-03 | 9.9530 | 0.0470 | 9.9530 | 1.951e-04 | 0.9565 | 361 | 992 |
| E12-u-p1h | E12-u-p1h s2 | 0.0556 | 0.4228 | 1.867e+01 | 1.597e-06 | 3.579e-08 | 1.820e-06 | 3.453e-06 | 1.867e+01 | 1.97745 | 1.97740 | 1.130e-02 | 9.8958 | 0.1042 | 9.8958 | 7.453e-04 | 0.9514 | 361 | 762 |

### one peak: time-resolved measures

| group | run_name | err_t1 | err_t2 | err_t3 | err_t4 | err_t5 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E12-ux-p1h | E12-ux-p1h s0 | 0.0307 | 0.0599 | 0.0902 | 0.1223 | 0.1557 | 2.353e-05 | 2.353e-05 | 1.0000 | 0.9685 | 0.0124 | 0.0274 | 0.0216 |
| E12-ux-p1h | E12-ux-p1h s1 | 0.0340 | 0.0687 | 0.1066 | 0.1472 | 0.1892 | 2.473e-05 | 2.473e-05 | 1.0000 | 0.9638 | 0.0139 | 0.0031 | 0.0234 |
| E12-ux-p1h | E12-ux-p1h s2 | 0.0273 | 0.0538 | 0.0816 | 0.1102 | 0.1389 | 1.965e-05 | 1.965e-05 | 1.0000 | 0.9717 | 0.0110 | 0.0164 | 0.0164 |
| E12-u-p1h | E12-u-p1h s0 | 0.0354 | 0.0774 | 0.1287 | 0.1891 | 0.2570 | 8.726e-06 | 8.726e-06 | 1.0000 | 0.9701 | 0.0641 | 0.0046 | 0.1037 |
| E12-u-p1h | E12-u-p1h s1 | 0.0078 | 0.0162 | 0.0263 | 0.0376 | 0.0490 | 6.054e-07 | 6.054e-07 | 1.0000 | 0.9930 | 0.0059 | 0.0019 | 0.0102 |
| E12-u-p1h | E12-u-p1h s2 | 0.0149 | 0.0313 | 0.0520 | 0.0783 | 0.1099 | 1.820e-06 | 1.820e-06 | 1.0000 | 0.9871 | 0.0272 | 0.0019 | 0.0467 |

### crest sharpness for reference: exact field, E10-u and E11-crest runs (tallest crest, mean over t in [0.5, T])

| case_id | group | run_name | jump_ratio_mean | jump_ratio_n |
|---|---|---|---|---|
| peakon2 | exact | reference | 0.9472 | 376 |
| peakon2 | E10-u-p2 | E10-u-p2 s0 | 0.6644 | 326 |
| peakon2 | E10-u-p2 | E10-u-p2 s1 | 0.7191 | 376 |
| peakon2 | E10-u-p2 | E10-u-p2 s2 | 0.6847 | 376 |
| peakon2 | E11-crest-p2 | E11-crest-p2 s0 | 0.7109 | 340 |
| peakon2 | E11-crest-p2 | E11-crest-p2 s1 | 0.7334 | 354 |
| peakon2 | E11-crest-p2 | E11-crest-p2 s2 | 0.7405 | 360 |
| peakon1p2 | exact | reference | 0.9512 | 361 |
| peakon1p2 | E10-u-p1h | E10-u-p1h s0 | 0.9516 | 361 |
| peakon1p2 | E10-u-p1h | E10-u-p1h s1 | 0.9650 | 361 |
| peakon1p2 | E10-u-p1h | E10-u-p1h s2 | 0.9473 | 361 |
| peakon1p2 | E11-crest-p1h | E11-crest-p1h s0 | 0.9504 | 361 |
| peakon1p2 | E11-crest-p1h | E11-crest-p1h s1 | 0.9625 | 361 |
| peakon1p2 | E11-crest-p1h | E11-crest-p1h s2 | 0.9350 | 361 |

### wall_s per arm (mean, min, max over seeds)

| group | n | wall_mean | wall_min | wall_max |
|---|---|---|---|---|
| E12-u-p1h | 3 | 1030 | 762 | 1335 |
| E12-u-p2 | 3 | 1534 | 1379 | 1834 |
| E12-ux-p1h | 3 | 1158 | 1002 | 1311 |
| E12-ux-p2 | 3 | 1611 | 1523 | 1781 |

### rel L2 at the start (init_eval) and end (end_eval) of training

| group | run_name | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|
| E12-ux-p2 | E12-ux-p2 s0 | 1.7449 | 0.5704 |
| E12-ux-p2 | E12-ux-p2 s1 | 3.2016 | 0.5471 |
| E12-ux-p2 | E12-ux-p2 s2 | 4.2138 | 0.5164 |
| E12-u-p2 | E12-u-p2 s0 | 1.0237 | 0.1492 |
| E12-u-p2 | E12-u-p2 s1 | 0.9412 | 0.1587 |
| E12-u-p2 | E12-u-p2 s2 | 1.1260 | 0.1425 |
| E12-ux-p1h | E12-ux-p1h s0 | 1.3515 | 0.0882 |
| E12-ux-p1h | E12-ux-p1h s1 | 2.3269 | 0.1054 |
| E12-ux-p1h | E12-ux-p1h s2 | 3.2315 | 0.0793 |
| E12-u-p1h | E12-u-p1h s0 | 1.0219 | 0.1341 |
| E12-u-p1h | E12-u-p1h s1 | 0.9410 | 0.0265 |
| E12-u-p1h | E12-u-p1h s2 | 1.1198 | 0.0556 |

## Plots

![p2_error_vs_time](p2_error_vs_time.png)

![p2_energy](p2_energy.png)

![p2_residual_vs_time](p2_residual_vs_time.png)

![p2_heights](p2_heights.png)

![p2_ux_jump](p2_ux_jump.png)

![p2_jump_ratio](p2_jump_ratio.png)

![p1_error_vs_time](p1_error_vs_time.png)

![p1_energy](p1_energy.png)

![p1_residual_vs_time](p1_residual_vs_time.png)

![p1_heights](p1_heights.png)

![p1_ux_jump](p1_ux_jump.png)

![p1_jump_ratio](p1_jump_ratio.png)

![train_curves](train_curves.png)

![train_rel_l2_vs_step](train_rel_l2_vs_step.png)

## Run folders used

- `reference`: `nan`
- `E11-crest-p2 s0`: `runs/failure_study/2026-11-09_05-53-42_mlp_peakon2_s0`
- `E11-crest-p2 s1`: `runs/failure_study/2026-11-09_11-10-41_mlp_peakon2_s1`
- `E11-crest-p2 s2`: `runs/failure_study/2026-11-09_16-26-47_mlp_peakon2_s2`
- `E11-crest-p1h s0`: `runs/failure_study/2026-11-09_08-28-18_mlp_peakon1p2_s0`
- `E11-crest-p1h s1`: `runs/failure_study/2026-11-09_13-45-51_mlp_peakon1p2_s1`
- `E11-crest-p1h s2`: `runs/failure_study/2026-11-09_19-02-43_mlp_peakon1p2_s2`
- `E12-ux-p2 s0`: `runs/failure_study/2026-11-10_10-03-12_mlp_peakon2_s0`
- `E12-ux-p2 s1`: `runs/failure_study/2026-11-10_11-42-06_mlp_peakon2_s1`
- `E12-ux-p2 s2`: `runs/failure_study/2026-11-10_13-09-11_mlp_peakon2_s2`
- `E12-u-p2 s0`: `runs/failure_study/2026-11-10_10-48-19_mlp_peakon2_s0`
- `E12-u-p2 s1`: `runs/failure_study/2026-11-10_12-29-04_mlp_peakon2_s1`
- `E12-u-p2 s2`: `runs/failure_study/2026-11-10_13-56-57_mlp_peakon2_s2`
- `E12-ux-p1h s0`: `runs/failure_study/2026-11-10_10-28-46_mlp_peakon1p2_s0`
- `E12-ux-p1h s1`: `runs/failure_study/2026-11-10_12-12-09_mlp_peakon1p2_s1`
- `E12-ux-p1h s2`: `runs/failure_study/2026-11-10_13-34-53_mlp_peakon1p2_s2`
- `E12-u-p1h s0`: `runs/failure_study/2026-11-10_11-19-19_mlp_peakon1p2_s0`
- `E12-u-p1h s1`: `runs/failure_study/2026-11-10_12-52-27_mlp_peakon1p2_s1`
- `E12-u-p1h s2`: `runs/failure_study/2026-11-10_14-20-08_mlp_peakon1p2_s2`
- `E10-u-p2 s0`: `runs/failure_study/2026-11-08_05-49-35_mlp_peakon2_s0`
- `E10-u-p2 s1`: `runs/failure_study/2026-11-08_14-13-49_mlp_peakon2_s1`
- `E10-u-p2 s2`: `runs/failure_study/2026-11-08_22-39-35_mlp_peakon2_s2`
- `E10-u-p1h s0`: `runs/failure_study/2026-11-08_09-47-14_mlp_peakon1p2_s0`
- `E10-u-p1h s1`: `runs/failure_study/2026-11-08_18-12-14_mlp_peakon1p2_s1`
- `E10-u-p1h s2`: `runs/failure_study/2026-11-09_02-38-11_mlp_peakon1p2_s2`
