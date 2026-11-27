#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Starts from a stub with no gateway, so the module works whether or not it ran before:
# the same removal that lab reset runs, applied at every start.
set -euo pipefail
exec bash "$(dirname "$0")/reset.d/10-remove-ai-1-work.sh"
