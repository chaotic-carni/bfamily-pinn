# D1 results

| id | result |
|---|---|
| P19a | FAIL |
| P19b | FAIL |
| P19c | FAIL |
| P19d | FAIL |
| P19e | PASS |

## Predictions

### P19a: The identity holds on trained networks. `budget_err`, all networks, threshold: all $<0.1$

| group | run_name | budget_err | dEdt_corr | met |
|---|---|---|---|---|
| E10-u-p2 | E10-u-p2 s0 | 6.221e-04 | 1.0000 | yes |
| E10-u-p2 | E10-u-p2 s1 | 8.791e-04 | 1.0000 | yes |
| E10-u-p2 | E10-u-p2 s2 | 8.423e-04 | 1.0000 | yes |
| E11-crest-p2 | E11-crest-p2 s0 | 5.811e-04 | 1.0000 | yes |
| E11-crest-p2 | E11-crest-p2 s1 | 4.069e-04 | 1.0000 | yes |
| E11-crest-p2 | E11-crest-p2 s2 | 7.935e-04 | 1.0000 | yes |
| E12-u-p2 | E12-u-p2 s0 | 2.818e-04 | 1.0000 | yes |
| E12-u-p2 | E12-u-p2 s1 | 4.246e-04 | 1.0000 | yes |
| E12-u-p2 | E12-u-p2 s2 | 8.280e-04 | 1.0000 | yes |
| E12-ux-p2 | E12-ux-p2 s0 | 1.022e-01 | 0.9991 | no |
| E12-ux-p2 | E12-ux-p2 s1 | 1.002e-01 | 0.9981 | no |
| E12-ux-p2 | E12-ux-p2 s2 | 3.381e-02 | 0.9972 | yes |
| E11-crest-p1h | E11-crest-p1h s0 | 2.861e-03 | 0.9999 | yes |
| E11-crest-p1h | E11-crest-p1h s1 | 2.515e-02 | 1.0000 | yes |
| E11-crest-p1h | E11-crest-p1h s2 | 9.809e-03 | 1.0000 | yes |
| E12b-u-p1h | E12b-u-p1h s0 | 1.392e-03 | 1.0000 | yes |
| E12b-u-p1h | E12b-u-p1h s1 | 2.602e-02 | 0.9998 | yes |
| E12b-u-p1h | E12b-u-p1h s2 | 1.406e-02 | 1.0000 | yes |
| E12b-ux-p1h | E12b-ux-p1h s0 | 5.823e-01 | 0.9959 | no |
| E12b-ux-p1h | E12b-ux-p1h s1 | 9.448e-01 | 0.9793 | no |
| E12b-ux-p1h | E12b-ux-p1h s2 | 7.167e-01 | 0.6786 | no |

threshold: `budget_err` < 0.1 for every row

**FAIL**

### P19b: Mass changes much less than energy. $|\Delta M|/M_0$ (`dM_rel`) vs $|\Delta E|/E_0$ (`dE_rel`), over $[0,T]$, two-peak networks, threshold: mass $<0.25\times$ energy for all (`excess` = `dM_rel` $-0.25\,$`dE_rel` $<0$)

| group | run_name | dM_rel | dE_rel | excess | met |
|---|---|---|---|---|---|
| E10-u-p2 | E10-u-p2 s0 | 3.866e-03 | 8.040e-02 | -1.624e-02 | yes |
| E10-u-p2 | E10-u-p2 s1 | 3.403e-03 | 6.194e-02 | -1.208e-02 | yes |
| E10-u-p2 | E10-u-p2 s2 | 2.672e-03 | 6.761e-02 | -1.423e-02 | yes |
| E11-crest-p2 | E11-crest-p2 s0 | 8.373e-04 | 7.663e-02 | -1.832e-02 | yes |
| E11-crest-p2 | E11-crest-p2 s1 | 2.222e-03 | 8.132e-02 | -1.811e-02 | yes |
| E11-crest-p2 | E11-crest-p2 s2 | 1.012e-03 | 6.773e-02 | -1.592e-02 | yes |
| E12-u-p2 | E12-u-p2 s0 | 4.418e-03 | 6.833e-02 | -1.266e-02 | yes |
| E12-u-p2 | E12-u-p2 s1 | 2.225e-03 | 7.837e-02 | -1.737e-02 | yes |
| E12-u-p2 | E12-u-p2 s2 | 2.760e-03 | 6.543e-02 | -1.360e-02 | yes |
| E12-ux-p2 | E12-ux-p2 s0 | 1.027e-02 | 2.696e-01 | -5.715e-02 | yes |
| E12-ux-p2 | E12-ux-p2 s1 | 6.280e-03 | 2.318e-01 | -5.168e-02 | yes |
| E12-ux-p2 | E12-ux-p2 s2 | 6.985e-02 | 1.752e-01 | 2.605e-02 | no |

