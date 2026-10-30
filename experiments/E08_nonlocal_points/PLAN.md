# E08 plan (sections 1, 4 and 5 of ../briefs/E08_brief.md, verbatim; committed before any run)

## 1. Context (read, do not act on)

E07 trained with the nonlocal loss (`ch_nonlocal`) on the default point set only (`col_seed` 12345, which also seeds the nonlocal time samples, with `col_seed + 1`). It found:
- one peak, soft IC: rel $L^2$ 0.95–1.44%;
- two peaks, soft IC: rel $L^2$ 18–21%.

E06 then showed that strong-form results vary noticeably with the point set (one peak 9–20% across sets). E08 checks that E07's improvement is not luck of one point set. It repeats the soft-IC nonlocal runs on the three E06 point sets, with the same pairing (col_seed, seed) ∈ {(101, 0), (202, 1), (303, 2)}.

## 4. Runs

Common settings: `family=failure_study`, `dtype=float64`, `device=cuda`, `model=field_mlp` (64×4), `optim=peakon`, `eval_every=100`, `loss=ch_nonlocal`.

| run_name | case | j |
|---|---|---|
| `E08-p1 j{j}` | `peakon1_field_nl` with `case.col_seed` 101/202/303 and `seed` 0/1/2 | 0, 1, 2 |
| `E08-p2 j{j}` | `peakon2_field_nl`, same pairing | 0, 1, 2 |

That is 6 runs, `--jobs 1`, in the order p1 j0, p2 j0, p1 j1, p2 j1, p1 j2, p2 j2. Expect about 35–45 minutes each, so about 4 hours in total.

**Measurements:** the E07 set for the E08 runs. Show them alongside:
- E07 soft (`E07-p1-soft`, `E07-p2-soft`);
- E06 strong-form soft runs on the same point sets (`E06-p1-soft`, `E06-p2-soft`).

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P14a | One peak stays accurate on new points | `E08-p1`: rel $L^2$, $\lvert\hat q(T)-5\rvert$ | all 3: rel $L^2<0.05$ and $\lvert\hat q(T)-5\rvert<0.1$ |
| P14b | Better than the strong form on the same point set | `E08-p1` vs `E06-p1-soft`, and `E08-p2` vs `E06-p2-soft`, paired by `col_seed` | each E08 run's rel $L^2$ < half of the E06 run on the same point set |
| P14c | Two peaks stay well below the strong form and do not merge | `E08-p2`: rel $L^2$, `frac_missing` over $[1,7]$ | all 3: rel $L^2<0.4$ and `frac_missing` $<0.5$ |
| P14d | Energy holds | max relative drift of $E$, all E08 runs | all $<0.1$ |

Report without thresholds: all measurements next to E07 and E06, trajectories, energy curves and `wall_s`.

