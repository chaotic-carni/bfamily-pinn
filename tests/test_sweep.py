"""Sweep runner on tiny sandbox runs (CPU): spec expansion, sequential versus parallel runs,
init_from dependencies, resuming, and failure handling."""

import json
from pathlib import Path

import pytest
import yaml

from bpinn.sweep import Sweep, expand, load_spec

COMMON = ["family=sandbox", "device=cpu", "tracking.mlflow=false", "optim.stages.0.iters=5",
          "log_every=5"]


def write_spec(path, steps, **extra):
    path.write_text(yaml.safe_dump({"name": "T", "common": COMMON, "commit": False, "steps": steps,
                                    **extra}))
    return path


def meta_of(sweep, name):
    for meta in sorted((sweep.runs_root / "sandbox").glob("*/meta.json")):
        d = json.loads(meta.read_text())
        if d.get("run_name") == name:
            return d, meta.parent
    raise AssertionError(f"no run {name}")


def test_expand_matrix_and_placeholders(tmp_path):
    steps = expand([{"matrix": {"k": [0, 1], "w": ["0.1", "1"]}, "run_name": "r{w} s{k}",
                     "overrides": ["seed={k}"], "columns": {"seed": "{k}"}, "text": r"$\lambda_{ic}$"},
                    {"matrix": [{"a": 2}], "name": "x{a:03d}"}])
    assert [s.get("run_name", s.get("name")) for s in steps] == ["r0.1 s0", "r1 s0", "r0.1 s1", "r1 s1", "x002"]
    assert steps[2]["overrides"] == ["seed=1"] and steps[2]["columns"] == {"seed": 1}
    assert steps[0]["text"] == r"$\lambda_{ic}$"
    spec = write_spec(tmp_path / "s.yaml", [{"type": "check", "name": "a"}, {"type": "check", "name": "a"}])
    with pytest.raises(ValueError, match="duplicate"):
        load_spec(spec)


@pytest.fixture(scope="module")
def two_sweeps(tmp_path_factory):
    """The same three runs (c warm-starts from a), once with --jobs 1 and once with --jobs 2."""
    tmp = tmp_path_factory.mktemp("sweep")
    steps = [{"type": "run", "run_name": "a", "overrides": ["seed=0"]},
             {"type": "run", "run_name": "c", "overrides": ["seed=2"], "init_from": {"run_name": "a"}},
             {"type": "run", "run_name": "b", "overrides": ["seed=1"]}]
    spec = write_spec(tmp / "spec.yaml", steps)
    seq = Sweep(spec, jobs=1, out=tmp / "seq", runs_root=tmp / "runs_seq")
    par = Sweep(spec, jobs=2, out=tmp / "par", runs_root=tmp / "runs_par")
    return spec, tmp, seq, seq.run(), par, par.run()


def test_parallel_runs_equal_sequential_runs(two_sweeps):
    _, _, seq, s_states, par, p_states = two_sweeps
    assert set(s_states.values()) == {"DONE"} and set(p_states.values()) == {"DONE"}
    for name in ("a", "b", "c"):
        assert meta_of(seq, name)[0]["final"] == meta_of(par, name)[0]["final"]
    # with --jobs 2, b was launched while a was still running
    log = (par.logs / "runner.log").read_text()
    assert log.index("START b:") < log.index("END a ")


def test_init_from_waits_for_its_source(two_sweeps):
    _, _, _, _, par, _ = two_sweeps
    (a, a_dir), (c, _) = meta_of(par, "a"), meta_of(par, "c")
    assert Path(c["init_from"]) == a_dir
    assert c["start_time"] >= a["end_time"]


def test_second_launch_skips_finished_runs(two_sweeps):
    spec, tmp, seq, _, _, _ = two_sweeps
    before = sorted((seq.runs_root / "sandbox").iterdir())
    again = Sweep(spec, jobs=2, out=tmp / "seq", runs_root=tmp / "runs_seq")
    assert set(again.run().values()) == {"SKIPPED"}
    assert set(again.note.values()) == {"already finished"}
    assert sorted((seq.runs_root / "sandbox").iterdir()) == before
    status = (tmp / "seq" / "results" / "STATUS.md").read_text()
    assert status.count("| SKIPPED |") == 3


def test_failure_skips_dependents_and_continues(tmp_path):
    steps = [{"type": "run", "run_name": "bad", "overrides": ["model=no_such_model"]},
             {"type": "run", "run_name": "dep", "init_from": {"run_name": "bad"}},
             {"type": "check", "name": "summary"}]
    spec = write_spec(tmp_path / "spec.yaml", steps, predictions=[])
    sweep = Sweep(spec, jobs=2, out=tmp_path / "out", runs_root=tmp_path / "runs")
    states = sweep.run()
    assert states == {"bad": "FAILED", "dep": "SKIPPED", "summary": "DONE"}
    assert sweep.note["dep"].startswith("dependency bad")
    assert (tmp_path / "out" / "results" / "RESULTS.md").exists()
    log = (tmp_path / "out" / "logs" / "runner.log").read_text()
    assert "END bad exit=" in log and "SKIP dep" in log and "END summary exit=0" in log
