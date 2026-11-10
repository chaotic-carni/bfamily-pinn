# E13: loss or path? Training started next to the truth

Brief: `../briefs/E13_brief.md` (2026-11-11). Sections 0, 2, 3 and 4 below are copied verbatim; implementation notes at the end.

## 0. Background (read, do not act on)

Fresh training on two peaks (first-order loss, crest IC, E12 control) ends at rel $L^2$ 0.143–0.159, while the exact solution has a lower loss (E09). Two explanations remain:
- **loss:** starting at the truth, the loss's own descent direction leads to the dissipated answer;
- **path:** a better state near the truth has a lower loss than fresh training's answer, but fresh training does not reach it.

E09's warm start could not tell these apart. The first Adam step moved every weight by about the learning rate and threw the network from 0.3% to about 20% error, whatever the loss's slope. E13 starts next to the truth and trains with **L-BFGS only, float64, strong-Wolfe line search**. That optimiser only accepts steps that lower the loss, so wherever it goes is where the loss's descent leads.

**Two starting points:**
- **W1, data fit:** `E03-T6-soft s{k}`, networks fitted to the exact solution from data only (rel $L^2$ 0.003). Their derivatives are poor ($H^1$ error 0.13–0.15), so their first-order loss is high (5–7e-5).
- **W2, anchored fit (new):** a network trained with the first-order loss **plus** a data term, then continued without the data. It starts near the truth *and* with good derivatives, so it is the fairer "near-true, low-loss" start.

## 2. Settings

Common: `family=failure_study`, `model=field_mlp` (64×4), `dtype=float64`, `device=cuda`, case `peakon2_field_nl_dense_iccrest` (the E12 control case), `nl_chunk=120000`, `device_mem_fraction=0.85`, `ckpt_every=250`, `eval_every=10`. Read the E12 control's saved `config.yaml` and match every key except those stated here.

| run_name | stage | start | loss | optimiser |
|---|---|---|---|---|
| `E13-W1 s{k}` | L-BFGS only, 200 outer steps | `init_from: E03-T6-soft s{k}` | `ch_nonlocal` (as E12 control) | `peakon_lbfgs` (float64, strong-Wolfe, history 50), `precision=float64` |
| `E13-anchor s{k}` | Adam + L-BFGS | fresh, seed $k$ | `ch_nonlocal` + `field_data` (weight 1; case `n_data=2000`, data from the reference as in E03) | `peakon_fast2`, `precision=mixed` |
| `E13-W2 s{k}` | L-BFGS only, 200 outer steps | `init_from: E13-anchor s{k}` | `ch_nonlocal` (no data) | `peakon_lbfgs`, `precision=float64` |

That is 9 runs, `--jobs 1`. **Order:** anchor s0, W1 s0, W2 s0, then s1, then s2. W2 depends on its anchor.

**Measurements** for every E13 run, plus `E12-u-p2` (control) and the starting networks (`E03-T6-soft`, `E13-anchor`):
- the E12 two-peak set (rel $L^2$, losses, starting heights, lags, `error_vs_time`, conservation, `drift_rate`, `crest_sharpness`);
- the `energy_budget` scalars from D1;
- **the path during L-BFGS:** rel $L^2$ and `ch_nonlocal` against the L-BFGS step (from `metrics.csv`, every 10 steps). Report `rel_l2_at_end`, `rel_l2_max` along the path, and `loss_end`.

## 3. How the outcomes will be read

| outcome | meaning |
|---|---|
| W2 stays near the truth (rel $L^2$ < 0.05) at a loss ≤ the E12 control's | **path:** a better, lower-loss state exists and fresh training misses it. The levers are initialisation and curriculum. |
| W2 drifts to the control's error (> 0.12) while its loss falls | **loss:** the loss's own descent at the truth leads to the dissipated answer. The lever is the loss, for example the tip weighting planned in E14. |
| in between | both contribute; report the path curves |

W1 is read the same way, but its start has poor derivatives, so W2 is the main test.

## 4. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P20a | The anchored fit starts near the truth | `E13-anchor` rel $L^2$ | all 3 < 0.03 |
| P20b | Without data, L-BFGS lowers the loss below fresh training's | `E13-W2` `ch_nonlocal` at the end vs `E12-u-p2` | all 3 below the control's minimum |
| P20c | …and stays near the truth (path, not loss) | `E13-W2` final rel $L^2$ | all 3 < 0.05 |
| P20d | The data-fit start drifts more than the anchored start | final rel $L^2$, W1 vs W2, paired by seed | W1 > W2 in all 3 |

These are genuine guesses, registered before running. P20c in particular could go either way.

## Implementation notes

- **Engine.** `init_from`, stage-only L-BFGS (`configs/optim/peakon_lbfgs.yaml`), the `field_data` term (case `n_data`) and `peakon_fast2` already existed. Added (generic, tested): loss config `ch_nonlocal_data` (`ch_nonlocal`, `ch_ic`, `ch_bc` and `field_data`, all weight 1), measure `curve_stats`, a `stage` filter for `training_curves`, and `case_overrides` for `measure` steps.
- **Configs.** Every run's composed config was compared with the saved `config.yaml` of `E12-u-p2 s0`. Anchor: differs only in `case.n_data` (2000), `eval_every` (10), the added `field_data` term and `stall_fallback: float64` (`peakon_fast2`). W1 / W2: differ only in `eval_every` (10), `init_from`, `precision` (float64) and the optimiser (one L-BFGS stage: 200 outer steps, strong-Wolfe, history 50, no stall rule, float64 evaluation). `E03-T6-soft` has the same model config (`mlp` 64×4, tanh) and the same domain, so its checkpoint loads.
- **`ch_nonlocal` in the table above** means the loss config `ch_nonlocal` (terms `ch_nonlocal`, `ch_ic`, `ch_bc`), as in the E12 control. P20b compares the term `ch_nonlocal`, measured post hoc on the case batch (`loss_terms`).
- **Measurements.** Step `e13`: the E13 runs and `E12-u-p2` on their own case (all `peakon2_field_nl_dense_iccrest`; the anchors' case also holds the 2000 data points, which these measures do not use), 401 times; `energy_budget` at 161 times, nx 4801. Step `starts`: `E03-T6-soft s{0,1,2}` with the same measures on the named case `peakon2_field_nl_dense_iccrest` with `nl_chunk=120000` (their own case has no nonlocal term).
- **Path.** From `metrics.csv` rows of the `lbfgs` stage, which carry `rel_l2_u` every `eval_every` (10) steps: `rel_l2_max` (max along the path), `rel_l2_path_last` (last path row, step 190 of a 200-step stage), `loss_end` / `loss_path_first` (`ch_nonlocal` of the last / first path row; the value of the last closure call before that row, which may be a line-search trial point). `rel_l2_at_end` is `meta.json` `final.rel_l2_u` (the end of training) and `rel_l2_start` is `init_eval.rel_l2_u` (the start: the loaded network for W1 / W2). The E12 control evaluated every 100 steps, so its path has 2 rows.
- **P20d** pairs W1 and W2 by seed on the post-hoc `rel_l2_u`.
