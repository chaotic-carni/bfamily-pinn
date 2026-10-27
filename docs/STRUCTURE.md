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
│   ├── run.py                    the only entry point: config -> run folder (section 3)
│   ├── registry.py               the Registry class used by every registry
│   ├── autodiff.py               derivative(y, x) by autograd
│   ├── archive.py                move a bad run to _archive/ with a reason (and undo)
│   ├── analysis/
│   │   ├── runs.py               load run folders, metas, metrics, arrays
│   │   ├── peakon_report.py      summary tables and figures of a family -> reports/<family>/
│   │   ├── e01.py                E01 summary: measured values and PASS/FAIL -> experiments/E01_ch_peakon/results/
│   │   ├── e02.py                E02 summary: post-hoc peak trajectories, PASS/FAIL -> experiments/E02_ch_peakon_ic/results/
│   │   ├── e03.py                E03 summary: two-peak tracking, conservation, PASS/FAIL -> experiments/E03_ch_peakon2/results/
│   │   └── explorer.ipynb        interactive look at finished runs
│   ├── data/
│   │   ├── registry.py           CASES, EVALUATORS, TRACKERS
│   │   ├── toy.py                toy ODE case
│   │   ├── peakons.py            ODE-PINN peakon case and evaluator
│   │   └── peakon_field.py       field-PINN peakon case (optional n_data points), evaluator, tracker
│   ├── diagnostics/              the field-PINN loss, peak and conservation measurements on given fields or saved networks (E01-E03)
│   │   ├── fields.py             analytic fields: smoothed travelling peakon, Gaussian control, peakon sum from snapshots
│   │   ├── conservation.py       mass and energy integrals M(t), E(t)
│   │   ├── loss_eval.py          loss terms of a field, dense-grid residual, travelling-wave integral, peak position
│   │   ├── trajectory.py         peak position and height over time (highest peak, or the n highest local maxima)
│   │   ├── t1_loss_vs_speed.py   E01 T1: loss against peak speed
│   │   └── t3a_loss_comparison.py  loss of saved networks on a chosen case / loss config (E01 T3a, E02 T4a)
│   ├── losses/
│   │   ├── registry.py           LOSSES
│   │   ├── toy.py                toy ODE terms
│   │   ├── peakon.py             ODE-PINN terms
│   │   └── ch_field.py           field-PINN terms (ch_pde, ch_ic, ch_bc, field_data) and the CH residual
│   ├── models/                   registry, build_model, MLP, ODE-PINN
│   ├── optim/                    OPTIMIZERS registry and builders (adam, lbfgs)
│   ├── physics/                  peakon ODEs, periodic version, projection, exact solutions, H^1 norms
│   ├── reference/                RK reference solver, Holden-Raynaud tables
│   ├── tracking/                 meta.json (git, environment), run-folder writers and checkpoint loading, MLflow
│   └── training/trainer.py       compute_loss and the staged training loop
├── configs/
│   ├── config.yaml               defaults and top-level settings (seed, dtype, init_from, eval_every, ...)
│   ├── family/                   holden_raynaud, sandbox, failure_study
│   ├── case/                     peakon1..12 (ODE-PINN), *_field / *_field_hard (field PINN), *_field[_hard]_data (E01 T2, E03 T6), toy_sin
│   ├── model/                    mlp, field_mlp, ode_pinn
│   ├── loss/                     toy, peakon_ode, peakon_ode_H, ch_field, ch_field_hard, field_data
│   └── optim/                    adam, lbfgs, adam_lbfgs, peakon
├── experiments/
│   ├── E01_ch_peakon/            failure study of the field PINN on the CH peakon
│   │   ├── PLAN.md               the brief's context, tests and pre-stated predictions
│   │   ├── run_all.sh            detached, resumable runner of all E01 steps
│   │   ├── logs/                 runner and per-step logs (not tracked)
│   │   └── results/              CSVs, figures, STATUS.md, RESULTS.md (tracked)
│   ├── E02_ch_peakon_ic/         hard-IC collapse and the IC-weight trade-off (same layout as E01)
│   └── E03_ch_peakon2/           the same questions on two interacting peaks (same layout as E01)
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

Settings in `configs/config.yaml`: `seed`, `note`, `run_name`, `device`, `dtype`, `log_every`, `init_from`, `eval_every`, `tracking`.

Each choice is a small YAML file. A run picks one file from each folder:

```bash
python -m bpinn.run family=holden_raynaud case=peakon2 model=ode_pinn \
    loss=peakon_ode optim=peakon dtype=float64 note="ODE-PINN baseline"
```

Any single value can also be changed on the command line without touching a file, for example `model.width=128` or `seed=3`. Adding `-m` runs every combination of comma-separated values (`seed=0,1,2,3,4`).

