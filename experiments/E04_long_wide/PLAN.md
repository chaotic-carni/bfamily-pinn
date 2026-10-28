# E04 plan (sections 1, 4 and 5 of ../briefs/E04_brief.md, verbatim; committed before any run)

## 1. Context (read, do not act on)

E01–E03 found that the plain Camassa–Holm field PINN fails because its loss prefers wrong answers. Two obvious objections remain:

- **(a) Training length.** On two peaks (peakon2), three warm-started seeds ended at three different wrong answers. Their losses were still falling at the end of the standard budget (`optim=peakon`: Adam 5000 iterations, then L-BFGS 200 iterations). Maybe the runs were simply too short.
- **(b) Network size.** All runs used `field_mlp` (4 hidden layers of width 64). Maybe a wider network does better. In earlier KdV work, width rescued a 12-soliton case.

E01 and E03 already showed that the width-64 network can fit both answers from data (rel $L^2$ < 1%). So the expectation here is that **neither** longer training **nor** width fixes the answer, because the answer is set by the loss. Wider networks may reach an even lower loss with the same wrong answer.

---

## 4. Runs

Common settings: `family=failure_study`, `dtype=float64`, `device=cuda`, `model=field_mlp`, `loss=ch_field`, soft IC, `eval_every=100`.

| run_name | case | optim | width | init_from | seeds |
|---|---|---|---|---|---|
| `E04-L-base s{k}` | `peakon2_field` | `peakon_long` | 64 | none | 0, 1, 2 |
| `E04-L-warm s{k}` | `peakon2_field` | `peakon_long` | 64 | `E03-T6-soft s{k}` | 0, 1, 2 |
| `E04-W{w}-p1 s{k}` | `peakon1_field` | `peakon` | 128, 256 | none | 0, 1, 2 |
| `E04-W{w}-p2 s{k}` | `peakon2_field` | `peakon` | 128, 256 | none | 0, 1, 2 |

That makes 18 runs.

**Order in the spec:** first all seed-0 runs (L-base, L-warm, W128-p1, W256-p1, W128-p2, W256-p2), then all seed-1 runs, then all seed-2 runs. A partial result then still covers every condition once.

**Launch:** `--jobs 3`. Before launching, run a smoke test of the largest config (width 256, peakon2) three at once on `family=sandbox` with Adam 20 and L-BFGS 2, and check that GPU memory is enough (`nvidia-smi` during the smoke run). If it is not, use `--jobs 2` and say so.

**Comparison groups (existing runs, read only):**
- `baseline-p1`: `holden_raynaud` / `peakon1_field s0..s4`
- `baseline-p2`: `holden_raynaud` / `peakon2_field s0..s4`
- `T7`: `failure_study` / `E03-T7-soft s0..s2` (standard-length warm start)
- `near-true-p2`: `failure_study` / `E03-T6-soft s0..s2` (data fits)

**Measurements** for all E04 runs and all four comparison groups, each on its own case:
- final `rel_l2_u` and `h1_rel_max`;
- final loss terms (`ch_pde`, `ch_ic`, `ch_bc`) and the weighted total under `ch_field`;
- peakon1 runs:
  - `peak_trajectory` on 201 times;
  - $\hat h(0)$ and $\hat q(T)$;
- peakon2 runs:
  - `peaks_trajectory` with `n_peaks: 2` and `min_height: 0.05` on 401 times;
  - `n_missing` over $t\in[1,7]$ (times where fewer than 2 peaks of height ≥ 0.05 exist);
- `conservation` for every run: $E(0)/E_{exact}$, max relative drift of $E$ and of $M$;
- `meta`: `wall_s`, and `init_eval`/`end_eval` `rel_l2_u` where present;
- training curves.

---

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P9a | Longer training lowers the loss (sanity) | mean final total loss: `baseline-p2` vs `E04-L-base` | `baseline-p2` mean ≥ 1 × `E04-L-base` mean |
| P9b | Longer training does not fix the answer | final `rel_l2_u`, all `E04-L-base` and `E04-L-warm` runs | all $>0.2$ |
| P9c | Warm starts still end at different answers | spread (max − min) of final `rel_l2_u` over the 3 `E04-L-warm` seeds | $>0.1$ |
| P9d | Long runs still lose energy | max relative drift of $E$, all `E04-L-base` and `E04-L-warm` runs | all $>0.1$ |
| P10a | Width does not change the one-peak answer | `E04-W*-p1`: $\hat q(T)$ and $\hat h(0)$ vs `baseline-p1` | every run inside [min − 0.05, max + 0.05] of the baselines for $\hat q(T)$, and inside [min − 0.02, max + 0.02] for $\hat h(0)$ |
| P10b | The widest network reaches a loss at least as low | mean final total loss: `baseline-p1` vs `E04-W256-p1` | `baseline-p1` mean ≥ 1 × `E04-W256-p1` mean |
| P10c | Width does not fix two peaks | final `rel_l2_u`, all `E04-W*-p2` runs | all $>0.5$ |
| P10d | The two peaks still merge | `n_missing` in $[1,7]$, all `E04-W*-p2`, `E04-L-*` and `baseline-p2` runs | all more than half of the times in $[1,7]$ |
| P10e | Control: the merge measurement does not fire on a near-true network | `n_missing` in $[1,7]$, `near-true-p2` | all 0 |

Report without threshold:
- all measurements in tables, one row per run, grouped;
- $\hat q(t)$, $\hat h(t)$ plots against the reference;
- $E(t)$ plots;
- training-loss curves of the long runs next to the standard-length ones;
- `wall_s` per run.
