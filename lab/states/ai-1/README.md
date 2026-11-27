# AI-1 start state: Put the Model Behind a Gateway

Applied by `lab start` / `lab reset` in file-name order. `.sh` files run with bash and must be idempotent.

Implemented: the files listed below.
- 10-ensure-stub.sh calls ../aid-2/10-ensure-stub.sh. The stub model service (namespace ai-lab, Deployment and Service stub-model,
  label app=stub-model, port 8080, answers /healthz and /v1/answer by request id) lives in aid-2/stub/ (one copy).
- 20-clean.sh runs reset.d/10-remove-ai-1-work.sh at every start, so the module begins with the stub and nothing else.
- reset.d/10-remove-ai-1-work.sh deletes the gateway Deployment and Service, the probe pod, the config maps gateway-conf and
  gateway-policy, the Secret gateway-auth and the NetworkPolicy stub-from-gateway-only in ai-lab, and the folder /workspace/ai-1.
  It never deletes the namespace ai-lab or the stub, because AID-2 to AID-5 use them.

- 30-reference.sh copies ref/version-a.conf and ref/version-b.conf (the two AI-written versions of the rate rule: a is burst=2, b is burst=20) to /workspace/ai-1/ai-versions/, where Step 3 reads them.

Everything else is built by the learner in the module steps: the gateway settings, the gateway and the probe pod, the
NetworkPolicy, the token and its Secret, the size cap and the choice of the rate rule. Nothing is pre-built, so the start state contains none of it.

Still needed: see TODO.md. Nothing here has run on a live cluster.
