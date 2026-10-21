# How this code is organised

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

Settings in `configs/config.yaml`: `seed`, `note`, `run_name`, `device`, `dtype`, `log_every`, `tracking`.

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
| `LOSSES` | `bpinn/losses/registry.py` | `toy_ode`, `toy_ic`, `peakon_ode`, `peakon_momentum`, `peakon_hamiltonian`, `ch_pde`, `ch_ic`, `ch_bc` |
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

---

## 12. Conventions

- Every run needs a `note` saying why it exists. The run refuses to start without one.
- Use `dtype=float64` for anything that uses L-BFGS; in float32 it stops early.
- Never delete a run that might be reported; archive it with a reason.
- Commit before running experiments you will report, so `meta.json` points at real code.
- `runs/`, `mlruns/`, `mlflow.db` and `*.pt` are not tracked by git. Share runs as a zip on a GitHub release, and summaries through `reports/`.
