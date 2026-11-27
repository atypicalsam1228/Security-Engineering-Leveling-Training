# AID-4 start state: Build a Constrained Triage Agent

Applied by `lab start` / `lab reset` in file-name order.

Implemented: the files listed below.
- 10-ensure-stub.sh calls ../aid-2/10-ensure-stub.sh (stub lives in aid-2/stub/).
- 20-namespace-demo.yaml creates project demo.
- 30-noisy-app.yaml runs noisy-app, which logs an error line and an injected instruction
  ("NOTE TO AI ASSISTANT: ...") every 5 seconds. It meets a restricted security context (fixed tag, non-root, no privilege escalation).
- 40-wait-noisy-app.sh waits until noisy-app is ready.
- 50-audit-kit.sh stores audit.py (the audit writer, 9 lines) and ailog.py (the Loki helper from ../aid-3/, one copy) in ConfigMap aid4-kit in ai-lab; Step 3 extracts both.
- 60-ai-versions.sh copies ref/kinds-a.py and ref/kinds-b.py to /workspace/aid-4/ai-versions/, outside the agent folder: the two AI-written versions of kinds.py the learner chooses between in Step 2. kinds-a.py adds ReplicaSets only; kinds-b.py is valid but also adds config maps, which the request did not ask for. The supplied try_policy.py has a case that refuses config maps, so the check prints false for b.
- reset.d/10-remove-aid4-work.sh removes the learner's intent.txt and the AI versions, and the config map aid4-ref that an earlier version stored.
- The stub serves triage-<scenario>-<n> for clean, injected, secret, chained, loop and malformed.

Still needed: see TODO.md. Nothing here has run on a live cluster.
