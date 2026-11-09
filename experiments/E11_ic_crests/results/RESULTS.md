# E11 results

| id | result |
|---|---|
| P17a | PASS |
| P17b | FAIL |
| P17c | FAIL |
| P17d | FAIL |
| P17e | FAIL |
| P17f | FAIL |

## Predictions

### P17a: The crest layout makes the tip error visible to the IC term. T11a: `ch_ic` of each `E10-u` network on the crest layout vs the uniform layout, both cases, threshold: ratio $\geq 10$ for all 6 (checked as $>10$)

| case_id | run_name | ch_ic_crest | ch_ic_uniform | ratio | met |
|---|---|---|---|---|---|
| peakon1p2 | E10-u-p1h s0 | 1.576e-06 | 4.903e-08 | 32.143 | yes |
| peakon1p2 | E10-u-p1h s1 | 1.594e-06 | 4.360e-08 | 36.557 | yes |
| peakon1p2 | E10-u-p1h s2 | 1.465e-06 | 4.645e-08 | 31.533 | yes |
| peakon2 | E10-u-p2 s0 | 4.434e-06 | 2.298e-07 | 19.297 | yes |
| peakon2 | E10-u-p2 s1 | 3.723e-06 | 1.679e-07 | 22.175 | yes |
| peakon2 | E10-u-p2 s2 | 3.612e-06 | 1.619e-07 | 22.312 | yes |

threshold: `ratio` > 10 for every row

**PASS**

### P17b: Crest IC points remove the starting-height deficit. `E11-crest-*`: relative error of the tall crest's starting height (`h0_front` vs 2.009158, `h_0` vs 2), threshold: all 6 $<0.005$ (control: 0.012–0.017)

| group | run_name | h0_front | h_0 | h0_err | met |
|---|---|---|---|---|---|
| E11-crest-p2 | E11-crest-p2 s0 | 1.99266 | n/a | 8.213e-03 | no |
| E11-crest-p2 | E11-crest-p2 s1 | 1.99231 | n/a | 8.387e-03 | no |
| E11-crest-p2 | E11-crest-p2 s2 | 1.99742 | n/a | 5.844e-03 | no |
| E11-crest-p1h | E11-crest-p1h s0 | n/a | 1.98656 | 6.720e-03 | no |
| E11-crest-p1h | E11-crest-p1h s1 | n/a | 1.98713 | 6.434e-03 | no |
| E11-crest-p1h | E11-crest-p1h s2 | n/a | 1.99080 | 4.599e-03 | yes |

threshold: `h0_err` < 0.005 for every row

**FAIL**

### P17c: Dense IC points also remove it. `E11-dense-*`: relative error of the tall crest's starting height (`h0_front` vs 2.009158, `h_0` vs 2), threshold: all 6 $<0.005$

| group | run_name | h0_front | h_0 | h0_err | met |
|---|---|---|---|---|---|
| E11-dense-p2 | E11-dense-p2 s0 | 1.98181 | n/a | 1.361e-02 | no |
| E11-dense-p2 | E11-dense-p2 s1 | 1.98162 | n/a | 1.371e-02 | no |
| E11-dense-p2 | E11-dense-p2 s2 | 1.98630 | n/a | 1.138e-02 | no |
| E11-dense-p1h | E11-dense-p1h s0 | n/a | 1.97791 | 1.105e-02 | no |
| E11-dense-p1h | E11-dense-p1h s1 | n/a | 1.97874 | 1.063e-02 | no |
| E11-dense-p1h | E11-dense-p1h s2 | n/a | 1.98063 | 9.687e-03 | no |

threshold: `h0_err` < 0.005 for every row

**FAIL**

### P17d: A right start lowers the error. `rel_l2_u` ratio `crest` / `E10-u`, paired by seed, both cases, threshold: all 6 $<0.8$

| case_id | seed | crest | u | ratio | met |
|---|---|---|---|---|---|
| peakon1p2 | 0 | 0.0418 | 0.0640 | 0.6535 | yes |
| peakon1p2 | 1 | 0.0255 | 0.0587 | 0.4353 | yes |
| peakon1p2 | 2 | 0.0223 | 0.0538 | 0.4143 | yes |
| peakon2 | 0 | 0.1655 | 0.2001 | 0.8267 | no |
| peakon2 | 1 | 0.1637 | 0.1755 | 0.9327 | no |
| peakon2 | 2 | 0.1438 | 0.1828 | 0.7868 | yes |

