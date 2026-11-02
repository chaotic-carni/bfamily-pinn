# E09 plan (sections 0, 4 and 5 of ../briefs/E09_brief.md, verbatim; committed before any run)

## 0. Background (read, do not act on)

With the first-order (nonlocal) loss
$$R:=u_t+uu_x+P_x,\qquad P=G*\Big(u^2+\tfrac12u_x^2\Big),\qquad G(x)=\tfrac12e^{-|x|},$$
one peak is solved (rel $L^2$ 0.95–3.9% over 6 point sets, E07/E08). Two peaks are not: rel $L^2$ 18–23% on every point set. E09 isolates why, before any change of method.

**What the two-peak networks actually do** (E07 `p2_curves.csv`, all 3 seeds agree):
- The interaction **is** represented. The rear peak (height 2) catches the front one (0.5), and the heights exchange: at $t=8$ the front peak is about 1.9 tall and the rear one about 0.4. This is the reverse of the strong form, which merged the two peaks into one.
- The heights are low from the start: 1.973–1.977 (true 2.009) and 0.518–0.519 (true 0.537) at $t=0$. They stay low, and the gap grows: at $t=8$ they are 1.89–1.92 (true 2.01) and 0.39–0.40 (true 0.49).
- The energy $E=\int(u^2+u_x^2)\,dx$ starts at 8.37–8.39 (exact 8.5733) and falls steadily, by about 0.09 per time unit, to 7.64–7.80 at $t=8$. The fall looks roughly uniform in time, not concentrated at the closest approach ($t\approx3.17$).
- Since a peak moves at its own height, low heights mean slow peaks. At $T=8$ the front peak is at 16.13–16.23 (true 16.654) and the rear one at 9.76–9.82 (true 10.146). This lag accounts for most of the 18–23%.

The network behaves like a slightly **dissipative** Camassa–Holm: it loses energy at a steady rate and the peaks slow down.

**Loss values already known** (`ch_nonlocal`, default batch):
- exact two-peakon field: $2.5\times10^{-7}$ (E07 test; this is the quadrature floor of the $1201$-point grid);
- trained E07/E08 two-peak networks: $2$–$3\times10^{-6}$;
- near-true data fits `E03-T6-soft`: $5$–$7\times10^{-5}$ (E07 P13b).

So the exact solution scores about 10× lower than what training reaches, but the near-true **networks** that exist so far score about 20× higher. That alone does not tell whether a near-true network with a low loss exists and training misses it, or whether no reachable network beats the dissipated answer.

**Note on `n_missing` for these runs.** In the exact field both peaks are always local maxima, but the smaller one sits on a shallow shoulder: the slope on its inner side is only about 0.30 near $t=2$ and about 0.34 near $t=4$–5. A slightly blunted peak loses that maximum. So for the nonlocal runs, part of `n_missing` counts shoulders, not merged peaks. Use rel $L^2$, the trajectories and the conserved quantities as the main measures here; `n_missing` is reported but no prediction is built on it.

### Candidate causes

| id | cause | how it is tested |
|---|---|---|
| C1 | **Loss:** among networks training can reach, the dissipated answer is the minimum. | T9a ranking, T9c warm start |
| C2 | **Path:** a near-true network with a lower loss exists, and fresh training does not reach it. | T9c warm start |
| C3 | **Sampling:** the equation is only satisfied where it is checked (64 fixed times, 1201 $x$ points), and violated between. | T9a finer $x$ grid, T9b residual at dense times |
| C4 | **Interaction:** the closest approach creates the error. | T9b energy rate in the collision window, T9d two peaks that never meet |
| C5 | **Peak height:** a taller peak (stronger kink, jump of $2p$ in $u_x$) loses more energy. | T9e one peak with $p=2$ |
| C6 | **Duration:** a longer run ($T=8$ vs 5) accumulates more loss. | T9f one peak with $p=1$, $T=8$ |

---

## 4. Tests and runs

Common settings: `family=failure_study`, `dtype=float64`, `device=cuda`, `model=field_mlp` (64×4), `optim=peakon`, `eval_every=100`, `loss=ch_nonlocal`. Default `col_seed` (12345) unless stated, so the runs pair with E07.

### T9a: loss ranking (no training)

`compare` with loss `ch_nonlocal` (report `ch_nonlocal`, `ch_ic`, `ch_bc` and their sum `nl_total`):
1. On `peakon2_field_nl`, groups:
   - `exact` (reference group);
   - `near-true`: `E03-T6-soft s0..2`;
   - `trained-E07`: `E07-p2-soft s0..2`;
   - `strong-baseline`: `holden_raynaud` `peakon2_field s0..4`.