threshold: `excess` < 0 for every row

**FAIL**

### P19c: The energy leak comes from the tips. `leak_share_d0.2`, two-peak networks, threshold: group mean $\geq 0.7$ for every group

| group | leak_mean | n | met |
|---|---|---|---|
| E10-u-p2 | 1.0075 | 3 | yes |
| E11-crest-p2 | 1.0485 | 3 | yes |
| E12-u-p2 | 1.0016 | 3 | yes |
| E12-ux-p2 | 0.3347 | 3 | no |

threshold: `leak_mean` $\geq$ 0.7 for every row

**FAIL**

### P19d: The loss barely sees the tips. `loss_share_d0.2`, two-peak networks, threshold: group mean $\leq 0.25$ for every group

| group | loss_mean | n | met |
|---|---|---|---|
| E10-u-p2 | 0.6406 | 3 | no |
| E11-crest-p2 | 0.6100 | 3 | no |
| E12-u-p2 | 0.6016 | 3 | no |
| E12-ux-p2 | 0.2646 | 3 | no |

threshold: `loss_mean` $\leq$ 0.25 for every row

**FAIL**

### P19e: Blunter crests leak more. Across all two-peak networks, Spearman rank correlation of `eps_mean` with `E_drift` (conservation, 161 times), threshold: $\rho\geq 0.6$

| group | run_name | eps_mean | E_drift |
|---|---|---|---|
| E10-u-p2 | E10-u-p2 s0 | 0.0471 | 0.0804 |
| E10-u-p2 | E10-u-p2 s1 | 0.0403 | 0.0619 |
| E10-u-p2 | E10-u-p2 s2 | 0.0446 | 0.0676 |
| E11-crest-p2 | E11-crest-p2 s0 | 0.0401 | 0.0766 |
| E11-crest-p2 | E11-crest-p2 s1 | 0.0383 | 0.0813 |
| E11-crest-p2 | E11-crest-p2 s2 | 0.0360 | 0.0677 |
| E12-u-p2 | E12-u-p2 s0 | 0.0395 | 0.0683 |
| E12-u-p2 | E12-u-p2 s1 | 0.0385 | 0.0784 |
| E12-u-p2 | E12-u-p2 s2 | 0.0354 | 0.0654 |
| E12-ux-p2 | E12-ux-p2 s0 | 0.0683 | 0.2952 |
| E12-ux-p2 | E12-ux-p2 s1 | 0.0607 | 0.2765 |
| E12-ux-p2 | E12-ux-p2 s2 | 0.0655 | 0.2026 |

threshold: spearman correlation of `eps_mean` and `E_drift` $\geq$ 0.6

correlation 0.6014 (n=12)

**PASS**

## Tables

### two peaks: energy budget (budget_err over [0.25, T - 0.25]; dE_rel, dM_rel over [0, T]; E_drift, M_drift: conservation)

