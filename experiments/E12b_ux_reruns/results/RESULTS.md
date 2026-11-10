# E12b results

| id | result |
|---|---|
| P19f | PASS |
| P19g | PASS |

## Predictions

### P19f: The stall fix restores one peak. `E12b-u-p1h` rel $L^2$, threshold: all 3 $<0.045$ (E11 float64 range 0.022–0.042, plus a margin)

| group | run_name | rel_l2_u | stopped_early_at | switched_to_float64_at | met |
|---|---|---|---|---|---|
| E12b-u-p1h | E12b-u-p1h s0 | 0.0399 | n/a | 11 | yes |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0264 | n/a | 92 | yes |
| E12b-u-p1h | E12b-u-p1h s2 | 0.0252 | n/a | 32 | yes |

threshold: `rel_l2_u` < 0.045 for every row

**PASS**

### P19g: The rerun check is exact. `E12b-check-u-p2 s0` vs `E12-u-p2 s0`, final rel $L^2$ (`diff` = $|$rerun$-$original$|$), threshold: identical to $10^{-6}$ (`diff` $<10^{-6}$)

| rerun | original | diff | rerun_switch | met |
|---|---|---|---|---|
| 0.1492487 | 0.1492487 | 0.000e+00 | n/a | yes |

threshold: `diff` < 1e-06 for every row

**PASS**

## Tables

### E12b, one peak: ux vs control (rel L2, starting height, lag at T, energy drift, crest sharpness, L-BFGS stops), E11-crest-p1h for reference

| group | run_name | rel_l2_u | h_0 | lag | E_drift | jump_ratio_mean | stopped_early_at | switched_to_float64_at | lbfgs_function_evals | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|
| E12b-ux-p1h | E12b-ux-p1h s0 | 0.0768 | 1.95800 | 0.1393 | 0.0219 | 0.7063 | n/a | 111 | 4568 | 3161 |
| E12b-ux-p1h | E12b-ux-p1h s1 | 0.0791 | 1.95453 | 0.1393 | 0.0132 | 0.7506 | 154 | 66 | 3488 | 3036 |
| E12b-ux-p1h | E12b-ux-p1h s2 | 0.0814 | 1.95641 | 0.1419 | 0.0151 | 0.7580 | 174 | 147 | 3986 | 1984 |
| E12b-u-p1h | E12b-u-p1h s0 | 0.0399 | 1.98751 | 0.0769 | 0.0206 | 0.9452 | n/a | 11 | 4692 | 4660 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0264 | 1.98722 | 0.0470 | 0.0059 | 0.9570 | n/a | 92 | 4700 | 3281 |
| E12b-u-p1h | E12b-u-p1h s2 | 0.0252 | 1.99004 | 0.0457 | 0.0119 | 0.9419 | n/a | 32 | 4684 | 4283 |
| E11-crest-p1h | E11-crest-p1h s0 | 0.0418 | 1.98656 | 0.0795 | 0.0206 | 0.9504 | n/a | n/a | n/a | 4832 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.0255 | 1.98713 | 0.0457 | 0.0042 | 0.9625 | n/a | n/a | n/a | 4783 |
| E11-crest-p1h | E11-crest-p1h s2 | 0.0223 | 1.99080 | 0.0405 | 0.0094 | 0.9350 | n/a | n/a | n/a | 4811 |

### one peak (401 times): accuracy, losses, starting height, IC at the crest, lag at T, right end, crest sharpness; nl_total = ch_nonlocal + ch_ic + ch_bc