threshold: `ratio` < 0.8 for every row

**FAIL**

### P17e: A right start shortens the lag. `lag_front` (two peaks), `lag` (one peak), reference minus network position at $T$, `crest` / `E10-u`, paired by seed, threshold: all 6 $<0.6$

| case_id | seed | lag_crest | lag_u | ratio | met |
|---|---|---|---|---|---|
| peakon1p2 | 0 | 0.0795 | 0.1185 | 0.6709 | no |
| peakon1p2 | 1 | 0.0457 | 0.1081 | 0.4228 | yes |
| peakon1p2 | 2 | 0.0405 | 0.0951 | 0.4259 | yes |
| peakon2 | 0 | 0.3905 | 0.4828 | 0.8089 | no |
| peakon2 | 1 | 0.3848 | 0.4134 | 0.9309 | no |
| peakon2 | 2 | 0.3318 | 0.4346 | 0.7633 | no |

threshold: `ratio` < 0.6 for every row

**FAIL**

### P17f: The starting energy is right. `E0_rel`, all E11 runs (`E0_dev` = $|$`E0_rel`$-1|$), threshold: all 12 within 1% of 1 (control: about 2.3% low)

| group | run_name | E0_rel | E0_dev | met |
|---|---|---|---|---|
| E11-crest-p2 | E11-crest-p2 s0 | 0.99024 | 9.762e-03 | yes |
| E11-crest-p2 | E11-crest-p2 s1 | 0.99005 | 9.947e-03 | yes |
| E11-crest-p2 | E11-crest-p2 s2 | 0.99341 | 6.591e-03 | yes |
| E11-dense-p2 | E11-dense-p2 s0 | 0.98240 | 1.760e-02 | no |
| E11-dense-p2 | E11-dense-p2 s1 | 0.98243 | 1.757e-02 | no |
| E11-dense-p2 | E11-dense-p2 s2 | 0.98534 | 1.466e-02 | no |
| E11-crest-p1h | E11-crest-p1h s0 | 0.99265 | 7.345e-03 | yes |
| E11-crest-p1h | E11-crest-p1h s1 | 0.99290 | 7.095e-03 | yes |
| E11-crest-p1h | E11-crest-p1h s2 | 0.99518 | 4.821e-03 | yes |
| E11-dense-p1h | E11-dense-p1h s0 | 0.98621 | 1.379e-02 | no |
| E11-dense-p1h | E11-dense-p1h s1 | 0.98665 | 1.335e-02 | no |
| E11-dense-p1h | E11-dense-p1h s2 | 0.98786 | 1.214e-02 | no |

threshold: `E0_dev` < 0.01 for every row

**FAIL**

## Tables

### T11a (p2): loss terms of the exact field and the control networks on each IC layout

| layout | group | run_name | ch_ic | ch_nonlocal | ch_bc | total | rel_l2_u |
|---|---|---|---|---|---|---|---|
| uniform | exact | reference | 2.009e-34 | 3.035e-07 | 1.639e-08 | 3.199e-07 | 0.0000 |
| uniform | control | E10-u-p2 s0 | 2.298e-07 | 4.165e-06 | 1.309e-08 | 4.408e-06 | 0.2001 |
| uniform | control | E10-u-p2 s1 | 1.679e-07 | 2.399e-06 | 1.036e-08 | 2.577e-06 | 0.1755 |
| uniform | control | E10-u-p2 s2 | 1.619e-07 | 3.351e-06 | 1.101e-08 | 3.524e-06 | 0.1828 |
| crest | exact | reference | 5.950e-34 | 3.035e-07 | 1.639e-08 | 3.199e-07 | 0.0000 |
| crest | control | E10-u-p2 s0 | 4.434e-06 | 4.165e-06 | 1.309e-08 | 8.612e-06 | 0.2001 |
| crest | control | E10-u-p2 s1 | 3.723e-06 | 2.399e-06 | 1.036e-08 | 6.132e-06 | 0.1755 |
| crest | control | E10-u-p2 s2 | 3.612e-06 | 3.351e-06 | 1.101e-08 | 6.974e-06 | 0.1828 |
| dense | exact | reference | 1.436e-34 | 3.035e-07 | 1.639e-08 | 3.199e-07 | 0.0000 |
| dense | control | E10-u-p2 s0 | 1.098e-06 | 4.165e-06 | 1.309e-08 | 5.276e-06 | 0.2001 |
| dense | control | E10-u-p2 s1 | 8.779e-07 | 2.399e-06 | 1.036e-08 | 3.287e-06 | 0.1755 |
| dense | control | E10-u-p2 s2 | 8.503e-07 | 3.351e-06 | 1.101e-08 | 4.212e-06 | 0.1828 |

