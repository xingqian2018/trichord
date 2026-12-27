#!/usr/bin/env bash
# One command on n0 for the C4 Ultra 461B endpoint:
#   1. submit serve_c4_ultra_461b_mis.sbatch on MIS (or reuse the running/pending c4u-xqx job)
#   2. print progress until vLLM answers (base_url written by the job)
#   3. hold a LAN relay  http://<n0 ip>:18081/v1  ->  MIS compute node, rebuilt if the tunnel drops or the job moves
# Ctrl+C closes the relay only; the job keeps running (C4U_CANCEL_ON_EXIT=1 to scancel it too).
# Usage (in tmux):  bash c4u_up.sh
# env: C4U_SSH=ssh C4U_SSH_TARGET=mis C4U_RELAY_PORT=18081 C4U_RELAY_BIND=0.0.0.0 C4U_THINKING=1 C4U_RESUBMIT=0 C4U_CANCEL_ON_EXIT=0
set -uo pipefail

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
sbatch_file=$here/serve_c4_ultra_461b_mis.sbatch
sshcmd=${C4U_SSH:-ssh}
target=${C4U_SSH_TARGET:-mis}
lport=${C4U_RELAY_PORT:-18081}
bind=${C4U_RELAY_BIND:-0.0.0.0}
thinking=${C4U_THINKING:-1}
resubmit=${C4U_RESUBMIT:-0}
cancel=${C4U_CANCEL_ON_EXIT:-0}
run=/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/run/c4u_serve
name=c4u-xqx
keyfile=$HOME/.config/c4u/api_key
lan=$(hostname -I | awk '{print $1}')
opts=(-o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=15 -o ServerAliveCountMax=3)

log() { echo "[$(date '+%F %T')] $*"; }
r() { "$sshcmd" -n "${opts[@]}" "$target" "$@"; }

job= pid=
finish() {
  [[ -n "$pid" ]] && kill "$pid" 2>/dev/null
  if [[ "$cancel" == 1 && -n "$job" ]]; then
    r "scancel $job" && log "cancelled job $job"
  elif [[ -n "$job" ]]; then
    log "relay closed; job $job keeps running (on MIS: scancel $job)"
  fi
  exit 0
}
trap finish INT TERM

job_line() { r "squeue -h -u \$USER -n $name -o '%i %T %M %R' | head -1"; }
base_url() { r "cat $run/base_url 2>/dev/null; true"; }

submit() {
  "$sshcmd" "${opts[@]}" "$target" "mkdir -p $run && C4U_THINKING=$thinking sbatch --parsable" < "$sbatch_file"
}

fetch_key() {
  mkdir -p "$(dirname "$keyfile")"
  chmod 700 "$(dirname "$keyfile")"
  local k
  k=$(r "cat $run/api_key") && [[ -n "$k" ]] || return 1
  (umask 077; printf '%s\n' "$k" > "$keyfile")
}

wait_ready() {
  local last= st url prog
  while true; do
    if ! st=$(job_line); then log "ssh to MIS failed, retry in 30s"; sleep 30; continue; fi
    if [[ -z "$st" ]]; then
      log "job $job left the queue before it was ready; tail of its log:"
      r "tail -n 15 $run/slurm-$job.log; tail -n 15 $run/job-$job/server.log 2>/dev/null"
      return 1
    fi
    url=$(base_url) || url=
    if [[ "$url" =~ ^http://([A-Za-z0-9.-]+):([0-9]+)/v1$ && "${BASH_REMATCH[2]}" == $((20000 + job % 20000)) ]]; then
      host=${BASH_REMATCH[1]} rport=${BASH_REMATCH[2]}
      log "job $job ready at $url"
      return 0
    fi
    prog=$(r "tail -c 2000 $run/job-$job/server.log 2>/dev/null | tr '\r' '\n' | grep -v '^\s*$' | tail -1 | cut -c1-150") || prog=
    st="$st${prog:+ | $prog}"
    [[ "$st" != "$last" ]] && log "$st"
    last=$st
    sleep 30
  done
}

hold() {
  local now
  while true; do
    "$sshcmd" -n -N -g "${opts[@]}" -o ExitOnForwardFailure=yes -L "$bind:$lport:$host:$rport" "$target" &
    pid=$!
    sleep 4
    if curl -fsS --max-time 10 -H "Authorization: Bearer $(cat "$keyfile")" "http://127.0.0.1:$lport/v1/models" | grep -q /workspace/model; then
      log "LIVE  base URL: http://$lan:$lport/v1   model: /workspace/model   key: $keyfile"
    else
      log "relay up but /v1/models did not answer yet"
    fi
    while kill -0 "$pid" 2>/dev/null; do
      sleep 60
      now=$(base_url) || continue
      if [[ "$now" != "http://$host:$rport/v1" ]]; then
        if [[ -n "$now" ]]; then log "endpoint moved to $now, dropping relay"; else log "endpoint gone on MIS, dropping relay"; fi
        kill "$pid" 2>/dev/null
        wait "$pid" 2>/dev/null
        pid=
        return
      fi
    done
    wait "$pid" 2>/dev/null
    pid=
    log "tunnel dropped, reconnecting in 5s"
    sleep 5
  done
}

[[ -s "$sbatch_file" ]] || { echo "missing $sbatch_file" >&2; exit 1; }
started=
while true; do
  if ! st=$(job_line); then log "ssh to MIS failed, retry in 30s"; sleep 30; continue; fi
  if [[ -n "$st" ]]; then
    job=${st%% *}
    log "using existing job: $st"
  elif [[ -z "$started" || "$resubmit" == 1 ]]; then
    job=$(submit) || { log "sbatch failed"; exit 1; }
    job=${job%%;*}
    log "submitted job $job (thinking default: $thinking)"
  else
    log "job $job ended; not resubmitting (C4U_RESUBMIT=1 to keep it up)"
    finish
  fi
  started=1
  wait_ready || { sleep 10; continue; }
  fetch_key || { log "could not read $run/api_key"; sleep 30; continue; }
  hold
done
