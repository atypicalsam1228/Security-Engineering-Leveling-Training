#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Copies the supplied kit to $HOME/arc, including ai-versions/ (version-a.py matches the intent;
# version-b.py is valid and passes the review gate but records a request as allowed unless the cluster said it denied it)
# and fake-oc/oc (an oc that always fails, used by the check). measure.py is not supplied: the learner picks a version.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
mkdir -p "$HOME/arc/results"
cp -r "$(dirname "$0")/kit/." "$HOME/arc/"
rm -f "$HOME/arc/results/"*.json
chmod +x "$HOME/arc/fake-oc/oc"
oc delete clusterpolicy arc-baseline --ignore-not-found
say "kit copied to $HOME/arc; arc-measure has no policy (condition: none)"
