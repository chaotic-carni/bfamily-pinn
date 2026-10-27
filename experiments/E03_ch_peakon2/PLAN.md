# E03 plan (sections 0, 4 and 5 of ../briefs/E03_brief.md, verbatim; committed before any run)

## 0. Context (read, do not act on)

E01 and E02, on one peakon, found:
- the network can represent the answer;
- the strong-form Camassa–Holm loss prefers a blunted, lower peak;
- the peak then moves at a speed equal to its own (wrong) height;
- raising the IC weight $\lambda_{ic}$ sharpens the start, but at $\lambda_{ic}\ge100$ the height stops being constant in time.

E03 asks whether the same holds for two interacting peaks.

**Case `peakon2`** ($b=2$, $T=8$): $q_0=(0,4)$, $p_0=(2,0.5)$. The tall peak catches up with the short one, they come closest near $t\approx3.2$ (gap about 1), and the momentum passes forward. By $T=8$ the front peak has height about 2.0 and the back peak about 0.5. Training domain $x\in[-8,\,\max_t q_2+8]$. The September baselines on this case:
- soft IC (`peakon2_field s0..s4`): rel $L^2\approx0.68$
- hard IC (`peakon2_field_hard s0..s4`): rel $L^2\approx1.26$

Facts used by the tests:
- **Peak speed rule.** For $u=\sum_j p_je^{-|x-q_j|}$, each peak moves with the fluid speed at its tip: $\dot q_i=u(q_i,t)$. This holds during the interaction too. The tip value $u(q_i)$ is the local maximum of $u$ at that peak.
- **Conserved quantities of Camassa–Holm:**
  - mass $M(t)=\int u\,dx$, exact value $2\sum_i p_i=5$;
  - energy $E(t)=\int (u^2+u_x^2)\,dx$, exact value the squared $H^1$ norm of the initial peakon sum (use `bpinn.physics.norms.h1_norm_sq`).

  Both should stay constant in time.

---

## 4. The tests to run

Run them in this order.

### T6: can each network represent two interacting peaks? (data only)

| run_name | case | loss | seed |
|---|---|---|---|
| `E03-T6-soft s0..s2` | `peakon2_field_data` | `field_data` | 0, 1, 2 |
| `E03-T6-hard s0..s2` | `peakon2_field_hard_data` | `field_data` | 0, 1, 2 |

### T6a: PINN loss of near-true networks versus the trained baselines (no training)

Use the generalised loss-comparison script twice:
1. case `peakon2_field`, loss `ch_field`. Groups: `T6-soft` (`E03-T6-soft s0..s2`) and `baseline` (`holden_raynaud`, `peakon2_field s0..s4`). Output `results/t6a_soft.csv`.
2. case `peakon2_field_hard`, loss `ch_field_hard`. Groups: `T6-hard` and `baseline-hard` (`peakon2_field_hard s0..s4`). Output `results/t6a_hard.csv`.

### T7: soft warm start from the truth, then PINN training

`E03-T7-soft s0..s2`: case `peakon2_field`, loss `ch_field`, `init_from` the matching `E03-T6-soft sK`, seeds 0, 1, 2.

### T8: IC weight, soft IC, fresh initialisation

Case `peakon2_field`, loss `ch_field` with the `ch_ic` weight overridden:
- `E03-T8-ic1 s0` (reproduction check against `peakon2_field s0`);
- `E03-T8-ic10 s0`, `E03-T8-ic100 s0`;
- `E03-T8-ic10 s1`, `E03-T8-ic100 s1`.

Run them in that order.

Total: 6 data runs (about 4 min each) and 8 PINN runs (about 17 min each), roughly 2.5 to 3 hours.

### Post-hoc measurements (in `e03.py`, from checkpoints)

For every T6, T7 and T8 run, the 5 soft baselines and the 5 hard baselines, on 401 times in $[0,8]$:
- `peaks_trajectory` with `n_peaks=2`. From it:
  - each peak's speed $\hat v_i(t)$ by central difference over $\pm0.1$;
  - the per-peak relative speed error $|\hat v_i-\hat h_i|/\hat h_i$, then its median over all times where both peaks are found and $t\in[0.2,7.8]$;
  - the final positions $\hat q_i(8)$ and final heights;
  - the number of times where fewer than 2 peaks are found.
- `conserved_quantities`. From it:
  - $M(0)$ and $E(0)$ relative to the exact values;
  - the maximum relative drifts $\max_t|M(t)-M(0)|/M(0)$ and $\max_t|E(t)-E(0)|/E(0)$.
- final `rel_l2_u`, `h1_rel_max` and unweighted loss terms.

**Also, with no threshold:** compute the conservation quantities for all E01 and E02 peakon1 runs and the 5 peakon1 soft baselines, into `results/peakon1_conservation.csv`. This is a cheap retrospective check of the same physical property.

---

## 5. Pre-stated predictions and thresholds

| id | statement | measured as | threshold |
|---|---|---|---|
| P6a | Both networks can represent two interacting peaks | T6 soft and hard: final `rel_l2_u` and $\lvert\hat q_i(8)-q_i(8)\rvert$ | all 6 runs: `rel_l2_u` $<0.05$, both peak position errors $<0.1$ |
| P6b | The soft PINN loss prefers the baseline answers over near-true networks | `t6a_soft`: mean `total` | T6-soft mean $\geq$ baseline mean |
| P6c | The hard PINN loss prefers the baseline (frozen) answers even more strongly | `t6a_hard`: mean `total` | T6-hard mean $\geq 100\times$ baseline-hard mean |
| P6d | Started from the truth, soft PINN training leaves it | T7: start versus end `rel_l2_u` (`init_eval`, `end_eval`) | all 3 seeds: end $>2\times$ start |
| P6e | It ends near the baseline answer | T7 end `rel_l2_u` versus the 5 soft baselines | all 3 seeds inside [min − 0.1, max + 0.1] of the baseline values |
| P7a | Each PINN peak moves at the fluid speed at its own tip | median per-peak relative speed error, for every T7 run, T8 run and soft baseline | $<0.05$ for both peaks in every run |
| P7b | The PINN loses energy at the start (blunting) | $E(0)$ relative to exact, soft baselines | all 5 below exact by more than 1% |
| P8a | IC weight 10 is better than 1 on two peaks | T8 `rel_l2_u`, ic10 s0/s1 versus the soft baseline mean | both ic10 runs below the baseline mean |
| P8b | IC weight 100 breaks energy conservation more than 10 | T8 max relative drift of $E$ | for each seed: ic100 drift $>$ ic10 drift |
| P8c | Reproduction | `E03-T8-ic1 s0` versus `peakon2_field s0`: final `rel_l2_u` | equal to 4 decimal places |

Also report, without thresholds:
- the trajectories $\hat q_i(t)$ and $\hat h_i(t)$ of all runs against the reference;
- $M(t)$ and $E(t)$ curves for all runs;
- the hard baselines' peak positions (to see whether both peaks are frozen);
- the T7 `rel_l2_u` curves over training.

`RESULTS.md`: one table per prediction with per-run values, threshold and PASS/FAIL; then the plots; then the run folder list. No prose.

---

