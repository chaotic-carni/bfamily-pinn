# E07 results

| id | result |
|---|---|
| P13a | PASS |
| P13b | PASS |
| P13c | PASS |
| P13d | FAIL |
| P13e | PASS |
| P13f | PASS |
| P13g | PASS |

## Predictions

### P13a: The nonlocal loss rejects the frozen answers. Compare (hard): mean `ch_nonlocal` of the frozen hard baselines vs the near-true hard fits, 1 and 2 peaks, threshold: frozen $\geq 100\times$ near-true, both cases

| case | group | run_name | ch_nonlocal | ch_bc | total | rel_l2_u |
|---|---|---|---|---|---|---|
| p1 | near-true | E01-T2-hard s0 | 1.209e-04 | 8.659e-08 | 1.210e-04 | 0.0030 |
| p1 | near-true | E01-T2-hard s1 | 1.321e-04 | 1.134e-07 | 1.322e-04 | 0.0035 |
| p1 | near-true | E01-T2-hard s2 | 1.234e-04 | 7.596e-08 | 1.235e-04 | 0.0032 |
| p1 | frozen | peakon1_field_hard s0 | 4.758e-02 | 7.555e-09 | 4.758e-02 | 1.1035 |
| p1 | frozen | peakon1_field_hard s1 | 4.757e-02 | 9.370e-09 | 4.757e-02 | 1.1033 |
| p1 | frozen | peakon1_field_hard s2 | 4.758e-02 | 6.768e-09 | 4.758e-02 | 1.1034 |
| p1 | frozen | peakon1_field_hard s3 | 4.758e-02 | 7.776e-09 | 4.758e-02 | 1.1033 |
| p1 | frozen | peakon1_field_hard s4 | 4.758e-02 | 5.833e-09 | 4.758e-02 | 1.1034 |
| p2 | near-true | E03-T6-hard s0 | 7.256e-04 | 2.564e-07 | 7.258e-04 | 0.0063 |
| p2 | near-true | E03-T6-hard s1 | 7.586e-04 | 2.956e-07 | 7.589e-04 | 0.0056 |
| p2 | near-true | E03-T6-hard s2 | 7.375e-04 | 1.671e-07 | 7.376e-04 | 0.0064 |
| p2 | frozen | peakon2_field_hard s0 | 4.930e-01 | 2.855e-08 | 4.930e-01 | 1.2560 |
| p2 | frozen | peakon2_field_hard s1 | 4.930e-01 | 3.013e-08 | 4.930e-01 | 1.2559 |
| p2 | frozen | peakon2_field_hard s2 | 4.930e-01 | 2.360e-08 | 4.930e-01 | 1.2560 |
| p2 | frozen | peakon2_field_hard s3 | 4.930e-01 | 2.876e-08 | 4.930e-01 | 1.2558 |
| p2 | frozen | peakon2_field_hard s4 | 4.930e-01 | 2.691e-08 | 4.930e-01 | 1.2559 |

all of:

- `mean_ratio_ge`: PASS; mean of `ch_nonlocal` over `case == "p1" and group == "frozen"` $\geq$ 100 $\times$ mean over `case == "p1" and group == "near-true"`

mean over `case == "p1" and group == "frozen"`: 4.758e-02 (n=5); mean over `case == "p1" and group == "near-true"`: 1.255e-04 (n=3); ratio 3.792e+02

- `mean_ratio_ge`: PASS; mean of `ch_nonlocal` over `case == "p2" and group == "frozen"` $\geq$ 100 $\times$ mean over `case == "p2" and group == "near-true"`

mean over `case == "p2" and group == "frozen"`: 4.930e-01 (n=5); mean over `case == "p2" and group == "near-true"`: 7.406e-04 (n=3); ratio 6.657e+02

**PASS**

### P13b: The nonlocal loss prefers the truth over the merged two-peak answer. Compare (soft, 2 peaks): mean `ch_nonlocal` of the soft baselines vs the near-true fits, threshold: baselines $\geq 5\times$ near-true

