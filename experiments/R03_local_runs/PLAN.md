# R03: settings for long local runs (validation V1 of mixed precision)

Brief R03 (2026-11-07). E10 runs on the local RTX 3060 Laptop (6 GB). R03 adds a GPU memory cap
(`device_mem_fraction`), optional activation checkpointing (`model.checkpoint_segments`), mid-run
resume (`ckpt_every`) and mixed precision (`precision: mixed`: Adam in float32, L-BFGS in float64,
accumulations in float64). This experiment is validation V1 of mixed precision; benchmark B1 and the
decisions for E10 are recorded in `experiments/E10_ut_representation/PLAN.md` ("Local-run settings (R03)").

## V1 runs

The E07 two-peak soft runs `E07-p2-soft s0, s1, s2` and `E07-p1-soft s0` again with `precision=mixed`:
same case (`peakon2_field_nl`, `peakon1_field_nl`), loss `ch_nonlocal`, optimiser `peakon`, seeds,
`eval_every=100`; plus `device_mem_fraction=0.85` and `ckpt_every=250`, which do not change the
training. Names `R03-V1-mixed-p2 s{k}` and `R03-V1-mixed-p1 s0`, family `failure_study`.

## Pre-stated thresholds (from the brief)

V1 passes if all hold:
- V1a: each `R03-V1-mixed-p2 s{k}` has rel $L^2$ within $[0.16, 0.23]$ (the E07 range 0.18–0.21, widened by 0.02);
- V1b: its final `ch_nonlocal` is within a factor 3 of `E07-p2-soft s{k}`;
- V1c: `R03-V1-mixed-p1 s0` has rel $L^2$ $<0.02$.

Every number is reported next to the float64 original, with the wall time of each run against its E07 twin.
