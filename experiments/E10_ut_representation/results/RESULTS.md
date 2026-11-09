# E10 results

| id | result |
|---|---|
| P16a | PASS |
| P16b | PASS |
| P16c | FAIL |
| P16d | FAIL |
| P16e | FAIL |
| P16f | FAIL |
| P16g | FAIL |
| P16h | FAIL |

## Predictions

### P16a: The chosen time step rebuilds trained networks accurately. T0 `rec_rel_l2_nq400` (D1: $N=400$), the six networks (`E07-p2-soft`, `E09-T9e-p2h`), threshold: all $<0.005$

| group | run_name | rec_rel_l2_nq200 | rec_rel_l2_nq400 | rec_max_nq400 | met |
|---|---|---|---|---|---|
| E07-p2-soft | E07-p2-soft s0 | 4.762e-03 | 9.989e-04 | 7.550e-03 | yes |
| E07-p2-soft | E07-p2-soft s1 | 6.382e-03 | 1.050e-03 | 8.818e-03 | yes |
| E07-p2-soft | E07-p2-soft s2 | 5.796e-03 | 1.023e-03 | 8.820e-03 | yes |
| E09-T9e-p2h | E09-T9e-p2h s0 | 2.703e-03 | 5.625e-04 | 4.374e-03 | yes |
| E09-T9e-p2h | E09-T9e-p2h s1 | 3.778e-03 | 5.880e-04 | 5.045e-03 | yes |
| E09-T9e-p2h | E09-T9e-p2h s2 | 5.435e-03 | 6.085e-04 | 5.121e-03 | yes |

threshold: `rec_rel_l2_nq400` < 0.005 for every row

**PASS**

### P16b: The $u_t$ arm starts exactly right. `E10-ut-*`: `ch_ic` and starting heights (`h0_err`, `h0_err_rear`: relative error against the true 2.009158 and 0.536631 for two peaks, 2 for one peak), threshold: all 6 `ch_ic` $<10^{-20}$; every starting height within 0.2% of truth

| group | run_name | ch_ic | h0_front | h0_rear | h_0 | h0_err | h0_err_rear |
|---|---|---|---|---|---|---|---|
| E10-ut-p2 | E10-ut-p2 s0 | 2.009e-34 | 2.00851 | 0.53648 | n/a | 3.231e-04 | 2.824e-04 |
| E10-ut-p2 | E10-ut-p2 s1 | 2.009e-34 | 2.00851 | 0.53648 | n/a | 3.231e-04 | 2.824e-04 |
| E10-ut-p2 | E10-ut-p2 s2 | 2.009e-34 | 2.00851 | 0.53648 | n/a | 3.231e-04 | 2.824e-04 |
| E10-ut-p1h | E10-ut-p1h s0 | 1.802e-34 | n/a | n/a | 1.99960 | 2.000e-04 | n/a |
| E10-ut-p1h | E10-ut-p1h s1 | 1.802e-34 | n/a | n/a | 1.99960 | 2.000e-04 | n/a |
| E10-ut-p1h | E10-ut-p1h s2 | 1.802e-34 | n/a | n/a | 1.99960 | 2.000e-04 | n/a |

all of:

- `all_lt`: PASS; `ch_ic` < 1e-20 for every row

- `all_lt`: PASS; `h0_err` < 0.002 for every row

- `all_lt`: PASS; `h0_err_rear` < 0.002 for every row with `case_id == "peakon2"`

**PASS**

### P16c: Predicting $u_t$ beats predicting $u$ on the same dense times. `rel_l2_u` ratio `ut` / `u`, paired by seed, both cases, threshold: all 6 ratios $<0.7$

| case_id | seed | ut | u | ratio | met |
|---|---|---|---|---|---|
| peakon1p2 | 0 | 0.0771 | 0.0640 | 1.2057 | no |
| peakon1p2 | 1 | 0.0671 | 0.0587 | 1.1445 | no |
| peakon1p2 | 2 | 0.0753 | 0.0538 | 1.3994 | no |
| peakon2 | 0 | 0.3947 | 0.2001 | 1.9722 | no |
| peakon2 | 1 | 0.3441 | 0.1755 | 1.9611 | no |
| peakon2 | 2 | 0.4702 | 0.1828 | 2.5719 | no |

threshold: `ratio` < 0.7 for every row

**FAIL**

### P16d: An exact IC beats a strong IC pull. `rel_l2_u` ratio `ut` / `ic10`, paired by seed, both cases (`mean_ratio` = mean of the three paired ratios), threshold: `mean_ratio` per case $<0.8$

