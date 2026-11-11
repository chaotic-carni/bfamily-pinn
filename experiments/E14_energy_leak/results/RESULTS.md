# E14 results

| id | result |
|---|---|
| P21a | PASS |
| P21b | PASS |
| P21c | PASS |
| P21d | FAIL |
| P21e | FAIL |
| P21f | PASS |

## Predictions

### P21a: The energy-rate penalty (0.1) reduces the leak. `E_drift`, `erate01` vs control, paired by seed, threshold: all 3 $<0.5\times$ control (`ratio` = erate01 / control $<0.5$)

| seed | erate01 | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.0056 | 0.0683 | 0.0819 | yes |
| 1 | 0.0057 | 0.0784 | 0.0726 | yes |
| 2 | 0.0053 | 0.0654 | 0.0816 | yes |

threshold: `ratio` < 0.5 for every row

**PASS**

### P21b: ...and lowers the error. `rel_l2_u`, `erate01` / control, paired by seed, threshold: all 3 $<0.8$

| seed | erate01 | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.0504 | 0.1492 | 0.3376 | yes |
| 1 | 0.0528 | 0.1587 | 0.3326 | yes |
| 2 | 0.0440 | 0.1425 | 0.3088 | yes |

threshold: `ratio` < 0.8 for every row

**PASS**

### P21c: A stronger penalty (1) holds energy even better. `E_drift`, `erate1` vs control, paired by seed, threshold: all 3 $<0.3\times$ control (`ratio` $<0.3$)

| seed | erate1 | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.0019 | 0.0683 | 0.0282 | yes |
| 1 | 0.0019 | 0.0784 | 0.0240 | yes |
| 2 | 0.0019 | 0.0654 | 0.0297 | yes |

threshold: `ratio` < 0.3 for every row

**PASS**

### P21d: Kink units make the tips sharper. `eps_mean`, `kink` vs control, paired by seed, threshold: all 3 $<0.7\times$ control (`ratio` $<0.7$)

| seed | kink | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.0466 | 0.0397 | 1.1730 | no |
| 1 | 0.0475 | 0.0385 | 1.2339 | no |
| 2 | 0.0307 | 0.0355 | 0.8637 | no |

threshold: `ratio` < 0.7 for every row

**FAIL**

### P21e: ...and lower the error. `rel_l2_u`, `kink` / control, paired by seed, threshold: all 3 $<0.8$

| seed | kink | control | ratio | met |
|---|---|---|---|---|
| 0 | 0.1977 | 0.1492 | 1.3249 | no |
| 1 | 0.2221 | 0.1587 | 1.3991 | no |
| 2 | 0.1600 | 0.1425 | 1.1226 | no |

threshold: `ratio` < 0.8 for every row

**FAIL**

### P21f: The identity still holds on the new networks. `budget_err`, all `erate` runs, threshold: all $<0.1$

| group | run_name | budget_err | dEdt_corr | met |
|---|---|---|---|---|
| E14-erate01 | E14-erate01 s0 | 7.956e-03 | 0.9995 | yes |
| E14-erate01 | E14-erate01 s1 | 9.471e-03 | 0.9994 | yes |
| E14-erate01 | E14-erate01 s2 | 8.833e-03 | 0.9994 | yes |
| E14-erate1 | E14-erate1 s0 | 4.871e-02 | 0.9987 | yes |
| E14-erate1 | E14-erate1 s1 | 3.781e-02 | 0.9982 | yes |
| E14-erate1 | E14-erate1 s2 | 3.692e-02 | 0.9993 | yes |

threshold: `budget_err` < 0.1 for every row

**PASS**

## Tables

