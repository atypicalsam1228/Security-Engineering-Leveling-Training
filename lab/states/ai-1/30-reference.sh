#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the rate rule the learner chooses between
# in Step 3 at /workspace/ai-1/ai-versions/ (version-a matches the intent; version-b is valid but allows a burst of 20, so ten fast requests are all served).
# They are outside anything the module deploys, and the module reads them only when the learner picks one.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/ai-1/ai-versions
cp "$REF/version-a.conf" /workspace/ai-1/ai-versions/version-a.conf
cp "$REF/version-b.conf" /workspace/ai-1/ai-versions/version-b.conf
say "AI versions are in /workspace/ai-1/ai-versions"
