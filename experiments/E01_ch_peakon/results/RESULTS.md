# E01 results

| id | result |
|---|---|
| P1a | PASS |
| P1b | PASS |
| P1c | PASS |
| P1d | FAIL |
| P2a | FAIL |
| P2b | PASS |
| P3a | PASS |
| P3b | PASS |

## Predictions

### P1a: `ch_pde` at $\varepsilon=0$, threshold: all $< 10^{-10}$

| c | ch_pde (collocation) | ch_pde (dense grid) |
|---|---|---|
| 0.0 | 1.645e-33 | 1.250e-33 |
| 0.1 | 1.445e-33 | 1.439e-33 |
| 0.2 | 1.630e-33 | 1.449e-33 |
| 0.3 | 1.482e-33 | 1.514e-33 |
| 0.4 | 1.723e-33 | 1.426e-33 |
| 0.5 | 1.591e-33 | 1.447e-33 |
| 0.6 | 1.382e-33 | 1.474e-33 |
| 0.7 | 1.866e-33 | 1.402e-33 |
| 0.8 | 1.447e-33 | 1.425e-33 |
| 0.9 | 1.829e-33 | 1.433e-33 |
| 1.0 | 1.810e-33 | 1.452e-33 |
| 1.1 | 1.083e-33 | 1.466e-33 |
| 1.2 | 1.308e-33 | 1.447e-33 |
| 1.3 | 1.306e-33 | 1.532e-33 |
| 1.4 | 1.682e-33 | 1.273e-33 |
| 1.5 | 1.754e-33 | 1.483e-33 |
| 1.6 | 1.680e-33 | 1.439e-33 |
| 1.7 | 1.424e-33 | 1.504e-33 |
| 1.8 | 1.518e-33 | 1.398e-33 |
| 1.9 | 1.788e-33 | 1.530e-33 |
| 2.0 | 1.663e-33 | 1.450e-33 |

max collocation 1.866e-33, max dense 1.532e-33: **PASS**

### P1b: $\arg\min_c I(c,\varepsilon)$, threshold: within $\pm 0.25$ of 1 for every $\varepsilon>0$

| eps | argmin_c I | min_c I | within ±0.25 |
|---|---|---|---|
| 0.3 | 1.2 | 2.725e-01 | yes |
| 0.1 | 1.1 | 2.681e+00 | yes |
| 0.03 | 1.0 | 1.345e+01 | yes |
| 0.01 | 1.0 | 3.923e+01 | yes |

**PASS**

### P1c: $K_I(\varepsilon)=I(0,\varepsilon)/\min_c I(c,\varepsilon)$, threshold: increases monotonically as $\varepsilon$ goes 0.3 → 0.01

| eps | K_I |
|---|---|
| 0.3 | 3.481e+02 |
| 0.1 | 5.586e+02 |
| 0.03 | 3.340e+03 |
| 0.01 | 2.906e+04 |

**PASS**

### P1d: $K_{col}/K_I$, threshold: $|K_{col}/K_I-1|<0.5$ at $\varepsilon=0.3$ and $>0.5$ at $\varepsilon=0.01$

| eps | K_col | K_I | K_col/K_I | |K_col/K_I - 1| |
|---|---|---|---|---|
| 0.3 | 3.802e+02 | 3.481e+02 | 1.0921 | 0.0921 |
| 0.1 | 6.955e+02 | 5.586e+02 | 1.2450 | 0.2450 |
| 0.03 | 1.223e+03 | 3.340e+03 | 0.3661 | 0.6339 |
| 0.01 | 1.465e+04 | 2.906e+04 | 0.5042 | 0.4958 |

**FAIL**

### P2a: `E01-T2-hard`, threshold: all 3 seeds `rel_l2_u` $> 0.3$

| seed | rel_l2_u | peak_pos_T |
|---|---|---|
| 0 | 0.0030 | 4.9980 |
| 1 | 0.0035 | 4.9980 |
| 2 | 0.0032 | 4.9990 |

**FAIL**

### P2b: `E01-T2-soft`, threshold: all 3 seeds `rel_l2_u` $< 0.05$ and $|$`peak_pos_T`$-5|<0.1$

| seed | rel_l2_u | peak_pos_T | |peak_pos_T - 5| |
|---|---|---|---|
| 0 | 0.0036 | 4.9990 | 0.0010 |
| 1 | 0.0066 | 5.0053 | 0.0053 |
| 2 | 0.0093 | 4.9969 | 0.0031 |