### accuracy, losses, starting heights, IC at the crests, lag at T, tip width, crest sharpness, kink beta (each run on its own case, 401 times); nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_nonlocal | ch_ic | ch_bc | nl_total | ch_erate | h0_front | h0_rear | u0err_c1 | u0err_c2 | q1_T | q2_T | lag_front | lag_rear | n_missing | n_times | right_end | eps_mean | eps_n | jump_ratio_mean | kink_beta_min | kink_beta_median | wall_s | gpu_mem_reserved_peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E14-erate01 | E14-erate01 s0 | 0.0504 | 0.3101 | 4.062e-06 | 1.458e-06 | 1.204e-08 | 5.532e-06 | 1.740e-06 | 1.99218 | 0.52428 | 8.457e-03 | 2.313e-02 | 9.9020 | 16.5961 | 0.0583 | 0.2444 | 21 | 301 | 3.922e-04 | 0.0399 | 380 | 0.7596 | n/a | n/a | 3128 | 1026 |
| E14-erate01 | E14-erate01 s1 | 0.0528 | 0.3111 | 4.355e-06 | 1.514e-06 | 1.191e-08 | 5.881e-06 | 9.327e-07 | 1.99086 | 0.52458 | 9.126e-03 | 2.247e-02 | 9.9232 | 16.5945 | 0.0599 | 0.2231 | 0 | 301 | 1.471e-04 | 0.0448 | 401 | 0.7153 | n/a | n/a | 1852 | 1026 |
| E14-erate01 | E14-erate01 s2 | 0.0440 | 0.3012 | 2.895e-06 | 1.074e-06 | 1.151e-08 | 3.981e-06 | 1.623e-06 | 1.99556 | 0.52471 | 6.813e-03 | 2.226e-02 | 9.9567 | 16.6051 | 0.0493 | 0.1897 | 6 | 301 | 3.049e-04 | 0.0329 | 395 | 0.8137 | n/a | n/a | 2331 | 1026 |
| E14-erate1 | E14-erate1 s0 | 0.0473 | 0.2747 | 3.953e-06 | 1.354e-06 | 1.681e-08 | 5.324e-06 | 1.377e-07 | 1.99125 | 0.52536 | 8.916e-03 | 2.105e-02 | 9.9052 | 16.6100 | 0.0444 | 0.2411 | 0 | 301 | 2.450e-04 | 0.0408 | 401 | 0.7551 | n/a | n/a | 2565 | 1026 |
| E14-erate1 | E14-erate1 s1 | 0.0481 | 0.2738 | 4.705e-06 | 1.485e-06 | 1.403e-08 | 6.204e-06 | 5.972e-08 | 1.99029 | 0.52486 | 9.405e-03 | 2.201e-02 | 9.9036 | 16.6075 | 0.0469 | 0.2427 | 33 | 301 | 6.721e-04 | 0.0410 | 368 | 0.7525 | n/a | n/a | 5847 | 2012 |
| E14-erate1 | E14-erate1 s2 | 0.0460 | 0.2775 | 3.820e-06 | 1.397e-06 | 6.473e-09 | 5.223e-06 | 1.280e-07 | 1.99246 | 0.52401 | 8.323e-03 | 2.364e-02 | 9.9232 | 16.6100 | 0.0444 | 0.2231 | 0 | 301 | 3.554e-04 | 0.0374 | 401 | 0.7820 | n/a | n/a | 1832 | 1026 |
| E14-kink | E14-kink s0 | 0.1977 | 0.8308 | 7.692e-06 | 1.540e-06 | 1.152e-08 | 9.244e-06 | 2.267e-04 | 1.99373 | 0.52260 | 7.698e-03 | 2.684e-02 | 9.7542 | 16.1700 | 0.4844 | 0.3921 | 93 | 301 | 1.323e-04 | 0.0466 | 337 | 0.6556 | 2.126e-01 | 2.769e-01 | 1577 | 624 |
| E14-kink | E14-kink s1 | 0.2221 | 0.8712 | 9.007e-06 | 1.667e-06 | 3.166e-08 | 1.071e-05 | 3.177e-04 | 1.99339 | 0.52154 | 7.940e-03 | 2.825e-02 | 9.7109 | 16.1047 | 0.5497 | 0.4354 | 128 | 301 | 5.711e-04 | 0.0475 | 309 | 0.6464 | 2.161e-01 | 2.608e-01 | 2815 | 626 |
| E14-kink | E14-kink s2 | 0.1600 | 0.7487 | 4.659e-06 | 1.780e-06 | 1.658e-08 | 6.456e-06 | 1.321e-04 | 1.99453 | 0.52024 | 7.298e-03 | 3.066e-02 | 9.7934 | 16.2883 | 0.3661 | 0.3529 | 73 | 301 | 2.743e-04 | 0.0307 | 328 | 0.7680 | 2.185e-01 | 2.775e-01 | 1562 | 624 |
| E12-u-p2 | E12-u-p2 s0 | 0.1492 | 0.7309 | 3.551e-06 | 1.199e-06 | 6.502e-09 | 4.756e-06 | 1.121e-04 | 1.99351 | 0.52565 | 7.788e-03 | 2.057e-02 | 9.8407 | 16.3104 | 0.3440 | 0.3056 | 33 | 301 | 1.136e-04 | 0.0397 | 368 | 0.7172 | n/a | n/a | 1834 | 604 |
| E12-u-p2 | E12-u-p2 s1 | 0.1587 | 0.7532 | 3.488e-06 | 1.390e-06 | 8.368e-09 | 4.887e-06 | 1.456e-04 | 1.99209 | 0.52464 | 8.508e-03 | 2.241e-02 | 9.8562 | 16.2851 | 0.3693 | 0.2901 | 20 | 301 | 3.496e-04 | 0.0385 | 381 | 0.7319 | n/a | n/a | 1389 | 604 |
| E12-u-p2 | E12-u-p2 s2 | 0.1425 | 0.7203 | 2.684e-06 | 9.635e-07 | 7.038e-09 | 3.655e-06 | 9.163e-05 | 1.99696 | 0.52582 | 6.096e-03 | 2.019e-02 | 9.8913 | 16.3283 | 0.3261 | 0.2550 | 25 | 301 | 1.680e-04 | 0.0355 | 376 | 0.7434 | n/a | n/a | 1379 | 604 |