| case_id | ratio_s0 | ratio_s1 | ratio_s2 | mean_ratio | met |
|---|---|---|---|---|---|
| peakon1p2 | 1.0158 | 1.1685 | 1.1692 | 1.1178 | no |
| peakon2 | 1.4780 | 1.1239 | 1.6138 | 1.4052 | no |

threshold: `mean_ratio` < 0.8 for every row

**FAIL**

### P16e: IC weight 10 raises the starting height. `ic10` vs `u`: relative error of the tall crest's starting height (`h0_front` against 2.009158, `h_0` against 2), paired by seed (`d` = ic10 error $-$ u error), threshold: all 6 `ic10` closer to truth than `u` ($d<0$)

| case_id | seed | h0_ic10 | h0_u | d | met |
|---|---|---|---|---|---|
| peakon1p2 | 0 | 1.316e-02 | 1.255e-02 | 6.165e-04 | no |
| peakon1p2 | 1 | 1.213e-02 | 1.271e-02 | -5.766e-04 | yes |
| peakon1p2 | 2 | 1.320e-02 | 1.221e-02 | 9.901e-04 | no |
| peakon2 | 0 | 1.689e-02 | 1.736e-02 | -4.647e-04 | yes |
| peakon2 | 1 | 1.629e-02 | 1.655e-02 | -2.604e-04 | yes |
| peakon2 | 2 | 1.712e-02 | 1.655e-02 | 5.659e-04 | no |

threshold: `d` < 0 for every row

**FAIL**

### P16f: Dense uniform times alone help two peaks a little (time gaps, E09 C3). Mean `rel_l2_u` of `E10-u-p2` vs `R03-V1-mixed-p2` (the E07 setup with `precision=mixed`, as E10), threshold: ratio $<0.9$

| dense | n_dense | rand64 | n_rand64 | ratio | met |
|---|---|---|---|---|---|
| 0.1861 | 3 | 0.1878 | 3 | 0.9910 | no |

threshold: `ratio` < 0.9 for every row

**FAIL**

### P16g: The front crest's lag is at least halved by predicting $u_t$. `lag_front` (two peaks), `lag` (one peak), reference minus network position at $T$, `ut` vs `u`, paired by seed (`d` = ut $-$ 0.5 u), threshold: all 6 `ut` $<0.5\times$ `u` ($d<0$)

| case_id | seed | lag_ut | lag_u | d | met |
|---|---|---|---|---|---|
| peakon1p2 | 0 | 0.1315 | 0.1185 | 0.0723 | no |
| peakon1p2 | 1 | 0.1029 | 0.1081 | 0.0488 | no |
| peakon1p2 | 2 | 0.1211 | 0.0951 | 0.0735 | no |
| peakon2 | 0 | 1.1261 | 0.4828 | 0.8847 | no |
| peakon2 | 1 | 0.8591 | 0.4134 | 0.6524 | no |
| peakon2 | 2 | 1.4657 | 0.4346 | 1.2484 | no |

threshold: `d` < 0 for every row

**FAIL**

### P16h: Energy holds better when predicting $u_t$. `E_drift`, `ut` vs `u`, two peaks, paired by seed (`d` = ut $-$ u), threshold: all 3 `ut` $<$ `u` ($d<0$)

| seed | drift_ut | drift_u | d | met |
|---|---|---|---|---|
| 0 | 0.1951 | 0.0804 | 0.1147 | no |
| 1 | 0.1624 | 0.0619 | 0.1004 | no |
| 2 | 0.2388 | 0.0676 | 0.1712 | no |

threshold: `d` < 0 for every row

**FAIL**

## Tables

### T0: trapezoid rebuild of networks that predict u (rec_rel_l2 and rec_max per number of steps nq)

