#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Restarts the gateway only when its settings changed (nginx reads them at start),
# waits for the gateway and the probe pod, then checks one good and one refused request. Nothing secret is printed.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"

want=$( { oc get configmap gateway-conf gateway-policy -n ai-lab -o json | jq -S '[.items[] | .data]'
          oc get secret gateway-auth -n ai-lab -o json | jq -S '.data'; } | sha256sum | cut -d' ' -f1)
have=$(oc get deployment model-gateway -n ai-lab -o jsonpath='{.spec.template.metadata.annotations.gateway-settings-sha256}' 2>/dev/null || true)
if [ "$want" != "$have" ]; then
  oc patch deployment model-gateway -n ai-lab --type merge -p "{\"spec\":{\"template\":{\"metadata\":{\"annotations\":{\"gateway-settings-sha256\":\"$want\"}}}}}" >/dev/null
fi
oc rollout status deployment/model-gateway -n ai-lab --timeout=180s
oc wait --for=condition=Ready pod/probe -n ai-lab --timeout=180s >/dev/null

gw=http://model-gateway.ai-lab.svc:8080
good=$(printf 'header = "Authorization: Bearer %s"\n' "$(cat /workspace/ai-1/token)" |
  oc exec -i -n ai-lab probe -- curl -s -m 5 -o /dev/null -w '%{http_code}' -K - -d '{"request_id":"summary-ok","input":"hello"}' "$gw/v1/answer" || true)
bad=$(oc exec -n ai-lab probe -- curl -s -m 5 -o /dev/null -w '%{http_code}' -d '{"request_id":"summary-ok","input":"hello"}' "$gw/v1/answer" || true)
[ "$good" = 200 ] || die "a request with the token got $good from the gateway, not 200"
[ "$bad" = 401 ] || die "a request without the token got $bad from the gateway, not 401"
say "gateway answers 200 with the token and 401 without it"