### time-resolved measures (error at chosen times, nonlocal residual at 401 times vs training times, energy)

| group | run_name | err_t1 | err_t2 | err_t4 | err_t6 | err_t8 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all | E_rate_pre | E_rate_coll | E_rate_post |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E14-erate01 | E14-erate01 s0 | 0.0088 | 0.0187 | 0.0448 | 0.0689 | 0.0862 | 4.062e-06 | 4.062e-06 | 1.0000 | 0.9901 | 0.0056 | 0.0094 | 0.0051 | 0.0097 | 0.0109 | 0.0006 |
| E14-erate01 | E14-erate01 s1 | 0.0093 | 0.0197 | 0.0455 | 0.0728 | 0.0908 | 4.355e-06 | 4.355e-06 | 1.0000 | 0.9894 | 0.0057 | 0.0114 | 0.0056 | 0.0116 | 0.0076 | 0.0019 |
| E14-erate01 | E14-erate01 s2 | 0.0079 | 0.0161 | 0.0368 | 0.0611 | 0.0773 | 2.895e-06 | 2.895e-06 | 1.0000 | 0.9918 | 0.0053 | 0.0043 | 0.0046 | 0.0106 | 0.0075 | 0.0005 |
| E14-erate1 | E14-erate1 s0 | 0.0088 | 0.0189 | 0.0436 | 0.0646 | 0.0775 | 3.953e-06 | 3.953e-06 | 1.0000 | 0.9894 | 0.0019 | 0.0083 | 0.0015 | 0.0064 | 0.0011 | -0.0008 |
| E14-erate1 | E14-erate1 s1 | 0.0094 | 0.0193 | 0.0441 | 0.0652 | 0.0799 | 4.705e-06 | 4.705e-06 | 1.0000 | 0.9888 | 0.0019 | 0.0090 | 0.0015 | 0.0058 | 0.0009 | -0.0004 |
| E14-erate1 | E14-erate1 s2 | 0.0086 | 0.0191 | 0.0421 | 0.0633 | 0.0748 | 3.820e-06 | 3.820e-06 | 1.0000 | 0.9899 | 0.0019 | 0.0084 | 0.0010 | 0.0060 | 0.0010 | -0.0016 |
| E14-kink | E14-kink s0 | 0.0192 | 0.0482 | 0.1297 | 0.2699 | 0.4091 | 7.692e-06 | 7.692e-06 | 1.0000 | 0.9901 | 0.0977 | 0.0100 | 0.0952 | 0.1750 | 0.0693 | 0.0650 |
| E14-kink | E14-kink s1 | 0.0190 | 0.0510 | 0.1457 | 0.3056 | 0.4585 | 9.007e-06 | 9.007e-06 | 1.0000 | 0.9900 | 0.1226 | 0.0062 | 0.1246 | 0.2137 | 0.1333 | 0.0767 |
| E14-kink | E14-kink s2 | 0.0157 | 0.0369 | 0.1047 | 0.2204 | 0.3288 | 4.659e-06 | 4.659e-06 | 1.0000 | 0.9900 | 0.0705 | 0.0072 | 0.0693 | 0.1426 | 0.0788 | 0.0292 |
| E12-u-p2 | E12-u-p2 s0 | 0.0102 | 0.0311 | 0.0938 | 0.2059 | 0.3105 | 3.551e-06 | 3.551e-06 | 1.0000 | 0.9908 | 0.0683 | 0.0044 | 0.0749 | 0.1577 | 0.0703 | 0.0352 |
| E12-u-p2 | E12-u-p2 s1 | 0.0166 | 0.0407 | 0.1030 | 0.2164 | 0.3308 | 3.488e-06 | 3.488e-06 | 1.0000 | 0.9899 | 0.0784 | 0.0023 | 0.0771 | 0.1207 | 0.0660 | 0.0594 |
| E12-u-p2 | E12-u-p2 s2 | 0.0115 | 0.0318 | 0.0897 | 0.1956 | 0.2974 | 2.684e-06 | 2.684e-06 | 1.0000 | 0.9930 | 0.0654 | 0.0028 | 0.0661 | 0.1253 | 0.0615 | 0.0383 |

