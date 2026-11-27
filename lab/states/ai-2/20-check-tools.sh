#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Idempotent, changes nothing: confirms the tools the module uses are in lab shell
# and that /workspace is writable, so a missing tool shows here and not in the middle of Step 2.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"

for tool in cosign jq openssl python3 curl; do
  command -v "$tool" >/dev/null 2>&1 || die "$tool is not in lab shell (the module needs it)"
done
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 7) else 1)' || die "python3 is older than 3.7 (the loader uses subprocess capture_output)"
[ -w /workspace ] || die "/workspace is not writable"
say "cosign, jq, openssl, python3 and curl are present; /workspace is writable"
