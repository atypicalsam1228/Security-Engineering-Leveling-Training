#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the secret-read detection the learner chooses between
# in Step 2 at /workspace/sdr-4/ai-versions/ (version-a.logql matches the intent: get and list on secrets, threshold 1, leaves out
# names that begin with system:; version-b.logql is valid and passes every scenario, but leaves out any name that contains
# system, so it would also hide a person). They sit outside the detections folder, so the harness never reads them. Safe to run again.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
if [ -d /workspace ]; then
  mkdir -p /workspace/sdr-4/ai-versions
  cp "$REF/version-a.logql" /workspace/sdr-4/ai-versions/version-a.logql
  cp "$REF/version-b.logql" /workspace/sdr-4/ai-versions/version-b.logql
  say "AI versions are in /workspace/sdr-4/ai-versions"
fi
