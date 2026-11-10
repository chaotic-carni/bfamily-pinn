# E12: predicting $u_x$ instead of $u$

Brief: `../briefs/E12_brief.md`. Representation and measures: section 6 of `docs/STRUCTURE.md` ("The $u_x$ representation") and the measure table of section 13. Spec: `spec.yaml`.

Sections 0, 4 and 5 of the brief, verbatim:

## 0. Background (read, do not act on)

With the first-order loss $R=u_t+uu_x+P_x$, $P=G*(u^2+\tfrac12u_x^2)$, two peaks remain at 14–17% error even with IC points at the crests (E11). E11 showed:
- the start is now nearly right (tall crest 0.5–0.8% low);
- **the crests lose height steadily during the run** (energy drift 7–8%, error growing linearly in time). Through speed = height, that becomes lag.

A candidate cause is that the network gradually rounds the crest as it moves it.

**E12 question (Prof. Challa's second suggestion):** does predicting $w\approx u_x$ instead of $u$ keep the crests sharper and reduce the in-run height loss?

**Why it might.** For $u=\sum_ip_ie^{-|x-q_i|}$, $u_x$ jumps by exactly $-2p_i$ at crest $i$. A tanh network represents a jump with a single steep unit, which may be easier to keep sharp than a pointed tip.

**Why it might not.** E10 showed that changing the representation can backfire. E09 to E11 point to the loss and the start, not to representation, as the main causes so far.

**Representation.**
$$u(x,t)=\int_{x_{\min}}^{x}w(y,t)\,dy,$$
with $u(x_{\min},t)=0$. The tails decay like $e^{-8}\approx3\times10^{-4}$ at the domain ends. The right end $u(x_{\max},t)=\int w\,dy\approx0$ is enforced by the existing boundary term `ch_bc`. Then $u_x=w$ and $u_t=\int_{x_{\min}}^{x}w_t\,dy$. The initial condition stays a loss term, using the **crest IC layout** from E11 (the new baseline).



## 4. Tests and runs

Common settings: as the E11 crest runs (read from an E11 crest run's saved `config.yaml`), except for the optimiser, which is set by rule D3.

### T0: $x$-step check (no training, run by the chain)

`ux_reconstruction` with `nq: [1200, 2400, 4800]` on:
- `E11-crest-p2 s0..2` and `E11-crest-p1h s0..2`;
- the exact two-peakon field (reported only, not used for the rule).

**Rule D2:** $M$ = 1200 if `rec_rel_l2_nq1200` < 0.005 for all six networks; else $M$ = 2400 if `rec_rel_l2_nq2400` < 0.005 for all six; else $M$ = 4800. Each value is a multiple of `nl_nx - 1` = 1200.

**Rule D3 (optimiser):**
- If R05 created `configs/optim/peakon_fast.yaml`, every E12 run uses it, and E12 trains its own control arm with it (table below).
- Otherwise every E12 run uses `peakon`, there is no control arm, and the control groups are the E11 crest runs.
- Record which applied in `PLAN.md`.

### Runs

| run_name | case | seeds | when |
|---|---|---|---|
| `E12-ux-p2 s{k}` | `peakon2_field_nl_dense_iccrest_ux` | 0, 1, 2 | always |
| `E12-ux-p1h s{k}` | `peakon1p2_field_nl_dense_iccrest_ux` | 0, 1, 2 | always |
| `E12-u-p2 s{k}` | `peakon2_field_nl_dense_iccrest` | 0, 1, 2 | only if D3 uses `peakon_fast` |
| `E12-u-p1h s{k}` | `peakon1p2_field_nl_dense_iccrest` | 0, 1, 2 | only if D3 uses `peakon_fast` |

**Order:** all seed-0 runs, then seed 1, then seed 2. `--jobs` per R05's recommendation if it recommends 2; otherwise 1. Record which.

**Control group for every comparison below:** `E12-u-*` if trained, else `E11-crest-*`.

**Measurements:** the E11 set (accuracy, losses, starting heights, lags, `error_vs_time`, `nonlocal_residual_vs_time`, conservation, `drift_rate`, `ic_at_crests`, `wall_s`, training curves), plus `right_end` and `crest_sharpness`, for every E12 run and the control group. Also run `crest_sharpness` on `E10-u-*` and `E11-crest-*` for reference.



## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P18a | The chosen $x$ step rebuilds trained networks accurately | T0 `rec_rel_l2_nq{M}`, six networks | all < 0.005 |
| P18b | The right-end condition holds | `right_end`, all `E12-ux` runs | all < 0.01 |
| P18c | Predicting $u_x$ keeps the tall crest sharper | `jump_ratio_mean`, `ux` vs control, paired by seed, both cases | all 6: `ux` closer to 1 than control |
| P18d | It reduces the in-run energy loss | `E_drift`, `ux` vs control, paired by seed, two peaks | all 3: `ux` < 0.8 × control |
| P18e | It lowers the error | rel $L^2$ ratio `ux` / control, paired by seed, both cases | all 6 < 0.8 |

Also report, without thresholds:
- every measurement next to the control;
- $e(t)$, $E(t)$, `R2_t`, crest heights and the $u_x$ jump against time (one figure per quantity and case);
- training curves;
- `wall_s`;
- the full T0 table.



## Implementation notes

- T0 is the spec step `t0` (`ux_reconstruction`, `nq: [1200, 2400, 4800]`). $\tilde u$ starts from $\tilde u(x_{\min},t)=0$, as the representation does, so the network's own value at $x_{\min}$ counts as rebuild error. For the exact field the rule is first order (its $u_x$ jumps at the crests); its row is reported only.
- Control group: arm `control` in `p2.csv` / `p1.csv` (`E12-u-*` if trained, else `E11-crest-*`).
- `crest_sharpness`: crests from `peaks_trajectory` (two peaks, `min_height` 0.05) or `peak_trajectory` (one peak), matched left to right to the reference peakons; "tallest" = the crest with the largest exact $p_i(t)$ at each time; times with a crest missing are left out (`jump_ratio_n` counts the times averaged). Reference rows (exact field, `E10-u-*`, `E11-crest-*`) in `sharp_p2.csv` / `sharp_p1.csv`.
- P18c "closer to 1" is checked as $|\text{ux}-1|-|\text{control}-1|<0$.
- Order of the runs: `E12-ux-p2`, `E12-ux-p1h`, `E12-u-p2`, `E12-u-p1h` for seed 0, then seed 1, then seed 2.

## Choices (D2, D3, jobs)

Written by the chain (`../E12_chain.sh`, step 5) after T0.

Applied 2026-11-10 from `results/t0.csv`:

| group | run_name | rec_rel_l2_nq1200 | rec_rel_l2_nq2400 | rec_rel_l2_nq4800 |
|---|---|---|---|---|
| exact | reference | 5.114e-02 | 2.465e-02 | 1.261e-02 |
| E11-crest-p2 | E11-crest-p2 s0 | 3.937e-04 | 2.637e-04 | 2.534e-04 |
| E11-crest-p2 | E11-crest-p2 s1 | 3.330e-04 | 1.695e-04 | 1.536e-04 |
| E11-crest-p2 | E11-crest-p2 s2 | 3.305e-04 | 1.007e-04 | 6.377e-05 |
| E11-crest-p1h | E11-crest-p1h s0 | 5.475e-04 | 4.369e-04 | 4.289e-04 |
| E11-crest-p1h | E11-crest-p1h s1 | 4.215e-04 | 2.044e-04 | 1.823e-04 |
| E11-crest-p1h | E11-crest-p1h s2 | 5.577e-04 | 2.409e-04 | 2.174e-04 |

- **D2:** $M$ = 1200 (`ux_nq: 1200` in `configs/case/peakon2_field_nl_dense_iccrest_ux.yaml` and `configs/case/peakon1p2_field_nl_dense_iccrest_ux.yaml`; P18a checks `rec_rel_l2_nq1200`).
- **D3:** `configs/optim/peakon_fast.yaml` exists (created by R05): every E12 run uses `optim=peakon_fast`, and E12 trains the control arm `E12-u-*` with it (control group: `E12-u-*`).
- **jobs:** R05 `decision.json` `jobs2` = False: `--jobs 1`.
