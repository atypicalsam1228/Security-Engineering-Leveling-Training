#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the pod-exec rule file the learner chooses between in
# Step 1 at /workspace/sdr-5/ai-versions/ (pod-exec-a.json matches the intent: resource pods, subresource exec, verb create, leaves
# out names that begin with system:, threshold 0; pod-exec-b.json is valid and passes the offline check and all three tests,
# but its subresource filter is exec|attach, so it also catches attach). They sit outside the repository clone, so they are
# never committed. Outside the lab shell /workspace does not exist, so nothing is copied. Safe to run again.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
here="$(cd "$(dirname "$0")" && pwd)"
if [ -d /workspace ]; then
  mkdir -p /workspace/sdr-5/ai-versions
  cp "$here/ref/pod-exec-a.json" /workspace/sdr-5/ai-versions/pod-exec-a.json
  cp "$here/ref/pod-exec-b.json" /workspace/sdr-5/ai-versions/pod-exec-b.json
  say "AI versions are in /workspace/sdr-5/ai-versions"
fi