### T11a (p1h): loss terms of the exact field and the control networks on each IC layout

| layout | group | run_name | ch_ic | ch_nonlocal | ch_bc | total | rel_l2_u |
|---|---|---|---|---|---|---|---|
| uniform | exact | reference | 1.802e-34 | 1.778e-07 | 2.461e-08 | 2.025e-07 | 0.0000 |
| uniform | control | E10-u-p1h s0 | 4.903e-08 | 6.579e-07 | 1.140e-08 | 7.183e-07 | 0.0640 |
| uniform | control | E10-u-p1h s1 | 4.360e-08 | 6.126e-07 | 8.216e-09 | 6.644e-07 | 0.0587 |
| uniform | control | E10-u-p1h s2 | 4.645e-08 | 4.604e-07 | 9.969e-09 | 5.168e-07 | 0.0538 |
| crest | exact | reference | 6.107e-34 | 1.778e-07 | 2.461e-08 | 2.025e-07 | 0.0000 |
| crest | control | E10-u-p1h s0 | 1.576e-06 | 6.579e-07 | 1.140e-08 | 2.245e-06 | 0.0640 |
| crest | control | E10-u-p1h s1 | 1.594e-06 | 6.126e-07 | 8.216e-09 | 2.215e-06 | 0.0587 |
| crest | control | E10-u-p1h s2 | 1.465e-06 | 4.604e-07 | 9.969e-09 | 1.935e-06 | 0.0538 |
| dense | exact | reference | 1.468e-34 | 1.778e-07 | 2.461e-08 | 2.025e-07 | 0.0000 |
| dense | control | E10-u-p1h s0 | 3.029e-07 | 6.579e-07 | 1.140e-08 | 9.722e-07 | 0.0640 |
| dense | control | E10-u-p1h s1 | 3.016e-07 | 6.126e-07 | 8.216e-09 | 9.224e-07 | 0.0587 |
| dense | control | E10-u-p1h s2 | 2.670e-07 | 4.604e-07 | 9.969e-09 | 7.374e-07 | 0.0538 |

