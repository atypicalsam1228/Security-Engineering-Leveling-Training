#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the end of the CronJob the learner chooses between
# in Step 5 at /workspace/grc-3/ai-versions/ (outside the evidence-work folder and the repository, so nothing reads
# them until the learner copies one). version-a.txt matches the intent: it fetches collect_evidence.py from main with
# curl -sf and runs it only if the download worked. version-b.txt is valid YAML that the cluster accepts, but uses
# curl -s without -f, so a web error page is saved and run as if it were the collector.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/grc-3/ai-versions
cp "$REF/version-a.txt" "$REF/version-b.txt" /workspace/grc-3/ai-versions/
say "AI versions are in /workspace/grc-3/ai-versions"
