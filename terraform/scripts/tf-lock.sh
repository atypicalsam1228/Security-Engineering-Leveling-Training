#!/usr/bin/env bash
# Sourced by sweep.sh and the guard buildspec. Provides tf_run, which runs a locking terraform
# subcommand and clears ONE stale state lock if a killed earlier run left it behind.
#
#   tf_run apply -input=false -auto-approve ...
#   tf_run destroy -input=false -auto-approve
#
# A lock is stale when its Created time is at least STALE_LOCK_MIN minutes old (default 120).
# A younger lock is never touched: another run may still be using it, so tf_run fails and prints it.
# Short contention is waited out with -lock-timeout (LOCK_TIMEOUT, default 5m).
# Nothing here has run on AWS (unverified).

STALE_LOCK_MIN="${STALE_LOCK_MIN:-120}"
LOCK_TIMEOUT="${LOCK_TIMEOUT:-5m}"

# Prints the lock ID if the lock in terraform's error text ($1 = file) is stale, else nothing.
tf_stale_lock_id() {
  local file="$1" id created then_s age_min
  id="$(sed -n 's/^ *ID: *//p' "$file" | head -n 1 | tr -d '[:space:]')"
  created="$(sed -n 's/^ *Created: *//p' "$file" | head -n 1)"
  [[ "$id" =~ ^[0-9a-fA-F-]{36}$ ]] || return 0
  then_s="$(date -u -d "${created:0:19} UTC" +%s 2>/dev/null)" || return 0
  age_min=$(( ($(date -u +%s) - then_s) / 60 ))
  [ "$age_min" -ge "$STALE_LOCK_MIN" ] && printf '%s' "$id"
  return 0
}

tf_run() {
  local sub="$1" err rc=0 id
  shift
  err="$(mktemp)"
  terraform "$sub" -lock-timeout="$LOCK_TIMEOUT" "$@" 2>"$err" || rc=$?
  cat "$err" >&2
  if [ "$rc" -ne 0 ] && grep -q 'Error acquiring the state lock' "$err"; then
    id="$(tf_stale_lock_id "$err")"
    if [ -n "$id" ]; then
      printf 'Stale state lock %s (older than %s minutes). Clearing it and retrying once.\n' "$id" "$STALE_LOCK_MIN" >&2
      terraform force-unlock -force "$id" >&2
      rc=0
      terraform "$sub" -lock-timeout="$LOCK_TIMEOUT" "$@" 2>"$err" || rc=$?
      cat "$err" >&2
    else
      printf 'State is locked by a run younger than %s minutes (or the lock could not be read). Not clearing it.\n' "$STALE_LOCK_MIN" >&2
    fi
  fi
  rm -f "$err"
  return "$rc"
}
