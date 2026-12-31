# D2 results

| id | result |
|---|---|
| D2a | PASS |

## Predictions

### D2a: Eq. (4) holds on every trained network at every time (a mathematical identity, so this is a check of the code, not a hypothesis). `leak_bound_ratio_max`, threshold: all $\leq 1$

| group | run_name | leak_bound_ratio_max | met |
|---|---|---|---|
| E12b-u-p1h | E12b-u-p1h s0 | 0.3360 | yes |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0920 | yes |
| E12b-u-p1h | E12b-u-p1h s2 | 0.2357 | yes |
| E15-erate01-p1h | E15-erate01-p1h s0 | 0.0440 | yes |
| E15-erate01-p1h | E15-erate01-p1h s1 | 0.0265 | yes |
| E15-erate01-p1h | E15-erate01-p1h s2 | 0.0505 | yes |
| E12-u-p2 | E12-u-p2 s0 | 0.6686 | yes |
| E12-u-p2 | E12-u-p2 s1 | 0.6606 | yes |
| E12-u-p2 | E12-u-p2 s2 | 0.5891 | yes |
| E14-erate01 | E14-erate01 s0 | 0.1933 | yes |
| E14-erate01 | E14-erate01 s1 | 0.0889 | yes |
| E14-erate01 | E14-erate01 s2 | 0.0836 | yes |
| E14-erate1 | E14-erate1 s0 | 0.0455 | yes |
| E14-erate1 | E14-erate1 s1 | 0.0270 | yes |
| E14-erate1 | E14-erate1 s2 | 0.0288 | yes |
| E15-u-p3 | E15-u-p3 s0 | 0.6355 | yes |
| E15-u-p3 | E15-u-p3 s1 | 0.5532 | yes |
| E15-u-p3 | E15-u-p3 s2 | 0.5401 | yes |
| E15-erate01-p3 | E15-erate01-p3 s0 | 0.1022 | yes |
| E15-erate01-p3 | E15-erate01-p3 s1 | 0.2267 | yes |
| E15-erate01-p3 | E15-erate01-p3 s2 | 0.1641 | yes |

threshold: `leak_bound_ratio_max` $\leq$ 1 for every row

**PASS**

## Tables

### Eq. (4) as energy drift over [0, T]: drift_allowed = (integral of ||2m|| ||R|| dt) / E(0), the most the bound permits; drift_leak = (integral of |2 int m R| dt) / E(0); dE_rel = |E(T) - E(0)| / E(0)

| case_id | group | run_name | rel_l2_u | drift_allowed | drift_leak | dE_rel |
|---|---|---|---|---|---|---|
| peakon1p2 | E12b-u-p1h | E12b-u-p1h s0 | 0.0399 | 0.077 | 0.0207 | 0.0206 |
| peakon1p2 | E12b-u-p1h | E12b-u-p1h s1 | 0.0264 | 0.089 | 0.0061 | 0.0059 |
| peakon1p2 | E12b-u-p1h | E12b-u-p1h s2 | 0.0252 | 0.070 | 0.0120 | 0.0119 |
| peakon1p2 | E15-erate01-p1h | E15-erate01-p1h s0 | 0.0231 | 0.074 | 0.0013 | 0.0013 |
| peakon1p2 | E15-erate01-p1h | E15-erate01-p1h s1 | 0.0261 | 0.076 | 0.0009 | 0.0010 |
| peakon1p2 | E15-erate01-p1h | E15-erate01-p1h s2 | 0.0247 | 0.070 | 0.0016 | 0.0008 |
| peakon2 | E12-u-p2 | E12-u-p2 s0 | 0.1492 | 0.208 | 0.0685 | 0.0683 |
| peakon2 | E12-u-p2 | E12-u-p2 s1 | 0.1587 | 0.203 | 0.0785 | 0.0784 |
| peakon2 | E12-u-p2 | E12-u-p2 s2 | 0.1425 | 0.186 | 0.0655 | 0.0654 |
| peakon2 | E14-erate01 | E14-erate01 s0 | 0.0504 | 0.233 | 0.0077 | 0.0053 |
| peakon2 | E14-erate01 | E14-erate01 s1 | 0.0528 | 0.229 | 0.0075 | 0.0055 |
| peakon2 | E14-erate01 | E14-erate01 s2 | 0.0440 | 0.202 | 0.0061 | 0.0050 |
| peakon2 | E14-erate1 | E14-erate1 s0 | 0.0473 | 0.227 | 0.0029 | 0.0015 |
| peakon2 | E14-erate1 | E14-erate1 s1 | 0.0481 | 0.249 | 0.0026 | 0.0016 |
| peakon2 | E14-erate1 | E14-erate1 s2 | 0.0460 | 0.223 | 0.0029 | 0.0011 |
| peakon3 | E15-u-p3 | E15-u-p3 s0 | 0.1631 | 0.247 | 0.0947 | 0.0947 |
| peakon3 | E15-u-p3 | E15-u-p3 s1 | 0.1754 | 0.259 | 0.1008 | 0.1009 |
| peakon3 | E15-u-p3 | E15-u-p3 s2 | 0.1498 | 0.216 | 0.0819 | 0.0818 |
| peakon3 | E15-erate01-p3 | E15-erate01-p3 s0 | 0.0557 | 0.295 | 0.0135 | 0.0136 |
| peakon3 | E15-erate01-p3 | E15-erate01-p3 s1 | 0.0607 | 0.296 | 0.0117 | 0.0088 |
| peakon3 | E15-erate01-p3 | E15-erate01-p3 s2 | 0.0529 | 0.269 | 0.0114 | 0.0106 |

