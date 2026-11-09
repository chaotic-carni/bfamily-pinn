"""R05 steps the sweep does not do (PLAN.md): step 3, throughput, and section 4, the decision.
Calls only engine entry points (python -m bpinn.run) and reads run folders and the sweep's CSVs.

    python experiments/R05_lbfgs/bench.py throughput   # step 3: four sandbox runs, results/throughput.csv
    python experiments/R05_lbfgs/bench.py decide       # section 4: appends to results/RESULTS.md, may write
                                                       # configs/optim/peakon_fast.yaml; prints "config" or "none"
Run from the repository root."""

import json
import math
import subprocess
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import yaml

REPO = Path.cwd()
HERE = REPO / "experiments/R05_lbfgs"
RESULTS = HERE / "results"
RUNS = REPO / "runs"
CONFIGS = {"A": "peakon2_field_nl_dense", "B": "peakon1p2_field_nl_dense"}
LAG = {"A": "lag_front", "B": "lag"}
V0_REF = {"A": 0.2001, "B": 0.0640}            # E10-u-p2 s0, E10-u-p1h s0
V0_TOL = 0.002
VARIANTS = ["L1", "L2", "L3", "L4", "L5"]
STAGE_KEYS = {                                  # L-BFGS keys of each variant on top of peakon_lbfgs.yaml
    "L0": {},
    "L1": {"stall_window": 10, "stall_rtol": 1.0e-4},
    "L2": {"line_search_fn": None},
    "L3": {"line_search_fn": None, "stall_window": 10, "stall_rtol": 1.0e-4},
    "L4": {"stall_window": 10, "stall_rtol": 1.0e-4, "eval_dtype": "float32"},
    "L5": {"stall_window": 10, "stall_rtol": 1.0e-4, "history_size": 20},
}
CHUNKS = (120000, 240000)
MEM_LIMIT = 4500.0                              # MiB, step 3a
TP_COMMON = ["family=sandbox", "model=field_mlp", "loss=ch_nonlocal", "dtype=float64", "device=cuda",
             "precision=mixed", "device_mem_fraction=0.85", "seed=0", f"case={CONFIGS['A']}",
             "optim=peakon_lbfgs", "optim.stages.0.iters=10", "eval_every=0"]


def find_run(run_name, family="failure_study"):
    """Latest finished run folder of that name."""
    found = []
    for meta_path in sorted((RUNS / family).glob("*/meta.json")):
        meta = json.loads(meta_path.read_text())
        if meta.get("run_name") == run_name and meta.get("status") == "finished":
            found.append(meta_path.parent)
    if not found:
        raise SystemExit(f"no finished run {run_name} in {RUNS / family}")
    return found[-1]


def launch(label, chunk, init_from):
    args = [sys.executable, "-m", "bpinn.run", *TP_COMMON, f"++case.nl_chunk={chunk}", f"init_from={init_from}",
            f"run_name=R05-tp-{label}", f"note=R05 step 3 throughput {label}"]
    log = open(RESULTS / f"throughput_{label}.log", "w")
    return subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, cwd=REPO), log


def run_dir_of(label):
    for line in (RESULTS / f"throughput_{label}.log").read_text().splitlines():
        if line.startswith("run dir: "):
            return Path(line[len("run dir: "):].strip())
    raise SystemExit(f"no run dir in throughput_{label}.log")


def row_of(label, chunk, rc, processes):
    meta = json.loads((run_dir_of(label) / "meta.json").read_text())
    evals, wall = meta.get("lbfgs_function_evals", math.nan), meta.get("lbfgs_wall_s", math.nan)
    return {"label": label, "nl_chunk": chunk, "processes": processes, "exit": rc, "status": meta.get("status"),
            "lbfgs_function_evals": evals, "lbfgs_wall_s": wall, "s_per_eval": wall / evals if evals else math.nan,
            "evals_per_s": evals / wall if wall else math.nan, "gpu_mem_alloc_peak": meta.get("gpu_mem_alloc_peak"),
            "gpu_mem_reserved_peak": meta.get("gpu_mem_reserved_peak"), "wall_s": meta.get("wall_s"),
            "run_dir": str(run_dir_of(label).relative_to(REPO))}


def throughput():
    RESULTS.mkdir(parents=True, exist_ok=True)
    src = find_run("R05-adam-A")
    rows = []
    for chunk in CHUNKS:                                     # (a) one process at a time
        label = f"c{chunk // 1000}k"
        proc, log = launch(label, chunk, src)
        rc = proc.wait()
        log.close()
        rows.append(row_of(label, chunk, rc, 1))
    procs = [launch(label, CHUNKS[0], src) for label in ("par1", "par2")]   # (b) two at once
    for label, (proc, log) in zip(("par1", "par2"), procs):
        rc = proc.wait()
        log.close()
        rows.append(row_of(label, CHUNKS[0], rc, 2))
    pd.DataFrame(rows).to_csv(RESULTS / "throughput.csv", index=False)
    print(pd.DataFrame(rows).to_string())


