# E15 results

| id | result |
|---|---|
| P22a | FAIL |
| P22b | PASS |
| P22c | PASS |
| P22d | FAIL |

## Predictions

### P22a: The penalty helps one tall peak too. `rel_l2_u`, `E15-erate01-p1h` / `E12b-u-p1h`, paired by seed, threshold: all 3 $<0.8$

| seed | erate01 | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.0231 | 0.0399 | 0.5796 | yes |
| 1 | 0.0261 | 0.0264 | 0.9869 | no |
| 2 | 0.0247 | 0.0252 | 0.9800 | no |

threshold: `ratio` < 0.8 for every row

**FAIL**

### P22b: The penalty helps three peaks. `rel_l2_u`, `E15-erate01-p3` / `E15-u-p3`, paired by seed, threshold: all 3 $<0.6$

| seed | erate01 | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.0557 | 0.1631 | 0.3417 | yes |
| 1 | 0.0607 | 0.1754 | 0.3462 | yes |
| 2 | 0.0529 | 0.1498 | 0.3534 | yes |

threshold: `ratio` < 0.6 for every row

**PASS**

### P22c: It does so by holding energy. `E_drift`, `E15-erate01-p3` vs `E15-u-p3`, paired by seed, threshold: all 3 $<0.5\times$ control (`ratio` $<0.5$)

| seed | erate01 | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.0136 | 0.0947 | 0.1436 | yes |
| 1 | 0.0092 | 0.1009 | 0.0908 | yes |
| 2 | 0.0106 | 0.0818 | 0.1297 | yes |

threshold: `ratio` < 0.5 for every row

**PASS**

### P22d: The identity still holds. `budget_err`, all E15 runs, threshold: all $<0.1$

| group | run_name | budget_err | dEdt_corr | met |
|---|---|---|---|---|
| E15-erate01-p3 | E15-erate01-p3 s0 | 7.249e-03 | 0.9997 | yes |
| E15-erate01-p3 | E15-erate01-p3 s1 | 1.436e-02 | 0.9996 | yes |
| E15-erate01-p3 | E15-erate01-p3 s2 | 9.413e-03 | 0.9996 | yes |
| E15-u-p3 | E15-u-p3 s0 | 1.632e-04 | 1.0000 | yes |
| E15-u-p3 | E15-u-p3 s1 | 1.163e-04 | 1.0000 | yes |
| E15-u-p3 | E15-u-p3 s2 | 4.692e-04 | 1.0000 | yes |
| E15-erate01-p1h | E15-erate01-p1h s0 | 2.902e-02 | 1.0000 | yes |
| E15-erate01-p1h | E15-erate01-p1h s1 | 1.388e-01 | 0.9998 | no |
| E15-erate01-p1h | E15-erate01-p1h s2 | 7.750e-02 | 1.0000 | yes |

threshold: `budget_err` < 0.1 for every row

**FAIL**

## Tables

