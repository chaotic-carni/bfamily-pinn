# E15: does the energy-rate penalty generalise? One tall peak and three peaks

Brief: `../briefs/E15_brief.md` (2026-11-11). Sections 0, 2 and 3 below are copied verbatim; implementation notes at the end.

## 0. Background (read, do not act on)

E14's energy-rate penalty
$$L_E=\frac1{n_t}\sum_k\Big(\frac{2\int m\,R\,dx|_{t_k}}{E_0}\Big)^2,\qquad m=u-u_{xx},$$
cut the two-peak error from 0.143–0.159 (E12 control) to 0.047–0.053 in its first runs (weights 0.1 and 1). E15 asks whether this generalises:
- **one tall peak** ($p=2$, $T=5$), against the E12b control (`E12b-u-p1h`, same optimiser `peakon_fast2`, rel $L^2$ 0.026–0.040);
- **three peaks** (`peakon3`: $q_0=(0,3,6)$, $p_0=(2,1,0.5)$, $T=8$, the tallest at the back, two overlapping overtakes), with a control trained in the same experiment.

## 2. Runs

Common: as `E14-erate01` (read its saved `config.yaml`): `optim=peakon_fast2`, `precision=mixed`, model `field_mlp` 64×4, the same `nl_chunk`, `erate_nt`, memory cap and `ckpt_every`.

| run_name | case | loss | seeds |
|---|---|---|---|
| `E15-erate01-p1h s{k}` | `peakon1p2_field_nl_dense_iccrest` | `ch_nonlocal_erate01` (set `erate_nt` as E14) | 0, 1, 2 |
| `E15-erate01-p3 s{k}` | `peakon3_field_nl_dense_iccrest` | `ch_nonlocal_erate01` | 0, 1 |
| `E15-u-p3 s{k}` | `peakon3_field_nl_dense_iccrest` | `ch_nonlocal` | 0, 1 |

That is 7 runs, `--jobs 1`. **Order:** erate01-p3 s0, u-p3 s0, erate01-p1h s0, erate01-p3 s1, u-p3 s1, erate01-p1h s1, erate01-p1h s2. The three-peak pair comes first, so the most informative comparison is done earliest.

**Measurements:**
- the E14 set (E12 set, `energy_budget` scalars, `tip_width`, `crest_sharpness`);
- per-crest heights and positions against the reference;
- lag of every crest at $T$;
- for every E15 run and the controls (`E12b-u-p1h s0..2` for one peak, `E15-u-p3` for three peaks).

## 3. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P22a | The penalty helps one tall peak too | rel $L^2$ `E15-erate01-p1h` / `E12b-u-p1h`, paired by seed | all 3 < 0.8 |
| P22b | The penalty helps three peaks | rel $L^2$ `E15-erate01-p3` / `E15-u-p3`, paired by seed | both < 0.6 |
| P22c | It does so by holding energy | `E_drift`, erate vs control, three peaks, paired | both < 0.5 × control |
| P22d | The identity still holds | `budget_err`, all E15 runs | all < 0.1 |

Also report, without thresholds:
- every measurement next to its control;
- crest heights, positions and $E(t)$ against time;
- the error at $t$ = 1, 2, 4, 6, 8;
- wall time per run.

## Implementation notes

- **Case `peakon3_field_nl_dense_iccrest`**: `peakon2_field_nl_dense_iccrest` with `id: peakon3`, `n_peakons: 3`, $q_0=(0,3,6)$, $p_0=(2,1,0.5)$, $t_{max}=8$, everything else the same (`test_new_peakon_cases` checks this key by key). Checks on CPU (`tests/test_three_peakons.py`, `test_new_peakon_cases`, `test_crest_layout`):
  - RK reference: succeeds; the order of the peakons is kept, smallest gaps 1.859 (crests 1–2, $t=2.192$) and 1.029 (crests 2–3, $t=3.494$); $q(T)=(10.6046, 12.7590, 18.5088)$, $p(T)=(0.7777, 0.6295, 2.0927)$: the tall peakon ends in front; $H$ conserved to $4.3\times10^{-10}$.
  - Training domain $[-8.0000, 26.5088]$ ($\min q_0-8$, $\max q(T)+8$); 523 IC points ($400+3\times41$).
  - Exact field: `ch_nonlocal` $2.94\times10^{-7}$ ($<10^{-5}$); `ch_erate` $0$ (every one of the 81 times); $E_0=2\sum_{ij}p_ip_je^{-|q_i-q_j|}$.
  - Measures with three crests on the exact field (41 times): no missing crest, lags $4.5\times10^{-5}$, $2.4\times10^{-4}$, $4\times10^{-6}$; heights within $2\times10^{-3}$ of the reference; IC errors 0; crest jump ratio of the tallest crest 0.9455 (exact $e^{-0.05}=0.9512$; on the smaller crests the neighbours' slopes move the ratio by up to 0.034); tip width 0.
  - No code change was needed: `peaks_trajectory`, `reference_trajectory`, `height_at`, `position_at`, `position_error_at`, `ic_at_crests`, `crest_sharpness`, `tip_width` and `energy_budget` take any number of crests (crests and reference left to right; for peakons with $p_i>0$ the order of $q_0$ is kept, so the reference order is the left-to-right order).
- **Common settings**: those of `E14-erate01 s0`'s saved `config.yaml` (`erate_nt` not set there, so the default 81 of the 401 uniform nonlocal times; `nl_chunk` 120000; `device_mem_fraction` 0.85; `ckpt_every` 250). The composed configs (`--cfg job`) differ from `E14-erate01 s0`'s only by the case (`E15-erate01-p3`), from `E15-erate01-p3` only by the `ch_erate` term (`E15-u-p3`), and from `E12b-u-p1h s0`'s only by the `ch_erate` term (`E15-erate01-p1h`); `note` and `run_name` aside.
- **Measurements**: two measure steps, one per case, because the number of crests differs. `p3` (`p3.csv`): `peaks_trajectory` with 3 crests, per-crest heights at 0 and $T$, positions and signed lags at $T$ (`lag{i}` = reference − network, crests left to right), the E14 set (`evaluator`, `loss_terms` with `ch_nonlocal` and `ch_erate`, `ic_at_crests`, `conservation`, `drift_rate`, `nonlocal_residual_vs_time`, `right_end`, `crest_sharpness` and `tip_width` of the tallest crest, `energy_budget`, `meta`), error at $t$ = 1, 2, 4, 6, 8. Energy-rate windows: all [0.5, 8], before the interactions [0.5, 1.5], interactions [1.5, 4.5] (the smallest gaps are at $t=2.19$ and $3.49$), after [4.5, 8]. `p1h` (`p1h.csv`): the same with one crest, `E12b-u-p1h s0..2` as control, error at $t$ = 1, 2, 3, 4, 5 ($T=5$, so 6 and 8 do not exist; the E12b set). Heights, positions and $E(t)$ against time are in the long tables and plots. `train`: wall time, rel $L^2$ at start and end, training curves.
- **Predictions**: P22a on `p1h.csv` (3 seed pairs), P22b and P22c on `p3.csv` (2 seed pairs), P22d on both files, the 7 E15 runs.
