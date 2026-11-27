#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of shape.py the learner chooses between in Step 1 at
# /workspace/aid-3/ai-versions/ (shape-a.py refuses a count of true; shape-b.py is valid but accepts it, because isinstance
# treats true as a whole number). They are outside the repository folder, so they are never committed.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/aid-3/ai-versions
cp "$REF/shape-a.py" /workspace/aid-3/ai-versions/shape-a.py
cp "$REF/shape-b.py" /workspace/aid-3/ai-versions/shape-b.py
say "AI versions are in /workspace/aid-3/ai-versions"
