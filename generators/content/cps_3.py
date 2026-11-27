"""CPS-3: Least-Privilege Roles and Baselines (engineering track, cloud and platform security, level 3)."""

NIST = "nist-sp-800-53r5-full.md"


def L(*lines: str) -> str:
    return "\n".join(lines)


def FILE(name: str, body: str) -> str:
    """A heredoc block that writes one file in the module folder (quoted EOF keeps every $ literal)."""
    return L("cd /workspace/cps-3", f"cat > {name} <<'EOF'", body, "EOF", f"wc -l {name}")


def HEREDOC(name: str, body: str) -> str:
    """The heredoc lines only (no cd, no line count), for blocks that also run commands."""
    return L(f"cat > {name} <<'EOF'", body, "EOF", f'test -s {name} || echo "EMPTY: type the block again"')


def CDROW(what: str):
    return ("cd ...", "Moves into the module folder from Step 1, " + what, "Every block starts in the folder that holds its files, so it works on its own.")


def CATROW(name: str):
    return (f"cat > {name} <<'EOF' ... EOF", f"Writes everything between the first line and the line EOF into {name}. The quotes around EOF keep every dollar sign and bracket exactly as typed.", "You need no editor: one paste makes the whole file.")


GATE = L(
    "import json, sys",
    "",
    "def problems(obj):",
    "    kind = obj.get(\"kind\", \"\")",
    "    name = obj.get(\"metadata\", {}).get(\"name\", \"?\")",
    "    if kind in (\"Role\", \"ClusterRole\"):",
    "        for rule in obj.get(\"rules\", []):",
    "            for field in (\"verbs\", \"resources\", \"apiGroups\"):",
    "                if \"*\" in rule.get(field, []):",
    "                    yield f\"wildcard in {field} of {kind}/{name}\"",
    "    if kind in (\"RoleBinding\", \"ClusterRoleBinding\"):",
    "        if obj.get(\"roleRef\", {}).get(\"name\") == \"cluster-admin\":",
    "            yield f\"cluster-admin granted by {kind}/{name}\"",
    "    if kind == \"Deployment\":",
    "        for c in obj[\"spec\"][\"template\"][\"spec\"].get(\"containers\", []):",
    "            sc = c.get(\"securityContext\", {})",
    "            if sc.get(\"privileged\"):",
    "                yield f\"privileged container {c['name']} in {name}\"",
    "            if sc.get(\"allowPrivilegeEscalation\") is not False:",
    "                yield f\"{c['name']} in {name} allows privilege escalation\"",
    "",
    "text = sys.stdin.read()",
    "decoder = json.JSONDecoder()",
    "docs, at = [], 0",
    "while at < len(text):",
    "    if text[at].isspace():",
    "        at += 1",
    "        continue",
    "    obj, at = decoder.raw_decode(text, at)",
    "    docs.extend(obj.get(\"items\", []) if obj.get(\"kind\") == \"List\" else [obj])",
    "found = [p for o in docs for p in problems(o)]",
    "if not docs:",
    "    found = [\"no input to check\"]",
    "for p in found:",
    "    print(\"FAIL\", p)",
    "print(\"gate:\", \"FAIL\" if found else \"PASS\")",
    "sys.exit(1 if found else 0)",
)

import textwrap

