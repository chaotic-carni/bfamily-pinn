# bfamily-pinn

Physics-informed neural networks for the b-family of shallow-water equations

$$m_t + u\,m_x + b\,u_x\,m = 0,\qquad m = u - u_{xx},$$

where $b = 2$ is Camassa-Holm and $b = 3$ is Degasperis-Procesi.

For how the code is organised (configs, registries, run folders, and how to add a new loss, equation or model), see [docs/STRUCTURE.md](docs/STRUCTURE.md).

What is in the repo so far:

- **Reference solver.** The $2N$ multipeakon ODEs of Holden and Raynaud (2006) solved with `scipy` (DOP853, tolerance $10^{-10}$). Reproduces Tables 1 and 2 of the paper. This is the ground truth for every run.
- **ODE-PINN.** A network $t \mapsto (q(t), p(t))$ trained on the residual of the $2N$ ODEs, with the initial values built in.
- **Plain (field) PINN.** A network $(x, t) \mapsto u$ trained on the Camassa-Holm PDE residual, with the initial condition either in the loss or built in.
- **Experiment framework.** Every run is configured from YAML (Hydra), saves itself to its own folder, and is mirrored to a local MLflow database.

## Setup

Python 3.12 or newer.

```bash
git clone <repo-url>
cd bfamily-pinn
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

Install PyTorch for your machine first, then everything else.

**Linux or WSL with an NVIDIA GPU**

```bash
pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cu132
```

**macOS (Apple Silicon or Intel) or any machine without an NVIDIA GPU**

```bash
pip install torch==2.14.0
```

**Then, on every machine**

```bash
pip install -r requirements.txt
pip install -e .
pytest -q          # all tests should pass
```

`requirements-lock-linux-cuda.txt` is the exact environment the results were produced in (Linux + CUDA only). Do not use it on macOS.

### Note for macOS

All peakon runs use `dtype=float64` (L-BFGS stalls in float32). Apple's GPU backend (MPS) does not support float64, so on a Mac runs go to the CPU. `device=auto` already does this. CPU runs are slower: the ODE-PINN takes about 1 to 3 minutes per run, the plain field PINN much longer.

## Running

Every run needs a `note` (one line on why the run exists). Run from the repo root.

**Reference tables (Holden and Raynaud, Tables 1 and 2)**

```bash
python -m bpinn.reference.tables
```

**ODE-PINN, 2 peakons**

```bash
python -m bpinn.run family=holden_raynaud case=peakon2 model=ode_pinn \
    loss=peakon_ode optim=peakon dtype=float64 note="ODE-PINN baseline"
```

**Plain field PINN, same case** (`case=peakon2_field_hard loss=ch_field_hard` for the initial condition built in)

```bash
python -m bpinn.run family=holden_raynaud case=peakon2_field model=field_mlp \
    loss=ch_field optim=peakon dtype=float64 note="plain PINN, IC in loss"
```

**Several seeds in one command**

```bash
python -m bpinn.run -m family=holden_raynaud case=peakon2 model=ode_pinn \
    loss=peakon_ode optim=peakon dtype=float64 seed=0,1,2,3,4 note="seed sweep"
```

Available cases: `peakon1, peakon2, peakon3, peakon5, peakon8, peakon12` (ODE-PINN) and `peakon1_field, peakon2_field` plus their `_hard` versions (field PINN).

## Where results go

```
runs/<family>/<date>_<time>_<model>_<case>_s<seed>/
    config.yaml    full resolved config
    meta.json      git commit, versions, device, timings, status, final errors
    metrics.csv    loss terms during training
    arrays.npz     solution, reference and errors on the evaluation grid
    checkpoint.pt  model weights
```

`runs/`, `mlruns/` and `mlflow.db` are not tracked by git. The run folders are attached to GitHub releases as zips:

- `holden_raynaud_runs.zip` (release `v0.1-holden-raynaud`): the Holden-Raynaud baselines, `runs/holden_raynaud/`.
- `failure_study_runs_v0.2.zip` (release `v0.2-failure-study`): the failure-study runs E01–E08, `runs/failure_study/` as of that release.
- `failure_study_runs_v0.3.zip` (release `v0.3-multipeak`): all of `runs/failure_study/`, E01–E15, D1 and R03–R06. It replaces the v0.2 zip for that folder.

To restore them, download `holden_raynaud_runs.zip` (v0.1) and `failure_study_runs_v0.3.zip` (v0.3), check the v0.3 zip with `sha256sum -c SHA256SUMS` (from the same release), and unzip both inside `runs/`, giving `runs/holden_raynaud/` and `runs/failure_study/`. `python -m bpinn.sweep experiments/<name>/spec.yaml --out <tmp>` then regenerates an experiment's results without retraining.

- Summary tables and figures: `python -m bpinn.analysis.peakon_report` writes to `reports/holden_raynaud/` (tracked by git).
- Interactive browsing: open `bpinn/analysis/explorer.ipynb`.
- MLflow dashboard: `mlflow ui --backend-store-uri sqlite:///mlflow.db`.
- Archive a bad run (moved, never deleted): `python -m bpinn.archive <run-folder> --reason "..."`, undo with `--undo`.

## Experiments

An experiment is data only: `experiments/<name>/spec.yaml` (runs, measurements, predictions),
`PLAN.md` and `results/`. Run it with the sweep runner, detached so it survives the terminal:

```
tmux new-session -d -s <session> 'source ~/venvs/bpinn/bin/activate && python -m bpinn.sweep experiments/<name>/spec.yaml --jobs 3'
```

Progress: `experiments/<name>/results/STATUS.md` and `experiments/<name>/logs/runner.log`. A second launch skips what is finished. The spec format, step types and rules are in [docs/STRUCTURE.md](docs/STRUCTURE.md) ("How to run an experiment").

## Layout

Details in [docs/STRUCTURE.md](docs/STRUCTURE.md).

```
bpinn/
  physics/     peakon ODEs, invariants, periodic kernel, exact solutions, H^1 norms
  reference/   RK reference solver and the paper's tables
  models/      MLP, ODE-PINN
  losses/      peakon ODE residual, Camassa-Holm PDE residual
  data/        cases (training points) and evaluators (errors vs reference)
  optim/       Adam and L-BFGS builders
  training/    trainer (optimizer stages, loss terms by name)
  tracking/    run folder, metadata, MLflow
  analysis/    run loading, measurements, prediction checks, report script, explorer notebook
  diagnostics/ loss of given fields, field scans, loss comparison, peak tracking, conservation
  sweep.py     experiment runner (python -m bpinn.sweep)
configs/       family, case, model, loss, optim
experiments/   one folder per experiment: spec.yaml, PLAN.md, results/
tests/
```

## Reference

H. Holden and X. Raynaud, *A convergent numerical scheme for the Camassa-Holm equation based on multipeakons*, Discrete Contin. Dyn. Syst. 14(3), 2006, 505-523. DOI 10.3934/dcds.2006.14.505.