| group | run_name | ch_nonlocal | ch_ic | ch_bc | total | rel_l2_u |
|---|---|---|---|---|---|---|
| near-true | E03-T6-soft s0 | 5.074e-05 | 1.513e-06 | 2.430e-08 | 5.228e-05 | 0.0031 |
| near-true | E03-T6-soft s1 | 6.741e-05 | 3.466e-06 | 1.943e-08 | 7.090e-05 | 0.0031 |
| near-true | E03-T6-soft s2 | 7.077e-05 | 3.605e-06 | 4.385e-08 | 7.442e-05 | 0.0035 |
| baseline | peakon2_field s0 | 7.037e-04 | 3.029e-04 | 3.910e-07 | 1.007e-03 | 0.6758 |
| baseline | peakon2_field s1 | 1.315e-03 | 2.664e-04 | 7.716e-07 | 1.582e-03 | 0.6728 |
| baseline | peakon2_field s2 | 6.594e-04 | 2.378e-04 | 3.005e-07 | 8.975e-04 | 0.6851 |
| baseline | peakon2_field s3 | 1.407e-03 | 1.747e-04 | 3.939e-07 | 1.582e-03 | 0.6851 |
| baseline | peakon2_field s4 | 6.679e-04 | 2.064e-04 | 4.803e-07 | 8.747e-04 | 0.6572 |

threshold: mean of `ch_nonlocal` over `group == "baseline"` $\geq$ 5 $\times$ mean over `group == "near-true"`

mean over `group == "baseline"`: 9.506e-04 (n=5); mean over `group == "near-true"`: 6.297e-05 (n=3); ratio 1.510e+01

**PASS**

### P13c: Hard IC no longer freezes one peak. `E07-p1-hard` $\hat q(T)$ and final `rel_l2_u`, threshold: all 3 $|\hat q(T)-5|<0.25$ and `rel_l2_u` $<0.3$

| group | run_name | q_T | dq | rel_l2_u |
|---|---|---|---|---|
| E07-p1-hard | E07-p1-hard s0 | 4.8153 | 0.1847 | 0.1010 |
| E07-p1-hard | E07-p1-hard s1 | 4.8163 | 0.1837 | 0.1010 |
| E07-p1-hard | E07-p1-hard s2 | 4.8132 | 0.1868 | 0.1052 |

all of:

- `all_lt`: PASS; `dq` < 0.25 for every row

- `all_lt`: PASS; `rel_l2_u` < 0.3 for every row

**PASS**

### P13d: Hard IC no longer freezes two peaks. `E07-p2-hard` final `rel_l2_u` and global peak position at $T$ (`peak_pos_T`), threshold: all 3 `rel_l2_u` $<0.5$ and $|$`peak_pos_T`$-16.65|<1$

| group | run_name | rel_l2_u | peak_pos_T | dpos |
|---|---|---|---|---|
| E07-p2-hard | E07-p2-hard s0 | 0.9103 | 8.0823 | 8.5677 |
| E07-p2-hard | E07-p2-hard s1 | 0.9594 | 8.2864 | 8.3636 |
| E07-p2-hard | E07-p2-hard s2 | 0.9866 | 2.7498 | 13.9002 |

all of:

- `all_lt`: FAIL; `rel_l2_u` < 0.5 for every row

- `all_lt`: FAIL; `dpos` < 1 for every row

**FAIL**

### P13e: Soft IC, one peak, beats every strong-form baseline. `E07-p1-soft` final `rel_l2_u` and $\hat h(0)$, threshold: all 3 `rel_l2_u` $<0.094$ (the best strong-form baseline) and $\hat h(0)>0.955$

| group | run_name | rel_l2_u | h_0 |
|---|---|---|---|
| E07-p1-soft | E07-p1-soft s0 | 0.0095 | 0.9962 |
| E07-p1-soft | E07-p1-soft s1 | 0.0103 | 0.9958 |
| E07-p1-soft | E07-p1-soft s2 | 0.0144 | 0.9963 |

all of:

- `all_lt`: PASS; `rel_l2_u` < 0.094 for every row

- `all_gt`: PASS; `h_0` > 0.955 for every row

**PASS**

### P13f: Soft IC, two peaks, is far better and does not merge. `E07-p2-soft` final `rel_l2_u` and `frac_missing` $=$ `n_missing` / `n_times` over $t\in[1,7]$, threshold: all 3 `rel_l2_u` $<0.5$ and `frac_missing` $<0.5$

