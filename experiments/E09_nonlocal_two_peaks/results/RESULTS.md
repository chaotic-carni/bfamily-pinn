# E09 results

| id | result |
|---|---|
| P15a | PASS |
| P15b | FAIL |
| P15c | PASS |
| P15d | PASS |
| P15e | FAIL |
| P15f | PASS |
| P15g | FAIL |
| P15h | FAIL |

## Predictions

### P15a: The exact solution scores well below the trained networks. T9a step 1: `ch_nonlocal` of `exact` vs the minimum over `trained-E07` (`ratio` = exact / min), threshold: `ratio` $\leq 0.2$

| exact | min_trained | n_trained | ratio | met |
|---|---|---|---|---|
| 2.509e-07 | 3.153e-06 | 3 | 0.0796 | yes |

threshold: `ratio` < 0.2 for every row

**PASS**

### P15b: Between the training times the equation holds as well as at them (no sampling gap in $t$). T9b `R2_ratio` = `R2_dense` (401 uniform times) / `R2_train` (the 64 training times), all 6 two-peak runs (`E07-p2-soft`, `E08-p2`), threshold: all $<3$

| group | run_name | col_seed | R2_dense | R2_train | R2_ratio | met |
|---|---|---|---|---|---|---|
| E07-p2-soft | E07-p2-soft s0 | 12345 | 6.389e-06 | 3.344e-06 | 1.9102 | yes |
| E07-p2-soft | E07-p2-soft s1 | 12345 | 6.369e-06 | 3.159e-06 | 2.0159 | yes |
| E07-p2-soft | E07-p2-soft s2 | 12345 | 5.351e-06 | 3.153e-06 | 1.6974 | yes |
| E08-p2 | E08-p2 j0 | 101 | 2.595e-05 | 2.875e-06 | 9.0240 | no |
| E08-p2 | E08-p2 j1 | 202 | 4.938e-06 | 3.055e-06 | 1.6161 | yes |
| E08-p2 | E08-p2 j2 | 303 | 2.732e-04 | 2.305e-06 | 118.5602 | no |

threshold: `R2_ratio` < 3 for every row

**FAIL**

### P15c: A finer $x$ grid does not change the trained networks' loss (no sampling gap in $x$). T9a step 3 (`nl_nx` 4801) vs step 1 (1201), `ch_nonlocal` per `trained-E07` run (`ratio` = 4801 / 1201), threshold: `ratio` within $[0.5, 2]$ for all 3

| run_name | nl_1201 | nl_4801 | ratio |
|---|---|---|---|
| E07-p2-soft s0 | 3.344e-06 | 3.220e-06 | 0.9629 |
| E07-p2-soft s1 | 3.159e-06 | 3.041e-06 | 0.9626 |
| E07-p2-soft s2 | 3.153e-06 | 3.035e-06 | 0.9626 |

all of:

- `all_gt`: PASS; `ratio` > 0.5 for every row

- `all_lt`: PASS; `ratio` < 2 for every row

**PASS**

### P15d: The closest approach does not create the energy loss. T9b `E_rate_coll` ($[2.5,4]$) / `E_rate_all` ($[0.5,8]$), all 6 two-peak runs (`E07-p2-soft`, `E08-p2`), threshold: all $<2$

| group | run_name | col_seed | E_rate_all | E_rate_pre | E_rate_coll | E_rate_post | coll_ratio | met |
|---|---|---|---|---|---|---|---|---|
| E07-p2-soft | E07-p2-soft s0 | 12345 | 0.0810 | 0.1025 | 0.1132 | 0.0581 | 1.3978 | yes |
| E07-p2-soft | E07-p2-soft s1 | 12345 | 0.0695 | 0.1075 | 0.0912 | 0.0424 | 1.3115 | yes |
| E07-p2-soft | E07-p2-soft s2 | 12345 | 0.0699 | 0.0976 | 0.1003 | 0.0446 | 1.4347 | yes |
| E08-p2 | E08-p2 j0 | 101 | 0.1031 | 0.1489 | 0.1920 | 0.0468 | 1.8631 | yes |
| E08-p2 | E08-p2 j1 | 202 | 0.0756 | 0.1210 | 0.0851 | 0.0493 | 1.1251 | yes |
| E08-p2 | E08-p2 j2 | 303 | 0.0418 | 0.0854 | 0.0232 | 0.0270 | 0.5559 | yes |

threshold: `coll_ratio` < 2 for every row

**PASS**

### P15e: Started near the truth, training stays near it at a lower loss than fresh training (path, C2). T9c final `rel_l2_u` and `nl_total` $=$ `ch_nonlocal` + `ch_ic` + `ch_bc`, threshold: all 3 `rel_l2_u` $<0.10$ and `nl_total` $<$ min over `E07-p2-soft`