| group | run_name | rec_rel_l2_nq100 | rec_rel_l2_nq200 | rec_rel_l2_nq400 | rec_rel_l2_nq800 | rec_max_nq100 | rec_max_nq200 | rec_max_nq400 | rec_max_nq800 |
|---|---|---|---|---|---|---|---|---|---|
| exact | reference | 2.149e-01 | 1.091e-01 | 5.430e-02 | 2.747e-02 | 3.251e-01 | 1.612e-01 | 7.984e-02 | 3.936e-02 |
| E07-p2-soft | E07-p2-soft s0 | 5.705e-02 | 4.762e-03 | 9.989e-04 | 2.454e-04 | 1.594e-01 | 3.619e-02 | 7.550e-03 | 1.846e-03 |
| E07-p2-soft | E07-p2-soft s1 | 7.655e-02 | 6.382e-03 | 1.050e-03 | 2.579e-04 | 1.721e-01 | 4.227e-02 | 8.818e-03 | 2.135e-03 |
| E07-p2-soft | E07-p2-soft s2 | 6.838e-02 | 5.796e-03 | 1.023e-03 | 2.516e-04 | 1.703e-01 | 4.177e-02 | 8.820e-03 | 2.134e-03 |
| E09-T9e-p2h | E09-T9e-p2h s0 | 4.587e-02 | 2.703e-03 | 5.625e-04 | 1.389e-04 | 8.927e-02 | 1.958e-02 | 4.374e-03 | 1.070e-03 |
| E09-T9e-p2h | E09-T9e-p2h s1 | 6.009e-02 | 3.778e-03 | 5.880e-04 | 1.453e-04 | 1.021e-01 | 2.354e-02 | 5.045e-03 | 1.229e-03 |
| E09-T9e-p2h | E09-T9e-p2h s2 | 5.802e-02 | 5.435e-03 | 6.085e-04 | 1.491e-04 | 9.786e-02 | 2.557e-02 | 5.121e-03 | 1.241e-03 |

### two peaks (each on its own case, 401 times): accuracy, losses, starting heights, lag at T; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | total | h0_front | h0_rear | q1_T | q2_T | lag_front | lag_rear | n_missing | n_times | peak_pos_T | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E10-ut-p2 | E10-ut-p2 s0 | 0.3947 | 1.0877 | 6.497e+03 | 2.009e-34 | 3.150e-07 | 2.584e-04 | 2.587e-04 | 6.497e+03 | 2.00851 | 0.53648 | 9.1615 | 15.5283 | 1.1261 | 0.9848 | 133 | 301 | 15.5291 | 4963 |
| E10-ut-p2 | E10-ut-p2 s1 | 0.3441 | 1.0179 | 4.907e+03 | 2.009e-34 | 2.059e-07 | 3.110e-04 | 3.112e-04 | 4.907e+03 | 2.00851 | 0.53648 | 8.8913 | 15.7953 | 0.8591 | 1.2550 | 112 | 301 | 15.7953 | 5542 |
| E10-ut-p2 | E10-ut-p2 s2 | 0.4702 | 1.1467 | 2.209e+03 | 2.009e-34 | 4.480e-07 | 3.409e-04 | 3.414e-04 | 2.209e+03 | 2.00851 | 0.53648 | 9.9150 | 15.1887 | 1.4657 | 0.2313 | 8 | 301 | 15.1879 | 4980 |
| E10-u-p2 | E10-u-p2 s0 | 0.2001 | 0.8314 | 3.678e+00 | 2.298e-07 | 1.309e-08 | 4.165e-06 | 4.408e-06 | 3.678e+00 | 1.97428 | 0.51758 | 9.8015 | 16.1716 | 0.4828 | 0.3448 | 50 | 301 | 16.1708 | 4603 |
| E10-u-p2 | E10-u-p2 s1 | 0.1755 | 0.7841 | 5.141e+00 | 1.679e-07 | 1.036e-08 | 2.399e-06 | 2.577e-06 | 5.141e+00 | 1.97590 | 0.51959 | 9.8979 | 16.2410 | 0.4134 | 0.2484 | 0 | 301 | 16.2410 | 4627 |
| E10-u-p2 | E10-u-p2 s2 | 0.1828 | 0.8004 | 2.910e+00 | 1.619e-07 | 1.101e-08 | 3.351e-06 | 3.524e-06 | 2.910e+00 | 1.97590 | 0.51942 | 9.8048 | 16.2198 | 0.4346 | 0.3415 | 0 | 301 | 16.2198 | 4619 |
| E10-ic10-p2 | E10-ic10-p2 s0 | 0.2671 | 0.9322 | 2.194e+00 | 5.149e-08 | 3.826e-08 | 1.097e-05 | 1.106e-05 | 2.194e+00 | 1.97521 | 0.52193 | 9.7117 | 15.9757 | 0.6787 | 0.4346 | 108 | 301 | 15.9749 | 4597 |
| E10-ic10-p2 | E10-ic10-p2 s1 | 0.3062 | 0.9828 | 2.630e+00 | 6.666e-08 | 4.827e-08 | 1.266e-05 | 1.277e-05 | 2.630e+00 | 1.97642 | 0.52174 | 9.6179 | 15.8532 | 0.8012 | 0.5284 | 144 | 301 | 15.8540 | 4612 |
| E10-ic10-p2 | E10-ic10-p2 s2 | 0.2914 | 0.9723 | 2.479e+00 | 4.582e-08 | 3.160e-08 | 1.280e-05 | 1.288e-05 | 2.479e+00 | 1.97477 | 0.52264 | 9.6489 | 15.8842 | 0.7702 | 0.4974 | 165 | 301 | 15.8851 | 4602 |
| E07-p2-soft | E07-p2-soft s0 | 0.2123 | 0.8544 | 1.920e+00 | 1.899e-07 | 8.255e-09 | 3.344e-06 | 3.543e-06 | 1.920e+00 | 1.97276 | 0.51876 | 9.7550 | 16.1340 | 0.5203 | 0.3913 | 73 | 301 | 16.1332 | 2114 |
| E07-p2-soft | E07-p2-soft s1 | 0.1803 | 0.7924 | 4.827e+00 | 2.024e-07 | 5.843e-09 | 3.159e-06 | 3.368e-06 | 4.827e+00 | 1.97664 | 0.51836 | 9.8154 | 16.2304 | 0.4240 | 0.3309 | 53 | 301 | 16.2296 | 2128 |
| E07-p2-soft | E07-p2-soft s2 | 0.1878 | 0.8078 | 1.440e+00 | 1.817e-07 | 5.574e-09 | 3.153e-06 | 3.340e-06 | 1.440e+00 | 1.97718 | 0.51895 | 9.7852 | 16.2092 | 0.4452 | 0.3611 | 38 | 301 | 16.2100 | 2627 |
| R03-V1-mixed-p2 | R03-V1-mixed-p2 s0 | 0.2065 | 0.8425 | 2.545e+00 | 2.370e-07 | 1.112e-08 | 3.120e-06 | 3.368e-06 | 2.545e+00 | 1.97486 | 0.51812 | 9.7681 | 16.1553 | 0.4991 | 0.3782 | 84 | 301 | 16.1561 | 1204 |
| R03-V1-mixed-p2 | R03-V1-mixed-p2 s1 | 0.1729 | 0.7760 | 6.766e+00 | 1.928e-07 | 6.216e-09 | 3.101e-06 | 3.300e-06 | 6.766e+00 | 1.97842 | 0.51837 | 9.8211 | 16.2500 | 0.4044 | 0.3252 | 52 | 301 | 16.2508 | 1196 |
| R03-V1-mixed-p2 | R03-V1-mixed-p2 s2 | 0.1841 | 0.8033 | 2.043e+00 | 1.874e-07 | 6.895e-09 | 2.985e-06 | 3.179e-06 | 2.043e+00 | 1.97684 | 0.51863 | 9.7632 | 16.2173 | 0.4371 | 0.3831 | 55 | 301 | 16.2165 | 1179 |