| group | run_name | rel_l2_u | n_missing | n_times | frac_missing |
|---|---|---|---|---|---|
| E07-p2-soft | E07-p2-soft s0 | 0.2123 | 73 | 301 | 0.2425 |
| E07-p2-soft | E07-p2-soft s1 | 0.1803 | 53 | 301 | 0.1761 |
| E07-p2-soft | E07-p2-soft s2 | 0.1878 | 38 | 301 | 0.1262 |

all of:

- `all_lt`: PASS; `rel_l2_u` < 0.5 for every row

- `all_lt`: PASS; `frac_missing` < 0.5 for every row

**PASS**

### P13g: Energy holds better than in the strong-form baselines. Max relative drift of $E$ (`E_drift`), all `E07-*-soft` runs, threshold: all $<0.1$

| group | run_name | E_drift | E0_rel | M_drift | met |
|---|---|---|---|---|---|
| E07-p1-soft | E07-p1-soft s0 | 0.0094 | 1.0009 | 0.0018 | yes |
| E07-p1-soft | E07-p1-soft s1 | 0.0150 | 0.9996 | 0.0004 | yes |
| E07-p1-soft | E07-p1-soft s2 | 0.0154 | 1.0009 | 0.0002 | yes |
| E07-p2-soft | E07-p2-soft s0 | 0.0872 | 0.9759 | 0.0046 | yes |
| E07-p2-soft | E07-p2-soft s1 | 0.0694 | 0.9780 | 0.0059 | yes |
| E07-p2-soft | E07-p2-soft s2 | 0.0741 | 0.9785 | 0.0040 | yes |

threshold: `E_drift` < 0.1 for every row

**PASS**

## Tables

### one peak, soft IC (case peakon1_field_nl, 201 times), E07 next to the strong-form baselines; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | loss_form | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | h_0 | q_T | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E07-p1-soft | E07-p1-soft s0 | nonlocal | 0.0095 | 0.1685 | 2.978e+00 | 2.978e+00 | 1.113e-07 | 3.189e-08 | 2.126e-07 | 3.558e-07 | 0.9962 | 4.9780 | 4.9780 | 1.0009 | 0.0094 | 0.0018 | 2214 |
| E07-p1-soft | E07-p1-soft s1 | nonlocal | 0.0103 | 0.1806 | 4.863e+00 | 4.863e+00 | 1.339e-07 | 2.163e-08 | 2.286e-07 | 3.841e-07 | 0.9958 | 4.9791 | 4.9791 | 0.9996 | 0.0150 | 0.0004 | 2155 |
| E07-p1-soft | E07-p1-soft s2 | nonlocal | 0.0144 | 0.1966 | 2.175e+00 | 2.175e+00 | 8.243e-08 | 6.496e-09 | 2.385e-07 | 3.274e-07 | 0.9963 | 4.9707 | 4.9707 | 1.0009 | 0.0154 | 0.0002 | 2868 |
| old-p1 | peakon1_field s0 | strong | 0.1256 | 0.5941 | 1.499e-05 | 3.475e-06 | 1.140e-05 | 1.130e-07 | 8.420e-07 | 1.236e-05 | 0.9506 | 4.7827 | 4.7827 | 0.9205 | 0.0246 | 0.0255 | 1045 |
| old-p1 | peakon1_field s1 | strong | 0.1185 | 0.5633 | 2.167e-05 | 6.728e-06 | 1.484e-05 | 1.110e-07 | 1.338e-06 | 1.628e-05 | 0.9457 | 4.7785 | 4.7785 | 0.9137 | 0.0330 | 0.0109 | 1047 |
| old-p1 | peakon1_field s2 | strong | 0.0961 | 0.4981 | 2.140e-05 | 6.739e-06 | 1.465e-05 | 1.483e-08 | 1.621e-06 | 1.628e-05 | 0.9479 | 4.8258 | 4.8258 | 0.9155 | 0.0008 | 0.0272 | 1044 |
| old-p1 | peakon1_field s3 | strong | 0.1136 | 0.5298 | 2.946e-05 | 8.691e-06 | 2.073e-05 | 4.332e-08 | 2.152e-06 | 2.292e-05 | 0.9381 | 4.8006 | 4.8006 | 0.9010 | 0.0086 | 0.0413 | 1015 |
| old-p1 | peakon1_field s4 | strong | 0.0944 | 0.4992 | 2.281e-05 | 8.390e-06 | 1.439e-05 | 3.195e-08 | 1.569e-06 | 1.599e-05 | 0.9545 | 4.8279 | 4.8279 | 0.9257 | 0.0208 | 0.0149 | 1034 |