| group | run_name | rel_l2_u | start_rel_l2_u | nl_total | ch_nonlocal | ch_ic | ch_bc |
|---|---|---|---|---|---|---|---|
| E07-p2-soft | E07-p2-soft s0 | 0.2123 | 1.0237 | 3.543e-06 | 3.344e-06 | 1.899e-07 | 8.255e-09 |
| E07-p2-soft | E07-p2-soft s1 | 0.1803 | 0.9412 | 3.368e-06 | 3.159e-06 | 2.024e-07 | 5.843e-09 |
| E07-p2-soft | E07-p2-soft s2 | 0.1878 | 1.1260 | 3.340e-06 | 3.153e-06 | 1.817e-07 | 5.574e-09 |
| E09-T9c-warm | E09-T9c-warm s0 | 0.1610 | 0.0031 | 1.714e-06 | 1.450e-06 | 2.538e-07 | 9.454e-09 |
| E09-T9c-warm | E09-T9c-warm s1 | 0.1489 | 0.0031 | 1.552e-06 | 1.368e-06 | 1.806e-07 | 3.141e-09 |
| E09-T9c-warm | E09-T9c-warm s2 | 0.1504 | 0.0035 | 1.556e-06 | 1.396e-06 | 1.552e-07 | 4.511e-09 |

all of:

- `all_lt`: FAIL; `rel_l2_u` < 0.1 for every row with `group == "E09-T9c-warm"`

- `all_lt`: PASS; `nl_total` < min of `nl_total` where `group == "E07-p2-soft"` = 3.340e-06 (n=3) for every row with `group == "E09-T9c-warm"`

**FAIL**

### P15f: Two peaks that never meet lose energy and accuracy like the interacting pair (interaction not needed). T9d mean `rel_l2_u` and mean `E_drift` vs the `E07-p2-soft` means, threshold: T9d mean `rel_l2_u` $\geq 0.5\times$ E07 mean and T9d mean `E_drift` $\geq 0.5\times$ E07 mean

| group | run_name | rel_l2_u | E_drift | E0_rel |
|---|---|---|---|---|
| E07-p2-soft | E07-p2-soft s0 | 0.2123 | 0.0872 | 0.9759 |
| E07-p2-soft | E07-p2-soft s1 | 0.1803 | 0.0694 | 0.9780 |
| E07-p2-soft | E07-p2-soft s2 | 0.1878 | 0.0741 | 0.9785 |
| E09-T9d-sep | E09-T9d-sep s0 | 0.1358 | 0.0365 | 0.9782 |
| E09-T9d-sep | E09-T9d-sep s1 | 0.1839 | 0.0583 | 0.9768 |
| E09-T9d-sep | E09-T9d-sep s2 | 0.1616 | 0.0530 | 0.9757 |

all of:

- `mean_ratio_ge`: PASS; mean of `rel_l2_u` over `group == "E09-T9d-sep"` $\geq$ 0.5 $\times$ mean over `group == "E07-p2-soft"`

mean over `group == "E09-T9d-sep"`: 0.1604 (n=3); mean over `group == "E07-p2-soft"`: 0.1935 (n=3); ratio 0.8292

- `mean_ratio_ge`: PASS; mean of `E_drift` over `group == "E09-T9d-sep"` $\geq$ 0.5 $\times$ mean over `group == "E07-p2-soft"`

mean over `group == "E09-T9d-sep"`: 0.0492 (n=3); mean over `group == "E07-p2-soft"`: 0.0769 (n=3); ratio 0.6404

**PASS**

### P15g: A taller single peak loses more energy (height, C5). T9e mean `E_drift` vs the `E07-p1-soft` mean, threshold: T9e $\geq 2\times$ E07-p1

| group | run_name | E_drift | E0_rel | rel_l2_u |
|---|---|---|---|---|
| E07-p1-soft | E07-p1-soft s0 | 0.0094 | 1.0009 | 0.0095 |
| E07-p1-soft | E07-p1-soft s1 | 0.0150 | 0.9996 | 0.0103 |
| E07-p1-soft | E07-p1-soft s2 | 0.0154 | 1.0009 | 0.0144 |
| E09-T9e-p2h | E09-T9e-p2h s0 | 0.0189 | 0.9836 | 0.0642 |
| E09-T9e-p2h | E09-T9e-p2h s1 | 0.0100 | 0.9859 | 0.0498 |
| E09-T9e-p2h | E09-T9e-p2h s2 | 0.0111 | 0.9852 | 0.0494 |

threshold: mean of `E_drift` over `group == "E09-T9e-p2h"` $\geq$ 2 $\times$ mean over `group == "E07-p1-soft"`

mean over `group == "E09-T9e-p2h"`: 0.0133 (n=3); mean over `group == "E07-p1-soft"`: 0.0133 (n=3); ratio 1.0035

**FAIL**

### P15h: Duration alone is not the cause (C6). T9f final `rel_l2_u` and `E_drift`, threshold: all 3 `rel_l2_u` $<0.05$ and `E_drift` $<0.03$

