# How this code is organised

## Current layout

Everything tracked by git, except `runs/`, `mlruns/`, `mlflow.db`, caches and `*.egg-info`.

```
bfamily-pinn/
├── README.md                     setup and how to run
├── pyproject.toml                package metadata (pip install -e .)
├── requirements.txt              dependencies, cross-platform
├── requirements-lock-linux-cuda.txt  exact versions of the Linux / CUDA environment
├── .gitignore                    what git does not track (runs, MLflow, weights, experiment logs)
├── bpinn/                        the package
│   ├── run.py                    entry point of one training run: config -> run folder; memory cap, GPU peaks, resume (sections 3, 6)
│   ├── sweep.py                  experiment runner: spec.yaml -> runs, scans, comparisons, measurements, check; run resume, OOM retry (section 13)
│   ├── registry.py               the Registry class used by every registry
│   ├── autodiff.py               derivative(y, x) by autograd
│   ├── archive.py                move a bad run to _archive/ with a reason (and undo)
│   ├── analysis/
│   │   ├── runs.py               load run folders, metas, metrics, arrays; newest finished run by name; load a network
│   │   ├── measure.py            post-hoc measurements of finished runs (MEASURES registry) -> CSV + long CSV; strip and trapezoid helpers of energy_budget
│   │   ├── check.py              predictions (data specs, RULES registry), plots -> RESULTS.md
│   │   ├── peakon_report.py      summary tables and figures of a family -> reports/<family>/
│   │   └── explorer.ipynb        interactive look at finished runs
│   ├── data/
│   │   ├── registry.py           CASES, EVALUATORS, TRACKERS
│   │   ├── toy.py                toy ODE case
│   │   ├── peakons.py            ODE-PINN peakon case and evaluator
│   │   └── peakon_field.py       field-PINN peakon case (optional n_data points, col_seed, nl_times, field_rep, nl_chunk, ic_points), evaluator (chunked network pass), tracker
│   ├── diagnostics/              measurements of given fields or saved networks, no training
│   │   ├── fields.py             analytic fields (FIELDS registry): smoothed travelling peakon, Gaussian control, peakon sum; exact reference field, FieldNetwork
│   │   ├── field_scan.py         loss terms and related quantities of a field family over a parameter grid
│   │   ├── loss_compare.py       loss of saved networks (and of the exact field: reference group) on a chosen case / loss config
│   │   ├── conservation.py       mass and energy integrals M(t), E(t)
│   │   ├── loss_eval.py          loss terms of a field (ch_pde chunked for the u_t and u_x representations), dense-grid residual, travelling-wave integral, peak position
│   │   └── trajectory.py         peak position and height over time (highest peak, or the n highest local maxima)
│   ├── losses/
│   │   ├── registry.py           LOSSES, TWO_PASS (terms that compute their own gradient)
│   │   ├── toy.py                toy ODE terms
│   │   ├── peakon.py             ODE-PINN terms
│   │   └── ch_field.py           field-PINN terms (ch_pde, ch_nonlocal, ch_ic, ch_bc, field_data), the CH residuals, the u, u_t and u_x representations (field_u, field_u_grid), chunked nonlocal evaluation and the two-pass gradient of ch_nonlocal
│   ├── models/                   registry, build_model, MLP (optional activation checkpointing), ODE-PINN
│   ├── optim/                    OPTIMIZERS registry and builders (adam, lbfgs)
│   ├── physics/                  peakon ODEs, periodic version, projection, exact solutions, H^1 norms
│   ├── reference/                RK reference solver, Holden-Raynaud tables
│   ├── tracking/                 meta.json (git, environment), run-folder writers, unique run folders (claim_run_dir), config hash and checkpoint loading, MLflow
│   └── training/trainer.py       compute_loss, loss_and_backward (two-pass terms) and the staged training loop (precision per stage, resume.pt)
├── configs/
│   ├── config.yaml               defaults and top-level settings (seed, dtype, init_from, eval_every, precision, ckpt_every, device_mem_fraction, ...)
│   ├── family/                   holden_raynaud, sandbox, failure_study
│   ├── case/                     peakon1..12 (ODE-PINN), *_field / *_field_hard (field PINN), *_field[_hard]_data (fit by data), *_field_nl[_hard] (nonlocal grid), peakon2sep / peakon1p2 / peakon1T8 _field_nl (other peakon data), peakon2 / peakon1p2 _field_nl_dense (uniform nonlocal times) and _field_nl_ut (u_t representation), peakon2 / peakon1p2 _field_nl_dense_iccrest (IC points at the crests) and _field_nl_dense_icdense (4000 IC points), peakon2 / peakon1p2 _field_nl_dense_iccrest_ux (u_x representation), peakon3_field_nl_dense_iccrest (three peaks, crest IC), toy_sin
│   ├── model/                    mlp, field_mlp, field_mlp_kink (field_mlp plus smooth kink units), ode_pinn
│   ├── loss/                     toy, peakon_ode, peakon_ode_H, ch_field, ch_field_hard, ch_nonlocal, ch_nonlocal_hard, ch_nonlocal_ic10 (IC weight 10), ch_nonlocal_data (ch_nonlocal + field_data), ch_nonlocal_erate01 / ch_nonlocal_erate1 (ch_nonlocal + ch_erate 0.1 / 1), field_data
│   └── optim/                    adam, lbfgs, adam_lbfgs, peakon, peakon_long (3x the peakon iterations), peakon_adam / peakon_lbfgs (the two peakon stages alone, for stage-only training), peakon_fast (peakon with the L-BFGS options chosen by R05, variant L4), peakon_fast2 (peakon_fast with stall_fallback: float64, R06)
├── experiments/                  one folder per experiment, data only (section 13)
│   ├── E01_ch_peakon/            failure study of the field PINN on the CH peakon
│   │   ├── PLAN.md               the brief's context, tests and pre-stated predictions
│   │   ├── spec.yaml             steps, measurements, predictions and plots, run by bpinn.sweep
│   │   ├── logs/                 runner and per-step logs (not tracked)
│   │   └── results/              CSVs, figures, STATUS.md, RESULTS.md (tracked)
│   ├── E02_ch_peakon_ic/         hard-IC collapse and the IC-weight trade-off (same layout as E01)
│   ├── E03_ch_peakon2/           the same questions on two interacting peaks (same layout as E01)
│   ├── E04_long_wide/            longer training and wider networks on one and two peaks (same layout as E01)
│   ├── E05_depth/                network depth 2 and 8 on one and two peaks (same layout as E01)
│   ├── E06_points/               key conditions of E01–E05 retrained on three new collocation point sets (same layout as E01)
│   ├── E07_nonlocal/             the first-order (nonlocal) CH loss ch_nonlocal on one and two peaks (same layout as E01)
│   ├── E08_nonlocal_points/      the soft-IC ch_nonlocal runs retrained on the three E06 point sets (same layout as E01)
│   ├── E09_nonlocal_two_peaks/   why ch_nonlocal misses on two peaks: loss ranking, time-resolved measures, warm start, separated / taller / longer peaks (same layout as E01)
│   ├── E10_ut_representation/    predicting u_t (exact IC) vs u on the same uniform nonlocal times, and IC weight 10; T0 time-step check (same layout as E01)
│   ├── R03_local_runs/           validation V1 of mixed precision: the E07 soft runs with precision=mixed (same layout as E01)
│   ├── E11_ic_crests/            IC points clustered at the initial crests, or 4000 uniform IC points, vs the E10 u control; T11a ch_ic per IC layout (same layout as E01)
│   ├── R05_lbfgs/                L-BFGS options benchmark (stall stop, no line search, float32 evaluation, history 20) from Adam-only checkpoints, nl_chunk and parallel throughput; bench.py does the throughput runs and the decision (same layout as E01)
│   ├── E12_ux_representation/    the network predicts u_x (u rebuilt by integration in x) vs a u control (rule D3); T0 x-step check (rule D2) and crest sharpness (same layout as E01)
│   ├── E12b_ux_reruns/           the six E12 one-peak runs again with optim=peakon_fast2 (stall fallback), plus a rerun check of a never-stalled two-peak run (same layout as E01)
│   ├── D1_energy_budget/         energy and mass budget $dE/dt=2\int mR\,dx$ of trained networks, crest-strip shares of the leak and of the loss, tip width; no training (same layout as E01)
│   ├── E13_loss_or_path/         loss or path: L-BFGS-only float64 training from near-true starts (E03 data fits, and anchored fits trained with the first-order loss plus data) (same layout as E01)
│   ├── E14_energy_leak/          two ways to stop the energy leak: the energy-rate penalty ch_erate (weights 0.1, 1) and kink units (field_mlp_kink) against the E12 control (same layout as E01)
│   └── E15_erate_generalise/     the energy-rate penalty (0.1) on one tall peak (vs E12b-u-p1h) and on three peaks (peakon3, vs a control trained here) (same layout as E01)
├── reports/holden_raynaud/       summary tables and figures of the holden_raynaud family
├── tests/                        pytest suite (section 10)
└── docs/STRUCTURE.md             this document
```

---

This project is not a set of Jupyter notebooks. It is a small Python package (`bpinn`) plus a folder of configuration files. Every experiment is launched from the command line, and every run saves a complete record of itself. Notebooks only read finished runs.

This document explains why it is built this way, what happens when you launch a run, and how to add something new.

---

## 1. Why not notebooks

The earlier KdV work was done in notebooks. Over time this caused real problems:

| Problem with notebooks | What this repo does instead |
|---|---|
| The training loop is copied into every notebook, and the copies drift apart | One training loop (`bpinn/training/trainer.py`) used by every experiment |
| Changing an experiment means editing code, so old results can no longer be reproduced | Experiments are changed by editing or overriding a config, not code |
| Cells run out of order leave hidden state; a result may not come from the code you see | Every run is a fresh process started from the command line |
| Results live in cell outputs and get lost when the cell is re-run | Every run writes its own folder: config, metadata, metrics, arrays, weights |
| No record of which code, seed, device or settings produced a number | Each run records the git commit, seed, versions, device, timings and status |
| Comparing many runs means opening many notebooks | One explorer notebook and one report script read all runs of a family at once |

The cost is a little more structure up front. The benefit is that any number in a report can be traced back to the exact run that produced it.

---

## 2. The big picture

A run is defined by five choices plus a few settings:

| Choice | Question it answers | Example | Config folder |
|---|---|---|---|
| `family` | Which group of experiments does this run belong to? | `holden_raynaud` | `configs/family/` |
| `case` | Which problem, initial data, domain and training points? | `peakon2` (two peaks, one overtaking the other) | `configs/case/` |
| `model` | Which network? | `ode_pinn`, `field_mlp` | `configs/model/` |
| `loss` | Which loss terms, with which weights? | `peakon_ode`, `ch_field` | `configs/loss/` |
| `optim` | Which optimizers, in which order, for how long? | `peakon` (Adam then L-BFGS) | `configs/optim/` |

Settings in `configs/config.yaml`: `seed`, `note`, `run_name`, `device`, `dtype`, `log_every`, `init_from`, `eval_every`, `precision`, `ckpt_every`, `device_mem_fraction`, `tracking`.

Each choice is a small YAML file. A run picks one file from each folder:

```bash
python -m bpinn.run family=holden_raynaud case=peakon2 model=ode_pinn \
    loss=peakon_ode optim=peakon dtype=float64 note="ODE-PINN baseline"
```

Any single value can also be changed on the command line without touching a file, for example `model.width=128` or `seed=3`. Adding `-m` runs every combination of comma-separated values (`seed=0,1,2,3,4`).

