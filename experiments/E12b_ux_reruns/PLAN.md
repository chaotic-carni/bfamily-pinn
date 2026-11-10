# E12b: E12 one-peak runs with the stall fallback

Run with `python -m bpinn.sweep experiments/E12b_ux_reruns/spec.yaml --jobs 1`. This folder checks P19f and P19g; P19a–P19e are checked in `experiments/D1_energy_budget/`.

Brief D1 (`../briefs/D1_brief.md`, 2026-11-10) covers D1, R06 and E12b. Sections 0, 4 and 5 of the brief, verbatim:

## 0. Background (read, do not act on)

### Why E12b

`peakon_fast` (R05) evaluates L-BFGS in float32 and stops when the loss has fallen less than 0.01% over 10 outer steps. In E12, **all six one-peak runs stopped early**, at steps 11–147 of 200:
- `E12-u-p1h s0` stopped at step 11 after only 57 evaluations, at rel $L^2$ 0.134. The same setup in E11 with float64 L-BFGS reached 0.022–0.042.
- In float32, the line search can fail to lower the loss, the loss looks flat, and the stall rule ends the run.

No two-peak run stopped early. Fix: on a float32 stall, switch to float64 evaluations and continue; only a float64 stall ends the stage. Runs that never stall are unchanged by this. So the E12 two-peak runs stay valid, and only the one-peak runs are redone.

### Why D1

For any smooth field $u$ that decays at the domain ends, with first-order residual $R=u_t+uu_x+P_x$, $P=G*(u^2+\tfrac12u_x^2)$, $G=\tfrac12e^{-|x|}$, integration by parts gives exactly
$$\frac{dE}{dt}=2\int m\,R\,dx,\qquad \frac{dM}{dt}=\int R\,dx,\qquad m=u-u_{xx},$$
with $E=\int(u^2+u_x^2)\,dx$ and $M=\int u\,dx$.

So energy changes only through the residual weighted by $m$. For a rounded crest, $m$ is a tall spike on the tip. Hypothesis: the in-run energy and height loss that dominates the two-peak error (E11) comes from a residual concentrated at the crest tips. That thin strip carries little of the mean-square loss, so the loss barely sees it.

E12 also gave a related observation. Predicting $u_x$ made crests **blunter**: the $u_x$ jump across the tall crest was 0.45–0.54 of the exact value, against 0.72–0.74 for the control. Energy drift was 20–30% against 7–8%. D1 checks whether bluntness and energy leak go together across networks.

## 4. What runs

### E12b reruns (GPU, about 6 × 15–25 min)

The six E12 one-peak runs with `optim=peakon_fast2`, everything else identical to E12 (read from their saved `config.yaml`):
- `E12b-ux-p1h s{0,1,2}` (case `peakon1p2_field_nl_dense_iccrest_ux`);
- `E12b-u-p1h s{0,1,2}` (case `peakon1p2_field_nl_dense_iccrest`).

Use the E12 one-peak measurement set (copy that part of the E12 spec), with `E11-crest-p1h` shown for reference. Also:
- **Check:** rerun `E12-u-p2 s0` once with `peakon_fast2`, as `E12b-check-u-p2 s0`. It never stalled, so its final rel $L^2$ must equal `E12-u-p2 s0` (0.1492) to $10^{-6}$. If not, report it, and do not treat the E12 two-peak runs as valid.

### D1 (after the reruns, so they can be included)

`energy_budget` (`n_t` 161, `nx` 4801) and `tip_width` on:
- the reference fields of `peakon2_field_nl_dense` and `peakon1p2_field_nl_dense`;
- two peaks: `E10-u-p2`, `E11-crest-p2`, `E12-u-p2`, `E12-ux-p2` (3 seeds each);
- one peak: `E11-crest-p1h`, `E12b-u-p1h`, `E12b-ux-p1h` (3 seeds each).

Each run is measured on its own case. Chunk all evaluations for memory.

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P19a | The identity holds on trained networks | `budget_err`, all networks | all < 0.1 |
| P19b | Mass changes much less than energy | $\lvert\Delta M\rvert/M_0$ vs $\lvert\Delta E\rvert/E_0$, two-peak networks | mass < 0.25 × energy for all |
| P19c | The energy leak comes from the tips | `leak_share_d0.2`, two-peak networks | mean ≥ 0.7 for every group |
| P19d | The loss barely sees the tips | `loss_share_d0.2`, two-peak networks | mean ≤ 0.25 for every group |
| P19e | Blunter crests leak more | across all two-peak networks, Spearman rank correlation of `eps_mean` with `E_drift` | ρ ≥ 0.6 |
| P19f | The stall fix restores one peak | `E12b-u-p1h` rel $L^2$ | all 3 < 0.045 (E11 float64 range 0.022–0.042, plus a margin) |
| P19g | The rerun check is exact | `E12b-check-u-p2 s0` vs `E12-u-p2 s0` | identical rel $L^2$ to $10^{-6}$ |

Also report, without thresholds:
- `dEdt_meas` and `dEdt_pred` against time, one figure per group, with the reference field;
- the shares for all $\delta$;
- `eps_mean` and the crest jump ratio side by side;
- the E12b comparison table of `ux` vs control (rel $L^2$, `h_0`, lag, `E_drift`, `jump_ratio_mean`, `stopped_early_at`, `switched_to_float64_at`).

## Implementation notes

- Common settings are those of E12 (`experiments/E12_ux_representation/spec.yaml`), with `optim=peakon_fast2` (`configs/optim/peakon_fast2.yaml` = `peakon_fast.yaml` + `stall_fallback: float64`, brief R06). The composed config of every E12b run was compared with the saved `config.yaml` of its E12 counterpart: the only differences are `run_name` and the added `optim.stages.1.stall_fallback: float64`.
- Order: `E12b-ux-p1h`, `E12b-u-p1h` for seed 0, then seed 1, then seed 2, then `E12b-check-u-p2 s0`. `--jobs 1`.
- Measurements: the E12 one-peak set (step `p1`) on `E12b-ux-p1h`, `E12b-u-p1h` and `E11-crest-p1h` (reference), plus `stopped_early_at`, `switched_to_float64_at` and `lbfgs_function_evals` from `meta.json` (empty for runs that do not record them). Step `check` reads `final.rel_l2_u` from the `meta.json` of `E12b-check-u-p2 s0` and `E12-u-p2 s0`; P19g compares them.