| group | run_name | budget_err | dEdt_corr | dE_rel | dM_rel | E0_rel | E_drift | M_drift |
|---|---|---|---|---|---|---|---|---|
| reference | reference | 3.242e-01 | 0.2529 | 1.123e-06 | 9.644e-07 | 1.0000 | 0.0010 | 1.349e-04 |
| E10-u-p2 | E10-u-p2 s0 | 6.221e-04 | 1.0000 | 8.040e-02 | 3.866e-03 | 0.9767 | 0.0804 | 3.895e-03 |
| E10-u-p2 | E10-u-p2 s1 | 8.791e-04 | 1.0000 | 6.194e-02 | 3.403e-03 | 0.9777 | 0.0619 | 3.433e-03 |
| E10-u-p2 | E10-u-p2 s2 | 8.423e-04 | 1.0000 | 6.761e-02 | 2.672e-03 | 0.9775 | 0.0676 | 3.983e-03 |
| E11-crest-p2 | E11-crest-p2 s0 | 5.811e-04 | 1.0000 | 7.663e-02 | 8.373e-04 | 0.9902 | 0.0766 | 1.662e-03 |
| E11-crest-p2 | E11-crest-p2 s1 | 4.069e-04 | 1.0000 | 8.132e-02 | 2.222e-03 | 0.9901 | 0.0813 | 2.321e-03 |
| E11-crest-p2 | E11-crest-p2 s2 | 7.935e-04 | 1.0000 | 6.773e-02 | 1.012e-03 | 0.9934 | 0.0677 | 1.164e-03 |
| E12-u-p2 | E12-u-p2 s0 | 2.818e-04 | 1.0000 | 6.833e-02 | 4.418e-03 | 0.9908 | 0.0683 | 4.418e-03 |
| E12-u-p2 | E12-u-p2 s1 | 4.246e-04 | 1.0000 | 7.837e-02 | 2.225e-03 | 0.9899 | 0.0784 | 2.298e-03 |
| E12-u-p2 | E12-u-p2 s2 | 8.280e-04 | 1.0000 | 6.543e-02 | 2.760e-03 | 0.9930 | 0.0654 | 2.818e-03 |
| E12-ux-p2 | E12-ux-p2 s0 | 1.022e-01 | 0.9991 | 2.696e-01 | 1.027e-02 | 0.9504 | 0.2952 | 2.756e-02 |
| E12-ux-p2 | E12-ux-p2 s1 | 1.002e-01 | 0.9981 | 2.318e-01 | 6.280e-03 | 0.9555 | 0.2765 | 2.899e-02 |
| E12-ux-p2 | E12-ux-p2 s2 | 3.381e-02 | 0.9972 | 1.752e-01 | 6.985e-02 | 0.9472 | 0.2026 | 7.348e-02 |

### two peaks: strip shares (time means over 161 times) for every delta

| group | run_name | leak_share_d0.1 | leak_share_d0.2 | leak_share_d0.5 | loss_share_d0.1 | loss_share_d0.2 | loss_share_d0.5 | strip_frac_d0.1 | strip_frac_d0.2 | strip_frac_d0.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| reference | reference | -0.3559 | 0.0240 | 0.4868 | 0.2135 | 0.3796 | 0.7001 | 0.0122 | 0.0245 | 0.0612 |
| E10-u-p2 | E10-u-p2 s0 | 0.9502 | 0.9964 | 0.9811 | 0.4617 | 0.6033 | 0.7487 | 0.0115 | 0.0230 | 0.0570 |
| E10-u-p2 | E10-u-p2 s1 | 1.0027 | 1.0145 | 0.9992 | 0.5404 | 0.6635 | 0.8206 | 0.0122 | 0.0245 | 0.0611 |
| E10-u-p2 | E10-u-p2 s2 | 0.9325 | 1.0116 | 0.9976 | 0.4872 | 0.6551 | 0.8104 | 0.0122 | 0.0245 | 0.0609 |
| E11-crest-p2 | E11-crest-p2 s0 | 0.9510 | 0.9993 | 0.9897 | 0.4628 | 0.5984 | 0.7439 | 0.0117 | 0.0233 | 0.0581 |
| E11-crest-p2 | E11-crest-p2 s1 | 1.0133 | 1.0766 | 0.9959 | 0.4698 | 0.6129 | 0.7793 | 0.0120 | 0.0239 | 0.0594 |
| E11-crest-p2 | E11-crest-p2 s2 | 0.9400 | 1.0697 | 0.9936 | 0.4663 | 0.6188 | 0.7564 | 0.0120 | 0.0239 | 0.0596 |
| E12-u-p2 | E12-u-p2 s0 | 0.9581 | 1.0093 | 0.9878 | 0.4428 | 0.5945 | 0.7333 | 0.0117 | 0.0234 | 0.0583 |
| E12-u-p2 | E12-u-p2 s1 | 0.9172 | 0.9751 | 0.9968 | 0.4753 | 0.6137 | 0.7777 | 0.0119 | 0.0239 | 0.0594 |
| E12-u-p2 | E12-u-p2 s2 | 0.9630 | 1.0203 | 0.9924 | 0.4609 | 0.5968 | 0.7293 | 0.0119 | 0.0237 | 0.0591 |
| E12-ux-p2 | E12-ux-p2 s0 | 0.1671 | 0.4669 | 0.9216 | 0.1022 | 0.2252 | 0.4674 | 0.0070 | 0.0140 | 0.0350 |
| E12-ux-p2 | E12-ux-p2 s1 | 0.4969 | 0.6792 | 0.8205 | 0.1665 | 0.2876 | 0.4826 | 0.0068 | 0.0135 | 0.0339 |
| E12-ux-p2 | E12-ux-p2 s2 | -0.5239 | -0.1419 | 0.8694 | 0.1237 | 0.2812 | 0.5376 | 0.0080 | 0.0160 | 0.0399 |

