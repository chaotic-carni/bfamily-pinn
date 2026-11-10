r"""Run an experiment from its spec: training runs, scans, loss comparisons, measurements and the
PASS/FAIL check, in the order of the spec's `steps`.

    python -m bpinn.sweep experiments/<name>/spec.yaml [--jobs N]

Detached:  tmux new-session -d -s <session> \
    'source ~/venvs/bpinn/bin/activate && python -m bpinn.sweep experiments/<name>/spec.yaml --jobs 3'

Resumable: a `run` step is skipped if a finished run with its run_name exists in its family. If
its newest folder is not finished but holds a resume.pt (config ckpt_every > 0) whose config hash
matches the step's config, the run continues from it in that folder. A run that fails with CUDA
out-of-memory is retried once from the start with ++model.checkpoint_segments=2 and nothing else
changed (meta.json oom_retry: true, STATUS.md note oom_retry); a second failure is FAILED. `scan`, `compare` and `measure` steps are skipped if their output file exists. `--jobs N` runs up
to N `run` steps at once; a run with `init_from` waits for its source run, and every other step
waits until all steps listed before it have ended. A failed step is logged and the next ones run;
runs that depend on it are SKIPPED. Logs go to <experiment>/logs/ (git-ignored),
<experiment>/results/STATUS.md is rewritten after every change, and at the end results/ is
committed as "<name>: results" (explicit path, only if something changed, never pushed) unless
the spec says `commit: false` or --out is given. The spec format is described in
docs/STRUCTURE.md ("How to run an experiment").

    --out DIR        write results/ and logs/ under DIR instead of the experiment folder (no commit)
    --runs-root DIR  run folders under DIR/<family>/ instead of runs/
    --step NAME      execute one scan / compare / measure / check step now (used by the runner)
"""

import argparse
import datetime
import itertools
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import torch
import yaml

REPO = Path(__file__).resolve().parent.parent
RUN_DIR = "{root}/${{family.name}}/{stamp}_${{model.name}}_${{case.id}}_s${{seed}}"
OOM_RETRY = "++model.checkpoint_segments=2"
TERMINAL = ("DONE", "FAILED", "SKIPPED")


# ---------------------------------------------------------------- spec

def _substitute(text, values):
    """Replace {name} and {name:spec} for names in values; a text that is exactly "{name}" gets
    the value itself (keeps its type). Other braces (LaTeX) are left alone."""
    whole = re.fullmatch(r"\{(\w+)\}", text)
    if whole and whole.group(1) in values:
        return values[whole.group(1)]

    def repl(m):
        if m.group(1) not in values:
            return m.group(0)
        return format(values[m.group(1)], (m.group(2) or ":")[1:])

    return re.sub(r"\{(\w+)(:[^{}]*)?\}", repl, text)


def _matrix(matrix):
    if isinstance(matrix, dict):
        keys = list(matrix)
        return [dict(zip(keys, v)) for v in itertools.product(*(matrix[k] for k in keys))]
    return list(matrix)


def expand(obj, values=None):
    """Expand `matrix` entries of lists: a list item {matrix: ..., **rest} becomes one copy of rest
    per matrix point, with {name} placeholders filled in. A matrix is a dict of lists (product,
    first key outermost) or a list of dicts (those points)."""
    values = values or {}
    if isinstance(obj, list):
        out = []
        for item in obj:
            if isinstance(item, dict) and "matrix" in item:
                rest = {k: v for k, v in item.items() if k != "matrix"}
                out += [expand(rest, {**values, **point}) for point in _matrix(item["matrix"])]
            else:
                out.append(expand(item, values))
        return out
    if isinstance(obj, dict):
        return {k: expand(v, values) for k, v in obj.items()}
    if isinstance(obj, str) and values:
        return _substitute(obj, values)
    return obj


def load_spec(path):
    spec = expand(yaml.safe_load(Path(path).read_text()))
    spec.setdefault("title", f"{spec['name']} results")
    spec.setdefault("common", [])
    spec.setdefault("note", "{experiment} {run_name}")
    spec.setdefault("commit", True)
    spec.setdefault("runs_root", "runs")
    names = [step_name(s) for s in spec["steps"]]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        raise ValueError(f"duplicate step names: {sorted(dup)}")
    return spec


def step_name(step):
    return step["run_name"] if step["type"] == "run" else step["name"]


