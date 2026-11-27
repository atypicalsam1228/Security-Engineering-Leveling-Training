#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the root_pods check the learner chooses between in
# Step 5 at /workspace/grc-2/ai-versions/, with fixture.json and check_pick.py that test a pick without a cluster.
# version-a.py matches the intent (a deployment requires non-root on the pod or on every container);
# version-b.py is valid but accepts one container that sets it (any instead of all), so it misses a pod with a sidecar.
# They are outside the module folder's own files, so nothing reads them until the learner copies one.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/grc-2/ai-versions
cp "$REF/version-a.py" "$REF/version-b.py" "$REF/fixture.json" "$REF/check_pick.py" /workspace/grc-2/ai-versions/
say "AI versions are in /workspace/grc-2/ai-versions"
