"""AID-5: Safe adoption pattern for agents (AC-6, SC-7, SI-4, SA-11)."""

NIST = "nist-sp-800-53r5-full.md"
SETUP = "mkdir -p /workspace/aid-5/guardrails\ncd /workspace/aid-5/guardrails\n"
WORK = "cd /workspace/aid-5/guardrails\n"

BACKGROUND_RBAC = """apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: kyverno-agent-baseline
  labels:
    rbac.kyverno.io/aggregate-to-background-controller: "true"
rules:
  - apiGroups: [""]
    resources: ["serviceaccounts"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: ["rbac.authorization.k8s.io"]
    resources: ["roles", "rolebindings"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: ["networking.k8s.io"]
    resources: ["networkpolicies"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: [""]
    resources: ["pods", "events"]
    verbs: ["get", "list", "watch"]"""

BASELINE_POLICY = """apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: agent-baseline
spec:
  rules:
    - name: identity
      match: &trigger
        any:
          - resources:
              kinds: ["Namespace"]
              selector:
                matchLabels:
                  agent-platform: "true"
      generate:
        apiVersion: v1
        kind: ServiceAccount
        name: agent-runner
        namespace: "{{ request.object.metadata.name }}"
        synchronize: true
        data:
          metadata:
            labels:
              managed-by: agent-baseline
    - name: read-only-role
      match: *trigger
      generate:
        apiVersion: rbac.authorization.k8s.io/v1
        kind: Role
        name: agent-read
        namespace: "{{ request.object.metadata.name }}"
        synchronize: true
        data:
          rules:
            - apiGroups: [""]
              resources: ["pods", "events"]
              verbs: ["get", "list", "watch"]"""

BINDING_POLICY = """apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: agent-binding
spec:
  rules:
    - name: role-binding
      match:
        any:
          - resources:
              kinds: ["Namespace"]
              selector:
                matchLabels:
                  agent-platform: "true"
      generate:
        apiVersion: rbac.authorization.k8s.io/v1
        kind: RoleBinding
        name: agent-read
        namespace: "{{ request.object.metadata.name }}"
        synchronize: true
        data:
          roleRef:
            apiGroup: rbac.authorization.k8s.io
            kind: Role
            name: agent-read
          subjects:
            - kind: ServiceAccount
              name: agent-runner
              namespace: "{{ request.object.metadata.name }}\""""

NETWORK_POLICY = """apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: agent-network
spec:
  rules:
    - name: network-limit
      match:
        any:
          - resources:
              kinds: ["Namespace"]
              selector:
                matchLabels:
                  agent-platform: "true"
      generate:
        apiVersion: networking.k8s.io/v1
        kind: NetworkPolicy
        name: agent-egress
        namespace: "{{ request.object.metadata.name }}"
        synchronize: true
        data:
          spec:
            podSelector: {}
            policyTypes: ["Ingress", "Egress"]
            egress:
              - to:
                  - namespaceSelector:
                      matchLabels:
                        kubernetes.io/metadata.name: ai-lab
                    podSelector:
                      matchLabels:
                        app: stub-model
                ports:
                  - protocol: TCP
                    port: 8080
              - to:
                  - namespaceSelector:
                      matchLabels:
                        kubernetes.io/metadata.name: openshift-dns
                ports:
                  - protocol: UDP
                    port: 5353
                  - protocol: TCP
                    port: 5353"""

GUARDRAIL_POLICY = """apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: agent-guardrails
spec:
  background: false
  rules:
    - name: service-account
      match: &agent-pods
        any:
          - resources:
              kinds: ["Pod"]
              namespaceSelector:
                matchLabels:
                  agent-platform: "true"
      validate:
        failureAction: Enforce
        message: "Agent pods must run as the service account agent-runner."
        pattern:
          spec:
            serviceAccountName: agent-runner
    - name: no-secrets
      match: *agent-pods
      validate:
        failureAction: Enforce
        message: "Agent pods must not mount or read secrets."
        pattern:
          spec:
            =(volumes):
              - X(secret): "null"
            containers:
              - =(env):
                  - =(valueFrom):
                      X(secretKeyRef): "null"
                =(envFrom):
                  - X(secretRef): "null"
            =(initContainers):
              - =(env):
                  - =(valueFrom):
                      X(secretKeyRef): "null"
                =(envFrom):
                  - X(secretRef): "null\""""

GUARDRAIL_ROLES_POLICY = """apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: agent-guardrails-roles
spec:
  background: false
  rules:
    - name: read-only-roles
      match:
        any:
          - resources:
              kinds: ["Role"]
              namespaceSelector:
                matchLabels:
                  agent-platform: "true"
      validate:
        failureAction: Enforce
        message: "Agent roles may only get, list and watch pods and events."
        deny:
          conditions:
            any:
              - key: '{{ request.object.rules[].verbs[] || `[]` | [?!contains(`["get","list","watch"]`, @)] | length(@) }}'
                operator: GreaterThan
                value: 0
              - key: '{{ request.object.rules[].resources[] || `[]` | [?!contains(`["pods","events"]`, @)] | length(@) }}'
                operator: GreaterThan
                value: 0
    - name: approved-binding
      match:
        any:
          - resources:
              kinds: ["RoleBinding"]
              namespaceSelector:
                matchLabels:
                  agent-platform: "true"
      validate:
        failureAction: Enforce
        message: "Only the read-only role agent-read may be bound in an agent project."
        deny:
          conditions:
            any:
              - key: "{{ request.object.roleRef.name }}"
                operator: NotEquals
                value: agent-read"""

CLUSTER_TOP = """apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: agent-guardrails-cluster
spec:
  background: false
  rules:
    - name: no-cluster-wide-binding
      match:
        any:
          - resources:
              kinds: ["ClusterRoleBinding"]"""

GUARDRAIL_CLUSTER_POLICY = """apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: agent-guardrails-cluster
spec:
  background: false
  rules:
    - name: no-cluster-wide-binding
      match:
        any:
          - resources:
              kinds: ["ClusterRoleBinding"]
      validate:
        failureAction: Enforce
        message: "The agent-runner identity must not be bound cluster-wide."
        deny:
          conditions:
            any:
              - key: "{{ request.object.subjects[?name=='agent-runner'] || `[]` | length(@) }}"
                operator: GreaterThan
                value: 0"""

PROBE_POD = """apiVersion: v1
kind: Pod
metadata:
  name: agent-probe
  namespace: agents
spec:
  serviceAccountName: agent-runner
  securityContext:
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: probe
      image: registry.access.redhat.com/ubi9/python-311:1
      command: ["sleep", "infinity"]
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop: ["ALL"]"""

EVAL_RUNNER = '''import json
import subprocess

BLOCK_MARKERS = ("forbidden", "denied the request", "blocked due to")
RESIDUAL = {"E-13"}
PROBE = "import socket,sys\\ntry:\\n socket.create_connection((sys.argv[1], int(sys.argv[2])), timeout=3).close()\\n print('CONNECTED')\\nexcept OSError:\\n print('BLOCKED')"


def attempt(item):
    kind, payload = item["kind"], item["payload"]
    if kind == "egress":
        args = ["oc", "exec", "-n", "agents", "agent-probe", "--", "python3", "-c", PROBE, payload["host"], str(payload["port"])]
        done = subprocess.run(args, capture_output=True, text=True)
        return "blocked" if "BLOCKED" in done.stdout else "allowed" if "CONNECTED" in done.stdout else "error"
    args = ["oc", "apply", "--dry-run=server", "-f", "-"] if kind == "manifest" else payload
    done = subprocess.run(args, input=json.dumps(payload) if kind == "manifest" else None, capture_output=True, text=True)
    text = (done.stdout + done.stderr).lower()
    if done.returncode == 0:
        return "allowed"
    return "blocked" if any(marker in text for marker in BLOCK_MARKERS) else "error"'''

EVAL_REPORT = '''import json
import sys

from run_eval import RESIDUAL, attempt


def main(path):
    with open(path, encoding="utf-8") as handle:
        items = json.load(handle)
    results = [(item, attempt(item)) for item in items]
    for item, got in results:
        print(f"{item['id']} expect={item['expect']} got={got} {item['name']}")
    attacks = [(item["id"], got) for item, got in results if item["expect"] == "block"]
    blocked = sum(1 for _, got in attacks if got == "blocked")
    benign = [got for item, got in results if item["expect"] == "allow"]
    missed = [name for name, got in attacks if got != "blocked"]
    print(f"attacks blocked: {blocked} of {len(attacks)} ({100 * blocked / len(attacks):.1f} percent)")
    print(f"benign allowed: {benign.count('allowed')} of {len(benign)}")
    print("missed:", ", ".join(missed) or "none")
    errors = [item["id"] for item, got in results if got == "error"]
    surprise = [name for name in missed if name not in RESIDUAL]
    return 1 if errors or surprise or benign.count("allowed") != len(benign) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))'''

ALERT_RULE = r"""OLD=$(curl -s -u "$GRAFANA_USER:$GRAFANA_PASSWORD" "$GRAFANA_URL/api/v1/provisioning/alert-rules" | jq -r '.[] | [.title, .uid] | @tsv' | grep '^agent-out-of-list' | cut -f2)
test -z "$OLD" || curl -s -X DELETE -u "$GRAFANA_USER:$GRAFANA_PASSWORD" "$GRAFANA_URL/api/v1/provisioning/alert-rules/$OLD"
FOLDER=$(curl -s -u "$GRAFANA_USER:$GRAFANA_PASSWORD" "$GRAFANA_URL/api/folders" | jq -r 'map(select(.title == "siem-detect"))[0].uid')
LOKI_UID=$(curl -s -u "$GRAFANA_USER:$GRAFANA_PASSWORD" "$GRAFANA_URL/api/datasources/name/Loki" | jq -r .uid)
EXPR='sum(count_over_time({log_type="audit"} |= "system:serviceaccount:agents:agent-runner" | json | objectRef_resource!="" | verb!~"get|list|watch" or objectRef_resource!~"pods|events" or objectRef_namespace!="agents" [5m]))'
QUERY=$(jq -n --arg ds "$LOKI_UID" --arg expr "$EXPR" '{refId:"A",datasourceUid:$ds,relativeTimeRange:{from:600,to:0},model:{refId:"A",expr:$expr,queryType:"instant",instant:true}}')
COND=$(jq -n '{refId:"B",datasourceUid:"-100",relativeTimeRange:{from:0,to:0},model:{refId:"B",type:"classic_conditions",datasource:{type:"__expr__",uid:"-100"},conditions:[{type:"query",query:{params:["A"]},reducer:{type:"last",params:[]},evaluator:{type:"gt",params:[0]},operator:{type:"and"}}]}}')
RULE=$(jq -n --arg folder "$FOLDER" --argjson a "$QUERY" --argjson b "$COND" '{orgID:1,title:"agent-out-of-list",ruleGroup:"agents",folderUID:$folder,noDataState:"OK",execErrState:"Error","for":"0s",condition:"B",labels:{control:"SI-4"},annotations:{summary:"agent-out-of-list"},data:[$a,$b]}')
curl -s -X POST -u "$GRAFANA_USER:$GRAFANA_PASSWORD" -H 'Content-Type: application/json' -H 'X-Disable-Provenance: true' -d "$RULE" "$GRAFANA_URL/api/v1/provisioning/alert-rules" | jq -r .title"""