def family_of(spec, step):
    family = "sandbox"
    for o in list(spec["common"]) + list(step.get("overrides", [])):
        if o.startswith("family="):
            family = o.split("=", 1)[1]
    return family


# ---------------------------------------------------------------- one non-run step

def default_device(step):
    return step.get("device") or ("cuda" if torch.cuda.is_available() else "cpu")


def execute(spec, step, results, runs_root):
    """Execute one scan / compare / measure / check step in this process."""
    results = Path(results)
    results.mkdir(parents=True, exist_ok=True)
    kind = step["type"]
    if kind == "scan":
        from bpinn.diagnostics.field_scan import scan
        df = scan(step["case"], step["field"], step["grid"], step["quantities"],
                  step.get("fixed"), step.get("device", "cpu"), step.get("case_overrides", ()))
        df.to_csv(results / step["out"], index=False)
    elif kind == "compare":
        from bpinn.diagnostics.loss_compare import compare
        groups = [(g["label"], None, []) if g.get("reference") else (g["label"], g["family"], g["run_names"])
                  for g in step["groups"]]
        df = compare(torch.device(default_device(step)), step["case"], step["loss"], groups,
                     step.get("u_at_T", []), runs_root, step.get("case_overrides", ()))
        df.to_csv(results / step["out"], index=False)
    elif kind == "measure":
        from bpinn.analysis.measure import measure
        rows, long = measure(step["select"], step["measures"], step.get("n_t", 201),
                             step.get("case", "own"), torch.device(default_device(step)),
                             step.get("sort_by"), runs_root, step.get("case_overrides", ()))
        rows.to_csv(results / step["out"], index=False)
        if step.get("long_out") and long is not None:
            long.to_csv(results / step["long_out"], index=False)
    elif kind == "check":
        from bpinn.analysis.check import check
        sources = [s["out"] for s in spec["steps"] if s["type"] in ("scan", "compare", "measure")]
        check(spec["title"], spec.get("predictions", []), results, spec.get("plots", []), sources,
              spec.get("tables", []))
    else:
        raise ValueError(f"unknown step type {kind}")


# ---------------------------------------------------------------- resume

def config_hash_of(overrides):
    """Config hash (bpinn.tracking.run_dir.config_hash) of the run that bpinn.run would build from
    these command-line overrides (hydra.* overrides ignored)."""
    from hydra import compose, initialize_config_dir
    from bpinn.tracking.run_dir import config_hash
    with initialize_config_dir(config_dir=str(REPO / "configs"), version_base=None):
        cfg = compose("config", [o for o in overrides if not o.startswith("hydra.")])
    return config_hash(cfg)


def resume_hash(folder):
    """The config hash stored in folder/resume.pt, or None if the folder cannot be resumed (no
    resume.pt, or meta.json status finished)."""
    folder = Path(folder)
    meta = folder / "meta.json"
    if not (folder / "resume.pt").exists() or not meta.exists():
        return None
    if json.loads(meta.read_text()).get("status") == "finished":
        return None
    state = torch.load(folder / "resume.pt", map_location="cpu", weights_only=False)
    return state.get("config_hash")


# ---------------------------------------------------------------- runner