def fmt(v, spec):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "n/a"
    return format(v, spec)


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def time_to_target(curves, run_name, target):
    c = curves[curves["run_name"] == run_name].sort_values("time_s")
    hit = c[c["total"] <= target]
    return float(hit["time_s"].iloc[0]) if len(hit) else None


def decide():
    data = {c: pd.read_csv(RESULTS / f"lbfgs_{c}.csv").set_index("variant") for c in CONFIGS}
    curves = pd.read_csv(RESULTS / "curves_long.csv")
    tp = pd.read_csv(RESULTS / "throughput.csv").set_index("label")
    md = ["", "## R05 decision (bench.py)", ""]

    # V0
    md += ["### V0: L0 reproduces E10", "",
           f"`rel_l2_u` of `R05-L0-A` / `R05-L0-B` against `E10-u-p2 s0` / `E10-u-p1h s0`; tolerance {V0_TOL}.", ""]
    rows = []
    for c in CONFIGS:
        got = data[c].loc["L0", "rel_l2_u"] if "L0" in data[c].index else math.nan
        diff = got - V0_REF[c]
        ok = not math.isnan(got) and abs(diff) <= V0_TOL
        rows.append([c, f"R05-L0-{c}", fmt(got, ".4f"), f"{V0_REF[c]:.4f}", fmt(diff, "+.4f"), "PASS" if ok else "FAIL"])
    md += [table(["config", "run", "rel_l2_u", "E10", "difference", "V0"], rows), ""]

    # per-variant comparison with L0, time to target
    md += ["### Variants against L0", "",
           "Pass on a config: `rel_l2_u` $\\le$ L0's $+\\max(0.005, 0.05\\times$ L0's$)$; `ch_nonlocal` $\\le 1.5\\times$ "
           "L0's; `wall_s` (whole run) $\\le 0.7\\times$ L0's. Time to target: first training time `time_s` (curves, "
           "every 10 outer steps) at which the logged loss $\\le 1.1\\times$ L0's final loss (`total`) on the same "
           "config, else never.", ""]
    rows, passes = [], {}
    for v in ["L0"] + VARIANTS:
        ok_both = v != "L0"
        for c in CONFIGS:
            d = data[c]
            if v not in d.index or "L0" not in d.index:
                rows.append([v, c] + ["n/a"] * 11 + ["FAIL (missing)" if v != "L0" else "-"])
                ok_both = False
                continue
            r, l0 = d.loc[v], d.loc["L0"]
            rel_max = l0["rel_l2_u"] + max(0.005, 0.05 * l0["rel_l2_u"])
            checks = (r["rel_l2_u"] <= rel_max, r["ch_nonlocal"] <= 1.5 * l0["ch_nonlocal"],
                      r["wall_s"] <= 0.7 * l0["wall_s"])
            ok = all(bool(x) for x in checks)
            if v != "L0":
                ok_both = ok_both and ok
            ttt = time_to_target(curves, f"R05-{v}-{c}", 1.1 * l0["total"])
            rows.append([v, c, fmt(r["wall_s"], ".0f"), fmt(r["lbfgs_wall_s"], ".0f"),
                         fmt(r["lbfgs_function_evals"], ".0f"), fmt(r["stopped_early_at"], ".0f"),
                         fmt(r["rel_l2_u"], ".4f"), fmt(rel_max, ".4f"), fmt(r["ch_nonlocal"], ".3e"),
                         fmt(r["ch_nonlocal"] / l0["ch_nonlocal"], ".3f"), fmt(r["wall_s"] / l0["wall_s"], ".3f"),
                         fmt(r[LAG[c]], ".4f"), "never" if ttt is None else f"{ttt:.0f}",
                         "-" if v == "L0" else ("PASS" if ok else "FAIL")])
        if v != "L0":
            passes[v] = ok_both
    md += [table(["variant", "config", "wall_s", "lbfgs_wall_s", "evals", "stopped_early_at", "rel_l2_u",
                  "rel_l2_u limit", "ch_nonlocal", "ch_nonlocal / L0", "wall / L0", "lag", "time to target (s)",
                  "verdict"], rows), "",
           "`lag` is `lag_front` for A and `lag` for B; `E_drift` and the other terms are in the tables above.", ""]

    total_wall = {v: sum(data[c].loc[v, "wall_s"] for c in CONFIGS) for v in VARIANTS if passes.get(v)}
    chosen = min(total_wall, key=total_wall.get) if total_wall else None

    # step 3
    s = {k: tp.loc[k] for k in tp.index}
    s120, s240 = s["c120k"]["s_per_eval"], s["c240k"]["s_per_eval"]
    mem240 = s["c240k"]["gpu_mem_reserved_peak"]
    faster = s240 <= 0.9 * s120
    use_240 = bool(faster and mem240 < MEM_LIMIT and s["c240k"]["status"] == "finished")
    chunk = 240000 if use_240 else 120000
    one = s["c120k"]["evals_per_s"]
    two = s["par1"]["evals_per_s"] + s["par2"]["evals_per_s"]
    ratio = two / one
    jobs2 = bool(ratio >= 1.4 and s["par1"]["status"] == "finished" and s["par2"]["status"] == "finished")
    md += ["### Step 3: throughput (sandbox, from `R05-adam-A`, L0 for 10 outer steps, `eval_every=0`)", "",
           "s per evaluation = `lbfgs_wall_s` / `lbfgs_function_evals`; memory = `gpu_mem_alloc_peak` / "
           "`gpu_mem_reserved_peak` (MiB, `torch.cuda` peaks over the run). Two processes: the sum of the two "
           "processes' evaluations per second (both started together).", "",
           table(["run", "nl_chunk", "processes", "status", "evals", "lbfgs_wall_s", "s / eval", "evals / s",
                  "alloc peak", "reserved peak", "folder"],
                 [[k, int(r["nl_chunk"]), int(r["processes"]), r["status"], fmt(r["lbfgs_function_evals"], ".0f"),
                   fmt(r["lbfgs_wall_s"], ".1f"), fmt(r["s_per_eval"], ".4f"), fmt(r["evals_per_s"], ".3f"),
                   fmt(r["gpu_mem_alloc_peak"], ".0f"), fmt(r["gpu_mem_reserved_peak"], ".0f"), r["run_dir"]]
                  for k, r in s.items()]), "",
           f"- 3a: s/eval 240000 / 120000 = {s240 / s120:.3f} (rule: $\\le 0.9$), reserved peak at 240000 = "
           f"{mem240:.0f} MiB (rule: $<{MEM_LIMIT:.0f}$): use `nl_chunk` {chunk}.",
           f"- 3b: two processes / one = {two:.3f} / {one:.3f} = {ratio:.3f} evaluations per second (rule: $\\ge 1.4$): "
           + ("recommend `--jobs 2`." if jobs2 else "keep `--jobs 1`."), ""]

    md += ["### Decision", ""]
    if chosen is None:
        md += ["No variant passes on both A and B. No `peakon_fast.yaml` is created."]
    else:
        md += [f"Passing variants (total `wall_s` over A and B): "
               + ", ".join(f"{v} {total_wall[v]:.0f} s" for v in sorted(total_wall, key=total_wall.get)) + ".",
               f"Chosen: **{chosen}** (fastest passing), written to `configs/optim/peakon_fast.yaml` with "
               f"`nl_chunk` {chunk} noted" + (" and `--jobs 2` recommended." if jobs2 else ".")]
    failed = [v for v in VARIANTS if not passes.get(v)]
    if failed:
        md += ["", "Not passing: " + ", ".join(failed) + "."]
    with open(RESULTS / "RESULTS.md", "a") as f:
        f.write("\n".join(md) + "\n")
    decision = {"chosen": chosen, "passes": passes, "nl_chunk": chunk, "jobs2": jobs2,
                "v0": {c: data[c].loc["L0", "rel_l2_u"] if "L0" in data[c].index else None for c in CONFIGS}}
    (RESULTS / "decision.json").write_text(json.dumps(decision, indent=1, default=float) + "\n")
    if chosen is not None:
        write_config(chosen, chunk, jobs2)
        print("config")
    else:
        print("none")