### three peaks: accuracy, losses, IC at the crests, heights at 0 and T, positions and lags at T (crests left to right), missing crests, crest sharpness and tip width of the tallest crest (401 times); nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_nonlocal | ch_ic | ch_bc | nl_total | ch_erate | u0err_c1 | u0err_c2 | u0err_c3 | h0_1 | h0_2 | h0_3 | h1_T | h2_T | h3_T | q1_T | q2_T | q3_T | lag1 | lag2 | lag3 | n_missing | n_times | right_end | jump_ratio_mean | eps_mean | eps_n | wall_s | gpu_mem_reserved_peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E15-erate01-p3 | E15-erate01-p3 s0 | 0.0557 | 0.3045 | 9.397e-06 | 2.088e-06 | 4.586e-09 | 1.149e-05 | 2.475e-06 | 7.867e-03 | 1.369e-02 | 2.068e-02 | 2.03489 | 1.10914 | 0.54354 | 0.78835 | 0.64117 | 2.07021 | 10.4544 | 12.4111 | 18.4596 | 0.1502 | 0.3479 | 0.0492 | 58 | 401 | 3.163e-04 | 0.6837 | 0.0506 | 343 | 1841 | 1026 |
| E15-erate01-p3 | E15-erate01-p3 s1 | 0.0607 | 0.3376 | 1.029e-05 | 2.667e-06 | 1.209e-08 | 1.297e-05 | 2.490e-06 | 1.120e-02 | 1.212e-02 | 2.390e-02 | 2.02809 | 1.11093 | 0.54167 | 0.77452 | 0.65086 | 2.07815 | 10.4450 | 12.3956 | 18.4501 | 0.1596 | 0.3634 | 0.0587 | 51 | 401 | 3.908e-04 | 0.6804 | 0.0556 | 350 | 1830 | 1026 |
| E15-erate01-p3 | E15-erate01-p3 s2 | 0.0529 | 0.3345 | 6.894e-06 | 2.246e-06 | 9.305e-09 | 9.150e-06 | 2.094e-06 | 9.144e-03 | 1.396e-02 | 2.101e-02 | 2.03227 | 1.10916 | 0.54331 | 0.79611 | 0.64912 | 2.07558 | 10.4829 | 12.3714 | 18.4441 | 0.1217 | 0.3876 | 0.0647 | 43 | 401 | 4.403e-04 | 0.7778 | 0.0386 | 358 | 1932 | 1028 |
| E15-u-p3 | E15-u-p3 s0 | 0.1631 | 0.7668 | 8.254e-06 | 2.286e-06 | 2.176e-08 | 1.056e-05 | 1.789e-04 | 9.042e-03 | 1.400e-02 | 1.967e-02 | 2.03254 | 1.10883 | 0.54418 | 0.75582 | 0.61254 | 1.97862 | 10.2552 | 12.2955 | 18.0740 | 0.3494 | 0.4635 | 0.4348 | 57 | 401 | 2.051e-04 | 0.6028 | 0.0545 | 344 | 1704 | 604 |
| E15-u-p3 | E15-u-p3 s1 | 0.1754 | 0.7951 | 9.509e-06 | 2.306e-06 | 1.483e-08 | 1.183e-05 | 2.099e-04 | 8.662e-03 | 1.350e-02 | 2.168e-02 | 2.03327 | 1.10941 | 0.54292 | 0.73890 | 0.62125 | 1.97581 | 10.1991 | 12.2886 | 18.0352 | 0.4055 | 0.4704 | 0.4736 | 46 | 401 | 1.277e-04 | 0.5863 | 0.0594 | 355 | 1338 | 604 |
| E15-u-p3 | E15-u-p3 s2 | 0.1498 | 0.7377 | 6.040e-06 | 2.328e-06 | 1.457e-08 | 8.382e-06 | 1.403e-04 | 9.472e-03 | 1.406e-02 | 2.047e-02 | 2.03160 | 1.10888 | 0.54358 | 0.76065 | 0.63463 | 1.99211 | 10.2474 | 12.3878 | 18.1266 | 0.3572 | 0.3712 | 0.3822 | 0 | 401 | 1.423e-04 | 0.6352 | 0.0491 | 401 | 1402 | 604 |

### three peaks: error at t = 1, 2, 4, 6, 8, nonlocal residual at 401 times vs training times, energy and mass

| group | run_name | err_t1 | err_t2 | err_t4 | err_t6 | err_t8 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all | E_rate_pre | E_rate_coll | E_rate_post |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E15-erate01-p3 | E15-erate01-p3 s0 | 0.0115 | 0.0268 | 0.0545 | 0.0744 | 0.0924 | 9.397e-06 | 9.397e-06 | 1.0000 | 0.9897 | 0.0136 | 0.0116 | 0.0173 | 0.0279 | 0.0229 | 0.0094 |
| E15-erate01-p3 | E15-erate01-p3 s1 | 0.0132 | 0.0296 | 0.0603 | 0.0819 | 0.0956 | 1.029e-05 | 1.029e-05 | 1.0000 | 0.9861 | 0.0092 | 0.0110 | 0.0114 | 0.0241 | 0.0192 | 0.0011 |
| E15-erate01-p3 | E15-erate01-p3 s2 | 0.0095 | 0.0202 | 0.0482 | 0.0735 | 0.0914 | 6.894e-06 | 6.894e-06 | 1.0000 | 0.9881 | 0.0106 | 0.0090 | 0.0139 | 0.0249 | 0.0191 | 0.0063 |
| E15-u-p3 | E15-u-p3 s0 | 0.0147 | 0.0337 | 0.1006 | 0.2271 | 0.3494 | 8.254e-06 | 8.254e-06 | 1.0000 | 0.9885 | 0.0947 | 0.0046 | 0.1205 | 0.2040 | 0.1460 | 0.0749 |
| E15-u-p3 | E15-u-p3 s1 | 0.0161 | 0.0380 | 0.1100 | 0.2419 | 0.3762 | 9.509e-06 | 9.509e-06 | 1.0000 | 0.9891 | 0.1009 | 0.0056 | 0.1262 | 0.2560 | 0.1399 | 0.0775 |
| E15-u-p3 | E15-u-p3 s2 | 0.0158 | 0.0375 | 0.0974 | 0.2064 | 0.3187 | 6.040e-06 | 6.040e-06 | 1.0000 | 0.9879 | 0.0818 | 0.0053 | 0.1006 | 0.2217 | 0.0885 | 0.0763 |

