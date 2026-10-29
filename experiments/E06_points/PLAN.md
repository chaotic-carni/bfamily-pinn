# E06 plan (sections 1, 4 and 5 of ../briefs/E06_brief.md, verbatim; committed before any run)

## 1. Context (read, do not act on)

Every PINN run in E01–E05 used the **same** 3000 collocation points. `peakon_field_case` draws them from a generator fixed at seed 12345. The run `seed` only changes the network initialisation. So every conclusion so far holds for one particular point sample.

E06 retrains the key conditions from E01–E05 on **three new point sets**, and re-checks the loss comparisons on those point sets. It asks whether each conclusion still holds when the points change.

Each new point set is paired with a different network seed, (col_seed, seed) ∈ {(101, 0), (202, 1), (303, 2)}, so the spread across the three runs includes both sources of randomness.

## 4. Runs and steps

Common settings: `family=failure_study`, `dtype=float64`, `device=cuda`, `model=field_mlp` (width 64, depth 4 unless stated), `eval_every=100`, `optim=peakon` unless stated. Each training run uses one triple $j\in\{0,1,2\}$: `case.col_seed` = 101, 202, 303 and `seed` = 0, 1, 2.

| run_name | case | loss | other | E0x analogue |
|---|---|---|---|---|
| `E06-p1-soft j{j}` | `peakon1_field` | `ch_field` | | E01–E05 soft baseline |
| `E06-p2-soft j{j}` | `peakon2_field` | `ch_field` | | soft baseline |
| `E06-p1-hard j{j}` | `peakon1_field_hard` | `ch_field_hard` | | hard baseline |
| `E06-p2-hard j{j}` | `peakon2_field_hard` | `ch_field_hard` | | hard baseline |
| `E06-p1-warm j{j}` | `peakon1_field` | `ch_field` | `init_from` `E01-T2-soft s{j}` | E01 T3 |
| `E06-p2-warm j{j}` | `peakon2_field` | `ch_field` | `init_from` `E03-T6-soft s{j}` | E03 T7 |
| `E06-p1-ic{w} j{j}`, w ∈ {10, 100} | `peakon1_field` | `ch_field`, `ch_ic` weight w | | E02 T5 |
| `E06-p1-d8 j{j}` | `peakon1_field` | `ch_field` | `model.depth=8` | E05 |
| `E06-p2-d8 j{j}` | `peakon2_field` | `ch_field` | `model.depth=8` | E05 |
| `E06-p2-long j{j}` | `peakon2_field` | `ch_field` | `optim=peakon_long` | E04 L-base |
| `E06-p2-longwarm j{j}` | `peakon2_field` | `ch_field` | `optim=peakon_long`, `init_from` `E03-T6-soft s{j}` | E04 L-warm |

That is 36 training runs, at `--jobs 1`. Width 256 is left out on purpose: it takes more than 3 hours per run, and width had no effect in E04.

**Order:** all $j=0$ runs first (in the table's order), then $j=1$, then $j=2$. A partial run still covers every condition once. Within each $j$, put the two `long` runs last.

**Non-training steps** (after all runs):
- `scan`, once per new point set (`case_overrides: [col_seed=…]`): the E01 T1 quantities. That is `ch_pde` on the collocation points and `n_strip`, for $c\in\{0,0.1,…,2\}$ and $\varepsilon\in\{0,0.1,0.03\}$, on `peakon1_field`.
- `compare`, once per new point set, soft case `peakon2_field` and soft case `peakon1_field`. Each compares the near-true fits (`E01-T2-soft s0..2` for p1, `E03-T6-soft s0..2` for p2) with the `E06-*-soft` run trained on **that** point set.
- `measure`: the same measurements as E04 and E05 for every E06 run, each on its own case. That is:
  - rel $L^2$, $H^1$ and loss terms;
  - one peak: $\hat h(0)$ and $\hat q(T)$;
  - two peaks: `peaks_trajectory` with `min_height: 0.05`, `n_missing` over $[1,7]$, and the global peak position at $T$;
  - conservation;
  - `init_eval` and `end_eval`;
  - `wall_s`.

  Comparison groups (read only):
  - `old-p1` (`holden_raynaud` `peakon1_field s0..4`)
  - `old-p2` (`peakon2_field s0..4`)
  - `old-p1-hard` (`peakon1_field_hard s0..4`)
  - `old-p2-hard` (`peakon2_field_hard s0..4`)

Estimated time: about 7–9 hours.

## 5. Pre-stated predictions

Bands are the same as in E04 and E05: one-peak final position $\hat q(T)\in[4.73, 4.88]$ and starting height $\hat h(0)\in[0.918, 0.975]$.

| id | statement | measured as | threshold |
|---|---|---|---|
| P12a | Exact-kink blindness holds on every point set | scan: `ch_pde` at $\varepsilon=0$, all $c$, each point set | all $<10^{-10}$ |
| P12b | The smoothed loss still sees the speed | scan: argmin over $c$ of `ch_pde` at $\varepsilon\in\{0.1,0.03\}$, each point set | within $\pm0.25$ of 1 |
| P12c | The loss prefers the trained answer over the near-true networks on every point set | compare: mean total of near-true vs the E06 soft run on the same point set, p1 and p2 | near-true ≥ 100 × trained, for every point set and both cases |
| P12d | One-peak soft answer unchanged | `E06-p1-soft`: $\hat q(T)$, $\hat h(0)$ | all inside the bands |
| P12e | Two-peak soft answer unchanged | `E06-p2-soft`: rel $L^2$, `frac_missing` | all rel $L^2>0.5$ and `frac_missing` $>0.5$ |
| P12f | Hard IC freezes the peaks on every point set | `E06-p*-hard`: rel $L^2$ and global peak position at $T$ | all rel $L^2>1.0$ and peak position within 0.05 of the tallest initial peak (0 for both cases) |
| P12g | One-peak warm start leaves the truth and lands in the band | `E06-p1-warm`: start vs end rel $L^2$, end $\hat q(T)$ | end > 2 × start, and $\hat q(T)$ in the band, all 3 |
| P12h | Two-peak warm start leaves the truth | `E06-p2-warm`: start vs end rel $L^2$ | end > 2 × start, all 3 |
| P12i | IC weight raises the starting height | `E06-p1-soft`, `-ic10`, `-ic100`: mean $\hat h(0)$ | increasing over weights 1 → 10 → 100 |
| P12j | Depth 8 starts sharper than depth 4 on one peak | mean $\hat h(0)$: `E06-p1-d8` vs `E06-p1-soft` | d8 mean > soft mean |
| P12k | Depth 8 and longer training do not fix two peaks | `E06-p2-d8`, `E06-p2-long`: rel $L^2$ | all $>0.5$ |
| P12l | Longer training lowers the two-peak loss | mean final total: `E06-p2-long` vs `E06-p2-soft` | soft mean ≥ long mean |

Also report, without thresholds:
- every measurement, one row per run, with the old groups alongside;
- the `E06-p2-longwarm` runs (no prediction: E04 found 1 of 3 warm starts reached a better, lower-loss state, and this records how often it happens on new points);
- trajectory and energy plots;
- `wall_s`.
