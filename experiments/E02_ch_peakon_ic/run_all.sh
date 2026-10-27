#!/usr/bin/env bash
# E02 runner: T4a, three T4 runs, ten T5 runs (seed 0 sweep, then seed 1), then the summary. Resumable (finished steps
# are skipped on a re-launch) and fault-tolerant (a failed step is logged and the next one runs).
# Launch detached, e.g.  tmux new-session -d -s e02 'bash experiments/E02_ch_peakon_ic/run_all.sh'
set -u
cd "$(dirname "$0")/../.." || exit 1
source ~/venvs/bpinn/bin/activate

EXP=experiments/E02_ch_peakon_ic
LOGS=$EXP/logs
RES=$EXP/results
mkdir -p "$LOGS" "$RES"
RUNLOG=$LOGS/runner.log

COMMON=(family=failure_study model=field_mlp optim=peakon dtype=float64 device=cuda eval_every=100)

WEIGHTS=(0.1 1 10 100 1000)
STEPS=("T4a" "E02-T4-hard s0" "E02-T4-hard s1" "E02-T4-hard s2")
for k in 0 1; do for w in "${WEIGHTS[@]}"; do STEPS+=("E02-T5-ic$w s$k"); done; done
STEPS+=("summary")
declare -A STATUS FOLDER
for s in "${STEPS[@]}"; do STATUS[$s]="PENDING"; FOLDER[$s]=""; done

log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$RUNLOG"; }

write_status() {
    {
        echo "# E02 status"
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
        "run_name=$name" "note=E02 $name" "$@"
    FOLDER[$name]=$(find_run "$name" any)
    log "FOLDER $name: ${FOLDER[$name]}"; write_status
}

# script_step <step> <csv> <module> [args...]: skipped if its CSV exists
script_step() {
    local step=$1 csv=$2 module=$3; shift 3
    if [ -f "$csv" ]; then
        STATUS[$step]="SKIPPED"; FOLDER[$step]=$csv
        log "SKIP $step: $csv exists"; write_status
        return
    fi
    FOLDER[$step]=$csv
    run_step "$step" python -m "$module" "$@"
}

log "=== E02 runner start (commit $(git rev-parse --short HEAD)) ==="
write_status

script_step "T4a" "$RES/t4a_loss_comparison.csv" bpinn.diagnostics.t3a_loss_comparison \
    --case peakon1_field_hard --loss ch_field_hard \
    --group T2-hard failure_study "E01-T2-hard s0" "E01-T2-hard s1" "E01-T2-hard s2" \
    --group baseline-hard holden_raynaud "peakon1_field_hard s0" "peakon1_field_hard s1" \
        "peakon1_field_hard s2" "peakon1_field_hard s3" "peakon1_field_hard s4" \
    --u-at-T 0 5 --out "$RES/t4a_loss_comparison.csv"

for k in 0 1 2; do
    name="E02-T4-hard s$k"
    t2=$(find_run "E01-T2-hard s$k" finished)
    if [ -z "$t2" ] || [ ! -f "$t2/checkpoint.pt" ]; then
        STATUS[$name]="SKIPPED"
        log "SKIP $name: no finished E01-T2-hard s$k checkpoint"; write_status
        continue
    fi
    train "$name" "$k" case=peakon1_field_hard loss=ch_field_hard "init_from=$PWD/$t2"
done

# seed 0 sweep first (increasing lambda_ic), then seed 1; loss.terms.1 is ch_ic in ch_field.yaml
for k in 0 1; do
    for w in "${WEIGHTS[@]}"; do
        train "E02-T5-ic$w s$k" "$k" case=peakon1_field loss=ch_field "loss.terms.1.weight=$w"
    done
done

FOLDER[summary]=$RES/RESULTS.md
run_step "summary" python -m bpinn.analysis.e02

git add -- "$RES/"
if git diff --cached --quiet -- "$RES/"; then
    log "COMMIT: nothing new in $RES"
else
    git commit -q -m "E02: results" -- "$RES/" >> "$RUNLOG" 2>&1
    log "COMMIT exit=$? $(git rev-parse --short HEAD)"
fi
log "=== E02 runner end ==="