### two peaks, soft IC (case peakon2_field_nl, 401 times); nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | loss_form | rel_l2_u | h1_rel_max | total | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | n_missing | n_times | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E07-p2-soft | E07-p2-soft s0 | nonlocal | 0.2123 | 0.8544 | 1.920e+00 | 1.920e+00 | 1.899e-07 | 8.255e-09 | 3.344e-06 | 3.543e-06 | 73 | 301 | 16.1332 | 0.9759 | 0.0872 | 0.0046 | 2114 |
| E07-p2-soft | E07-p2-soft s1 | nonlocal | 0.1803 | 0.7924 | 4.827e+00 | 4.827e+00 | 2.024e-07 | 5.843e-09 | 3.159e-06 | 3.368e-06 | 53 | 301 | 16.2296 | 0.9780 | 0.0694 | 0.0059 | 2128 |
| E07-p2-soft | E07-p2-soft s2 | nonlocal | 0.1878 | 0.8078 | 1.440e+00 | 1.440e+00 | 1.817e-07 | 5.574e-09 | 3.153e-06 | 3.340e-06 | 38 | 301 | 16.2100 | 0.9785 | 0.0741 | 0.0040 | 2627 |
| old-p2 | peakon2_field s0 | strong | 0.6758 | 1.1797 | 7.034e-04 | 4.000e-04 | 3.029e-04 | 3.910e-07 | 7.037e-04 | 1.007e-03 | 301 | 301 | 13.8017 | 0.8940 | 0.3549 | 0.1317 | 1040 |
| old-p2 | peakon2_field s1 | strong | 0.6728 | 1.1771 | 5.871e-04 | 3.199e-04 | 2.664e-04 | 7.716e-07 | 1.315e-03 | 1.582e-03 | 301 | 301 | 13.7756 | 0.9214 | 0.4441 | 0.1421 | 1040 |
| old-p2 | peakon2_field s2 | strong | 0.6851 | 1.1853 | 5.735e-04 | 3.354e-04 | 2.378e-04 | 3.005e-07 | 6.594e-04 | 8.975e-04 | 301 | 301 | 13.6482 | 0.9071 | 0.3930 | 0.0715 | 1039 |
| old-p2 | peakon2_field s3 | strong | 0.6851 | 1.1923 | 4.074e-04 | 2.323e-04 | 1.747e-04 | 3.939e-07 | 1.407e-03 | 1.582e-03 | 294 | 301 | 13.9927 | 0.9362 | 0.4799 | 0.1405 | 1060 |
| old-p2 | peakon2_field s4 | strong | 0.6572 | 1.1782 | 4.762e-04 | 2.693e-04 | 2.064e-04 | 4.803e-07 | 6.679e-04 | 8.747e-04 | 301 | 301 | 13.8817 | 0.9536 | 0.4180 | 0.0803 | 1017 |

### one peak, hard IC (case peakon1_field_nl_hard, 201 times); nl_total = ch_nonlocal + ch_bc