### two peaks: time-resolved measures (error at chosen times, nonlocal residual at 401 times vs training times, energy)

| group | run_name | err_t1 | err_t2 | err_t4 | err_t6 | err_t8 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all | E_rate_pre | E_rate_coll | E_rate_post |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E10-ut-p2 | E10-ut-p2 s0 | 0.0745 | 0.1368 | 0.2808 | 0.5493 | 0.7492 | 2.584e-04 | 2.584e-04 | 1.0000 | 1.0000 | 0.1951 | 0.0116 | 0.1615 | 0.3552 | 0.0637 | 0.1014 |
| E10-ut-p2 | E10-ut-p2 s1 | 0.0729 | 0.1372 | 0.2529 | 0.4689 | 0.6557 | 3.110e-04 | 3.110e-04 | 1.0000 | 1.0000 | 0.1624 | 0.0199 | 0.1565 | 0.4019 | 0.0233 | 0.0837 |
| E10-ut-p2 | E10-ut-p2 s2 | 0.0741 | 0.1612 | 0.3444 | 0.6550 | 0.8812 | 3.409e-04 | 3.409e-04 | 1.0000 | 1.0000 | 0.2388 | 0.0203 | 0.2005 | 0.4569 | 0.2377 | 0.0584 |
| E10-u-p2 | E10-u-p2 s0 | 0.0258 | 0.0561 | 0.1355 | 0.2728 | 0.4083 | 4.165e-06 | 4.165e-06 | 1.0000 | 0.9767 | 0.0804 | 0.0039 | 0.0804 | 0.1340 | 0.0796 | 0.0539 |
| E10-u-p2 | E10-u-p2 s1 | 0.0227 | 0.0507 | 0.1181 | 0.2395 | 0.3573 | 2.399e-06 | 2.399e-06 | 1.0000 | 0.9777 | 0.0619 | 0.0034 | 0.0638 | 0.1143 | 0.0570 | 0.0411 |
| E10-u-p2 | E10-u-p2 s2 | 0.0223 | 0.0495 | 0.1217 | 0.2514 | 0.3722 | 3.351e-06 | 3.351e-06 | 1.0000 | 0.9775 | 0.0676 | 0.0040 | 0.0711 | 0.1333 | 0.0691 | 0.0407 |
| E10-ic10-p2 | E10-ic10-p2 s0 | 0.0281 | 0.0688 | 0.1853 | 0.3706 | 0.5301 | 1.097e-05 | 1.097e-05 | 1.0000 | 0.9782 | 0.1113 | 0.0049 | 0.1101 | 0.2585 | 0.1224 | 0.0312 |
| E10-ic10-p2 | E10-ic10-p2 s1 | 0.0338 | 0.0881 | 0.2153 | 0.4214 | 0.6069 | 1.266e-05 | 1.266e-05 | 1.0000 | 0.9786 | 0.1459 | 0.0089 | 0.1410 | 0.2978 | 0.0969 | 0.0792 |
| E10-ic10-p2 | E10-ic10-p2 s2 | 0.0299 | 0.0763 | 0.1988 | 0.4024 | 0.5852 | 1.280e-05 | 1.280e-05 | 1.0000 | 0.9776 | 0.1392 | 0.0058 | 0.1394 | 0.2874 | 0.1204 | 0.0725 |
| E07-p2-soft | E07-p2-soft s0 | 0.0297 | 0.0618 | 0.1425 | 0.2897 | 0.4332 | 6.389e-06 | 3.344e-06 | 1.9102 | 0.9759 | 0.0872 | 0.0046 | 0.0810 | 0.1025 | 0.1132 | 0.0581 |
| E07-p2-soft | E07-p2-soft s1 | 0.0230 | 0.0504 | 0.1210 | 0.2476 | 0.3659 | 6.369e-06 | 3.159e-06 | 2.0159 | 0.9780 | 0.0694 | 0.0059 | 0.0695 | 0.1075 | 0.0912 | 0.0424 |
| E07-p2-soft | E07-p2-soft s2 | 0.0253 | 0.0520 | 0.1253 | 0.2579 | 0.3822 | 5.351e-06 | 3.153e-06 | 1.6974 | 0.9785 | 0.0741 | 0.0040 | 0.0699 | 0.0976 | 0.1003 | 0.0446 |
| R03-V1-mixed-p2 | R03-V1-mixed-p2 s0 | 0.0265 | 0.0590 | 0.1396 | 0.2815 | 0.4212 | 6.412e-06 | 3.120e-06 | 2.0549 | 0.9769 | 0.0828 | 0.0049 | 0.0796 | 0.1306 | 0.0823 | 0.0531 |
| R03-V1-mixed-p2 | R03-V1-mixed-p2 s1 | 0.0229 | 0.0487 | 0.1174 | 0.2374 | 0.3499 | 6.586e-06 | 3.101e-06 | 2.1239 | 0.9791 | 0.0634 | 0.0055 | 0.0619 | 0.0988 | 0.0840 | 0.0350 |
| R03-V1-mixed-p2 | R03-V1-mixed-p2 s2 | 0.0246 | 0.0505 | 0.1221 | 0.2522 | 0.3767 | 7.050e-06 | 2.985e-06 | 2.3621 | 0.9777 | 0.0720 | 0.0055 | 0.0684 | 0.1001 | 0.0849 | 0.0464 |

