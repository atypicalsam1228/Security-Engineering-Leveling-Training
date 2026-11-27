# CPS-4 start state: Secure a Workload End to End

Applied by `lab start` / `lab reset` in file-name order. `.sh` files run with bash and must be idempotent;
.yaml/.json files are applied with `oc apply -f`. Files in `reset.d/` run first on `lab reset` only.

Implemented: 10-secure-lab.sh (namespace secure-lab; insecure Deployment and Service sample-api with a plain-text DB_PASSWORD value, default service account, no security context; callers api-client and stranger), 05-etcd-encryption-start.sh (turns encryption on first without waiting, with a message that a long wait is expected), 20-etcd-encryption.sh (waits for it, and turns it on if still off; aesgcm), 30-preflight-falco.sh (read-only check that Falco and the falco-custom-rules config map exist), 40-kit.sh (stores default-deny.yaml in ConfigMap secure-lab-kit, which Step 3 extracts; the old reference answer is gone). 45-ai-versions.sh (the two AI-written versions of the end of the Falco secret-read rule the learner chooses between in Step 4, copied from ref/version-a.txt and ref/version-b.txt to /workspace/cps-4/ai-versions/; version-a uses startswith /etc/sample-api/, version-b uses contains sample-api, which also matches other paths). reset.d deletes the namespace and both secure-lab rules keys.
Still needed (live cluster or lab build): see TODO.md. `lab start` prints it while TODO.md exists.

Prerequisites: none (runs alone). AWS calls in the module are read-only (sts, ec2 describe-volumes, kms describe-key).

Scripts here have not been run on a live cluster or account. Shared helpers: ../_common/lib.sh (sourced by the scripts).