| group | run_name | loss_form | rel_l2_u | h1_rel_max | total | ch_pde | ch_bc | ch_nonlocal | nl_total | h_0 | q_T | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E07-p1-hard | E07-p1-hard s0 | nonlocal | 0.1010 | 0.5370 | 1.587e+05 | 1.587e+05 | 5.902e-09 | 4.779e-07 | 4.838e-07 | 1.0000 | 4.8153 | 4.8153 | 1.0000 | 0.0754 | 0.0079 | 2393 |
| E07-p1-hard | E07-p1-hard s1 | nonlocal | 0.1010 | 0.5420 | 1.760e+05 | 1.760e+05 | 4.078e-09 | 6.180e-07 | 6.221e-07 | 1.0000 | 4.8163 | 4.8163 | 1.0000 | 0.0714 | 0.0100 | 2139 |
| E07-p1-hard | E07-p1-hard s2 | nonlocal | 0.1052 | 0.5506 | 5.646e+04 | 5.646e+04 | 6.512e-09 | 3.112e-07 | 3.178e-07 | 1.0000 | 4.8132 | 4.8132 | 1.0000 | 0.0781 | 0.0086 | 2139 |
| old-p1-hard | peakon1_field_hard s0 | strong | 1.1035 | 1.4096 | 1.069e-08 | 3.134e-09 | 7.555e-09 | 4.758e-02 | 4.758e-02 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0001 | 0.0014 | 989 |
| old-p1-hard | peakon1_field_hard s1 | strong | 1.1033 | 1.4094 | 1.459e-08 | 5.218e-09 | 9.370e-09 | 4.757e-02 | 4.757e-02 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0003 | 0.0007 | 994 |
| old-p1-hard | peakon1_field_hard s2 | strong | 1.1034 | 1.4096 | 9.537e-09 | 2.770e-09 | 6.768e-09 | 4.758e-02 | 4.758e-02 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0001 | 0.0010 | 981 |
| old-p1-hard | peakon1_field_hard s3 | strong | 1.1033 | 1.4094 | 1.016e-08 | 2.386e-09 | 7.776e-09 | 4.758e-02 | 4.758e-02 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0000 | 0.0002 | 992 |
| old-p1-hard | peakon1_field_hard s4 | strong | 1.1034 | 1.4095 | 7.232e-09 | 1.399e-09 | 5.833e-09 | 4.758e-02 | 4.758e-02 | 1.0000 | -0.0000 | -0.0000 | 1.0000 | 0.0000 | 0.0007 | 992 |

### two peaks, hard IC (case peakon2_field_nl_hard, 401 times); nl_total = ch_nonlocal + ch_bc

| group | run_name | loss_form | rel_l2_u | h1_rel_max | total | ch_pde | ch_bc | ch_nonlocal | nl_total | n_missing | n_times | peak_pos_T | E0_rel | E_drift | M_drift | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E07-p2-hard | E07-p2-hard s0 | nonlocal | 0.9103 | 1.0552 | 2.099e+03 | 2.099e+03 | 8.804e-09 | 1.291e-06 | 1.299e-06 | 0 | 301 | 8.0823 | 1.0000 | 0.8722 | 0.5140 | 2791 |
| E07-p2-hard | E07-p2-hard s1 | nonlocal | 0.9594 | 1.0964 | 3.477e+03 | 3.477e+03 | 1.523e-08 | 2.265e-06 | 2.280e-06 | 0 | 301 | 8.2864 | 1.0000 | 0.7775 | 0.4666 | 2079 |
| E07-p2-hard | E07-p2-hard s2 | nonlocal | 0.9866 | 1.0504 | 7.388e+02 | 7.388e+02 | 9.475e-09 | 1.250e-06 | 1.260e-06 | 0 | 301 | 2.7498 | 1.0000 | 0.9512 | 0.8602 | 2079 |
| old-p2-hard | peakon2_field_hard s0 | strong | 1.2560 | 1.4144 | 3.635e-08 | 7.801e-09 | 2.855e-08 | 4.930e-01 | 4.930e-01 | 0 | 301 | 0.0003 | 1.0000 | 0.0002 | 0.0019 | 991 |
| old-p2-hard | peakon2_field_hard s1 | strong | 1.2559 | 1.4142 | 3.987e-08 | 9.734e-09 | 3.013e-08 | 4.930e-01 | 4.930e-01 | 0 | 301 | 0.0003 | 1.0000 | 0.0002 | 0.0008 | 983 |
| old-p2-hard | peakon2_field_hard s2 | strong | 1.2560 | 1.4144 | 3.138e-08 | 7.774e-09 | 2.360e-08 | 4.930e-01 | 4.930e-01 | 0 | 301 | 0.0003 | 1.0000 | 0.0001 | 0.0019 | 990 |
| old-p2-hard | peakon2_field_hard s3 | strong | 1.2558 | 1.4141 | 3.328e-08 | 4.514e-09 | 2.876e-08 | 4.930e-01 | 4.930e-01 | 0 | 301 | 0.0003 | 1.0000 | 0.0001 | 0.0002 | 994 |
| old-p2-hard | peakon2_field_hard s4 | strong | 1.2559 | 1.4143 | 3.172e-08 | 4.812e-09 | 2.691e-08 | 4.930e-01 | 4.930e-01 | 0 | 301 | 0.0003 | 1.0000 | 0.0000 | 0.0014 | 1006 |