The configuration system is [Hydra](https://hydra.cc). It merges the chosen files and the command-line overrides into one final config, and saves that config with the run.

---

## 3. What happens when you launch a run

`bpinn/run.py` is the entry point of one training run (`bpinn/sweep.py` launches it once per `run` step of an experiment, section 13). In order, it:

```
1. Hydra builds the final config and creates the run folder
       runs/<family>/<date>_<time>_<model>_<case>_s<seed>/
   (if that folder already belongs to another run started in the same second, the run writes to
   <folder>_2, <folder>_3, ... instead: tracking/run_dir.claim_run_dir; a folder holding a
   resume.pt is reused, section 6)
2. save config.yaml
3. set the seed, the default dtype (float32 / float64) and the device (cpu / cuda)
4. write meta.json with status "running", git commit, versions, device, start time
5. build the pieces by name:
       model  = MODELS[cfg.model.name](...)
       batch  = CASES[cfg.case.name](cfg.case, device)        # training points
       terms  = cfg.loss.terms                                 # list of {name, weight}
       stages = cfg.optim.stages                               # list of optimizer stages
6. train(model, batch, terms, stages, ...)                     # bpinn/training/trainer.py
7. save checkpoint.pt
8. evaluate against the reference: EVALUATORS[cfg.case.name](model, cfg.case, device)
       -> arrays.npz (solution, reference, errors on a fine grid)
       -> final errors into meta.json
9. always, even after a crash or Ctrl-C:
       save metrics.csv, set status to finished / failed / interrupted,
       record end time and wall time, mirror the run to MLflow
```

Step 9 matters: a run that crashes still leaves a readable folder that says it failed and why.

---

## 4. Registries: how names in the config become code

The config only contains names (`model: ode_pinn`, `loss term: peakon_ode`). A **registry** is a dictionary from those names to the actual functions or classes. There is one registry per kind of component:

| Registry | Defined in | Currently registered |
|---|---|---|
| `MODELS` | `bpinn/models/registry.py` | `mlp`, `mlp_kink`, `ode_pinn` |
| `CASES` | `bpinn/data/registry.py` | `toy_sin`, `peakon`, `peakon_field` |
| `EVALUATORS` | `bpinn/data/registry.py` | `toy_sin`, `peakon`, `peakon_field` |
| `TRACKERS` | `bpinn/data/registry.py` | `peakon_field` |
| `LOSSES` | `bpinn/losses/registry.py` | `toy_ode`, `toy_ic`, `peakon_ode`, `peakon_momentum`, `peakon_hamiltonian`, `ch_pde`, `ch_ic`, `ch_bc`, `field_data`, `ch_nonlocal`, `ch_erate` (two-pass / chunked: `ch_nonlocal`, `ch_erate`) |
| `OPTIMIZERS` | `bpinn/optim/registry.py` | `adam`, `lbfgs` |
| `FIELDS` | `bpinn/diagnostics/fields.py` | `peakon_field`, `gaussian_field`, `peakon_sum_field` |
| `MEASURES` | `bpinn/analysis/measure.py` | `meta`, `evaluator`, `loss_terms`, `u_at`, `peak_position`, `peak_trajectory`, `peaks_trajectory`, `position_at`, `height_at`, `position_error_at`, `reference_trajectory`, `mean_speed`, `mean_height`, `speed_height_error`, `n_missing`, `conservation`, `drift_rate`, `error_vs_time`, `nonlocal_residual_vs_time`, `ut_reconstruction`, `ux_reconstruction`, `right_end`, `crest_sharpness`, `energy_budget`, `tip_width`, `ic_at_crests`, `training_curves`, `curve_stats`, `kink_beta` |
| `RULES` | `bpinn/analysis/check.py` | `all_lt`, `all_gt`, `all_ge`, `all_le`, `corr_ge`, `mean_ratio_ge`, `monotone`, `within_range_of`, `argmin_within`, `equal_to_decimals`, `all_of`, `any_of` |

A component registers itself with a decorator:

```python
@LOSSES.register("peakon_ode")
def peakon_ode(model, batch, cfg):
    ...
```

All registries use the same small class, `bpinn/registry.py`. Asking for a name that does not exist fails immediately, before any training, and lists the valid names. A typo in a config therefore costs seconds, not a wasted hour of training.

Note: `case.name` picks the code (`peakon`, `peakon_field`), while `case.id` (`peakon2`) names the physical problem. The ODE-PINN and the field PINN on the same initial data share an `id`, so they can be compared directly.

---

## 5. The contracts: what each piece must provide

Because pieces are swapped by name, each kind of piece must follow the same rules. This is what lets any loss work with any model and any case.

**Case builder** (`bpinn/data/`): `(case_cfg, device) -> batch`
Builds everything training needs as a dictionary of tensors: collocation points, initial data, domain sizes. Example keys for the ODE-PINN: `t_col`, `q0`, `p0`, `t_max`, `b`, `period`.

**Evaluator** (`bpinn/data/`): `(model, case_cfg, device) -> (arrays, metrics)`
Compares the trained model with the reference solution on a fine grid. `arrays` go to `arrays.npz`, `metrics` (relative errors, $H^1$ error, drift of conserved quantities) go to `meta.json`.

**Loss term** (`bpinn/losses/`): `(model, batch, cfg) -> scalar tensor`
One physical or data constraint. The trainer adds the terms listed in the config:

$$\mathcal{L} = \sum_k w_k\,\mathcal{L}_k ,$$

and logs each $\mathcal{L}_k$ separately, so you can see which term is hard to reduce. At least one term is required and every weight must be $\ge 0$ (a negative weight makes the loss unbounded below; to drop a term, remove it from the list).

**Model** (`bpinn/models/`): any `torch.nn.Module`. Its config keys (except `name`) are passed to its constructor, so `width: 64` in the YAML becomes `width=64`.

**Optimizer builder** (`bpinn/optim/builders.py`): `(params, stage) -> torch optimizer`. Settings such as `lr` or the L-BFGS tolerances come from the stage entry in the config.

---

## 6. Training

`bpinn/training/trainer.py` has two functions:

- `compute_loss` adds up the listed loss terms with their weights.
- `train` runs the optimizer **stages** in order, for example 5000 Adam steps followed by 200 L-BFGS steps. Every optimizer is stepped through a closure (a function that recomputes the loss), which is what L-BFGS requires; Adam accepts it too, so one loop serves both. Every `log_every` steps it records the step, stage, elapsed time, total loss and each loss term.

Training never needs to know which model, case or loss it is running.

**Warm start (`init_from`).** Default `null`. Set to a run folder, `run.py` loads that run's `checkpoint.pt` into the freshly built model before training. The model config of that run must equal the current one, otherwise the run fails before training. The path is recorded in `meta.json` as `init_from`.

**Tracking during training (`eval_every`).** Default `0` (off, training exactly as before). If $> 0$, `run.py` builds a callback from the `TRACKERS` registry (by `case.name`) and passes it to `train()`; every `eval_every` steps its values are added as extra columns of that step's row in `metrics.csv`. The trainer only calls the callback and knows nothing about peakons. For `peakon_field` the columns are `rel_l2_u` (the evaluator's definition), `peak_pos_T` (the $x$ of $\max_x u(x,T)$), and `peak_height_0`, `peak_height_T` ($\max_x u(x,0)$ and $\max_x u(x,T)$ on the same grid). The callback is also evaluated before the first step and after the last, stored in `meta.json` as `init_eval` and `end_eval`.