### two peaks: tip width and crest jump ratio side by side (tallest crest)

| group | run_name | eps_mean | eps_n | jump_ratio_mean | jump_ratio_n | E_drift |
|---|---|---|---|---|---|---|
| reference | reference | 0.0000 | 161 | 0.9473 | 151 | 0.0010 |
| E10-u-p2 | E10-u-p2 s0 | 0.0471 | 141 | 0.6646 | 131 | 0.0804 |
| E10-u-p2 | E10-u-p2 s1 | 0.0403 | 161 | 0.7197 | 151 | 0.0619 |
| E10-u-p2 | E10-u-p2 s2 | 0.0446 | 161 | 0.6854 | 151 | 0.0676 |
| E11-crest-p2 | E11-crest-p2 s0 | 0.0401 | 146 | 0.7124 | 136 | 0.0766 |
| E11-crest-p2 | E11-crest-p2 s1 | 0.0383 | 153 | 0.7332 | 143 | 0.0813 |
| E11-crest-p2 | E11-crest-p2 s2 | 0.0360 | 154 | 0.7418 | 144 | 0.0677 |
| E12-u-p2 | E12-u-p2 s0 | 0.0395 | 147 | 0.7190 | 137 | 0.0683 |
| E12-u-p2 | E12-u-p2 s1 | 0.0385 | 153 | 0.7326 | 143 | 0.0784 |
| E12-u-p2 | E12-u-p2 s2 | 0.0354 | 151 | 0.7443 | 141 | 0.0654 |
| E12-ux-p2 | E12-ux-p2 s0 | 0.0683 | 64 | 0.4879 | 13 | 0.2952 |
| E12-ux-p2 | E12-ux-p2 s1 | 0.0607 | 65 | 0.5828 | 9 | 0.2765 |
| E12-ux-p2 | E12-ux-p2 s2 | 0.0655 | 87 | 0.4499 | 39 | 0.2026 |

### one peak: energy budget (budget_err over [0.25, T - 0.25]; dE_rel, dM_rel over [0, T]; E_drift, M_drift: conservation)

| group | run_name | budget_err | dEdt_corr | dE_rel | dM_rel | E0_rel | E_drift | M_drift |
|---|---|---|---|---|---|---|---|---|
| reference | reference | 3.979e-01 | -0.0000 | 6.661e-16 | 2.221e-16 | 1.0000 | 0.0016 | 1.668e-04 |
| E11-crest-p1h | E11-crest-p1h s0 | 2.861e-03 | 0.9999 | 2.061e-02 | 1.427e-03 | 0.9927 | 0.0206 | 2.086e-03 |
| E11-crest-p1h | E11-crest-p1h s1 | 2.515e-02 | 1.0000 | 4.237e-03 | 1.896e-03 | 0.9929 | 0.0042 | 1.896e-03 |
| E11-crest-p1h | E11-crest-p1h s2 | 9.809e-03 | 1.0000 | 9.446e-03 | 2.260e-03 | 0.9952 | 0.0094 | 2.381e-03 |
| E12b-u-p1h | E12b-u-p1h s0 | 1.392e-03 | 1.0000 | 2.064e-02 | 2.361e-03 | 0.9933 | 0.0206 | 2.464e-03 |
| E12b-u-p1h | E12b-u-p1h s1 | 2.602e-02 | 0.9998 | 5.945e-03 | 1.795e-03 | 0.9930 | 0.0059 | 1.795e-03 |
| E12b-u-p1h | E12b-u-p1h s2 | 1.406e-02 | 1.0000 | 1.185e-02 | 1.425e-03 | 0.9948 | 0.0119 | 1.468e-03 |
| E12b-ux-p1h | E12b-ux-p1h s0 | 5.823e-01 | 0.9959 | 2.201e-02 | 2.573e-02 | 0.9745 | 0.0219 | 2.573e-02 |
| E12b-ux-p1h | E12b-ux-p1h s1 | 9.448e-01 | 0.9793 | 1.325e-02 | 2.064e-02 | 0.9710 | 0.0132 | 2.064e-02 |
| E12b-ux-p1h | E12b-ux-p1h s2 | 7.167e-01 | 0.6786 | 1.524e-02 | 2.633e-02 | 0.9723 | 0.0151 | 2.633e-02 |