### compare (no training): soft cases, loss ch_nonlocal

| case | group | run_name | ch_nonlocal | ch_ic | ch_bc | total | rel_l2_u | peak_pos_T |
|---|---|---|---|---|---|---|---|---|
| p1 | near-true | E01-T2-soft s0 | 7.125e-06 | 1.292e-06 | 1.730e-07 | 8.590e-06 | 0.0036 | 4.9990 |
| p1 | near-true | E01-T2-soft s1 | 1.996e-05 | 3.537e-06 | 1.870e-07 | 2.369e-05 | 0.0066 | 5.0053 |
| p1 | near-true | E01-T2-soft s2 | 3.244e-05 | 6.802e-06 | 3.659e-07 | 3.960e-05 | 0.0093 | 4.9969 |
| p1 | baseline | peakon1_field s0 | 8.420e-07 | 1.140e-05 | 1.130e-07 | 1.236e-05 | 0.1256 | 4.7827 |
| p1 | baseline | peakon1_field s1 | 1.338e-06 | 1.484e-05 | 1.110e-07 | 1.628e-05 | 0.1185 | 4.7785 |
| p1 | baseline | peakon1_field s2 | 1.621e-06 | 1.465e-05 | 1.483e-08 | 1.628e-05 | 0.0961 | 4.8258 |
| p1 | baseline | peakon1_field s3 | 2.152e-06 | 2.073e-05 | 4.332e-08 | 2.292e-05 | 0.1136 | 4.8006 |
| p1 | baseline | peakon1_field s4 | 1.569e-06 | 1.439e-05 | 3.195e-08 | 1.599e-05 | 0.0944 | 4.8279 |
| p2 | near-true | E03-T6-soft s0 | 5.074e-05 | 1.513e-06 | 2.430e-08 | 5.228e-05 | 0.0031 | 16.6492 |
| p2 | near-true | E03-T6-soft s1 | 6.741e-05 | 3.466e-06 | 1.943e-08 | 7.090e-05 | 0.0031 | 16.6508 |
| p2 | near-true | E03-T6-soft s2 | 7.077e-05 | 3.605e-06 | 4.385e-08 | 7.442e-05 | 0.0035 | 16.6508 |
| p2 | baseline | peakon2_field s0 | 7.037e-04 | 3.029e-04 | 3.910e-07 | 1.007e-03 | 0.6758 | 13.8017 |
| p2 | baseline | peakon2_field s1 | 1.315e-03 | 2.664e-04 | 7.716e-07 | 1.582e-03 | 0.6728 | 13.7756 |
| p2 | baseline | peakon2_field s2 | 6.594e-04 | 2.378e-04 | 3.005e-07 | 8.975e-04 | 0.6851 | 13.6482 |
| p2 | baseline | peakon2_field s3 | 1.407e-03 | 1.747e-04 | 3.939e-07 | 1.582e-03 | 0.6851 | 13.9927 |
| p2 | baseline | peakon2_field s4 | 6.679e-04 | 2.064e-04 | 4.803e-07 | 8.747e-04 | 0.6572 | 13.8817 |

### compare (no training): hard cases, loss ch_nonlocal_hard