**Long local runs (memory, resume, precision).** Four keys, all off by default (training exactly as before):
- `device_mem_fraction` (top level, default `null`): `run.py` calls `torch.cuda.set_per_process_memory_fraction(value)` at start-up, so going over the cap raises CUDA out-of-memory instead of spilling into system memory (under WSL a full GPU otherwise slows to a crawl). `run.py` also sets `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` unless it is set, turns TF32 matmuls off, and records `gpu_name`, `gpu_mem_alloc_peak` and `gpu_mem_reserved_peak` (`torch.cuda.max_memory_allocated` / `max_memory_reserved`, MiB, over the whole run) in `meta.json`.
- `model.checkpoint_segments` (MLP, default 0; not in the model configs, so set it with `++model.checkpoint_segments=2`): with autograd on, the forward pass runs as that many checkpointed segments (`checkpoint_sequential`, non-reentrant). Same outputs and gradients; activations inside a segment are recomputed in the backward pass. With `create_graph` derivatives (every field loss) the recomputed activations are kept for the second backward pass, so the saving can be small.
- `ckpt_every` (top level, default 0): every `ckpt_every` optimiser steps the trainer writes `resume.pt` in the run folder atomically (temp file, then rename): weights, optimiser state, stage index and step within the stage, global step, history, RNG states (torch CPU and CUDA, numpy, python), elapsed training time and the run's config hash (`run_dir.config_hash`: sha256 of the resolved config). A run launched in a folder holding a `resume.pt` (`hydra.run.dir=<folder>`) continues from it if the hash matches (it refuses otherwise): same folder, its `meta.json` kept with the step appended to `resumed_at_steps`, `init_eval` not recomputed, `wall_s` = training time up to the checkpoint plus the resumed process's time, GPU peaks the larger of the two processes. Weights and history equal those of an uninterrupted run. The sweep runner resumes automatically (section 13). `resume.pt` stays after the run.
- `precision` (top level, `float64` | `mixed`, default `float64`: every stage in the run's `dtype`). `mixed` needs `dtype=float64`: Adam stages run with the model, the batch (a cast copy) and the default dtype in float32, every other stage (L-BFGS) in float64, and the model is float64 again when training ends. Accumulations stay float64 in both: the cumulative time sum of the $u_t$ representation (`trapezoid_cumsum`) and the $P_x$ product of `ch_nonlocal` cast their inputs up and the result back down, and `nl_w` stays float64 in the float32 batch (`trainer.FLOAT64_KEYS`). The tracker callback, the final evaluation and all measures run in float64. `meta.json` records `precision` when it is not `float64`.

**L-BFGS options and stage-only training.** Stage keys, all with defaults that give the training exactly as before:
- `line_search_fn` (`strong_wolfe` | `null`, default `strong_wolfe`) and `history_size` (default 50), passed to `torch.optim.LBFGS`. With `null` there is no line search: each inner iteration moves by the fixed step `lr`.
- `stall_window` $w$ (default 0, off) and `stall_rtol` $r$ (default $10^{-4}$), read by the trainer for any stage: the stage stops after an outer step if $(L_{j-w}-L_j)/L_{j-w}<r$, where $L_j$ is the exact loss after $j$ outer steps, i.e. the value `optim.step` returns for outer step $j+1$ (no extra evaluation, so after outer step $k$ the test uses $L_{k-1}$ and the first possible stop is after step $w+1$). `meta.json` records `stopped_early_at` ($k$, outer steps done in the stage; `null` if it ran to the end).
- `eval_dtype` (`null` | `float32`, default `null`): the optimiser state and parameters stay in the stage's dtype (float64); the closure copies the parameters into a float32 twin of the model, evaluates loss and gradient there with a float32 copy of the batch (accumulations in float64 as under `precision: mixed`) and hands the gradient back cast to float64. `meta.json` records `eval_dtype`.
- `stall_fallback` (`null` | `float64`, default `null`; needs `eval_dtype: float32`): the first time the stall rule fires in the stage, the closure switches to float64 evaluations (the stage's own model and batch), the stall window starts again, and the stage continues with the same L-BFGS state and the same outer-step budget; a second stall stops the stage as above. `meta.json` records `switched_to_float64_at` (outer steps done at the switch; `null` if it never switched) next to `stopped_early_at`; `resume.pt` records whether the stage has switched. `configs/optim/peakon_fast2.yaml` is `peakon_fast.yaml` plus this key.
- Every run with an L-BFGS stage records `lbfgs_function_evals` (closure calls in L-BFGS stages) and `lbfgs_wall_s` (their wall time, tracker calls included) in `meta.json`.
- Stage-only training: an optimiser config may hold a single stage. `optim=peakon_adam` saves `checkpoint.pt` as every run; `optim=peakon_lbfgs init_from=<that run>` continues with L-BFGS. Under `precision: mixed` the Adam-only run ends with the model cast to float64 and the L-BFGS-only run loads it into its float64 model, as at the stage switch of a combined run; the two runs together give the combined run's weights ($10^{-12}$, `tests/test_lbfgs_options.py`). `peakon_lbfgs.yaml` spells out every L-BFGS key with its default.

**Changing one loss weight per run.** Weights are overridden on the command line by list index, e.g. `loss=ch_field loss.terms.1.weight=10` sets the `ch_ic` weight to 10 (in `ch_field.yaml` the terms are `ch_pde`, `ch_ic`, `ch_bc`). The saved `config.yaml` records the value used.

**Supervised data points (`n_data`).** Case key of `peakon_field`, default `0` (batch unchanged). If $> 0$, the batch gets `x_d`, `t_d`, `u_d`: `n_data` points uniform in the space-time box (own generator, seed 54321) with $u$ from the RK reference wave. The loss term `field_data` is the mean squared error against them.

**Collocation seed (`col_seed`).** Case key of `peakon_field`, default `12345` (the seed the points were always drawn with, so every existing batch is unchanged; a saved config without the key gets the same default). It seeds the generator of the `n_f` collocation points `x_f`, `t_f` only; the data points (seed 54321), the IC and BC points and the model seed are untouched. Everything that rebuilds the batch from a case config (tracker, evaluator, measurements, scans, comparisons) uses it. Example: `case.col_seed=101`.

**Nonlocal loss (`ch_nonlocal`).** The expanded CH equation is $(1-\partial_x^2)$ applied to the first-order nonlocal form
$$R=u_t+uu_x+P_x=0,\qquad P=G*\Big(u^2+\tfrac12u_x^2\Big),\quad G(x)=\tfrac12e^{-|x|},\qquad P_x(x)=\int-\tfrac12\,\mathrm{sgn}(x-y)\,e^{-|x-y|}\Big(u^2+\tfrac12u_x^2\Big)(y)\,dy,$$
valid for $H^1$ solutions, peakons included, and needing only first derivatives. The term `ch_nonlocal` (`bpinn/losses/ch_field.py`: `ch_nonlocal_residual`, `ch_nonlocal_of_field`) is the mean of $R^2$ on a uniform $x$ grid at a set of times; $u$, $u_t$, $u_x$ by autograd. $P_x$ at the grid nodes is $W f$ with $f=u^2+\tfrac12u_x^2$ on the grid and $W$ from `nonlocal_weights`: product integration, i.e. $f$ replaced by its piecewise-linear interpolant and every cell integrated exactly against the kernel (the kernel's jump at $y=x_i$ falls on a node, so on each cell it is one exponential). The integral is over the training domain only. Batch keys, added only when the case sets `nl_nt > 0` (default 0, batches unchanged): `nl_t` (`nl_nt` times uniform in $[0,T]$, generator seed `col_seed + 1`), `nl_x` (`nl_nx` uniform points over the training domain), `nl_w` (the `nl_nx` $\times$ `nl_nx` weights). The `*_field_nl[_hard]` cases are the field cases plus `nl_nt: 64`, `nl_nx: 1201` (same `id`, same collocation points); losses `ch_nonlocal` ($R$, IC, BC) and `ch_nonlocal_hard` ($R$, BC).

**Other peakon data (`_field_nl`).** Copies of a `_field_nl` case with a new `id`: `peakon2sep_field_nl` (`p0: [0.5, 2.0]`, the tall peak in front, so the peaks move apart; gap $q_2-q_1\geq4$ over $[0,8]$), `peakon1p2_field_nl` (`p0: [2.0]`, $T=5$), `peakon1T8_field_nl` (`p0: [1.0]`, $T=8$).

**Uniform nonlocal times and the $u_t$ representation.** Case key `nl_times` (default `random`, as above): `uniform` makes `nl_t` the `nl_nt` equally spaced times $t_k=kT/(\texttt{nl\_nt}-1)$, $0$ and $T$ included. Case key `field_rep` (default `u`: the network is $u$, batches unchanged). With `field_rep: ut` and `ut_nq` $=N$ (batch keys `field_rep`, `ut_nq`), the network output on the normalised inputs is $v\approx u_t$ and `field_u` returns
$$u(x,t)=u_0(x)+\sum_{j<k}\tfrac{\Delta}{2}\big(v(x,s_j)+v(x,s_{j+1})\big)+\tfrac{t-s_k}{2}\big(v(x,s_k)+v(x,t)\big),\qquad s_j=j\Delta,\ \Delta=T/N,\ k=\lfloor t/\Delta\rfloor\in[0,N-1],$$
with $u_0$ the initial peakon sum inside the graph, so $u(x,0)=u_0(x)$ for any weights (`hard_ic` must be false). Node rule: a time within $10^{-9}\Delta$ of a node $s_m$ ($m=0..N$, $T$ included) uses $k=m$; the partial step is then zero and autograd gives $u_t=v(x,s_m)$. Grouped evaluation: a call groups its points by unique $x$, evaluates $v$ once on (unique $x$) $\times$ ($s_0..s_K$, $K$ the largest node index needed), forms the cumulative sum and gathers; $v(x,t)$ itself is evaluated only at points off the nodes. A point whose $x$ is shared gets the node part as a first-order expansion around its group's first point (node values and their $x$-derivatives), so $u$, $u_x$, $u_t$, $u_{xt}$ are exact everywhere and higher $x$-derivatives at unshared $x$ (the collocation points of `ch_pde`). Under `torch.no_grad` the node grid is evaluated in chunks of `UT_CHUNK` points. With uniform times, `nl_nt - 1 == ut_nq` is required (the nonlocal times are the nodes). `field_u_grid(model, x, times, batch, with_ux)` evaluates a network on a grid in $x$-chunks covering all times; the evaluator, the trajectories and the conservation integrals use it for this representation. Measure `ut_reconstruction` (T0 of E10) applies the same rebuild to a network that predicts $u$.

**The $u_x$ representation.** With `field_rep: ux` and `ux_nq` $=M$ (batch keys `field_rep`, `ux_nq`, `ux_x_min`, `ux_x_max`), the network output on the normalised inputs is $w\approx u_x$ and `field_u` returns
$$u(x,t)=\sum_{j<k}\tfrac{\Delta}{2}\big(w(y_j,t)+w(y_{j+1},t)\big)+\tfrac{x-y_k}{2}\big(w(y_k,t)+w(x,t)\big),\qquad y_j=x_{\min}+j\Delta,\ \Delta=(x_{\max}-x_{\min})/M,\ k=\lfloor (x-x_{\min})/\Delta\rfloor\in[0,M-1]$$
over the training domain, so $u(x_{\min},t)=0$ exactly; the initial condition stays a loss term (`hard_ic` must be false) and $u(x_{\max},t)\approx0$ is left to `ch_bc`. Node rule (as for $u_t$, `ut_node_index` on $x-x_{\min}$): an $x$ on a node $y_m$ ($m=0..M$, $x_{\max}$ included) uses $k=m$, so autograd gives $u_x=w(y_m,t)$ there. Grouped evaluation (`_ux_field`): a call groups its points by unique $t$, evaluates $w$ once on (unique $t$) $\times$ ($y_0..y_K$), forms the cumulative sum along $x$ (`trapezoid_cumsum`, float64) and gathers; $w(x,t)$ itself only at points off the nodes. A point whose $t$ is shared gets the node part as a first-order expansion around its group's first point (node values and their $t$-derivatives), so $u$, $u_t$ and every $x$-derivative are exact (the node part does not depend on $x$). Node rule for the nonlocal grid: with `nl_nt` > 0, `ux_nq` must be a multiple of `nl_nx - 1`, so every `nl_x` is a node (error otherwise). `field_u_grid` and the chunked nonlocal evaluation (`nonlocal_fields`) go by chunks of times for this representation (each chunk: all $x$ plus $M+1$ node values per time); `ch_pde` in `loss_terms_of_field` takes `PDE_NODES // (M+1)` points per pass. Two-pass gradient: the leaves are $W=w$ and $W_t=w_t$ at (`nl_t`) $\times$ ($y_0..y_M$); on each time row $U=A_xW$, $U_x=W$, $U_t=A_xW_t$ at the `nl_x` nodes ($A_x$ the cumulative trapezoid matrix), so $g_W=A_x^\top g_U+g_{U_x}$ and $g_{W_t}=A_x^\top g_{U_t}$ by autograd; pass 2 recomputes $(w,w_t)$ on node chunks of `nl_chunk` points with the graph and back-propagates $\sum(g_Ww+g_{W_t}w_t)$. Measure `ux_reconstruction` (T0 of E12) applies the same rebuild to a network that predicts $u$; for a kinked field (the exact peakons) the rule is first order, since $u_x$ jumps at each crest.

**Chunked nonlocal term (`nl_chunk`).** Case key of `peakon_field`, default `0` (one graph over the whole nonlocal grid, batches unchanged; the batch key `nl_chunk` exists only when $>0$). The term depends on the network only through three grid arrays $U=u$, $U_x=u_x$, $U_t=u_t$ at the points $(x_i,t_k)$:
$$L_{nl}=\operatorname{mean}_{k,i}R_{ki}^2,\qquad R=U_t+U\,U_x+\big(U^2+\tfrac12U_x^2\big)W^\top,$$
so $\nabla_\theta L_{nl}=\sum_{\text{points}}\big(g_U\,\partial_\theta u+g_{U_x}\,\partial_\theta u_x+g_{U_t}\,\partial_\theta u_t\big)$ with $g=\partial L_{nl}/\partial(U,U_x,U_t)$. With `nl_chunk` $>0$:
- Evaluation: `ch_nonlocal_residual` (so `ch_nonlocal_of_field`, the registered `ch_nonlocal` value, the final evaluation of a run, and the measures `loss_terms` and `nonlocal_residual_vs_time`) computes $U,U_x,U_t$ in $x$-chunks covering all times with at most about `nl_chunk` network points each (node values of the $u_t$ representation included), with autograd per chunk, detached (`nonlocal_fields`, `nonlocal_residual_of`).
- Training (`ch_nonlocal_two_pass`, registry `TWO_PASS`): pass 1 computes the arrays, makes them leaves and gets $g$ for $w\,L_{nl}$ ($w$ the term's weight) by autograd on these grid arrays; $P_x$ and the mean in float64. Pass 2 recomputes each chunk with the graph and calls `torch.autograd.backward` on $\sum(g_Uu+g_{U_x}u_x+g_{U_t}u_t)$, accumulating into `.grad`. For `field_rep: ut` (every `nl_t` must be a node: uniform times, `nl_nt` = `ut_nq` + 1) the leaves are $V=v$, $V_x=v_x$ at the node grid (`nl_x` $\times$ $s_0..s_N$); $U=u_0+AV+\tfrac{t-s_k}{2}(V_k+V_k)$, $U_x=u_0'+AV_x+\tfrac{t-s_k}{2}(V^x_k+V^x_k)$, $U_t=V_k$ with $A$ the cumulative trapezoid sum (the formula of `_ut_field`), so autograd gives $g_V=A^\top g_U+g_{U_t}$ and $g_{V_x}=A^\top g_{U_x}$ (plus the vanishing $t-s_k$ terms); pass 2 runs over chunks of node points with $\sum(g_Vv+g_{V_x}v_x)$.
- The trainer's closure (`loss_and_backward`) zeroes the gradients, lets each active two-pass term accumulate its gradient, adds the other terms and runs one `backward()` for them; the total is the same weighted sum. Works for Adam and L-BFGS; under `precision: mixed` both passes run in the stage's dtype. Gradient and loss equal the single-graph ones to rounding (`tests/test_nl_chunk.py`).
- Node rule in lower precision: `ut_node_index` uses the tolerance $10^{-9}\Delta$ for float64 times (unchanged) and $10^{-3}\Delta$ for float32 times, computed in float64, so float32 copies of the nodes are still nodes.

**Energy-rate term (`ch_erate`).** For a field that decays at the ends, $dE/dt=2\int m\,R\,dx$ with $m=u-u_{xx}$, $R=u_t+uu_x+P_x$, $E=\int(u^2+u_x^2)dx$. The term is $L_E=\frac1{n_t}\sum_k\big(2\int mR\,dx|_{t_k}/E_0\big)^2$ over `erate_nt` (case key, default 81; batch key `erate_nt` only when set) uniform times taken from the nonlocal times, which must be uniform with `nl_nt` $-1$ a multiple of `erate_nt` $-1$ (`erate_rows`). It uses the `nl_x` grid (trapezoid), $P_x$ by `nl_w`, $u,u_x,u_t,u_{xx}$ by autograd, and float64 for the products, $P_x$, the integral and the square. $E_0=2\sum_{ij}p_ip_je^{-|q_i-q_j|}$, the exact energy of the initial peakon sum (batch keys `q0`, `p0`) on the whole line (`peakon_energy`, `erate_E0`; a batch key `erate_E0` overrides it). The case builder's batch keys are unchanged apart from `erate_nt` when the case sets it. Each time's part depends on that time's row only, so with `nl_chunk` $>0$ the term is evaluated in chunks of whole rows (at most `nl_chunk` points, at least one row) and trained by `ch_erate_chunked` (registry `TWO_PASS`), which back-propagates each chunk's part on its own: the exact gradient (`tests/test_energy_rate.py`). `field_rep` `u` only.

**Kink units (`mlp_kink`, `configs/model/field_mlp_kink.yaml`).** The MLP plus $K$ = `kink_units` (default 8) units on the last hidden features $z$: $s_k=\sqrt{h_k^2+\beta_k^2}-\beta_k$, $h_k=w_k^\top z+c_k$, $\beta_k=\mathrm{softplus}(\rho_k)+$ `kink_beta_min` (default $10^{-3}$), $u=a^\top z+d+b^\top s$. The MLP part is built first with the same initialisation, so the same seed gives the same weights as `field_mlp`; $w,c$ Xavier-normal / zero, $b=0$ (the model equals the MLP at initialisation), $\beta_k$ = `kink_beta_init` (default 0.3). A model with `final_meta()` adds its entries to `meta.json` at the end of training; for `mlp_kink` that is `kink_beta_final` (the $K$ values of $\beta$).

**IC point layouts (`ic_points`).** Case key of `peakon_field`, default `uniform`: the `n_ic` points `torch.linspace(x_min, x_max, n_ic)` as before (batches unchanged). `crests`: those plus, for each initial crest $q_{0,i}$, `ic_crest_n` points (default 41) evenly spaced on $[q_{0,i}-h,q_{0,i}+h]$, $h$ = `ic_crest_halfwidth` (default 0.5), built as $q_{0,i}+h\cdot$`linspace(-1, 1, n)` with the middle offset set to 0, so $q_{0,i}$ itself is a point exactly when `ic_crest_n` is odd; clipped to the training domain, merged with the uniform points and sorted (duplicates kept). `u_ic` is the exact peakon sum at every point, as before. Cases `*_field_nl_dense_iccrest` (`ic_points: crests`) and `*_field_nl_dense_icdense` (`n_ic: 4000`), same `id` as the dense cases.

**Exact reference field.** `fields.peakon_reference_field(q0, p0, b)` is the multipeakon solution $u=\sum_ip_i(t)e^{-|x-q_i(t)|}$, with $q_i,p_i$ from the RK solver at every distinct input time and linear in $t$ around it (slope from the peakon ODEs), so the value and $u_t$ by autograd are exact at every point. `FieldNetwork` wraps a field as a network of the field PINN (it takes the case's normalised inputs), and `reference_network(case_cfg, device)` gives the exact solution of a case that way, on the case with `hard_ic` false and `field_rep` `u`. In a `compare` step a group `{label, reference: true}` adds one row (`run_name` `reference`) with the same columns, its loss terms on the case batch; in a `measure` step a `select` entry `{reference: true, case, [case_overrides], group, columns}` adds one row measured like a network (no `meta.json`, so `meta` columns are NaN).

---

## 7. What every run saves

```
runs/<family>/<date>_<time>_<model>_<case>_s<seed>/
├── config.yaml     the full, final config (all choices and overrides)
├── meta.json       note, seed, dtype, git commit and whether the code had uncommitted changes,
│                   python / torch / CUDA versions, device and GPU name, start and end time,
│                   wall time, status (running / finished / failed / interrupted),
│                   error message if failed, final losses and errors
├── metrics.csv     loss terms over training
├── arrays.npz      prediction, reference and errors on the evaluation grid
├── checkpoint.pt   model weights (the model can be rebuilt from config.yaml)
├── resume.pt       mid-run state, only with ckpt_every > 0 (section 6)
└── .hydra/         Hydra's own record of the launch
```

**The run folder is the source of truth.** MLflow (`mlflow ui --backend-store-uri sqlite:///mlflow.db`) is only a dashboard view of the same data and can be switched off with `tracking.mlflow=false` without losing anything.

**Reproducing a run:** check out the commit in `meta.json`, then launch with the values in `config.yaml`. If `git_dirty` is true, the code had uncommitted changes at the time, so the commit alone is not enough. Commit before running experiments you intend to report.

---

## 8. Looking at results

| Tool | What it does |
|---|---|
| `python -m bpinn.analysis.peakon_report` | Reads all runs of a family, writes summary tables (median and spread over seeds) and figures to `reports/<family>/` |
| `bpinn/analysis/explorer.ipynb` | Pick a family from a dropdown, see a table of its runs, select runs, plot loss curves and solution against reference |
| `bpinn/analysis/runs.py` | The functions both of the above use to load run folders; usable from any notebook |
| `python -m bpinn.archive <run> --reason "..."` | Moves a bad run to `runs/<family>/_archive/` and records why. Nothing is deleted; `--undo` brings it back. Archived runs are hidden from the explorer unless asked for |

---

## 9. Physics and reference code

Physics is kept apart from the learning code, and checked on its own before any network result is trusted.

| Folder | Contents |
|---|---|
| `bpinn/physics/peakons.py` | The $2N$ peak ODEs for any $b$, $\sum_i p_i$ and the energy $H$ |
| `bpinn/physics/periodic.py` | The same on a periodic domain |
| `bpinn/physics/projection.py` | Turning a starting wave into peaks (the paper's two methods) |
| `bpinn/physics/exact.py` | Exact solutions used as test cases |
| `bpinn/physics/norms.py` | Exact $H^1$ norms and errors of peak sums |
| `bpinn/reference/rk_solver.py` | RK solver (DOP853, tolerance $10^{-10}$) on the same ODE code the networks use |
| `bpinn/reference/tables.py` | Reproduces Tables 1 and 2 of Holden and Raynaud (2006) |

The ODE right-hand side is written once, in PyTorch, and used both by the reference solver and by the ODE-PINN loss. A bug therefore cannot hide in one copy and not the other.

**Diagnostics (`bpinn/diagnostics/`).** Evaluate the field-PINN loss on any field $u(x,t)$ given as a callable, without training: analytic test fields (`fields.py`), the loss terms of a field, the residual on a dense grid, the travelling-wave integral $I(c,\varepsilon)=\int r(d)^2\,dd$ and the peak position (`loss_eval.py`). The loss terms are the same functions the registered losses call (`ch_field.py`: `ch_pde_of_field` etc.), so each formula exists once. `trajectory.py` gives $\hat q(t)=\arg\max_x u$ and $\hat h(t)=\max_x u$ at a list of times, on the same grid as `peak_position`; `peaks_trajectory` does the same for several peaks: the `n_peaks` highest strict local maxima on the grid, ordered left to right, NaN where fewer are found. `conservation.py` gives the Camassa–Holm invariants $M(t)=\int u\,dx$ and $E(t)=\int(u^2+u_x^2)\,dx$ by the trapezoid rule, $u_x$ by autograd (exact values $2\sum_i p_i$ and `h1_norm_sq`). `peaks_trajectory(..., min_height=h)` with $h>0$ ignores local maxima below $h$ and keeps the peaks found, NaN after them (so a merged peak is reported as one peak, not as a peak plus a wiggle of height about 0). `fields.peakon_sum_field` turns reference snapshots $q(t), p(t)$ into a field for testing these; the analytic fields are registered in `FIELDS`. `field_scan.py` evaluates a field family over a parameter grid (loss terms, `dense_pde`, `travelling_I`, `n_strip`). `loss_compare.py` evaluates saved networks under a chosen case and loss config (also on the command line: `--case`, `--loss`, repeatable `--group LABEL FAMILY RUN_NAME...`, `--u-at-T`, `--out`). It raises if a network's `hard_ic` differs from the case's.

**Rule:** anything that gradients flow through is written in PyTorch; numpy, scipy and pandas are used only outside training (reference solutions, analysis).

---

## 10. Tests

`pytest -q` from the repo root. The tests cover:

- registries: every component is registered, unknown names fail clearly;
- building blocks: derivatives, model shapes, loss rules (no empty list, no negative weights);
- physics: hand-computed values, energy conservation, the paper's numbers;
- the field evaluator: the chunked network pass equals the one-batch version (`test_evaluator.py`);
- the exact reference field and the time-resolved measures (`test_reference_and_time_measures.py`): the compare reference group on two peakons equals the exact two-peakon value, `error_vs_time` is 0 on the reference and combines to `rel_l2_u`, `nonlocal_residual_vs_time` on exact and wrong-speed peakons, `drift_rate` on a linear quantity, measure reference entries, the new peakon cases;
- the $u_t$ representation (`test_ut_representation.py`): $u(x,0)=u_0$ exactly, second-order rebuild of an analytic field, $u_t=v$ at the nodes, grouped evaluation equals per-point evaluation (with $u_x$, $u_t$, $u_{xt}$), `ch_nonlocal` of the rebuilt field, uniform `nl_times` and unchanged default batches, `ut_reconstruction` on a smooth field, grid measures and chunked `ch_pde` equal the per-time and one-pass values;
- the $u_x$ representation (`test_ux_representation.py`): $u(x_{\min},t)=0$ exactly; second-order rebuild of the Gaussian from its analytic $\partial_x$ ($<10^{-4}$ at `ux_nq` 1200); autograd $u_x=w$ at the nodes ($10^{-12}$); grouped evaluation equals per-point evaluation (with $u_x$, $u_t$), also without autograd and through `field_u_grid`; `ch_nonlocal` of the rebuilt Gaussian within its reconstruction error, also chunked by times; chunked `ch_pde`; `ux_reconstruction` on the Gaussian ($<10^{-4}$ at nq 1200) and on the exact two-peakon field (reference row); `right_end`; `crest_sharpness` of the exact field ($\approx e^{-\delta}$ of $2p_i$); case checks (multiple of `nl_nx - 1`, `hard_ic`); the two E12 case configs; a small `ux` run through the sweep (mixed precision, `peakon_fast`, `nl_chunk`) with the E12 measurements;
- the nonlocal term (`test_nonlocal.py`): exact one and two peakons, wrong speeds ($\int R^2dx\approx(s-1)^2$), sharper peaks give lower residual, $(1-\partial_x^2)R$ equals the strong residual on a Gaussian, quadrature exact for piecewise-linear $f$, default batches unchanged;
- the full pipeline: a short run from the command line writes every file; a forced failure is recorded as failed; archive and undo work;
- diagnostics: residual and loss of analytic fields, peak tracking (`test_trajectory.py`), conservation (`test_conservation.py`), loss comparison (`test_loss_compare.py`), field scan (`test_field_scan.py`);
- the energy-rate term (`test_energy_rate.py`): $2\int mR\,dx$ equals the analytic $dE/dt$ of a growing Gaussian ($10^{-4}$ relative) and is 0 for a translating Gaussian and the exact peakon; row-chunked gradient equals the single graph ($10^{-10}$) for `mlp` and `mlp_kink`, also through the trainer with `ch_nonlocal`; a short CLI run with `ch_erate`, kink units, `peakon_fast2` and mixed precision;
- three peakons (`test_three_peakons.py`): the case `peakon3_field_nl_dense_iccrest` has an RK reference that keeps the order (gaps > 1) and conserves $H$, its training domain is $[\min q_0-8,\max q(T)+8]$, the exact field has `ch_erate` 0 and $E_0=2\sum_{ij}p_ip_je^{-|q_i-q_j|}$, and the crest measures handle three crests on it (no missing crest, lags $<10^{-3}$, heights within $2\times10^{-3}$ of the reference, IC errors $<10^{-12}$, crest jump ratio $\approx e^{-\delta}$, tip width 0, energy-budget strips); `test_new_peakon_cases` and `test_crest_layout` include it;
- the kink model (`test_kink_model.py`): equals `field_mlp` with $b=0$, a unit approximates $|h|$ to $\beta_{min}$, finite derivatives at $h=0$, two-pass `ch_nonlocal` gradient ($10^{-10}$), the `kink_beta` measure;
- the chunked nonlocal term (`test_nl_chunk.py`): two-pass gradient equals the single-graph gradient ($10^{-12}$ relative) for `field_rep` `u`, `ut` and `ux` and several `nl_chunk` values (some not dividing the point count), same loss value; 20 Adam + 3 L-BFGS steps give the same weights ($10^{-10}$); chunked evaluation equals the single graph; defaults unchanged; float32 times are nodes; mixed precision with chunks;
- IC layouts (`test_ic_crests.py`): the uniform layout is the old batch; the crest layout contains every $q_{0,i}$, has $n_{ic}+41\times$(crests) points on the E11 cases, is sorted, has `u_ic` $=u_0$, changes nothing else, clips to the domain; `ic_at_crests` on the exact field has errors $<10^{-12}$;
- L-BFGS options (`test_lbfgs_options.py`): the defaults (and the defaults written out) are bitwise the old training; `peakon_adam` + `peakon_lbfgs` are the stages of `peakon`; `stall_window` stops on a flat loss after $w+1$ steps, not on a decreasing one, and is relative to the window; `line_search_fn: null` runs and lowers the loss; `eval_dtype: float32` evaluates a float32 model and batch (`nl_w` float64), keeps the parameters float64 and passes the float32 gradient as float64; the evaluation counter equals a manual count; Adam-only then L-BFGS-only from its checkpoint equals the combined run ($10^{-12}$, float64 and mixed, through the sweep and `bpinn.run`); `stall_fallback`: `peakon_fast2` is `peakon_fast` plus the key, without a stall the training is bitwise the same, on a flat loss it switches to float64 after $w+1$ steps and stops $w+1$ steps later, the switch keeps the optimiser object and its history, and it needs `eval_dtype: float32`;
- energy budget and tip width (`test_energy_budget.py`): on a translating Gaussian with a wrong speed both rates are 0 to rounding; on a Gaussian of growing height `dEdt_pred` equals `dEdt_meas` to $10^{-4}$ relative (mass to $2\times10^{-3}$, the $P$ boundary term); the exact one peakon keeps $E=2p^2$ with $\lvert$`dEdt_meas`$\rvert<10^{-3}E$; strip shares and their complements sum to 1; `tip_width` of a smoothed peakon grows with the smoothing and matches the analytic half-slope width; both measures run on `u` and `ux` networks;
- run folders (`test_run_dir.py`): `claim_run_dir` gives `_2`, `_3`, ... for a taken folder, reuses a folder with `resume.pt`, skips an old folder with `meta.json`; two `bpinn.run` processes given the same folder both finish, in separate folders;
- long local runs (`test_local_runs.py`): activation checkpointing gives the same outputs and gradients ($10^{-12}$); a run interrupted inside the Adam or the L-BFGS stage and resumed from `resume.pt` gives bitwise the same weights and history as an uninterrupted one (float64 and mixed); writing checkpoints changes nothing; default precision is bitwise the old training loop; under `mixed` the Adam stage is float32 and L-BFGS float64, and the cumulative sum and the $P_x$ product run in float64; the sweep resumes an interrupted run in the same folder, ignores a `resume.pt` of another config, and retries an out-of-memory run once with checkpointing;
- the experiment engine: sweep runner on tiny CPU runs (parallel equals sequential, `init_from` waits, resume, failure handling: `test_sweep.py`), measurements on exact peakon fields (`test_measure.py`), every check rule with a PASS and a FAIL case (`test_check.py`).

Run the tests after any change, before committing.

---

## 11. How to add something

**A new loss term**
1. Write a function `(model, batch, cfg) -> scalar` in a file under `bpinn/losses/` and decorate it with `@LOSSES.register("my_term")`.
2. If it is a new file, import it in `bpinn/losses/__init__.py` (this is what runs the decorator).
3. Use it in a loss config: `- {name: my_term, weight: 1.0}`.

**A new problem or equation**
1. In `bpinn/data/`, write a case builder (training points) and an evaluator (errors against a reference), registered in `CASES` and `EVALUATORS` under the same name. Import the file in `bpinn/data/__init__.py`.
2. Add the equation's residual as loss terms (above).
3. Add a case YAML in `configs/case/` with `name:` set to the registered name and a descriptive `id:`.
4. Add a test that checks the reference solution, before trusting any network result.

**A new model**
1. Write a `torch.nn.Module` in `bpinn/models/`, decorate it with `@MODELS.register("my_model")`, import it in `bpinn/models/__init__.py`.
2. Add a YAML in `configs/model/`; its keys become the constructor's arguments.

**A new group of experiments**
Add `configs/family/<name>.yaml` containing `name: <name>`. Its runs will go to `runs/<name>/`.

**A new experiment from a brief (`experiments/`)**
Each brief gets `experiments/<id>_<topic>/` with `PLAN.md` (the predictions, committed before any run), `spec.yaml` (section 13), `logs/` (not tracked) and `results/` (tracked, written by the sweep). No experiment-specific Python: if an experiment needs a measurement or rule the engine lacks, add it as a generic, tested registry entry (`MEASURES` in `analysis/measure.py`, `RULES` in `analysis/check.py`, `FIELDS` in `diagnostics/fields.py`). Files under `experiments/*/results/` do not count towards `git_dirty`, so the sweep can write results while its runs still record clean code; any other change, including to `spec.yaml`, does.

---

## 12. Conventions

- Every run needs a `note` saying why it exists. The run refuses to start without one.
- Use `dtype=float64` for anything that uses L-BFGS; in float32 it stops early.
- Never delete a run that might be reported; archive it with a reason.
- Commit before running experiments you will report, so `meta.json` points at real code.
- `runs/`, `mlruns/`, `mlflow.db` and `*.pt` are not tracked by git. Share runs as a zip on a GitHub release, and summaries through `reports/`.

---

## 13. How to run an experiment

An experiment is data, not code: `experiments/<name>/spec.yaml` says what to train, what to measure and what was predicted; `PLAN.md` holds the plan; `results/` holds what the engine writes. Launch detached:

```
tmux new-session -d -s <session> 'source ~/venvs/bpinn/bin/activate && python -m bpinn.sweep experiments/<name>/spec.yaml --jobs 3'
```

and check on it with `cat experiments/<name>/results/STATUS.md` or `tail -n 30 experiments/<name>/logs/runner.log`.

**The runner (`bpinn/sweep.py`).** It goes through `steps` in order.
- `--jobs N` (default 1) runs up to N `run` steps at once, each its own `python -m bpinn.run` process. A run with `init_from` waits for its source step. Every other step waits until all steps listed before it have ended, and these steps run one at a time.
- **Resuming.** A second launch skips a `run` step whose `run_name` already has a finished run in its family. `scan`, `compare` and `measure` steps are skipped if their output file exists; `check` always runs. To redo a measurement, move its CSV away first.
- **Resuming an interrupted run.** If the newest folder of a `run` step's `run_name` is not finished (`meta.json` status `running`, `failed` or `interrupted`) and holds a `resume.pt` (config `ckpt_every > 0`) whose config hash equals that of the step's config (composed with Hydra from the same overrides), the runner launches the run in that folder and it continues from the checkpoint (`RESUME` in `runner.log`, note `resumed` in `STATUS.md`). A `resume.pt` of another config is not used (`NO RESUME`); the run starts in a new folder.
- **Out-of-memory retry.** A `run` step that fails with CUDA out-of-memory (its `meta.json` error) is retried once from the start in a new folder with `++model.checkpoint_segments=2` and nothing else changed (environment `BPINN_OOM_RETRY=1`, so `meta.json` has `oom_retry: true`; note `oom_retry` in `STATUS.md`). A second failure is FAILED and the runner goes on.
- **Failures.** A step that fails is logged as FAILED and the runner goes on. Runs whose `init_from` source failed, or has no finished checkpoint, are SKIPPED.
- **Records.** `results/STATUS.md` has one row per step (status, run folder or output, note) and is rewritten on every change. `logs/runner.log` and one log per step live in `logs/` (not tracked).
- **Commit.** At the end the runner commits `results/` with the message `<name>: results`, by explicit path and only if something changed. It never pushes. `commit: false` in the spec turns this off.
- **Run folders.** Each run's folder name takes the launch time, made unique per launch, so parallel runs never share a folder.
- **Options.** `--out DIR` writes `results/` and `logs/` under DIR and does not commit: use it to regenerate an experiment elsewhere. `--runs-root DIR` reads and writes run folders under DIR instead of `runs/`. `--step NAME` executes one non-run step in place.

**Step types.**

| type | does | keys |
|---|---|---|
| `run` | one training run | `run_name`, `overrides` (Hydra, after `common`), optional `init_from: {run_name, family}`, `note` |
| `scan` | `diagnostics/field_scan.py`: a `FIELDS` family over a grid | `name`, `out`, `case`, `field`, `grid`, `quantities` (`loss_terms`, `dense_pde`, `travelling_I`, `n_strip`), `fixed`, `device` (default cpu), `case_overrides` |
| `compare` | `diagnostics/loss_compare.py` | `name`, `out`, `case`, `loss`, `groups: [{label, family, run_names}` or `{label, reference: true}]`, `u_at_T`, `case_overrides` |
| `measure` | `analysis/measure.py` | `name`, `out`, `long_out`, `select`, `measures`, `n_t` (time grid on $[0,T]$, default 201), `case` (`own` or a case name), `case_overrides` (`key=value` merged into a named case), `sort_by` |
| `check` | `analysis/check.py`: `predictions`, `tables` and `plots` → `RESULTS.md` | `name` |

**Matrix.** Any list entry that is a dict with a `matrix` key becomes one entry per matrix point, with `{k}` (or `{k:fmt}`) filled in everywhere inside it. A string that is exactly `"{k}"` keeps the value's type. A matrix is either a dict of lists (the product, first key outermost) or a list of dicts (explicit points). Other braces, such as LaTeX, are left alone.

**Measurements (`MEASURES`).** Rows: `group` (if any selection has one), the constant `columns`, `run_name`, `run`, then the measurement columns in order. Time series go to `long_out` with `run_name` and then `t` or `step`. `t: T` means the case's $t_{max}$; times snap to the nearest grid time.

| name | columns |
|---|---|
| `meta` {keys: {col: dotted key}} | values of `meta.json` (`final.*`, `init_eval.*`, `end_eval.*`), NaN if absent |
| `evaluator` {keys} | the case evaluator's metrics (`rel_l2_u`, `h1_rel_max`) |
| `loss_terms` {terms \| loss, total} | unweighted terms (weight-1 names, or a loss config with its weights), `total` if asked |
| `u_at` {x, t} | `u_{x}_T` |
| `peak_position` {t, column, n} | argmax of $u(\cdot,t)$ |
| `peak_trajectory` {n, long} / `peaks_trajectory` {n_peaks, n, min_height, long} | none; store $\hat q,\hat h$ for the summaries below, `long` adds them to the long table |
| `position_at`, `height_at` {t, columns} | one column per peak |
| `position_error_at` {t, columns, signed} | $\lvert\hat q_i(t)-q_i(t)\rvert$ against the RK reference (signed: the lag $q_i(t)-\hat q_i(t)$) |
| `mean_speed`, `mean_height` {t0, t1, column, peak} | mean speed and height over a window |
| `speed_height_error` {dt, t0, t1, columns} | per peak, median $\lvert\hat v_i-\hat h_i\rvert/\hat h_i$ ($\hat v_i$ by central difference over $\pm$dt), times with all peaks found |
| `reference_trajectory` {long} | none; the exact $q_i(t)$ (RK) and tip heights $u(q_i,t)$ into the long table (default `q_ref{i}`, `h_ref{i}`) |
| `n_missing` {column, t0, t1, times_column} | times with a peak missing, counting only times in $[t_0,t_1]$ (default all); `times_column` adds the number of times in the window |
| `conservation` {n, long} | `M0_rel`, `E0_rel` (relative to exact), `M_drift`, `E_drift`; `long` adds $M$, $E$ |
| `drift_rate` {windows: {column: [t0, t1]}, quantity} | $(Q(t_0)-Q(t_1))/(t_1-t_0)$ of $Q$ = `E` (default) or `M` from a `conservation` measure before it |
| `error_vs_time` {at, column} | none, or `err_t{t}` at the times in `at`; long `err_t`: $\|\hat u(\cdot,t)-u(\cdot,t)\|_{L^2}/\|u(\cdot,t)\|_{L^2}$ on the evaluator's $x$ grid at each grid time (over the evaluator's times it combines to `rel_l2_u`) |
| `nonlocal_residual_vs_time` {n_t, chunk} | `R2_dense` (mean $R^2$ of `ch_nonlocal` over n_t uniform times, default the grid), `R2_train` (over the batch's `nl_t`), `R2_ratio`; long `R2_t` (own long table if n_t differs from the grid) |
| `ic_at_crests` | at each initial crest $q_{0,i}$ (left to right, $i=1,2,\dots$): `u0hat_c{i}` $=\hat u(q_{0,i},0)$ and `u0err_c{i}` $=|\hat u(q_{0,i},0)/u_0(q_{0,i})-1|$ |
| `ut_reconstruction` {nq} | for a network predicting $u$ (or a reference row): `rec_rel_l2_nq{n}`, `rec_max_nq{n}` for each n, the trapezoid rebuild of the $u_t$ representation from $v=\partial_tu$ (autograd) at $T/n$ steps against $u$ itself, on the evaluator's $(t,x)$ grid |
| `ux_reconstruction` {nq} | for a network predicting $u$ (or a reference row): `rec_rel_l2_nq{n}`, `rec_max_nq{n}` for each n, the trapezoid rebuild of the $u_x$ representation from $w=\partial_xu$ (autograd) at $(x_{\max}-x_{\min})/n$ steps, starting from $\tilde u(x_{\min},t)=0$, against $u$ itself on the evaluator's $(t,x)$ grid |
| `right_end` {column} | `right_end` $=\max_t\lvert u(x_{\max},t)\rvert$ over the grid times ($x_{\max}$ the right end of the training domain) |
| `crest_sharpness` {delta, t0, column} | after a `peak_trajectory` / `peaks_trajectory`: per crest $i$ (left to right, matched to the reference peakons left to right) the jump $u_x(\hat q_i-\delta)-u_x(\hat q_i+\delta)$ ($\delta$ default 0.05, autograd) against the exact $2p_i(t)$; long `jump{i}`, `jump{i}_ex`, `jump_ratio` (measured / exact for the crest with the largest exact $p_i(t)$; NaN where a crest is missing); `jump_ratio_mean` (mean of `jump_ratio` over grid times in $[t_0,T]$, $t_0$ default 0.5) and `jump_ratio_n` (times averaged). The exact field gives $\approx e^{-\delta}$ |
| `energy_budget` {n_t, nx, deltas, min_height, n, t0, t1} | at n_t (default 161) uniform times on the uniform grid of nx (default 4801) points over the training domain: $E=\int(u^2+u_x^2)dx$, $M=\int u\,dx$ (trapezoid; $u,u_x,u_t,u_{xx}$ by autograd), `dEdt_meas`, `dMdt_meas` (`np.gradient` in $t$: central inside, one-sided at 0 and $T$), and with $R=u_t+uu_x+P_x$ ($P_x$ by the product integration of `ch_nonlocal` on this grid) and $m=u-u_{xx}$: `dEdt_pred` $=2\int mR\,dx$, `dMdt_pred` $=\int R\,dx$. Strips $S_\delta$ of half-width $\delta$ (default 0.1, 0.2, 0.5) around the crests found by `peaks_trajectory` at these times (as many as the case's `q0`, `min_height` default 0.05): `leak_share_d{δ}` (share of $2\int mR$ from $S_\delta$), `loss_share_d{δ}` (share of $\int R^2$), `strip_frac_d{δ}` (strip width / domain length). Long `E_b`, `M_b`, the four rates and the shares (own long table if n_t differs from the grid). Scalars: `budget_err` $=\lvert\int_{t_0}^{t_1}(\text{meas}-\text{pred})dt\rvert/\lvert E(t_1)-E(t_0)\rvert$ over $[t_0,t_1]$ (default $[0.25,T-0.25]$), `dEdt_corr` (Pearson, same window), `dE_rel` $=\lvert E(T)-E(0)\rvert/E(0)$, `dM_rel` likewise, and the time means of every share and strip fraction (same names). On the truncated domain $\int R\,dx=dM/dt+P(x_{\max})-P(x_{\min})$, and $P$ decays only like $e^{-\text{distance}}$ |
| `tip_width` {side, n, t0, column} | after a `peak_trajectory` / `peaks_trajectory`: per crest $i$, $\varepsilon_i(t)$ = distance between the points nearest $\hat q_i$ on each side where $\lvert u_x\rvert$ (autograd, n points over $\hat q_i\pm$ side, side default 0.3) first reaches half of $\lvert u_x(\hat q_i\mp\text{side})\rvert$; long `eps{i}`; `eps_mean` (mean for the crest with the largest exact $p_i(t)$ over grid times in $[t_0,T]$, $t_0$ default 0) and `eps_n` |
| `training_curves` {columns, dropna, stage} | rows of `metrics.csv` into the long table; with `stage` (e.g. `lbfgs`) only that stage's rows |
| `kink_beta` | `kink_beta_min`, `kink_beta_median` of `meta.json` `kink_beta_final` (models with kink units); NaN otherwise |
| `curve_stats` {column, stats, stage} | scalars of one `metrics.csv` column over the rows where it is set (optionally one `stage`): `stats` {out_column: first, last, min, max or mean}, first / last in step order; NaN if no row has the column |

**Predictions.** Each has `id`, `statement`, `data`, `rule`, and optionally `show`, `formats`, `expect_rows` and `report`. The verdict is PASS, FAIL or MISSING: MISSING when the rule has no rows to judge or the row count differs from `expect_rows`.

A data spec is applied in this order:
1. `csv` (a file in `results/`) or `concat` (a list of data specs);
2. `merge` {csv, by, columns}: adds those columns of another file, matched on column `by` (e.g. a measurement's `group` onto its long table);
3. `query` (pandas, python engine);
4. `rename`;
5. `assign` (constant columns);
6. `extract` {new: [column, regex]};
7. `derive` {new: expression};
8. `groupby` with `agg` {new: [fn, column, (query)]}, where fn is mean, min, max, median, sum, count, first, or argmin/argmax with a key column (no rows in, no rows out, with the same columns);
9. `post` (expressions after aggregation);
10. `sort`;
11. `columns`.

**Rules (`RULES`).** `where` limits the rows any rule looks at.

| rule | passes when |
|---|---|
| `all_lt` / `all_gt` {column, threshold} | every row's value is below / above the threshold; the threshold is a number or `{agg, column, where}` (e.g. the mean of the baselines) |
| `all_ge` / `all_le` {column, threshold} | the same with $\geq$ / $\leq$ |
| `corr_ge` {x, y, threshold, method} | the correlation of columns x and y over the rows (`method` spearman, the default, or pearson) is $\geq$ threshold; MISSING with fewer than 2 rows |
| `mean_ratio_ge` {column, a, b, k} | mean over rows `a` $\geq k\times$ mean over rows `b` |
| `monotone` {column, key, direction, order, average, key_range, per} | the values are strictly monotone over the key in the given order; `average` takes means over equal keys first, `key_range` keeps keys in $[lo,hi]$, `per` checks each group separately |
| `within_range_of` {column, a, b, margin} | every value of `a` lies in $[\min b-lo,\ \max b+hi]$ |
| `argmin_within` {value, key, interval, per} | the key at the minimum lies in the interval, for each `per` value |
| `equal_to_decimals` {column, a, b, decimals} | the single rows `a` and `b` are equal after rounding |
| `all_of` / `any_of` {rules, per_row} | all / any of the sub-rules pass; with `per_row` the row-wise sub-rules are combined row by row and every row must pass |

Additions to the brief's list, each generic: a threshold given as an aggregate of other rows (E03 P8a), `per` on `monotone` (E03 P8b), the `extract` transform, and `report` lines.

**Plots.** Each entry of `plots` has `out`, `data`, `x` and `y` (a column or a list). Optional keys:
- `kind`: `line` or `scatter`;
- `group`: one series per value of a column;
- `panels`: one panel per value of a column, or `y_panels: true` for one panel per y column;
- `logy`, `hline`, `diag` (a $y=x$ line), `title`;
- `ref` {y column: reference column}: the reference column drawn once per panel, dashed black.

**Tables.** `tables` lists tables without a threshold, each {`title`, `data`, `columns`, `formats`}. They go in a "Tables" section after the predictions, which is left out when a spec has none.

**RESULTS.md** holds:
1. the summary table (id, result);
2. one section per prediction: data table, threshold, the rule's values, verdict;
3. the tables, if any;
4. the plots;
5. the run folders used, taken from the `run_name` and `run` columns of the step outputs.

It has no prose.

**Full example: `experiments/E01_ch_peakon/spec.yaml`, annotated.**

```yaml
# E01: CH single peakon, field PINN failure study. Plan and thresholds: PLAN.md.
# Run: python -m bpinn.sweep experiments/E01_ch_peakon/spec.yaml --jobs 3
name: E01                      # short id: run notes "E01 <run_name>", commit "E01: results"
title: E01 results             # first heading of RESULTS.md
# Hydra overrides given to every run step (family decides where runs go and where
# finished runs are looked up). Optional: note (template, default "{experiment} {run_name}"),
# commit (default true), runs_root (default runs).
common: [family=failure_study, model=field_mlp, optim=peakon, dtype=float64, device=cuda]

steps:
  # T1: loss of the travelling field u_{c,eps} against the speed c, no training
  - type: scan                 # analytic field family over a grid (bpinn/diagnostics/field_scan.py)
    name: T1
    out: t1_loss_vs_speed.csv
    case: peakon1_field
    field: peakon_field
    grid:                        # product of the lists, first key outermost; passed to FIELDS[field]
      eps: [0.0, 0.3, 0.1, 0.03, 0.01]
      c: [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0,
          1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0]
    quantities:                  # one or more columns each, in order
      - {name: loss_terms, terms: [ch_pde, ch_ic, ch_bc]}
      - dense_pde
      - travelling_I
      - {name: n_strip, width: 3}

  # T2: fit the exact solution by data, soft and hard IC
  - type: run                  # one python -m bpinn.run per matrix point
    matrix: {k: [0, 1, 2]}       # {k} below is filled in; a list of dicts gives explicit points
    run_name: "E01-T2-soft s{k}"  # identity: skipped if a finished run with this name exists
    overrides: ["seed={k}", case=peakon1_field_data, loss=field_data, eval_every=500]
  - type: run
    matrix: {k: [0, 1, 2]}
    run_name: "E01-T2-hard s{k}"
    overrides: ["seed={k}", case=peakon1_field_hard_data, loss=field_data, eval_every=500]

  # T3a: standard soft-IC PINN loss of the near-true networks against the trained baselines
  - type: compare              # loss of saved networks on one case / loss config (loss_compare.py)
    name: T3a
    out: t3a_loss_comparison.csv
    case: peakon1_field
    loss: ch_field
    groups:
      - {label: T2-soft, family: failure_study,
         run_names: ["E01-T2-soft s0", "E01-T2-soft s1", "E01-T2-soft s2"]}
      - {label: baseline, family: holden_raynaud,
         run_names: ["peakon1_field s0", "peakon1_field s1", "peakon1_field s2",
                     "peakon1_field s3", "peakon1_field s4"]}

  # T3: warm start from T2-soft, train on the PINN loss only
  - type: run
    matrix: {k: [0, 1, 2]}
    run_name: "E01-T3-soft s{k}"
    init_from: {run_name: "E01-T2-soft s{k}"}   # waits for that step; resolved to its newest
                                                 # finished folder (optional family:, default the run's)
    overrides: ["seed={k}", case=peakon1_field, loss=ch_field, eval_every=100]

  # meta.json values and training curves of the E01 runs
  - type: measure              # post-hoc measurements of finished runs (bpinn/analysis/measure.py)
    name: runs
    out: runs.csv
    long_out: curves.csv         # time series (here training curves), long format
    select:                      # run_names (or glob, where), optional group label and constant columns
      - {matrix: {k: [0, 1, 2]}, group: T2-soft, family: failure_study,
         run_names: ["E01-T2-soft s{k}"], columns: {seed: "{k}"}}
      - {matrix: {k: [0, 1, 2]}, group: T2-hard, family: failure_study,
         run_names: ["E01-T2-hard s{k}"], columns: {seed: "{k}"}}
      - {matrix: {k: [0, 1, 2]}, group: T3-soft, family: failure_study,
         run_names: ["E01-T3-soft s{k}"], columns: {seed: "{k}"}}
    measures:
      - name: meta
        keys: {rel_l2_u: final.rel_l2_u,
               start_rel_l2_u: init_eval.rel_l2_u, end_rel_l2_u: end_eval.rel_l2_u,
               start_peak_pos_T: init_eval.peak_pos_T, end_peak_pos_T: end_eval.peak_pos_T}
      - {name: training_curves, columns: [peak_pos_T, rel_l2_u], dropna: rel_l2_u}

  - type: check                # predictions and plots below -> RESULTS.md (always re-run)
    name: summary

predictions:                     # evaluated by the check step, in this order
  - id: P1a
    statement: "`ch_pde` at $\\varepsilon=0$, threshold: all $< 10^{-10}$ (collocation and dense grid)"
    data: {csv: t1_loss_vs_speed.csv, query: "eps == 0", sort: c}   # a data spec
    expect_rows: 21              # other row counts give MISSING
    show: [c, ch_pde, dense_pde] # columns printed ([] prints no data table)
    formats: {c: .1f, ch_pde: .3e, dense_pde: .3e}   # also used for the rule's values
    rule:
      name: all_of
      rules:
        - {name: all_lt, column: ch_pde, threshold: 1.0e-10}
        - {name: all_lt, column: dense_pde, threshold: 1.0e-10}

  - id: P1b
    statement: "$\\arg\\min_c I(c,\\varepsilon)$, threshold: within $\\pm 0.25$ of 1 for every $\\varepsilon>0$"
    data: {csv: t1_loss_vs_speed.csv, query: "eps > 0"}
    expect_rows: 84
    show: []
    formats: {c: .1f, I: .3e, eps: g}
    rule: {name: argmin_within, value: I, key: c, per: eps, interval: [0.75, 1.25]}

  - id: P1c
    statement: "$K_I(\\varepsilon)=I(0,\\varepsilon)/\\min_c I(c,\\varepsilon)$, threshold: increases monotonically as $\\varepsilon$ goes 0.3 → 0.01"
    data:
      csv: t1_loss_vs_speed.csv
      query: "eps > 0"
      groupby: eps
      agg: {I_0: [first, I, "c == 0"], I_min: [min, I]}   # per group; third element: query inside the group
      post: {K_I: "I_0 / I_min"}   # expressions after aggregation (derive: before)
    expect_rows: 4
    show: [eps, K_I]
    formats: {eps: g, K_I: .3e}
    rule: {name: monotone, column: K_I, key: eps, order: descending, direction: increasing}

  - id: P1d
    statement: "$K_{col}/K_I$, threshold: $|K_{col}/K_I-1|<0.5$ at $\\varepsilon=0.3$ and $>0.5$ at $\\varepsilon=0.01$"
    data:
      csv: t1_loss_vs_speed.csv
      query: "eps > 0"
      groupby: eps
      agg: {I_0: [first, I, "c == 0"], I_min: [min, I],
            col_0: [first, ch_pde, "c == 0"], col_min: [min, ch_pde]}
      post: {K_I: "I_0 / I_min", K_col: "col_0 / col_min", ratio: "K_col / K_I", dev: "abs(ratio - 1)"}
    expect_rows: 4
    show: [eps, K_col, K_I, ratio, dev]
    formats: {eps: g, K_col: .3e, K_I: .3e, ratio: .4f, dev: .4f}
    rule:
      name: all_of
      rules:
        - {name: all_lt, column: dev, threshold: 0.5, where: "eps == 0.3"}
        - {name: all_gt, column: dev, threshold: 0.5, where: "eps == 0.01"}

  - id: P2a
    statement: "`E01-T2-hard`, threshold: all 3 seeds `rel_l2_u` $> 0.3$"
    data: {csv: runs.csv, query: 'group == "T2-hard"'}
    expect_rows: 3
    show: [seed, rel_l2_u, end_peak_pos_T]
    formats: {rel_l2_u: .4f, end_peak_pos_T: .4f}
    rule: {name: all_gt, column: rel_l2_u, threshold: 0.3}

  - id: P2b
    statement: "`E01-T2-soft`, threshold: all 3 seeds `rel_l2_u` $< 0.05$ and $|$`peak_pos_T`$-5|<0.1$ (end of training)"
    data: {csv: runs.csv, query: 'group == "T2-soft"', derive: {dpos: "abs(end_peak_pos_T - 5)"}}
    expect_rows: 3
    show: [seed, rel_l2_u, end_peak_pos_T, dpos]
    formats: {rel_l2_u: .4f, end_peak_pos_T: .4f, dpos: .4f}
    rule:
      name: all_of
      per_row: true
      rules:
        - {name: all_lt, column: rel_l2_u, threshold: 0.05}
        - {name: all_lt, column: dpos, threshold: 0.1}

  - id: P3a
    statement: "mean total soft-IC PINN loss, threshold: T2-soft mean $\\geq$ baseline mean"
    data: {csv: t3a_loss_comparison.csv}
    expect_rows: 8
    show: [group, run_name, total, ch_pde, ch_ic, ch_bc, rel_l2_u, h1_rel_max, peak_pos_T]
    formats: {total: .3e, ch_pde: .3e, ch_ic: .3e, ch_bc: .3e, rel_l2_u: .4f, h1_rel_max: .4f,
              peak_pos_T: .4f}
    rule: {name: mean_ratio_ge, column: total, a: 'group == "T2-soft"', b: 'group == "baseline"', k: 1}
    report:                      # extra values printed without threshold
      - label: "`ch_pde` of the exact kink $u^*$ (T1, $c=1$, $\\varepsilon=0$)"
        data: {csv: t1_loss_vs_speed.csv, query: "eps == 0 and c == 1"}
        column: ch_pde
        format: .3e

  - id: P3b
    statement: "`E01-T3-soft` start (warm-start network, before step 0) versus end, threshold: all 3 seeds $|$end `peak_pos_T`$-5|>0.5$ or end `rel_l2_u` $>2\\times$ start"
    data:
      csv: runs.csv
      query: 'group == "T3-soft"'
      derive: {dpos: "abs(end_peak_pos_T - 5)", ratio: "end_rel_l2_u / start_rel_l2_u"}
    expect_rows: 3
    show: [seed, start_peak_pos_T, end_peak_pos_T, start_rel_l2_u, end_rel_l2_u, dpos, ratio]
    formats: {start_peak_pos_T: .4f, end_peak_pos_T: .4f, start_rel_l2_u: .4f, end_rel_l2_u: .4f,
              dpos: .4f, ratio: .4f}
    rule:
      name: any_of
      per_row: true
      rules:
        - {name: all_gt, column: dpos, threshold: 0.5}
        - {name: all_gt, column: ratio, threshold: 2}

plots:                           # drawn by the check step, embedded in RESULTS.md
  - out: t1_loss_vs_speed.png
    data: {csv: t1_loss_vs_speed.csv}
    x: c
    y: [ch_pde, dense_pde]
    panels: eps
    logy: true
  - out: t3_curves.png
    data: {csv: curves.csv, query: 'run_name.str.startswith("E01-T3")'}
    x: step
    y: [peak_pos_T, rel_l2_u]
    y_panels: true
    group: run_name
    logy: [rel_l2_u]
    hline: {peak_pos_T: 5}
```

---

## Changelog

**2026-11-16: Release 0.3.0: multi-peak study E09-E15, D1**
- Representations: case key `field_rep: u | ut | ux`; the network predicts $u$, $u_t$ (rebuilt in $t$ from $u_0$) or $u_x$ (rebuilt in $x$), with uniform nonlocal times (`nl_times: uniform`).
- Initial condition and loss: IC points at the crests (`ic_points`), the energy-rate penalty `ch_erate` (exact chunked gradient) and the kink-unit model `mlp_kink`.
- Local-GPU engineering: mixed precision per stage, memory cap, activation checkpointing, mid-run resume from `resume.pt` (R03); exact two-pass chunked gradient of `ch_nonlocal` (R04); L-BFGS options and `peakon_fast` (R05); float64 stall fallback and `peakon_fast2` (R06); unique run folders.
- New measures: per-crest heights, positions and lags, error and nonlocal residual vs time, energy budget (`energy_budget`), tip width, crest sharpness, kink $eta$, training-curve statistics.
- Experiments E09–E15, E12b and D1, and R03 and R05 validations, in `experiments/`, each with `PLAN.md`, `spec.yaml` and committed `results/`.
- README names the three release zips (v0.1, v0.2, v0.3) and how to restore them; the v0.3 zip holds all of `runs/failure_study/`.

**2026-11-11: E15: peakon3 crest-IC case, spec and plan**
- Case `configs/case/peakon3_field_nl_dense_iccrest.yaml`: `peakon2_field_nl_dense_iccrest` with `id: peakon3`, three peakons $q_0=(0,3,6)$, $p_0=(2,1,0.5)$, $T=8$. No code change: every measure already handles any number of crests.
- `tests/test_three_peakons.py`; `peakon3_field_nl_dense_iccrest` added to `test_new_peakon_cases` (exact-field `ch_nonlocal` $<10^{-5}$) and `test_crest_layout`.
- `experiments/E15_erate_generalise/`: `PLAN.md` (brief E15 sections 0, 2 and 3, implementation notes) and `spec.yaml` (`E15-erate01-p3`, `E15-u-p3` × 2 seeds, `E15-erate01-p1h` × 3 seeds; measure steps `p3` and `p1h` with per-crest heights, positions and lags, the E14 set, `E12b-u-p1h` as the one-peak control; predictions P22a–P22d).

**2026-11-11: E14: E_0 from q0, p0**
- `ch_erate`: $E_0$ is computed from the batch keys `q0`, `p0` (`erate_E0`); `peakon_field` no longer adds a batch key `erate_E0`, so its nonlocal batch keys are unchanged (`tests/test_nonlocal.py`).

**2026-11-11: E14: spec and plan**
- `experiments/E14_energy_leak/`: `PLAN.md` (brief E14 sections 0, 3 and 4, implementation notes) and `spec.yaml` (`E14-erate01`, `E14-erate1`, `E14-kink` × 3 seeds, the E12 two-peak measurements with `ch_erate`, `tip_width`, `energy_budget` and `kink_beta` on these and `E12-u-p2`, predictions P21a–P21f).

**2026-11-11: E14: energy-rate loss term, kink-unit model, tests**
- Loss term `ch_erate` and its exact row-chunked gradient `ch_erate_chunked` (registry `TWO_PASS`); helpers `peakon_energy`, `erate_rows`, `energy_rate_rows`, `energy_rate_of_field`; `FIELD_TERMS` entry. Case `peakon_field`: batch key `erate_nt` when the case sets it.
- Loss configs `ch_nonlocal_erate01`, `ch_nonlocal_erate1`.
- Model `mlp_kink` (`KinkMLP` in `bpinn/models/mlp.py`), config `field_mlp_kink`; `run.py` adds a model's `final_meta()` to `meta.json` (`kink_beta_final`).
- Measure `kink_beta`.
- `tests/test_energy_rate.py`, `tests/test_kink_model.py`.

**2026-11-11: E13: spec and plan**
- Measure `curve_stats` (first / last / min / max / mean of a `metrics.csv` column, optionally one stage); `training_curves` gets an optional `stage`.
- `measure` steps get `case_overrides` (merged into a named `case`, as in `scan` and `compare`); `RunContext` and `measure()` take them.
- Loss config `ch_nonlocal_data` (`ch_nonlocal` + `field_data`, weight 1).
- `experiments/E13_loss_or_path/`: `PLAN.md` (brief E13 sections 0, 2, 3 and 4, implementation notes) and `spec.yaml` (`E13-anchor`, `E13-W1`, `E13-W2` × 3 seeds, the E12 two-peak measurements with the `energy_budget` scalars and the L-BFGS path, predictions P20a–P20d).
- Tests: `curve_stats` and the stage filter, a named case with `case_overrides` (`test_measure.py`).

**2026-11-10: D1, E12b: spec and plan**
- `experiments/E12b_ux_reruns/`: `PLAN.md` (brief D1 sections 0, 4 and 5, implementation notes) and `spec.yaml` (the six E12 one-peak runs with `optim=peakon_fast2`, the check run `E12b-check-u-p2 s0`, the E12 one-peak measurements with `E11-crest-p1h` for reference, predictions P19f, P19g).
- `experiments/D1_energy_budget/`: `PLAN.md` and `spec.yaml` (`energy_budget`, `tip_width`, `crest_sharpness`, `conservation` at 161 times on the reference fields and the E10 / E11 / E12 / E12b networks, predictions P19a–P19e).

**2026-11-10: R06+D1: stall fallback, energy-budget and tip-width measures, configs, tests**
- Trainer stage key `stall_fallback: null | float64` (section 6): with `eval_dtype: float32`, the first stall switches the L-BFGS closure to float64 and the stage continues with the same state and budget; `meta.json` gains `switched_to_float64_at`. Default unchanged. `configs/optim/peakon_fast2.yaml` (`peakon_fast.yaml` + `stall_fallback: float64`; `peakon_fast.yaml` unchanged).
- Measures `energy_budget`, `tip_width`; helpers `trapezoid_weights`, `strip_mask`, `strip_share` in `bpinn/analysis/measure.py`.
- Rules `all_ge`, `all_le`, `corr_ge` (Spearman or Pearson).
- Unique run folders: `bpinn/tracking/run_dir.claim_run_dir`, used by `bpinn/run.py`: a folder that already holds another run (two runs started in the same second) gives `<folder>_2`, `_3`, ...; claimed by an exclusive `.run_claim` file; a folder with `resume.pt` is reused.
- `tests/test_energy_budget.py`, `tests/test_run_dir.py`; additions to `tests/test_lbfgs_options.py` and `tests/test_check.py`.

**2026-11-10: E12: T0, D2/D3 choices, final spec**
- `ux_nq: 1200` in `peakon2_field_nl_dense_iccrest_ux` and `peakon1p2_field_nl_dense_iccrest_ux` (rule D2 of E12); `experiments/E12_ux_representation/` `PLAN.md` choices and final `spec.yaml` (optim=peakon_fast with the E12-u control arm, --jobs 1); `results/t0.csv`.

**2026-11-10: E12: spec and plan (pending R05 and T0 choices)**
- `experiments/E12_ux_representation/`: `PLAN.md` (brief sections 0, 4 and 5, implementation notes; the D2 / D3 / jobs choices are appended by the queued chain after T0) and `spec.yaml` (T0 `ux_reconstruction` step, 12 runs with `optim=peakon_fast` including the control arm marked `# D3 control arm`, E11 measurements plus `right_end` and `crest_sharpness`, crest sharpness of the exact field, `E10-u-*` and `E11-crest-*`, predictions P18a–P18e; the line marked `# D2` carries the chosen x step).

**2026-11-10: E12: u_x representation (integration in x), two-pass gradient support, measure, configs, tests**
- Case key `field_rep: ux` of `peakon_field` with `ux_nq` (section 6, "The $u_x$ representation"): the network predicts $w\approx u_x$ and `field_u` rebuilds $u$ by the cumulative trapezoid rule in $x$ from $x_{\min}$ (`_ux_field`, `ux_nodes`), grouped by unique $t$; `ux_nq` must be a multiple of `nl_nx - 1`; `hard_ic` must be false. Defaults unchanged.
- `ch_nonlocal_two_pass` handles `ux` ($g_W=A_x^\top g_U+g_{U_x}$, $g_{W_t}=A_x^\top g_{U_t}$); `nonlocal_fields` and `field_u_grid` chunk the `ux` representation by times; `grid_rep`, `nodes_per_time` helpers; the evaluator, trajectories and conservation integrals use `field_u_grid` for `ut` and `ux`; `loss_terms_of_field` chunks `ch_pde` for `ux` (`PDE_NODES`).
- Measures `ux_reconstruction`, `right_end`, `crest_sharpness`.
- Cases `peakon2_field_nl_dense_iccrest_ux`, `peakon1p2_field_nl_dense_iccrest_ux` (the E11 crest cases plus `field_rep: ux`, `ux_nq` from rule D2 of E12). `tests/test_ux_representation.py`; `tests/test_nl_chunk.py` covers `ux`.

**2026-11-10: R05: peakon_fast optimiser config**
- `configs/optim/peakon_fast.yaml`: `peakon.yaml` with the L-BFGS keys of R05 variant L4 (`experiments/R05_lbfgs/results/RESULTS.md`); comment notes `nl_chunk` 120000.

**2026-11-09: R05: spec and plan**
- `experiments/R05_lbfgs/`: `PLAN.md`, `spec.yaml` (Adam-only runs, 12 L-BFGS variants with `init_from`, measurements, curves against `time_s`) and `bench.py` (step 3 throughput runs through `python -m bpinn.run`; section 4 decision appended to `RESULTS.md`, optional `configs/optim/peakon_fast.yaml`).

**2026-11-09: R05: L-BFGS options (stagnation stop, line search, float32 evaluation), stage-only training, configs, tests**
- L-BFGS stage keys `line_search_fn`, `history_size` (builder) and trainer stage keys `stall_window`, `stall_rtol`, `eval_dtype` (section 6, "L-BFGS options and stage-only training"); defaults unchanged.
- `train(..., stats=)`; `meta.json` gains `lbfgs_function_evals`, `lbfgs_wall_s`, and `stopped_early_at` / `eval_dtype` when used. `resume.pt` also holds these counters and the stage's loss list.
- `configs/optim/peakon_adam.yaml`, `configs/optim/peakon_lbfgs.yaml`. `tests/test_lbfgs_options.py`.

**2026-11-09: E11: spec and plan**
- `experiments/E11_ic_crests/`: `PLAN.md` (brief sections 0, 4 and 5) and `spec.yaml` (T11a compares with `case_overrides: [nl_chunk=120000]`, 12 runs with the E10 settings, measurements with `ic_at_crests`, predictions P17a–P17f; P17a's ratio $\geq10$ is checked as $>10$).

**2026-11-09: E11: crest-placed initial-condition points, configs and tests**
- Case key `ic_points: uniform | crests` of `peakon_field` with `ic_crest_n`, `ic_crest_halfwidth` (`_ic_points`; default `uniform`, batches unchanged).
- Measure `ic_at_crests`.
- Cases `peakon2_field_nl_dense_iccrest`, `peakon1p2_field_nl_dense_iccrest`, `peakon2_field_nl_dense_icdense`, `peakon1p2_field_nl_dense_icdense`. `tests/test_ic_crests.py`.

**2026-11-08: E10: local-run settings (R04)**
- `experiments/E10_ut_representation/spec.yaml`: `common` gains `precision=mixed`, `++case.nl_chunk=120000`, `device_mem_fraction=0.85`, `ckpt_every=250`; P16f compares `E10-u-p2` with `R03-V1-mixed-p2`, which joins the two-peak measurement `p2`. `PLAN.md`: section "Local-run settings (R04)" (memory check, `nl_chunk` choice, projected time).

**2026-11-08: R04: exact two-pass chunked gradient for ch_nonlocal, chunked evaluation**
- Case key `nl_chunk` of `peakon_field` (default 0, batches and training unchanged): chunked evaluation of the nonlocal residual (`nonlocal_fields`, `nonlocal_residual_of`) and the exact two-pass gradient `ch_nonlocal_two_pass` for both representations (section 6, "Chunked nonlocal term").
- Registry `TWO_PASS` (`bpinn/losses/registry.py`); `trainer.loss_and_backward` used by the training closure.
- `ut_node_index`: tolerance $10^{-3}\Delta$ for times below float64 precision (float64 unchanged).
- `tests/test_nl_chunk.py`.

**2026-11-07: R03: V1 spec and plan**
- `experiments/R03_local_runs/`: `PLAN.md` and `spec.yaml` of validation V1 (`E07-p2-soft s0..2` and `E07-p1-soft s0` again with `precision=mixed`, thresholds V1a–V1c from brief R03).

**2026-11-07: R03: memory cap, activation checkpointing, mid-run resume, mixed precision**
- Config keys `device_mem_fraction`, `ckpt_every`, `precision` (`configs/config.yaml`) and the MLP key `checkpoint_segments`; defaults keep the previous behaviour (section 6, "Long local runs").
- `run.py`: `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` unless set, TF32 off, memory cap, `gpu_name` and the GPU memory peaks in `meta.json`, resume from `resume.pt` (config hash check, `resumed_at_steps`), `oom_retry` from `BPINN_OOM_RETRY`.
- `trainer.py`: precision per stage (`stage_dtype`, `cast_batch`), `resume.pt` every `ckpt_every` steps (`save_resume`, `load_resume`), `train(..., resume=)`. `run_dir.config_hash`.
- `ch_field.py`: `trapezoid_cumsum` and the $P_x$ product of `ch_nonlocal_residual` accumulate in float64 (no change for float64 inputs).
- `sweep.py`: resume of an unfinished run with a matching `resume.pt`; one out-of-memory retry with `++model.checkpoint_segments=2`.
- `tests/test_local_runs.py`.

**2026-11-03: E10: u_t representation, uniform nonlocal times, reconstruction measure, configs and tests**
- Case key `field_rep: u | ut` of `peakon_field` (default `u`, batches unchanged) with `ut_nq`: the network predicts $v\approx u_t$ and `field_u` rebuilds $u$ by the cumulative trapezoid rule from $u_0$ (`_ut_field`, `ut_node_index`, `trapezoid_cumsum`), grouped by unique $x$. `field_u_grid` evaluates a network on an $x$ grid at many times in $x$-chunks; the evaluator, `peak_trajectory`, `peaks_trajectory` and `conserved_quantities` use it for the $u_t$ representation, so its node values are computed once per chunk.
- Case key `nl_times: random | uniform` (default `random`, batches unchanged): `uniform` gives `nl_nt` equally spaced times with $0$ and $T$. With `field_rep: ut` and uniform times, `nl_nt - 1 == ut_nq` is required.
- `loss_terms_of_field` evaluates `ch_pde` in chunks of `PDE_CHUNK` points for the $u_t$ representation. `reference_network` sets `field_rep: u`.
- Measure `ut_reconstruction`; `position_error_at` gains `signed`.
- Loss config `ch_nonlocal_ic10`. `tests/test_ut_representation.py`.

**2026-11-03: E10: spec and plan**
- Cases `peakon2_field_nl_dense`, `peakon1p2_field_nl_dense` (`nl_times: uniform`, `nl_nt: 401`) and `peakon2_field_nl_ut`, `peakon1p2_field_nl_ut` (the same plus `field_rep: ut`, `ut_nq: 400`), same `id` as the parent ($N=400$ from rule D1 of E10).
- `experiments/E10_ut_representation/`: `PLAN.md` (with the T0 table, the D1 choice and the smoke test) and `spec.yaml`.

**2026-11-02: E09: time-resolved measures, reference group in compare, new peakon cases, spec and plan**
- Exact reference field (`bpinn/diagnostics/fields.py`): `peakon_reference_field` (RK solution at every input time, exact value and $u_t$), `FieldNetwork` (a field in the place of a network), `reference_network`.
- `compare`: reference group `{label, reference: true}` (`run_name` `reference`, same columns). `measure`: `select` entries `{reference: true, case, [case_overrides]}`; `FieldContext` takes an optional batch and device.
- Measures `error_vs_time` (per-time rel $L^2$ on the evaluator's $x$ grid, `peakon_field.eval_x_grid`), `nonlocal_residual_vs_time` (`R2_t`, `R2_dense`, `R2_train`, `R2_ratio`), `drift_rate` (rate of loss of $E$ or $M$ over windows; `conservation` now keeps its series on the context).
- Cases `peakon2sep_field_nl`, `peakon1p2_field_nl`, `peakon1T8_field_nl`.
- `tests/test_reference_and_time_measures.py`. E07 and E08 regenerate with unchanged verdicts.
- `experiments/E09_nonlocal_two_peaks/`: `PLAN.md` and `spec.yaml`.

**2026-10-30: Release 0.2.0: failure study E01-E08, generic engine, nonlocal loss**
- Generic experiment engine: `python -m bpinn.sweep` runs an experiment's `spec.yaml` (steps run, scan, compare, measure, check; registries for measures and rules), so experiments are data, not code.
- Failure-study experiments E01–E08 in `experiments/`, each with `PLAN.md`, `spec.yaml` and committed `results/`.
- Field evaluator runs the network in chunks, bounding GPU memory with unchanged outputs.
- Case key `col_seed` seeds the collocation points (default unchanged), so experiments can retrain on new point sets.
- Nonlocal loss `ch_nonlocal`: the first-order CH form with $P_x$ by product integration, only first derivatives.
- README names both release zips and how to restore them into `runs/`.

**2026-10-29: E07: nonlocal CH loss (ch_nonlocal), configs, tests, spec and plan**
- Loss term `ch_nonlocal` (`bpinn/losses/ch_field.py`): mean squared residual of the first-order nonlocal form $u_t+uu_x+P_x$, $P_x$ by product integration (`nonlocal_weights`), only first derivatives. Field-level `ch_nonlocal_of_field` / `ch_nonlocal_residual`, registered wrapper, entry in `FIELD_TERMS`.
- `peakon_field` case keys `nl_nt` (default 0: batch unchanged) and `nl_nx`; with `nl_nt > 0` the batch gets `nl_t`, `nl_x`, `nl_w`.
- Configs: `configs/loss/ch_nonlocal.yaml`, `ch_nonlocal_hard.yaml`; `configs/case/peakon{1,2}_field_nl[_hard].yaml`.
- `tests/test_nonlocal.py`. E01–E05 regenerate with unchanged verdicts.
- `experiments/E07_nonlocal/`: `PLAN.md` and `spec.yaml`. Developed on branch `nonlocal-loss` while E06 ran.

**2026-10-29: E06: collocation seed, case overrides for compare/scan, spec and plan**
- Case key `col_seed` of `peakon_field` (`bpinn/data/peakon_field.py`): seed of the collocation-point generator, default 12345 (batches unchanged). Added to the eight `configs/case/peakon*_field*.yaml` so `case.col_seed=<n>` works as an override.
- `scan` and `compare` steps get `case_overrides`: Hydra-style `key=value` strings merged into the loaded case config (`loss_compare.case_config`), e.g. `[col_seed=101]`.
- Tests: default `col_seed` gives the old batch, another `col_seed` changes only `x_f`, `t_f` (`test_diagnostics.py`); `case_overrides` of a scan (`test_field_scan.py`) and of a comparison (`test_loss_compare.py`) through the sweep's `execute`.
- `experiments/E06_points/`: `PLAN.md` and `spec.yaml`.

**2026-10-28: Evaluator: chunked evaluation to bound GPU memory**
- `peakon_field_eval` (`bpinn/data/peakon_field.py`) runs the network on its $L^2$ and $H^1$ grids in chunks of at most `EVAL_CHUNK = 50000` points, with autograd per chunk. Same points, same formulas, same outputs. Before, the $H^1$ grid ($201\times4000$ points for peakon2) went through in one pass, and a width-256 run peaked at 5953 of 6144 MiB.
- `tests/test_evaluator.py`: on CPU in float64, random `field_mlp` of width 64 and 256, the chunked metrics and arrays equal the one-batch version (kept only in the test) to a relative $10^{-12}$.
- E01–E03 regenerated outside the repo with `--out`: verdicts unchanged, CSV values equal (largest relative difference 0).
- Width-256 peakon2 sandbox smoke run (Adam 20, L-BFGS 2): one run peaks at 1963 MiB (was 5953); three at once finish in 133 s with a peak of 5731 of 6144 MiB. E04 goes back to `--jobs 3` (spec header updated).

**2026-10-28: E04: long-training optim config, n_missing window, spec and plan**
- `configs/optim/peakon_long.yaml`: `peakon.yaml` with three times the iterations (Adam 15000, L-BFGS 600).
- `n_missing` gets optional `t0`, `t1` (count only times in $[t_0,t_1]$) and `times_column`; the defaults give the old counts.
- New measurement `reference_trajectory` (exact peak positions and tip heights into the long table). Plots get `ref` (a reference curve per panel). Data specs get `merge` (columns of another file by key), and `groupby` on no rows now gives an empty table with the right columns, so the prediction is MISSING instead of an error. Specs get `tables` (report tables without a threshold, a "Tables" section of `RESULTS.md`). E01–E03 regenerate unchanged.
- `experiments/E04_long_wide/`: `PLAN.md` and `spec.yaml`. Tests for each addition in `test_measure.py` and `test_check.py`.
- E01, E02 and E03 `results/` regenerated in place by the engine (`<name>: results` commits).
- E04 runs with `--jobs 1`: the final evaluation of a width-256 peakon2 run ($H^1$ error on $201\times4000$ points in one batch) peaks at 5953 of 6144 MiB, and two or three such runs at once stalled.

**2026-10-27: Generic experiment engine: sweep, measure, check; E01-E03 as specs**
- `bpinn/sweep.py`: an experiment runner driven by `experiments/<name>/spec.yaml`, with `run`, `scan`, `compare`, `measure` and `check` steps, `--jobs`, resuming, failure handling, `STATUS.md` and the results commit (section 13). It replaces the `run_all.sh` scripts.
- `bpinn/analysis/measure.py` (`MEASURES` registry), `bpinn/analysis/check.py` (data specs, `RULES` registry, plots, `RESULTS.md`), `bpinn/diagnostics/field_scan.py` (with a `FIELDS` registry in `fields.py`). `t3a_loss_comparison.py` is renamed `loss_compare.py`; its groups are now required. `analysis/runs.py` gains `finished_runs`, `latest_finished` and `load_network`.
- `peaks_trajectory` gets `min_height` (default 0: no filter, the old behaviour).
- Removed: `analysis/e01.py`, `e02.py`, `e03.py`, `diagnostics/t1_loss_vs_speed.py`, `experiments/*/run_all.sh`. `tests/test_e02.py` and `test_e03.py` are split by topic into `test_trajectory.py`, `test_conservation.py` and `test_loss_compare.py`; new tests are `test_sweep.py`, `test_measure.py`, `test_check.py` and `test_field_scan.py`.
- E01, E02 and E03 are now `spec.yaml` files. Regenerated without retraining, every committed CSV, every verdict and every printed number is reproduced. The new `RESULTS.md` layout drops the earlier tables that had no threshold (E01 T1 pivots, E03 hard-baseline positions and peakon1 conservation); that data is in the CSVs. New measurement CSVs, two per experiment: E01 `runs.csv` and `curves.csv`, E02 `t4_end.csv` and `t4_curves.csv`, E03 `t7_eval.csv` and `t7_curves.csv`.

**2026-10-27: E03: peakon2 configs, multi-peak tracking, conservation integrals, plan**
- Case configs `peakon2_field_data`, `peakon2_field_hard_data` (`n_data: 20000`, `id: peakon2`).
- `peaks_trajectory` (n highest local maxima per time) in `trajectory.py`; `conservation.py` with $M(t)$, $E(t)$; `fields.peakon_sum_field` for exact multi-peakon test fields.
- `experiments/E03_ch_peakon2/` (plan, runner), `bpinn/analysis/e03.py`, `tests/test_e03.py`. No existing function changed; E01 and E02 outputs regenerate byte for byte.

**2026-10-27: E02: tracker heights, peak trajectory, generalised loss comparison, IC weight, plan**
- `peakon_field` tracker also returns `peak_height_0`, `peak_height_T`; existing keys and values unchanged.
- `bpinn/diagnostics/trajectory.py`: `peak_trajectory` (position and height of the peak over time). `peak_position` and it share `as_field` in `loss_eval.py`.
- `t3a_loss_comparison.py` takes case, loss config, groups, $u(x,T)$ points and output path as options; defaults reproduce the E01 CSV byte for byte. The soft-IC guard is replaced by a `hard_ic` match check.
- IC weight set per run by Hydra override (`loss.terms.1.weight`), tested end to end; no new loss configs needed.
- `experiments/E02_ch_peakon_ic/` (plan, runner), `bpinn/analysis/e02.py`, `tests/test_e02.py`.

**2026-10-27: E01: diagnostics package, data term, warm start, eval tracking, tests and plan**
- `bpinn/diagnostics/`: the field-PINN loss on analytic fields (smoothed travelling peakon $u_{c,\varepsilon}$, Gaussian control), dense-grid residual, travelling-wave integral $I(c,\varepsilon)$, peak position; T1 and T3a scripts. `ch_field.py` now builds every term from field-level functions (`ch_residual_of_field`, `ch_pde_of_field`, ...), so networks and analytic fields share the formulas; behaviour unchanged.
- Case key `n_data` and loss term `field_data` (supervised fit to the exact wave), configs `peakon1_field_data`, `peakon1_field_hard_data`, `field_data`, family `failure_study`.
- Config keys `init_from` (warm start from a run's checkpoint, model config must match) and `eval_every` (tracker callback adds `rel_l2_u`, `peak_pos_T` to `metrics.csv`; `TRACKERS` registry). Defaults reproduce the previous behaviour exactly (golden-value tests).
- `git_dirty` ignores `experiments/*/results/` only, so the E01 runner can write results while its runs record clean code.
- `experiments/E01_ch_peakon/` (plan, runner), `bpinn/analysis/e01.py` (mechanical PASS/FAIL), `tests/test_diagnostics.py` (the T0 checks); this "Current layout" section and changelog.
