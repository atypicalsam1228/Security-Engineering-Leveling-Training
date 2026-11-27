#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of kinds.py the learner chooses between in Step 2 at
# /workspace/aid-4/ai-versions/ (kinds-a.py adds ReplicaSets only; kinds-b.py is valid but also adds config maps).
# They are outside the agent folder, so policy.py never imports them until the learner copies one to kinds.py.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/aid-4/ai-versions
cp "$REF/kinds-a.py" /workspace/aid-4/ai-versions/kinds-a.py
cp "$REF/kinds-b.py" /workspace/aid-4/ai-versions/kinds-b.py
say "AI versions are in /workspace/aid-4/ai-versions"
