# E11: initial-condition points at the crests

Sections 0, 4 and 5 of brief E11 (2026-11-09), verbatim.

## 0. Background (read, do not act on)

E09 found that the two-peak error is mostly kinematic. Each crest starts slightly too low, so it moves too slowly (a crest moves at its height), and its lag grows with time. E10 found where the low start comes from.

**Mechanism.** The initial-condition term
$$L_{ic}=\frac1{n_{ic}}\sum_{j}\big(\hat u(x_j,0)-u_0(x_j)\big)^2$$
uses $n_{ic}=400$ evenly spaced points (`torch.linspace(x_min, x_max, n_ic)`). The crest usually falls between two of them, so a smooth network can match all 400 points to about $4\times10^{-4}$ rms while cutting the tip. The networks start almost exactly at the value of $u_0$ at the nearest point:

| crest | nearest point | $u_0$ there | network starts at | true |
|---|---|---|---|---|
| tall crest, two peaks | 0.020 away | 1.969 | 1.973–1.978 | 2.009 |
| short crest, two peaks | 0.030 away | 0.521 | 0.517–0.522 | 0.537 |
| one peak, $p=2$ | 0.015 away | 1.970 | 1.974–1.978 | 2 |

IC weight 10 lowered $L_{ic}$ 3× but did not raise the crest (E10 P16e), consistent with this. Placing IC points at the kinks of the given $u_0$ uses only the initial data. The crest positions are where $u_0'$ jumps.

**E11 question:** if the initial condition is checked at the crests, does the starting height become right, and do the lag and the error shrink with it?

**Arms**, all identical to the E10 control `E10-u-*` (predict $u$, soft IC, first-order loss, 401 uniform training times, mixed precision, chunked gradient) except for the IC points:
- **crest:** the 400 uniform points plus, for each crest $q_i(0)$, `ic_crest_n` = 41 points evenly spaced on $[q_i-0.5,\,q_i+0.5]$, which includes $q_i$ itself;
- **dense:** 4000 uniform points (spacing about 0.008), with no special placement.

The E10 `u` runs are the control and are not retrained.

## 4. Tests and runs

Common settings exactly as the E10 runs, read from an E10 run's saved `config.yaml`: `family=failure_study`, `model=field_mlp` (64×4), `optim=peakon`, `dtype=float64`, `device=cuda`, `eval_every=100`, `precision=mixed`, `nl_chunk=120000`, `device_mem_fraction=0.85`, `ckpt_every=250`, `loss=ch_nonlocal`. Check that every key except the IC points matches the E10 `u` runs, and report the comparison.

### T11a: what the IC term can see (no training)

`compare` with loss `ch_nonlocal` on:
- `peakon2_field_nl_dense` (uniform IC);
- `peakon2_field_nl_dense_iccrest`;
- `peakon2_field_nl_dense_icdense`.

Each with groups `exact` (reference) and `control` = `E10-u-p2 s0..2`. Report `ch_ic` per network on each layout. Do the same for `peakon1p2` with `E10-u-p1h s0..2`.

### Runs

| run_name | case | seeds |
|---|---|---|
| `E11-crest-p2 s{k}` | `peakon2_field_nl_dense_iccrest` | 0, 1, 2 |
| `E11-dense-p2 s{k}` | `peakon2_field_nl_dense_icdense` | 0, 1, 2 |
| `E11-crest-p1h s{k}` | `peakon1p2_field_nl_dense_iccrest` | 0, 1, 2 |
| `E11-dense-p1h s{k}` | `peakon1p2_field_nl_dense_icdense` | 0, 1, 2 |

That is 12 runs, `--jobs 1`. **Order:** all four seed-0 runs (crest-p2, dense-p2, crest-p1h, dense-p1h), then seed 1, then seed 2. Expect about 75–85 minutes each.

**Measurements:** the E10 set (accuracy, losses, starting heights `h0_front`/`h0_rear`/`h_0`, lags, `error_vs_time`, `nonlocal_residual_vs_time`, conservation, `drift_rate`, `wall_s`, training curves), plus `ic_at_crests`, for every E11 run and for the control groups `E10-u-p2` and `E10-u-p1h`.

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P17a | The crest layout makes the tip error visible to the IC term | T11a: `ch_ic` of each `E10-u` network on the crest layout vs the uniform layout, both cases | ratio ≥ 10 for all 6 |
| P17b | Crest IC points remove the starting-height deficit | `E11-crest-*`: relative error of the tall crest's starting height (`h0_front` vs 2.009158, `h_0` vs 2) | all 6 < 0.005 (control: 0.012–0.017) |
| P17c | Dense IC points also remove it | same, `E11-dense-*` | all 6 < 0.005 |
| P17d | A right start lowers the error | rel $L^2$ ratio `crest` / `E10-u`, paired by seed, both cases | all 6 < 0.8 |
| P17e | A right start shortens the lag | `lag_front` (two peaks), `lag` (one peak), `crest` / `E10-u`, paired by seed | all 6 < 0.6 |
| P17f | The starting energy is right | `E0_rel`, all E11 runs | all within 1% of 1 (control: about 2.3% low) |

Also report, without thresholds:
- every measurement next to the control;
- `ic_at_crests`;
- $e(t)$, $E(t)$, `R2_t` and crest heights $h_i(t)$ against the reference (one figure per quantity and case, all arms);
- training curves;
- `wall_s`.