MODULE = {
    "id": "CPS-3",
    "slug": "Least",
    "title": "Least-Privilege Roles and Baselines",
    "draft": (
        "Commands follow the Kubernetes and OpenShift documentation for roles, role bindings, oc auth can-i, oc policy who-can and NetworkPolicy but have not yet run in the lab. "
        "The review gate reads JSON from oc create --dry-run=client -f FILE -o json. Whether a file with several documents prints one List or one object per document is not confirmed, so the gate reads any number of JSON objects and also unpacks a List; it fails on empty input. "
        "The network test uses the bash /dev/tcp feature and the timeout command inside the report-app container (checked by the start state) so the module does not depend on curl in the image. "
        "With the default-deny rule in place, name lookup is blocked as well as the connection, so the test fails at the lookup or at the connection; both count as blocked. "
        "The edit role used for the starting binding is the OpenShift built-in aggregated role; its exact permissions depend on the release, which is why Step 1 measures it instead of listing it. "
        "Step 5 uses aws iam simulate-custom-policy with the policy passed inline as one JSON string (the AWS CLI reference documents inline strings for --policy-input-list, not file://), so it needs the iam:SimulateCustomPolicy permission on the learner identity (terraform/iam_learner_guard.tf adds it when a learner user or role is named). The call creates and changes nothing. The decision values allowed and implicitDeny follow the AWS CLI reference; the output has not been captured from a live account."
    ),
    "controls": ["AC-6", "SC-7", "CM-6"],
    "mentions": ["CM-3", "CM-7", "AC-3"],
    "unit_values_ok": ["3 seconds", "10 minutes"],
    "minutes": {"hands_on": 50, "verify": 16},
    "tools": [
        "OpenShift Container Platform",
        "Kubernetes RBAC and NetworkPolicy (included with OpenShift)",
        "oc",
        "jq",
        "python3",
        "AWS CLI (iam simulate-custom-policy, no changes made)",
    ],
    "tool_why": True,
    "terms_at_end": True,
    "hide_draft": True,
    "hover": True,
    "diagrams": [
        {
            "id": "least",
            "title": "A review gate stands in front of a minimal role",
            "caption": "This is the lab (test) setup. The service account report-sa starts with a broad binding. You check what report-sa can do, write a minimal role, pass it through a review gate, add a network rule and a hardened security context, then test a scoped cloud policy by simulation. In production the review gate runs in the pipeline before every merge and deploy, and each approved network flow has its own reviewed rule. New parts are drawn with thick lines.",
            "per_step": True,
            "rankdir": "TB",
            "columns": [["gate", "iam"], ["role", "broad", "sa", "app"], ["hardened", "back", "deny"]],
            "font_scale": 1.5,
            "ranksep": 0.3,
            "nodesep": 0.2,
            "max_height_in": 6.6,
            "fixed_layout": True,
            "step_notes": {
                1: "The service account report-sa runs the report app in the namespace rbac-lab and holds a broad binding. You only measure what it can do, with questions you send to the cluster.",
                2: "You write the review gate in your lab shell, a script that fails on cluster-admin grants and wildcard verbs. It reads the files and live objects that you pipe into it.",
                3: "The minimal role replaces the broad binding on report-sa in rbac-lab. The gate checks the role file before you send it to the cluster.",
                4: "A default-deny rule blocks the report app from calling the backend until another rule allows it, and a hardened security context removes extra powers from its container.",
                5: "A scoped cloud policy file in your lab shell is tested by simulation: one read is allowed and every other action is denied.",
            },
            "zones": [
                {"id": "ws", "icon": "brands/gnubash", "label": "Your lab shell", "kind": "boundary"},
                {"id": "cluster", "icon": "aws/group-AWS-Cloud", "label": "Your cluster (OpenShift, in AWS)", "kind": "boundary"},
                {"id": "ns", "icon": "k8s/ns", "label": "Namespace rbac-lab", "parent": "cluster", "kind": "group"},
            ],
            "key": {"brands/gnubash": "Shell session", "aws/group-AWS-Cloud": "AWS Cloud", "k8s/ns": "Kubernetes namespace", "brands/python": "Python script", "k8s/sa": "Kubernetes service account", "k8s/rb": "Kubernetes role binding", "k8s/role": "Kubernetes role", "k8s/deploy": "Kubernetes deployment", "k8s/svc": "Kubernetes service", "k8s/netpol": "Kubernetes network policy", "brands/json": "JSON policy file"},
            "nodes": [
                {"id": "gate", "icon": "brands/python", "title": "Review gate", "sub": "Python script review_gate.py, fails on bad grants", "zone": "ws", "kind": "warn", "s": 2},
                {"id": "sa", "icon": "k8s/sa", "title": "Service account", "sub": "Kubernetes service account report-sa", "zone": "ns"},
                {"id": "broad", "icon": "k8s/rb", "title": "Broad role binding", "sub": "Kubernetes role binding report-sa- edit", "zone": "ns", "kind": "bad", "until": 3},
                {"id": "role", "icon": "k8s/role", "title": "Minimal role", "sub": "Kubernetes role and binding report- reader, get and list on pods only", "zone": "ns", "kind": "ok", "s": 3},
                {"id": "app", "icon": "k8s/deploy", "title": "Report app", "sub": "Kubernetes deployment report- app", "zone": "ns"},
                {"id": "back", "icon": "k8s/svc", "title": "Backend service", "sub": "Kubernetes service backend, port 8080", "zone": "ns"},
                {"id": "deny", "icon": "k8s/netpol", "title": "Default-deny network policy", "sub": "Kubernetes network policy default-deny", "zone": "ns", "kind": "ok", "s": 4},
                {"id": "hardened", "title": "Hardened security context", "sub": "Patch on report-app: non-root, no extra powers", "zone": "ns", "kind": "ok", "s": 4},
                {"id": "iam", "icon": "brands/json", "title": "Scoped cloud policy", "sub": "JSON file report- policy.json, tested by simulation", "zone": "ws", "kind": "ok", "s": 5},
            ],
            "edges": [
                {"a": "broad", "b": "sa", "label": "Grants too much", "kind": "bad", "until": 3},
                {"a": "role", "b": "sa", "label": "Grants only reads", "kind": "ok", "s": 3},
                {"a": "gate", "b": "role", "label": "Checks first", "s": 3},
                {"a": "gate", "b": "app", "label": "Checks live", "s": 2},
                {"a": "sa", "b": "app", "label": "Runs as"},
                {"a": "app", "b": "back", "label": "Calls", "until": 4},
                {"a": "deny", "b": "back", "label": "Blocks calls to", "kind": "ok", "s": 4},
                {"a": "hardened", "b": "app", "label": "Limits", "kind": "ok", "s": 4},
                # Hidden arrows that only fix the left-to-right order inside a row.
                {"a": "gate", "b": "iam", "flat": True, "until": 0},
                {"a": "role", "b": "broad", "flat": True, "until": 0},
                {"a": "hardened", "b": "back", "flat": True, "until": 0},
            ],
            "why_built": (
                "You work in lab shell on your laptop, as before, and the review gate is a script that runs there, so you can run it before anything reaches the cluster. "
                "The report app, its service account, the backend and the rules all live in one namespace, rbac-lab, so every role and network rule you write affects only that namespace. "
                "The app and the backend run side by side, so the network rule has a real call to block. "
                "The service account is the identity the cluster checks when the app asks to read something, and the review gate sits in front of the role file. You ask the cluster questions with oc auth can-i, so you can see a permission change before and after. "
                "This module adds a gate and four protections to the workload layout from CPS-2, so you now write the files that module only applied."
            ),
            "setup": [
                ("Review gate", "A script in your lab shell", "You can run it before anything is sent to the cluster, and again on the live workload."),
                ("Service account report-sa", "The namespace rbac-lab", "The cluster checks this identity when the app asks to read something, so its role decides what the app can do."),
                ("Roles and bindings", "The namespace rbac-lab", "A role inside one namespace keeps a mistake inside that namespace."),
                ("Report app and backend", "The namespace rbac-lab", "Two programs side by side give the network rule a real call to block."),
                ("Network and security settings", "Applied to the report app in rbac-lab", "They act at the pod and the container, which are the places the app could do harm."),
                ("Scoped cloud policy", "A JSON file in your lab shell, tested by a call to AWS that changes nothing", "The simulation answers allowed or denied for each action, so you prove the scope without creating anything."),
            ],
            "reading": [
                "1. Review gate: a Python script in your lab shell that fails on wildcards, cluster-admin grants and privilege escalation.",
                "2. Service account: the Kubernetes identity report-sa that the report app runs as, in the namespace rbac-lab.",
                "3. Broad role binding: report-sa-edit, the starting grant that gives report-sa too much. It is removed in Step 3.",
                "4. Minimal role: the role and binding report-reader, which allow only get and list on pods.",
                "5. Report app: the Kubernetes deployment report-app that runs as the service account.",
                "6. Backend service: the Kubernetes service backend on port 8080, which the report app calls.",
                "7. Default-deny network policy: a rule that blocks all traffic to and from the pods in rbac-lab until another rule allows it.",
                "8. Hardened security context: a patch on report-app that makes it run as non-root with no extra powers.",
                "9. Scoped cloud policy: the JSON file report-policy.json in your lab shell, tested by simulation.",
            ],
        },
    ],
    "prereq": ["ENG-0 Terminal, Git and Your Lab (running oc commands in lab shell, reading their output, and making a file with a heredoc)"],
    "lab_needs": [],
    "lab": {
        "start": "lab start cps-3",
        "env": [],
    },
    "requirement": (
        "A regulated system must give each program only the permissions it needs, block network traffic that nobody approved, and run "
        "each container (a sealed box holding one program) with no extra powers on the node (a server in the cluster). In this module you write all three for one workload (a program the cluster runs): a minimal role "
        "for its service account (the identity a program runs as), a default-deny network policy (a rule that blocks all traffic "
        "to and from a pod (one or more containers running together) unless another rule allows it) and a hardened security context (the safety settings on a container). You also say what a scoped cloud policy must allow, pick the matching one of two AI-written versions, and test it by simulation. You check each with questions the "
        "cluster or the simulator can answer, and you pass your role files through a review gate (a check that fails when the work is not acceptable)."
    ),
    "requirement_bullets": [
        "Purpose: give each program only the permissions it needs and enforce that at the network and container level (AC-6, SC-7, CM-6).",
        "You write a minimal RBAC role, check it with a review gate that exits with 1 on a wildcard or cluster-admin grant, and confirm before-and-after with oc auth can-i.",
        "You apply a default-deny network policy and a hardened security context, and verify that a call is blocked and the gate now passes.",
        "You say what a scoped AWS IAM policy must allow, pick the matching one of two AI-written versions, and test it by simulation: one read is allowed and all other actions are denied.",
    ],
    "objectives": [
        {"label": "Skill", "text": "Measure what a service account can do, write a minimal role and pass it through a review gate, close the network with a default-deny policy, harden the container settings, and test a scoped cloud policy by simulation."},
        {"label": "Tools", "text": "`oc auth can-i` and `oc policy who-can` measure cluster permissions. The review gate script refuses wildcards and cluster-admin grants. `oc` applies RBAC and NetworkPolicy. The AWS CLI simulates a cloud policy without creating anything."},
        {"label": "Security Function", "text": "Blocks excess access. A review gate stops a wildcard or cluster-admin grant before it reaches the cluster. A default-deny rule blocks traffic with no approved rule. A security context removes powers the container never uses."},
        {"label": "NIST AC-6 Least Privilege", "text": "`oc auth can-i` and `oc policy who-can` measure what the account may do. A minimal RBAC role replaces a broad binding. The review gate refuses wildcards and cluster-admin grants. An AWS IAM policy is tested by simulation."},
        {"label": "NIST SC-7 Boundary Protection", "text": "A Kubernetes NetworkPolicy with an empty pod selector blocks all traffic in both directions until another rule allows it. Step 4 applies it, and Verify Test 3 proves a call is blocked."},
        {"label": "NIST CM-6 Configuration Settings", "text": "A pod and container security context sets the most restrictive mode the app can run with. The review gate reads the live workload for privilege escalation and checks the result."},
    ],
    "intent_at_end": True,
    "mapping": [
        {
            "control": "AC-6 Least Privilege",
            "plain": "Give users and programs only the access they need to do their assigned tasks.",
            "source": "NIST",
            "tool": "Kubernetes RBAC roles and role bindings, measured with oc auth can-i and oc policy who-can, the review gate script, and an AWS IAM policy tested with aws iam simulate-custom-policy. Explained in sections 2.1 and 2.2.",
            "covered": "Section 3, Steps 1 and 3: measure, then replace a broad binding with a minimal role. Section 3, Step 2: the review gate refuses cluster-admin and wildcards. Section 3, Step 5: a scoped cloud policy allows one read and denies the rest. Section 4, Tests 1 and 2.",
            "cite": [
                {"file": NIST, "quote": "Employ the principle of least privilege, allowing only authorized accesses for users (or processes acting on behalf of users) that are necessary to accomplish assigned organizational tasks"},
            ],
        },
        {
            "control": "SC-7 Boundary Protection",
            "plain": "Control traffic at the boundaries. The quoted requirement is from the SC-7(5) enhancement: deny traffic by default and allow it only by exception.",
            "source": "NIST",
            "tool": "Kubernetes NetworkPolicy, enforced by the OVN-Kubernetes network plugin (the cluster part that carries and filters pod traffic). Explained in section 2.3.",
            "covered": "Section 3, Step 4: write a default-deny network policy. Section 4, Test 3: a call is blocked.",
            "cite": [
                {"file": NIST, "quote": "Deny network communications traffic by default and allow network communications traffic by exception"},
            ],
        },
        {
            "control": "CM-6 Configuration Settings",
            "plain": "Establish secure settings for components, at the most restrictive mode that still lets them work.",
            "source": "NIST",
            "tool": "A pod and container security context, patched in with oc and checked by the review gate. Explained in sections 2.2 and 2.3.",
            "covered": "Section 3, Step 4: set a hardened security context. Section 3, Steps 2 and 4: the gate reads it back from the live workload.",
            "cite": [
                {"file": NIST, "quote": "Establish and document configuration settings for components employed within the system that reflect the most restrictive mode consistent with operational requirements"},
            ],
        },
    ],
    "intent": [
        {
            "control": "AC-6 Least Privilege",
            "feared": "A program holds far more permission than its job needs, and a flaw in the program becomes a flaw in the whole namespace.",
            "scope": "Every service account the team creates, and every binding that grants it a role.",
            "question": "What can this service account do today, who else can do the same, and what is the least it needs?",
            "evidence": "The can-i results for a list of actions, the who-can answer for a sensitive action, and the role file that passed the review gate.",
            "sufficient": "The role lists only the verbs and resources the program uses, with no wildcard and no cluster-admin grant.",
            "tieoff": "Someone reviews role files before they are applied, and a refused file is fixed and not forced through. Changes go through change control (CM-3).",
            "tool": "oc auth can-i and oc policy who-can measure (Steps 1 and 3), the review gate (Step 2) refuses bad grants, and a simulation (Step 5) tests a cloud policy.",
        },
        {
            "control": "SC-7 Boundary Protection",
            "feared": "Any pod in the namespace can reach any other pod, so one compromised pod can probe everything near it.",
            "scope": "Traffic between pods in the namespace, in both directions.",
            "question": "Which calls between pods are approved, and what happens to a call that is not on the list?",
            "evidence": "The network policy file and a call that fails because no rule allows it.",
            "sufficient": "A default-deny rule selects every pod for both directions, and each approved flow is added as its own rule. This module writes only the default-deny.",
            "tieoff": "A new flow is added as a reviewed rule, never by removing the default-deny.",
            "tool": "A NetworkPolicy with an empty pod selector (Step 4) and a blocked call (Test 3).",
        },
        {
            "control": "CM-6 Configuration Settings",
            "feared": "A container runs with settings nobody chose, such as the power to gain more privilege than it started with.",
            "scope": "Every container in the workload.",
            "question": "Which security settings does this container carry, and does the live workload still carry them?",
            "evidence": "The security context read back from the live workload and the gate result.",
            "sufficient": "The settings come from a file, are applied by command, and are checked by script. NIST leaves the choice of common secure configurations to the organization; CPS-2 ran a scan, and this module checks the live workload itself.",
            "tieoff": "A workload that fails the check is fixed before it is accepted.",
            "tool": "A security context patch and the gate run on the live workload (Step 4).",
        },
    ],
    "terms": [
        ("Service account", "An identity for a program instead of a person."),
        ("Workload", "A program the cluster runs, such as the report app. Running workloads is what the cluster is for."),
        ("Cluster", "A group of servers that work together as one system. Here it is your own OpenShift cluster in AWS."),
        ("Node", "One server in the cluster. Your lab cluster has a single node."),
        ("Pod", "The smallest running unit on the cluster: one or more containers together."),
        ("Container", "A sealed box that holds one program and everything it needs to run, so it runs the same way anywhere."),
        ("Deployment", "A cluster object that keeps a set number of copies of a program running and replaces them when you change it."),
        ("Role", "A list of allowed actions on named kinds of object."),
        ("Role binding", "The link that gives a role to a user or a service account."),
        ("Wildcard", "The star (*) that stands for every verb, resource or group."),
        ("Script", "A text file of commands or code that the computer runs from top to bottom."),
        ("Pipeline", "An automated sequence of tasks that runs without a person at the keyboard."),
        ("Exit code", "A number a command leaves behind when it ends. 0 means success; anything else means a problem."),
        ("JSON", "A plain-text data format of names and values written inside curly braces. oc can print it and jq can read it."),
        ("YAML", "A plain-text format for settings: lines of name: value, with indentation to show what belongs to what."),
        ("jq", "A command-line tool that reads JSON and picks out the fields you ask for."),
        ("oc", "The OpenShift command-line tool. You type oc, then a verb such as get, then what it acts on."),
        ("Python", "A programming language. The review gate is a short Python script that needs nothing installed."),
        ("NetworkPolicy", "A rule about which traffic pods may send and receive."),
        ("Ingress", "Network traffic arriving at a pod."),
        ("Egress", "Network traffic leaving a pod."),
        ("Dry run", "A check that reads and validates a file without making any change."),
        ("Patch", "A small file of changes merged into an object that already exists. The rest of the object stays as it was."),
        ("Rollout", "The replacement of old pods by new ones after you change a deployment."),
        ("Security context", "The safety settings on a pod or container, such as which user it runs as and which extra powers it keeps."),
        ("Capability", "One slice of root power that a container can keep or drop."),
        ("Root", "The all-powerful account on a computer. A program that runs as root can change almost anything."),
        ("Variable", "A named value in the shell. A dollar sign in front of the name means use its value."),
        ("Verb", "One action in a role, such as get, list, create or delete. A wildcard verb (*) means every action."),
        ("IAM policy", "A JSON document that lists which cloud actions are allowed on which cloud resources. Anything not allowed is denied."),
        ("Simulation", "A call to AWS that asks whether a policy would allow an action, without doing the action or creating anything."),
        ("Bucket", "A named container for files (objects) in AWS storage."),
        ("cluster-admin", "The built-in role that allows every action on every object in the cluster."),
        ("Review gate", "A check that runs before work is accepted and fails when the work breaks a rule."),
        ("oc auth can-i", "A command that asks the cluster whether a user or service account may do one action. It answers yes or no without doing it."),
        ("who-can", "A command (oc policy who-can) that lists every user and account that may do one action."),
        ("Default-deny", "A network policy that selects every pod and lists no allowed traffic, so everything is blocked until another rule allows it."),
        ("Heredoc", "A way to make a file by pasting its text between a first line such as cat > name <<'EOF' and a last line that says EOF."),
        ("Privilege escalation", "A process gaining more permission than it started with."),
        ("implicitDeny", "The AWS answer that no statement allows the action, so it is denied."),
        ("ARN", "The full name of one cloud resource in AWS, such as a bucket or a folder in it."),
    ],
    "concepts": [
        {
            "heading": "2.1 Measure first, then write the role",
            "controls": [
                {"id": "AC-6 Least Privilege"},
            ],
            "paras": [
                {"bullets": [
                    "Least privilege is a measurement before it is a file: a role written from memory may still allow more than intended.",
                    "The measure-first routine has four stages: ask the cluster what the account can do now, decide what it should do, write a role that grants exactly that, and ask again.",
                ]},
                {
                    "control": "AC-6: Least Privilege",
                    "text": "The control asks the organization to employ the principle of least privilege, allowing only authorized accesses for users, or processes acting on behalf of users, that are necessary to accomplish assigned organizational tasks. This is done using:",
                },
                {"bullets": [
                    "oc auth can-i: asks the cluster whether the service account report-sa may do one action, so you can measure its access before and after the fix.",
                    "oc policy who-can: lists every user and account that may do one action, which shows who else holds a power such as reading secrets.",
                    "The review gate script: refuses wildcards and cluster-admin grants in role files and in the live workload, so an over-broad grant is stopped before it is applied.",
                    "aws iam simulate-custom-policy: tests a cloud policy that allows one read, and shows that every other action is denied, without creating anything.",
                ]},
                "The table below shows the two questions you ask the cluster and what a good answer looks like:",
            ],
            "table": {
                "headers": ["Question", "Command", "What a good answer looks like"],
                "rows": [
                    ("May this account do X?", "oc auth can-i X --as=ACCOUNT", "yes for needed actions, no for everything else"),
                    ("Who may do X?", "oc policy who-can X", "the report account is not listed for sensitive actions"),
                ],
            },
        },
        {
            "heading": "2.2 Why a review gate",
            "paras": [
                {"bullets": [
                    "A review gate is a script that reads a file before it is applied and exits with 1 when the file breaks a rule.",
                    "The gate in this module refuses a wildcard in a role's verbs, resources or API groups, and any binding to cluster-admin.",
                    "The gate also reads a running workload and refuses a container that may gain extra privilege.",
                    "The negative tests feed the gate bad files and show it refusing them.",
                ]},
            ],
            "production": "In the real environment the gate runs in the pipeline before every merge and again before every deploy, so a person cannot skip it. The lab runs it by hand so you see its output.",
        },
        {
            "heading": "2.3 The network rule and the container settings",
            "controls": [
                {"id": "SC-7 Boundary Protection"},
                {"id": "CM-6 Configuration Settings"},
            ],
            "paras": [
                {"bullets": [
                    "A default-deny network policy blocks traffic that no rule allows.",
                    "A security context removes powers the container does not need.",
                    "A pod cut off from the network and with no extra powers does little harm if the program inside it is flawed.",
                ]},
                {
                    "control": "SC-7: Boundary Protection",
                    "text": "The control asks the organization to monitor and control communications at the external and key internal managed interfaces of the system, and to connect to external networks only through managed interfaces. The enhancement SC-7(5), which this module follows, asks to deny network communications traffic by default and allow it by exception. This is done using:",
                },
                {"bullets": [
                    "A default-deny NetworkPolicy: blocks all traffic in both directions for every pod in the namespace rbac-lab, so nothing is allowed unless a rule says so.",
                    "A separate rule for each approved flow, added later: allows one reviewed flow without removing the default-deny.",
                ]},
                {
                    "control": "CM-6: Configuration Settings",
                    "text": "The control asks the organization to establish and document configuration settings in the most restrictive mode consistent with operational requirements, and to implement and monitor them. NIST leaves the choice of common secure configurations to the organization. This is done using:",
                },
                {"bullets": [
                    "A security context patch: sets the report app to run as non-root, with no privilege escalation, a read-only file system and no extra capabilities.",
                    "The review gate: reads the settings back from the live workload and fails if privilege escalation is still allowed.",
                ]},
            ],
        },
    ],
    "steps": [
        {
            "title": "Measure what the service account can do today",
            "learn": "Running oc auth can-i and oc policy who-can shows what the account may do and who else holds the same power. These are the before answers that prove the fix worked.",
            "takeaway": "Read what the account can do before you change it.",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'You ask the cluster what report-sa may do and who else may read secrets. The answers show how far the account is from least privilege.'},
            ],
            "why": "The app only needs to read pods in its own namespace. Find out whether the service account of the app can also read secrets, and who else holds that power.",
            "blocks": [
                {
                    "code": L(
                        "mkdir -p /workspace/cps-3 && cd /workspace/cps-3",
                        "SA=system:serviceaccount:rbac-lab:report-sa",
                        "oc auth can-i get secrets -n rbac-lab --as=$SA",
                        "oc policy who-can get secrets -n rbac-lab",
                    ),
                    "label": 'Measure what the service account can do',
                    "intro": 'You will now ask the cluster what the service account report-sa may do and who else may read secrets.',
                    "expect": 'Example only. Your lists and names will differ.\nyes\nresourceaccessreviewresponse.authorization.openshift.io/<unknown>\nNamespace: rbac-lab\nVerb:      get\nResource:  secrets\n\nUsers:  ...\n        system:serviceaccount:rbac-lab:report-sa',
                    "lines": [
                        ("mkdir -p ... && cd ...", "Makes a folder for this module and moves into it, so files from other modules cannot collide with yours. The folder persists between lab sessions.", "Gives this module its own folder, so the gate and the role files you write later stay together."),
                        ("SA=system:serviceaccount:rbac-lab:report-sa", "Keeps the full name of the service account in a shell variable (a named value that later commands can use).", "Saves typing the long name each time, and makes sure every question asks about the same account."),
                        ("oc auth can-i get secrets --as=$SA", "Asks about one sensitive action. --as asks the question as that account. The answer is yes or no.", "Secrets hold passwords, so this is the power most worth removing. The answer is your before value."),
                        ("oc policy who-can get secrets", "Lists every user and account that may read secrets in the namespace.", "Shows who else has the same power, so you know how far the problem reaches beyond this one account."),
                    ],
                }
            ],
            "action": "Run the commands and note that the account can read secrets, which it should not.",
            "checkpoint": "The account can read secrets, and report-sa appears in the who-can list. That is the problem you fix.",
        },
        {
            "title": "Write the review gate",
            "learn": "A gate that refuses wildcards and cluster-admin grants and exits with 1 lets you check every role and binding before it reaches the cluster.",
            "takeaway": "A gate that exits with 1 can stop a bad file in a pipeline.",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'The gate refuses wildcards and cluster-admin bindings, the two broadest grants. Its exit code can stop a file before it is applied.'},
                {"id": 'CM-6 Configuration Settings', "how": 'The gate also reads the live workload for a privileged container and for privilege escalation. It prints FAIL for report-app until Step 4 fixes the settings.'},
            ],
            "why": "Write the gate before the role, so the role has something to pass. The script reads JSON from a file or a live workload and prints FAIL for a wildcard, a cluster-admin grant or extra powers. A non-zero exit code is how a pipeline knows to stop.",
            "blocks": [
                {
                    "code": FILE("review_gate.py", GATE),
                    "label": 'Save the review gate script',
                    "intro": 'You will now make review_gate.py in the folder from Step 1. Paste the whole block at once. The only output is the line count.',
                    "expect": f'Example only. The count is the number of lines you pasted.\n{len(GATE.splitlines())} review_gate.py',
                    "lines": [
                        CDROW("where the files of this module live."),
                        CATROW("review_gate.py"),
                        ("wc -l review_gate.py", "Counts the lines of the file.", "A quick check that the whole paste arrived."),
                        ("def problems(obj)", "A Python function that hands back one text line for each problem it finds in one object.", "One function holds every rule, so adding a rule later means adding lines in one place."),
                        ("kind in (\"Role\", \"ClusterRole\")", "Looks at the rules of a role.", "Roles are where a wildcard can hide, so the gate reads their rules first."),
                        ("\"*\" in rule.get(field, [])", "A wildcard in verbs, resources or API groups (sets of object kinds) means every action, every kind or every group.", "A star would let the account do anything, which is the opposite of a minimal role."),
                        ("roleRef ... \"cluster-admin\"", "Refuses any binding that hands out the cluster-admin role.", "Binding the account to that role would hand over every permission at once, so the gate refuses it by name."),
                        ("kind == \"Deployment\"", "Also reads a workload so Step 4 can be checked.", "Lets the same gate check the live workload in Step 4, so one script covers files and running objects."),
                        ("sc.get(\"privileged\")", "Refuses a container that has node-level power.", "A privileged container has node-level power, so it should never pass review."),
                        ("allowPrivilegeEscalation\") is not False", "Refuses a container that does not say, in writing, that it may not gain more privilege.", "A missing setting counts the same as allowed, so the file must state the safe value. That is why the gate fails on report-app until Step 4."),
                        ("decoder.raw_decode(text, at)", "Reads JSON objects one after another from the input. oc may print one object for each document in a file, or one List; both work.", "The gate is fed whatever oc prints, so it must cope with both shapes of output."),
                        ("if not docs", "Fails when nothing was read, so an empty input can never pass.", "A gate that passes on nothing would hide a broken pipe, so empty input is a failure."),
                        ("sys.exit(1 if found else 0)", "Exits with 1 when anything failed. A pipeline stops on a non-zero exit.", "A pipeline or a person can only stop on a failure if the script says so with its exit code."),
                    ],
                },
                {
                    "code": L(
                        "cd /workspace/cps-3",
                        "oc get deployment report-app -n rbac-lab -o json | python3 review_gate.py",
                        "echo \"exit code: $?\"",
                    ),
                    "label": 'Run the gate on the live workload',
                    "intro": 'You will now pass the live report app to your gate and print its exit code. An error right after the copy usually means review_gate.py is empty: paste the previous block again.',
                    "expect": 'Example only. The exact FAIL lines depend on the live workload.\nFAIL report-app in report-app allows privilege escalation\ngate: FAIL\nexit code: 1',
                    "lines": [
                        CDROW("where review_gate.py is."),
                        ("oc get deployment report-app -o json", "Reads the live workload as JSON.", "Gets the live workload, so the gate checks what is running and not what a file says."),
                        ("| python3 review_gate.py", "Passes it to the gate on standard input (the stream a program reads its data from).", "Hands that JSON to your gate without saving a file."),
                        ("echo \"exit code: $?\"", "Prints the exit code of the gate. $? is the exit code of the last command.", "Shows the result the way a pipeline would see it, as a number."),
                    ],
                },
            ],
            "tip": "Keep review_gate.py in git, so any change to the gate is reviewed.",
            "action": "Paste the first block to make review_gate.py, then run the second block.",
            "checkpoint": "The gate prints FAIL for report-app (it does not forbid privilege escalation) and the exit code is 1. You fix that in Step 4.",
        },
        {
            "title": "Write the minimal role and replace the broad binding",
            "learn": "Gating a role that allows only get and list on pods, then removing the broad binding, shows in the can-i answers exactly what changed.",
            "takeaway": "A role that only reads pods leaves the app working and the secrets out of reach.",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'The role lists only get and list on pods, and the broad binding is removed. The can-i answers then match what the app does.'},
            ],
            "why": "The app lists and reads pods and does nothing else. The role grants only get and list on pods. Run the gate on the role file first, apply it only when the gate passes, then remove the broad binding and measure again.",
            "blocks": [
                {
                    "code": FILE("role.yaml", L(
                            "apiVersion: rbac.authorization.k8s.io/v1",
                            "kind: Role",
                            "metadata:",
                            "  name: report-reader",
                            "  namespace: rbac-lab",
                            "rules:",
                            "  - apiGroups: [\"\"]",
                            "    resources: [\"pods\"]",
                            "    verbs: [\"get\", \"list\"]",
                            "---",
                            "apiVersion: rbac.authorization.k8s.io/v1",
                            "kind: RoleBinding",
                            "metadata:",
                            "  name: report-reader",
                            "  namespace: rbac-lab",
                            "subjects:",
                            "  - kind: ServiceAccount",
                            "    name: report-sa",
                            "    namespace: rbac-lab",
                            "roleRef:",
                            "  apiGroup: rbac.authorization.k8s.io",
                            "  kind: Role",
                            "  name: report-reader",
                    )),
                    "label": 'Save the minimal role and its binding',
                    "intro": 'You will now make role.yaml in the folder from Step 1. Paste the whole block at once.',
                    "expect": 'Example only.\n23 role.yaml',
                    "lines": [
                        CDROW("where the files of this module live."),
                        CATROW("role.yaml"),
                        ("kind: Role", "A list of allowed actions inside one namespace.", "Keeps the grant inside one namespace, so a mistake cannot spread to other namespaces."),
                        ("apiGroups: [\"\"]", "The core group (the set of built-in kinds of object), which holds pods.", "Pods live in the core group, so naming it points the rule at the right kind of object."),
                        ("resources: [\"pods\"]", "Only pods. Not secrets, deployments or anything else.", "Limits the rule to what the app needs. Secrets and deployments stay out of reach."),
                        ("verbs: [\"get\", \"list\"]", "Only reading. No create, update, delete or wildcard.", "Reading is all the app does, so nothing that changes things is listed."),
                        ("kind: RoleBinding", "Gives the role to one account in this namespace.", "A role grants nothing until a binding gives it to someone, so this is what makes the role take effect."),
                        ("subjects", "The service account that receives the role.", "Names the one account that gets the role, so no other account gains it."),
                        ("roleRef", "The role being granted: the one above.", "Ties the binding to the role above and not to a broader one."),
                    ],
                },
                {
                    "code": L(
                        "cd /workspace/cps-3",
                        "SA=system:serviceaccount:rbac-lab:report-sa",
                        "oc create --dry-run=client -f role.yaml -o json | python3 review_gate.py",
                        "oc apply -f role.yaml --dry-run=server",
                        "oc apply -f role.yaml",
                        "oc delete rolebinding report-sa-edit -n rbac-lab --ignore-not-found",
                        "oc auth can-i get pods -n rbac-lab --as=$SA",
                        "oc auth can-i get secrets -n rbac-lab --as=$SA",
                    ),
                    "label": 'Gate the role, apply it and remove the broad binding',
                    "intro": 'You will now run the gate on the role file, apply it, remove the broad binding, and ask the cluster again. An error right after the copy usually means role.yaml is empty: paste the previous block again.',
                    "expect": 'Example only. The gate must print PASS before you apply anything.\ngate: PASS\nrole.rbac.authorization.k8s.io/report-reader created (server dry run)\nrolebinding.rbac.authorization.k8s.io/report-reader created (server dry run)\nrole.rbac.authorization.k8s.io/report-reader created\nrolebinding.rbac.authorization.k8s.io/report-reader created\nrolebinding.rbac.authorization.k8s.io "report-sa-edit" deleted from rbac-lab namespace\nyes\nno\nThe block ends with exit code 1 because the last answer is no. That is the correct result.',
                    "lines": [
                        CDROW("where role.yaml and review_gate.py are."),
                        ("SA=system:serviceaccount:...", "Sets the account name again, so the block also works in a new lab shell.", "A new lab shell does not remember earlier variables, so the block sets it again."),
                        ("oc create --dry-run=client -f role.yaml -o json", "Reads the file and prints it as JSON without saving anything.", "The gate reads JSON, so this turns the file into the form the gate understands without saving anything."),
                        ("| python3 review_gate.py", "Runs the gate on it. Continue only when it prints PASS.", "Review comes before apply. A failing file must be fixed, not applied."),
                        ("--dry-run=server", "Asks the cluster to check the file without saving it. This is called a dry run.", "The cluster checks details the gate does not, such as unknown fields."),
                        ("oc delete rolebinding report-sa-edit --ignore-not-found", "Removes the broad binding from the starting state. --ignore-not-found makes a second run harmless.", "Removing the broad binding is what takes the extra power away. It comes after the new binding exists."),
                        ("oc auth can-i ...", "Asks again: reading pods should now be yes and reading secrets no.", "Measures again, so you see the change in the account's real permissions."),
                    ],
                },
            ],
            "note": "Delete the broad binding only after the new binding exists, so the program is never left with no access at all.",
            "action": "Paste the first block to make role.yaml, then run the second block.",
            "checkpoint": "The gate prints PASS, get pods answers yes, and get secrets answers no.",
        },
        {
            "title": "Close the network and harden the container",
            "learn": "A default-deny policy and a security context close the network and remove container powers. After this step the gate that failed in Step 2 passes on the live workload.",
            "takeaway": "Try the same call before and after the policy to prove it blocks.",
            "controls": [
                {"id": 'SC-7 Boundary Protection', "how": 'The policy selects every pod and allows nothing, so traffic is denied by default. A call that worked before now needs a reviewed rule.'},
                {"id": 'CM-6 Configuration Settings', "how": 'The patch sets non-root, no privilege escalation, a read-only file system and no extra capabilities. The gate from Step 2 now passes on the live workload.'},
            ],
            "why": "A network policy with no allow list blocks all traffic in both directions. A security context removes powers the app does not need, and your gate from Step 2 checks the result.",
            "blocks": [
                {
                    "code": L(
                        "cd /workspace/cps-3",
                        HEREDOC("default-deny.yaml", L(
                            "apiVersion: networking.k8s.io/v1",
                            "kind: NetworkPolicy",
                            "metadata:",
                            "  name: default-deny",
                            "  namespace: rbac-lab",
                            "spec:",
                            "  podSelector: {}",
                            "  policyTypes:",
                            "    - Ingress",
                            "    - Egress",
                        )),
                        "oc exec -n rbac-lab deploy/report-app -- timeout 3 bash -c 'echo > /dev/tcp/backend/8080'; echo \"before: exit=$?\"",
                        "oc apply -f default-deny.yaml --dry-run=server",
                        "oc apply -f default-deny.yaml",
                        "oc get networkpolicy -n rbac-lab",
                    ),
                    "label": 'Save the policy, try the call, then apply the policy',
                    "intro": 'You will now make default-deny.yaml, try the call from the report app to the backend, apply the policy, and list it. Paste the whole block at once.',
                    "expect": 'Example only. Your age will differ. If you run this block a second time, the policy already exists and the first line shows a non-zero number instead of 0.\nbefore: exit=0\nnetworkpolicy.networking.k8s.io/default-deny created (server dry run)\nnetworkpolicy.networking.k8s.io/default-deny created\nNAME           POD-SELECTOR   AGE\ndefault-deny   <none>         <age>',
                    "lines": [
                        CDROW("where the files of this module live."),
                        CATROW("default-deny.yaml"),
                        ("kind: NetworkPolicy", "A rule about which traffic pods may send and receive.", "This is the object that holds the network rule."),
                        ("podSelector: {}", "An empty selector matches every pod in the namespace.", "Selecting every pod makes the rule cover the whole namespace, including pods created later."),
                        ("policyTypes: Ingress, Egress", "Covers traffic arriving (ingress) and traffic leaving (egress).", "Naming both directions means traffic is blocked on arrival and on departure."),
                        ("no ingress or egress list", "Nothing is allowed. A pod that is selected and has no allow rule is cut off.", "An empty allow list is what makes it deny. Allowed flows are added later as separate rules."),
                        ("oc exec ... deploy/report-app -- ...", "Runs a command inside the report app container.", "Runs the test from inside the app, because that is where the blocked call would start."),
                        ("timeout 3 bash -c 'echo > /dev/tcp/backend/8080'", "Opens a connection to the backend service (the program the app calls) on port 8080 (a numbered entry point on a server) and gives up after 3 seconds.", "Uses tools already in the image, so the test does not depend on curl. The time limit stops a blocked call from hanging."),
                        ("echo \"before: exit=$?\"", "Prints the exit code. 0 means the connection worked.", "The exit code is your before value: 0 means the call works today."),
                        ("oc apply -f default-deny.yaml", "Saves the policy.", "Switches the rule on, so the same call can be tried again in the tests."),
                    ],
                },
                {
                    "code": L(
                        "cd /workspace/cps-3",
                        HEREDOC("context-patch.yaml", L(
                            "spec:",
                            "  template:",
                            "    spec:",
                            "      securityContext:",
                            "        runAsNonRoot: true",
                            "        seccompProfile:",
                            "          type: RuntimeDefault",
                            "      containers:",
                            "        - name: report-app",
                            "          securityContext:",
                            "            allowPrivilegeEscalation: false",
                            "            readOnlyRootFilesystem: true",
                            "            capabilities:",
                            "              drop: [\"ALL\"]",
                        )),
                        "oc patch deployment report-app -n rbac-lab --patch-file context-patch.yaml --dry-run=server",
                        "oc patch deployment report-app -n rbac-lab --patch-file context-patch.yaml",
                        "oc rollout status deployment/report-app -n rbac-lab --timeout=180s",
                        "oc get deployment report-app -n rbac-lab -o json | python3 review_gate.py",
                    ),
                    "label": 'Save the patch, apply it and run the gate on the live workload',
                    "intro": 'You will now make context-patch.yaml, apply it, wait for the new pod, and run your gate on the live workload. Paste the whole block at once.',
                    "expect": 'Example only.\ndeployment.apps/report-app patched\ndeployment.apps/report-app patched\nWaiting for deployment "report-app" rollout to finish: 1 old replicas are pending termination...\ndeployment "report-app" successfully rolled out\ngate: PASS',
                    "lines": [
                        CDROW("where review_gate.py is and where the patch file will be made."),
                        CATROW("context-patch.yaml"),
                        ("runAsNonRoot: true", "The pod must not run as the root account.", "A flaw in the app would then run as an ordinary user, not as the root account of the container."),
                        ("seccompProfile: RuntimeDefault", "Blocks the system calls (requests a program makes to the operating system) that the container runtime marks as dangerous.", "Removes a class of calls the app never needs, so there is less for an attacker to use."),
                        ("name: report-app", "Matches the container by name, so the patch changes the right one.", "The patch merges by container name, so naming it makes the change land on the right container."),
                        ("allowPrivilegeEscalation: false", "The process cannot gain more privilege than it started with.", "This is the exact setting the gate looked for in Step 2, so setting it turns that FAIL into a PASS."),
                        ("readOnlyRootFilesystem: true", "The container cannot write to its own file system.", "An attacker who gets in cannot drop files into the container."),
                        ("capabilities drop ALL", "Removes every extra Linux power (a capability is one slice of root power).", "Takes away the extra root-like powers the app never uses."),
                        ("--patch-file context-patch.yaml", "Merges the file into the live workload.", "Applies the file to the live workload without replacing the rest of it."),
                        ("oc rollout status", "Waits for the rollout (the replacement of the old pod by a new one) to start the pod with the new settings.", "The pod is replaced. Waiting shows that the hardened pod still starts."),
                        ("python3 review_gate.py", "Runs your gate on the live workload.", "Runs your own gate on the live workload, which closes the loop from Step 2."),
                    ],
                },
            ],
            "security": "Default-deny also blocks name lookup (turning the name backend into an address). A real workload needs a reviewed rule that allows it, and each approved flow gets its own rule. Do not remove the default-deny to make a call work.",
            "action": "Run the two blocks in order: the first makes default-deny.yaml and applies it, the second makes context-patch.yaml and applies it.",
            "checkpoint": "The call before the policy prints exit=0, the policy is listed, the rollout finishes and the gate prints PASS.",
        },
        {
            "title": "Say what the cloud policy must allow, pick an AI version and test it by simulation",
            "learn": "Saying what a policy must allow, then picking the AI version that matches and testing it by simulation, proves the scope is right without creating anything in the cloud account.",
            "takeaway": "implicitDeny is the proof that a power was left out.",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'The policy allows one read on one folder, and AWS simulates four requests against it. One is allowed and three are denied, with nothing created.'},
            ],
            "why": "A short cloud policy that names one action and one resource is a least-privilege policy. You say in plain sentences what the policy must allow, read two policies an AI wrote from that request, pick the one that matches, and test it with a simulation that changes nothing in the cloud account.",
            "blocks": [
                {
                    "code": L("cat > /workspace/cps-3/policy-intent.txt <<'EOF'", "<type your request here>", "EOF", "test -s /workspace/cps-3/policy-intent.txt && ! grep -q '<type' /workspace/cps-3/policy-intent.txt && echo ok || echo NOT-YET"),
                    "label": 'Your turn: say what the cloud policy must allow',
                    "intro": 'You will now write the request you would give an AI, the one part of this step you write. The report app must be able to do one thing in the cloud: read (download) files from a folder of a storage bucket. Replace the line <type your request here> with one to three plain sentences. Name three things: the kind of object the app may use (the folder reports of the bucket report-app-data), the action it may take, and what it must not be allowed to do. Type the sentences into the lab shell yourself. The block saves them in policy-intent.txt and prints ok when you changed the placeholder. Everything after this block is checked against what you wrote.',
                    "expect": 'Example only. Your sentences will differ.\nok',
                    "lines": [
                        ("cat > .../policy-intent.txt <<'EOF' ... EOF", "Saves the text up to the line EOF in the file policy-intent.txt, in the module folder.", "Your request is the standard every later check measures against, so you keep it in a file."),
                        ("<type your request here>", "The placeholder line you replace with your own sentences.", "A request that names the object, the action and the limit is the one an AI cannot widen."),
                        ("test -s ... && ! grep -q '<type' ... && echo ok", "Prints ok when the file has content and the placeholder is gone, and NOT-YET otherwise.", "It stops you from moving on with an empty request."),
                    ],
                },
                {
                    "code": L("cat /workspace/cps-3/ai-versions/version-a.json", "echo \"----------\"", "cat /workspace/cps-3/ai-versions/version-b.json"),
                    "label": 'Read the two versions the AI wrote',
                    "intro": 'You will now read the two versions of the cloud policy that an AI wrote from a request like yours. Compare each one with your request, line by line. Look for these as you read: an action you did not name, a star in the action, and a resource path that reaches further than the folder you named. Only one version allows exactly what your request says. The other is valid JSON and passes the simulation later in this step, so only your request tells them apart.',
                    "expect": 'Example only. Two short policies print, one after the other, with a line of dashes between them.',
                    "lines": [
                        ("cat .../version-a.json", "Prints the first version.", "You read what an AI produced before you use any of it."),
                        ("echo \"----------\"", "Prints a line of dashes.", "It shows where the first version ends and the second begins."),
                        ("cat .../version-b.json", "Prints the second version.", "Both versions are well-formed and name no star. The difference is in what the resource reaches, so a format check will not tell them apart."),
                    ],
                },
                {
                    "code": L("cd /workspace/cps-3", "VERSION=a", "cp /workspace/cps-3/ai-versions/version-$VERSION.json report-policy.json", "cat report-policy.json"),
                    "label": 'Pick the version that matches your request',
                    "intro": 'You will now copy the version you picked into report-policy.json. Do not run this block as it stands: set VERSION to the letter of the version you chose, a or b. The command replaces report-policy.json with that version and prints it. If you want to change your pick, set the other letter and run the block again.',
                    "expect": 'Example only. The policy you picked prints.',
                    "lines": [
                        CDROW("where the files of this module live."),
                        ("VERSION=a", "Sets which version to take. You change the letter.", "Choosing is the step: the check that follows tells you whether your choice matched your request."),
                        ("cp .../version-$VERSION.json report-policy.json", "Copies the chosen version over report-policy.json. Running it again replaces the file.", "The chosen version becomes the policy that the simulation tests."),
                        ("cat report-policy.json", "Prints the file.", "You read back what you are about to test."),
                    ],
                },
                {
                    "code": L(
                        "cd /workspace/cps-3",
                        "jq . report-policy.json > /dev/null && echo \"valid JSON\"",
                        "jq '.Statement | length == 1 and (.[0] | .Effect == \"Allow\" and .Action == [\"s3:GetObject\"] and .Resource == \"arn:aws:s3:::report-app-data/reports/*\")' report-policy.json",
                    ),
                    "label": 'Check your pick against the request',
                    "intro": 'You will now test your pick against the request. The last line prints true when the policy allows the one read s3:GetObject on files inside the folder reports of the bucket report-app-data and nothing else, and false when it reaches further. The wider version passes the star check and the simulation in the next block, because it is valid and names no star: only your request tells you it is wider than asked. If the last line prints false, you took the wider version: set VERSION to the other letter in the previous block, run it, and run this block again.',
                    "expect": 'Example only.\nvalid JSON\ntrue',
                    "lines": [
                        CDROW("where report-policy.json is."),
                        ("jq . report-policy.json > /dev/null && echo \"valid JSON\"", "Checks that the file is well-formed JSON. It prints valid JSON only when it is.", "Catches a damaged file before the cloud check."),
                        ("jq '.Statement | length == 1 and (...)' report-policy.json", "Tests the policy against the request: one statement, Allow, the single action s3:GetObject, and the resource arn:aws:s3:::report-app-data/reports/*. Prints true or false.", "A resource that stops at reports* also matches other names that start with reports, so it is wider than the folder you named. false means the version you took allows more than you asked: pick the other one."),
                    ],
                },
                {
                    "code": L(
                        "cd /workspace/cps-3",
                        "POLICY=$(jq -c . report-policy.json)",
                        "BASE=arn:aws:s3:::report-app-data",
                        "FAILS=0; ASK=\"\"; ACT=\"\"; KEY=\"\"; WANT=\"\"",
                        "jq -e '[.Statement[].Action] | flatten | map(contains(\"*\")) | any | not' report-policy.json > /dev/null && echo \"no star in Action: ok\" || { echo \"star in Action: FAIL\"; FAILS=1; }",
                        "for ASK in \"s3:GetObject reports/q1.csv allowed\" \"s3:PutObject reports/q1.csv implicitDeny\" \"s3:DeleteObject reports/q1.csv implicitDeny\" \"s3:GetObject private/keys.txt implicitDeny\"; do",
                        "  read ACT KEY WANT <<< \"$ASK\"",
                        "  GOT=$(aws iam simulate-custom-policy --policy-input-list \"$POLICY\" --action-names \"$ACT\" --resource-arns \"$BASE/$KEY\" --query 'EvaluationResults[0].EvalDecision' --output text)",
                        "  echo \"$ACT $BASE/$KEY -> $GOT (want $WANT)\"",
                        "  test \"$GOT\" = \"$WANT\" || FAILS=1",
                        "done",
                        "test \"$FAILS\" = 0 && echo \"policy check: PASS\" || echo \"policy check: FAIL\"",
                    ),
                    "label": 'Check your policy by simulation',
                    "intro": 'You will now ask AWS whether your policy allows the report read and refuses a write, a delete and a read outside the folder. The simulation creates and changes nothing in the account. This step needs the lab shell to reach the internet. A policy that allows less or more than wanted prints FAIL. If it does, pick again in the earlier block and run this block again. An error usually means report-policy.json is missing: run the block that picks a version again.',
                    "expect": 'Example only. Each simulation line shows the request, the decision AWS gave and the decision wanted.\nno star in Action: ok\ns3:GetObject arn:aws:s3:::report-app-data/reports/q1.csv -> allowed (want allowed)\ns3:PutObject arn:aws:s3:::report-app-data/reports/q1.csv -> implicitDeny (want implicitDeny)\ns3:DeleteObject arn:aws:s3:::report-app-data/reports/q1.csv -> implicitDeny (want implicitDeny)\ns3:GetObject arn:aws:s3:::report-app-data/private/keys.txt -> implicitDeny (want implicitDeny)\npolicy check: PASS',
                    "lines": [
                        CDROW("where report-policy.json is."),
                        ("POLICY=$(jq -c . report-policy.json)", "Prints the policy as one line of JSON and keeps it in a variable. The simulator takes the policy as a text string.", "Turns your file into the single string the command expects."),
                        ("FAILS=0; ASK=\"\"; ...", "A counter that any wrong answer turns to 1, and empty names that the loop fills in.", "Lets one final line report the whole check."),
                        ("jq -e '... contains(\"*\") ...'", "Fails when any action in your file contains a star.", "A star in the action would allow more than the one read, whatever the four requests show."),
                        ("for ASK in \"...\"; do ... done", "Repeats the same question four times. Each text holds an action, a file and the decision wanted.", "One loop keeps the four questions identical, so only the action and the file change."),
                        ("s3:GetObject reports/q1.csv allowed", "The read the app needs, on a file inside the folder. Wanted: allowed.", "A policy that blocks the job is as wrong as one that allows too much."),
                        ("s3:PutObject ... and s3:DeleteObject ...", "A write and a delete on the same file. Wanted: implicitDeny (nothing allows it).", "Each implicitDeny is proof that a power was left out."),
                        ("s3:GetObject private/keys.txt implicitDeny", "The same read outside the folder. Wanted: implicitDeny.", "Proves the folder scope in the resource works."),
                        ("aws iam simulate-custom-policy --policy-input-list \"$POLICY\"", "Asks AWS what your policy decides for the action and file. The policy goes in inline; it is not saved in any account.", "Tests the file before it is used anywhere, so no account or resource is touched."),
                        ("test \"$GOT\" = \"$WANT\" || FAILS=1", "Turns the counter to 1 when the decision is not the one wanted.", "Any wrong answer makes the last line say FAIL."),
                        ("policy check: PASS", "Printed only when every answer matched.", "One line to read. A policy that allows a write, a delete or a read outside the folder prints FAIL, which shows the check can fail."),
                    ],
                },
            ],
            "note": "An error that says Unable to locate credentials means the lab shell has no AWS keys loaded; load them as in earlier modules and run the block again. An AccessDenied error that names iam:SimulateCustomPolicy means your cloud identity lacks that one permission. Copy the command and the error and ask your AI assistant.",
            "action": "Write your request, read the two versions, pick one, run the check until it prints true, then run the simulation until it prints PASS.",
            "checkpoint": "The check prints true and the policy check prints PASS: the read of the report file is allowed, and the write, the delete and the read outside the reports folder are all implicitDeny.",
        },
    ],
    "verify": [
        {
            "kind": "positive",
            "title": "The account can do its job and nothing more",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'Five questions are asked as the account: two give yes and three give no. The yes and no answers are the evidence that the role is minimal.'},
            ],
            "why": "You will now ask five questions: two should be yes and three no. You will also ask who else can read secrets.",
            "code": L(
                "SA=system:serviceaccount:rbac-lab:report-sa",
                "for check in \"get pods\" \"list pods\" \"get secrets\" \"delete pods\" \"create deployments\"; do echo \"$check: $(oc auth can-i $check -n rbac-lab --as=$SA)\"; done",
                "oc policy who-can get secrets -n rbac-lab | grep report-sa || echo \"report-sa is not listed\"",
            ),
            "expect": L(
                "Example only.",
                "get pods: yes",
                "list pods: yes",
                "get secrets: no",
                "delete pods: no",
                "create deployments: no",
                "report-sa is not listed",
            ),
            "lines": [
                ("SA=system:serviceaccount:...", "Sets the account name again so the block works on its own.", "A new lab shell does not remember earlier variables."),
                ("for check in ...; do ... oc auth can-i ...", "Asks the cluster five yes or no questions as the account: read one pod, list pods, read secrets, delete pods, create deployments.", "Two actions are the job and three are not, so the answers show whether the role is minimal."),
                ("get pods: yes / list pods: yes", "The two actions the report app needs are allowed.", "A role that blocks the job is as wrong as one that allows too much."),
                ("get secrets / delete pods / create deployments: no", "The three actions the app does not need are refused.", "Each no is proof that a power was removed."),
                ("report-sa is not listed", "The who-can list for reading secrets no longer names the account. The echo runs only when grep finds nothing.", "The second view of the same fact: from the action side, the account is not among those who can read secrets."),
            ],
            "checkpoint": "Exactly two yes answers, and report-sa is not in the who-can list.",
        },
        {
            "kind": "negative",
            "title": "The gate refuses a wildcard and a cluster-admin grant",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'The gate is fed a role with a wildcard and a binding to cluster-admin. Two FAIL results show it would stop both grants.'},
            ],
            "why": "You will now make two bad files: one with a wildcard verb, one binding the account to cluster-admin. Apply neither bad file; the gate must fail both bad files.",
            "code": L(
                "cd /workspace/cps-3",
                "sed 's/\\[\"get\", \"list\"\\]/[\"*\"]/' role.yaml > bad-role.yaml",
                "oc create --dry-run=client -f bad-role.yaml -o json | python3 review_gate.py; echo \"exit code: $?\"",
                "oc create rolebinding bad-admin --clusterrole=cluster-admin --serviceaccount=rbac-lab:report-sa -n rbac-lab --dry-run=client -o yaml > bad-binding.yaml",
                "oc create --dry-run=client -f bad-binding.yaml -o json | python3 review_gate.py; echo \"exit code: $?\"",
            ),
            "expect": L(
                "Example only.",
                "FAIL wildcard in verbs of Role/report-reader",
                "gate: FAIL",
                "exit code: 1",
                "FAIL cluster-admin granted by RoleBinding/bad-admin",
                "gate: FAIL",
                "exit code: 1",
            ),
            "lines": [
                ("cd ...", "Moves into the module folder from Step 1, where role.yaml and review_gate.py are.", "The block works on its own."),
                ("sed ... role.yaml > bad-role.yaml", "Copies your good role into a new file with the list of verbs replaced by a star.", "Makes a bad file without touching the good one."),
                ("oc create --dry-run=client ... | python3 review_gate.py", "Turns the file into JSON without saving it and hands it to the gate.", "The gate sees exactly what it would see in a real review."),
                ("FAIL wildcard in verbs of Role/report-reader", "The gate names the rule that was broken and the object.", "A refusal that says why can be fixed."),
                ("oc create rolebinding bad-admin ... > bad-binding.yaml", "Writes a binding of the account to cluster-admin into a file. Nothing is saved to the cluster.", "The second bad file the gate must refuse."),
                ("exit code: 1", "The exit code is 1 for both files.", "A pipeline stops on a non-zero exit code."),
            ],
            "checkpoint": "Both files fail with exit code 1 and nothing was applied. If a bad file passes, your gate has a hole: fix the gate, not the file.",
        },
        {
            "kind": "negative",
            "title": "A call that no rule allows is blocked",
            "controls": [
                {"id": 'SC-7 Boundary Protection', "how": 'The call from Step 4 is repeated after the policy exists. It now ends with a non-zero exit code, where before it was 0.'},
            ],
            "why": "You will now repeat the call from Step 4. The call must fail, by a blocked name lookup or a blocked connection.",
            "code": L(
                "oc exec -n rbac-lab deploy/report-app -- timeout 3 bash -c 'echo > /dev/tcp/backend/8080'; echo \"after: exit=$?\"",
            ),
            "expect": L(
                "Example only. The exit code is 1 when the lookup fails and 124 when the connection times out. oc may print command terminated with exit code 124 just before the after line.",
                "after: exit=124",
            ),
            "lines": [
                ("oc exec ... deploy/report-app -- timeout 3 bash -c 'echo > /dev/tcp/backend/8080'", "Repeats the call from Step 4: the app tries to open a connection to the backend and gives up after 3 seconds.", "Same call, same place, so the only change is the policy."),
                ("after: exit=124", "124 means the connection timed out. 1 means the name lookup failed. Both mean blocked.", "Before the policy the number was 0. A different number is the evidence that the rule works."),
            ],
            "checkpoint": "The exit code is not 0. Before the policy it was 0. If it is still 0, the network plugin is not enforcing policies: copy the whole command and the output and ask your AI assistant.",
        },
    ],
    "glossary": [
        ("Service account", "An identity for a program instead of a person."),
        ("Role", "A list of allowed actions on named kinds of object."),
        ("Role binding", "The link that gives a role to an account."),
        ("Verb", "One action in a role, such as get or delete."),
        ("Wildcard", "The star (*) that stands for every verb, resource or group."),
        ("cluster-admin", "The built-in role that allows every action."),
        ("Review gate", "A check that fails when work breaks a rule."),
        ("NetworkPolicy", "A rule about which traffic pods may send and receive."),
        ("Default-deny", "A policy that blocks all traffic until another rule allows it."),
        ("Capability", "One slice of root power that a container can keep or drop."),
        ("Exit code", "The number a command returns. Zero means success."),
        ("IAM policy", "A JSON list of allowed cloud actions on named resources."),
        ("Simulation", "A check of what a policy would allow, without doing anything."),
    ],
    "design": [
        {
            "decision": "Measure first, write a minimal role, and gate it with a script",
            "how": "The cluster is asked what the service account can do and who else can do the same, then a role lists only the verbs and resources the app uses. A review gate script refuses wildcards and cluster-admin bindings before the file is applied, and the broad binding is removed only after the new one exists.",
            "why": "Asking before and after catches grants that a role written from memory would miss, and a gate that fails on bad input makes review automatic instead of a habit.",
            "alternatives": "The alternative is to rely on human review of the role file alone. Advantage: no script to write or maintain. Drawback: reviewers miss wildcards under time pressure, and nothing stops a bad file from being applied.",
        },
        {
            "decision": "Start closed with a default-deny network policy",
            "how": "A policy with an empty pod selector blocks traffic in both directions for every pod in the namespace. Each approved flow is added later as its own rule.",
            "why": "When the default is closed, a forgotten flow fails visibly, whereas a forgotten block in an open network is never noticed.",
            "alternatives": "The alternative is to allow everything and add deny rules for known risks. Advantage: fewer outages while the real flows are being discovered. Drawback: every new pod stays open until someone remembers to block it.",
        },
    ],
    "next": "Next module in this dimension: CPS-4 Secure a Workload End to End: you secure one workload on your own, including its secrets and a Falco rule.",
}