### energy budget (161 times, nx 4801): identity check, leak and loss shares of the crest strips

| group | run_name | budget_err | dEdt_corr | dE_rel | dM_rel | leak_share_d0.1 | leak_share_d0.2 | leak_share_d0.5 | loss_share_d0.1 | loss_share_d0.2 | loss_share_d0.5 | strip_frac_d0.1 | strip_frac_d0.2 | strip_frac_d0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E14-erate01 | E14-erate01 s0 | 7.956e-03 | 0.9995 | 0.0053 | 0.0094 | 0.7995 | 0.0348 | 1.1881 | 0.4539 | 0.6120 | 0.7605 | 0.0120 | 0.0239 | 0.0593 |
| E14-erate01 | E14-erate01 s1 | 9.471e-03 | 0.9994 | 0.0055 | 0.0112 | 0.7311 | 1.3301 | 1.0052 | 0.4596 | 0.6382 | 0.8146 | 0.0123 | 0.0245 | 0.0608 |
| E14-erate01 | E14-erate01 s2 | 8.833e-03 | 0.9994 | 0.0050 | 0.0023 | 1.7207 | 0.6124 | 1.0981 | 0.4246 | 0.5895 | 0.7771 | 0.0122 | 0.0243 | 0.0606 |
| E14-erate1 | E14-erate1 s0 | 4.871e-02 | 0.9987 | 0.0015 | 0.0082 | -38.4267 | 1.1019 | -1.9346 | 0.4677 | 0.6314 | 0.8029 | 0.0123 | 0.0245 | 0.0608 |
| E14-erate1 | E14-erate1 s1 | 3.781e-02 | 0.9982 | 0.0016 | 0.0090 | 1.5993 | 1.8878 | 1.2641 | 0.4043 | 0.5778 | 0.7383 | 0.0117 | 0.0235 | 0.0584 |
| E14-erate1 | E14-erate1 s2 | 3.692e-02 | 0.9993 | 0.0011 | 0.0080 | -2.1345 | 1.4590 | 1.1580 | 0.4496 | 0.5984 | 0.7849 | 0.0123 | 0.0245 | 0.0608 |
| E14-kink | E14-kink s0 | 8.655e-04 | 1.0000 | 0.0977 | 0.0096 | 0.5886 | 0.6061 | 0.6752 | 0.3749 | 0.5097 | 0.6698 | 0.0109 | 0.0217 | 0.0536 |
| E14-kink | E14-kink s1 | 1.071e-03 | 1.0000 | 0.1226 | 0.0044 | 0.8585 | 0.9322 | 0.9379 | 0.3619 | 0.4612 | 0.5848 | 0.0103 | 0.0206 | 0.0509 |
| E14-kink | E14-kink s2 | 8.762e-04 | 1.0000 | 0.0705 | 0.0072 | 0.9802 | 0.9498 | 0.9319 | 0.3674 | 0.4969 | 0.6518 | 0.0111 | 0.0223 | 0.0555 |
| E12-u-p2 | E12-u-p2 s0 | 2.818e-04 | 1.0000 | 0.0683 | 0.0044 | 0.9581 | 1.0093 | 0.9878 | 0.4428 | 0.5945 | 0.7333 | 0.0117 | 0.0234 | 0.0583 |
| E12-u-p2 | E12-u-p2 s1 | 4.246e-04 | 1.0000 | 0.0784 | 0.0022 | 0.9172 | 0.9751 | 0.9968 | 0.4753 | 0.6137 | 0.7777 | 0.0119 | 0.0239 | 0.0594 |
| E12-u-p2 | E12-u-p2 s2 | 8.280e-04 | 1.0000 | 0.0654 | 0.0028 | 0.9630 | 1.0203 | 0.9924 | 0.4609 | 0.5968 | 0.7293 | 0.0119 | 0.0237 | 0.0591 |

