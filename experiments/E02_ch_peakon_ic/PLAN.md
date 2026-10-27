# E02 plan (sections 0, 4 and 5 of ../briefs/E02_brief.md, verbatim; committed before any run)

## 0. Context (read, do not act on)

E01 findings on peakon1 ($q_0=0$, $p_0=1$, $T=5$, exact solution $u^*=e^{-|x-t|}$, peak ends at $x=5$):

- Both the soft-IC and the hard-IC network can fit the moving peak from data (rel $L^2$ < 1%).
- The soft-IC PINN loss of those near-true networks is 0.4 to 2.0, while the trained soft-IC baselines reach about $2\times10^{-5}$. Started from the truth, PINN training moves every seed to the baseline answer: peak at about 4.8 and peak height about 0.94, already about 0.95 at $t=0$.
- Working explanation: a smooth network makes a peak of some width $\varepsilon$, and the residual of such a peak grows as it sharpens. So the PDE term rewards blunting the peak, and only the IC term resists. The lower peak then moves more slowly, because a peakon's speed equals its height.

Two things E01 did not test:

- **(a) The hard-IC collapse.** With hard IC, $u=u_0(x)+\tfrac{t}{T}N(x,t)$, the frozen kink has zero PDE loss. Does PINN training, started from a hard-IC network that fits the moving truth, collapse to the frozen peak?
- **(b) The trade-off.** If the IC term is what resists blunting, then raising its weight $\lambda_{ic}$ should give a taller peak, a faster peak and a final position closer to 5, at the cost of a higher PDE residual. And if speed follows height, the measured peak speed should equal the measured peak height along each trained solution.

---

## 4. The tests to run

### T4a: hard-IC PINN loss of near-true versus trained hard-IC networks (no training)

Use the generalised T3a script:
- case `peakon1_field_hard`
- loss `ch_field_hard` (`ch_pde` + `ch_bc`, weights 1)

Groups:
- `T2-hard`: `failure_study`, `E01-T2-hard s0..s2`
- `baseline-hard`: `holden_raynaud`, `peakon1_field_hard s0..s4`

Output `results/t4a_loss_comparison.csv`. Record `ch_pde`, `ch_bc`, `total`, `rel_l2_u`, `h1_rel_max`, `peak_pos_T`, and also $u(0,T)$ and $u(5,T)$ of each network.

### T4: hard-IC warm start from the truth, then hard-IC PINN training

| run_name | case | loss | init_from | seed |
|---|---|---|---|---|
| `E02-T4-hard s0`, `s1`, `s2` | `peakon1_field_hard` | `ch_field_hard` | matching `E01-T2-hard sK` folder | 0, 1, 2 |

### T5: IC weight sweep, soft IC, fresh initialisation

$\lambda_{ic}\in\{0.1,\ 1,\ 10,\ 100,\ 1000\}$, seeds 0 and 1. All other weights 1.
- case `peakon1_field`
- loss `ch_field` with `ch_ic` weight $\lambda_{ic}$
- no `init_from`

Run names `E02-T5-ic{w} s{k}`, with `w` written as `0.1`, `1`, `10`, `100`, `1000`.

**Order:** all T5 seed-0 runs first (in increasing $\lambda_{ic}$), then all T5 seed-1 runs. That way a partial run still gives one full sweep. Run T4a and T4 before T5.

### Post-hoc measurements (in `e02.py`, from checkpoints)

For every T4 and T5 run, plus the 5 soft baselines (`holden_raynaud`, `peakon1_field s0..s4`, treated as an extra $\lambda_{ic}=1$ group), compute with `peak_trajectory` on 201 times in $[0,T]$:
- $\hat q(t)$ and $\hat h(t)$
- mean speed $\bar v=(\hat q(4.5)-\hat q(0.5))/4$
- mean height $\bar h=$ mean of $\hat h(t)$ over $t\in[0.5,4.5]$
- $\hat h(0)$ and $\hat q(T)$
- final `ch_pde`, `ch_ic`, `ch_bc` (unweighted)
- `rel_l2_u` and `h1_rel_max`

Total: 13 training runs at about 17 minutes each, roughly 3.5 to 4 hours.

---

## 5. Pre-stated predictions and thresholds

`results/RESULTS.md`: one table per prediction with per-run values, threshold and PASS/FAIL; then the plots; then the list of run folders. No other prose.

| id | statement | measured as | threshold |
|---|---|---|---|
| P4a | The hard-IC loss prefers the trained (frozen) answer over the near-true networks | T4a: mean `total` of T2-hard versus baseline-hard | T2-hard mean $\geq$ 100 × baseline-hard mean |
| P4b | Started from the truth, hard-IC training collapses to the frozen peak | T4: end `peak_pos_T` and $u(0,T)$, $u(5,T)$ | all 3 seeds: end `peak_pos_T` $<2.5$, $u(0,T)>0.8$ and $u(5,T)<0.2$ |
| P5a | A larger IC weight gives a taller initial peak and a larger PDE residual | T5: per $\lambda_{ic}$, mean over seeds of $\hat h(0)$ and of `ch_pde` | both increase monotonically over $\lambda_{ic}=0.1\to1000$ |
| P5b | A larger IC weight gives a final peak position closer to 5 | T5: per $\lambda_{ic}$, mean over seeds of $\lvert\hat q(T)-5\rvert$ | decreases monotonically over $\lambda_{ic}=0.1\to100$ ($\lambda_{ic}=1000$ reported, no threshold) |
| P5c | The PINN's peak moves at the speed equal to its own height | every T5 run and every soft baseline: $\lvert\bar v-\bar h\rvert/\bar h$ | $<0.03$ for every run |
| P5d | The E01 baseline answer is reproduced at $\lambda_{ic}=1$ | `E02-T5-ic1 s0,s1` versus the 5 baselines: $\hat q(T)$ | both T5-ic1 values inside [min − 0.05, max + 0.05] of the baseline values |

Also report, without thresholds:
- a plot of $\hat q(t)$ and $\hat h(t)$ for all T5 runs (colour by $\lambda_{ic}$) with the true $q=t$, $h=1$;
- a plot of $\bar v$ against $\bar h$ for all runs, with the line $\bar v=\bar h$;
- the T4 `peak_pos_T` and `rel_l2_u` curves over training steps.

---

