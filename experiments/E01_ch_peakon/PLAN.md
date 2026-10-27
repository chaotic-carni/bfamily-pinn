# E01 plan (sections 0, 4 and 5 of ../briefs/E01_brief.md, verbatim; committed before any run)

## 0. Context (read, do not act on)

The plain field PINN (`case=peakon1_field[_hard]`, `model=field_mlp`, `loss=ch_field[_hard]`, `optim=peakon`: Adam 5000 iters lr 1e-3, then L-BFGS 200 iters) reaches a tiny loss but a wrong answer. Existing runs in `reports/holden_raynaud/field_runs.csv`, 5 seeds each:

| variant | final loss | rel L2 of u |
|---|---|---|
| hard IC, peakon1 | ~1e-8 | ~1.10 |
| soft IC, peakon1 | ~2e-5 | ~0.10 |

Case peakon1: $q_0=0$, $p_0=1$, $b=2$, $T=5$. The exact solution is $u^*(x,t)=e^{-|x-t|}$ (the peak moves at speed $\dot q = p = 1$, so it ends at $x=5$). The x-domain built by `peakon_field_case` is $[-8, 13]$.

Three candidate causes are being separated:

- **C1, the loss cannot see the motion.** For any $u=p(t)e^{-|x-q(t)|}$, away from the peak $u_{xx}=u$, so $u_t-u_{xxt}=0$, and $3uu_x-2u_xu_{xx}-uu_{xxx}=0$. So the strong-form residual is exactly 0 off the peak for every trajectory $q(t),p(t)$ (frozen, wrong speed, wrong height).
- **C2, the network cannot represent the answer.** With hard IC, $u=u_0(x)+\tfrac{t}{T}N(x,t)$ and $N$ smooth: the kink of $u_0$ is pinned at $x=0$ and a smooth $N$ cannot move it.
- **C3, optimisation.** The loss does prefer the truth but training does not find it.
- **C4, sampling.** For a smoothed peak of width $\varepsilon$ (which is all a smooth network can make), the part of the residual that depends on the speed is concentrated in a strip $|x-q(t)|\lesssim\varepsilon$. In expectation this signal may be strong, but 3000 random collocation points put only about $290\,\varepsilon$ points in that strip, so the training loss may not see it.

E01 measures; it does not fix anything. No weak-form losses, no extra data points at $t>0$, no new architectures.

---

## 4. The tests to run

### T1: loss as a function of the peak speed (no training)

Script: `python -m bpinn.diagnostics.t1_loss_vs_speed` writing `experiments/E01_ch_peakon/results/t1_loss_vs_speed.csv` and `t1_loss_vs_speed.png`.

- Batch: `peakon_field_case` of `peakon1_field.yaml` (soft IC, the real collocation points).
- $c \in \{0, 0.1, 0.2, \dots, 2.0\}$ (21 values), $\varepsilon \in \{0, 0.3, 0.1, 0.03, 0.01\}$.
- For each $(c,\varepsilon)$ record: `ch_pde`, `ch_ic`, `ch_bc` on the collocation points (via `loss_terms_of_field`), and `dense_grid_pde_loss`.
- **Quadrature version (the expected value, no sampling):** because $u_{c,\varepsilon}$ is a travelling wave, its residual depends only on $d=x-ct$. Add `travelling_residual_integral(c, eps)` in `bpinn/diagnostics/loss_eval.py`: evaluate `ch_residual_of_field` at points $x=d+c\,t_0$, $t=t_0=2.5$ for $d$ on a uniform grid over $[-10,10]$ with spacing $\min(\varepsilon/50,\,10^{-3})$ (for $\varepsilon=0$, spacing $10^{-3}$ and drop the point $d=0$), and return $I(c,\varepsilon)=\int r(d)^2\,dd$ by the trapezoid rule. Record `I` in the CSV.
- Also record `n_strip`: the number of collocation points with $|x-c\,t|<3\varepsilon$ (for $\varepsilon>0$).
- Plot: one panel per $\varepsilon$, `ch_pde` (log scale) against $c$, both the collocation and dense-grid versions, vertical line at the true $c=1$.

### T2: can each network represent the true solution? (supervised, no PDE)

Optimiser: the existing `optim=peakon` (the same stages the baseline field runs used). `eval_every: 500`.