| group | run_name | rel_l2_u | h1_rel_max | ch_pde | ch_ic | ch_bc | ch_nonlocal | nl_total | total | h_0 | u0hat_c1 | u0err_c1 | q_T | lag | peak_pos_T | right_end | jump_ratio_mean | jump_ratio_n | wall_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E12b-ux-p1h | E12b-ux-p1h s0 | 0.0768 | 0.4638 | 1.436e+03 | 5.829e-06 | 3.743e-08 | 1.579e-05 | 2.165e-05 | 1.436e+03 | 1.95800 | 1.95786 | 2.107e-02 | 9.8607 | 0.1393 | 9.8607 | 7.489e-04 | 0.7063 | 361 | 3161 |
| E12b-ux-p1h | E12b-ux-p1h s1 | 0.0791 | 0.4750 | 1.812e+03 | 7.107e-06 | 9.872e-08 | 1.839e-05 | 2.560e-05 | 1.812e+03 | 1.95453 | 1.95454 | 2.273e-02 | 9.8607 | 0.1393 | 9.8607 | 9.492e-04 | 0.7506 | 361 | 3036 |
| E12b-ux-p1h | E12b-ux-p1h s2 | 0.0814 | 0.4836 | 1.921e+03 | 6.386e-06 | 7.422e-09 | 1.848e-05 | 2.488e-05 | 1.921e+03 | 1.95641 | 1.95607 | 2.197e-02 | 9.8581 | 0.1419 | 9.8581 | 4.960e-04 | 0.7580 | 361 | 1984 |
| E12b-u-p1h | E12b-u-p1h s0 | 0.0399 | 0.3662 | 2.254e+01 | 5.183e-07 | 3.461e-08 | 5.108e-07 | 1.064e-06 | 2.254e+01 | 1.98751 | 1.98751 | 6.244e-03 | 9.9231 | 0.0769 | 9.9231 | 3.296e-04 | 0.9452 | 361 | 4660 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0264 | 0.2932 | 3.863e+01 | 5.047e-07 | 5.756e-09 | 6.014e-07 | 1.112e-06 | 3.863e+01 | 1.98722 | 1.98723 | 6.386e-03 | 9.9530 | 0.0470 | 9.9530 | 1.941e-04 | 0.9570 | 361 | 3281 |
| E12b-u-p1h | E12b-u-p1h s2 | 0.0252 | 0.2834 | 2.972e+01 | 3.419e-07 | 1.160e-08 | 4.006e-07 | 7.540e-07 | 2.972e+01 | 1.99004 | 1.99004 | 4.981e-03 | 9.9543 | 0.0457 | 9.9543 | 2.473e-04 | 0.9419 | 361 | 4283 |
| E11-crest-p1h | E11-crest-p1h s0 | 0.0418 | 0.3744 | 2.180e+01 | 5.606e-07 | 2.488e-08 | 4.575e-07 | 1.043e-06 | 2.180e+01 | 1.98656 | 1.98657 | 6.714e-03 | 9.9205 | 0.0795 | 9.9205 | 3.814e-04 | 0.9504 | 361 | 4832 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.0255 | 0.2869 | 3.571e+01 | 5.136e-07 | 1.423e-08 | 5.245e-07 | 1.052e-06 | 3.571e+01 | 1.98713 | 1.98714 | 6.432e-03 | 9.9543 | 0.0457 | 9.9543 | 4.906e-04 | 0.9625 | 361 | 4783 |
| E11-crest-p1h | E11-crest-p1h s2 | 0.0223 | 0.2676 | 4.377e+01 | 2.788e-07 | 6.805e-09 | 3.450e-07 | 6.306e-07 | 4.377e+01 | 1.99080 | 1.99081 | 4.595e-03 | 9.9595 | 0.0405 | 9.9595 | 2.731e-04 | 0.9350 | 361 | 4811 |

### one peak: time-resolved measures

| group | run_name | err_t1 | err_t2 | err_t3 | err_t4 | err_t5 | R2_dense | R2_train | R2_ratio | E0_rel | E_drift | M_drift | E_rate_all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E12b-ux-p1h | E12b-ux-p1h s0 | 0.0259 | 0.0508 | 0.0774 | 0.1067 | 0.1388 | 1.579e-05 | 1.579e-05 | 1.0000 | 0.9745 | 0.0219 | 0.0257 | 0.0353 |
| E12b-ux-p1h | E12b-ux-p1h s1 | 0.0270 | 0.0532 | 0.0808 | 0.1099 | 0.1400 | 1.839e-05 | 1.839e-05 | 1.0000 | 0.9710 | 0.0132 | 0.0206 | 0.0226 |
| E12b-ux-p1h | E12b-ux-p1h s2 | 0.0281 | 0.0554 | 0.0838 | 0.1131 | 0.1423 | 1.848e-05 | 1.848e-05 | 1.0000 | 0.9723 | 0.0151 | 0.0263 | 0.0226 |
| E12b-u-p1h | E12b-u-p1h s0 | 0.0089 | 0.0208 | 0.0369 | 0.0568 | 0.0792 | 5.108e-07 | 5.108e-07 | 1.0000 | 0.9933 | 0.0206 | 0.0025 | 0.0333 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0078 | 0.0162 | 0.0262 | 0.0374 | 0.0488 | 6.014e-07 | 6.014e-07 | 1.0000 | 0.9930 | 0.0059 | 0.0018 | 0.0103 |
| E12b-u-p1h | E12b-u-p1h s2 | 0.0067 | 0.0142 | 0.0239 | 0.0358 | 0.0492 | 4.006e-07 | 4.006e-07 | 1.0000 | 0.9948 | 0.0119 | 0.0015 | 0.0195 |
| E11-crest-p1h | E11-crest-p1h s0 | 0.0097 | 0.0222 | 0.0390 | 0.0595 | 0.0826 | 4.575e-07 | 4.575e-07 | 1.0000 | 0.9927 | 0.0206 | 0.0021 | 0.0333 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.0078 | 0.0160 | 0.0256 | 0.0361 | 0.0464 | 5.245e-07 | 5.245e-07 | 1.0000 | 0.9929 | 0.0042 | 0.0019 | 0.0076 |
| E11-crest-p1h | E11-crest-p1h s2 | 0.0060 | 0.0128 | 0.0214 | 0.0316 | 0.0431 | 3.450e-07 | 3.450e-07 | 1.0000 | 0.9952 | 0.0094 | 0.0024 | 0.0155 |

