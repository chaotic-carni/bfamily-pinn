# E07 plan (sections 0, 4 and 5 of ../briefs/E07_brief.md, verbatim; committed before any run)

## 0. Background (read, do not act on)

The loss so far is the expanded Camassa–Holm equation
$$u_t-u_{xxt}+3uu_x-2u_xu_{xx}-uu_{xxx}=0 .$$
It is exactly $(1-\partial_x^2)$ applied to the equivalent first-order nonlocal form
$$R:=u_t+uu_x+P_x=0,\qquad P=G*\Big(u^2+\tfrac12u_x^2\Big),\qquad G(x)=\tfrac12e^{-|x|},$$
so
$$P_x(x)=\int_{\mathbb R}-\tfrac12\,\mathrm{sgn}(x-y)\,e^{-|x-y|}\Big(u^2+\tfrac12u_x^2\Big)(y)\,dy .$$

The nonlocal form is valid for $H^1$ solutions, peakons included, and needs only first derivatives. For $u=p\,e^{-|x-q(t)|}$ with $\dot q=s$:
$$R=p(s-p)\,\mathrm{sgn}(x-q)\,e^{-|x-q|},\qquad \int R^2\,dx=p^2(s-p)^2 .$$
So a wrong speed is penalised over the whole domain, and the residual of a smoothed peak at the true speed **falls** as the peak sharpens. The strong form shows the opposite on both counts (E01).

A no-training check on saved networks, computed independently with this loss, gave:
- frozen hard-IC baselines: about $5\times10^{-2}$ (1 peak) and $0.49$ (2 peaks);
- near-true data fits: $10^{-5}$ to $8\times10^{-5}$;
- two-peak soft baselines: $6\times10^{-4}$ to $1.6\times10^{-3}$;
- one-peak soft baselines: about $10^{-6}$. This is lower than the near-true fits, because the blunted answer is close to a genuine smooth solution from blunted initial data. Its error is in the initial condition.

## 4. Runs and steps

Common settings: `family=failure_study`, `dtype=float64`, `device=cuda`, `model=field_mlp` (width 64, depth 4), `optim=peakon`, `eval_every=100`.

| run_name | case | loss | seeds |
|---|---|---|---|
| `E07-p1-soft s{k}` | `peakon1_field_nl` | `ch_nonlocal` | 0, 1, 2 |
| `E07-p2-soft s{k}` | `peakon2_field_nl` | `ch_nonlocal` | 0, 1, 2 |
| `E07-p1-hard s{k}` | `peakon1_field_nl_hard` | `ch_nonlocal_hard` | 0, 1, 2 |
| `E07-p2-hard s{k}` | `peakon2_field_nl_hard` | `ch_nonlocal_hard` | 0, 1, 2 |

That is 12 runs. **Order:** all seed-0 runs, then seed 1, then seed 2.

**Non-training steps:**
- `compare`, no training, on `peakon1_field_nl` and `peakon2_field_nl` with loss `ch_nonlocal`, and again with their `_hard` versions and `ch_nonlocal_hard`. Groups:
  - near-true fits: `E01-T2-soft`, `E03-T6-soft` (soft); `E01-T2-hard`, `E03-T6-hard` (hard);
  - old soft baselines: `holden_raynaud` `peakon1_field s0..4`, `peakon2_field s0..4`;
  - old hard baselines: `peakon1_field_hard s0..4`, `peakon2_field_hard s0..4`.
- `measure`: the E04 and E05 set for every E07 run, with the strong-form baselines as comparison groups. That is:
  - rel $L^2$, $H^1$ and loss terms (both the strong `ch_field` total and the `ch_nonlocal` total);
  - one peak: $\hat h(0)$ and $\hat q(T)$;
  - two peaks: `peaks_trajectory` with `min_height: 0.05`, `n_missing` over $[1,7]$, and the global peak position at $T$;
  - conservation;
  - `wall_s`;
  - training curves.

## 5. Pre-stated predictions

| id | statement | measured as | threshold |
|---|---|---|---|
| P13a | The nonlocal loss rejects the frozen answers | compare (hard): mean `ch_nonlocal` of the frozen hard baselines vs the near-true hard fits, 1 and 2 peaks | frozen ≥ 100 × near-true, both cases |
| P13b | The nonlocal loss prefers the truth over the merged two-peak answer | compare (soft, 2 peaks): mean `ch_nonlocal` of the soft baselines vs the near-true fits | baselines ≥ 5 × near-true |
| P13c | Hard IC no longer freezes one peak | `E07-p1-hard`: $\hat q(T)$, rel $L^2$ | all 3: $\lvert\hat q(T)-5\rvert<0.25$ and rel $L^2<0.3$ |
| P13d | Hard IC no longer freezes two peaks | `E07-p2-hard`: rel $L^2$, global peak position at $T$ | all 3: rel $L^2<0.5$ and $\lvert$position $-16.65\rvert<1$ |
| P13e | Soft IC, one peak, beats every strong-form baseline | `E07-p1-soft`: rel $L^2$ and $\hat h(0)$ | all 3: rel $L^2<0.094$ (the best strong-form baseline) and $\hat h(0)>0.955$ |
| P13f | Soft IC, two peaks, is far better and does not merge | `E07-p2-soft`: rel $L^2$, `frac_missing` | all 3: rel $L^2<0.5$ and `frac_missing` $<0.5$ |
| P13g | Energy holds better than in the strong-form baselines | max relative drift of $E$, all `E07-*-soft` runs | all $<0.1$ |

Also report, without thresholds:
- every measurement, one row per run, next to the strong-form baselines;
- trajectories $\hat q(t)$ and $\hat h(t)$ against the reference;
- $E(t)$;
- training curves;
- `wall_s` per run, against the strong-form runs.
