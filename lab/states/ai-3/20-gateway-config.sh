#!/usr/bin/env bash
# NOT YET RUN ON A LIVE CLUSTER. Builds the gateway settings as AI-1 leaves them: the token file /workspace/ai-1/token,
# the Secret gateway-auth, and the config maps gateway-conf (nginx.conf) and gateway-policy (token check, size cap, rate rule).
# Idempotent: an existing token is kept, and everything else is applied again unchanged.
set -euo pipefail
. "$(dirname "$0")/../_common/lib.sh"

ensure_namespace ai-lab
mkdir -p /workspace/ai-1
if [ ! -s /workspace/ai-1/token ]; then
  (umask 077 && python3 -c 'import secrets; print(secrets.token_hex(16))' > /workspace/ai-1/token)
fi
chmod 600 /workspace/ai-1/token

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
chmod 700 "$work"
printf 'map $http_authorization $token_ok {\n  default 0;\n  "Bearer %s" 1;\n}\n' "$(cat /workspace/ai-1/token)" > "$work/auth.conf"
cat > "$work/nginx.conf" <<'CONF'
pid /tmp/nginx.pid;
events {}
http {
  access_log /dev/stdout;
  client_body_temp_path /tmp/body;
  proxy_temp_path /tmp/proxy;
  fastcgi_temp_path /tmp/fcgi;
  uwsgi_temp_path /tmp/uwsgi;
  scgi_temp_path /tmp/scgi;
  limit_req_zone $binary_remote_addr zone=perclient:1m rate=2r/s;
  limit_req_status 429;
  include /etc/gateway-auth/*.conf;
  server {
    listen 8080;
    location = /healthz { return 200 "ok\n"; }
    location /v1/ {
      include /etc/gateway-policy/policy.conf;
      proxy_pass http://stub-model:8080;
    }
  }
}
CONF
cat > "$work/policy.conf" <<'CONF'
if ($token_ok = 0) {
    return 401;
}
client_max_body_size 1k;
limit_req zone=perclient burst=2 nodelay;
CONF

oc create secret generic gateway-auth -n ai-lab --from-file=auth.conf="$work/auth.conf" --dry-run=client -o yaml | oc apply -f - >/dev/null
oc create configmap gateway-conf -n ai-lab --from-file=nginx.conf="$work/nginx.conf" --dry-run=client -o yaml | oc apply -f - >/dev/null
oc create configmap gateway-policy -n ai-lab --from-file=policy.conf="$work/policy.conf" --dry-run=client -o yaml | oc apply -f - >/dev/null
say "gateway token, Secret gateway-auth and config maps gateway-conf and gateway-policy are in place"