### check run vs original

| group | run_name | rel_l2_u | loss_total | stopped_early_at | switched_to_float64_at | lbfgs_function_evals | wall_s |
|---|---|---|---|---|---|---|---|
| E12b-check-u-p2 | E12b-check-u-p2 s0 | 0.1492487 | 4.756230e-06 | n/a | n/a | 4580 | 1379 |
| E12-u-p2 | E12-u-p2 s0 | 0.1492487 | 4.756230e-06 | n/a | n/a | 4580 | 1834 |

### wall_s per arm (mean, min, max over seeds)

| group | n | wall_mean | wall_min | wall_max |
|---|---|---|---|---|
| E12b-check-u-p2 | 1 | 1379 | 1379 | 1379 |
| E12b-u-p1h | 3 | 4075 | 3281 | 4660 |
| E12b-ux-p1h | 3 | 2727 | 1984 | 3161 |

### rel L2 at the start (init_eval) and end (end_eval) of training

| group | run_name | start_rel_l2_u | end_rel_l2_u |
|---|---|---|---|
| E12b-ux-p1h | E12b-ux-p1h s0 | 1.3515 | 0.0768 |
| E12b-ux-p1h | E12b-ux-p1h s1 | 2.3269 | 0.0791 |
| E12b-ux-p1h | E12b-ux-p1h s2 | 3.2315 | 0.0814 |
| E12b-u-p1h | E12b-u-p1h s0 | 1.0219 | 0.0399 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.9410 | 0.0264 |
| E12b-u-p1h | E12b-u-p1h s2 | 1.1198 | 0.0252 |
| E12b-check-u-p2 | E12b-check-u-p2 s0 | 1.0237 | 0.1492 |

## Plots

![p1_error_vs_time](p1_error_vs_time.png)

![p1_energy](p1_energy.png)

![p1_residual_vs_time](p1_residual_vs_time.png)

![p1_heights](p1_heights.png)

![p1_ux_jump](p1_ux_jump.png)

![p1_jump_ratio](p1_jump_ratio.png)

![train_curves](train_curves.png)

![train_rel_l2_vs_step](train_rel_l2_vs_step.png)

## Run folders used

- `E12b-ux-p1h s0`: `runs/failure_study/2026-11-10_15-13-07_mlp_peakon1p2_s0`
- `E12b-ux-p1h s1`: `runs/failure_study/2026-11-10_17-24-03_mlp_peakon1p2_s1`
- `E12b-ux-p1h s2`: `runs/failure_study/2026-11-10_19-09-58_mlp_peakon1p2_s2`
- `E12b-u-p1h s0`: `runs/failure_study/2026-11-10_16-06-03_mlp_peakon1p2_s0`
- `E12b-u-p1h s1`: `runs/failure_study/2026-11-10_18-14-59_mlp_peakon1p2_s1`
- `E12b-u-p1h s2`: `runs/failure_study/2026-11-10_19-43-16_mlp_peakon1p2_s2`
- `E11-crest-p1h s0`: `runs/failure_study/2026-11-09_08-28-18_mlp_peakon1p2_s0`
- `E11-crest-p1h s1`: `runs/failure_study/2026-11-09_13-45-51_mlp_peakon1p2_s1`
- `E11-crest-p1h s2`: `runs/failure_study/2026-11-09_19-02-43_mlp_peakon1p2_s2`
- `E12b-check-u-p2 s0`: `runs/failure_study/2026-11-10_20-54-53_mlp_peakon2_s0`
- `E12-u-p2 s0`: `runs/failure_study/2026-11-10_10-48-19_mlp_peakon2_s0`
