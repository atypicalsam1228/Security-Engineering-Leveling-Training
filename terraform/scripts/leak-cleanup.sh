#!/usr/bin/env bash
# Removes cluster resources the OpenShift installer left in a lab VPC when 'destroy cluster' could not
# (its metadata was lost). Terraform does not know them, so its VPC delete would fail or hang.
#
#   leak-cleanup.sh VPC_ID [BASTION_INSTANCE_ID]
#
# Removes, repeating until nothing is left or LEAK_WAIT_SECONDS (default 900) pass:
#   - instances in the VPC, except the bastion
#   - load balancers in the VPC (elbv2 and classic)
#   - volumes in state "available" and non-default security groups in the VPC that carry the
#     cluster tag kubernetes.io/cluster/<id>, where <id> is read from the VPC's own instances and
#     security groups. Other labs' volumes are never matched.
# Exit: 0 nothing left, 5 something is still left, 2 bad input.
# Nothing here has run on AWS (unverified).
set -euo pipefail

VPC="${1:-}"
BASTION="${2:-none}"
WAIT="${LEAK_WAIT_SECONDS:-900}"
POLL="${LAB_POLL_SECONDS:-15}"

say() { printf '%s\n' "$*"; }
fail() { local code="$1"; shift; printf 'ERROR: %s\n' "$*" >&2; exit "$code"; }

[[ "$VPC" =~ ^vpc-[0-9a-f]+$ ]] || fail 2 "usage: leak-cleanup.sh VPC_ID [BASTION_INSTANCE_ID]"

words() { tr -s '[:space:]' ' ' | sed 's/^ //; s/ $//'; }

instances() {
  aws ec2 describe-instances --filters "Name=vpc-id,Values=$VPC" \
    "Name=instance-state-name,Values=pending,running,stopping,stopped,shutting-down" \
    --query "Reservations[].Instances[?InstanceId!='$BASTION'].InstanceId" --output text 2>/dev/null | words
}
v2_lbs() {
  aws elbv2 describe-load-balancers --query "LoadBalancers[?VpcId=='$VPC'].LoadBalancerArn" --output text 2>/dev/null | words
}
classic_lbs() {
  aws elb describe-load-balancers --query "LoadBalancerDescriptions[?VPCId=='$VPC'].LoadBalancerName" --output text 2>/dev/null | words
}

# Cluster tag keys found on this VPC's instances and security groups.
cluster_tags() {
  {
    aws ec2 describe-instances --filters "Name=vpc-id,Values=$VPC" \
      --query "Reservations[].Instances[].Tags[?starts_with(Key,'kubernetes.io/cluster/')].Key" --output text 2>/dev/null
    aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$VPC" \
      --query "SecurityGroups[].Tags[?starts_with(Key,'kubernetes.io/cluster/')].Key" --output text 2>/dev/null
  } | tr -s '[:space:]' '\n' | sort -u | grep . || true
}

volumes() {
  local tag
  for tag in $TAGS; do
    aws ec2 describe-volumes --filters "Name=status,Values=available" "Name=tag-key,Values=$tag" \
      --query "Volumes[].VolumeId" --output text 2>/dev/null
  done | words
}
groups() {
  local tag
  for tag in $TAGS; do
    aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$VPC" "Name=tag-key,Values=$tag" \
      --query "SecurityGroups[?GroupName!='default'].GroupId" --output text 2>/dev/null
  done | words
}

TAGS="$(cluster_tags | tr '\n' ' ')"

left() {
  printf '%s %s %s %s %s' "$(instances)" "$(v2_lbs)" "$(classic_lbs)" "$(volumes)" "$(groups)" | words
}

remove_once() {
  local x
  x="$(instances)"; [ -z "$x" ] || { say "  terminating instances: $x"; aws ec2 terminate-instances --instance-ids $x >/dev/null 2>&1 || true; }
  for x in $(v2_lbs); do say "  deleting load balancer: $x"; aws elbv2 delete-load-balancer --load-balancer-arn "$x" >/dev/null 2>&1 || true; done
  for x in $(classic_lbs); do say "  deleting classic load balancer: $x"; aws elb delete-load-balancer --load-balancer-name "$x" >/dev/null 2>&1 || true; done
  for x in $(volumes); do say "  deleting volume: $x"; aws ec2 delete-volume --volume-id "$x" >/dev/null 2>&1 || true; done
  # Security groups free up only after their instances and load balancers are gone; later passes retry.
  for x in $(groups); do say "  deleting security group: $x"; aws ec2 delete-security-group --group-id "$x" >/dev/null 2>&1 || true; done
}

START="$(date +%s)"
while true; do
  REMAINING="$(left)"
  if [ -z "$REMAINING" ]; then
    say "No cluster resources left in $VPC."
    exit 0
  fi
  if [ $(( $(date +%s) - START )) -ge "$WAIT" ]; then
    fail 5 "Still in $VPC after $WAIT seconds: $REMAINING. Terraform destroy must not run. Remove these by hand, then run again."
  fi
  say "Cluster resources left in $VPC: $REMAINING"
  remove_once
  sleep "$POLL"
done