| group | run_name | rel_l2_u | E_drift | q_T |
|---|---|---|---|---|
| E09-T9f-long | E09-T9f-long s0 | 0.0185 | 0.0217 | 7.9660 |
| E09-T9f-long | E09-T9f-long s1 | 0.0226 | 0.0326 | 7.9564 |
| E09-T9f-long | E09-T9f-long s2 | 0.0270 | 0.0242 | 7.9456 |

all of:

- `all_lt`: PASS; `rel_l2_u` < 0.05 for every row

- `all_lt`: FAIL; `E_drift` < 0.03 for every row

**FAIL**

## Tables

### T9a step 1: loss ranking on peakon2_field_nl (default points, nl_nx 1201), loss ch_nonlocal; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | ch_nonlocal | ch_ic | ch_bc | nl_total | rel_l2_u | h1_rel_max | peak_pos_T |
|---|---|---|---|---|---|---|---|---|
| exact | reference | 2.509e-07 | 2.009e-34 | 1.639e-08 | 2.672e-07 | 0.0000 | 0.0000 | 16.6541 |
| near-true | E03-T6-soft s0 | 5.074e-05 | 1.513e-06 | 2.430e-08 | 5.228e-05 | 0.0031 | 0.1312 | 16.6492 |
| near-true | E03-T6-soft s1 | 6.741e-05 | 3.466e-06 | 1.943e-08 | 7.090e-05 | 0.0031 | 0.1435 | 16.6508 |
| near-true | E03-T6-soft s2 | 7.077e-05 | 3.605e-06 | 4.385e-08 | 7.442e-05 | 0.0035 | 0.1513 | 16.6508 |
| trained-E07 | E07-p2-soft s0 | 3.344e-06 | 1.899e-07 | 8.255e-09 | 3.543e-06 | 0.2123 | 0.8544 | 16.1332 |
| trained-E07 | E07-p2-soft s1 | 3.159e-06 | 2.024e-07 | 5.843e-09 | 3.368e-06 | 0.1803 | 0.7924 | 16.2296 |
| trained-E07 | E07-p2-soft s2 | 3.153e-06 | 1.817e-07 | 5.574e-09 | 3.340e-06 | 0.1878 | 0.8078 | 16.2100 |
| strong-baseline | peakon2_field s0 | 7.037e-04 | 3.029e-04 | 3.910e-07 | 1.007e-03 | 0.6758 | 1.1797 | 13.8017 |
| strong-baseline | peakon2_field s1 | 1.315e-03 | 2.664e-04 | 7.716e-07 | 1.582e-03 | 0.6728 | 1.1771 | 13.7756 |
| strong-baseline | peakon2_field s2 | 6.594e-04 | 2.378e-04 | 3.005e-07 | 8.975e-04 | 0.6851 | 1.1853 | 13.6482 |
| strong-baseline | peakon2_field s3 | 1.407e-03 | 1.747e-04 | 3.939e-07 | 1.582e-03 | 0.6851 | 1.1923 | 13.9927 |
| strong-baseline | peakon2_field s4 | 6.679e-04 | 2.064e-04 | 4.803e-07 | 8.747e-04 | 0.6572 | 1.1782 | 13.8817 |

### T9a step 2: loss ranking on each E08 point set (case.col_seed), loss ch_nonlocal

| col_seed | group | run_name | ch_nonlocal | ch_ic | ch_bc | nl_total | rel_l2_u | peak_pos_T |
|---|---|---|---|---|---|---|---|---|
| 101 | exact | reference | 1.912e-07 | 2.009e-34 | 1.639e-08 | 2.076e-07 | 0.0000 | 16.6541 |
| 101 | near-true | E03-T6-soft s0 | 5.337e-05 | 1.513e-06 | 2.430e-08 | 5.491e-05 | 0.0031 | 16.6492 |
| 101 | near-true | E03-T6-soft s1 | 5.673e-05 | 3.466e-06 | 1.943e-08 | 6.021e-05 | 0.0031 | 16.6508 |
| 101 | near-true | E03-T6-soft s2 | 6.980e-05 | 3.605e-06 | 4.385e-08 | 7.344e-05 | 0.0035 | 16.6508 |
| 101 | trained-E08 | E08-p2 j0 | 2.875e-06 | 2.018e-07 | 1.068e-08 | 3.088e-06 | 0.2297 | 16.0875 |
| 202 | exact | reference | 3.557e-07 | 2.009e-34 | 1.639e-08 | 3.721e-07 | 0.0000 | 16.6541 |
| 202 | near-true | E03-T6-soft s0 | 5.074e-05 | 1.513e-06 | 2.430e-08 | 5.227e-05 | 0.0031 | 16.6492 |
| 202 | near-true | E03-T6-soft s1 | 7.037e-05 | 3.466e-06 | 1.943e-08 | 7.386e-05 | 0.0031 | 16.6508 |
| 202 | near-true | E03-T6-soft s2 | 7.189e-05 | 3.605e-06 | 4.385e-08 | 7.554e-05 | 0.0035 | 16.6508 |
| 202 | trained-E08 | E08-p2 j1 | 3.055e-06 | 2.009e-07 | 1.238e-08 | 3.268e-06 | 0.2022 | 16.1708 |
| 303 | exact | reference | 2.365e-07 | 2.009e-34 | 1.639e-08 | 2.529e-07 | 0.0000 | 16.6541 |
| 303 | near-true | E03-T6-soft s0 | 5.254e-05 | 1.513e-06 | 2.430e-08 | 5.408e-05 | 0.0031 | 16.6492 |
| 303 | near-true | E03-T6-soft s1 | 6.256e-05 | 3.466e-06 | 1.943e-08 | 6.605e-05 | 0.0031 | 16.6508 |
| 303 | near-true | E03-T6-soft s2 | 7.724e-05 | 3.605e-06 | 4.385e-08 | 8.089e-05 | 0.0035 | 16.6508 |
| 303 | trained-E08 | E08-p2 j2 | 2.305e-06 | 1.743e-07 | 7.713e-09 | 2.487e-06 | 0.2338 | 16.1414 |