### one tall peak: accuracy, losses, IC at the crest, height at 0 and T, position and lag at T, crest sharpness, tip width (401 times); nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_nonlocal | ch_ic | ch_bc | nl_total | ch_erate | u0err_c1 | h0_1 | h1_T | q1_T | lag1 | n_missing | n_times | right_end | jump_ratio_mean | eps_mean | eps_n | wall_s | gpu_mem_reserved_peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E15-erate01-p1h | E15-erate01-p1h s0 | 0.0231 | 0.2602 | 4.917e-07 | 5.475e-07 | 1.600e-08 | 1.055e-06 | 5.994e-07 | 6.493e-03 | 1.98702 | 1.98490 | 9.9595 | 0.0405 | 0 | 401 | 2.962e-04 | 0.9739 | 0.0142 | 401 | 6089 | 2012 |
| E15-erate01-p1h | E15-erate01-p1h s1 | 0.0261 | 0.2799 | 5.231e-07 | 6.738e-07 | 4.988e-08 | 1.247e-06 | 7.890e-07 | 7.503e-03 | 1.98499 | 1.98532 | 9.9563 | 0.0438 | 0 | 401 | 4.673e-04 | 0.9765 | 0.0146 | 401 | 3633 | 2012 |
| E15-erate01-p1h | E15-erate01-p1h s2 | 0.0247 | 0.2682 | 4.609e-07 | 6.567e-07 | 1.942e-08 | 1.137e-06 | 8.705e-07 | 7.356e-03 | 1.98529 | 1.98548 | 9.9582 | 0.0418 | 0 | 401 | 3.011e-04 | 0.9832 | 0.0145 | 401 | 5116 | 2012 |
| E12b-u-p1h | E12b-u-p1h s0 | 0.0399 | 0.3662 | 5.108e-07 | 5.183e-07 | 3.461e-08 | 1.064e-06 | 1.838e-05 | 6.244e-03 | 1.98751 | 1.96557 | 9.9225 | 0.0776 | 0 | 401 | 3.296e-04 | 0.9452 | 0.0143 | 401 | 4660 | 1112 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0264 | 0.2932 | 6.014e-07 | 5.047e-07 | 5.756e-09 | 1.112e-06 | 5.220e-06 | 6.386e-03 | 1.98723 | 1.98073 | 9.9530 | 0.0470 | 0 | 401 | 1.941e-04 | 0.9570 | 0.0133 | 401 | 3281 | 1112 |
| E12b-u-p1h | E12b-u-p1h s2 | 0.0252 | 0.2834 | 4.006e-07 | 3.419e-07 | 1.160e-08 | 7.540e-07 | 2.773e-05 | 4.981e-03 | 1.99004 | 1.97719 | 9.9537 | 0.0464 | 0 | 401 | 2.473e-04 | 0.9418 | 0.0114 | 401 | 4283 | 1112 |

### one tall peak: error at t = 1, 2, 3, 4, 5 (T = 5), nonlocal residual at 401 times vs training times, energy and mass

| group | run_name | err_t1 | err_t2 | err_t3 | err_t4 | err_t5 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E15-erate01-p1h | E15-erate01-p1h s0 | 0.0080 | 0.0156 | 0.0240 | 0.0324 | 0.0399 | 4.917e-07 | 4.917e-07 | 1.0000 | 0.9930 | 0.0013 | 0.0016 | 0.0019 |
| E15-erate01-p1h | E15-erate01-p1h s1 | 0.0092 | 0.0180 | 0.0274 | 0.0365 | 0.0442 | 5.231e-07 | 5.231e-07 | 1.0000 | 0.9914 | 0.0010 | 0.0010 | -0.0015 |
| E15-erate01-p1h | E15-erate01-p1h s2 | 0.0090 | 0.0174 | 0.0261 | 0.0344 | 0.0414 | 4.609e-07 | 4.609e-07 | 1.0000 | 0.9916 | 0.0013 | 0.0012 | -0.0013 |
| E12b-u-p1h | E12b-u-p1h s0 | 0.0089 | 0.0208 | 0.0369 | 0.0568 | 0.0792 | 5.108e-07 | 5.108e-07 | 1.0000 | 0.9933 | 0.0206 | 0.0025 | 0.0333 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0078 | 0.0162 | 0.0262 | 0.0374 | 0.0488 | 6.014e-07 | 6.014e-07 | 1.0000 | 0.9930 | 0.0059 | 0.0018 | 0.0103 |
| E12b-u-p1h | E12b-u-p1h s2 | 0.0067 | 0.0142 | 0.0239 | 0.0358 | 0.0492 | 4.006e-07 | 4.006e-07 | 1.0000 | 0.9948 | 0.0119 | 0.0015 | 0.0195 |