### one peak: strip shares (time means over 161 times) for every delta

| group | run_name | leak_share_d0.1 | leak_share_d0.2 | leak_share_d0.5 | loss_share_d0.1 | loss_share_d0.2 | loss_share_d0.5 | strip_frac_d0.1 | strip_frac_d0.2 | strip_frac_d0.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| reference | reference | 0.2873 | 0.9185 | 0.8038 | 0.3157 | 0.5104 | 0.7583 | 0.0077 | 0.0154 | 0.0385 |
| E11-crest-p1h | E11-crest-p1h s0 | 1.0013 | 0.9999 | 1.0001 | 0.5396 | 0.6216 | 0.6830 | 0.0077 | 0.0154 | 0.0385 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.9784 | 1.0041 | 1.0007 | 0.5697 | 0.6812 | 0.7632 | 0.0077 | 0.0154 | 0.0385 |
| E11-crest-p1h | E11-crest-p1h s2 | 0.9993 | 1.0002 | 1.0001 | 0.3959 | 0.4413 | 0.5221 | 0.0077 | 0.0154 | 0.0385 |
| E12b-u-p1h | E12b-u-p1h s0 | 1.0011 | 1.0009 | 1.0000 | 0.4535 | 0.5031 | 0.5919 | 0.0077 | 0.0154 | 0.0385 |
| E12b-u-p1h | E12b-u-p1h s1 | 1.0277 | 0.9999 | 1.0001 | 0.5617 | 0.7064 | 0.7895 | 0.0077 | 0.0154 | 0.0385 |
| E12b-u-p1h | E12b-u-p1h s2 | 1.0017 | 0.9997 | 1.0001 | 0.3575 | 0.4707 | 0.5447 | 0.0077 | 0.0154 | 0.0385 |
| E12b-ux-p1h | E12b-ux-p1h s0 | 0.6574 | 1.8854 | 1.6676 | 0.5987 | 0.7821 | 0.8305 | 0.0077 | 0.0154 | 0.0385 |
| E12b-ux-p1h | E12b-ux-p1h s1 | 0.6729 | 1.2133 | 1.1088 | 0.5661 | 0.8342 | 0.8722 | 0.0077 | 0.0154 | 0.0385 |
| E12b-ux-p1h | E12b-ux-p1h s2 | 1.1415 | 1.0037 | 1.0699 | 0.5550 | 0.7728 | 0.8574 | 0.0077 | 0.0154 | 0.0385 |

### one peak: tip width and crest jump ratio side by side (tallest crest)

| group | run_name | eps_mean | eps_n | jump_ratio_mean | jump_ratio_n | E_drift |
|---|---|---|---|---|---|---|
| reference | reference | 0.0000 | 161 | 0.9512 | 145 | 0.0016 |
| E11-crest-p1h | E11-crest-p1h s0 | 0.0152 | 161 | 0.9505 | 145 | 0.0206 |
| E11-crest-p1h | E11-crest-p1h s1 | 0.0133 | 161 | 0.9625 | 145 | 0.0042 |
| E11-crest-p1h | E11-crest-p1h s2 | 0.0101 | 161 | 0.9350 | 145 | 0.0094 |
| E12b-u-p1h | E12b-u-p1h s0 | 0.0142 | 161 | 0.9452 | 145 | 0.0206 |
| E12b-u-p1h | E12b-u-p1h s1 | 0.0133 | 161 | 0.9571 | 145 | 0.0059 |
| E12b-u-p1h | E12b-u-p1h s2 | 0.0114 | 161 | 0.9419 | 145 | 0.0119 |
| E12b-ux-p1h | E12b-ux-p1h s0 | 0.0481 | 161 | 0.7063 | 145 | 0.0219 |
| E12b-ux-p1h | E12b-ux-p1h s1 | 0.0407 | 161 | 0.7506 | 145 | 0.0132 |
| E12b-ux-p1h | E12b-ux-p1h s2 | 0.0403 | 161 | 0.7580 | 145 | 0.0151 |

