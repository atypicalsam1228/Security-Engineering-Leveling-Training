#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Starts from nothing: the same removal that lab reset runs, applied at every start,
# so an earlier run's key pair or model file can never be picked up by mistake.
set -euo pipefail
exec bash "$(dirname "$0")/reset.d/10-remove-ai-2-work.sh"
