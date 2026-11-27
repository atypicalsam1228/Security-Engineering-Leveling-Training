# TODO: start state for AI-3 (Watch the Model Gateway and Respond to Abuse)

The module lists no lab_needs; these are the lab variables and open points of the start state.

+ [done] 1: self-sufficient start: stub, gateway settings, gateway, NetworkPolicy and probe are built here, so AI-1 need not have run.
+ [done] 2: ailog.py is supplied at /workspace/aid-3/ai-tools/ailog.py (copy of ../aid-3/ailog.py), so AID-3 need not have run.
- [lab-build] 3: LOKI_URL, LOKI_CA_FILE, LOKI_USER and LOKI_PASSWORD are exported to the lab shell (50-ailog.sh stops with an error if not).
- [live] 3: Loki answers GET /loki/api/v1/labels with basic authentication and accepts the push of ship.py (labels app, run, status).
- [live] 1: image registry.access.redhat.com/ubi9/nginx-124:1 exists and runs nginx as non-root with a read-only root file system (the module itself says the tag is unconfirmed).
- [live] 1: image registry.access.redhat.com/ubi9/ubi-minimal:9.5 has curl, and curl -K - (settings from standard input) works; 40-gateway-ready.sh and the module probe use it.
- [live] 2: the gateway log line has the status number as the ninth field and the form `" 401 `, which ship.py and the awk in Step 4 read.
- [live] 2: the four log fields of the gateway are present in `oc logs deployment/model-gateway` (access_log goes to /dev/stdout).
- [live] 4: a repeat inside 15 minutes counts the earlier run's records again (same run names, 15 minute window); confirm Step 1 and Step 2 counts on a first run only.
