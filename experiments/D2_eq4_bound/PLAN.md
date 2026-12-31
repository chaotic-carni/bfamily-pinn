# D2: the Eq. (4) bound on trained networks

Run with `python -m bpinn.sweep experiments/D2_eq4_bound/spec.yaml`. No training: it only measures the paper's saved networks, so `runs/failure_study/` must hold the v0.3 run zip and the two E15 seed-2 runs first. One peak: E12b-u-p1h (control), E15-erate01-p1h (penalty). Two peaks: E12-u-p2 (control), E14-erate01, E14-erate1 (penalty). Three peaks: E15-u-p3 (control), E15-erate01-p3 (penalty). Seeds 0-2 each, 21 networks.

## Why

The revised paper's Eq. (4) bounds the leak of a conserved quantity by Cauchy-Schwarz:
$$\Big|\int \frac{\delta Q}{\delta u} R\,dx\Big| \le \Big\|\frac{\delta Q}{\delta u}\Big\|_{L^2}\,\|R\|_{L^2}.$$
For the energy, $\delta E/\delta u = 2m$ with $m = u - u_{xx}$, so the leak is $2\int mR\,dx$ (the D1 identity) and the bound is $\|2m\|\,\|R\|$. Prof. Saha asked to see it on the paper's own networks.

## What is measured

`energy_budget` (bpinn/analysis/measure.py) now also returns, at each of 161 times, $\|2m\|$ (`norm_2m`), $\|R\|$ (`norm_R`), their product (`leak_bound`) and `leak_bound_ratio` = |leak| / bound, with the same 4801-point trapezoid weights as the leak, plus time means of each, the maximum ratio, and the bound as an energy drift over [0, T]: `drift_allowed` = (integral of the bound dt) / E(0), the most the bound permits, against `drift_leak` = (integral of |leak| dt) / E(0). R is the first-order residual the loss uses.

## What to read

The bound cannot fail, so D2a only checks the code. The informative numbers are the drift the bound permits against the drift that happens (can a residual this small certify the energy?), how much of the bound each network uses, and whether the penalty lowers the leak by shrinking $\|R\|$ or by turning R away from m.