### one peak, p = 2, T = 5 (401 times): accuracy, losses, starting height, lag at T; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | total | h_0 | q_T | lag | peak_pos_T | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E10-ut-p1h | E10-ut-p1h s0 | 0.0771 | 0.4385 | 6.015e+04 | 1.802e-34 | 6.358e-08 | 1.332e-05 | 1.338e-05 | 6.015e+04 | 1.99960 | 9.8685 | 0.1315 | 9.8685 | 5025 |
| E10-ut-p1h | E10-ut-p1h s1 | 0.0671 | 0.3860 | 9.520e+03 | 1.802e-34 | 5.686e-08 | 1.038e-05 | 1.044e-05 | 9.520e+03 | 1.99960 | 9.8971 | 0.1029 | 9.8971 | 5032 |
| E10-ut-p1h | E10-ut-p1h s2 | 0.0753 | 0.4204 | 1.006e+04 | 1.802e-34 | 4.454e-08 | 1.087e-05 | 1.092e-05 | 1.006e+04 | 1.99960 | 9.8789 | 0.1211 | 9.8789 | 5064 |
| E10-u-p1h | E10-u-p1h s0 | 0.0640 | 0.4517 | 2.008e+01 | 4.903e-08 | 1.140e-08 | 6.579e-07 | 7.183e-07 | 2.008e+01 | 1.97491 | 9.8815 | 0.1185 | 9.8815 | 4451 |
| E10-u-p1h | E10-u-p1h s1 | 0.0587 | 0.4304 | 1.636e+01 | 4.360e-08 | 8.216e-09 | 6.126e-07 | 6.644e-07 | 1.636e+01 | 1.97458 | 9.8919 | 0.1081 | 9.8919 | 6228 |
| E10-u-p1h | E10-u-p1h s2 | 0.0538 | 0.4091 | 2.120e+01 | 4.645e-08 | 9.969e-09 | 4.604e-07 | 5.168e-07 | 2.120e+01 | 1.97558 | 9.9049 | 0.0951 | 9.9049 | 4962 |
| E10-ic10-p1h | E10-ic10-p1h s0 | 0.0759 | 0.4971 | 1.471e+01 | 4.505e-08 | 6.438e-08 | 1.936e-06 | 2.045e-06 | 1.471e+01 | 1.97368 | 9.8555 | 0.1445 | 9.8555 | 5954 |
| E10-ic10-p1h | E10-ic10-p1h s1 | 0.0575 | 0.4331 | 2.175e+01 | 8.551e-09 | 6.956e-08 | 6.633e-07 | 7.414e-07 | 2.175e+01 | 1.97574 | 9.8932 | 0.1068 | 9.8932 | 4796 |
| E10-ic10-p1h | E10-ic10-p1h s2 | 0.0644 | 0.4561 | 1.634e+01 | 1.271e-08 | 2.765e-08 | 1.690e-06 | 1.730e-06 | 1.634e+01 | 1.97360 | 9.8750 | 0.1250 | 9.8750 | 4775 |
| E09-T9e-p2h | E09-T9e-p2h s0 | 0.0642 | 0.4524 | 2.136e+01 | 4.371e-08 | 8.517e-09 | 6.696e-07 | 7.219e-07 | 2.136e+01 | 1.97448 | 9.8815 | 0.1185 | 9.8815 | 2160 |
| E09-T9e-p2h | E09-T9e-p2h s1 | 0.0498 | 0.3971 | 2.192e+01 | 2.302e-08 | 7.595e-09 | 4.520e-07 | 4.826e-07 | 2.192e+01 | 1.97822 | 9.9088 | 0.0912 | 9.9088 | 2599 |
| E09-T9e-p2h | E09-T9e-p2h s2 | 0.0494 | 0.3925 | 2.692e+01 | 3.201e-08 | 1.354e-08 | 4.183e-07 | 4.639e-07 | 2.692e+01 | 1.97739 | 9.9127 | 0.0873 | 9.9127 | 2171 |

