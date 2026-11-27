#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the compare function the learner chooses between in
# Step 3 at /workspace/grc-5/ai-versions/, with check_compare.py that tests a pick without a cluster. version-a.py matches
# the intent: added, removed or changed is drift. version-b.py is valid and right for additions and changes, but a removal
# alone does not make drift true.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/grc-5/ai-versions
cp "$REF/version-a.py" "$REF/version-b.py" "$REF/check_compare.py" /workspace/grc-5/ai-versions/
say "AI versions are in /workspace/grc-5/ai-versions"