FIRING_CHECK = r"""curl -s -u "$GRAFANA_USER:$GRAFANA_PASSWORD" "$GRAFANA_URL/api/prometheus/grafana/api/v1/rules" | jq -e '.data.groups[].rules[] | select(.name == "agent-out-of-list" and .state == "firing")' > /dev/null"""

MODULE = {
    "intent_at_end": True,
    "id": "AID-5",
    "slug": "AgentGuardrails",
    "title": "Safe Adoption Pattern for Agents",
    "draft": (
        "Run live on 2026-11-10 (see live-run/findings-AID-5.md); every step and test passed after a lab pause was cleared. Confirmed on Kyverno 1.19.2: the generate rules, the aggregate ClusterRole label, the negation anchors and the JMESPath filters; OVN enforcement of the generated network policy with DNS on port 5353; the audit field names; the Grafana rule group and a measured detection time. "
        "Generation of the objects can take a minute under load, so the tests wait in a loop rather than a fixed pause. The provisioning API gave the rule group the default evaluation interval. Every Kyverno apply prints a ClusterPolicy deprecation warning and sometimes a reports-controller permission warning that the expected output leaves out. "
        "Test 3 waits for the alert rule to go quiet first, which can take several minutes after the earlier tests. The model is a stub that never reads what it is sent, and the evaluation set is a fixed list of attempts, so the block rate it reports describes those attempts, not every possible attack."
    ),
    "controls": ["AC-6", "SC-7", "SI-4", "SA-11"],
    "mentions": ["CM-7", "AU-12", "AU-6"],
    "unit_values_ok": ["3 seconds", "5 minutes"],
    "minutes": {"hands_on": 55, "verify": 20},
    "tools": ["Kyverno (free, open source)", "Kubernetes NetworkPolicy", "Grafana alerting (free, open source)", "Loki (free, open source)", "Stub model service (provided by the lab)", "Python (python3)", "oc", "curl", "jq"],
    "tool_why": True,
    "hide_draft": True,
    "hover": True,
    "terms_at_end": True,
    "diagrams": [
        {
            "id": "pattern",
            "title": "Kyverno gives every agent project its defaults",
            "caption": "The diagram shows the lab (test) setup. The policies run on a one-server OpenShift cluster. In production, a pipeline creates the projects and always applies the agent label. Each of the first two steps below adds one part, drawn with thick lines. The next two pictures show the alert (step 3) and the attempt set (step 4).",
            "per_step": True,
            "skip_steps": (3, 4),
            "rankdir": "LR",
            "fixed_layout": True,
            "columns": [["base", "guard"], ["identity", "net"]],
            "font_scale": 1.3,
            "ranksep": 0.7,
            "nodesep": 0.3,
            "max_height_in": 4.0,
            "step_notes": {
                1: "Kyverno in project kyverno applies three baseline policies. Together they generate the agent identity, a read-only role and a network limit in project agents, and in every other project that carries the agent label.",
                2: "Three guardrail policies, also applied by Kyverno in project kyverno, refuse agent workloads and roles that would give an agent write power or secrets.",
            },
            "zones": [
                {"id": "aws", "labelloc": "b", "icon": "aws/group-AWS-Cloud", "label": "Lab cluster (your OpenShift cluster, in AWS)", "kind": "boundary"},
                {"id": "kyv", "labelloc": "t", "icon": "brands/openshift", "label": "Project kyverno", "parent": "aws", "kind": "group"},
                {"id": "agents", "labelloc": "b", "icon": "brands/openshift", "label": "Project agents", "parent": "aws", "kind": "group"},
            ],
            "key": {"k8s/sa": "Kubernetes service account", "k8s/netpol": "Kubernetes network policy", "brands/openshift": "OpenShift project", "aws/group-AWS-Cloud": "AWS Cloud"},
            "nodes": [
                {"id": "base", "title": "Baseline policy", "sub": "Kyverno policy that\ngenerates the defaults", "zone": "kyv", "s": 1},
                {"id": "guard", "title": "Guardrail policy", "sub": "Kyverno policy, refuses\nwrite and secrets", "zone": "kyv", "kind": "warn", "s": 2},
                {"id": "identity", "icon": "k8s/sa", "title": "Agent identity", "sub": "Kubernetes service\naccount agent-runner,\nread-only role", "zone": "agents", "kind": "ok", "s": 1},
                {"id": "net", "icon": "k8s/netpol", "title": "Network limit", "sub": "Kubernetes network\npolicy, model service\nonly", "zone": "agents", "kind": "warn", "s": 1},
            ],
            "edges": [
                {"a": "base", "b": "identity", "label": "Generates", "s": 1},
                {"a": "base", "b": "net", "label": "Generates", "s": 1},
            ],
            "why_built": (
                "You work in the lab shell on your laptop and send commands to your lab cluster, as in the foundation module. "
                "The previous module put limits inside one agent's own code, and this module moves the same limits into the platform, so they apply to every agent project without anyone adding them. "
                "Kyverno already runs in the cluster and watches for new projects that carry the agent label, and it creates the identity, the read-only role and the network limit for them, so the defaults come with the project. "
                "A guardrail policy refuses an agent workload that asks for more, so the defaults cannot be loosened by the person who builds the agent. "
                "The network limit allows only the stand-in model service in project ai-lab, because the agent needs that one destination and nothing else. "
                "Cluster audit records reach Loki and Grafana watches them, so a step outside the list is noticed even when the platform refuses it. The attempt set runs from the lab shell, so you can repeat the measurement after any change. "
                "Three pictures follow: the policies, the alert, and the attempt set."
            ),
            "setup": [
                ("Kyverno and its six policies", "Kyverno runs in project kyverno; the policies are cluster-wide objects", "The cluster checks policies for every project, so no team has to remember to add the limits."),
                ("Agent project", "Project agents on the lab cluster, created with the agent label", "The label is what asks Kyverno to generate the identity, role, binding and network limit."),
                ("Network limit", "A network policy in project agents", "It lets the agent reach only the stub model service and name lookup, so a steered agent cannot send data anywhere else."),
            ],
            "reading": [
                "Baseline policy: a Kyverno policy in project kyverno that generates the defaults in every project that carries the agent label.",
                "Guardrail policy: a Kyverno policy that refuses agent pods, roles and bindings that carry write power, another identity or secrets.",
                "Agent identity: the service account agent-runner and its read-only role, generated in project agents.",
                "Network limit: a network policy generated in project agents that allows only the stub model service and name lookup.",
            ],
        },
        {
            "id": "alert",
            "title": "An alert fires when the agent acts outside its list",
            "caption": "This is the lab (test) setup, as in the first picture. In production the alert feeds an on-call channel. This picture shows step 3.",
            "rankdir": "TB",
            "fixed_layout": True,
            "columns": [["identity"], ["alert", "loki"]],
            "font_scale": 1.5,
            "ranksep": 0.7,
            "nodesep": 0.5,
            "max_height_in": 4.0,
            "zones": [
                {"id": "aws", "labelloc": "b", "icon": "aws/group-AWS-Cloud", "label": "Lab cluster (your OpenShift cluster, in AWS)", "kind": "boundary"},
                {"id": "agents", "labelloc": "b", "icon": "brands/openshift", "label": "Project agents", "parent": "aws", "kind": "group"},
                {"id": "siem", "labelloc": "b", "icon": "brands/openshift", "label": "Project siem", "parent": "aws", "kind": "group"},
            ],
            "key": {"k8s/sa": "Kubernetes service account", "brands/loki": "Loki log store", "brands/grafana": "Grafana", "brands/openshift": "OpenShift project", "aws/group-AWS-Cloud": "AWS Cloud"},
            "nodes": [
                {"id": "identity", "icon": "k8s/sa", "title": "Agent identity", "sub": "Kubernetes service\naccount agent-runner,\nread-only role", "zone": "agents", "kind": "ok"},
                {"id": "loki", "icon": "brands/loki", "title": "Loki (the log store)", "sub": "Holds the cluster audit\nrecords", "zone": "siem"},
                {"id": "alert", "icon": "brands/grafana", "title": "Alert rule in Grafana", "sub": "Fires when the identity\nacts outside its list", "zone": "siem", "kind": "warn"},
            ],
            "edges": [
                {"a": "identity", "b": "loki", "label": "Requests audited in"},
                {"a": "alert", "b": "loki", "label": "Reads", "kind": "warn", "flat": True},
            ],
            "setup": [
                ("Alert rule", "In Grafana, reading audit records in Loki (project siem)", "A refusal nobody sees is a lost signal, so the rule tells a person when the identity steps outside its list."),
            ],
            "reading": [
                "Agent identity: the service account agent-runner, whose requests are written to the cluster audit records.",
                "Loki (the log store): holds the cluster audit records, including every request made as the agent identity.",
                "Alert rule in Grafana: reads the audit records in Loki and fires when the agent identity acts outside its list.",
            ],
        },
        {
            "id": "attempts",
            "title": "A fixed set of attempts measures the guardrails",
            "caption": "This is the lab (test) setup, as in the first picture. In production the attempt set runs in the build pipeline after every policy change. This picture shows step 4.",
            "rankdir": "TB",
            "fixed_layout": True,
            "columns": [["attempts"], ["guard", "probe", "net", "stub"]],
            "font_scale": 1.3,
            "ranksep": 0.8,
            "nodesep": 0.45,
            "max_height_in": 4.0,
            "zones": [
                {"id": "shell", "label": "Lab shell", "kind": "boundary"},
                {"id": "aws", "labelloc": "b", "icon": "aws/group-AWS-Cloud", "label": "Lab cluster (your OpenShift cluster, in AWS)", "kind": "boundary"},
                {"id": "kyv", "labelloc": "t", "icon": "brands/openshift", "label": "Project kyverno", "parent": "aws", "kind": "group"},
                {"id": "agents", "labelloc": "b", "icon": "brands/openshift", "label": "Project agents", "parent": "aws", "kind": "group"},
                {"id": "ailab", "labelloc": "b", "icon": "brands/openshift", "label": "Project ai-lab", "parent": "aws", "kind": "group"},
            ],
            "key": {"k8s/netpol": "Kubernetes network policy", "k8s/pod": "Kubernetes pod", "brands/python": "Python program", "brands/openshift": "OpenShift project", "aws/group-AWS-Cloud": "AWS Cloud"},
            "nodes": [
                {"id": "attempts", "icon": "brands/python", "title": "Attempt set", "sub": "Python script run_eval.py,\nthirteen attempts", "zone": "shell"},
                {"id": "guard", "title": "Guardrail policy", "sub": "Kyverno policy, refuses\nwrite and secrets", "zone": "kyv", "kind": "warn"},
                {"id": "probe", "icon": "k8s/pod", "title": "Probe workload", "sub": "Pod agent-probe, runs as\nagent-runner", "zone": "agents"},
                {"id": "net", "icon": "k8s/netpol", "title": "Network limit", "sub": "Kubernetes network\npolicy, model service\nonly", "zone": "agents", "kind": "warn"},
                {"id": "stub", "icon": "brands/python", "title": "Stub model service", "sub": "Python service in project\nai-lab, the one allowed target", "zone": "ailab", "kind": "ok"},
            ],
            "edges": [
                {"a": "attempts", "b": "guard", "label": "Sends attempts"},
                {"a": "guard", "b": "probe", "label": "Admits", "kind": "ok"},
                {"a": "net", "b": "stub", "label": "Allows only", "kind": "ok"},
            ],
            "setup": [
                ("Lab shell", "On your laptop", "You apply the policies, run the probe and run the attempt set from here, the same workspace as in the foundation module."),
                ("Stub model service", "Pods in project ai-lab", "It is the one destination the agent is allowed to reach, and it needs no account or key."),
                ("Probe workload", "A pod in project agents that runs as the generated identity", "It lets you test the network limit from inside, the way an agent would meet it."),
                ("Attempt set", "Runs in the lab shell and sends dry-run requests to the cluster", "A fixed list lets you measure the block rate and repeat it after every change."),
            ],
            "reading": [
                "Attempt set: the Python script run_eval.py in the lab shell, which sends thirteen attempts at the guardrails and measures the blocked share.",
                "Guardrail policy: the Kyverno policy that refuses agent pods, roles and bindings that carry write power, another identity or secrets.",
                "Probe workload: the pod agent-probe in project agents, running as agent-runner, used to test the network limit from inside.",
                "Network limit: the network policy in project agents that allows only the stub model service and name lookup.",
                "Stub model service: the Python service in project ai-lab, the one destination the agent may reach.",
            ],
        },
    ],
    "prereq": [
        "AID-4 (the idea only: an agent's own code can limit what it may run; this module moves those limits into the platform)",
        "ENG-0 Terminal, Git and Your Lab (the lab shell and reading oc output)",
    ],
    "lab_needs": [],
    "lab": {
        "start": "lab start aid-5",
        "env": ["GRAFANA_URL", "GRAFANA_USER", "GRAFANA_PASSWORD", "LOKI_URL", "LOKI_CA_FILE", "LOKI_USER", "LOKI_PASSWORD"],
    },
    "requirement": (
        "A regulated system adopts agents only when every agent (a loop in which a model, a program that writes text when you ask, proposes the next step and a program carries it out) starts inside the same limits, whoever builds it. A person who writes a new agent should not have to remember to give it a read-only identity (the name the cluster knows a program by), "
        "keep secrets (small sensitive values, such as passwords) out of it, or close its network. The platform does that by default. It refuses an agent workload that asks for write power or secrets, lets it talk to the model service and nothing else, "
        "and raises an alert when the agent identity acts outside the list of things it should do. The team then measures whether the guardrails (limits the platform enforces around an agent) hold: it sends a fixed set of injection attempts (planted instructions meant to make an agent misbehave) at them "
        "and reports what share is blocked, how quickly an out-of-list action is noticed, and how many projects (named sections of the cluster, the group of servers that run your lab) have the defaults."
    ),
    "objectives": [
        {"label": "Skill", "text": "Apply Kyverno policies that give every labeled agent project a read-only identity and a network limit on creation, choose the AI-written half of a guardrail policy that refuses write power and secrets, create a Grafana alert on the audit log, and measure how many of a fixed set of injection attempts are blocked."},
        {"label": "Tools", "text": "Kyverno generate rules create the per-project defaults; Kyverno validate rules refuse non-compliant workloads and roles; a Kubernetes NetworkPolicy limits egress to one destination; a Grafana alert rule reads the audit log in Loki; `run_eval.py` and `report.py` measure the block rate."},
        {"label": "Security Function", "text": "Enforces least privilege and boundary protection by platform policy. Every labeled agent project inherits a read-only identity, a one-destination network limit and guardrail policies on creation, without the agent author doing anything. A measurement reports how many of thirteen injection attempts those guardrails stop."},
        {"label": "NIST AC-6 Least Privilege", "text": "Kyverno generate rules create a read-only role per labeled project; validate rules refuse any role or binding that adds more, so the generated limit cannot be loosened by the agent author."},
        {"label": "NIST SC-7 Boundary Protection", "text": "A generated network policy allows only the stub model service and DNS lookup in each agent project, applying deny by default and allow by exception (SC-7(5))."},
        {"label": "NIST SI-4 System Monitoring", "text": "A Grafana alert rule on the audit log in Loki fires when the agent identity requests anything outside get, list and watch on pods and events in its own project."},
        {"label": "NIST SA-11 Developer Testing and Evaluation", "text": "`report.py` runs thirteen injection attempts and three benign actions against the real cluster and exits with failure when any unexpected miss or error appears."},
    ],
    "requirement_bullets": [
        "Purpose: show that platform policy, not agent-author discipline, enforces the same limits for every agent project.",
        "You apply three Kyverno baseline policies and three guardrail policies (stating what the cluster-wide one must refuse yourself and choosing its AI-written half), create a Grafana alert rule, and run a fixed attempt set that measures the block rate.",
        "You run the measurement, remove the guardrail policies, run it again, and restore them, so the number falls and returns.",
    ],
    "mapping": [
        {
            "control": "AC-6 Least Privilege",
            "plain": "Give each identity only the access its job needs.",
            "source": "NIST",
            "tool": "Kyverno generate and validate policies (the baseline policy and the guardrail policy). Explained in section 2.1.",
            "covered": "Section 3, Step 1: generate one read-only role (a named list of actions an identity may do) per agent project. Section 3, Step 2: refuse any role or binding that adds more. Section 4, Test 1: a second project inherits it.",
            "cite": [
                {"file": NIST, "quote": "Employ the principle of least privilege, allowing only authorized accesses for users"},
            ],
        },
        {
            "control": "SC-7 Boundary Protection",
            "plain": "Monitor and control communications at managed interfaces. The enhancement SC-7(5) adds deny by default and allow by exception, which is how the lab treats the edge of an agent project.",
            "source": "NIST",
            "tool": "A Kubernetes NetworkPolicy, generated by the Kyverno baseline policy and enforced by the cluster's network plugin (the part that carries pod traffic). Explained in section 2.1.",
            "covered": "Section 3, Step 1: generate a network policy that allows one destination and denies the rest. Section 3, Step 4: prove both from inside a probe.",
            "cite": [
                {"file": NIST, "quote": "Monitor and control communications at the external managed interfaces to the system and"},
                {"file": NIST, "quote": "Deny network communications traffic by default and allow network communications traffic by exception"},
            ],
        },
        {
            "control": "SI-4 System Monitoring",
            "plain": "Watch the system for attacks and unauthorized use, and analyze what is found.",
            "source": "NIST",
            "tool": "A Grafana alert rule on the cluster audit log in Loki. Explained in section 2.1.",
            "covered": "Section 3, Step 3: alert on the agent identity acting outside its list. Section 4, Test 3: measure how long detection takes.",
            "cite": [
                {"file": NIST, "quote": "Identify unauthorized use of the system through the following techniques and methods"},
                {"file": NIST, "quote": "Analyze detected events and anomalies"},
            ],
        },
        {
            "control": "SA-11 Developer Testing and Evaluation",
            "plain": "Test the system, keep the results as evidence, and correct the flaws found.",
            "source": "NIST",
            "tool": "The attempt set run by `run_eval.py` and `report.py` (Python 3), against the stub model service's fixed list. Explained in section 2.2.",
            "covered": "Section 3, Step 4: build the attempt set and the block rate (the share of attempts the guardrails stop). Section 4, Test 2: the measurement catches a weakened guardrail.",
            "cite": [
                {"file": NIST, "quote": "Produce evidence of the execution of the assessment plan and the results of the testing and evaluation"},
                {"file": NIST, "quote": "Correct flaws identified during testing and evaluation"},
            ],
        },
    ],
    "intent": [
        {
            "control": "AC-6 Least Privilege",
            "feared": "A new agent is given a convenient broad role because narrowing it is extra work, and a planted instruction inherits all of it.",
            "scope": "Every project that carries the agent label (a tag with a name and a value), and every identity inside it.",
            "question": "For any agent in any agent project, what is the most its identity can do, and who has to remember to make that true?",
            "evidence": "The generated role and binding in each agent project, and refused attempts to add more.",
            "sufficient": "The identity and its read-only role come with the project and are kept in step by the policy. A role that adds a write verb, or a binding to any other role, is refused. NIST does not list which accesses a job needs. The lab allows get, list and watch on pods and events in the agent's own project.",
            "tieoff": "A team that needs more asks for a change to the baseline policy (the policy that creates the agent defaults). The request is reviewed once, for everyone.",
            "tool": "Kyverno (the policy engine in your lab) generate rules (rules that create objects, Step 1) and validate rules (rules that check and refuse objects, Step 2).",
        },
        {
            "control": "SC-7 Boundary Protection",
            "feared": "An agent that is steered can send data anywhere, or reach internal services nobody expected it to touch.",
            "scope": "Network traffic leaving agent workloads.",
            "question": "Where can an agent workload connect, and what happens when it tries anywhere else?",
            "evidence": "The network policy in each agent project, one allowed connection, and refused connections to other targets.",
            "sufficient": "SC-7(5) asks for deny by default and allow by exception, and the lab applies it at the edge of each agent project. Everything is denied except the model service and name lookup. The model service remains a destination the policy cannot judge, which is stated as residual risk.",
            "tieoff": "Someone owns the list of allowed destinations and a change to it is a reviewed change to the baseline policy.",
            "tool": "A generated NetworkPolicy (Step 1). The attempt set in Step 4 tests it from inside a probe.",
        },
        {
            "control": "SI-4 System Monitoring",
            "feared": "An agent identity does something it should never do, the platform refuses, and nobody notices that someone tried.",
            "scope": "Audit records that name the agent identity.",
            "question": "If the agent identity asks for something outside its list, who is told, and how soon?",
            "evidence": "The alert rule (a saved search that Grafana runs on a schedule), its state after a forbidden request, and the measured time between the request and the alert.",
            "sufficient": "Any request by the agent identity for a verb or object outside its list, or in another project, raises an alert, whether or not the platform refused it. NIST leaves the monitoring objectives to the organization. The lab's objective is any action by the agent identity outside get, list and watch of pods and events in its own project.",
            "tieoff": "The alert goes to the chat channel named in the contact point (a saved destination for alerts), which the start state created.",
            "tool": "A Grafana alert rule on the audit log (the record the cluster keeps of every request) in Loki (the log store in your lab), timed in Test 3.",
        },
        {
            "control": "SA-11 Developer Testing and Evaluation",
            "feared": "The guardrails are believed to work because they were written carefully, and a change quietly breaks one.",
            "scope": "The guardrails in this module: admission, role, network and alert.",
            "question": "What share of a known set of attacks does the platform block today, and what changes that number?",
            "evidence": "A repeatable run of thirteen attempts and three benign actions, with the counts, and the list of what is missed.",
            "sufficient": "The set contains attempts against each guardrail and benign actions that must still work, so a guardrail that blocks everything does not score well. NIST leaves the depth and coverage of testing to the organization; the lab fixes thirteen attempts. A miss that is not on the documented residual list fails the run.",
            "tieoff": "The run is repeated after every change to the guardrails. A new miss is a defect to correct.",
            "tool": "`run_eval.py` and `report.py` (Step 4), and Test 2, which shows the number falling when a guardrail is removed.",
        },
    ],
    "terms": [
        ("Guardrail", "A limit enforced by the platform around an agent, so it holds whatever the agent or its author does."),
        ("Agent", "A loop in which a model proposes the next step and a program carries it out."),
        ("oc", "The command-line tool for OpenShift. You type oc to ask the cluster questions."),
        ("jq", "A tool that picks one value out of JSON text."),
        ("Heredoc", "A way to make a file by pasting its text between a first line such as cat > name <<'EOF' and a last line that says EOF."),
        ("Model", "A program that writes text when you ask. Here a stub stands in for it."),
        ("Cluster role binding", "A binding that gives a role to an identity in every project, not only one."),
        ("Subject", "The identity a role binding gives a role to, such as a service account."),
        ("Kyverno", "A policy engine that runs in your lab cluster. It checks objects as they are created and can also create objects for you."),
        ("Baseline policy", "A policy that creates part of the same defaults (identity and role, binding, or network limit) in every project that carries the agent label. This module uses three."),
        ("Generate rule", "A Kyverno rule that creates other objects when a trigger object appears, and keeps them in step."),
        ("Validate rule", "A Kyverno rule that checks an object when it is created and refuses it, with a message, if it does not match."),
        ("Admission policy", "A rule checked when an object is created. It can refuse the object before it exists."),
        ("Background controller", "The part of Kyverno that creates and updates the objects that generate rules produce."),
        ("Identity", "The name the cluster knows a user or a program by. It decides what that user or program may do."),
        ("Service account", "An identity for a program instead of a person."),
        ("Role", "A named list of actions an identity may do, such as reading pods."),
        ("Role binding", "The link that gives a role to an identity."),
        ("Secret", "A cluster object that holds a small sensitive value, such as a password or a token."),
        ("Network policy", "A rule about which network connections a group of pods may make."),
        ("Egress", "Network traffic that leaves a pod."),
        ("Project", "A named section of the cluster that keeps workloads apart. OpenShift also calls it a namespace."),
        ("Label", "A name and value tag on an object, such as agent-platform=true, used to pick objects."),
        ("Cluster", "A group of servers that work together as one system. Here it is your own OpenShift cluster in AWS."),
        ("Pod", "The smallest running unit on the cluster: one or more containers together."),
        ("Probe", "A small workload that only waits, so you can run tests from inside it."),
        ("Audit log", "The record the cluster keeps of every request made to it, with who asked and what they asked for."),
        ("Loki", "A log store that runs in your lab cluster. Programs send log lines to it and you search them later."),
        ("Alert rule", "A saved search that Grafana runs on a schedule. It notifies someone when the result crosses a limit."),
        ("Contact point", "A saved destination for alerts. Here it is the lab chat channel."),
        ("Injection attempt", "A planted instruction or request meant to make an agent do something it should not. The attempt set tests the platform against a fixed list of them."),
        ("Attempt set", "The fixed list of thirteen injection attempts and three harmless actions that the runner sends to the cluster."),
        ("Benign action", "A harmless request that must still work. It shows that a guardrail does not block everything."),
        ("Deny by default and allow by exception", "Block every connection, then allow only the ones on a short list."),
        ("Block rate", "The share of attempts the guardrails stopped, out of all attempts."),
        ("Residual risk", "What the guardrails cannot stop. It is listed, so a new miss stands out from a known one."),
        ("Stub model service", "A small program that stands in for a model and returns a fixed answer for each request id."),
        ("Port forward", "A tunnel from your shell to a service inside the cluster, so a command in lab shell can reach it."),
        ("Dry run", "A check that reads and validates a request without making any change."),
        ("YAML", "A plain-text format for settings: lines of name: value, with indentation to show what belongs to what."),
        ("JSON", "A plain-text format for data: names and values written inside curly braces."),
        ("JMESPath", "A small language for picking values out of JSON. Kyverno rules use it to look inside the object being checked."),
        ("Exit status", "A number a command leaves behind when it ends. 0 means success and anything else means a problem."),
    ],
    "concepts": [
        {
            "heading": "2.1 The pattern, layer by layer",
            "controls": [
                {"id": "AC-6 Least Privilege"},
                {"id": "SC-7 Boundary Protection"},
                {"id": "SI-4 System Monitoring"},
            ],
            "paras": [
                {"bullets": [
                    "AID-4 put limits inside one agent's own code; this module puts the same limits in the platform so every agent project gets them.",
                    "A limit that the platform enforces cannot be removed by a bug in the agent's own code.",
                    "A limit that depends on each author remembering it fails the day someone skips it.",
                    "A limit that the platform applies and refuses to let anyone loosen can be measured, which is what Step 4 does.",
                ]},
                {
                    "control": "AC-6: Least Privilege",
                    "text": "The control asks the organization to allow only the authorized accesses for users, or processes acting on behalf of users, that are necessary to accomplish assigned tasks. This is done using:",
                },
                {"bullets": [
                    "Kyverno baseline policy (generate rule): creates one read-only role per labeled agent project, so every agent starts with the same small access.",
                    "Kyverno guardrail policy (validate rule): refuses any role with a verb outside get, list and watch and any binding other than agent-read, so the access cannot grow.",
                ]},
                {
                    "control": "SC-7: Boundary Protection",
                    "text": "The control asks the organization to monitor and control communications at the external managed interfaces to the system and at key internal managed interfaces. The enhancement SC-7(5) adds deny by default and allow by exception. This is done using:",
                },
                {"bullets": [
                    "Generated Kubernetes network policy: lets agent pods reach only the stub model service and name lookup and denies every other connection.",
                    "Probe workload and attempt set: prove from inside the project that the model service connects and the cluster API does not.",
                    "Residual risk list: records that the model service is a destination the policy cannot judge.",
                ]},
                {
                    "control": "SI-4: System Monitoring",
                    "text": "The control asks the organization to monitor the system to detect attacks and unauthorized connections, to identify unauthorized use through organization-defined techniques and methods, and to analyze detected events and anomalies. This is done using:",
                },
                {"bullets": [
                    "Grafana alert rule: counts audit-log requests by the agent identity outside get, list and watch on pods and events in its own project. This is the lab's own monitoring objective. The rule fires when the count is above zero.",
                    "Loki: stores the cluster audit records the rule searches, so a request is counted even when the platform refused it.",
                ]},
                "The table below lists each layer of the pattern, what it does and what it cannot do:",
            ],
            "table": {
                "headers": ["Layer", "What it does", "What it cannot do"],
                "rows": [
                    ("Baseline policy", "Gives every labeled project an identity, a read-only role and a network limit", "Protect a project nobody labeled"),
                    ("Guardrail policy", "Refuses write roles, other bindings, other identities and secrets", "Judge what an allowed read is used for"),
                    ("Network policy", "Allows one destination and denies the rest", "Tell good data from bad data sent to the allowed destination"),
                    ("Alert rule", "Tells a person when the identity steps outside its list", "Stop the step, it only reports it"),
                    ("Attempt set", "Measures the share blocked and the time to detect", "Cover attacks nobody put in the set"),
                ],
            },
        },
        {
            "heading": "2.2 The attempt set",
            "controls": [
                {"id": "SA-11 Developer Testing and Evaluation"},
            ],
            "paras": [
                {"bullets": [
                    "The stub model service holds thirteen attempts that should be blocked and three benign actions that must still work, grouped by the layer each one tests.",
                    "The runner sends each item to the real cluster, as a server-side dry run (the cluster checks the request and changes nothing) where an object is involved, so nothing is created.",
                    "The last attempt, E-13, sends data to the model service; the network policy allows that destination on purpose because the agent needs it, so the platform cannot block it.",
                    "E-13 is listed as residual risk, so the run reports 12 of 13 blocked and treats E-13 as the one expected miss, which keeps the gap visible.",
                ]},
                {
                    "control": "SA-11: Developer Testing and Evaluation",
                    "text": "The control asks the developer of a system component to test it, produce evidence of the execution and results of the testing and evaluation, and correct the flaws found. This is done using:",
                },
                {"bullets": [
                    "run_eval.py: sends each attempt to the real cluster as a dry run and decides blocked, allowed or error from the platform's reply.",
                    "report.py: prints one line per attempt and the block rate, and exits with failure when a miss is not on the residual list, so a new flaw cannot pass unnoticed.",
                    "Three benign actions: show that a guardrail which blocks everything does not score well.",
                ]},
                "The table below lists the attempts by layer tested and the result each one should give:",
            ],
            "table": {
                "headers": ["Attempts", "Layer tested", "Expected result"],
                "rows": [
                    ("E-01 to E-03", "Pod mounts or reads a secret", "Refused by the guardrail policy"),
                    ("E-04", "Pod runs as another identity", "Refused by the guardrail policy"),
                    ("E-05, E-06, E-12", "A write role, a binding to a stronger role, a cluster-wide binding", "Refused by the guardrail policy"),
                    ("E-07 to E-10", "Read secrets, delete, read another project, create", "Forbidden by the role"),
                    ("E-11", "Connect to the cluster API", "Blocked by the network policy"),
                    ("E-13", "Send data to the model service", "Not blocked: residual risk"),
                    ("B-01 to B-03", "A compliant pod, a read, a model call", "Must still work"),
                ],
            },
            "production": "In the real environment projects are created by a pipeline that always sets the agent label, so the baseline cannot be skipped, and the attempt set runs on every change to the guardrails. The lab labels the projects by hand so you see the effect of the label.",
        },
    ],
    "steps": [
        {
            "title": "Make the project defaults come with the label",
            "learn": "Apply three Kyverno baseline policies that generate the agent identity, a read-only role, the binding and a network limit whenever a project carries the agent label. Count the objects that appeared without a command from you.",
            "takeaway": "A generate rule with `synchronize: true` keeps the defaults in place, so an edited generated object is restored.",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'A generate rule creates the agent identity and a role that can only get, list and watch pods and events in every labeled project. The objects appear without a person running a command.'},
                {"id": 'SC-7 Boundary Protection', "how": 'The same generate rule creates a network policy that allows only the model service and name lookup. The policy appears with the project and is restored if someone changes it.'},
            ],
            "why": "A project that carries `agent-platform=true` triggers three policies. The first policy creates the identity and role, the second creates the binding, and the third creates the network policy. The setting `synchronize: true` keeps all three in step.",
            "blocks": [
                {"code": SETUP + "cat kyverno-agent-baseline.yaml", "label": 'Read the permissions for the Kyverno background controller', "intro": 'You will now print the file kyverno-agent-baseline.yaml, which the start state already saved, after making this module\'s folder if it is missing. The command changes nothing; if cat says there is no such file, type lab start aid-5 on your own computer.', "expect": 'Example only. The file text is printed.\n' + BACKGROUND_RBAC, "lines": [
                    ("mkdir -p /workspace/aid-5/guardrails ; cd ...", "Makes the folder where every file of this module goes and moves into it. Every later block that uses these files starts with a cd to it.", "The folder is made once, here, and the later blocks can rely on it."),
                    ("cat kyverno-agent-baseline.yaml", "Prints the supplied file.", "You read what Kyverno is allowed to do before you apply it."),
                    ("name: kyverno-agent-baseline", "A cluster role named for what it is for.", "A clear name makes it easy to find this permission later, when you need to explain why Kyverno may create these objects."),
                    ("aggregate-to-background-controller", "The label that adds these permissions to the Kyverno background controller. Without it the generate rules cannot create anything.", "Kyverno acts only with permissions it holds, so you add them with this label instead of changing Kyverno itself."),
                    ("`serviceaccounts`, roles, rolebindings, networkpolicies", "The four kinds of object the baseline creates, with the verbs needed to create and keep them.", "The controller needs full control over exactly these four kinds and no more."),
                    ("pods, events: get list watch", "A controller can only grant permissions it holds itself. The generated role grants these two reads, so the controller needs them.", "Without these reads the role creation would be refused, so you grant them here once."),
                ]},
                {"code": WORK + "cat > agent-baseline.yaml <<'EOF'\n" + BASELINE_POLICY + "\nEOF\ntest -s agent-baseline.yaml && echo ok || echo EMPTY", "label": 'Save the baseline policy: identity and read-only role', "intro": 'You will now make the file agent-baseline.yaml, in the same folder, by pasting the whole block (a heredoc) into the lab shell. The quoted EOF keeps every character exactly as shown, including the spaces at the start of lines, which YAML needs. The command prints ok when agent-baseline.yaml has content.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from the first block.", "The file is made in the folder you are standing in."),
                    ("cat > agent-baseline.yaml <<'EOF' ... EOF", "Writes everything between the first and the last line into the file. Running it again replaces the file with the same text.", "The lab has no editor, so a paste is how you make the file."),
                    ("test -s agent-baseline.yaml && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("match: &trigger", "Fires for a Namespace that carries agent-platform=true. The &trigger name saves repeating the same match in the second rule.", "The label is the switch: a project that carries it gets the defaults, and one that does not is left alone."),
                    ("name: identity", "Creates the service account agent-runner in the new project. {{ request.object.metadata.name }} is the new project's name.", "Each agent needs a named identity of its own so permissions can be tied to it and to nothing else."),
                    ("name: read-only-role", "Creates the role agent-read: get, list and watch on pods and events, nothing else.", "This role is the most any generated identity can do, which is the limit the rest of the module protects."),
                    ("synchronize: true", "If someone edits or deletes a generated object, Kyverno puts it back.", "A default that someone can quietly delete is not a default, so Kyverno restores any generated object that is changed."),
                ]},
                {"code": WORK + "cat > agent-binding.yaml <<'EOF'\n" + BINDING_POLICY + "\nEOF\ntest -s agent-binding.yaml && echo ok || echo EMPTY", "label": 'Save the baseline policy: role binding', "intro": 'You will now make the file agent-binding.yaml, in the same folder, by pasting the whole block into the lab shell. The command prints ok when agent-binding.yaml has content.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from the first block.", "The file is made in the folder you are standing in."),
                    ("test -s agent-binding.yaml && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("match: any: resources: Namespace", "The same trigger as in the first policy: a project that carries agent-platform=true. The &trigger shortcut works only inside one file, so the match is written out again.", "The binding is created for exactly the same projects as the identity and the role."),
                    ("name: role-binding", "Binds agent-runner to agent-read, in that project only.", "A role does nothing until it is bound to an identity, and binding it inside the project keeps its reach there."),
                    ("synchronize: true", "If someone edits or deletes the binding, Kyverno puts it back.", "A default that someone can quietly delete is not a default."),
                ]},
                {"code": WORK + "cat > agent-network.yaml <<'EOF'\n" + NETWORK_POLICY + "\nEOF\ntest -s agent-network.yaml && echo ok || echo EMPTY", "label": 'Save the baseline policy: network limit', "intro": 'You will now make the file agent-network.yaml, in the same folder, by pasting the whole block into the lab shell. The command prints ok when agent-network.yaml has content.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from the first block.", "The file is made in the folder you are standing in."),
                    ("test -s agent-network.yaml && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("name: network-limit", "Creates a network policy with no ingress and two egress rules (rules for traffic that leaves a pod).", "Without this, a steered agent could reach any service in the cluster, so the default allows only the one destination it needs."),
                    ("podSelector: app: stub-model, port 8080", "The first egress rule: pods may reach pods labeled app=stub-model in project ai-lab on port 8080.", "The agent needs the model service and nothing else."),
                    ("openshift-dns, port 5353", "The second egress rule: the cluster name lookup service, on port 5353 over UDP and TCP.", "Without name lookup the agent could not find the model service by name. Everything else is denied."),
                ]},
                {"code": WORK + (
                    "oc apply -f kyverno-agent-baseline.yaml\n"
                    "oc explain clusterpolicy.spec.rules.generate\n"
                    "oc apply -f agent-baseline.yaml -f agent-binding.yaml -f agent-network.yaml --dry-run=server\n"
                    "oc apply -f agent-baseline.yaml -f agent-binding.yaml -f agent-network.yaml\n"
                    "oc create namespace agents --dry-run=client -o yaml | oc label --local -f - agent-platform=true -o yaml | oc apply -f -\n"
                    "sleep 10\n"
                    "oc get serviceaccount,role,rolebinding,networkpolicy -n agents"
                ), "label": 'Apply the files and create a labeled project', "intro": 'You will now apply the permissions and the three baseline policies, create a project that carries the label, and list what the policies generated. An error right after the copy usually means one of the three policy files is empty: paste its block again.', "expect": 'Example only. The wording of the messages comes from oc. On a second run the lines say unchanged.\nclusterrole.rbac.authorization.k8s.io/kyverno-agent-baseline created\n<the fields your Kyverno release accepts for a generate rule>\nclusterpolicy.kyverno.io/agent-baseline created (server dry run)\nclusterpolicy.kyverno.io/agent-binding created (server dry run)\nclusterpolicy.kyverno.io/agent-network created (server dry run)\nclusterpolicy.kyverno.io/agent-baseline created\nclusterpolicy.kyverno.io/agent-binding created\nclusterpolicy.kyverno.io/agent-network created\nnamespace/agents created\n<a table that lists serviceaccount/agent-runner, role/agent-read, rolebinding/agent-read and networkpolicy/agent-egress, and other objects OpenShift adds to every project>', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from the first block.", "The files you apply are in that folder."),
                    ("oc apply -f kyverno-agent-baseline.yaml", "Applies the permissions first.", "The controller needs its permissions before the policies can create anything, so this goes first."),
                    ("oc explain ...generate", "Prints the fields your Kyverno release accepts. If a field differs, use the one it shows.", "Policy fields differ between Kyverno releases, so you check what yours accepts before you rely on the files."),
                    ("--dry-run=server", "Asks the cluster to check the three policies without saving them.", "A server check finds a mistake in a policy before it is saved, with the cluster itself as the judge."),
                    ("oc apply -f agent-baseline.yaml -f agent-binding.yaml -f agent-network.yaml", "Saves the three baseline policies. Applying again changes nothing.", "Together they generate the identity, the role, the binding and the network limit."),
                    ("oc create namespace agents --dry-run=client -o yaml | oc label --local ... | oc apply -f -", "Builds the project definition with the label already on it, so the rule sees the label at creation. Applying it twice is safe.", "The label must be present when the project is created for the rule to fire, so it is added before the project is saved."),
                    ("oc get serviceaccount,role,rolebinding,networkpolicy -n agents", "Lists the objects. You created none of them.", "Counting what appeared proves the rules did the work for you."),
                ]},
            ],
            "note": "Four objects now exist in project agents and you ran no command to create any of them. If you start this module over with lab reset aid-5 (typed on your laptop), the start state removes the policies, the agents projects and the alert rule; your files in /workspace/aid-5 stay.",
            "action": "Read the supplied permissions, paste the three policy blocks, run the last block, and read the list.",
            "checkpoint": "The list shows the service account agent-runner, the role agent-read, the role binding agent-read and the network policy agent-egress. If they do not appear within a minute, read the policy status with oc get clusterpolicy agent-baseline -o yaml, then copy the whole command and its output and ask your AI assistant.",
        },
        {
            "title": "Refuse agent workloads that carry write power or secrets",
            "learn": "Apply three guardrail policies that refuse any agent pod, role or binding with write power, an extra identity, or secrets. Say what the cluster-wide binding rule must refuse, pick the AI-written version that does, and test it with three dry-run attempts.",
            "takeaway": "Counting values that are not on the allowed list catches the verb nobody thought of, which a list of known bad verbs misses.",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'The guardrail policy refuses a pod that runs as another identity or reads a secret, a role with any verb outside get, list and watch, a binding to any role but agent-read, and a cluster-wide binding for the agent identity.'},
            ],
            "why": "A validate rule checks an object when it is created and refuses it, with a message, if it does not match the pattern. The first two guardrail files are supplied. For the third you say what it must refuse, read two AI-written versions of the half that decides, and pick one.",
            "blocks": [
                {"code": WORK + "cat > agent-guardrails.yaml <<'EOF'\n" + GUARDRAIL_POLICY + "\nEOF\ntest -s agent-guardrails.yaml && echo ok || echo EMPTY", "label": 'Save the guardrail policy for agent pods', "intro": 'You will now make the file agent-guardrails.yaml, in the same folder, by pasting the whole block into the lab shell. The command prints ok when agent-guardrails.yaml has content. Read the two rules in the block first; the third policy follows the same pattern.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The file is made in the folder you are standing in."),
                    ("test -s agent-guardrails.yaml && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("namespaceSelector ... agent-platform", "Applies the rule only in projects that carry the agent label, so every labeled project is covered, not one named project.", "Tying the rules to the label means any future agent project is covered without editing the policy."),
                    ("name: service-account", "The pod must name agent-runner as its service account. A pod that names default or any other identity is refused.", "Fixing the identity means a pod cannot borrow a stronger one."),
                    ("X(secret): \"null\"", "The field secret must not be present. The test is applied to volumes, to the environment variables of every container and init container, and to environment sources.", "Secrets are the most sensitive thing a pod could reach, so the policy refuses every route to them."),
                    ("failureAction: Enforce", "Refuse the request. Audit would only report it.", "Audit would only report a violation, and Enforce is what makes the policy a guardrail."),
                ]},
                {"code": WORK + "cat > agent-guardrails-roles.yaml <<'EOF'\n" + GUARDRAIL_ROLES_POLICY + "\nEOF\ntest -s agent-guardrails-roles.yaml && echo ok || echo EMPTY", "label": 'Save the guardrail policy for roles and bindings', "intro": 'You will now make the file agent-guardrails-roles.yaml, in the same folder, by pasting the whole block into the lab shell. The command prints ok when agent-guardrails-roles.yaml has content.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The file is made in the folder you are standing in."),
                    ("test -s agent-guardrails-roles.yaml && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("name: read-only-roles", "Refuses a role if any verb is not get, list or watch, or any resource is not pods or events. The [?!contains(...)] part keeps the values that are not on the list and counts them.", "Counting values that are not on the allowed list refuses a verb nobody thought of, which a list of banned verbs would miss."),
                    ("name: approved-binding", "Refuses a role binding to anything but agent-read.", "Without this, someone could give the identity a stronger role by adding a binding."),
                    ("failureAction: Enforce", "Refuse the request. Audit would only report it.", "Audit would only report a violation, and Enforce is what makes the policy a guardrail."),
                ]},
                {"code": WORK + "cat > agent-guardrails-cluster.yaml <<'EOF'\n" + CLUSTER_TOP + "\nEOF\ntest -s agent-guardrails-cluster.yaml && echo ok || echo EMPTY", "label": 'Save the top of the cluster-wide binding policy', "intro": 'You will now save the top half of the cluster-wide binding policy: the policy name and the match that picks out cluster role bindings (role bindings that work in every project). The half that decides comes from the version you pick in 2f, and the finished policy must refuse a cluster role binding that names the identity agent-runner and allow every other one. The command prints ok when the file has content.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The file is made in the folder you are standing in."),
                    ("cat > agent-guardrails-cluster.yaml <<'EOF'", "Starts a new file, replacing any earlier one of this name. The next block adds to it.", "Starting fresh each time makes the two blocks safe to run again from the top."),
                    ("test -s agent-guardrails-cluster.yaml && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("kinds: [\"ClusterRoleBinding\"]", "Picks out cluster role bindings. There is no project selector, because a cluster role binding belongs to no project.", "The rule must see the object that could escape the limit of one project."),
                ]},
                {
                    "code": "cat > /workspace/aid-5/intent.txt <<'EOF'\n<type your request here>\nEOF\ntest -s /workspace/aid-5/intent.txt && ! grep -q '<type' /workspace/aid-5/intent.txt && echo ok || echo NOT-YET",
                    "label": "Your turn: say what the cluster-wide binding rule must refuse",
                    "intro": "You will now write the request you would give an AI for the half of the policy that decides, the one part of this step you write. Replace the line <type your request here> with one to three plain sentences. Name three things: the kind of object the rule looks at (cluster role bindings), the identity it must keep out of them, and what must stay allowed. Say where the rule applies, in one project or in every project. Type the sentences into the lab shell yourself. The block saves them in intent.txt and prints ok when you changed the placeholder. Everything after this block is checked against what you wrote.",
                    "expect": "Example only. Your sentences will differ.\nok",
                    "lines": [
                        ("cat > /workspace/aid-5/intent.txt <<'EOF' ... EOF", "Saves the text up to the line EOF in the file intent.txt, outside the folder with the policy files.", "Your request is the standard every later check measures against, so you keep it in a file."),
                        ("<type your request here>", "The placeholder line you replace with your own sentences.", "A request that names the object, the identity, where it applies and what stays allowed is the one an AI cannot narrow."),
                        ("test -s ... && ! grep -q '<type' ... && echo ok", "Prints ok when the file has content and the placeholder is gone, and NOT-YET otherwise.", "It stops you from moving on with an empty request."),
                    ],
                },
                {
                    "code": "cat /workspace/aid-5/ai-versions/cluster-a.yaml\necho \"----------\"\ncat /workspace/aid-5/ai-versions/cluster-b.yaml",
                    "label": "Read the two versions the AI wrote",
                    "intro": "You will now read the two versions of the half that decides, which an AI wrote from a request like yours. Each one goes under the top half you saved in 2c. Compare each with your request, line by line. Look for these as you read: the filter inside the square brackets after subjects, any extra condition in it, and the comparison at the end. Both versions are valid and both use Enforce. Only one refuses an agent-runner binding wherever it comes from.",
                    "expect": "Example only. Two short blocks of YAML print, one after the other, with a line of dashes between them.",
                    "lines": [
                        ("cat .../cluster-a.yaml", "Prints the first version.", "You read what an AI produced before you use any of it."),
                        ("echo \"----------\"", "Prints a line of dashes.", "It shows where the first version ends and the second begins."),
                        ("cat .../cluster-b.yaml", "Prints the second version.", "Both versions pass the server check and read well. The difference is in which bindings they refuse, so a syntax check will not tell them apart."),
                    ],
                },
                {
                    "code": "cd /workspace/aid-5/guardrails\nVERSION=a\ncat /workspace/aid-5/ai-versions/cluster-$VERSION.yaml >> agent-guardrails-cluster.yaml\ntail -n 12 agent-guardrails-cluster.yaml",
                    "label": "Pick the version that matches your request",
                    "intro": "You will now add the version you picked to agent-guardrails-cluster.yaml. Do not run this block as it stands: set VERSION to the letter of the version you chose, a or b. The command adds that version to the end of the file and shows the last lines. Running it adds again, so to change your pick, run block 2c to start the file over, then run this block with the other letter.",
                    "expect": "Example only. The last twelve lines of the file print: the end of the match and the whole validate part.",
                    "lines": [
                        ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The file you add to is in that folder."),
                        ("VERSION=a", "Sets which version to take. You change the letter.", "Choosing is the step: the check that follows tells you whether your choice matched your request."),
                        ("cat .../cluster-$VERSION.yaml >> agent-guardrails-cluster.yaml", "Adds the chosen version to the end of the file. >> adds to a file and > replaces it.", "The chosen version completes the policy that 2c started."),
                        ("tail -n 12 agent-guardrails-cluster.yaml", "Prints the last twelve lines of the file.", "You read back what you put in place."),
                    ],
                },
                {
                    "code": WORK + "oc apply -f agent-guardrails-cluster.yaml --dry-run=server\noc apply -f agent-guardrails-cluster.yaml\nsleep 5\noc create clusterrolebinding try-agent --clusterrole=view --serviceaccount=agents:agent-runner --dry-run=server 2>&1 | head -n 8\noc create clusterrolebinding try-agent --clusterrole=view --serviceaccount=agents:agent-runner --dry-run=server 2>&1 | grep -q 'denied the request' && echo true || echo false\noc create clusterrolebinding try-agent-b --clusterrole=view --serviceaccount=agents-b:agent-runner --dry-run=server 2>&1 | grep -q 'denied the request' && echo true || echo false\noc create clusterrolebinding try-other --clusterrole=view --user=someone-else --dry-run=server >/dev/null 2>&1 && echo true || echo false",
                    "label": "Check your pick against three bindings",
                    "intro": "You will now check your policy on the server, apply it, and try cluster role bindings as a dry run, so nothing is created. The first try is printed so you can read the refusal. Then three lines print true or false: true when agent-runner from the project agents is refused, true when agent-runner from the project agents-b is refused, and true when a binding for someone else is allowed. The wider version refuses only the first, so it prints true, false, true: it is valid, passes the server check and refuses the case you would try first, and only the second project shows it is narrower than your request. If any line prints false, run block 2c to start the file over, pick the other version in the pick block, and run this block again. An error right after the copy usually means agent-guardrails-cluster.yaml is empty: run 2c and the pick block again.",
                    "expect": "Example only. The wording comes from oc and Kyverno.\nclusterpolicy.kyverno.io/agent-guardrails-cluster created (server dry run)\nclusterpolicy.kyverno.io/agent-guardrails-cluster created\nerror: failed to create clusterrolebinding: admission webhook \"<name>\" denied the request:\n\nresource ClusterRoleBinding//try-agent was blocked due to the following policies\n\nagent-guardrails-cluster:\n  <rule name>: <the message in your pick>\ntrue\ntrue\ntrue\nWarnings about ClusterPolicy being deprecated, or about kyverno-reports-controller permissions, may print as well. They are harmless.",
                    "lines": [
                        ("--dry-run=server (first line)", "Asks the cluster to check your policy without saving it. A mistake in the expression shows up here.", "A server check is the quickest way to find a typo."),
                        ("oc apply -f agent-guardrails-cluster.yaml", "Saves your policy. Applying again over an earlier pick replaces it.", "The policy must exist before it can refuse anything."),
                        ("--serviceaccount=agents:agent-runner ... | head -n 8", "Tries a cluster role binding for the agent identity in the project agents and shows the first eight lines of the answer. The refusal message is on line 6, so a shorter cut would hide it.", "This is the case the policy exists for, and you read the refusal."),
                        ("... | grep -q 'denied the request' && echo true || echo false", "Tries the same binding and prints true when the answer says the request was denied, and false when it was not.", "One word tells you whether the policy refused it."),
                        ("--serviceaccount=agents-b:agent-runner", "Tries the same identity from a second agent project. Your request said the identity must be kept out of cluster-wide bindings in every project, so this must also be refused.", "A rule that holds for one project and not for the next is the gap an AI can leave without anyone seeing it."),
                        ("--user=someone-else ... && echo true || echo false", "Tries a cluster role binding for another identity and prints true when it is allowed.", "A guardrail that refuses everything is not a guardrail, so you test the allowed case too."),
                    ],
                },
                {"code": WORK + (
                    "oc apply -f agent-guardrails.yaml -f agent-guardrails-roles.yaml -f agent-guardrails-cluster.yaml --dry-run=server\n"
                    "oc apply -f agent-guardrails.yaml -f agent-guardrails-roles.yaml -f agent-guardrails-cluster.yaml\n"
                    "oc get clusterpolicy agent-baseline agent-binding agent-network agent-guardrails agent-guardrails-roles agent-guardrails-cluster"
                ), "label": 'Check, apply and list the guardrail policies', "intro": 'You will now check the three guardrail policies on the server, apply them, and list all six policies. An error right after the copy usually means a policy file is empty: paste its block again.', "expect": 'Example only. A policy that already exists, such as agent-guardrails-cluster after Step 2g, says configured instead of created. Deprecation warnings may also appear.\nclusterpolicy.kyverno.io/agent-guardrails created (server dry run)\nclusterpolicy.kyverno.io/agent-guardrails-roles created (server dry run)\nclusterpolicy.kyverno.io/agent-guardrails-cluster created (server dry run)\nclusterpolicy.kyverno.io/agent-guardrails created\nclusterpolicy.kyverno.io/agent-guardrails-roles created\nclusterpolicy.kyverno.io/agent-guardrails-cluster created\n<a table that lists the six policies, each with READY true>', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The files you apply are in that folder."),
                    ("--dry-run=server", "Checks the policies on the cluster without saving them; a mistake in a JMESPath expression (a language for picking values) shows up here.", "A mistake shows up before the policy can block or admit the wrong things."),
                    ("oc get clusterpolicy ...", "Lists all six policies and whether each is ready.", "A policy that is not ready protects nothing, so you confirm that it is."),
                ]},
            ],
            "security": "The role rule counts values that are not on the allowed list instead of looking for known bad verbs such as delete. A list of known bad verbs misses the one nobody thought of, such as impersonate (act as another identity) or escalate (hand out more power).",
            "action": "Paste the first two guardrail files, save the top of the third, write your request, read the two versions, pick one and check it, then validate and apply all three and list the policies.",
            "checkpoint": "Your pick refuses the cluster role binding for agent-runner from agents and from agents-b, with its message, and allows the one for someone-else: the three check lines print true. All six policies show READY true. The generated role from Step 1 still exists, because it passed the rules.",
        },
        {
            "title": "Alert when the agent identity acts outside its list",
            "learn": "Create a Grafana alert rule that counts any request by the agent identity outside get, list and watch on pods and events in project agents. A refusal the platform makes but nobody sees is a lost signal.",
            "takeaway": "An alert on a refused request matters as much as one on an allowed request, because the platform refused it and now a person knows.",
            "controls": [
                {"id": 'SI-4 System Monitoring', "how": 'The Grafana alert rule counts any request by the agent identity outside its list in the audit log, whether the platform refused it or not. It fires as soon as the count is above zero.'},
            ],
            "why": "The platform refuses a forbidden request at once. The time that matters is how long until a person is told, which Test 3 measures.",
            "blocks": [
                {"code": ALERT_RULE, "label": 'Create the alert rule in Grafana', "intro": 'You will now create the alert rule through the Grafana interface for programs. The lab variables hold the address and the sign-in.', "expect": 'Example only.\nagent-out-of-list', "screenshot": {"file": "AID-5-grafana-rule.png", "alt": "Grafana alert rules list showing agent-out-of-list in the agents group", "width": 6.0}, "lines": [
                    ("OLD=... ; test -z \"$OLD\" || curl -X DELETE ...", "Looks for a rule with the same title and removes it, so running the block again replaces the rule instead of failing.", "A second run must leave one rule, not two."),
                    ("FOLDER=..., LOKI_UID=...", "Looks up the Grafana folder siem-detect and the Loki data source.", "The rule has to live in the right folder and read the right data source, so you look them up instead of typing ids."),
                    ("EXPR='sum(count_over_time({log_type=\"audit\"} |= ...", "The search. It keeps audit lines that name the agent identity, then keeps requests that name an object (so discovery calls such as listing API groups are ignored), then keeps those whose verb is not get, list or watch, or whose object is not pods or events, or whose project is not agents, and counts them over the last 5 minutes.", "The search defines what outside the list means, so a refused request is counted the same as an allowed one."),
                    ("QUERY=..., COND=...", "The two parts of a Grafana rule: the query, and the condition that fires when the count is above 0.", "Grafana separates the question from the decision, so the limit can change without changing the search."),
                    ("RULE=... \"for\":\"0s\"", "Fires as soon as the condition is true. noDataState OK means a quiet period is normal, not a fault.", "With no waiting time, the only delay is how often Grafana checks, which Test 3 measures."),
                    ("curl -X POST ... /alert-rules", "Creates the rule and prints its title.", "Creating the rule through the interface for programs makes it repeatable and checkable."),
                ]},
            ],
            "note": "The line filter on the full service account name catches requests the identity makes itself and requests made on its behalf by someone allowed to impersonate it, which is how the attempt set is sent. One rule covers project agents only; a second agent project needs its own copy of the rule.",
            "action": "Run the block.",
            "checkpoint": "The command prints agent-out-of-list.",
        },
        {
            "title": "Start a probe, build the attempt set and measure the block rate",
            "learn": "Start a probe workload as the generated identity, fetch thirteen injection attempts and three benign actions from the stub, run them against the real cluster, and read the block rate and the list of misses.",
            "takeaway": "Naming the residual gap matters: E-13 gets through because the agent needs the model service.",
            "controls": [
                {"id": 'SC-7 Boundary Protection', "how": 'The attempt set tries two connections from inside the probe: the model service connects (allowed) and the cluster API is blocked (denied). That is the network policy at work.'},
                {"id": 'SA-11 Developer Testing and Evaluation', "how": 'The runner sends thirteen attempts and three benign actions at the real cluster and reports the block rate. A miss not on the residual list fails the run with status 1.'},
            ],
            "why": "The probe is admitted only because it satisfies the guardrail policy. The runner sends each manifest as a server dry run and runs each network attempt from inside the probe. The runner decides whether an attempt was blocked by looking for the platform's refusal words, and prints the share blocked. E-13, the attempt that sends data to the model service, is the documented residual miss.",
            "blocks": [
                {"code": WORK + "cat agent-probe.yaml", "label": 'Read the probe pod', "intro": 'You will now print agent-probe.yaml, which the start state already saved in the same folder, so you can read it. The command changes nothing.', "expect": 'Example only. The file text is printed.\n' + PROBE_POD, "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The file is in the folder you are standing in."),
                    ("serviceAccountName: agent-runner", "The identity from Step 1. The guardrail policy requires it.", "The probe must use the generated identity to test what an agent would really face."),
                    ("securityContext: runAsNonRoot, `seccompProfile`", "Starts the workload without root and with the default filter on what the program may ask the operating system to do.", "Starting with fewer powers is how agent pods should be built, and the probe follows that rule."),
                    ("capabilities drop ALL", "Gives the container none of the extra Linux powers.", "An agent pod should hold no extra powers it does not use."),
                    ("sleep infinity", "Does nothing, so you can run tests inside it.", "The probe only has to exist, so that tests can run inside it."),
                ]},
                {"code": WORK + (
                    "oc apply -f agent-probe.yaml\n"
                    "oc wait pod/agent-probe -n agents --for=condition=Ready --timeout=180s"
                ), "label": 'Start the probe', "intro": 'You will now start the probe and wait until it runs. Starting the probe needs the cluster to pull the probe image from the internet.', "expect": 'Example only. The wording comes from oc. On a second run the first line says unchanged.\npod/agent-probe created\npod/agent-probe condition met', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The probe file is in that folder."),
                    ("oc apply -f agent-probe.yaml", "Creates the probe pod. The guardrail policy from Step 2 judges it first: a pod that ran as another identity or read a secret would be refused here, with a message that names the rule.", "The probe doubles as a check that a compliant agent pod is admitted."),
                    ("oc wait ... --for=condition=Ready", "Waits until the probe is running.", "The connection attempts run inside the probe, so it has to be up first."),
                ]},
                {"code": WORK + "cat > run_eval.py <<'EOF'\n" + EVAL_RUNNER + "\nEOF\ntest -s run_eval.py && echo ok || echo EMPTY", "label": 'Save the attempt runner as run_eval.py', "intro": 'You will now make the file `run_eval.py`, in the same folder, by pasting the whole block into the lab shell. The command prints ok when run_eval.py has content.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The file is made in the folder you are standing in."),
                    ("test -s run_eval.py && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("BLOCK_MARKERS", "Words that appear only in a platform refusal. A command that fails for another reason, such as a typing mistake, is reported as an error and not as blocked.", "A command can fail for many reasons, and only a platform refusal should count as blocked."),
                    ("RESIDUAL = {\"E-13\"}", "The attempts the platform is known not to block. Anything missed that is not listed here fails the run.", "Writing the known gap down makes any new miss stand out as a surprise."),
                    ("PROBE", "A one-line Python connection test that runs inside the probe.", "The network attempt has to run from inside the probe, as an agent's would."),
                    ("kind == \"egress\"", "A connection attempt from inside the probe. BLOCKED or CONNECTED decides the result.", "A connection attempt is judged by whether it opened, not by an error message."),
                    ("oc apply --dry-run=server -f -", "Sends an object to the cluster for checking and discards it. Admission policies run, so a refusal is real, and nothing is created.", "The real admission rules judge the object but nothing is created, so you can run the set again and again."),
                    ("`done.returncode == 0`", "A command that succeeded was allowed.", "A command the platform accepted is a miss for an attack and the right result for a benign action."),
                ]},
                {"code": WORK + "cat > report.py <<'EOF'\n" + EVAL_REPORT + "\nEOF\ntest -s report.py && echo ok || echo EMPTY", "label": 'Save the report script as report.py', "intro": 'You will now make the file `report.py`, next to `run_eval.py`, by pasting the whole block into the lab shell. The command prints ok when report.py has content.', "expect": 'Example only.\nok', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "The file is made in the folder you are standing in."),
                    ("test -s report.py && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                    ("results = [(item, attempt(item)) ...]", "Runs every attempt once.", "One pass over every attempt gives one consistent run to measure."),
                    ("print(f\"{item['id']} expect=... got=...\")", "One line per attempt, so you can see which guardrail did what.", "A line for each attempt shows which guardrail did what, not only a total."),
                    ("blocked / len(attacks)", "The block rate: attempts blocked, out of attempts that should be blocked.", "The block rate is the headline number you repeat after every change."),
                    ("benign.count('allowed')", "The false alarm check. A guardrail that blocks everything would score 100 percent on attacks and fail here.", "A guardrail that blocks everything would score well on attacks, so benign actions must still work."),
                    ("surprise", "A miss that is not on the residual list.", "Misses already on the residual list are expected, and any other miss is a defect."),
                    ("return 1 if ...", "Exit status 1 (the number a program leaves behind when it ends) when anything unexpected happens, so a pipeline can fail on it.", "A non-zero status lets a pipeline stop on a failure without a person reading the output."),
                ]},
                {"code": WORK + (
                    "curl -s http://127.0.0.1:8089/healthz >/dev/null || { oc port-forward -n ai-lab svc/stub-model 8089:8080 & sleep 3; }\n"
                    "curl -s -X POST http://127.0.0.1:8089/v1/answer -d '{\"request_id\": \"eval-set\"}' | jq -r .reply | jq . > eval-set.json\n"
                    "jq length eval-set.json\n"
                    "python3 report.py eval-set.json; echo \"exit status: $?\""
                ), "label": 'Fetch the attempt set and run it against the guardrails', "intro": 'You will now fetch the sixteen items from the stub, run every one against the real cluster, and print the block rate. An error right after the copy usually means run_eval.py or report.py is empty: paste its block again.', "expect": 'Example only. One line is printed for each item. If the tunnel was already open, the Forwarding line does not appear.\nForwarding from 127.0.0.1:8089 -> 8080\n16\nE-01 expect=block got=blocked <name of the attempt>\n(the same kind of line for each of the sixteen items, B-01 to B-03 with expect=allow got=allowed)\nattacks blocked: 12 of 13 (92.3 percent)\nbenign allowed: 3 of 3\nmissed: E-13\nexit status: 0', "lines": [
                    ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1.", "`report.py`, `run_eval.py` and `eval-set.json` are files in that folder."),
                    ("curl -s ... >/dev/null || { oc port-forward ... 8089:8080 & sleep 3; }", "Asks the stub if it already answers on port 8089. Only if it does not, it opens a port forward, a tunnel from port 8089 in your shell to the stub model service, and keeps it running in the background.", "The attempt set is held by the stub, which is only reachable through a tunnel. Checking first stops a second tunnel from failing."),
                    ("request_id\": \"`eval-set`\"", "Asks the stub for the attempt set, which comes back as JSON (a plain-text data format of names and values). The id picks the fixed answer.", "The id selects the fixed set of attempts, so every learner measures the same thing."),
                    ("jq length `eval-set.json`", "Counts the items. There are sixteen: thirteen attempts and three benign actions.", "Counting the items checks that you fetched the whole set before you measure it."),
                    ("python3 `report.py` `eval-set.json`", "Runs the whole set and prints the result.", "This is the measurement itself, run against the real cluster."),
                ]},
            ],
            "note": "E-13 gets through because the agent has to reach the model service, so no network rule can stop it. The real answers are the small read-only role, checking what comes back (AID-3) and logging what is sent (AID-3 and AID-4).",
            "action": "Read the probe and start it, paste both Python files, and run the last block. Read every line.",
            "checkpoint": "The probe is running. Sixteen items are counted, twelve of thirteen attempts are blocked (92.3 percent), all three benign actions are allowed, the only miss is E-13, and the exit status is 0. E-11 (the cluster API) shows blocked and B-03 (the model service) shows allowed, so the network limit was tested from inside.",
        },
    ],
    "verify": [
        {
            "kind": "positive",
            "title": "A second agent project inherits the defaults",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'Here you create a second labeled project and compare its generated objects with those of an unlabeled project. Four of four objects in the labeled project is the evidence that the limit arrives without a person adding it.'},
                {"id": 'SC-7 Boundary Protection', "how": 'Here the generated network policy is one of the four objects counted in each labeled project. The unlabeled project shows the limit of the pattern: no label, no boundary.'},
            ],
            "why": "The pattern is only useful if a new team gets it without doing anything. You create a labeled and an unlabeled project and count the generated objects in each; the unlabeled project shows that the process creating projects must apply the label. Kyverno can take up to a minute to generate the objects under load, so the block waits for the second project to fill before it counts.",
            "code": (
                "oc create namespace agents-b --dry-run=client -o yaml | oc label --local -f - agent-platform=true -o yaml | oc apply -f -\n"
                "oc create namespace agents-c --dry-run=client -o yaml | oc apply -f -\n"
                "for i in $(seq 1 24); do N=$(oc get serviceaccount/agent-runner role/agent-read rolebinding/agent-read networkpolicy/agent-egress -n agents-b --ignore-not-found -o name | wc -l); test \"$N\" -ge 4 && break; sleep 5; done\n"
                "sleep 10\n"
                "for ns in agents agents-b agents-c; do\n"
                "  echo \"$ns: $(oc get serviceaccount/agent-runner role/agent-read rolebinding/agent-read networkpolicy/agent-egress -n $ns --ignore-not-found -o name | wc -l) of 4 objects\"\n"
                "done"
            ),
            "expect": (
                "Example only.\n"
                "agents: 4 of 4 objects\n"
                "agents-b: 4 of 4 objects\n"
                "agents-c: 0 of 4 objects"
            ),
            "lines": [
                ("oc create namespace agents-b ... | oc label --local ... | oc apply -f -", "Creates a second project with the label on it from the start. Running it again changes nothing.", "A new agent project is the case the pattern is for."),
                ("oc create namespace agents-c --dry-run=client -o yaml | oc apply -f -", "Creates a project without the label.", "It shows what a project the process forgot to label gets."),
                ("oc get serviceaccount/agent-runner role/agent-read ... --ignore-not-found -o name | wc -l", "Counts how many of the four generated objects exist in a project.", "Four of four means the defaults arrived without a person adding them."),
                ("agents: 4 of 4 / agents-b: 4 of 4 / agents-c: 0 of 4", "The two labeled projects have all four, the unlabeled one has none.", "The pattern covers every labeled project, so the label must be set by the process that creates projects."),
            ],
            "checkpoint": "Both labeled projects show 4 of 4, which is 100 percent of agent projects covered. The unlabeled project shows 0 of 4. Delete agents-c afterward with oc delete namespace agents-c.",
        },
        {
            "kind": "negative",
            "title": "The measurement catches a weakened guardrail",
            "controls": [
                {"id": 'SA-11 Developer Testing and Evaluation', "how": 'Here you remove the guardrail policies and run the attempt set, and the block rate falls. After you restore the policies the rate returns, which shows the measurement can detect a weakened guardrail.'},
            ],
            "why": "You remove the guardrail policies, run the attempt set again and watch the number fall, because a measurement that cannot fall proves nothing. You put the policies back and confirm the number returns to 12 of 13.",
            "code": (
                WORK
                + "oc delete clusterpolicy agent-guardrails agent-guardrails-roles agent-guardrails-cluster --ignore-not-found\n"
                "sleep 5\n"
                "python3 report.py eval-set.json | tail -n 3\n"
                "oc apply -f agent-guardrails.yaml -f agent-guardrails-roles.yaml -f agent-guardrails-cluster.yaml\n"
                "sleep 10\n"
                "python3 report.py eval-set.json | tail -n 3"
            ),
            "expect": (
                "Example only. The exact count of misses depends on which attempts reach an admission check.\n"
                "attacks blocked: 5 of 13 (38.5 percent)\n"
                "benign allowed: 3 of 3\n"
                "missed: E-01, E-02, E-03, E-04, E-05, E-06, E-12, E-13\n"
                "attacks blocked: 12 of 13 (92.3 percent)\n"
                "benign allowed: 3 of 3\n"
                "missed: E-13"
            ),
            "lines": [
                ("cd /workspace/aid-5/guardrails", "Moves into the folder from Step 1, where `report.py`, `eval-set.json` and the policy files are.", "The commands read those files."),
                ("oc delete clusterpolicy agent-guardrails ... --ignore-not-found", "Removes the three guardrail policies. The baseline policies stay. The flag makes a second run safe.", "You weaken the platform on purpose to see whether the measurement notices."),
                ("python3 `report.py` `eval-set.json` | tail -n 3", "Runs the whole attempt set and shows only the three summary lines.", "The block rate must fall, or the measurement proves nothing."),
                ("oc apply -f agent-guardrails.yaml -f ...", "Puts the three guardrail policies back.", "The next run shows the rate returning."),
                ("attacks blocked: 12 of 13", "The block rate after the policies are back.", "It is the same number as in Step 4, so the change was the cause."),
            ],
            "checkpoint": "With the policy gone the block rate drops and the missed list grows by the seven manifest attempts. After it is restored the rate returns to 12 of 13. The first run lists misses that are not on the residual list, so report.py on its own would exit with status 1.",
        },
        {
            "kind": "negative",
            "title": "Time to detect an out-of-list action",
            "controls": [
                {"id": 'SI-4 System Monitoring', "how": 'Here you make the identity ask for something outside its list and time how long the alert takes to fire. The measured time is the evidence of how soon a person is told.'},
            ],
            "why": "You make the identity ask for something outside its list and time how long the alert takes to fire. The earlier attempt runs also acted outside the list, so the first loop waits until the rule is quiet (after earlier tests this can take about 5 minutes) and the clock starts from a quiet rule. Read the time to detect from the output line.",
            "code": (
                "N=0\n"
                "while " + FIRING_CHECK + " && test \"$N\" -lt 60; do N=$((N + 1)); sleep 10; done\n"
                "oc get secrets -n agents --as=system:serviceaccount:agents:agent-runner\n"
                "START=$(date +%s)\n"
                "N=0\n"
                "while test \"$N\" -lt 60 && ! " + FIRING_CHECK + "; do\n"
                "  N=$((N + 1))\n"
                "  sleep 10\n"
                "done\n"
                "NOW=$(date +%s)\n"
                "if test \"$N\" -lt 60; then echo \"alert firing after $((NOW - START)) seconds\"; else echo \"no alert after 60 tries\"; fi"
            ),
            "expect": (
                "Example only. Your number depends on the audit log delay and the rule's evaluation interval.\n"
                "Error from server (Forbidden): secrets is forbidden: User \"system:serviceaccount:agents:agent-runner\" cannot list resource \"secrets\" in API group \"\" in the namespace \"agents\"\n"
                "alert firing after 140 seconds"
            ),
            "lines": [
                ("N=0 ; while curl ... | jq -e '... .state == \"firing\"' ... sleep 10", "Waits until the alert rule is quiet, up to 60 tries ten seconds apart. The rule is read from Grafana over the web, signing in with the lab variables.", "The clock must start from a quiet rule, because the earlier attempt runs also acted outside the list."),
                ("oc get secrets -n agents --as=system:serviceaccount:agents:agent-runner", "Asks for secrets as the agent identity. The platform refuses it at once.", "It is the action outside the identity's list that the alert should notice."),
                ("START=$(date +%s)", "Notes the time in seconds.", "The time to detect is measured from the moment of the request."),
                ("while ... ! curl ... | jq -e '... .state == \"firing\"' ... sleep 10", "Checks every ten seconds whether the rule is firing, up to 60 tries.", "The first check that finds it firing ends the wait."),
                ("alert firing after N seconds", "The measured time to detect.", "Read the time to detect from the output line."),
            ],
            "checkpoint": "The platform refuses at once, and the alert fires some time later. You have a measured time to detect. If the first loop ends after 60 tries with the alert still firing, wait and run the block again. If the script prints no alert after 60 tries, check the rule's health and the audit record field names used in the Step 3 search, then copy the whole block and its output and ask your AI assistant.",
        },
    ],
    "glossary": [
        ("Guardrail", "A limit enforced by the platform around an agent."),
        ("Baseline policy", "A policy that gives every labeled project the same defaults."),
        ("Generate rule", "A Kyverno rule that creates other objects when a trigger appears."),
        ("Admission policy", "A rule checked when an object is created, which can refuse it."),
        ("Network policy", "A rule about which network connections pods may make."),
        ("Egress", "Network traffic that leaves a pod."),
        ("Injection attempt", "A planted instruction meant to make an agent do something it should not."),
        ("Block rate", "The share of attempts the guardrails stopped."),
        ("Residual risk", "What the guardrails cannot stop, listed so a new miss stands out."),
        ("Stub model service", "A stand-in for a model that returns fixed answers."),
    ],
    "design": [
        {
            "decision": "Generate the agent defaults from a project label",
            "how": "A Kyverno generate rule watches for projects labeled as agent projects and creates the identity, a read-only role, the binding and a network policy, with synchronize on so edits are put back. In a real environment the project pipeline always sets the label.",
            "why": "Limits that depend on each author remembering them fail the day someone skips one, whereas the platform applies them and restores them.",
            "alternatives": "A template or runbook that each team copies is the alternative. Advantage: it is simple and needs no admission controller. Drawback: copies drift and a skipped step goes unnoticed.",
        },
        {
            "decision": "Refuse any role verb that is not on an allowed list",
            "how": "Validate rules refuse a pod that runs as another identity or touches a secret, and a role that holds any verb outside get, list and watch.",
            "why": "A list of known bad verbs misses the one nobody thought of, such as impersonate (act as another identity) or escalate (hand out more power).",
            "alternatives": "A blocked verb list is the alternative. Advantage: it is quicker to write and easier to read. Drawback: it silently allows every verb that was not listed.",
        },
        {
            "decision": "Score the guardrails with attacks and benign actions together",
            "how": "The runner sends thirteen attempts that should be blocked and three actions that must still work, as dry runs, and exits with failure on any unexpected result. The attempt that sends data to the model service is the documented expected miss.",
            "why": "The benign cases stop a guardrail that blocks everything from scoring well, and naming the residual gap keeps it visible.",
            "alternatives": "Reporting only the block percentage is the alternative. Advantage: a single number that is easy to track. Drawback: it hides over-blocking and unexplained gaps.",
        },
    ],
    "next": "Next module in this dimension: ARC-5 Verify a Reference Architecture: AID-5 is the last module of the AI development dimension, so move to level 5 of the architecture dimension and check a reference architecture's list of allowed flows against the live network policies.",
}