### one peak: time-resolved measures

| group | run_name | err_t1 | err_t2 | err_t3 | err_t4 | err_t5 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E10-ut-p1h | E10-ut-p1h s0 | 0.0288 | 0.0585 | 0.0827 | 0.1047 | 0.1280 | 1.332e-05 | 1.332e-05 | 1.0000 | 1.0000 | 0.0231 | 0.0066 | 0.0005 |
| E10-ut-p1h | E10-ut-p1h s1 | 0.0281 | 0.0556 | 0.0753 | 0.0898 | 0.1014 | 1.038e-05 | 1.038e-05 | 1.0000 | 1.0000 | 0.0151 | 0.0018 | -0.0188 |
| E10-ut-p1h | E10-ut-p1h s2 | 0.0292 | 0.0593 | 0.0825 | 0.1023 | 0.1178 | 1.087e-05 | 1.087e-05 | 1.0000 | 1.0000 | 0.0212 | 0.0083 | -0.0311 |
| E10-u-p1h | E10-u-p1h s0 | 0.0181 | 0.0387 | 0.0629 | 0.0902 | 0.1191 | 6.579e-07 | 6.579e-07 | 1.0000 | 0.9839 | 0.0199 | 0.0023 | 0.0318 |
| E10-u-p1h | E10-u-p1h s1 | 0.0178 | 0.0371 | 0.0588 | 0.0825 | 0.1064 | 6.126e-07 | 6.126e-07 | 1.0000 | 0.9833 | 0.0114 | 0.0031 | 0.0184 |
| E10-u-p1h | E10-u-p1h s2 | 0.0174 | 0.0347 | 0.0538 | 0.0751 | 0.0979 | 4.604e-07 | 4.604e-07 | 1.0000 | 0.9839 | 0.0125 | 0.0012 | 0.0206 |
| E10-ic10-p1h | E10-ic10-p1h s0 | 0.0189 | 0.0416 | 0.0710 | 0.1074 | 0.1497 | 1.936e-06 | 1.936e-06 | 1.0000 | 0.9840 | 0.0389 | 0.0035 | 0.0648 |
| E10-ic10-p1h | E10-ic10-p1h s1 | 0.0165 | 0.0342 | 0.0554 | 0.0807 | 0.1096 | 6.633e-07 | 6.633e-07 | 1.0000 | 0.9841 | 0.0214 | 0.0025 | 0.0373 |
| E10-ic10-p1h | E10-ic10-p1h s2 | 0.0174 | 0.0369 | 0.0610 | 0.0906 | 0.1254 | 1.690e-06 | 1.690e-06 | 1.0000 | 0.9840 | 0.0286 | 0.0034 | 0.0496 |
| E09-T9e-p2h | E09-T9e-p2h s0 | 0.0183 | 0.0391 | 0.0633 | 0.0906 | 0.1192 | 6.658e-07 | 6.696e-07 | 0.9943 | 0.9836 | 0.0189 | 0.0010 | 0.0300 |
| E09-T9e-p2h | E09-T9e-p2h s1 | 0.0151 | 0.0313 | 0.0497 | 0.0700 | 0.0906 | 4.469e-07 | 4.520e-07 | 0.9888 | 0.9859 | 0.0100 | 0.0031 | 0.0162 |
| E09-T9e-p2h | E09-T9e-p2h s2 | 0.0159 | 0.0318 | 0.0494 | 0.0691 | 0.0900 | 4.197e-07 | 4.183e-07 | 1.0033 | 0.9852 | 0.0111 | 0.0022 | 0.0183 |