def write_config(variant, chunk, jobs2):
    stages = yaml.safe_load((REPO / "configs/optim/peakon.yaml").read_text())["stages"]
    lbfgs = yaml.safe_load((REPO / "configs/optim/peakon_lbfgs.yaml").read_text())["stages"][0]
    lbfgs.update(STAGE_KEYS[variant])
    body = yaml.safe_dump({"stages": [stages[0], lbfgs]}, sort_keys=False, default_flow_style=False)
    head = (f"# peakon.yaml with the L-BFGS options of R05 variant {variant} (experiments/R05_lbfgs/results/RESULTS.md).\n"
            f"# nl_chunk: R05 step 3a chose ++case.nl_chunk={chunk} for the dense nonlocal cases on the 6 GB GPU.\n"
            + ("# Throughput: two processes gave >= 1.4x one process, so run sweeps with --jobs 2.\n" if jobs2 else "")
            + "# Use together with dtype=float64.\n")
    (REPO / "configs/optim/peakon_fast.yaml").write_text(head + body)
    doc = REPO / "docs/STRUCTURE.md"
    text = doc.read_text()
    old = "peakon_adam / peakon_lbfgs (the two peakon stages alone, for stage-only training)"
    new = old + f", peakon_fast (peakon with the L-BFGS options chosen by R05, variant {variant})"
    assert text.count(old) == 1
    text = text.replace(old, new)
    anchor = "## Changelog\n"
    entry = (f"\n**{date.today().isoformat()}: R05: peakon_fast optimiser config**\n"
             f"- `configs/optim/peakon_fast.yaml`: `peakon.yaml` with the L-BFGS keys of R05 variant {variant} "
             f"(`experiments/R05_lbfgs/results/RESULTS.md`); comment notes `nl_chunk` {chunk}"
             + (" and `--jobs 2`" if jobs2 else "") + ".\n")
    assert text.count(anchor) == 1
    doc.write_text(text.replace(anchor, anchor + entry))


if __name__ == "__main__":
    {"throughput": throughput, "decide": decide}[sys.argv[1]]()
