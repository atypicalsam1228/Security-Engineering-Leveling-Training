#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the end of the Falco secret-read rule
# the learner chooses between in Step 4 at /workspace/cps-4/ai-versions/ (version-a.txt matches the intent:
# cat, head or tail reading a file that starts with /etc/sample-api/; version-b.txt is valid but its file test
# is contains, so it also matches other paths that include the name). Outside any repository.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/cps-4/ai-versions
cp "$REF/version-a.txt" /workspace/cps-4/ai-versions/version-a.txt
cp "$REF/version-b.txt" /workspace/cps-4/ai-versions/version-b.txt
say "AI versions are in /workspace/cps-4/ai-versions"