### energy budget (161 times, nx 4801), both cases: identity check, leak and loss shares of the crest strips

| group | run_name | budget_err | dEdt_corr | dE_rel | dM_rel | leak_share_d0.1 | leak_share_d0.2 | leak_share_d0.5 | loss_share_d0.1 | loss_share_d0.2 | loss_share_d0.5 | strip_frac_d0.1 | strip_frac_d0.2 | strip_frac_d0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E15-erate01-p3 | E15-erate01-p3 s0 | 7.249e-03 | 0.9997 | 0.0136 | 0.0116 | 0.8127 | 1.0025 | 0.9949 | 0.3938 | 0.5643 | 0.7139 | 0.0165 | 0.0331 | 0.0822 |
| E15-erate01-p3 | E15-erate01-p3 s1 | 1.436e-02 | 0.9996 | 0.0088 | 0.0104 | 0.6954 | 1.2199 | 1.0708 | 0.4036 | 0.5445 | 0.7199 | 0.0167 | 0.0333 | 0.0827 |
| E15-erate01-p3 | E15-erate01-p3 s2 | 9.413e-03 | 0.9996 | 0.0106 | 0.0090 | 1.1217 | 1.0274 | 0.9830 | 0.3775 | 0.5212 | 0.7035 | 0.0168 | 0.0336 | 0.0837 |
| E15-u-p3 | E15-u-p3 s0 | 1.632e-04 | 1.0000 | 0.0947 | 0.0046 | 0.9170 | 0.9883 | 0.9871 | 0.4480 | 0.6015 | 0.7543 | 0.0166 | 0.0332 | 0.0826 |
| E15-u-p3 | E15-u-p3 s1 | 1.163e-04 | 1.0000 | 0.1009 | 0.0051 | 0.8860 | 0.9880 | 0.9919 | 0.4216 | 0.5678 | 0.7499 | 0.0167 | 0.0335 | 0.0832 |
| E15-u-p3 | E15-u-p3 s2 | 4.692e-04 | 1.0000 | 0.0818 | 0.0052 | 0.9535 | 1.0067 | 1.0017 | 0.4808 | 0.6305 | 0.7985 | 0.0174 | 0.0348 | 0.0868 |
| E15-erate01-p1h | E15-erate01-p1h s0 | 2.902e-02 | 1.0000 | 0.0013 | 0.0015 | 1.0821 | 0.9990 | 0.9973 | 0.5728 | 0.6429 | 0.7096 | 0.0077 | 0.0154 | 0.0385 |
| E15-erate01-p1h | E15-erate01-p1h s1 | 1.388e-01 | 0.9998 | 0.0010 | 0.0009 | 1.2003 | 0.9574 | 1.0086 | 0.5573 | 0.7129 | 0.8339 | 0.0077 | 0.0154 | 0.0385 |
| E15-erate01-p1h | E15-erate01-p1h s2 | 7.750e-02 | 1.0000 | 0.0008 | 0.0011 | 0.9764 | 1.0044 | 1.0006 | 0.5761 | 0.6704 | 0.7289 | 0.0077 | 0.0154 | 0.0385 |
| E12b-u-p1h | E12b-u-p1h s0 | 1.392e-03 | 1.0000 | 0.0206 | 0.0024 | 1.0011 | 1.0009 | 1.0000 | 0.4535 | 0.5031 | 0.5919 | 0.0077 | 0.0154 | 0.0385 |
| E12b-u-p1h | E12b-u-p1h s1 | 2.602e-02 | 0.9998 | 0.0059 | 0.0018 | 1.0277 | 0.9999 | 1.0001 | 0.5617 | 0.7064 | 0.7895 | 0.0077 | 0.0154 | 0.0385 |
| E12b-u-p1h | E12b-u-p1h s2 | 1.406e-02 | 1.0000 | 0.0119 | 0.0014 | 1.0017 | 0.9997 | 1.0001 | 0.3575 | 0.4707 | 0.5447 | 0.0077 | 0.0154 | 0.0385 |

