#!/usr/bin/env bash
# E01 runner: T1, six T2 runs, T3a, three T3 runs, then the summary. Resumable (finished steps
# are skipped on a re-launch) and fault-tolerant (a failed step is logged and the next one runs).
# Launch detached, e.g.  tmux new-session -d -s e01 'bash experiments/E01_ch_peakon/run_all.sh'
set -u
cd "$(dirname "$0")/../.." || exit 1
source ~/venvs/bpinn/bin/activate

EXP=experiments/E01_ch_peakon
LOGS=$EXP/logs
RES=$EXP/results
mkdir -p "$LOGS" "$RES"
RUNLOG=$LOGS/runner.log

COMMON=(family=failure_study model=field_mlp optim=peakon dtype=float64 device=cuda)

STEPS=("T1"
       "E01-T2-soft s0" "E01-T2-soft s1" "E01-T2-soft s2"
       "E01-T2-hard s0" "E01-T2-hard s1" "E01-T2-hard s2"
       "T3a"
       "E01-T3-soft s0" "E01-T3-soft s1" "E01-T3-soft s2"
       "summary")
declare -A STATUS FOLDER
for s in "${STEPS[@]}"; do STATUS[$s]="PENDING"; FOLDER[$s]=""; done

log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$RUNLOG"; }

write_status() {
    {
        echo "# E01 status"
        echo
        echo "Updated $(date '+%Y-%m-%d %H:%M:%S')."
        echo
        echo "| step | status | run folder |"
        echo "|---|---|---|"
        for s in "${STEPS[@]}"; do echo "| $s | ${STATUS[$s]} | ${FOLDER[$s]} |"; done
    } > "$RES/STATUS.md"
}

# newest run folder in runs/failure_study/ (archive excluded) with this run_name;
# $2 = finished: only runs with status finished, any: any status
find_run() {
    python - "$1" "$2" <<'EOF'
import json, sys
from pathlib import Path
name, want = sys.argv[1], sys.argv[2]
hits = []
for meta in sorted(Path("runs/failure_study").glob("*/meta.json")):
    d = json.loads(meta.read_text())
    if d.get("run_name") == name and (want == "any" or d.get("status") == want):
        hits.append(meta.parent)
print(hits[-1] if hits else "")
EOF
}

# run_step <step> <command...>: run, log start/end/exit code, set the step's status
run_step() {
    local step=$1; shift
    local logfile="$LOGS/${step// /_}.log"
    STATUS[$step]="RUNNING"; write_status
    log "START $step: $*"
    "$@" > "$logfile" 2>&1
    local rc=$?
    if [ $rc -eq 0 ]; then STATUS[$step]="DONE"; else STATUS[$step]="FAILED"; fi
    log "END $step exit=$rc log=$logfile folder=${FOLDER[$step]}"
    write_status
}

# train <run_name> <seed> <extra overrides...>
train() {
    local name=$1 seed=$2; shift 2
    local done_run
    done_run=$(find_run "$name" finished)
    if [ -n "$done_run" ]; then
        STATUS[$name]="SKIPPED"; FOLDER[$name]=$done_run
        log "SKIP $name: already finished in $done_run"; write_status
        return
    fi
    run_step "$name" python -m bpinn.run "${COMMON[@]}" seed="$seed" \
        "run_name=$name" "note=E01 $name" "$@"
    FOLDER[$name]=$(find_run "$name" any)
    log "FOLDER $name: ${FOLDER[$name]}"; write_status
}

# script_step <step> <csv> <module>: skipped if its CSV exists
script_step() {
    local step=$1 csv=$2 module=$3
    if [ -f "$csv" ]; then
        STATUS[$step]="SKIPPED"; FOLDER[$step]=$csv
        log "SKIP $step: $csv exists"; write_status
        return
    fi
    FOLDER[$step]=$csv
    run_step "$step" python -m "$module"
}

log "=== E01 runner start (commit $(git rev-parse --short HEAD)) ==="
write_status

script_step "T1" "$RES/t1_loss_vs_speed.csv" bpinn.diagnostics.t1_loss_vs_speed

for k in 0 1 2; do
    train "E01-T2-soft s$k" "$k" case=peakon1_field_data loss=field_data eval_every=500
done
for k in 0 1 2; do
    train "E01-T2-hard s$k" "$k" case=peakon1_field_hard_data loss=field_data eval_every=500
done

script_step "T3a" "$RES/t3a_loss_comparison.csv" bpinn.diagnostics.t3a_loss_comparison

for k in 0 1 2; do
    name="E01-T3-soft s$k"
    t2=$(find_run "E01-T2-soft s$k" finished)
    if [ -z "$t2" ] || [ ! -f "$t2/checkpoint.pt" ]; then
        STATUS[$name]="SKIPPED"
        log "SKIP $name: no finished E01-T2-soft s$k checkpoint"; write_status
        continue
    fi
    train "$name" "$k" case=peakon1_field loss=ch_field eval_every=100 "init_from=$PWD/$t2"
done

FOLDER[summary]=$RES/RESULTS.md
run_step "summary" python -m bpinn.analysis.e01

git add -- "$RES/"
if git diff --cached --quiet -- "$RES/"; then
    log "COMMIT: nothing new in $RES"
else
    git commit -q -m "E01: results" -- "$RES/" >> "$RUNLOG" 2>&1
    log "COMMIT exit=$? $(git rev-parse --short HEAD)"
fi
log "=== E01 runner end ==="