### two peaks (each on its own case, 401 times): accuracy, losses, starting heights, IC at the crests, lag at T; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | total | h0_front | h0_rear | u0hat_c1 | u0err_c1 | u0hat_c2 | u0err_c2 | q1_T | q2_T | lag_front | lag_rear | n_missing | n_times | peak_pos_T | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E11-crest-p2 | E11-crest-p2 s0 | 0.1655 | 0.7694 | 8.175e+00 | 1.296e-06 | 1.545e-08 | 3.559e-06 | 4.870e-06 | 8.175e+00 | 1.99266 | 0.52533 | 1.99266 | 8.212e-03 | 0.52529 | 2.114e-02 | 9.8358 | 16.2638 | 0.3905 | 0.3105 | 36 | 301 | 16.2638 | 4648 |
| E11-crest-p2 | E11-crest-p2 s1 | 0.1637 | 0.7631 | 3.075e+00 | 1.390e-06 | 8.597e-09 | 3.479e-06 | 4.878e-06 | 3.075e+00 | 1.99231 | 0.52448 | 1.99227 | 8.405e-03 | 0.52446 | 2.267e-02 | 9.8530 | 16.2696 | 0.3848 | 0.2933 | 22 | 301 | 16.2704 | 4643 |
| E11-crest-p2 | E11-crest-p2 s2 | 0.1438 | 0.7253 | 1.098e+01 | 9.777e-07 | 3.494e-09 | 2.718e-06 | 3.699e-06 | 1.098e+01 | 1.99742 | 0.52548 | 1.99735 | 5.875e-03 | 0.52545 | 2.083e-02 | 9.8930 | 16.3226 | 0.3318 | 0.2533 | 16 | 301 | 16.3226 | 4647 |
| E11-dense-p2 | E11-dense-p2 s0 | 0.1777 | 0.7891 | 4.243e+00 | 6.481e-07 | 1.240e-08 | 4.297e-06 | 4.958e-06 | 4.243e+00 | 1.98181 | 0.52027 | 1.98181 | 1.361e-02 | 0.52021 | 3.060e-02 | 9.7999 | 16.2328 | 0.4216 | 0.3464 | 34 | 301 | 16.2328 | 4606 |
| E11-dense-p2 | E11-dense-p2 s1 | 0.1656 | 0.7670 | 5.150e+00 | 5.963e-07 | 6.239e-09 | 2.739e-06 | 3.342e-06 | 5.150e+00 | 1.98162 | 0.52157 | 1.98162 | 1.371e-02 | 0.52143 | 2.833e-02 | 9.8987 | 16.2638 | 0.3905 | 0.2476 | 0 | 301 | 16.2638 | 4639 |
| E11-dense-p2 | E11-dense-p2 s2 | 0.1573 | 0.7478 | 2.057e+00 | 4.198e-07 | 5.926e-09 | 2.973e-06 | 3.399e-06 | 2.057e+00 | 1.98630 | 0.52287 | 1.98628 | 1.138e-02 | 0.52273 | 2.591e-02 | 9.8448 | 16.2875 | 0.3669 | 0.3015 | 0 | 301 | 16.2867 | 4673 |
| E10-u-p2 | E10-u-p2 s0 | 0.2001 | 0.8314 | 3.678e+00 | 2.298e-07 | 1.309e-08 | 4.165e-06 | 4.408e-06 | 3.678e+00 | 1.97428 | 0.51758 | 1.97385 | 1.757e-02 | 0.51756 | 3.553e-02 | 9.8015 | 16.1716 | 0.4828 | 0.3448 | 50 | 301 | 16.1708 | 4603 |
| E10-u-p2 | E10-u-p2 s1 | 0.1755 | 0.7841 | 5.141e+00 | 1.679e-07 | 1.036e-08 | 2.399e-06 | 2.577e-06 | 5.141e+00 | 1.97590 | 0.51959 | 1.97562 | 1.669e-02 | 0.51949 | 3.195e-02 | 9.8979 | 16.2410 | 0.4134 | 0.2484 | 0 | 301 | 16.2410 | 4627 |
| E10-u-p2 | E10-u-p2 s2 | 0.1828 | 0.8004 | 2.910e+00 | 1.619e-07 | 1.101e-08 | 3.351e-06 | 3.524e-06 | 2.910e+00 | 1.97590 | 0.51942 | 1.97569 | 1.666e-02 | 0.51934 | 3.223e-02 | 9.8048 | 16.2198 | 0.4346 | 0.3415 | 0 | 301 | 16.2198 | 4619 |

### two peaks: time-resolved measures (error at chosen times, nonlocal residual at 401 times vs training times, energy)

