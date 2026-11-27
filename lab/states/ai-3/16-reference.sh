#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the decision line the learner chooses between
# in Step 3 at /workspace/ai-3/ai-versions/ (version-a matches the intent; version-b is valid but alerts at exactly the limit, one request earlier than the intent says).
# They are outside anything the module deploys, and the module reads them only when the learner picks one.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/ai-3/ai-versions
cp "$REF/version-a.txt" /workspace/ai-3/ai-versions/version-a.txt
cp "$REF/version-b.txt" /workspace/ai-3/ai-versions/version-b.txt
say "AI versions are in /workspace/ai-3/ai-versions"