### wall_s per group (mean, min, max over seeds)

| group | n | wall_mean | wall_min | wall_max |
|---|---|---|---|---|
| E12b-u-p1h | 3 | 4075 | 3281 | 4660 |
| E15-erate01-p1h | 3 | 4946 | 3633 | 6089 |
| E15-erate01-p3 | 3 | 1868 | 1830 | 1932 |
| E15-u-p3 | 3 | 1482 | 1338 | 1704 |

### rel L2 at the start (init_eval) and end (end_eval) of training, and wall time per run

| group | run_name | start_rel_l2_u | end_rel_l2_u | wall_s |
|---|---|---|---|---|
| E15-erate01-p3 | E15-erate01-p3 s0 | 1.0187 | 0.0557 | 1841 |
| E15-erate01-p3 | E15-erate01-p3 s1 | 0.9362 | 0.0607 | 1830 |
| E15-erate01-p3 | E15-erate01-p3 s2 | 1.1182 | 0.0529 | 1932 |
| E15-u-p3 | E15-u-p3 s0 | 1.0187 | 0.1631 | 1704 |
| E15-u-p3 | E15-u-p3 s1 | 0.9362 | 0.1754 | 1338 |
| E15-u-p3 | E15-u-p3 s2 | 1.1182 | 0.1498 | 1402 |
| E15-erate01-p1h | E15-erate01-p1h s0 | 1.0219 | 0.0231 | 6089 |
| E15-erate01-p1h | E15-erate01-p1h s1 | 0.9410 | 0.0261 | 3633 |
| E15-erate01-p1h | E15-erate01-p1h s2 | 1.1198 | 0.0247 | 5116 |
| E12b-u-p1h | E12b-u-p1h s0 | 1.0219 | 0.0399 | 4660 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.9410 | 0.0264 | 3281 |
| E12b-u-p1h | E12b-u-p1h s2 | 1.1198 | 0.0252 | 4283 |

## Plots

![p3_heights](p3_heights.png)

![p3_positions](p3_positions.png)

![p3_energy](p3_energy.png)

![p3_error_vs_time](p3_error_vs_time.png)

![p3_tip_width](p3_tip_width.png)

![p3_jump_ratio](p3_jump_ratio.png)

![p1h_heights](p1h_heights.png)

![p1h_positions](p1h_positions.png)

![p1h_energy](p1h_energy.png)

![p1h_error_vs_time](p1h_error_vs_time.png)

![p1h_jump_ratio](p1h_jump_ratio.png)

![train_curves](train_curves.png)

![train_rel_l2_vs_step](train_rel_l2_vs_step.png)

## Run folders used

- `E15-erate01-p3 s0`: `runs/failure_study/2026-11-11_16-54-11_mlp_peakon3_s0`
- `E15-erate01-p3 s1`: `runs/failure_study/2026-11-11_19-35-59_mlp_peakon3_s1`
- `E15-erate01-p3 s2`: `runs/failure_study/2026-11-24_10-47-03_mlp_peakon3_s2`
- `E15-u-p3 s0`: `runs/failure_study/2026-11-11_17-25-12_mlp_peakon3_s0`
- `E15-u-p3 s1`: `runs/failure_study/2026-11-11_20-06-44_mlp_peakon3_s1`
- `E15-u-p3 s2`: `runs/failure_study/2026-11-24_11-19-21_mlp_peakon3_s2`
- `E15-erate01-p1h s0`: `runs/failure_study/2026-11-11_17-54-07_mlp_peakon1p2_s0`
- `E15-erate01-p1h s1`: `runs/failure_study/2026-11-11_20-29-15_mlp_peakon1p2_s1`
- `E15-erate01-p1h s2`: `runs/failure_study/2026-11-11_21-30-00_mlp_peakon1p2_s2`
- `E12b-u-p1h s0`: `runs/failure_study/2026-11-10_16-06-03_mlp_peakon1p2_s0`
- `E12b-u-p1h s1`: `runs/failure_study/2026-11-10_18-14-59_mlp_peakon1p2_s1`
- `E12b-u-p1h s2`: `runs/failure_study/2026-11-10_19-43-16_mlp_peakon1p2_s2`