| case | group | run_name | ch_nonlocal | ch_bc | total | rel_l2_u | peak_pos_T |
|---|---|---|---|---|---|---|---|
| p1 | near-true | E01-T2-hard s0 | 1.209e-04 | 8.659e-08 | 1.210e-04 | 0.0030 | 4.9980 |
| p1 | near-true | E01-T2-hard s1 | 1.321e-04 | 1.134e-07 | 1.322e-04 | 0.0035 | 4.9980 |
| p1 | near-true | E01-T2-hard s2 | 1.234e-04 | 7.596e-08 | 1.235e-04 | 0.0032 | 4.9990 |
| p1 | frozen | peakon1_field_hard s0 | 4.758e-02 | 7.555e-09 | 4.758e-02 | 1.1035 | -0.0000 |
| p1 | frozen | peakon1_field_hard s1 | 4.757e-02 | 9.370e-09 | 4.757e-02 | 1.1033 | -0.0000 |
| p1 | frozen | peakon1_field_hard s2 | 4.758e-02 | 6.768e-09 | 4.758e-02 | 1.1034 | -0.0000 |
| p1 | frozen | peakon1_field_hard s3 | 4.758e-02 | 7.776e-09 | 4.758e-02 | 1.1033 | -0.0000 |
| p1 | frozen | peakon1_field_hard s4 | 4.758e-02 | 5.833e-09 | 4.758e-02 | 1.1034 | -0.0000 |
| p2 | near-true | E03-T6-hard s0 | 7.256e-04 | 2.564e-07 | 7.258e-04 | 0.0063 | 16.6524 |
| p2 | near-true | E03-T6-hard s1 | 7.586e-04 | 2.956e-07 | 7.589e-04 | 0.0056 | 16.6475 |
| p2 | near-true | E03-T6-hard s2 | 7.375e-04 | 1.671e-07 | 7.376e-04 | 0.0064 | 16.6475 |
| p2 | frozen | peakon2_field_hard s0 | 4.930e-01 | 2.855e-08 | 4.930e-01 | 1.2560 | 0.0003 |
| p2 | frozen | peakon2_field_hard s1 | 4.930e-01 | 3.013e-08 | 4.930e-01 | 1.2559 | 0.0003 |
| p2 | frozen | peakon2_field_hard s2 | 4.930e-01 | 2.360e-08 | 4.930e-01 | 1.2560 | 0.0003 |
| p2 | frozen | peakon2_field_hard s3 | 4.930e-01 | 2.876e-08 | 4.930e-01 | 1.2558 | 0.0003 |
| p2 | frozen | peakon2_field_hard s4 | 4.930e-01 | 2.691e-08 | 4.930e-01 | 1.2559 | 0.0003 |

## Plots

![p1_trajectories](p1_trajectories.png)

![p1_hard_trajectories](p1_hard_trajectories.png)

![p2_positions](p2_positions.png)

![p2_heights](p2_heights.png)

![p2_hard_positions](p2_hard_positions.png)

![p2_hard_heights](p2_hard_heights.png)

![p1_energy](p1_energy.png)

![p2_energy](p2_energy.png)

![p1_hard_energy](p1_hard_energy.png)

![p2_hard_energy](p2_hard_energy.png)

![train_curves](train_curves.png)

## Run folders used

