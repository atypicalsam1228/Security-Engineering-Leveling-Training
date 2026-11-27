#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Stores the policy-check Task (evidence-policy.yaml) in ConfigMap policy-kit in project build.
# It is only stored, never applied; the learner extracts the Task. The two AI versions of admit.py are placed by 56-ai-versions.sh.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
ensure_namespace build
oc create configmap policy-kit -n build --from-file="$(dirname "$0")/kit" --dry-run=client -o yaml | oc apply -f - >/dev/null
say "created ConfigMap policy-kit in build (evidence-policy.yaml)"
