# E10: predicting $u_t$ instead of $u$ (exact initial condition)

Sections 0, 4 and 5 of brief E10 (2026-11-03), verbatim, followed by the D1 choice.

## 0. Background (read, do not act on)

With the first-order loss
$$R=u_t+uu_x+P_x,\qquad P=G*\Big(u^2+\tfrac12u_x^2\Big),\qquad G(x)=\tfrac12e^{-|x|},$$
two peaks still reach 18–23% error (E07/E08). E09 found that:
- the error is mostly kinematic. Each crest starts slightly too low (by 1.1–1.5% for a crest of height about 2, by 0.4% for height 1), so it moves slightly too slowly (a crest moves at its height), and its lag grows linearly in time;
- the residual is concentrated at $t\approx0$, where the soft initial condition hands over to the dynamics, and at the closest approach. When the 64 random training times miss these windows, the violation there is almost free (`R2_ratio` up to 119);
- the collision accounts for only about 17% of the error.

**E10 question (Prof. Challa's suggestion):** does predicting $u_t$ instead of $u$, with the solution rebuilt as
$$u(x,t)=u_0(x)+\int_0^t v(x,s)\,ds,\qquad v\approx u_t,$$
fix the starting-height deficit and the lag that follows? $u(x,0)=u_0(x)$ holds exactly for any weights, so there is no handover from an initial-condition term.

This is different from the hard-IC form $u=u_0+\tfrac tT N$, which failed on two peaks (E07, 91–99%). There, the network has to cancel the fixed kinks of $u_0$ with a factor that vanishes at $t=0$. Here, integrating a moving jump of $v$ over time creates the kink at the new position and removes it from the old one by itself.

**The numerical catch.** For a moving crest, $u_t=-c\,u_x$ jumps by $2pc$ (up to 8 here) when the crest passes a point. The time integral must therefore resolve the crossing, which lasts about $\varepsilon/c$ for a crest rounded over width $\varepsilon$. This is done on a shared uniform time grid with a cumulative trapezoid rule, and T0 measures which step is fine enough.

**Controls.** The $u_t$ arm needs uniform dense times. Dense times starting at $t=0$ also close the E09 time gaps, so two controls use the **same** time grid:
- the current method (predict $u$, soft IC), to separate dense sampling from the representation;
- the current method with IC weight 10, to separate "exact IC" from "a strong pull towards the IC" (E02 showed the IC weight sets the starting height).


## 4. Tests and runs

Common settings: `family=failure_study`, `dtype=float64`, `device=cuda`, `model=field_mlp` (64×4), `optim=peakon`, `eval_every=100`.

### T0: time-step check (no training, before the spec is final)

`ut_reconstruction` with `nq: [100, 200, 400, 800]` on:
- `E07-p2-soft s0..2` (two peaks, $T=8$);
- `E09-T9e-p2h s0..2` (one peak $p=2$, $T=5$);
- the exact two-peakon field (reference row of `peakon2_field_nl`).

**Rule D1:** let $N=200$ if `rec_rel_l2_nq200` < 0.005 for **all six networks**; otherwise $N=400$. Use the same $N$ for every arm and both cases. Record the choice, with the numbers, in `PLAN.md`. The exact field is reported but not used for D1, since its sharp jump is not what a network produces.

### Smoke test (after D1, before launch)

Run 30 Adam steps of each of the three arms on `peakon2` (`family=sandbox`). Record s/step and peak GPU memory (`nvidia-smi`). If peak memory is above 5.2 GB in any arm and $N=400$, switch to $N=200$ for everything and record that in `PLAN.md`. If it is still above 5.2 GB at $N=200$, stop and report. Report the projected total time.

### Runs

| run_name | case | loss | seeds |
|---|---|---|---|
| `E10-ut-p2 s{k}` | `peakon2_field_nl_ut` | `ch_nonlocal` | 0, 1, 2 |
| `E10-u-p2 s{k}` | `peakon2_field_nl_dense` | `ch_nonlocal` | 0, 1, 2 |
| `E10-ic10-p2 s{k}` | `peakon2_field_nl_dense` | `ch_nonlocal_ic10` | 0, 1, 2 |
| `E10-ut-p1h s{k}` | `peakon1p2_field_nl_ut` | `ch_nonlocal` | 0, 1, 2 |
| `E10-u-p1h s{k}` | `peakon1p2_field_nl_dense` | `ch_nonlocal` | 0, 1, 2 |
| `E10-ic10-p1h s{k}` | `peakon1p2_field_nl_dense` | `ch_nonlocal_ic10` | 0, 1, 2 |

That is 18 runs, `--jobs 1`. **Order:** all six seed-0 runs (ut-p2, u-p2, ic10-p2, ut-p1h, u-p1h, ic10-p1h), then seed 1, then seed 2.

**Measurements** for every E10 run, with comparison groups `E07-p2-soft` (two peaks) and `E09-T9e-p2h` (one peak, $p=2$), the earlier runs with 64 random times:
- the E09 set: rel $L^2$, $H^1$, loss terms (`ch_nonlocal`, `ch_ic`, `ch_bc`, and the strong `ch_field` total), `error_vs_time` (`at`: two peaks [1, 2, 4, 6, 8], one peak [1, 2, 3, 4, 5]), `nonlocal_residual_vs_time` with `n_t` 401, conservation, `drift_rate` (same windows as E09), `wall_s`, training curves;
- two peaks: `peaks_trajectory` (`min_height` 0.05) with reference, `n_missing` over $[1,7]$, `peak_pos_T`;
- one peak: `peak_trajectory` with reference, `h_0` and `q_T` (true 10);
- **starting heights:**
  - two peaks: `h0_front` and `h0_rear`, the heights at $t=0$ of the tall and the short crest, true 2.009 and 0.537. Read them from the trajectory at $t=0$; add a generic `heights_at` measure if `height_at` handles only one peak;
  - one peak: `h_0`, true 2;
- **position lag at $T$:**
  - two peaks: `lag_front` and `lag_rear` = reference minus network position of each crest at $T$ (true 16.654 and 10.146);
  - one peak: `lag` = $10-\hat q(T)$;
- `ch_ic` at the end of training.

---

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P16a | The chosen time step rebuilds trained networks accurately | T0 `rec_rel_l2_nq{N}`, the six networks | all < 0.005 |
| P16b | The $u_t$ arm starts exactly right | `E10-ut-*`: `ch_ic` and starting heights | all 6: `ch_ic` < $10^{-20}$; every starting height within 0.2% of truth |
| P16c | Predicting $u_t$ beats predicting $u$ on the same dense times | rel $L^2$ ratio `ut` / `u`, paired by seed, both cases | all 6 ratios < 0.7 |
| P16d | An exact IC beats a strong IC pull | rel $L^2$ ratio `ut` / `ic10`, paired by seed, both cases | mean ratio per case < 0.8 |
| P16e | IC weight 10 raises the starting height | `ic10` vs `u`: starting height of the tall crest (`h0_front`, `h_0`), paired by seed | all 6: `ic10` closer to truth than `u` |
| P16f | Dense uniform times alone help two peaks a little (time gaps, E09 C3) | mean rel $L^2$ of `E10-u-p2` vs `E07-p2-soft` | ratio < 0.9 |
| P16g | The front crest's lag is at least halved by predicting $u_t$ | `lag_front` (two peaks), `lag` (one peak), `ut` vs `u`, paired by seed | all 6: `ut` < 0.5 × `u` |
| P16h | Energy holds better when predicting $u_t$ | `E_drift`, `ut` vs `u`, two peaks, paired by seed | all 3: `ut` < `u` |

Also report, without thresholds:
- every measurement, one row per run, next to its comparison group;
- $e(t)$, $E(t)$, `R2_t` and crest heights $h_i(t)$ against the reference (one figure per quantity and case, all arms);
- training curves;
- `wall_s` per arm;
- the full T0 table, including the exact field and `nq` 800.

---

---

## D1 choice (T0 measured 2026-11-03, before the spec was final)

T0 output: `ut_reconstruction` with `nq: [100, 200, 400, 800]`, at code commit 5256c61. The `t0` step of `spec.yaml` repeats it into `results/t0.csv`.

| network | `rec_rel_l2_nq100` | `rec_rel_l2_nq200` | `rec_rel_l2_nq400` | `rec_rel_l2_nq800` |
|---|---|---|---|---|
| exact two-peakon field (reported, not used) | 2.149e-01 | 1.091e-01 | 5.430e-02 | 2.747e-02 |
| `E07-p2-soft s0` | 5.705e-02 | 4.762e-03 | 9.989e-04 | 2.454e-04 |
| `E07-p2-soft s1` | 7.655e-02 | 6.382e-03 | 1.050e-03 | 2.579e-04 |
| `E07-p2-soft s2` | 6.838e-02 | 5.796e-03 | 1.023e-03 | 2.516e-04 |
| `E09-T9e-p2h s0` | 4.587e-02 | 2.703e-03 | 5.625e-04 | 1.389e-04 |
| `E09-T9e-p2h s1` | 6.009e-02 | 3.778e-03 | 5.880e-04 | 1.453e-04 |
| `E09-T9e-p2h s2` | 5.802e-02 | 5.435e-03 | 6.085e-04 | 1.491e-04 |

`rec_rel_l2_nq200` is $\geq 0.005$ for `E07-p2-soft s1`, `E07-p2-soft s2` and `E09-T9e-p2h s2`, so it is not below 0.005 for all six networks. **Rule D1: $N=400$.** The four case configs use `ut_nq: 400` (the two `_ut` cases) and `nl_nt: 401` (all four).

## Smoke test (2026-11-03): stopped before launch

30 Adam steps of each arm on `peakon2` (`family=sandbox`, `optim=adam`, `eval_every=0`, seed 0), peak GPU memory from `nvidia-smi` sampled every 0.2 s (card: 6144 MiB). `wall_s` includes the start and end evaluations.

| N | arm | case, loss | peak memory (MiB) | `wall_s` |
|---|---|---|---|---|
| 400 | ut | `peakon2_field_nl_ut`, `ch_nonlocal` | 5979 | 159.2 |
| 400 | u | `peakon2_field_nl_dense`, `ch_nonlocal` | 5971 | 35.9 |
| 400 | ic10 | `peakon2_field_nl_dense`, `ch_nonlocal_ic10` | 5971 | 36.1 |
| 200 | ut | as above, `nl_nt` 201, `ut_nq` 200 | 5549 | 27.6 |
| 200 | u | as above, `nl_nt` 201 | 3173 | 20.6 |
| 200 | ic10 | as above, `nl_nt` 201 | 3176 | 22.0 |
| (64 random times) | base | `peakon2_field_nl`, `ch_nonlocal` | 1191 | 12.7 |

Peak memory is above 5.2 GB in every arm at $N=400$, so the rule switched to $N=200$; at $N=200$ the `ut` arm is still above 5.2 GB. Per the brief, the experiment stopped here and was not launched. The configs and the spec keep the D1 choice $N=400$.

## Local-run settings (R03)

Brief R03, run unattended by `../R03_chain.sh` (log `../R03_chain.log`). GPU: RTX 3060 Laptop, 6144 MiB; memory cap `device_mem_fraction=0.85` ($0.85\times6144=5222.4$ MiB).

### V1: mixed precision on the E07 soft runs (`experiments/R03_local_runs/`)

| run | arm | rel $L^2$ | `ch_nonlocal` | wall_s |
|---|---|---|---|---|
| E07-p1-soft s0 | float64 | 0.0095 | 2.126e-07 | 2214 |
| R03-V1-mixed-p1 s0 | mixed | 0.0105 | 2.081e-07 | 1229 |
| E07-p2-soft s0 | float64 | 0.2123 | 3.344e-06 | 2114 |
| R03-V1-mixed-p2 s0 | mixed | 0.2065 | 3.120e-06 | 1204 |
| E07-p2-soft s1 | float64 | 0.1803 | 3.159e-06 | 2128 |
| R03-V1-mixed-p2 s1 | mixed | 0.1729 | 3.101e-06 | 1196 |
| E07-p2-soft s2 | float64 | 0.1878 | 3.153e-06 | 2627 |
| R03-V1-mixed-p2 s2 | mixed | 0.1841 | 2.985e-06 | 1179 |

Verdicts: V1a PASS, V1b PASS, V1c PASS (`experiments/R03_local_runs/results/RESULTS.md`). V1 passes.

### B1: benchmark on `peakon2`, $N=400$ (`family=sandbox`, `ckpt_every=0`)

Adam: 61 steps, s/step $=(t_{60}-t_{10})/50$ from `metrics.csv`. L-BFGS: 11 Adam steps, then 5 L-BFGS outer iterations (`optimizer.step`, up to 20 inner iterations each), s/step $=(t_{15}-t_{10})/5$, float64. Peak memory: `max_memory_allocated` / `max_memory_reserved` over the whole run, final evaluation (float64) included. OOM: CUDA out-of-memory under the cap.

| label | status | OOM | s/step | alloc peak (MiB) | reserved peak (MiB) | run folder |
|---|---|---|---|---|---|---|
| ut-float64-adam | failed | yes | n/a | 5076 | 5102 | `runs/sandbox/2026-11-07_20-34-33_mlp_peakon2_s0` |
| ut-mixed-adam | failed | yes | 0.2706 | 5076 | 5124 | `runs/sandbox/2026-11-07_20-34-45_mlp_peakon2_s0` |
| ut-float64-lbfgs | failed | yes | n/a | 5076 | 5102 | `runs/sandbox/2026-11-07_20-35-13_mlp_peakon2_s0` |
| u-float64-adam | failed | yes | n/a | 5010 | 5042 | `runs/sandbox/2026-11-07_20-35-24_mlp_peakon2_s0` |
| u-mixed-adam | finished | no | 0.1395 | 4937 | 4966 | `runs/sandbox/2026-11-07_20-35-35_mlp_peakon2_s0` |
| u-float64-lbfgs | failed | yes | n/a | 5010 | 5042 | `runs/sandbox/2026-11-07_20-35-56_mlp_peakon2_s0` |
| ic10-float64-adam | failed | yes | n/a | 5010 | 5042 | `runs/sandbox/2026-11-07_20-36-06_mlp_peakon2_s0` |
| ic10-mixed-adam | finished | no | 0.1390 | 4937 | 4966 | `runs/sandbox/2026-11-07_20-36-17_mlp_peakon2_s0` |
| ic10-float64-lbfgs | failed | yes | n/a | 5010 | 5042 | `runs/sandbox/2026-11-07_20-36-38_mlp_peakon2_s0` |
| ut-float64-adam-seg2 | failed | yes | n/a | 5076 | 5102 | `runs/sandbox/2026-11-07_20-36-49_mlp_peakon2_s0` |
| ut-float64-lbfgs-seg2 | failed | yes | n/a | 5076 | 5102 | `runs/sandbox/2026-11-07_20-37-01_mlp_peakon2_s0` |
| u-float64-adam-seg2 | failed | yes | n/a | 4995 | 5002 | `runs/sandbox/2026-11-07_20-37-12_mlp_peakon2_s0` |
| u-float64-lbfgs-seg2 | failed | yes | n/a | 4995 | 5002 | `runs/sandbox/2026-11-07_20-37-22_mlp_peakon2_s0` |
| ic10-float64-adam-seg2 | failed | yes | n/a | 4995 | 5002 | `runs/sandbox/2026-11-07_20-37-33_mlp_peakon2_s0` |
| ic10-float64-lbfgs-seg2 | failed | yes | n/a | 4995 | 5002 | `runs/sandbox/2026-11-07_20-37-43_mlp_peakon2_s0` |

Projected E10 training time (6 runs per arm, 5000 Adam + 200 L-BFGS steps each, the `peakon1p2` runs timed as `peakon2`, evaluations excluded): float64 n/a h, mixed n/a h; with the chosen settings n/a h (n/a: a run did not give the time).

### Decisions

- Rule P: V1 passes; $u_t$ arm Adam speed-up float64 / mixed = n/a (n/a: not measured). Precision: `float64`.
- Rule M: arms above the cap in B1 with checkpointing off: `ut`, `u`, `ic10`.
  B1 repeated with `model.checkpoint_segments=2` does not fit: `ut-float64-adam-seg2`, `ut-float64-lbfgs-seg2`, `u-float64-adam-seg2`, `u-float64-lbfgs-seg2`, `ic10-float64-adam-seg2`, `ic10-float64-lbfgs-seg2`. E10 not launched (stop and report).

## Local-run settings (R04)

Brief R04, run unattended by `../R04_chain.sh` (log `../R04_chain.log`). The term `ch_nonlocal` is trained with the exact two-pass chunked gradient (case key `nl_chunk`, `docs/STRUCTURE.md` section 6) and evaluated in chunks.

### Memory check (brief R04 1.4)

Each E10 arm on `peakon2`, $N=400$, `precision=mixed`, `device_mem_fraction=0.85`, `eval_every=100` (as E10), `family=sandbox`: 61 Adam steps (float32), the switch to float64, 5 L-BFGS outer iterations, the end-of-run evaluation. s/Adam step $=(t_{60}-t_{10})/50$; s per L-BFGS function evaluation $=$ $(t_{65}-t_{60})$ / closure calls of the 5 L-BFGS steps (`func_evals` of the L-BFGS state in `resume.pt`, written at step 66); tracker call $=(t_{10}-t_0)-10\times$ s/Adam step; rest $=$ `wall_s` $-\,t_{65}$ (start-up, `init_eval`, `end_eval`, final evaluation). Peak: `max_memory_allocated` over the whole run; limit 4500 MiB.

| nl_chunk | arm | status | alloc peak (MiB) | reserved peak (MiB) | s/Adam step | L-BFGS evals (5 steps) | s/L-BFGS eval | tracker call (s) | rest (s) | run folder |
|---|---|---|---|---|---|---|---|---|---|---|
| 120000 | ut | finished | 1174 | 1268 | 0.1354 | 123 | 0.840 | 3.27 | 15 | `runs/sandbox/2026-11-08_03-59-29_mlp_peakon2_s0` |
| 120000 | u | finished | 1074 | 1112 | 0.1228 | 110 | 0.839 | 0.05 | 6 | `runs/sandbox/2026-11-08_04-01-50_mlp_peakon2_s0` |
| 120000 | ic10 | finished | 1074 | 1112 | 0.1233 | 113 | 0.849 | 0.02 | 6 | `runs/sandbox/2026-11-08_04-03-47_mlp_peakon2_s0` |

**Choice:** `nl_chunk` = 120000, the largest of 120000, 60000, 30000 points for which all three arms finished with `max_memory_allocated` $<4500$ MiB.

**L-BFGS function evaluations of an E07 run:** counted by closure calls in a rerun of the L-BFGS stage of `R03-V1-mixed-p2 s0` (the `E07-p2-soft s0` configuration with `precision=mixed`; E07's own `metrics.csv` does not record function evaluations) from its `resume.pt` at step 5000 (end of Adam): 4608 evaluations in 200 L-BFGS steps (rerun 1047 s; largest weight difference from the run's `checkpoint.pt` 0.000e+00).

**Projected E10 total:** per run 5000 $\times$ s/Adam step $+$ 52 tracker calls $+$ 4608 $\times$ s/L-BFGS eval $+$ rest, 6 runs per arm, the `peakon1p2` runs timed as `peakon2`, the post-hoc measurements excluded: `ut` 1.32 h per run, `u` 1.25 h per run, `ic10` 1.26 h per run; total 22.9 h.

**Precision:** `precision=mixed` for every E10 run. V1 passed (R03); B1's speed-up rule (rule P) could not be evaluated because the float64 runs ran out of memory, and mixed precision was the only setting in which the controls fitted at all (R03 B1). Brief R04 sets it.

**Other settings (brief R04):** `++case.nl_chunk` (the case key `nl_chunk`, set in `common`), `device_mem_fraction=0.85`, `ckpt_every=250`, no `checkpoint_segments`. P16f compares `E10-u-p2` with `R03-V1-mixed-p2` (same precision, 64 random times), which joins the two-peak measurement `p2` as group `R03-V1-mixed-p2` (arm `rand64_mixed`).