**PASS**

### P3a: mean total soft-IC PINN loss, threshold: T2-soft mean $\geq$ baseline mean

| group | run_name | total | ch_pde | ch_ic | ch_bc | rel_l2_u | h1_rel_max | peak_pos_T |
|---|---|---|---|---|---|---|---|---|
| T2-soft | E01-T2-soft s0 | 2.022e+00 | 2.022e+00 | 1.292e-06 | 1.730e-07 | 0.0036 | 0.1301 | 4.9990 |
| T2-soft | E01-T2-soft s1 | 1.243e+00 | 1.243e+00 | 3.537e-06 | 1.870e-07 | 0.0066 | 0.1667 | 5.0053 |
| T2-soft | E01-T2-soft s2 | 4.370e-01 | 4.370e-01 | 6.802e-06 | 3.659e-07 | 0.0093 | 0.1858 | 4.9969 |
| baseline | peakon1_field s0 | 1.499e-05 | 3.475e-06 | 1.140e-05 | 1.130e-07 | 0.1256 | 0.5941 | 4.7827 |
| baseline | peakon1_field s1 | 2.167e-05 | 6.728e-06 | 1.484e-05 | 1.110e-07 | 0.1185 | 0.5633 | 4.7785 |
| baseline | peakon1_field s2 | 2.140e-05 | 6.739e-06 | 1.465e-05 | 1.483e-08 | 0.0961 | 0.4981 | 4.8258 |
| baseline | peakon1_field s3 | 2.946e-05 | 8.691e-06 | 2.073e-05 | 4.332e-08 | 0.1136 | 0.5298 | 4.8006 |
| baseline | peakon1_field s4 | 2.281e-05 | 8.390e-06 | 1.439e-05 | 3.195e-08 | 0.0944 | 0.4992 | 4.8279 |

T2-soft mean total 1.234e+00 (n=3), baseline mean total 2.207e-05 (n=5). `ch_pde` of the exact kink $u^*$ (T1, $c=1$, $\varepsilon=0$): 1.810e-33.

**PASS**

### P3b: `E01-T3-soft` start (warm-start network, before step 0) versus end, threshold: all 3 seeds $|$end `peak_pos_T`$-5|>0.5$ or end `rel_l2_u` $>2\times$ start

| seed | peak_pos_T start | peak_pos_T end | rel_l2_u start | rel_l2_u end | |end peak_pos_T - 5| | end/start rel_l2_u |
|---|---|---|---|---|---|---|
| 0 | 4.9990 | 4.7817 | 0.0036 | 0.1259 | 0.2183 | 34.7827 |
| 1 | 5.0053 | 4.7827 | 0.0066 | 0.1221 | 0.2173 | 18.6064 |
| 2 | 4.9969 | 4.8268 | 0.0093 | 0.1000 | 0.1732 | 10.7032 |

**PASS**

![T3 curves](t3_curves.png)

## T1 tables

$I(c,\varepsilon)$

| c | eps=0.3 | eps=0.1 | eps=0.03 | eps=0.01 |
|---|---|---|---|---|
| 0.0 | 9.485e+01 | 1.498e+03 | 4.494e+04 | 1.140e+06 |
| 0.1 | 7.915e+01 | 1.228e+03 | 3.654e+04 | 9.245e+05 |
| 0.2 | 6.486e+01 | 9.845e+02 | 2.901e+04 | 7.317e+05 |
| 0.3 | 5.200e+01 | 7.680e+02 | 2.234e+04 | 5.613e+05 |
| 0.4 | 4.056e+01 | 5.784e+02 | 1.655e+04 | 4.136e+05 |
| 0.5 | 3.055e+01 | 4.157e+02 | 1.162e+04 | 2.883e+05 |
| 0.6 | 2.195e+01 | 2.797e+02 | 7.565e+03 | 1.856e+05 |
| 0.7 | 1.478e+01 | 1.707e+02 | 4.374e+03 | 1.054e+05 |
| 0.8 | 9.037e+00 | 8.841e+01 | 2.052e+03 | 4.774e+04 |
| 0.9 | 4.712e+00 | 3.300e+01 | 5.988e+02 | 1.262e+04 |
| 1.0 | 1.809e+00 | 4.421e+00 | 1.345e+01 | 3.923e+01 |
| 1.1 | 3.296e-01 | 2.681e+00 | 2.964e+02 | 9.990e+03 |
| 1.2 | 2.725e-01 | 2.778e+01 | 1.448e+03 | 4.247e+04 |
| 1.3 | 1.638e+00 | 7.971e+01 | 3.467e+03 | 9.749e+04 |
| 1.4 | 4.426e+00 | 1.585e+02 | 6.355e+03 | 1.750e+05 |
| 1.5 | 8.637e+00 | 2.641e+02 | 1.011e+04 | 2.751e+05 |
| 1.6 | 1.427e+01 | 3.965e+02 | 1.474e+04 | 3.978e+05 |
| 1.7 | 2.133e+01 | 5.558e+02 | 2.023e+04 | 5.429e+05 |
| 1.8 | 2.980e+01 | 7.419e+02 | 2.659e+04 | 7.106e+05 |
| 1.9 | 3.971e+01 | 9.549e+02 | 3.382e+04 | 9.008e+05 |
| 2.0 | 5.103e+01 | 1.195e+03 | 4.192e+04 | 1.114e+06 |