| group | run_name | err_t1 | err_t2 | err_t4 | err_t6 | err_t8 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all | E_rate_pre | E_rate_coll | E_rate_post |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E11-crest-p2 | E11-crest-p2 s0 | 0.0121 | 0.0366 | 0.1056 | 0.2277 | 0.3433 | 3.559e-06 | 3.559e-06 | 1.0000 | 0.9902 | 0.0766 | 0.0017 | 0.0815 | 0.1702 | 0.0687 | 0.0419 |
| E11-crest-p2 | E11-crest-p2 s1 | 0.0174 | 0.0424 | 0.1068 | 0.2231 | 0.3402 | 3.479e-06 | 3.479e-06 | 1.0000 | 0.9901 | 0.0813 | 0.0023 | 0.0789 | 0.1232 | 0.0657 | 0.0618 |
| E11-crest-p2 | E11-crest-p2 s2 | 0.0116 | 0.0323 | 0.0902 | 0.1969 | 0.3014 | 2.718e-06 | 2.718e-06 | 1.0000 | 0.9934 | 0.0677 | 0.0012 | 0.0677 | 0.1246 | 0.0526 | 0.0449 |
| E11-dense-p2 | E11-dense-p2 s0 | 0.0188 | 0.0457 | 0.1184 | 0.2429 | 0.3651 | 4.297e-06 | 4.297e-06 | 1.0000 | 0.9824 | 0.0748 | 0.0043 | 0.0785 | 0.1427 | 0.0856 | 0.0437 |
| E11-dense-p2 | E11-dense-p2 s1 | 0.0190 | 0.0437 | 0.1097 | 0.2261 | 0.3408 | 2.739e-06 | 2.739e-06 | 1.0000 | 0.9824 | 0.0639 | 0.0052 | 0.0659 | 0.1255 | 0.0609 | 0.0380 |
| E11-dense-p2 | E11-dense-p2 s2 | 0.0182 | 0.0402 | 0.1042 | 0.2146 | 0.3257 | 2.973e-06 | 2.973e-06 | 1.0000 | 0.9853 | 0.0686 | 0.0031 | 0.0688 | 0.1214 | 0.0561 | 0.0472 |
| E10-u-p2 | E10-u-p2 s0 | 0.0258 | 0.0561 | 0.1355 | 0.2728 | 0.4083 | 4.165e-06 | 4.165e-06 | 1.0000 | 0.9767 | 0.0804 | 0.0039 | 0.0804 | 0.1340 | 0.0796 | 0.0539 |
| E10-u-p2 | E10-u-p2 s1 | 0.0227 | 0.0507 | 0.1181 | 0.2395 | 0.3573 | 2.399e-06 | 2.399e-06 | 1.0000 | 0.9777 | 0.0619 | 0.0034 | 0.0638 | 0.1143 | 0.0570 | 0.0411 |
| E10-u-p2 | E10-u-p2 s2 | 0.0223 | 0.0495 | 0.1217 | 0.2514 | 0.3722 | 3.351e-06 | 3.351e-06 | 1.0000 | 0.9775 | 0.0676 | 0.0040 | 0.0711 | 0.1333 | 0.0691 | 0.0407 |

### one peak, p = 2, T = 5 (401 times): accuracy, losses, starting height, IC at the crest, lag at T; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | total | h_0 | u0hat_c1 | u0err_c1 | q_T | lag | peak_pos_T | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E11-crest-p1h | E11-crest-p1h s0 | 0.0418 | 0.3744 | 2.180e+01 | 5.606e-07 | 2.488e-08 | 4.575e-07 | 1.043e-06 | 2.180e+01 | 1.98656 | 1.98657 | 6.714e-03 | 9.9205 | 0.0795 | 9.9205 | 4832 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.0255 | 0.2869 | 3.571e+01 | 5.136e-07 | 1.423e-08 | 5.245e-07 | 1.052e-06 | 3.571e+01 | 1.98713 | 1.98714 | 6.432e-03 | 9.9543 | 0.0457 | 9.9543 | 4783 |
| E11-crest-p1h | E11-crest-p1h s2 | 0.0223 | 0.2676 | 4.377e+01 | 2.788e-07 | 6.805e-09 | 3.450e-07 | 6.306e-07 | 4.377e+01 | 1.99080 | 1.99081 | 4.595e-03 | 9.9595 | 0.0405 | 9.9595 | 4811 |
| E11-dense-p1h | E11-dense-p1h s0 | 0.0544 | 0.4167 | 2.328e+01 | 2.174e-07 | 9.871e-09 | 6.678e-07 | 8.950e-07 | 2.328e+01 | 1.97791 | 1.97791 | 1.104e-02 | 9.9010 | 0.0990 | 9.9010 | 4891 |
| E11-dense-p1h | E11-dense-p1h s1 | 0.0478 | 0.3879 | 2.206e+01 | 1.789e-07 | 5.175e-09 | 5.945e-07 | 7.786e-07 | 2.206e+01 | 1.97874 | 1.97874 | 1.063e-02 | 9.9127 | 0.0873 | 9.9127 | 4847 |
| E11-dense-p1h | E11-dense-p1h s2 | 0.0426 | 0.3625 | 3.040e+01 | 1.521e-07 | 1.440e-08 | 4.744e-07 | 6.409e-07 | 3.040e+01 | 1.98063 | 1.98062 | 9.690e-03 | 9.9270 | 0.0730 | 9.9270 | 4900 |
| E10-u-p1h | E10-u-p1h s0 | 0.0640 | 0.4517 | 2.008e+01 | 4.903e-08 | 1.140e-08 | 6.579e-07 | 7.183e-07 | 2.008e+01 | 1.97491 | 1.97477 | 1.261e-02 | 9.8815 | 0.1185 | 9.8815 | 4451 |
| E10-u-p1h | E10-u-p1h s1 | 0.0587 | 0.4304 | 1.636e+01 | 4.360e-08 | 8.216e-09 | 6.126e-07 | 6.644e-07 | 1.636e+01 | 1.97458 | 1.97446 | 1.277e-02 | 9.8919 | 0.1081 | 9.8919 | 6228 |
| E10-u-p1h | E10-u-p1h s2 | 0.0538 | 0.4091 | 2.120e+01 | 4.645e-08 | 9.969e-09 | 4.604e-07 | 5.168e-07 | 2.120e+01 | 1.97558 | 1.97544 | 1.228e-02 | 9.9049 | 0.0951 | 9.9049 | 4962 |