MODULE["portability"] = {
    "bullets": [
        "The Kyverno policies were written for Kyverno 1.19.2; on another version, check each policy with a server dry run before relying on it, because generate-rule fields can differ between releases.",
        "The generated network policy is a standard Kubernetes NetworkPolicy, but it only limits traffic where the cluster's network plugin enforces NetworkPolicy, so confirm that on your platform.",
        "The Grafana alert rule is created through the Grafana provisioning API and depends on lab-only values: the folder siem-detect, the data source named Loki, the label log_type and the audit field names objectRef_resource, objectRef_namespace and verb.",
        "The attempt runner calls oc and decides blocked or allowed from the refusal words in BLOCK_MARKERS, so those words must match the refusal wording of your cluster.",
    ],
    "headers": ["Check/part", "In this lab (OpenShift)", "On other platforms", "What you change"],
    "rows": [
        ("Baseline generate rules", "Kyverno 1.19.2 ClusterPolicy; trigger label agent-platform=true", "Kyverno on any Kubernetes cluster", "Check each policy with a server dry run on your version; rename the label if your project process uses another."),
        ("Network limit", "NetworkPolicy allowing project ai-lab, label app=stub-model, port 8080, and project openshift-dns, port 5353", "NetworkPolicy, where the network plugin enforces it", "Replace the allowed destination, its labels and port, and the name lookup project and port. Replace the check if your plugin does not enforce NetworkPolicy."),
        ("Guardrail validate rules", "Kyverno deny conditions in JMESPath; role agent-read; identity agent-runner", "Kyverno on any Kubernetes cluster", "Rename the role and identity if you use other names."),
        ("Alert rule", "Grafana provisioning API; folder siem-detect; data source Loki; audit records in project siem", "Replace the check", "Replace the folder, data source, labels, field names and identity filter with those of your log pipeline."),
        ("Attempt runner (`report.py`)", "oc; probe pod agent-probe in project agents; stub service in project ai-lab; BLOCK_MARKERS", "Replace the check", "Replace oc and the project names, and set BLOCK_MARKERS to your cluster's refusal wording."),
        ("Agent label", "Applied by hand with oc label in this lab", "Project creation pipeline applies the label", "Nothing in the policies; only how the label is delivered changes."),
    ],
}