### wall_s per arm (mean, min, max over seeds)

| group | n | wall_mean | wall_min | wall_max |
|---|---|---|---|---|
| E07-p2-soft | 3 | 2290 | 2114 | 2627 |
| E09-T9e-p2h | 3 | 2310 | 2160 | 2599 |
| E10-ic10-p1h | 3 | 5175 | 4775 | 5954 |
| E10-ic10-p2 | 3 | 4604 | 4597 | 4612 |
| E10-u-p1h | 3 | 5214 | 4451 | 6228 |
| E10-u-p2 | 3 | 4616 | 4603 | 4627 |
| E10-ut-p1h | 3 | 5040 | 5025 | 5064 |
| E10-ut-p2 | 3 | 5162 | 4963 | 5542 |

### rel L2 at the start (init_eval) and end (end_eval) of training

| group | run_name | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|
| E10-ut-p2 | E10-ut-p2 s0 | 1.7363 | 0.3947 |
| E10-ut-p2 | E10-ut-p2 s1 | 1.3683 | 0.3441 |
| E10-ut-p2 | E10-ut-p2 s2 | 1.6504 | 0.4702 |
| E10-u-p2 | E10-u-p2 s0 | 1.0237 | 0.2001 |
| E10-u-p2 | E10-u-p2 s1 | 0.9412 | 0.1755 |
| E10-u-p2 | E10-u-p2 s2 | 1.1260 | 0.1828 |
| E10-ic10-p2 | E10-ic10-p2 s0 | 1.0237 | 0.2671 |
| E10-ic10-p2 | E10-ic10-p2 s1 | 0.9412 | 0.3062 |
| E10-ic10-p2 | E10-ic10-p2 s2 | 1.1260 | 0.2914 |
| E07-p2-soft | E07-p2-soft s0 | 1.0237 | 0.2123 |
| E07-p2-soft | E07-p2-soft s1 | 0.9412 | 0.1803 |
| E07-p2-soft | E07-p2-soft s2 | 1.1260 | 0.1878 |
| E10-ut-p1h | E10-ut-p1h s0 | 1.4850 | 0.0771 |
| E10-ut-p1h | E10-ut-p1h s1 | 1.2936 | 0.0671 |
| E10-ut-p1h | E10-ut-p1h s2 | 1.4331 | 0.0753 |
| E10-u-p1h | E10-u-p1h s0 | 1.0219 | 0.0640 |
| E10-u-p1h | E10-u-p1h s1 | 0.9410 | 0.0587 |
| E10-u-p1h | E10-u-p1h s2 | 1.1198 | 0.0538 |
| E10-ic10-p1h | E10-ic10-p1h s0 | 1.0219 | 0.0759 |
| E10-ic10-p1h | E10-ic10-p1h s1 | 0.9410 | 0.0575 |
| E10-ic10-p1h | E10-ic10-p1h s2 | 1.1198 | 0.0644 |
| E09-T9e-p2h | E09-T9e-p2h s0 | 1.0219 | 0.0642 |
| E09-T9e-p2h | E09-T9e-p2h s1 | 0.9410 | 0.0498 |
| E09-T9e-p2h | E09-T9e-p2h s2 | 1.1198 | 0.0494 |