- `E01-T2-soft s0`: `runs/failure_study/2026-10-27_09-02-53_mlp_peakon1_s0`
- `E01-T2-soft s1`: `runs/failure_study/2026-10-27_09-06-46_mlp_peakon1_s1`
- `E01-T2-soft s2`: `runs/failure_study/2026-10-27_09-09-30_mlp_peakon1_s2`
- `peakon1_field s0`: `runs/holden_raynaud/2026-09-26_13-45-20_mlp_peakon1_s0`
- `peakon1_field s1`: `runs/holden_raynaud/2026-09-26_14-02-52_mlp_peakon1_s1`
- `peakon1_field s2`: `runs/holden_raynaud/2026-09-26_14-20-26_mlp_peakon1_s2`
- `peakon1_field s3`: `runs/holden_raynaud/2026-09-26_14-37-57_mlp_peakon1_s3`
- `peakon1_field s4`: `runs/holden_raynaud/2026-09-26_14-55-00_mlp_peakon1_s4`
- `E03-T6-soft s0`: `runs/failure_study/2026-10-27_13-25-03_mlp_peakon2_s0`
- `E03-T6-soft s1`: `runs/failure_study/2026-10-27_13-28-38_mlp_peakon2_s1`
- `E03-T6-soft s2`: `runs/failure_study/2026-10-27_13-33-08_mlp_peakon2_s2`
- `peakon2_field s0`: `runs/holden_raynaud/2026-09-26_13-45-30_mlp_peakon2_s0`
- `peakon2_field s1`: `runs/holden_raynaud/2026-09-26_14-02-57_mlp_peakon2_s1`
- `peakon2_field s2`: `runs/holden_raynaud/2026-09-26_14-20-25_mlp_peakon2_s2`
- `peakon2_field s3`: `runs/holden_raynaud/2026-09-26_14-37-52_mlp_peakon2_s3`
- `peakon2_field s4`: `runs/holden_raynaud/2026-09-26_14-55-41_mlp_peakon2_s4`
- `E01-T2-hard s0`: `runs/failure_study/2026-10-27_09-12-20_mlp_peakon1_s0`
- `E01-T2-hard s1`: `runs/failure_study/2026-10-27_09-16-23_mlp_peakon1_s1`
- `E01-T2-hard s2`: `runs/failure_study/2026-10-27_09-19-44_mlp_peakon1_s2`
- `peakon1_field_hard s0`: `runs/holden_raynaud/2026-09-26_15-13-38_mlp_peakon1_s0`
- `peakon1_field_hard s1`: `runs/holden_raynaud/2026-09-26_15-30-15_mlp_peakon1_s1`
- `peakon1_field_hard s2`: `runs/holden_raynaud/2026-09-26_15-46-56_mlp_peakon1_s2`
- `peakon1_field_hard s3`: `runs/holden_raynaud/2026-09-26_16-03-25_mlp_peakon1_s3`
- `peakon1_field_hard s4`: `runs/holden_raynaud/2026-09-26_16-20-04_mlp_peakon1_s4`
- `E03-T6-hard s0`: `runs/failure_study/2026-10-27_13-37-24_mlp_peakon2_s0`
- `E03-T6-hard s1`: `runs/failure_study/2026-10-27_13-41-08_mlp_peakon2_s1`
- `E03-T6-hard s2`: `runs/failure_study/2026-10-27_13-44-58_mlp_peakon2_s2`
- `peakon2_field_hard s0`: `runs/holden_raynaud/2026-09-26_15-13-44_mlp_peakon2_s0`
- `peakon2_field_hard s1`: `runs/holden_raynaud/2026-09-26_15-30-21_mlp_peakon2_s1`
- `peakon2_field_hard s2`: `runs/holden_raynaud/2026-09-26_15-46-52_mlp_peakon2_s2`
- `peakon2_field_hard s3`: `runs/holden_raynaud/2026-09-26_16-03-29_mlp_peakon2_s3`
- `peakon2_field_hard s4`: `runs/holden_raynaud/2026-09-26_16-20-08_mlp_peakon2_s4`
- `E07-p1-soft s0`: `runs/failure_study/2026-10-29_11-11-41_mlp_peakon1_s0`
- `E07-p1-soft s1`: `runs/failure_study/2026-10-29_13-50-56_mlp_peakon1_s1`
- `E07-p1-soft s2`: `runs/failure_study/2026-10-29_16-13-10_mlp_peakon1_s2`
- `E07-p2-soft s0`: `runs/failure_study/2026-10-29_11-48-44_mlp_peakon2_s0`
- `E07-p2-soft s1`: `runs/failure_study/2026-10-29_14-26-59_mlp_peakon2_s1`
- `E07-p2-soft s2`: `runs/failure_study/2026-10-29_17-01-13_mlp_peakon2_s2`
- `E07-p1-hard s0`: `runs/failure_study/2026-10-29_12-24-06_mlp_peakon1_s0`
- `E07-p1-hard s1`: `runs/failure_study/2026-10-29_15-02-35_mlp_peakon1_s1`
- `E07-p1-hard s2`: `runs/failure_study/2026-10-29_17-45-15_mlp_peakon1_s2`
- `E07-p2-hard s0`: `runs/failure_study/2026-10-29_13-04-12_mlp_peakon2_s0`
- `E07-p2-hard s1`: `runs/failure_study/2026-10-29_15-38-23_mlp_peakon2_s1`
- `E07-p2-hard s2`: `runs/failure_study/2026-10-29_18-21-06_mlp_peakon2_s2`
