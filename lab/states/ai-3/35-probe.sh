#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Starts the probe pod the way AI-1 does, only when it is not there already:
# a pod cannot be changed by oc apply, so a probe left by AI-1 must be kept and not applied again.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"

if ! oc get pod probe -n ai-lab >/dev/null 2>&1; then
  oc run probe -n ai-lab --image=registry.access.redhat.com/ubi9/ubi-minimal:9.5 --restart=Never -- sleep infinity >/dev/null
fi
say "probe pod is in place"
