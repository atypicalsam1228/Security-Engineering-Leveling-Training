#!/usr/bin/env bash
# Removes the learner's request and the AI versions so the start state recreates them, and the config map aid4-ref that an
# earlier version of this module stored. The agent folder and the cluster objects the learner made are left as they are.
set -uo pipefail
. "$(dirname "$0")/../../_common/lib.sh"
rm -rf /workspace/aid-4/intent.txt /workspace/aid-4/ai-versions
oc delete configmap aid4-ref -n ai-lab --ignore-not-found || true
