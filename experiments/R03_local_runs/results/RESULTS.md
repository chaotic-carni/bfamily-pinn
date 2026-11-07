# R03 V1 results (mixed precision)

| id | result |
|---|---|
| V1a | PASS |
| V1b | PASS |
| V1c | PASS |

## Predictions

### V1a: Mixed precision keeps the two-peak accuracy. `rel_l2_u` of `R03-V1-mixed-p2`, threshold: all 3 in $[0.16, 0.23]$

| run_name | rel_l2_u | ch_nonlocal | wall_s |
|---|---|---|---|
| R03-V1-mixed-p2 s0 | 0.2065 | 3.120e-06 | 1204 |
| R03-V1-mixed-p2 s1 | 0.1729 | 3.101e-06 | 1196 |
| R03-V1-mixed-p2 s2 | 0.1841 | 2.985e-06 | 1179 |

all of:

- `all_gt`: PASS; `rel_l2_u` > 0.16 for every row

- `all_lt`: PASS; `rel_l2_u` < 0.23 for every row

**PASS**

### V1b: Mixed precision keeps the final loss. `ch_nonlocal` ratio `R03-V1-mixed-p2` / `E07-p2-soft`, paired by seed, threshold: all 3 in $(1/3, 3)$

| seed | mixed | float64 | ratio |
|---|---|---|---|
| 0 | 3.120e-06 | 3.344e-06 | 0.9330 |
| 1 | 3.101e-06 | 3.159e-06 | 0.9815 |
| 2 | 2.985e-06 | 3.153e-06 | 0.9468 |

all of:

- `all_gt`: PASS; `ratio` > 0.333333 for every row

- `all_lt`: PASS; `ratio` < 3 for every row

**PASS**

### V1c: Mixed precision keeps the one-peak accuracy. `rel_l2_u` of `R03-V1-mixed-p1 s0`, threshold: $<0.02$

| run_name | rel_l2_u | ch_nonlocal | wall_s | met |
|---|---|---|---|---|
| R03-V1-mixed-p1 s0 | 0.0105 | 2.081e-07 | 1229 | yes |

threshold: `rel_l2_u` < 0.02 for every row

**PASS**

## Tables

### V1: mixed-precision runs next to their float64 twins from E07 (final values from meta.json; wall_s in s; GPU peak in MiB, not recorded for E07)

| case_id | seed | arm | run_name | rel_l2_u | ch_nonlocal | wall_s | gpu_mem_alloc_peak |
|---|---|---|---|---|---|---|---|
| peakon1 | 0 | float64 | E07-p1-soft s0 | 0.0095 | 2.126e-07 | 2214 | n/a |
| peakon1 | 0 | mixed | R03-V1-mixed-p1 s0 | 0.0105 | 2.081e-07 | 1229 | 995 |
| peakon2 | 0 | float64 | E07-p2-soft s0 | 0.2123 | 3.344e-06 | 2114 | n/a |
| peakon2 | 0 | mixed | R03-V1-mixed-p2 s0 | 0.2065 | 3.120e-06 | 1204 | 995 |
| peakon2 | 1 | float64 | E07-p2-soft s1 | 0.1803 | 3.159e-06 | 2128 | n/a |
| peakon2 | 1 | mixed | R03-V1-mixed-p2 s1 | 0.1729 | 3.101e-06 | 1196 | 995 |
| peakon2 | 2 | float64 | E07-p2-soft s2 | 0.1878 | 3.153e-06 | 2627 | n/a |
| peakon2 | 2 | mixed | R03-V1-mixed-p2 s2 | 0.1841 | 2.985e-06 | 1179 | 995 |

## Plots



## Run folders used

- `R03-V1-mixed-p2 s0`: `runs/failure_study/2026-11-07_19-13-25_mlp_peakon2_s0`
- `R03-V1-mixed-p2 s1`: `runs/failure_study/2026-11-07_19-33-41_mlp_peakon2_s1`
- `R03-V1-mixed-p2 s2`: `runs/failure_study/2026-11-07_19-53-48_mlp_peakon2_s2`
- `E07-p2-soft s0`: `runs/failure_study/2026-10-29_11-48-44_mlp_peakon2_s0`
- `E07-p2-soft s1`: `runs/failure_study/2026-10-29_14-26-59_mlp_peakon2_s1`
- `E07-p2-soft s2`: `runs/failure_study/2026-10-29_17-01-13_mlp_peakon2_s2`
- `R03-V1-mixed-p1 s0`: `runs/failure_study/2026-11-07_20-13-36_mlp_peakon1_s0`
- `E07-p1-soft s0`: `runs/failure_study/2026-10-29_11-11-41_mlp_peakon1_s0`