### T9a step 3: loss ranking with the finer nonlocal grid (nl_nx 4801), loss ch_nonlocal

| group | run_name | ch_nonlocal | ch_ic | ch_bc | nl_total | rel_l2_u |
|---|---|---|---|---|---|---|
| exact | reference | 1.577e-08 | 2.009e-34 | 1.639e-08 | 3.216e-08 | 0.0000 |
| near-true | E03-T6-soft s0 | 5.010e-05 | 1.513e-06 | 2.430e-08 | 5.163e-05 | 0.0031 |
| near-true | E03-T6-soft s1 | 6.679e-05 | 3.466e-06 | 1.943e-08 | 7.028e-05 | 0.0031 |
| near-true | E03-T6-soft s2 | 7.014e-05 | 3.605e-06 | 4.385e-08 | 7.379e-05 | 0.0035 |
| trained-E07 | E07-p2-soft s0 | 3.220e-06 | 1.899e-07 | 8.255e-09 | 3.419e-06 | 0.2123 |
| trained-E07 | E07-p2-soft s1 | 3.041e-06 | 2.024e-07 | 5.843e-09 | 3.250e-06 | 0.1803 |
| trained-E07 | E07-p2-soft s2 | 3.035e-06 | 1.817e-07 | 5.574e-09 | 3.222e-06 | 0.1878 |
| strong-baseline | peakon2_field s0 | 7.038e-04 | 3.029e-04 | 3.910e-07 | 1.007e-03 | 0.6758 |
| strong-baseline | peakon2_field s1 | 1.315e-03 | 2.664e-04 | 7.716e-07 | 1.582e-03 | 0.6728 |
| strong-baseline | peakon2_field s2 | 6.597e-04 | 2.378e-04 | 3.005e-07 | 8.978e-04 | 0.6851 |
| strong-baseline | peakon2_field s3 | 1.408e-03 | 1.747e-04 | 3.939e-07 | 1.583e-03 | 0.6851 |
| strong-baseline | peakon2_field s4 | 6.680e-04 | 2.064e-04 | 4.803e-07 | 8.749e-04 | 0.6572 |

