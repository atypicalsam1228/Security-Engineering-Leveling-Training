#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Removes everything AI-2 creates: the learner's working folder /workspace/ai-2
# (model file, record, key pair, signing password, bundles, loader and the changed copies). The module uses no
# cluster resource, so there is nothing to delete with oc.
set -euo pipefail
rm -rf /workspace/ai-2
