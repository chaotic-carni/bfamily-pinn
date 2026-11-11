# E14: two ways to stop the energy leak

Brief: `../briefs/E14_brief.md` (2026-11-11). Sections 0, 3 and 4 below are copied verbatim; implementation notes at the end.

## 0. Background (read, do not act on)

D1 confirmed on every trained network that predicts $u$ (budget error < 0.1%, correlation 1.000):
$$\frac{dE}{dt}=2\int m\,R\,dx,\qquad m=u-u_{xx},\qquad R=u_t+uu_x+P_x .$$
- The ±0.2 strips around the crests account for 100–105% of the energy leak.
- The same strips already hold 60–64% of the mean-square loss, so the loss does see the tips.
- Blunter tips leak more ($\varepsilon\approx0.035$–0.047 with 7–8% drift for $u$ networks; about 0.065 with 20–30% for $u_x$ networks).
- The two-peak error (14–16%) is mostly the lag that this leak causes, because a crest moves at its height.

**Two candidate fixes, each derived from the identity:**

1. **Energy-rate penalty (arm `erate`).** The mean-square loss can be small while the signed integral $\int mR\,dx$ stays systematically negative, and that is the leak. Penalise it directly at every training time:
$$L_{E}=\frac1{n_t}\sum_k\Big(\frac{2\int m\,R\,dx\big|_{t_k}}{E_0}\Big)^2,\qquad E_0=\int(u_0^2+u_0'^2)\,dx\ \text{(exact, from the initial data)} .$$
   This is general, not specific to peakons, and needs $u_{xx}$ of a smooth network. Risk: energy may be held by distorting the crest shape instead. The per-crest heights and lag will show that.
2. **Learnable-sharpness kink units (arm `kink`).** Smooth tanh units cannot make the tip sharper than about 0.04. ReLU kinks are known to fail in physics-informed training even with first-derivative losses: autograd mis-specifies the gradient of a discontinuous derivative (Rowan 2025, arXiv 2512.11184). So use smooth near-kinks with learnable sharpness. The network's last hidden features $z$ feed $K$ units
$$s_k=\sqrt{h_k^2+\beta_k^2}-\beta_k,\qquad h_k=w_k^\top z+c_k,\qquad \beta_k=\mathrm{softplus}(\rho_k)+\beta_{\min},$$
   and $u=a^\top z+b^\top s+d$. The kinks lie along the learned curves $h_k(x,t)=0$, and nothing about peakons is built in. Gradients stay well defined for $\beta>0$.

**Control:** `E12-u-p2 s0..2` (predict $u$, crest IC, `peakon_fast`, rel $L^2$ 0.143–0.159). None of these runs stalled, and E12b's check showed `peakon_fast2` reproduces `E12-u-p2 s0` exactly. So they are valid controls for `peakon_fast2` runs and are not retrained.

## 3. Runs

Common: as `E12-u-p2` (read its saved `config.yaml`), except `optim=peakon_fast2`. Case `peakon2_field_nl_dense_iccrest`.

| run_name | model | loss | seeds |
|---|---|---|---|
| `E14-erate01 s{k}` | `field_mlp` | `ch_nonlocal_erate01` | 0, 1, 2 |
| `E14-erate1 s{k}` | `field_mlp` | `ch_nonlocal_erate1` | 0, 1, 2 |
| `E14-kink s{k}` | `field_mlp_kink` (K=8) | `ch_nonlocal` | 0, 1, 2 |

That is 9 runs, `--jobs 1`. **Order:** the three seed-0 runs, then seed 1, then seed 2.

**Measurements:** the sets in 2.3 for every E14 run and for `E12-u-p2 s0..2` (control).

## 4. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P21a | The energy-rate penalty (0.1) reduces the leak | `E_drift`, `erate01` vs control, paired by seed | all 3 < 0.5 × control |
| P21b | …and lowers the error | rel $L^2$, `erate01` / control, paired | all 3 < 0.8 |
| P21c | A stronger penalty (1) holds energy even better | `E_drift`, `erate1` vs control | all 3 < 0.3 × control |
| P21d | Kink units make the tips sharper | `eps_mean`, `kink` vs control, paired | all 3 < 0.7 × control |
| P21e | …and lower the error | rel $L^2$, `kink` / control, paired | all 3 < 0.8 |
| P21f | The identity still holds on the new networks | `budget_err`, all `erate` runs | all < 0.1 |

Also report, without thresholds:
- per-crest heights and positions against time;
- lag at $T$;
- $E(t)$;
- `dEdt_meas` against time;
- leak and loss shares;
- for `kink`, $\beta$ min and median;
- whether energy is held while the error worsens (any `erate` run with `E_drift` < control but rel $L^2$ > control).

These are genuine guesses. P21b and P21e are the ones that matter, and either could fail.

## Implementation notes

- **`ch_erate`** (`bpinn/losses/ch_field.py`): $L_E$ over `erate_nt` (case key, default 81) uniform times taken from the uniform nonlocal times (every 5th of the 401), on the nonlocal $x$ grid, trapezoid in $x$, $P_x$ by `nl_w` as in `ch_nonlocal`. $u,u_x,u_t,u_{xx}$ by autograd. The products, $P_x$, the integral and its square are in float64, also when the network is evaluated in float32 (mixed precision, float32 L-BFGS evaluations). $E_0=2\sum_{ij}p_ip_je^{-|q_i-q_j|}$ is the exact energy of the initial peakon sum on the whole line (computed from the batch's `q0`, `p0`).
- **Memory approach: time chunks.** Each time's term $(2\int mR\,dx/E_0)^2$ depends only on the network on that time's row ($P_x$ couples $x$, not $t$). So the term is evaluated in chunks of whole time rows (at most `nl_chunk` points, at least one row) and each chunk's part is back-propagated on its own (`ch_erate_chunked`, registry `TWO_PASS`). This is the exact gradient; no second pass and no extension of the R04 two-pass scheme to $U_{xx}$ is needed. With `nl_chunk=120000` and 1201 $x$ points, the 81 rows (97,281 points) form one chunk.
- **Brief's Gaussian test.** For $e^{-(x-st)^2}$ the exact $dE/dt$ is 0 for any $s$: a translating shape keeps its energy, although $R\neq0$. A relative $10^{-4}$ check is therefore meaningless there; the test checks it is 0 to rounding, and does the $10^{-4}$ relative check on a Gaussian of growing height $(1+0.3t)e^{-(x-1.75-0.3t)^2}$ against the analytic $dE/dt=2AA'\sqrt{2\pi}$ (as D1 did).
- **`field_mlp_kink`** (model `mlp_kink`, `bpinn/models/mlp.py`): the `field_mlp` network (same module, built first, so the same seed gives the same trunk and output layer as `field_mlp`) plus $K$ kink units on its last hidden features. $w_k,c_k$ Xavier-normal / zero (like every layer of the MLP), $b=0$, all $\beta_k$ = `kink_beta_init`. `meta.json` gets `kink_beta_final` (the $K$ values of $\beta$ at the end).
- **Configs.** Every run's composed config was compared with the saved `config.yaml` of `E12-u-p2 s0`: they differ only in `stall_fallback: float64` (`peakon_fast2`) and, per arm, the added `ch_erate` term (weight 0.1 or 1) or the model (`mlp_kink`, `kink_units` 8, `kink_beta_init` 0.3, `kink_beta_min` 0.001).
- **Measurements** (step `e14`, 401 times, each run on its own case): the E12 two-peak set; `loss_terms` also gives `ch_erate`; `tip_width` (`eps_mean`, tallest crest, $t\in[0,T]$ as in D1); `energy_budget` (161 times, nx 4801); `kink_beta` (min and median of `kink_beta_final`, NaN for runs without kink units).
- **Smoke test** (chain step 5): 30 Adam steps plus 3 L-BFGS outer steps of each arm's seed-0 run, `family=sandbox`, `eval_every=0`, `log_every=1`, `ckpt_every=0`. s/step comes from `metrics.csv` `time_s`. Peak memory is recorded three ways: `gpu_mem_alloc_peak` and `gpu_mem_reserved_peak` from `meta.json`, and the peak of `nvidia-smi` used memory sampled every 0.5 s during the run (whole device, CUDA context included). The 4500 MiB limit is applied to the largest of these. The results and any change are appended below by the chain.

## Smoke test (chain, 2026-11-11 10:09)

30 Adam steps + 3 L-BFGS outer steps per arm (seed-0 overrides, `family=sandbox`). Peak = the largest of the allocated and reserved peaks (`meta.json`) and the sampled `nvidia-smi` used memory (whole device, before the run: see column). Limit 4500 MiB.

| run | status | s/Adam step | s/L-BFGS outer step | alloc peak (MiB) | reserved peak (MiB) | nvidia-smi peak (MiB) | nvidia-smi before (MiB) | fits |
|---|---|---|---|---|---|---|---|---|
| erate01 | finished | 0.1712 | 4.265 | 992 | 1044 | 1189 | 0 | yes |
| erate1 | finished | 0.1706 | 4.218 | 992 | 1044 | 1189 | 0 | yes |
| kink | finished | 0.1464 | 3.704 | 576 | 602 | 749 | 0 | yes |

Change: none.