### energy held while the error worsens? per seed: `E_drift` and `rel_l2_u` of each erate arm and the control; flag = 1 if E_drift < control and rel_l2_u > control

| seed | c_drift | c_rel | e01_drift | e01_rel | flag_erate01 | e1_drift | e1_rel | flag_erate1 |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.0683 | 0.1492 | 0.0056 | 0.0504 | 0 | 0.0019 | 0.0473 | 0 |
| 1 | 0.0784 | 0.1587 | 0.0057 | 0.0528 | 0 | 0.0019 | 0.0481 | 0 |
| 2 | 0.0654 | 0.1425 | 0.0053 | 0.0440 | 0 | 0.0019 | 0.0460 | 0 |

### wall_s per group (mean, min, max over seeds)

| group | n | wall_mean | wall_min | wall_max |
|---|---|---|---|---|
| E12-u-p2 | 3 | 1534 | 1379 | 1834 |
| E14-erate01 | 3 | 2437 | 1852 | 3128 |
| E14-erate1 | 3 | 3415 | 1832 | 5847 |
| E14-kink | 3 | 1985 | 1562 | 2815 |

### rel L2 at the start (init_eval) and end (end_eval) of training

| group | run_name | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|
| E14-erate01 | E14-erate01 s0 | 1.0237 | 0.0504 |
| E14-erate01 | E14-erate01 s1 | 0.9412 | 0.0528 |
| E14-erate01 | E14-erate01 s2 | 1.1260 | 0.0440 |
| E14-erate1 | E14-erate1 s0 | 1.0237 | 0.0473 |
| E14-erate1 | E14-erate1 s1 | 0.9412 | 0.0481 |
| E14-erate1 | E14-erate1 s2 | 1.1260 | 0.0460 |
| E14-kink | E14-kink s0 | 1.0237 | 0.1977 |
| E14-kink | E14-kink s1 | 0.9412 | 0.2221 |
| E14-kink | E14-kink s2 | 1.1260 | 0.1600 |
| E12-u-p2 | E12-u-p2 s0 | 1.0237 | 0.1492 |
| E12-u-p2 | E12-u-p2 s1 | 0.9412 | 0.1587 |
| E12-u-p2 | E12-u-p2 s2 | 1.1260 | 0.1425 |

## Plots

![heights](heights.png)

![positions](positions.png)

![energy](energy.png)

![dEdt_meas](dEdt_meas.png)

![error_vs_time](error_vs_time.png)

![tip_width](tip_width.png)

![jump_ratio](jump_ratio.png)

![train_curves](train_curves.png)

![train_rel_l2_vs_step](train_rel_l2_vs_step.png)

## Run folders used

- `E14-erate01 s0`: `runs/failure_study/2026-11-11_10-09-25_mlp_peakon2_s0`
- `E14-erate01 s1`: `runs/failure_study/2026-11-11_12-11-38_mlp_peakon2_s1`
- `E14-erate01 s2`: `runs/failure_study/2026-11-11_15-07-47_mlp_peakon2_s2`
- `E14-erate1 s0`: `runs/failure_study/2026-11-11_11-01-59_mlp_peakon2_s0`
- `E14-erate1 s1`: `runs/failure_study/2026-11-11_12-42-42_mlp_peakon2_s1`
- `E14-erate1 s2`: `runs/failure_study/2026-11-11_15-46-54_mlp_peakon2_s2`
- `E14-kink s0`: `runs/failure_study/2026-11-11_11-45-06_mlp_kink_peakon2_s0`
- `E14-kink s1`: `runs/failure_study/2026-11-11_14-20-23_mlp_kink_peakon2_s1`
- `E14-kink s2`: `runs/failure_study/2026-11-11_16-17-39_mlp_kink_peakon2_s2`
- `E12-u-p2 s0`: `runs/failure_study/2026-11-10_10-48-19_mlp_peakon2_s0`
- `E12-u-p2 s1`: `runs/failure_study/2026-11-10_12-29-04_mlp_peakon2_s1`
- `E12-u-p2 s2`: `runs/failure_study/2026-11-10_13-56-57_mlp_peakon2_s2`
