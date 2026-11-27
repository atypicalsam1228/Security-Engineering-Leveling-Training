#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the cloud policy the learner chooses between
# in Step 5 at /workspace/cps-3/ai-versions/ (version-a.json matches the intent: read files in the folder reports
# of the bucket report-app-data only; version-b.json is valid but its resource also matches other names that start
# with reports). They are outside any repository, so they are never committed.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/cps-3/ai-versions
cp "$REF/version-a.json" /workspace/cps-3/ai-versions/version-a.json
cp "$REF/version-b.json" /workspace/cps-3/ai-versions/version-b.json
say "AI versions are in /workspace/cps-3/ai-versions"
