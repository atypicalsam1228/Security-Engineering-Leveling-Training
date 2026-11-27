#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Copies latency.py and netpol.yaml (the network policies both designs share) to $HOME/arc. The learner writes mesh.yaml and the two design files; cases.json is pasted. harness.py is not supplied: kit/ai-versions/ holds the two AI-written versions the learner chooses between (version-a.py matches the intent; version-b.py is valid but counts a probe that did not complete as a refusal, 403), and kit/fake-oc/oc is an oc that always fails, used by the check.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
mkdir -p "$HOME/arc"
cp "$(dirname "$0")/kit/latency.py" "$HOME/arc/latency.py"
cp "$(dirname "$0")/kit/netpol.yaml" "$HOME/arc/netpol.yaml"
mkdir -p "$HOME/arc/ai-versions" "$HOME/arc/fake-oc"
cp "$(dirname "$0")/kit/ai-versions/version-a.py" "$(dirname "$0")/kit/ai-versions/version-b.py" "$HOME/arc/ai-versions/"
cp "$(dirname "$0")/kit/fake-oc/oc" "$HOME/arc/fake-oc/oc"
chmod +x "$HOME/arc/fake-oc/oc"
say "latency.py, netpol.yaml, ai-versions/ and fake-oc/ are in $HOME/arc"
