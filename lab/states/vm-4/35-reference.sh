#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of tiers.py the learner chooses between in Step 3
# at /workspace/vm-4/ai-versions/ (version-a.py matches the intent; version-b.py is valid but gives P2 to every
# finding in a critical project, not only a serious one). The learner copies one to tiers.py.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/vm-4/ai-versions
cp "$REF/version-a.py" /workspace/vm-4/ai-versions/version-a.py
cp "$REF/version-b.py" /workspace/vm-4/ai-versions/version-b.py
say "AI versions are in /workspace/vm-4/ai-versions"