## Plots

![p2_error_vs_time](p2_error_vs_time.png)

![p2_energy](p2_energy.png)

![p2_residual_vs_time](p2_residual_vs_time.png)

![p2_heights](p2_heights.png)

![p2_positions](p2_positions.png)

![p1_error_vs_time](p1_error_vs_time.png)

![p1_energy](p1_energy.png)

![p1_residual_vs_time](p1_residual_vs_time.png)

![p1_heights](p1_heights.png)

![p1_positions](p1_positions.png)

![train_curves](train_curves.png)

![train_rel_l2_vs_step](train_rel_l2_vs_step.png)

## Run folders used

- `reference`: `nan`
- `E07-p2-soft s0`: `runs/failure_study/2026-10-29_11-48-44_mlp_peakon2_s0`
- `E07-p2-soft s1`: `runs/failure_study/2026-10-29_14-26-59_mlp_peakon2_s1`
- `E07-p2-soft s2`: `runs/failure_study/2026-10-29_17-01-13_mlp_peakon2_s2`
- `E09-T9e-p2h s0`: `runs/failure_study/2026-11-02_13-59-02_mlp_peakon1p2_s0`
- `E09-T9e-p2h s1`: `runs/failure_study/2026-11-02_16-58-07_mlp_peakon1p2_s1`
- `E09-T9e-p2h s2`: `runs/failure_study/2026-11-02_19-29-52_mlp_peakon1p2_s2`
- `E10-ut-p2 s0`: `runs/failure_study/2026-11-08_04-26-42_mlp_peakon2_s0`
- `E10-ut-p2 s1`: `runs/failure_study/2026-11-08_12-41-09_mlp_peakon2_s1`
- `E10-ut-p2 s2`: `runs/failure_study/2026-11-08_21-16-24_mlp_peakon2_s2`
- `E10-u-p2 s0`: `runs/failure_study/2026-11-08_05-49-35_mlp_peakon2_s0`
- `E10-u-p2 s1`: `runs/failure_study/2026-11-08_14-13-49_mlp_peakon2_s1`
- `E10-u-p2 s2`: `runs/failure_study/2026-11-08_22-39-35_mlp_peakon2_s2`
- `E10-ic10-p2 s0`: `runs/failure_study/2026-11-08_07-06-30_mlp_peakon2_s0`
- `E10-ic10-p2 s1`: `runs/failure_study/2026-11-08_15-31-08_mlp_peakon2_s1`
- `E10-ic10-p2 s2`: `runs/failure_study/2026-11-08_23-56-44_mlp_peakon2_s2`
- `R03-V1-mixed-p2 s0`: `runs/failure_study/2026-11-07_19-13-25_mlp_peakon2_s0`
- `R03-V1-mixed-p2 s1`: `runs/failure_study/2026-11-07_19-33-41_mlp_peakon2_s1`
- `R03-V1-mixed-p2 s2`: `runs/failure_study/2026-11-07_19-53-48_mlp_peakon2_s2`
- `E10-ut-p1h s0`: `runs/failure_study/2026-11-08_08-23-18_mlp_peakon1p2_s0`
- `E10-ut-p1h s1`: `runs/failure_study/2026-11-08_16-48-11_mlp_peakon1p2_s1`
- `E10-ut-p1h s2`: `runs/failure_study/2026-11-09_01-13-37_mlp_peakon1p2_s2`
- `E10-u-p1h s0`: `runs/failure_study/2026-11-08_09-47-14_mlp_peakon1p2_s0`
- `E10-u-p1h s1`: `runs/failure_study/2026-11-08_18-12-14_mlp_peakon1p2_s1`
- `E10-u-p1h s2`: `runs/failure_study/2026-11-09_02-38-11_mlp_peakon1p2_s2`
- `E10-ic10-p1h s0`: `runs/failure_study/2026-11-08_11-01-36_mlp_peakon1p2_s0`
- `E10-ic10-p1h s1`: `runs/failure_study/2026-11-08_19-56-16_mlp_peakon1p2_s1`
- `E10-ic10-p1h s2`: `runs/failure_study/2026-11-09_04-01-04_mlp_peakon1p2_s2`