2. Each E08 point set: `peakon2_field_nl` with `case_overrides: [col_seed=cs]`, cs ∈ {101, 202, 303}, groups `exact`, `near-true` and `trained-E08` = `E08-p2 j{j}`.
3. **Finer $x$ grid:** step 1 again with `case_overrides: [nl_nx=4801]`.

### T9b: time-resolved measures (no training)

On `E07-p2-soft s0..2` and `E08-p2 j0..2` (each on its own case and point set), and `E07-p1-soft s0..2` for contrast:
- `error_vs_time` (with `at: [1, 2, 3, 4, 5, 6, 8]`; one peak: `[1, 2, 3, 4, 5]`);
- `nonlocal_residual_vs_time` with `n_t: 401`;
- `conservation` (long);
- `drift_rate` for $E$ with windows $[0.5, 8]$ (`E_rate_all`), $[2.5, 4]$ (`E_rate_coll`), $[0.5, 2.5]$ (`E_rate_pre`) and $[4, 8]$ (`E_rate_post`). One peak: $[0.5, 5]$ only.

### T9c to T9f: training runs

| run_name | test | case | start | seeds |
|---|---|---|---|---|
| `E09-T9c-warm s{k}` | T9c | `peakon2_field_nl` | `init_from: E03-T6-soft s{k}` | 0, 1, 2 |
| `E09-T9d-sep s{k}` | T9d | `peakon2sep_field_nl` | fresh | 0, 1, 2 |
| `E09-T9e-p2h s{k}` | T9e | `peakon1p2_field_nl` | fresh | 0, 1, 2 |
| `E09-T9f-long s{k}` | T9f | `peakon1T8_field_nl` | fresh | 0, 1, 2 |

That is 12 runs, `--jobs 1`. **Order:** T9c s0, T9d s0, T9e s0, T9f s0, then the same for s1 and s2. Expect 35–50 minutes each.

**Measurements for every training run:**
- the E07 set (rel $L^2$, $H^1$, loss terms both strong and nonlocal, trajectories, conservation, `wall_s`, training curves) plus the T9b measures;
- for T9c, also `init_eval` and `end_eval` from `meta.json`, and the rel $L^2$ during training from `metrics.csv` (`eval_every` = 100), so the path from the truth is visible;
- comparison groups next to them:
  - T9c with `E07-p2-soft`;
  - T9d with `E07-p2-soft` (same peaks, with interaction);
  - T9e and T9f with `E07-p1-soft`.
- one peak: `h_0`, `q_T` (true: 10 for T9e, 8 for T9f) and peak trajectories against the reference;
- T9d: per-peak trajectories against the reference.

---

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P15a | The exact solution scores well below the trained networks | T9a step 1: `ch_nonlocal` of `exact` vs the minimum over `trained-E07` | exact ≤ 0.2 × min trained |
| P15b | Between the training times the equation holds as well as at them (no sampling gap in $t$) | T9b `R2_ratio`, all 6 two-peak runs | all < 3 |
| P15c | A finer $x$ grid does not change the trained networks' loss (no sampling gap in $x$) | T9a step 3 vs step 1, `ch_nonlocal` per trained-E07 run | ratio within $[0.5, 2]$ for all 3 |
| P15d | The closest approach does not create the energy loss | T9b `E_rate_coll` / `E_rate_all`, all 6 two-peak runs | all < 2 |
| P15e | Started near the truth, training stays near it at a lower loss than fresh training (path, C2) | T9c final rel $L^2$ and `nl_total` | all 3: rel $L^2$ < 0.10 and `nl_total` < min over `E07-p2-soft` |
| P15f | Two peaks that never meet lose energy and accuracy like the interacting pair (interaction not needed) | T9d mean rel $L^2$ and mean `E_drift` vs `E07-p2-soft` means | mean rel $L^2$ ≥ 0.5 × E07 mean and mean `E_drift` ≥ 0.5 × E07 mean |
| P15g | A taller single peak loses more energy (height, C5) | T9e mean `E_drift` vs `E07-p1-soft` mean | T9e ≥ 2 × E07-p1 |
| P15h | Duration alone is not the cause (C6) | T9f rel $L^2$ and `E_drift` | all 3: rel $L^2$ < 0.05 and `E_drift` < 0.03 |

Also report, without thresholds:
- every measurement, one row per run, next to its comparison group;
- $e(t)$, $E(t)$ and `R2_t` curves (two-peak runs in one figure per quantity);
- T9c: rel $L^2$ against training step;
- T9d: per-peak positions and heights against the reference;
- `n_missing` for all two-peak runs, and for the `exact` field on the same evaluation grid;
- the T9a step-2 tables (E08 point sets).

---