### two peaks (each on its own case and point set, 401 times): accuracy, losses, peaks; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | case_id | col_seed | rel_l2_u | h1_rel_max | start_rel_l2_u | end_rel_l2_u | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | dq1_T | dq2_T | n_missing | n_times | peak_pos_T | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exact | reference | peakon2 | 12345 | 0.0000 | 0.0000 | n/a | n/a | 2.097e-32 | 7.782e-32 | 1.639e-08 | 2.509e-07 | 2.672e-07 | 0.0003 | 0.0003 | 0 | 301 | 16.6541 | n/a |
| exact-sep | reference | peakon2sep | 12345 | 0.0000 | 0.0000 | n/a | n/a | 1.977e-32 | 6.216e-32 | 1.006e-08 | 1.440e-08 | 2.446e-08 | 0.0001 | 0.0004 | 0 | 301 | 20.0945 | n/a |
| E07-p2-soft | E07-p2-soft s0 | peakon2 | 12345 | 0.2123 | 0.8544 | 1.0237 | 0.2123 | 1.920e+00 | 1.899e-07 | 8.255e-09 | 3.344e-06 | 3.543e-06 | 0.3913 | 0.5203 | 73 | 301 | 16.1332 | 2114 |
| E07-p2-soft | E07-p2-soft s1 | peakon2 | 12345 | 0.1803 | 0.7924 | 0.9412 | 0.1803 | 4.827e+00 | 2.024e-07 | 5.843e-09 | 3.159e-06 | 3.368e-06 | 0.3309 | 0.4240 | 53 | 301 | 16.2296 | 2128 |
| E07-p2-soft | E07-p2-soft s2 | peakon2 | 12345 | 0.1878 | 0.8078 | 1.1260 | 0.1878 | 1.440e+00 | 1.817e-07 | 5.574e-09 | 3.153e-06 | 3.340e-06 | 0.3611 | 0.4452 | 38 | 301 | 16.2100 | 2627 |
| E08-p2 | E08-p2 j0 | peakon2 | 101 | 0.2297 | 0.8840 | 1.0237 | 0.2297 | 6.077e+00 | 2.018e-07 | 1.068e-08 | 2.875e-06 | 3.088e-06 | 0.4705 | 0.5661 | 115 | 301 | 16.0875 | 2095 |
| E08-p2 | E08-p2 j1 | peakon2 | 202 | 0.2022 | 0.8331 | 0.9412 | 0.2022 | 2.929e+00 | 2.009e-07 | 1.238e-08 | 3.055e-06 | 3.268e-06 | 0.3464 | 0.4828 | 50 | 301 | 16.1708 | 2095 |
| E08-p2 | E08-p2 j2 | peakon2 | 303 | 0.2338 | 0.8605 | 1.1260 | 0.2338 | 2.907e+00 | 1.743e-07 | 7.713e-09 | 2.305e-06 | 2.487e-06 | 0.5358 | 0.5130 | 210 | 301 | 16.1414 | 3017 |
| E09-T9c-warm | E09-T9c-warm s0 | peakon2 | 12345 | 0.1610 | 0.7598 | 0.0031 | 0.1610 | 3.413e+00 | 2.538e-07 | 9.454e-09 | 1.450e-06 | 1.714e-06 | 0.2019 | 0.3791 | 0 | 301 | 16.2753 | 2184 |
| E09-T9c-warm | E09-T9c-warm s1 | peakon2 | 12345 | 0.1489 | 0.7257 | 0.0031 | 0.1489 | 6.513e+00 | 1.806e-07 | 3.141e-09 | 1.368e-06 | 1.552e-06 | 0.2207 | 0.3383 | 0 | 301 | 16.3161 | 2401 |
| E09-T9c-warm | E09-T9c-warm s2 | peakon2 | 12345 | 0.1504 | 0.7305 | 0.0035 | 0.1504 | 4.100e+00 | 1.552e-07 | 4.511e-09 | 1.396e-06 | 1.556e-06 | 0.2215 | 0.3407 | 0 | 301 | 16.3128 | 2165 |
| E09-T9d-sep | E09-T9d-sep s0 | peakon2sep | 12345 | 0.1358 | 0.6662 | 1.0320 | 0.1358 | 8.578e+00 | 9.745e-08 | 3.901e-09 | 6.820e-07 | 7.833e-07 | 0.1289 | 0.2856 | 0 | 301 | 19.8094 | 2110 |
| E09-T9d-sep | E09-T9d-sep s1 | peakon2sep | 12345 | 0.1839 | 0.7756 | 0.9362 | 0.1839 | 7.005e+00 | 5.634e-08 | 3.606e-09 | 8.418e-07 | 9.018e-07 | 0.1560 | 0.4101 | 0 | 301 | 19.6848 | 3975 |
| E09-T9d-sep | E09-T9d-sep s2 | peakon2sep | 12345 | 0.1616 | 0.7294 | 1.1461 | 0.1616 | 9.185e+00 | 2.544e-07 | 5.120e-09 | 9.282e-07 | 1.188e-06 | 0.1858 | 0.3506 | 0 | 301 | 19.7444 | 2127 |

### two peaks: time-resolved measures (error at chosen times, nonlocal residual at dense vs training times, energy rates)

