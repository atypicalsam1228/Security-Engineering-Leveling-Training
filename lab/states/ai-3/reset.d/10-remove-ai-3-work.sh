#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Removes what AI-3 changes: the working folder /workspace/ai-3 (scripts, old-token) and
# the gateway token file. With no token file, 20-gateway-config.sh makes a fresh token and Secret, and 40-gateway-ready.sh
# restarts the gateway, so the rotation done in Step 4 is undone. Loki records of earlier runs stay (Loki cannot be emptied here).
set -uo pipefail
rm -rf /workspace/ai-3
rm -f /workspace/ai-1/token
