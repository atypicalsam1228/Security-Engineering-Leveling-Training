#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Copies the supplied files into the learner's module folder /workspace/cps-5:
# kyverno-rbac.yaml (Step 3, read and apply), check-registry.py and check-intent.py (Step 4, local checks of the registry rule)
# and ai-versions/ (Step 4: the two AI-written versions of the registry pattern the learner chooses between; version-a.txt
# admits only names that start with an approved registry, version-b.txt is valid and passes check-registry.py but admits any
# name that contains an approved registry anywhere).
# It never touches validate-images.yaml or any other file the learner makes, so running lab start again keeps their work.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
here="$(dirname "$0")/kit"
mkdir -p /workspace/cps-5/ai-versions
cp "$here/kyverno-rbac.yaml" "$here/check-registry.py" "$here/check-intent.py" /workspace/cps-5/
cp "$here/ai-versions/version-a.txt" "$here/ai-versions/version-b.txt" /workspace/cps-5/ai-versions/
python3 "$here/check-registry.py" "$here/validate-images-answer.tpl" >/dev/null ||
  die "the reference registry rule does not pass its own check"
python3 "$here/check-intent.py" "$here/validate-images-answer.tpl" >/dev/null ||
  die "the reference registry rule does not pass the intent check"
say "kyverno-rbac.yaml, check-registry.py, check-intent.py and ai-versions/ are in /workspace/cps-5"