### the two factors of Eq. (4) and the share of the bound used (time means over 161 times on [0, T])

| case_id | group | run_name | norm_2m_mean | norm_R_mean | leak_bound_mean | abs_leak_mean | leak_bound_ratio_mean | leak_bound_ratio_max |
|---|---|---|---|---|---|---|---|---|
| peakon1p2 | E12b-u-p1h | E12b-u-p1h s0 | 36.99 | 0.0033 | 0.1223 | 0.0328 | 0.279 | 0.336 |
| peakon1p2 | E12b-u-p1h | E12b-u-p1h s1 | 39.80 | 0.0036 | 0.1418 | 0.0097 | 0.070 | 0.092 |
| peakon1p2 | E12b-u-p1h | E12b-u-p1h s2 | 41.61 | 0.0027 | 0.1122 | 0.0192 | 0.172 | 0.236 |
| peakon1p2 | E15-erate01-p1h | E15-erate01-p1h s0 | 37.77 | 0.0031 | 0.1180 | 0.0021 | 0.017 | 0.044 |
| peakon1p2 | E15-erate01-p1h | E15-erate01-p1h s1 | 37.41 | 0.0032 | 0.1208 | 0.0015 | 0.012 | 0.027 |
| peakon1p2 | E15-erate01-p1h | E15-erate01-p1h s2 | 37.26 | 0.0030 | 0.1108 | 0.0026 | 0.024 | 0.051 |
| peakon2 | E12-u-p2 | E12-u-p2 s0 | 21.99 | 0.0102 | 0.2217 | 0.0725 | 0.312 | 0.669 |
| peakon2 | E12-u-p2 | E12-u-p2 s1 | 21.48 | 0.0102 | 0.2176 | 0.0842 | 0.371 | 0.661 |
| peakon2 | E12-u-p2 | E12-u-p2 s2 | 23.16 | 0.0088 | 0.1991 | 0.0696 | 0.337 | 0.589 |
| peakon2 | E14-erate01 | E14-erate01 s0 | 23.10 | 0.0109 | 0.2488 | 0.0082 | 0.034 | 0.193 |
| peakon2 | E14-erate01 | E14-erate01 s1 | 21.67 | 0.0114 | 0.2439 | 0.0080 | 0.033 | 0.089 |
| peakon2 | E14-erate01 | E14-erate01 s2 | 24.80 | 0.0090 | 0.2157 | 0.0065 | 0.028 | 0.084 |
| peakon2 | E14-erate1 | E14-erate1 s0 | 23.14 | 0.0106 | 0.2417 | 0.0031 | 0.012 | 0.046 |
| peakon2 | E14-erate1 | E14-erate1 s1 | 22.47 | 0.0119 | 0.2648 | 0.0028 | 0.010 | 0.027 |
| peakon2 | E14-erate1 | E14-erate1 s2 | 23.76 | 0.0104 | 0.2380 | 0.0031 | 0.012 | 0.029 |
| peakon3 | E15-u-p3 | E15-u-p3 s0 | 20.52 | 0.0165 | 0.3384 | 0.1295 | 0.369 | 0.636 |
| peakon3 | E15-u-p3 | E15-u-p3 s1 | 20.04 | 0.0176 | 0.3542 | 0.1373 | 0.366 | 0.553 |
| peakon3 | E15-u-p3 | E15-u-p3 s2 | 21.00 | 0.0139 | 0.2962 | 0.1117 | 0.361 | 0.540 |
| peakon3 | E15-erate01-p3 | E15-erate01-p3 s0 | 22.67 | 0.0174 | 0.4042 | 0.0184 | 0.046 | 0.102 |
| peakon3 | E15-erate01-p3 | E15-erate01-p3 s1 | 22.14 | 0.0180 | 0.4046 | 0.0158 | 0.042 | 0.227 |
| peakon3 | E15-erate01-p3 | E15-erate01-p3 s2 | 24.46 | 0.0150 | 0.3675 | 0.0156 | 0.043 | 0.164 |

