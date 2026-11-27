#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Removes the learner's working folder of this module so every start begins empty.
# The gateway token file and the cluster objects are left alone here; 20-gateway-config.sh makes them consistent.
set -euo pipefail
rm -rf /workspace/ai-3