## Plots

![d1_p2_dEdt_E10-u-p2](d1_p2_dEdt_E10-u-p2.png)

![d1_p2_dEdt_E11-crest-p2](d1_p2_dEdt_E11-crest-p2.png)

![d1_p2_dEdt_E12-u-p2](d1_p2_dEdt_E12-u-p2.png)

![d1_p2_dEdt_E12-ux-p2](d1_p2_dEdt_E12-ux-p2.png)

![d1_p2_leak_share](d1_p2_leak_share.png)

![d1_p2_loss_share](d1_p2_loss_share.png)

![d1_p2_tip_width](d1_p2_tip_width.png)

![d1_p1_dEdt_E11-crest-p1h](d1_p1_dEdt_E11-crest-p1h.png)

![d1_p1_dEdt_E12b-u-p1h](d1_p1_dEdt_E12b-u-p1h.png)

![d1_p1_dEdt_E12b-ux-p1h](d1_p1_dEdt_E12b-ux-p1h.png)

![d1_p1_leak_share](d1_p1_leak_share.png)

![d1_p1_loss_share](d1_p1_loss_share.png)

![d1_p1_tip_width](d1_p1_tip_width.png)

![d1_p2_eps_vs_drift](d1_p2_eps_vs_drift.png)

## Run folders used

- `reference`: `nan`
- `E10-u-p2 s0`: `runs/failure_study/2026-11-08_05-49-35_mlp_peakon2_s0`
- `E10-u-p2 s1`: `runs/failure_study/2026-11-08_14-13-49_mlp_peakon2_s1`
- `E10-u-p2 s2`: `runs/failure_study/2026-11-08_22-39-35_mlp_peakon2_s2`
- `E11-crest-p2 s0`: `runs/failure_study/2026-11-09_05-53-42_mlp_peakon2_s0`
- `E11-crest-p2 s1`: `runs/failure_study/2026-11-09_11-10-41_mlp_peakon2_s1`
- `E11-crest-p2 s2`: `runs/failure_study/2026-11-09_16-26-47_mlp_peakon2_s2`
- `E12-u-p2 s0`: `runs/failure_study/2026-11-10_10-48-19_mlp_peakon2_s0`
- `E12-u-p2 s1`: `runs/failure_study/2026-11-10_12-29-04_mlp_peakon2_s1`
- `E12-u-p2 s2`: `runs/failure_study/2026-11-10_13-56-57_mlp_peakon2_s2`
- `E12-ux-p2 s0`: `runs/failure_study/2026-11-10_10-03-12_mlp_peakon2_s0`
- `E12-ux-p2 s1`: `runs/failure_study/2026-11-10_11-42-06_mlp_peakon2_s1`
- `E12-ux-p2 s2`: `runs/failure_study/2026-11-10_13-09-11_mlp_peakon2_s2`
- `E11-crest-p1h s0`: `runs/failure_study/2026-11-09_08-28-18_mlp_peakon1p2_s0`
- `E11-crest-p1h s1`: `runs/failure_study/2026-11-09_13-45-51_mlp_peakon1p2_s1`
- `E11-crest-p1h s2`: `runs/failure_study/2026-11-09_19-02-43_mlp_peakon1p2_s2`
- `E12b-u-p1h s0`: `runs/failure_study/2026-11-10_16-06-03_mlp_peakon1p2_s0`
- `E12b-u-p1h s1`: `runs/failure_study/2026-11-10_18-14-59_mlp_peakon1p2_s1`
- `E12b-u-p1h s2`: `runs/failure_study/2026-11-10_19-43-16_mlp_peakon1p2_s2`
- `E12b-ux-p1h s0`: `runs/failure_study/2026-11-10_15-13-07_mlp_peakon1p2_s0`
- `E12b-ux-p1h s1`: `runs/failure_study/2026-11-10_17-24-03_mlp_peakon1p2_s1`
- `E12b-ux-p1h s2`: `runs/failure_study/2026-11-10_19-09-58_mlp_peakon1p2_s2`
