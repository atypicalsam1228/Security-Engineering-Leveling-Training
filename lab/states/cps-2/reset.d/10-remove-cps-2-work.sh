#!/usr/bin/env bash
# Remove what CPS-2 created. Deleting the namespace removes the workload, labels, quota and policy.
set -euo pipefail
# On a cluster where CPS-2 never ran, the Compliance Operator is not installed and these kinds do not exist yet.
if oc get crd scansettingbindings.compliance.openshift.io >/dev/null 2>&1; then
  oc delete scansettingbinding harden-scan -n openshift-compliance --ignore-not-found
  oc delete tailoredprofile harden-baseline -n openshift-compliance --ignore-not-found
fi
oc delete namespace harden-lab --ignore-not-found --wait=true