## Plots

![d2_p1_bound_ratio](d2_p1_bound_ratio.png)

![d2_p2_bound_ratio](d2_p2_bound_ratio.png)

![d2_p3_bound_ratio](d2_p3_bound_ratio.png)

## Run folders used

- `E12b-u-p1h s0`: `runs/failure_study/2026-11-10_16-06-03_mlp_peakon1p2_s0`
- `E12b-u-p1h s1`: `runs/failure_study/2026-11-10_18-14-59_mlp_peakon1p2_s1`
- `E12b-u-p1h s2`: `runs/failure_study/2026-11-10_19-43-16_mlp_peakon1p2_s2`
- `E15-erate01-p1h s0`: `runs/failure_study/2026-11-11_17-54-07_mlp_peakon1p2_s0`
- `E15-erate01-p1h s1`: `runs/failure_study/2026-11-11_20-29-15_mlp_peakon1p2_s1`
- `E15-erate01-p1h s2`: `runs/failure_study/2026-11-11_21-30-00_mlp_peakon1p2_s2`
- `E12-u-p2 s0`: `runs/failure_study/2026-11-10_10-48-19_mlp_peakon2_s0`
- `E12-u-p2 s1`: `runs/failure_study/2026-11-10_12-29-04_mlp_peakon2_s1`
- `E12-u-p2 s2`: `runs/failure_study/2026-11-10_13-56-57_mlp_peakon2_s2`
- `E14-erate01 s0`: `runs/failure_study/2026-11-11_10-09-25_mlp_peakon2_s0`
- `E14-erate01 s1`: `runs/failure_study/2026-11-11_12-11-38_mlp_peakon2_s1`
- `E14-erate01 s2`: `runs/failure_study/2026-11-11_15-07-47_mlp_peakon2_s2`
- `E14-erate1 s0`: `runs/failure_study/2026-11-11_11-01-59_mlp_peakon2_s0`
- `E14-erate1 s1`: `runs/failure_study/2026-11-11_12-42-42_mlp_peakon2_s1`
- `E14-erate1 s2`: `runs/failure_study/2026-11-11_15-46-54_mlp_peakon2_s2`
- `E15-u-p3 s0`: `runs/failure_study/2026-11-11_17-25-12_mlp_peakon3_s0`
- `E15-u-p3 s1`: `runs/failure_study/2026-11-11_20-06-44_mlp_peakon3_s1`
- `E15-u-p3 s2`: `runs/failure_study/2026-11-24_11-19-21_mlp_peakon3_s2`
- `E15-erate01-p3 s0`: `runs/failure_study/2026-11-11_16-54-11_mlp_peakon3_s0`
- `E15-erate01-p3 s1`: `runs/failure_study/2026-11-11_19-35-59_mlp_peakon3_s1`
- `E15-erate01-p3 s2`: `runs/failure_study/2026-11-24_10-47-03_mlp_peakon3_s2`
