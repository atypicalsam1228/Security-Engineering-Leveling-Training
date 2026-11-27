#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the sort rule the learner chooses between
# in Step 2 at /workspace/vm-3/ai-versions/ (version-a.py matches the intent: severity, then highest score, then a
# finding with a fix first, then CVE ID; version-b.py is valid but sorts a finding with no fix ahead of one with a fix).
# They are outside the clone folders, and the learner copies one to ranking_rule.py.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/vm-3/ai-versions
cp "$REF/version-a.py" /workspace/vm-3/ai-versions/version-a.py
cp "$REF/version-b.py" /workspace/vm-3/ai-versions/version-b.py
say "AI versions are in /workspace/vm-3/ai-versions"