MODULE["portability"] = {
    "bullets": [
        "The commands work as is on any OpenShift 4.x cluster that runs the OVN-Kubernetes network plugin and where the AWS CLI can be reached from the lab shell.",
        "Lab-only values to change first: the namespace rbac-lab, the service account report-sa, the service name backend and port 8080, and the bucket report-app-data in the cloud policy.",
        "On other Kubernetes platforms, oc becomes kubectl: kubectl auth can-i answers the same question as oc auth can-i. Replace the check for oc policy who-can, because kubectl has no direct equivalent.",
        "The review gate is a plain Python script and runs anywhere that can produce the object as JSON. The cloud policy simulation uses the AWS CLI; on another cloud, replace the check with that provider's policy simulator.",
    ],
    "headers": ["Check", "In this lab (OpenShift)", "On other platforms", "What you change"],
    "rows": [
        ("Measure permissions", "oc auth can-i and oc policy who-can", "kubectl auth can-i; replace the check for who-can", "The tool name, and the who-can check."),
        ("Review gate", "Python script fed by oc create --dry-run=client -o json", "Python script fed by kubectl create --dry-run=client -o json", "The tool name."),
        ("NetworkPolicy", "oc apply -f (OVN-Kubernetes enforces it)", "kubectl apply -f (needs a network plugin that enforces NetworkPolicy)", "The tool name; confirm the network plugin enforces NetworkPolicy."),
        ("Security context", "oc patch deployment", "kubectl patch deployment", "The tool name."),
        ("Cloud policy", "aws iam simulate-custom-policy (AWS CLI)", "Replace the check", "Use your provider's policy simulator in place of the AWS CLI call."),
    ],
}


# Wrap node captions so the picture stays narrow enough to print at a readable size.
for _diagram in MODULE["diagrams"]:
    for _node in _diagram["nodes"]:
        if _node.get("sub"):
            _node["sub"] = chr(10).join(textwrap.wrap(_node["sub"], 30))