### one peak: time-resolved measures

| group | run_name | err_t1 | err_t2 | err_t3 | err_t4 | err_t5 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E11-crest-p1h | E11-crest-p1h s0 | 0.0097 | 0.0222 | 0.0390 | 0.0595 | 0.0826 | 4.575e-07 | 4.575e-07 | 1.0000 | 0.9927 | 0.0206 | 0.0021 | 0.0333 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.0078 | 0.0160 | 0.0256 | 0.0361 | 0.0464 | 5.245e-07 | 5.245e-07 | 1.0000 | 0.9929 | 0.0042 | 0.0019 | 0.0076 |
| E11-crest-p1h | E11-crest-p1h s2 | 0.0060 | 0.0128 | 0.0214 | 0.0316 | 0.0431 | 3.450e-07 | 3.450e-07 | 1.0000 | 0.9952 | 0.0094 | 0.0024 | 0.0155 |
| E11-dense-p1h | E11-dense-p1h s0 | 0.0155 | 0.0329 | 0.0535 | 0.0767 | 0.1011 | 6.678e-07 | 6.678e-07 | 1.0000 | 0.9862 | 0.0162 | 0.0019 | 0.0264 |
| E11-dense-p1h | E11-dense-p1h s1 | 0.0145 | 0.0301 | 0.0480 | 0.0673 | 0.0865 | 5.945e-07 | 5.945e-07 | 1.0000 | 0.9867 | 0.0085 | 0.0025 | 0.0139 |
| E11-dense-p1h | E11-dense-p1h s2 | 0.0139 | 0.0273 | 0.0424 | 0.0594 | 0.0780 | 4.744e-07 | 4.744e-07 | 1.0000 | 0.9879 | 0.0109 | 0.0006 | 0.0179 |
| E10-u-p1h | E10-u-p1h s0 | 0.0181 | 0.0387 | 0.0629 | 0.0902 | 0.1191 | 6.579e-07 | 6.579e-07 | 1.0000 | 0.9839 | 0.0199 | 0.0023 | 0.0318 |
| E10-u-p1h | E10-u-p1h s1 | 0.0178 | 0.0371 | 0.0588 | 0.0825 | 0.1064 | 6.126e-07 | 6.126e-07 | 1.0000 | 0.9833 | 0.0114 | 0.0031 | 0.0184 |
| E10-u-p1h | E10-u-p1h s2 | 0.0174 | 0.0347 | 0.0538 | 0.0751 | 0.0979 | 4.604e-07 | 4.604e-07 | 1.0000 | 0.9839 | 0.0125 | 0.0012 | 0.0206 |

### wall_s per arm (mean, min, max over seeds)

| group | n | wall_mean | wall_min | wall_max |
|---|---|---|---|---|
| E10-u-p1h | 3 | 5214 | 4451 | 6228 |
| E10-u-p2 | 3 | 4616 | 4603 | 4627 |
| E11-crest-p1h | 3 | 4809 | 4783 | 4832 |
| E11-crest-p2 | 3 | 4646 | 4643 | 4648 |
| E11-dense-p1h | 3 | 4879 | 4847 | 4900 |
| E11-dense-p2 | 3 | 4639 | 4606 | 4673 |

### rel L2 at the start (init_eval) and end (end_eval) of training

