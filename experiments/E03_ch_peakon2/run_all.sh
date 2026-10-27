#!/usr/bin/env bash
# E03 runner: six T6 runs, T6a (soft, hard), three T7 runs, five T8 runs, then the summary. Resumable (finished steps
# are skipped on a re-launch) and fault-tolerant (a failed step is logged and the next one runs).
# Launch detached, e.g.  tmux new-session -d -s e03 'bash experiments/E03_ch_peakon2/run_all.sh'
set -u
cd "$(dirname "$0")/../.." || exit 1
source ~/venvs/bpinn/bin/activate

EXP=experiments/E03_ch_peakon2
LOGS=$EXP/logs
RES=$EXP/results
mkdir -p "$LOGS" "$RES"
RUNLOG=$LOGS/runner.log

COMMON=(family=failure_study model=field_mlp optim=peakon dtype=float64 device=cuda)

T8=("ic1 s0" "ic10 s0" "ic100 s0" "ic10 s1" "ic100 s1")
STEPS=()
for v in soft hard; do for k in 0 1 2; do STEPS+=("E03-T6-$v s$k"); done; done
STEPS+=("T6a-soft" "T6a-hard" "E03-T7-soft s0" "E03-T7-soft s1" "E03-T7-soft s2")
for r in "${T8[@]}"; do STEPS+=("E03-T8-$r"); done
STEPS+=("summary")
declare -A STATUS FOLDER
for s in "${STEPS[@]}"; do STATUS[$s]="PENDING"; FOLDER[$s]=""; done

log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$RUNLOG"; }

write_status() {
    {
        echo "# E03 status"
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
        "run_name=$name" "note=E03 $name" "$@"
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

log "=== E03 runner start (commit $(git rev-parse --short HEAD)) ==="
write_status

for k in 0 1 2; do
    train "E03-T6-soft s$k" "$k" case=peakon2_field_data loss=field_data eval_every=500
done
for k in 0 1 2; do
    train "E03-T6-hard s$k" "$k" case=peakon2_field_hard_data loss=field_data eval_every=500
done

script_step "T6a-soft" "$RES/t6a_soft.csv" bpinn.diagnostics.t3a_loss_comparison \
    --case peakon2_field --loss ch_field \
    --group T6-soft failure_study "E03-T6-soft s0" "E03-T6-soft s1" "E03-T6-soft s2" \
    --group baseline holden_raynaud "peakon2_field s0" "peakon2_field s1" "peakon2_field s2" \
        "peakon2_field s3" "peakon2_field s4" \
    --out "$RES/t6a_soft.csv"
script_step "T6a-hard" "$RES/t6a_hard.csv" bpinn.diagnostics.t3a_loss_comparison \
    --case peakon2_field_hard --loss ch_field_hard \
    --group T6-hard failure_study "E03-T6-hard s0" "E03-T6-hard s1" "E03-T6-hard s2" \
    --group baseline-hard holden_raynaud "peakon2_field_hard s0" "peakon2_field_hard s1" \
        "peakon2_field_hard s2" "peakon2_field_hard s3" "peakon2_field_hard s4" \
    --out "$RES/t6a_hard.csv"

for k in 0 1 2; do
    name="E03-T7-soft s$k"
    t6=$(find_run "E03-T6-soft s$k" finished)
    if [ -z "$t6" ] || [ ! -f "$t6/checkpoint.pt" ]; then
        STATUS[$name]="SKIPPED"
        log "SKIP $name: no finished E03-T6-soft s$k checkpoint"; write_status
        continue
    fi
    train "$name" "$k" case=peakon2_field loss=ch_field eval_every=100 "init_from=$PWD/$t6"
done

# loss.terms.1 is ch_ic in ch_field.yaml
for r in "${T8[@]}"; do
    w=${r%% *}; w=${w#ic}; k=${r##* s}
    train "E03-T8-$r" "$k" case=peakon2_field loss=ch_field eval_every=100 "loss.terms.1.weight=$w"
done

FOLDER[summary]=$RES/RESULTS.md
run_step "summary" python -m bpinn.analysis.e03

git add -- "$RES/"
if git diff --cached --quiet -- "$RES/"; then
    log "COMMIT: nothing new in $RES"
else
    git commit -q -m "E03: results" -- "$RES/" >> "$RUNLOG" 2>&1
    log "COMMIT exit=$? $(git rev-parse --short HEAD)"
fi
log "=== E03 runner end ==="
