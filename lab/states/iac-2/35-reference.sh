#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the two AI-written versions of the role rule the learner chooses between
# in Step 2 at /workspace/iac-2/ai-versions/ (version-a.tf matches the intent: get and list on pods only;
# version-b.tf is valid but also allows secrets). They are outside the repository folder, so they are never
# committed and terraform never reads them.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
REF="$(cd "$(dirname "$0")" && pwd)/ref"
mkdir -p /workspace/iac-2/ai-versions
cp "$REF/version-a.tf" /workspace/iac-2/ai-versions/version-a.tf
cp "$REF/version-b.tf" /workspace/iac-2/ai-versions/version-b.tf
say "AI versions are in /workspace/iac-2/ai-versions"
