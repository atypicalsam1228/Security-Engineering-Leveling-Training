#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the role object of the playbook the learner chooses
# between in Step 1 at /workspace/iac-3/ai-versions/ (version-a.txt matches the intent: get, list and watch on configmaps,
# pods and services only; version-b.txt is valid and passes the syntax check and ansible-lint but also allows secrets).
# They are outside the ansible folder, so ansible never reads them. Same a and b meaning as IAC-2.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/iac-3/ai-versions
cp "$REF/version-a.txt" /workspace/iac-3/ai-versions/version-a.txt
cp "$REF/version-b.txt" /workspace/iac-3/ai-versions/version-b.txt
say "AI versions are in /workspace/iac-3/ai-versions"
