# GRC-5 start state: Continuous Control Monitoring Design

Applied by `lab start` / `lab reset` in file-name order. `.sh` files run with bash and must be idempotent;
.yaml/.json files are applied with `oc apply -f`. Files in `reset.d/` run first on `lab reset` only.

Implemented: 10-demo-app.sh (namespaces, Kyverno check), 20-pipelines.sh (OpenShift Pipelines), 30-monitor-access.yaml (service account monitor-reader, read-only Role and binding in demo, volume claim monitor-pvc), 40-kyverno-policies.yaml (Audit policies grc-no-latest-tag, grc-no-privileged, grc-require-owner-label), 45-wait-reports.sh (waits up to about 2 minutes for the first policy reports and prints a message that a wait is expected), 50-kit.sh (stores control-monitor.yaml and measure.py in ConfigMap monitor-kit in build; Steps 4 and 5 extract them with --keys), 55-ai-versions.sh (the two AI-written versions of the compare function the learner chooses between in Step 3, copied from ref/ to /workspace/grc-5/ai-versions/ with check_compare.py, which tests a pick without a cluster: version-a.py treats a removal as drift, version-b.py does not). reset.d removes the CronJob, jobs, config maps, volume, the test role binding and the learner's intent.txt.
Still needed (live cluster or lab build): see TODO.md. `lab start` prints it while TODO.md exists.

Prerequisites: ENG-0 Terminal, Git and Your Lab

Scripts here have not been run on a live cluster or account. Shared helpers: ../_common/lib.sh (sourced by the scripts) and ../_common/demo-app.yaml.