| run_name | case | loss | seed |
|---|---|---|---|
| `E01-T2-soft s0`, `s1`, `s2` | `peakon1_field_data` | `field_data` | 0, 1, 2 |
| `E01-T2-hard s0`, `s1`, `s2` | `peakon1_field_hard_data` | `field_data` | 0, 1, 2 |

### T3a: loss at a near-true network versus loss at the PINN's answer (no training)

Script: `python -m bpinn.diagnostics.t3a_loss_comparison`, writing `results/t3a_loss_comparison.csv`.

For each network below, evaluate the **standard soft-IC PINN loss** (`ch_pde`, `ch_ic`, `ch_bc`, weights 1, on the `peakon1_field` batch), plus `rel_l2_u`, `h1_rel_max` and `peak_pos_T`:
- the three `E01-T2-soft` networks (fitted to the truth);
- the five existing soft-IC baseline networks in `runs/holden_raynaud/` with `run_name` `peakon1_field s0` … `s4` (read-only; do not modify those folders).

Also record `ch_pde` of the exact kink $u^*$ itself (from T1, $c=1,\varepsilon=0$).

### T3: warm start from the truth, then train on the PINN loss

| run_name | case | loss | init_from | seed |
|---|---|---|---|---|
| `E01-T3-soft s0`, `s1`, `s2` | `peakon1_field` | `ch_field` | the matching `E01-T2-soft sK` run folder | 0, 1, 2 |

`optim=peakon` as in T2, `eval_every: 100` (finer, to see when any drift starts).

Total: 9 training runs at roughly 17 min each, about 2.5 to 3 hours, sequential on the GPU.

---

## 5. Pre-stated predictions and thresholds (PASS/FAIL is computed mechanically)

`results/RESULTS.md` must contain one table per prediction: the measured values (per seed where relevant), the threshold, and PASS or FAIL. Nothing else besides the figures and a list of the run folders used.

| id | statement | measured as | threshold |
|---|---|---|---|
| P1a | The PINN loss is blind to the speed for the exact kink | `ch_pde` at $\varepsilon=0$ for all 21 values of $c$ (collocation and dense grid) | all $< 10^{-10}$ |
| P1b | With a smoothed peak the expected loss does see the speed, with its minimum near the true speed | for each $\varepsilon>0$: $\arg\min_c I(c,\varepsilon)$ | within $\pm 0.25$ of 1 for every $\varepsilon>0$ |
| P1c | In expectation the speed signal gets stronger as the peak sharpens | for each $\varepsilon>0$: quadrature contrast $K_I(\varepsilon)=I(0,\varepsilon)/\min_c I(c,\varepsilon)$ | $K_I$ increases monotonically as $\varepsilon$ goes 0.3 → 0.01 |
| P1d | The random collocation points stop measuring that signal when the peak is sharp | collocation contrast $K_{col}(\varepsilon)=\text{ch\_pde}(0,\varepsilon)/\min_c\text{ch\_pde}(c,\varepsilon)$, compared with $K_I$ | $|K_{col}/K_I-1|<0.5$ at $\varepsilon=0.3$ **and** $>0.5$ at $\varepsilon=0.01$ |
| P2a | The hard-IC network cannot represent the moving peak | `E01-T2-hard`: final `rel_l2_u` and `peak_pos_T` | all 3 seeds: `rel_l2_u` $> 0.3$ |
| P2b | The soft-IC network can | `E01-T2-soft`: final `rel_l2_u`, `peak_pos_T` | all 3 seeds: `rel_l2_u` $< 0.05$ and $|$`peak_pos_T`$-5| < 0.1$ |
| P3a | The PINN loss does not prefer the near-true network | T3a: mean total soft-IC PINN loss of the 3 T2-soft networks versus the 5 baselines | T2-soft mean $\geq$ baseline mean |
| P3b | Starting from the truth, PINN training drifts away from it | `E01-T3-soft`: `peak_pos_T` and `rel_l2_u`, start versus end | all 3 seeds: $|$end `peak_pos_T` $-5| > 0.5$ **or** end `rel_l2_u` $> 2\times$ start |

Also always report, without a threshold: the T1 table of $I(c,\varepsilon)$ and `n_strip`; for P3b, the full `peak_pos_T` and `rel_l2_u` curves over training steps (one plot, three seeds), and for the baselines in T3a their `peak_pos_T`.

If P2b fails, the summary must print in bold at the top of `RESULTS.md`: "P2b failed: T3 and P3a are not interpretable as planned." (P3a and P3b assume the soft network can hold the truth.)

---