The configuration system is [Hydra](https://hydra.cc). It merges the chosen files and the command-line overrides into one final config, and saves that config with the run.

---

## 3. What happens when you launch a run

`bpinn/run.py` is the only entry point. In order, it:

```
1. Hydra builds the final config and creates the run folder
       runs/<family>/<date>_<time>_<model>_<case>_s<seed>/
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
| `MODELS` | `bpinn/models/registry.py` | `mlp`, `ode_pinn` |
| `CASES` | `bpinn/data/registry.py` | `toy_sin`, `peakon`, `peakon_field` |
| `EVALUATORS` | `bpinn/data/registry.py` | `toy_sin`, `peakon`, `peakon_field` |
| `TRACKERS` | `bpinn/data/registry.py` | `peakon_field` |
| `LOSSES` | `bpinn/losses/registry.py` | `toy_ode`, `toy_ic`, `peakon_ode`, `peakon_momentum`, `peakon_hamiltonian`, `ch_pde`, `ch_ic`, `ch_bc`, `field_data` |
| `OPTIMIZERS` | `bpinn/optim/registry.py` | `adam`, `lbfgs` |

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

**Changing one loss weight per run.** Weights are overridden on the command line by list index, e.g. `loss=ch_field loss.terms.1.weight=10` sets the `ch_ic` weight to 10 (in `ch_field.yaml` the terms are `ch_pde`, `ch_ic`, `ch_bc`). The saved `config.yaml` records the value used.

**Supervised data points (`n_data`).** Case key of `peakon_field`, default `0` (batch unchanged). If $> 0$, the batch gets `x_d`, `t_d`, `u_d`: `n_data` points uniform in the space-time box (own generator, seed 54321) with $u$ from the RK reference wave. The loss term `field_data` is the mean squared error against them.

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

**Diagnostics (`bpinn/diagnostics/`).** Evaluate the field-PINN loss on any field $u(x,t)$ given as a callable, without training: analytic test fields (`fields.py`), the loss terms of a field, the residual on a dense grid, the travelling-wave integral $I(c,\varepsilon)=\int r(d)^2\,dd$ and the peak position (`loss_eval.py`). The loss terms are the same functions the registered losses call (`ch_field.py`: `ch_pde_of_field` etc.), so each formula exists once. `trajectory.py` gives $\hat q(t)=\arg\max_x u$ and $\hat h(t)=\max_x u$ at a list of times, on the same grid as `peak_position`; `peaks_trajectory` does the same for several peaks: the `n_peaks` highest strict local maxima on the grid, ordered left to right, NaN where fewer are found. `conservation.py` gives the Camassa–Holm invariants $M(t)=\int u\,dx$ and $E(t)=\int(u^2+u_x^2)\,dx$ by the trapezoid rule, $u_x$ by autograd (exact values $2\sum_i p_i$ and `h1_norm_sq`). `fields.peakon_sum_field` turns reference snapshots $q(t), p(t)$ into a field for testing these. `t1_loss_vs_speed.py` is the E01 T1 script. `t3a_loss_comparison.py` evaluates saved networks under a chosen case and loss config (`--case`, `--loss`, repeatable `--group LABEL FAMILY RUN_NAME...`, `--u-at-T`, `--out`); with no options it reproduces E01 T3a. It raises if a network's `hard_ic` differs from the case's.

**Rule:** anything that gradients flow through is written in PyTorch; numpy, scipy and pandas are used only outside training (reference solutions, analysis).

---

## 10. Tests

`pytest -q` from the repo root. The tests cover:

- registries: every component is registered, unknown names fail clearly;
- building blocks: derivatives, model shapes, loss rules (no empty list, no negative weights);
- physics: hand-computed values, energy conservation, the paper's numbers;
- the full pipeline: a short run from the command line writes every file; a forced failure is recorded as failed; archive and undo work.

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
Each brief gets `experiments/<id>_<topic>/` with `PLAN.md` (the predictions, committed before any run), `run_all.sh` (a detached, resumable runner), `logs/` (not tracked) and `results/` (tracked, written by a summary module in `bpinn/analysis/`). Files under `experiments/*/results/` do not count towards `git_dirty`, so a runner can write results while its runs still record clean code; any other change, including to `run_all.sh`, does.

---

## 12. Conventions

- Every run needs a `note` saying why it exists. The run refuses to start without one.
- Use `dtype=float64` for anything that uses L-BFGS; in float32 it stops early.
- Never delete a run that might be reported; archive it with a reason.
- Commit before running experiments you will report, so `meta.json` points at real code.
- `runs/`, `mlruns/`, `mlflow.db` and `*.pt` are not tracked by git. Share runs as a zip on a GitHub release, and summaries through `reports/`.

---

## Changelog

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