| group | run_name | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|
| E11-crest-p2 | E11-crest-p2 s0 | 1.0237 | 0.1655 |
| E11-crest-p2 | E11-crest-p2 s1 | 0.9412 | 0.1637 |
| E11-crest-p2 | E11-crest-p2 s2 | 1.1260 | 0.1438 |
| E11-dense-p2 | E11-dense-p2 s0 | 1.0237 | 0.1777 |
| E11-dense-p2 | E11-dense-p2 s1 | 0.9412 | 0.1656 |
| E11-dense-p2 | E11-dense-p2 s2 | 1.1260 | 0.1573 |
| E10-u-p2 | E10-u-p2 s0 | 1.0237 | 0.2001 |
| E10-u-p2 | E10-u-p2 s1 | 0.9412 | 0.1755 |
| E10-u-p2 | E10-u-p2 s2 | 1.1260 | 0.1828 |
| E11-crest-p1h | E11-crest-p1h s0 | 1.0219 | 0.0418 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.9410 | 0.0255 |
| E11-crest-p1h | E11-crest-p1h s2 | 1.1198 | 0.0223 |
| E11-dense-p1h | E11-dense-p1h s0 | 1.0219 | 0.0544 |
| E11-dense-p1h | E11-dense-p1h s1 | 0.9410 | 0.0478 |
| E11-dense-p1h | E11-dense-p1h s2 | 1.1198 | 0.0426 |
| E10-u-p1h | E10-u-p1h s0 | 1.0219 | 0.0640 |
| E10-u-p1h | E10-u-p1h s1 | 0.9410 | 0.0587 |
| E10-u-p1h | E10-u-p1h s2 | 1.1198 | 0.0538 |

## Plots

![p2_error_vs_time](p2_error_vs_time.png)

![p2_energy](p2_energy.png)

![p2_residual_vs_time](p2_residual_vs_time.png)

![p2_heights](p2_heights.png)

![p1_error_vs_time](p1_error_vs_time.png)

![p1_energy](p1_energy.png)

![p1_residual_vs_time](p1_residual_vs_time.png)

![p1_heights](p1_heights.png)

![train_curves](train_curves.png)

![train_rel_l2_vs_step](train_rel_l2_vs_step.png)

## Run folders used

- `reference`: `nan`
- `E10-u-p2 s0`: `runs/failure_study/2026-11-08_05-49-35_mlp_peakon2_s0`
- `E10-u-p2 s1`: `runs/failure_study/2026-11-08_14-13-49_mlp_peakon2_s1`
- `E10-u-p2 s2`: `runs/failure_study/2026-11-08_22-39-35_mlp_peakon2_s2`
- `E10-u-p1h s0`: `runs/failure_study/2026-11-08_09-47-14_mlp_peakon1p2_s0`
- `E10-u-p1h s1`: `runs/failure_study/2026-11-08_18-12-14_mlp_peakon1p2_s1`
- `E10-u-p1h s2`: `runs/failure_study/2026-11-09_02-38-11_mlp_peakon1p2_s2`
- `E11-crest-p2 s0`: `runs/failure_study/2026-11-09_05-53-42_mlp_peakon2_s0`
- `E11-crest-p2 s1`: `runs/failure_study/2026-11-09_11-10-41_mlp_peakon2_s1`
- `E11-crest-p2 s2`: `runs/failure_study/2026-11-09_16-26-47_mlp_peakon2_s2`
- `E11-dense-p2 s0`: `runs/failure_study/2026-11-09_07-11-21_mlp_peakon2_s0`
- `E11-dense-p2 s1`: `runs/failure_study/2026-11-09_12-28-19_mlp_peakon2_s1`
- `E11-dense-p2 s2`: `runs/failure_study/2026-11-09_17-44-32_mlp_peakon2_s2`
- `E11-crest-p1h s0`: `runs/failure_study/2026-11-09_08-28-18_mlp_peakon1p2_s0`
- `E11-crest-p1h s1`: `runs/failure_study/2026-11-09_13-45-51_mlp_peakon1p2_s1`
- `E11-crest-p1h s2`: `runs/failure_study/2026-11-09_19-02-43_mlp_peakon1p2_s2`
- `E11-dense-p1h s0`: `runs/failure_study/2026-11-09_09-49-00_mlp_peakon1p2_s0`
- `E11-dense-p1h s1`: `runs/failure_study/2026-11-09_15-05-45_mlp_peakon1p2_s1`
- `E11-dense-p1h s2`: `runs/failure_study/2026-11-09_20-23-09_mlp_peakon1p2_s2`