| group | run_name | err_t1 | err_t2 | err_t3 | err_t4 | err_t5 | err_t6 | err_t8 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all | E_rate_pre | E_rate_coll | E_rate_post |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exact | reference | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 3.035e-07 | 2.509e-07 | 1.2099 | 1.0000 | 0.0010 | 0.0001 | -0.0000 | -0.0013 | 0.0030 | -0.0005 |
| exact-sep | reference | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.424e-08 | 1.440e-08 | 0.9887 | 1.0000 | 0.0000 | 0.0001 | -0.0000 | -0.0001 | -0.0000 | 0.0000 |
| E07-p2-soft | E07-p2-soft s0 | 0.0297 | 0.0618 | 0.0950 | 0.1425 | 0.2122 | 0.2897 | 0.4332 | 6.389e-06 | 3.344e-06 | 1.9102 | 0.9759 | 0.0872 | 0.0046 | 0.0810 | 0.1025 | 0.1132 | 0.0581 |
| E07-p2-soft | E07-p2-soft s1 | 0.0230 | 0.0504 | 0.0799 | 0.1210 | 0.1814 | 0.2476 | 0.3659 | 6.369e-06 | 3.159e-06 | 2.0159 | 0.9780 | 0.0694 | 0.0059 | 0.0695 | 0.1075 | 0.0912 | 0.0424 |
| E07-p2-soft | E07-p2-soft s2 | 0.0253 | 0.0520 | 0.0817 | 0.1253 | 0.1878 | 0.2579 | 0.3822 | 5.351e-06 | 3.153e-06 | 1.6974 | 0.9785 | 0.0741 | 0.0040 | 0.0699 | 0.0976 | 0.1003 | 0.0446 |
| E08-p2 | E08-p2 j0 | 0.0263 | 0.0577 | 0.0956 | 0.1539 | 0.2304 | 0.3146 | 0.4689 | 2.595e-05 | 2.875e-06 | 9.0240 | 0.9772 | 0.1038 | 0.0088 | 0.1031 | 0.1489 | 0.1920 | 0.0468 |
| E08-p2 | E08-p2 j1 | 0.0274 | 0.0587 | 0.0908 | 0.1358 | 0.2012 | 0.2769 | 0.4102 | 4.938e-06 | 3.055e-06 | 1.6161 | 0.9765 | 0.0795 | 0.0059 | 0.0756 | 0.1210 | 0.0851 | 0.0493 |
| E08-p2 | E08-p2 j2 | 0.0605 | 0.0855 | 0.1257 | 0.1816 | 0.2520 | 0.3219 | 0.4317 | 2.732e-04 | 2.305e-06 | 118.5602 | 0.9787 | 0.0784 | 0.0217 | 0.0418 | 0.0854 | 0.0232 | 0.0270 |
| E09-T9c-warm | E09-T9c-warm s0 | 0.0235 | 0.0485 | 0.0719 | 0.1051 | 0.1568 | 0.2190 | 0.3324 | 2.113e-06 | 1.450e-06 | 1.4570 | 0.9767 | 0.0551 | 0.0024 | 0.0566 | 0.0687 | 0.0699 | 0.0456 |
| E09-T9c-warm | E09-T9c-warm s1 | 0.0236 | 0.0493 | 0.0729 | 0.1034 | 0.1495 | 0.2016 | 0.3015 | 1.826e-06 | 1.368e-06 | 1.3347 | 0.9766 | 0.0482 | 0.0034 | 0.0479 | 0.0655 | 0.0421 | 0.0412 |
| E09-T9c-warm | E09-T9c-warm s2 | 0.0235 | 0.0487 | 0.0712 | 0.1026 | 0.1489 | 0.2032 | 0.3071 | 1.892e-06 | 1.396e-06 | 1.3549 | 0.9773 | 0.0495 | 0.0031 | 0.0485 | 0.0569 | 0.0503 | 0.0437 |
| E09-T9d-sep | E09-T9d-sep s0 | 0.0218 | 0.0477 | 0.0751 | 0.1064 | 0.1392 | 0.1764 | 0.2567 | 7.309e-07 | 6.820e-07 | 1.0718 | 0.9782 | 0.0365 | 0.0038 | 0.0382 | 0.0358 | 0.0338 | 0.0411 |
| E09-T9d-sep | E09-T9d-sep s1 | 0.0248 | 0.0572 | 0.0950 | 0.1394 | 0.1872 | 0.2402 | 0.3514 | 8.548e-07 | 8.418e-07 | 1.0155 | 0.9768 | 0.0583 | 0.0036 | 0.0605 | 0.0745 | 0.0675 | 0.0509 |
| E09-T9d-sep | E09-T9d-sep s2 | 0.0247 | 0.0533 | 0.0852 | 0.1228 | 0.1636 | 0.2100 | 0.3105 | 9.461e-07 | 9.282e-07 | 1.0193 | 0.9757 | 0.0530 | 0.0024 | 0.0555 | 0.0481 | 0.0554 | 0.0593 |