`n_strip` (collocation points with $|x-ct|<3\varepsilon$)

| c | eps=0.3 | eps=0.1 | eps=0.03 | eps=0.01 |
|---|---|---|---|---|
| 0.0 | 242 | 82 | 22 | 4 |
| 0.1 | 237 | 90 | 30 | 16 |
| 0.2 | 242 | 83 | 28 | 7 |
| 0.3 | 253 | 93 | 32 | 10 |
| 0.4 | 252 | 95 | 22 | 8 |
| 0.5 | 252 | 87 | 19 | 9 |
| 0.6 | 253 | 91 | 32 | 12 |
| 0.7 | 246 | 82 | 27 | 8 |
| 0.8 | 242 | 88 | 32 | 9 |
| 0.9 | 237 | 87 | 26 | 11 |
| 1.0 | 244 | 89 | 26 | 10 |
| 1.1 | 239 | 77 | 19 | 6 |
| 1.2 | 250 | 76 | 19 | 6 |
| 1.3 | 239 | 78 | 30 | 11 |
| 1.4 | 233 | 79 | 22 | 11 |
| 1.5 | 241 | 74 | 17 | 7 |
| 1.6 | 244 | 81 | 28 | 11 |
| 1.7 | 257 | 96 | 33 | 8 |
| 1.8 | 264 | 100 | 36 | 12 |
| 1.9 | 251 | 92 | 31 | 15 |
| 2.0 | 255 | 83 | 25 | 8 |

![T1](t1_loss_vs_speed.png)

## Run folders used

- `E01-T2-hard s0`: `runs/failure_study/2026-10-27_09-12-20_mlp_peakon1_s0`
- `E01-T2-hard s1`: `runs/failure_study/2026-10-27_09-16-23_mlp_peakon1_s1`
- `E01-T2-hard s2`: `runs/failure_study/2026-10-27_09-19-44_mlp_peakon1_s2`
- `E01-T2-soft s0`: `runs/failure_study/2026-10-27_09-02-53_mlp_peakon1_s0`
- `E01-T2-soft s1`: `runs/failure_study/2026-10-27_09-06-46_mlp_peakon1_s1`
- `E01-T2-soft s2`: `runs/failure_study/2026-10-27_09-09-30_mlp_peakon1_s2`
- `E01-T3-soft s0`: `runs/failure_study/2026-10-27_09-23-26_mlp_peakon1_s0`
- `E01-T3-soft s1`: `runs/failure_study/2026-10-27_09-32-52_mlp_peakon1_s1`
- `E01-T3-soft s2`: `runs/failure_study/2026-10-27_09-41-45_mlp_peakon1_s2`
- `peakon1_field s0` (baseline, T3a): `runs/holden_raynaud/2026-09-26_13-45-20_mlp_peakon1_s0`
- `peakon1_field s1` (baseline, T3a): `runs/holden_raynaud/2026-09-26_14-02-52_mlp_peakon1_s1`
- `peakon1_field s2` (baseline, T3a): `runs/holden_raynaud/2026-09-26_14-20-26_mlp_peakon1_s2`
- `peakon1_field s3` (baseline, T3a): `runs/holden_raynaud/2026-09-26_14-37-57_mlp_peakon1_s3`
- `peakon1_field s4` (baseline, T3a): `runs/holden_raynaud/2026-09-26_14-55-00_mlp_peakon1_s4`
