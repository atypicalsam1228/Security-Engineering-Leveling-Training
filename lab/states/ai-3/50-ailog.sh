#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Puts the supplied Loki helper ailog.py (one copy, kept in ../aid-3/) where ship.py and
# counts.py expect it, /workspace/aid-3/ai-tools/, so the module works whether or not AID-3 ran. Then checks that Loki answers.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"
require_env LOKI_URL LOKI_USER LOKI_PASSWORD LOKI_CA_FILE
mkdir -p /workspace/aid-3/ai-tools
cp -f "$(dirname "$0")/../aid-3/ailog.py" /workspace/aid-3/ai-tools/ailog.py
code=$(loki_get -o /dev/null -w '%{http_code}' "$LOKI_URL/loki/api/v1/labels" || true)
[ "$code" = 200 ] || die "Loki did not answer the labels query (HTTP $code)"
say "ailog.py is in /workspace/aid-3/ai-tools and Loki answers"