### one peak (each on its own case, 401 times): accuracy, losses, peak; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | case_id | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | h_0 | q_T | peak_pos_T | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exact | reference | peakon1 | 0.0000 | 0.0000 | 1.707e-33 | 3.477e-33 | 1.171e-08 | 1.682e-10 | 1.188e-08 | 1.0000 | 5.0001 | 5.0001 | n/a |
| exact-p2h | reference | peakon1p2 | 0.0000 | 0.0000 | 1.946e-32 | 1.924e-32 | 2.461e-08 | 5.903e-09 | 3.051e-08 | 1.9996 | 9.9998 | 9.9998 | n/a |
| exact-T8 | reference | peakon1T8 | 0.0000 | 0.0000 | 6.143e-33 | 8.118e-33 | 7.541e-09 | 2.947e-10 | 7.836e-09 | 0.9996 | 7.9996 | 7.9996 | n/a |
| E07-p1-soft | E07-p1-soft s0 | peakon1 | 0.0095 | 0.1685 | 2.978e+00 | 1.113e-07 | 3.189e-08 | 2.126e-07 | 3.558e-07 | 0.9962 | 4.9780 | 4.9780 | 2214 |
| E07-p1-soft | E07-p1-soft s1 | peakon1 | 0.0103 | 0.1806 | 4.863e+00 | 1.339e-07 | 2.163e-08 | 2.286e-07 | 3.841e-07 | 0.9958 | 4.9791 | 4.9791 | 2155 |
| E07-p1-soft | E07-p1-soft s2 | peakon1 | 0.0144 | 0.1966 | 2.175e+00 | 8.243e-08 | 6.496e-09 | 2.385e-07 | 3.274e-07 | 0.9963 | 4.9707 | 4.9707 | 2868 |
| E09-T9e-p2h | E09-T9e-p2h s0 | peakon1p2 | 0.0642 | 0.4524 | 2.136e+01 | 4.371e-08 | 8.517e-09 | 6.696e-07 | 7.219e-07 | 1.9745 | 9.8815 | 9.8815 | 2160 |
| E09-T9e-p2h | E09-T9e-p2h s1 | peakon1p2 | 0.0498 | 0.3971 | 2.192e+01 | 2.302e-08 | 7.595e-09 | 4.520e-07 | 4.826e-07 | 1.9782 | 9.9088 | 9.9088 | 2599 |
| E09-T9e-p2h | E09-T9e-p2h s2 | peakon1p2 | 0.0494 | 0.3925 | 2.692e+01 | 3.201e-08 | 1.354e-08 | 4.183e-07 | 4.639e-07 | 1.9774 | 9.9127 | 9.9127 | 2171 |
| E09-T9f-long | E09-T9f-long s0 | peakon1T8 | 0.0185 | 0.2192 | 1.825e+00 | 1.060e-07 | 4.185e-09 | 2.256e-07 | 3.358e-07 | 0.9962 | 7.9660 | 7.9660 | 2147 |
| E09-T9f-long | E09-T9f-long s1 | peakon1T8 | 0.0226 | 0.2730 | 6.166e+00 | 1.196e-07 | 1.001e-08 | 1.833e-07 | 3.129e-07 | 0.9962 | 7.9564 | 7.9564 | 2158 |
| E09-T9f-long | E09-T9f-long s2 | peakon1T8 | 0.0270 | 0.2815 | 1.670e+00 | 2.902e-07 | 2.817e-08 | 4.170e-07 | 7.354e-07 | 0.9939 | 7.9456 | 7.9456 | 2149 |

### one peak: time-resolved measures

| group | run_name | err_t1 | err_t2 | err_t3 | err_t4 | err_t5 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exact | reference | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.774e-08 | 1.682e-10 | 105.4791 | 1.0000 | 0.0013 | 0.0001 | 0.0000 |
| exact-p2h | reference | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 3.505e-07 | 5.903e-09 | 59.3737 | 1.0000 | 0.0016 | 0.0002 | 0.0000 |
| exact-T8 | reference | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 4.758e-08 | 2.947e-10 | 161.4574 | 1.0000 | 0.0015 | 0.0002 | -0.0000 |
| E07-p1-soft | E07-p1-soft s0 | 0.0026 | 0.0052 | 0.0090 | 0.0134 | 0.0186 | 2.067e-07 | 2.126e-07 | 0.9724 | 1.0009 | 0.0094 | 0.0018 | 0.0029 |
| E07-p1-soft | E07-p1-soft s1 | 0.0023 | 0.0045 | 0.0088 | 0.0145 | 0.0221 | 2.217e-07 | 2.286e-07 | 0.9697 | 0.9996 | 0.0150 | 0.0004 | 0.0061 |
| E07-p1-soft | E07-p1-soft s2 | 0.0037 | 0.0081 | 0.0137 | 0.0203 | 0.0282 | 2.324e-07 | 2.385e-07 | 0.9745 | 1.0009 | 0.0154 | 0.0002 | 0.0049 |
| E09-T9e-p2h | E09-T9e-p2h s0 | 0.0183 | 0.0391 | 0.0633 | 0.0906 | 0.1192 | 6.658e-07 | 6.696e-07 | 0.9943 | 0.9836 | 0.0189 | 0.0010 | 0.0300 |
| E09-T9e-p2h | E09-T9e-p2h s1 | 0.0151 | 0.0313 | 0.0497 | 0.0700 | 0.0906 | 4.469e-07 | 4.520e-07 | 0.9888 | 0.9859 | 0.0100 | 0.0031 | 0.0162 |
| E09-T9e-p2h | E09-T9e-p2h s2 | 0.0159 | 0.0318 | 0.0494 | 0.0691 | 0.0900 | 4.197e-07 | 4.183e-07 | 1.0033 | 0.9852 | 0.0111 | 0.0022 | 0.0183 |
| E09-T9f-long | E09-T9f-long s0 | 0.0029 | 0.0049 | 0.0080 | 0.0121 | 0.0172 | 2.149e-07 | 2.256e-07 | 0.9525 | 1.0018 | 0.0217 | 0.0077 | 0.0051 |
| E09-T9f-long | E09-T9f-long s1 | 0.0027 | 0.0044 | 0.0073 | 0.0119 | 0.0185 | 1.762e-07 | 1.833e-07 | 0.9613 | 1.0008 | 0.0326 | 0.0030 | 0.0067 |
| E09-T9f-long | E09-T9f-long s2 | 0.0047 | 0.0087 | 0.0135 | 0.0192 | 0.0260 | 4.127e-07 | 4.170e-07 | 0.9895 | 0.9985 | 0.0242 | 0.0034 | 0.0058 |

