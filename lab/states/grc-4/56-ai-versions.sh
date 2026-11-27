#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of admit.py the learner chooses between in Step 3 at
# /workspace/grc-4/ai-versions/, with check_admit.py that tests a pick without a cluster. version-a.py matches the intent:
# a server-side dry run, the record written, and an error exit when the change is denied. version-b.py is valid and records
# the right words, but ends with exit code 0 in every case, so a denied change would not stop the pipeline.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/grc-4/ai-versions
cp "$REF/version-a.py" "$REF/version-b.py" "$REF/check_admit.py" /workspace/grc-4/ai-versions/
say "AI versions are in /workspace/grc-4/ai-versions"
