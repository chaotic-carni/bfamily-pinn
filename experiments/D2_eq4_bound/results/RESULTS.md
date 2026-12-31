# D2 results

| id | result |
|---|---|
| D2a | PASS |

## Predictions

### D2a: Eq. (4) holds on every trained network at every time (a mathematical identity, so this is a check of the code, not a hypothesis). `leak_bound_ratio_max`, threshold: all $\leq 1$

| group | run_name | leak_bound_ratio_max | met |
|---|---|---|---|
| E12-u-p2 | E12-u-p2 s0 | 0.6686 | yes |
| E12-u-p2 | E12-u-p2 s1 | 0.6606 | yes |
| E12-u-p2 | E12-u-p2 s2 | 0.5891 | yes |
| E14-erate01 | E14-erate01 s0 | 0.1933 | yes |
| E14-erate01 | E14-erate01 s1 | 0.0889 | yes |
| E14-erate01 | E14-erate01 s2 | 0.0836 | yes |
| E14-erate1 | E14-erate1 s0 | 0.0455 | yes |
| E14-erate1 | E14-erate1 s1 | 0.0270 | yes |
| E14-erate1 | E14-erate1 s2 | 0.0288 | yes |

threshold: `leak_bound_ratio_max` $\leq$ 1 for every row

**PASS**

## Tables

### Eq. (4) on the two-peak networks (time means over 161 times on [0, T])

| group | run_name | rel_l2_u | dE_rel | norm_2m_mean | norm_R_mean | leak_bound_mean | abs_leak_mean | leak_bound_ratio_mean | leak_bound_ratio_max |
|---|---|---|---|---|---|---|---|---|---|
| E12-u-p2 | E12-u-p2 s0 | 0.1492 | 0.0683 | 21.99 | 0.0102 | 0.2217 | 0.0725 | 0.312 | 0.669 |
| E12-u-p2 | E12-u-p2 s1 | 0.1587 | 0.0784 | 21.48 | 0.0102 | 0.2176 | 0.0842 | 0.371 | 0.661 |
| E12-u-p2 | E12-u-p2 s2 | 0.1425 | 0.0654 | 23.16 | 0.0088 | 0.1991 | 0.0696 | 0.337 | 0.589 |
| E14-erate01 | E14-erate01 s0 | 0.0504 | 0.0053 | 23.10 | 0.0109 | 0.2488 | 0.0082 | 0.034 | 0.193 |
| E14-erate01 | E14-erate01 s1 | 0.0528 | 0.0055 | 21.67 | 0.0114 | 0.2439 | 0.0080 | 0.033 | 0.089 |
| E14-erate01 | E14-erate01 s2 | 0.0440 | 0.0050 | 24.80 | 0.0090 | 0.2157 | 0.0065 | 0.028 | 0.084 |
| E14-erate1 | E14-erate1 s0 | 0.0473 | 0.0015 | 23.14 | 0.0106 | 0.2417 | 0.0031 | 0.012 | 0.046 |
| E14-erate1 | E14-erate1 s1 | 0.0481 | 0.0016 | 22.47 | 0.0119 | 0.2648 | 0.0028 | 0.010 | 0.027 |
| E14-erate1 | E14-erate1 s2 | 0.0460 | 0.0011 | 23.76 | 0.0104 | 0.2380 | 0.0031 | 0.012 | 0.029 |

## Plots

![d2_p2_bound_ratio](d2_p2_bound_ratio.png)

## Run folders used

- `E12-u-p2 s0`: `runs/failure_study/2026-11-10_10-48-19_mlp_peakon2_s0`
- `E12-u-p2 s1`: `runs/failure_study/2026-11-10_12-29-04_mlp_peakon2_s1`
- `E12-u-p2 s2`: `runs/failure_study/2026-11-10_13-56-57_mlp_peakon2_s2`
- `E14-erate01 s0`: `runs/failure_study/2026-11-11_10-09-25_mlp_peakon2_s0`
- `E14-erate01 s1`: `runs/failure_study/2026-11-11_12-11-38_mlp_peakon2_s1`
- `E14-erate01 s2`: `runs/failure_study/2026-11-11_15-07-47_mlp_peakon2_s2`
- `E14-erate1 s0`: `runs/failure_study/2026-11-11_11-01-59_mlp_peakon2_s0`
- `E14-erate1 s1`: `runs/failure_study/2026-11-11_12-42-42_mlp_peakon2_s1`
- `E14-erate1 s2`: `runs/failure_study/2026-11-11_15-46-54_mlp_peakon2_s2`
