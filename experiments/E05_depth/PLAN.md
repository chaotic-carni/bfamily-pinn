# E05 plan (sections 1, 4 and 5 of ../briefs/E05_brief.md, verbatim; committed before any run)

## 1. Context (read, do not act on)

E04 showed that width (64, 128 and 256) and three times longer training leave the plain field PINN's answer unchanged:
- one peak: final position about 4.8 instead of 5, starting height about 0.94 instead of 1;
- two peaks: error 66–72%, the two peaks merge into one when training starts from scratch.

All runs so far used 4 hidden layers. Deeper networks are usually better at drawing sharp corners, so depth is the remaining architecture question. E05 varies depth at width 64: 2 and 8 hidden layers, compared against the existing depth-4 runs.

To tell "cannot represent" apart from "the loss prefers something else", E05 also fits each new depth to the true two-peak solution from data alone (no PDE term), as E01 and E03 did for depth 4.

---

## 4. Runs

Common settings: `family=failure_study`, `dtype=float64`, `device=cuda`, `model=field_mlp`, `optim=peakon`, `eval_every=100`, width 64.

| run_name | case | loss | depth | seeds |
|---|---|---|---|---|
| `E05-D{d}-fit s0` | `peakon2_field_data` | `field_data` | 2, 8 | 0 |
| `E05-D{d}-p1 s{k}` | `peakon1_field` | `ch_field` | 2, 8 | 0, 1, 2 |
| `E05-D{d}-p2 s{k}` | `peakon2_field` | `ch_field` | 2, 8 | 0, 1, 2 |

That is 14 runs.

**Order:** the two fit runs first, then all seed-0 runs, then seed 1, then seed 2.

**Launch:** `--jobs 1`. E04 timings showed that running several at once gives no real speed-up on this GPU. Before launching, smoke-test one depth-8 `peakon2_field` run on `family=sandbox` (Adam 20, L-BFGS 2) and report its time and peak GPU memory.

**Comparison groups** (existing runs, read only):
- `baseline-p1`: `holden_raynaud` / `peakon1_field s0..s4`
- `baseline-p2`: `holden_raynaud` / `peakon2_field s0..s4`
- `D4-fit`: `failure_study` / `E03-T6-soft s0..s2`

**Measurements:** the same as in E04's spec, for all E05 runs and the three groups:
- final `rel_l2_u`, `h1_rel_max`, and the loss terms and total under `ch_field`;
- one peak: $\hat h(0)$ and $\hat q(T)$;
- two peaks: `peaks_trajectory` with `n_peaks: 2`, `min_height: 0.05`, and `n_missing` over $t\in[1,7]$;
- `conservation`;
- `meta` (`wall_s`);
- training curves.

---

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P11a | Depths 2 and 8 can both fit two interacting peaks from data | `E05-D*-fit`: final `rel_l2_u` | both $<0.05$ |
| P11b | Depth does not change the one-peak answer | `E05-D*-p1`: $\hat q(T)$ and $\hat h(0)$ against `baseline-p1` | every run inside [min − 0.05, max + 0.05] of the baselines for $\hat q(T)$, and inside [min − 0.02, max + 0.02] for $\hat h(0)$ |
| P11c | Depth does not fix two peaks | `E05-D*-p2`: final `rel_l2_u` | all $>0.5$ |
| P11d | The two peaks still merge from a fresh start | `E05-D*-p2`: `frac_missing` over $t\in[1,7]$ | all $>0.5$ |

Report without threshold:
- all measurements, one row per run, grouped by depth, with the depth-4 baselines alongside;
- trajectory and energy plots;
- `wall_s` per run.