class Sweep:
    def __init__(self, spec_path, jobs=1, out=None, runs_root=None):
        self.spec_path = Path(spec_path).resolve()
        self.spec = load_spec(self.spec_path)
        self.jobs = jobs
        self.out = Path(out).resolve() if out else None
        base = self.out or self.spec_path.parent
        self.results, self.logs = base / "results", base / "logs"
        root = Path(runs_root or self.spec["runs_root"])
        self.runs_root = root if root.is_absolute() else REPO / root
        self.steps = self.spec["steps"]
        self.state = {step_name(s): "PENDING" for s in self.steps}
        self.where = {step_name(s): "" for s in self.steps}
        self.note = {step_name(s): "" for s in self.steps}
        self.procs = {}
        self.last_stamp = None
        self.oom_retried = set()

    # records
    def log(self, text):
        with open(self.logs / "runner.log", "a") as f:
            f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {text}\n")

    def write_status(self):
        rows = [f"| {n} | {s['type']} | {self.state[n]} | {self.where[n]} | {self.note[n]} |"
                for s in self.steps for n in [step_name(s)]]
        text = [f"# {self.spec['name']} status", "", f"Updated {datetime.datetime.now():%Y-%m-%d %H:%M:%S}.",
                "", "| step | type | status | run folder / output | note |", "|---|---|---|---|---|"] + rows
        (self.results / "STATUS.md").write_text("\n".join(text) + "\n")

    def set(self, name, state, note=None, where=None):
        self.state[name] = state
        if note is not None:
            self.note[name] = note
        if where is not None:
            self.where[name] = where
        self.write_status()

    def rel(self, path):
        path = Path(path)
        return str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path)

    # run lookup
    def finished(self, family, run_name):
        from bpinn.analysis.runs import finished_runs
        return finished_runs(family, self.runs_root).get(run_name)

    def newest_any(self, family, run_name):
        from bpinn.analysis.runs import load_meta, run_folders
        if not (self.runs_root / family).exists():
            return None
        hits = [r for r in run_folders(family, root=self.runs_root) if load_meta(r).get("run_name") == run_name]
        return hits[-1] if hits else None

    # launching
    def stamp(self):
        """A launch time stamp different from the previous one (unique run folder names)."""
        while True:
            s = f"{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}"
            if s != self.last_stamp:
                self.last_stamp = s
                return s
            time.sleep(0.05)

    def popen(self, name, cmd, env=None, mode="w"):
        logfile = open(self.logs / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', name)}.log", mode)
        proc = subprocess.Popen(cmd, cwd=REPO, stdout=logfile, stderr=subprocess.STDOUT,
                                env={**os.environ, **env} if env else None)
        self.procs[name] = (proc, logfile)
        self.log(f"START {name}: {' '.join(cmd[2:])}")

    def resumable(self, family, name, overrides, retry):
        """(folder, retried) of the newest unfinished folder of run_name whose resume.pt matches
        the step's config (with the OOM-retry override if retried), else (None, False). With retry
        only the OOM-retry config is looked for."""
        folder = self.newest_any(family, name)
        stored = resume_hash(folder) if folder is not None else None
        if stored is None:
            return None, False
        for retried in ([True] if retry else [False, True]):
            if config_hash_of(overrides + ([OOM_RETRY] if retried else [])) == stored:
                return folder, retried
        self.log(f"NO RESUME {name}: {self.rel(folder)} has a resume.pt of another config")
        return None, False

    def try_run(self, step, retry=False):
        """Launch a run step if it can start; returns True if it left PENDING."""
        name, family = step["run_name"], family_of(self.spec, step)
        extra = []
        src = step.get("init_from")
        if src:
            src_name, src_family = src["run_name"], src.get("family", family)
            if src_name in self.state:
                s = self.state[src_name]
                if s not in TERMINAL:
                    return False
                if s == "FAILED" or (s == "SKIPPED" and self.note[src_name].startswith("dependency")):
                    self.log(f"SKIP {name}: dependency {src_name} {s}")
                    self.set(name, "SKIPPED", note=f"dependency {src_name} {s}")
                    return True
        done = self.finished(family, name)
        if done is not None:
            self.log(f"SKIP {name}: already finished in {self.rel(done)}")
            self.set(name, "SKIPPED", note="already finished", where=self.rel(done))
            return True
        if src:
            folder = self.finished(src_family, src_name)
            if folder is None or not (folder / "checkpoint.pt").exists():
                self.log(f"SKIP {name}: dependency {src_name} has no finished checkpoint")
                self.set(name, "SKIPPED", note=f"dependency {src_name} has no finished checkpoint")
                return True
            extra.append(f"init_from={folder}")
        note = step.get("note", self.spec["note"]).format(experiment=self.spec["name"], run_name=name)
        overrides = [*self.spec["common"], f"run_name={name}", f"note={note}", *step.get("overrides", []),
                     *extra]
        folder, retried = self.resumable(family, name, overrides, retry)
        retry = retry or retried
        if retry:
            self.oom_retried.add(name)
            overrides.append(OOM_RETRY)
        run_dir = folder if folder is not None else RUN_DIR.format(root=self.runs_root, stamp=self.stamp())
        cmd = [sys.executable, "-m", "bpinn.run", *overrides, f"hydra.run.dir={run_dir}"]
        self.popen(name, cmd, env={"BPINN_OOM_RETRY": "1"} if retry else None,
                   mode="a" if (folder is not None or retry) else "w")
        notes = (["resumed"] if folder is not None else []) + (["oom_retry"] if retry else [])
        if folder is not None:
            self.log(f"RESUME {name} in {self.rel(folder)}")
        self.set(name, "RUNNING", note=", ".join(notes) if notes else None,
                 where=self.rel(folder) if folder is not None else None)
        return True

    def out_of_memory(self, folder):
        meta = Path(folder) / "meta.json" if folder else None
        if meta is None or not meta.exists():
            return False
        error = json.loads(meta.read_text()).get("error", "")
        return "OutOfMemoryError" in error or "out of memory" in error

    def try_other(self, step, index):
        name = step["name"]
        if any(self.state[step_name(s)] not in TERMINAL for s in self.steps[:index]):
            return False
        out = step.get("out")
        if out and (self.results / out).exists():
            self.log(f"SKIP {name}: {self.rel(self.results / out)} exists")
            self.set(name, "SKIPPED", note="output exists", where=self.rel(self.results / out))
            return True
        cmd = [sys.executable, "-m", "bpinn.sweep", str(self.spec_path), "--step", name,
               "--runs-root", str(self.runs_root)]
        if self.out:
            cmd += ["--out", str(self.out)]
        self.popen(name, cmd)
        self.set(name, "RUNNING", where=self.rel(self.results / (out or "RESULTS.md")))
        return True

    def reap(self):
        for name, (proc, logfile) in list(self.procs.items()):
            rc = proc.poll()
            if rc is None:
                continue
            logfile.close()
            del self.procs[name]
            step = next(s for s in self.steps if step_name(s) == name)
            where = None
            if step["type"] == "run":
                folder = self.newest_any(family_of(self.spec, step), name)
                where = self.rel(folder) if folder else ""
            self.log(f"END {name} exit={rc}" + (f" folder={where}" if where else ""))
            if (rc != 0 and step["type"] == "run" and name not in self.oom_retried
                    and self.out_of_memory(folder)):
                self.log(f"OOM {name}: retry once with {OOM_RETRY}")
                self.try_run(step, retry=True)
                continue
            self.set(name, "DONE" if rc == 0 else "FAILED", where=where)

    def run(self):
        self.results.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                              text=True).stdout.strip()
        self.log(f"=== {self.spec['name']} sweep start (commit {head}, jobs {self.jobs}) ===")
        self.write_status()
        while True:
            self.reap()
            for i, step in enumerate(self.steps):
                name = step_name(step)
                if self.state[name] != "PENDING":
                    continue
                if step["type"] == "run":
                    running = sum(1 for n in self.procs if self.state[n] == "RUNNING"
                                  and next(s for s in self.steps if step_name(s) == n)["type"] == "run")
                    if running < self.jobs:
                        self.try_run(step)
                elif not any(next(s for s in self.steps if step_name(s) == n)["type"] != "run"
                             for n in self.procs):
                    self.try_other(step, i)
            if not self.procs and all(s in TERMINAL for s in self.state.values()):
                break
            time.sleep(0.5)
        self.commit()
        self.log(f"=== {self.spec['name']} sweep end ===")
        return dict(self.state)

    def commit(self):
        if not self.spec["commit"] or self.out is not None:
            return
        res = self.rel(self.results)
        subprocess.run(["git", "add", "--", res], cwd=REPO)
        if subprocess.run(["git", "diff", "--cached", "--quiet", "--", res], cwd=REPO).returncode == 0:
            self.log(f"COMMIT: nothing new in {res}")
            return
        r = subprocess.run(["git", "commit", "-q", "-m", f"{self.spec['name']}: results", "--", res],
                           cwd=REPO, capture_output=True, text=True)
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                              text=True).stdout.strip()
        self.log(f"COMMIT exit={r.returncode} {head} {r.stderr.strip()}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run an experiment spec.")
    parser.add_argument("spec", type=Path)
    parser.add_argument("--jobs", type=int, default=1, help="run steps at the same time (default 1)")
    parser.add_argument("--out", type=Path, help="write results/ and logs/ here (no commit)")
    parser.add_argument("--runs-root", type=Path, help="run folders under this root (default runs/)")
    parser.add_argument("--step", help="execute this one non-run step now")
    args = parser.parse_args(argv)
    if args.step:
        sweep = Sweep(args.spec, out=args.out, runs_root=args.runs_root)
        step = next((s for s in sweep.steps if step_name(s) == args.step), None)
        if step is None or step["type"] == "run":
            parser.error(f"no scan / compare / measure / check step named {args.step!r}")
        execute(sweep.spec, step, sweep.results, sweep.runs_root)
        return
    states = Sweep(args.spec, args.jobs, args.out, args.runs_root).run()
    print("\n".join(f"{k}: {v}" for k, v in states.items()))


if __name__ == "__main__":
    main()