### T9c: rel L2 at the start (init_eval) and end (end_eval) of training

| group | run_name | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|
| E09-T9c-warm | E09-T9c-warm s0 | 0.0031 | 0.1610 |
| E09-T9c-warm | E09-T9c-warm s1 | 0.0031 | 0.1489 |
| E09-T9c-warm | E09-T9c-warm s2 | 0.0035 | 0.1504 |
| E07-p2-soft | E07-p2-soft s0 | 1.0237 | 0.2123 |
| E07-p2-soft | E07-p2-soft s1 | 0.9412 | 0.1803 |
| E07-p2-soft | E07-p2-soft s2 | 1.1260 | 0.1878 |

## Plots

![p2_error_vs_time](p2_error_vs_time.png)

![p2_energy](p2_energy.png)

![p2_residual_vs_time](p2_residual_vs_time.png)

![p2_positions](p2_positions.png)

![p2_heights](p2_heights.png)

![p1_error_vs_time](p1_error_vs_time.png)

![p1_energy](p1_energy.png)

![p1_residual_vs_time](p1_residual_vs_time.png)

![p1_trajectories](p1_trajectories.png)

![t9c_rel_l2_vs_step](t9c_rel_l2_vs_step.png)

![train_curves](train_curves.png)

## Run folders used

- `reference`: `nan`
- `E03-T6-soft s0`: `runs/failure_study/2026-10-27_13-25-03_mlp_peakon2_s0`
- `E03-T6-soft s1`: `runs/failure_study/2026-10-27_13-28-38_mlp_peakon2_s1`
- `E03-T6-soft s2`: `runs/failure_study/2026-10-27_13-33-08_mlp_peakon2_s2`
- `E07-p2-soft s0`: `runs/failure_study/2026-10-29_11-48-44_mlp_peakon2_s0`
- `E07-p2-soft s1`: `runs/failure_study/2026-10-29_14-26-59_mlp_peakon2_s1`
- `E07-p2-soft s2`: `runs/failure_study/2026-10-29_17-01-13_mlp_peakon2_s2`
- `peakon2_field s0`: `runs/holden_raynaud/2026-09-26_13-45-30_mlp_peakon2_s0`
- `peakon2_field s1`: `runs/holden_raynaud/2026-09-26_14-02-57_mlp_peakon2_s1`
- `peakon2_field s2`: `runs/holden_raynaud/2026-09-26_14-20-25_mlp_peakon2_s2`
- `peakon2_field s3`: `runs/holden_raynaud/2026-09-26_14-37-52_mlp_peakon2_s3`
- `peakon2_field s4`: `runs/holden_raynaud/2026-09-26_14-55-41_mlp_peakon2_s4`
- `E08-p2 j0`: `runs/failure_study/2026-10-30_02-51-34_mlp_peakon2_s0`
- `E08-p2 j1`: `runs/failure_study/2026-10-30_04-02-31_mlp_peakon2_s1`
- `E08-p2 j2`: `runs/failure_study/2026-10-30_05-42-29_mlp_peakon2_s2`
- `E09-T9c-warm s0`: `runs/failure_study/2026-11-02_12-47-08_mlp_peakon2_s0`
- `E09-T9c-warm s1`: `runs/failure_study/2026-11-02_15-11-10_mlp_peakon2_s1`
- `E09-T9c-warm s2`: `runs/failure_study/2026-11-02_18-17-53_mlp_peakon2_s2`
- `E09-T9d-sep s0`: `runs/failure_study/2026-11-02_13-23-40_mlp_peakon2sep_s0`
- `E09-T9d-sep s1`: `runs/failure_study/2026-11-02_15-51-29_mlp_peakon2sep_s1`
- `E09-T9d-sep s2`: `runs/failure_study/2026-11-02_18-54-10_mlp_peakon2sep_s2`
- `E07-p1-soft s0`: `runs/failure_study/2026-10-29_11-11-41_mlp_peakon1_s0`
- `E07-p1-soft s1`: `runs/failure_study/2026-10-29_13-50-56_mlp_peakon1_s1`
- `E07-p1-soft s2`: `runs/failure_study/2026-10-29_16-13-10_mlp_peakon1_s2`
- `E09-T9e-p2h s0`: `runs/failure_study/2026-11-02_13-59-02_mlp_peakon1p2_s0`
- `E09-T9e-p2h s1`: `runs/failure_study/2026-11-02_16-58-07_mlp_peakon1p2_s1`
- `E09-T9e-p2h s2`: `runs/failure_study/2026-11-02_19-29-52_mlp_peakon1p2_s2`
- `E09-T9f-long s0`: `runs/failure_study/2026-11-02_14-35-13_mlp_peakon1T8_s0`
- `E09-T9f-long s1`: `runs/failure_study/2026-11-02_17-41-43_mlp_peakon1T8_s1`
- `E09-T9f-long s2`: `runs/failure_study/2026-11-02_20-06-16_mlp_peakon1T8_s2`
