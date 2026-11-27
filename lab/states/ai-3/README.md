# AI-3 start state: Watch the Model Gateway and Respond to Abuse

Applied by `lab start` / `lab reset` in file-name order. `.sh` files run with bash and must be idempotent;
.yaml files are applied with `oc apply -f`. Files in `reset.d/` run first on `lab reset` only.

Implemented: the items below.
- 10-ensure-stub.sh calls ../aid-2/10-ensure-stub.sh (the stub model service in ai-lab, one copy of the code).
- 15-clean-work.sh deletes the learner's folder /workspace/ai-3 at every start.
- 20-gateway-config.sh makes the gateway as AI-1 leaves it: the token file /workspace/ai-1/token (kept if it exists), the Secret gateway-auth, the config map gateway-conf (nginx.conf with the rate zone perclient) and the config map gateway-policy (token check, size cap 1k, rate rule burst=2 nodelay).
- 30-gateway.yaml applies the model-gateway Deployment and Service, and the NetworkPolicy stub-from-gateway-only in ai-lab.
- 35-probe.sh starts the pod probe the way AI-1 does, only when it is not there already (a pod cannot be changed by oc apply).
- 40-gateway-ready.sh restarts the gateway only when its settings changed, waits for the gateway and the probe, and checks 200 with the token and 401 without it.
- 50-ailog.sh copies the supplied ailog.py (../aid-3/ailog.py) to /workspace/aid-3/ai-tools/ailog.py, where ship.py and counts.py read it, and checks that Loki answers (LOKI_URL, LOKI_CA_FILE, LOKI_USER, LOKI_PASSWORD).
- 16-reference.sh copies ref/version-a.txt and ref/version-b.txt (the two AI-written versions of the decision line: a is count > THRESHOLD, b is count >= THRESHOLD) to /workspace/ai-3/ai-versions/, where Step 3 reads them.
- reset.d/10-remove-ai-3-work.sh deletes /workspace/ai-3 and the token file, so a reset gives a fresh token and undoes the Step 4 rotation.

The start state works whether or not AI-1, AID-2 or AID-3 ran, and does not need their files. It does not create ship.py, counts.py, detect.py, intent.txt, runbook.md or old-token: the module has the learner save those.

Not run on a live cluster. Loki records of earlier runs (normal-1, abuse-1 and the Step 5 runs) are not removed by a reset; counts use a 15 minute window, so a repeat inside 15 minutes counts the earlier records too.
