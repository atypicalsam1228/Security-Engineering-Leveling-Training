#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the secret-read search the learner chooses between
# in Step 2 at /workspace/sdr-3/ai-versions/ (version-a.logql matches the intent: get on secrets by lab-user7 only, counts 4;
# version-b.logql is valid but also counts list on secrets, counts 5). They sit outside any repository. Safe to run again.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
if [ -d /workspace ]; then
  mkdir -p /workspace/sdr-3/ai-versions
  cp "$REF/version-a.logql" /workspace/sdr-3/ai-versions/version-a.logql
  cp "$REF/version-b.logql" /workspace/sdr-3/ai-versions/version-b.logql
  say "AI versions are in /workspace/sdr-3/ai-versions"
fi
