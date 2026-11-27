#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Removes everything AI-1 creates and keeps the stub model service, which the other AI
# and AID modules use: the gateway Deployment and Service, the probe pod, the two config maps, the token Secret,
# the NetworkPolicy, and the learner's working folder /workspace/ai-1 (the token and the settings files).
set -euo pipefail
oc delete deployment/model-gateway service/model-gateway pod/probe networkpolicy/stub-from-gateway-only \
  configmap/gateway-conf configmap/gateway-policy secret/gateway-auth \
  -n ai-lab --ignore-not-found --wait=true
rm -rf /workspace/ai-1
