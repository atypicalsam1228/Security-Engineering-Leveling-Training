#!/usr/bin/env bash
# Remove everything CPS-5 creates: policies, the extra permission, the project template and its setting, and the gr-* namespaces.
set -euo pipefail
# Switch the project template off first and check it took: the API server may still be restarting from the last
# change, and a failed patch left unnoticed would leave new projects pointing at a template that is deleted below.
for _ in $(seq 1 30); do
  oc patch project.config.openshift.io cluster --type=merge -p '{"spec":{"projectRequestTemplate":null}}' >/dev/null 2>&1 || true
  [ -z "$(oc get project.config.openshift.io cluster -o jsonpath='{.spec.projectRequestTemplate.name}' 2>/dev/null)" ] && break
  sleep 10
done
oc delete template guardrail-project-request -n openshift-config --ignore-not-found
oc delete clusterpolicy gr-generate-deny gr-generate-quota gr-mutate-safe-defaults gr-validate-host-access gr-validate-images --ignore-not-found
oc delete clusterrole gr-kyverno-generate --ignore-not-found
for ns in $(oc get namespaces -o name | grep '^namespace/gr-' | cut -d/ -f2); do
  oc delete namespace "$ns" --ignore-not-found --wait=false
done
oc delete namespace guardrails-lab --ignore-not-found --wait=true

# Switching the template off restarts the API server, and until it is back a new project still tries the deleted
# template. Wait until a project can be made again, so the module's first block does not start in that gap.
for _ in $(seq 1 60); do
  if oc new-project gr-wait-probe >/dev/null 2>&1; then
    oc delete project gr-wait-probe --ignore-not-found --wait=true >/dev/null 2>&1 || true
    break
  fi
  sleep 10
done
