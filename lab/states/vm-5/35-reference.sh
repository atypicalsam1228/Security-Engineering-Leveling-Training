#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the last lines of rule_match.py the learner
# chooses between in Step 2 at /workspace/vm-5/ai-versions/ (version-a.py matches the intent; version-b.py is valid
# but a finding exactly as old as the rule's minimum age does not match). The learner adds one to rule_match.py.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/vm-5/ai-versions
cp "$REF/version-a.py" /workspace/vm-5/ai-versions/version-a.py
cp "$REF/version-b.py" /workspace/vm-5/ai-versions/version-b.py
say "AI versions are in /workspace/vm-5/ai-versions"
