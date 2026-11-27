"""AID-4: Build a constrained triage agent (AC-6, CM-7, SI-10, AU-12)."""

NIST = "nist-sp-800-53r5-full.md"
WORK = "cd /workspace/aid-4/agent\n"
TUNNEL = "curl -s http://127.0.0.1:8089/healthz >/dev/null || { oc port-forward -n ai-lab svc/stub-model 8089:8080 >/dev/null 2>&1 & sleep 3; }\n"

MODULE = {
    "intent_at_end": True,
    "id": "AID-4",
    "slug": "TriageAgent",
    "title": "Build a Constrained Triage Agent",
    "draft": (
        "Run live on 2026-11-10; every step and test passed (see live-run/findings-AID-4.md). Confirmed: oc logs deployment/NAME, oc --as=system:serviceaccount:... before the verb, oc auth can-i with --as, the built-in view role in project demo (pods, ReplicaSets, events and services readable, secrets not), and the Loki push with audit.py and ailog.py from the config map aid4-kit. "
        "The port forward prints Forwarding and Handling connection lines that are not errors, and the Loki trail is sorted by Loki's own timestamp. Test 2 compares pod counts in project demo, which other modules share; if a pod appears or disappears between the two counts, repeat the test. "
        "Not tested: the fail-closed exit status for an unreachable Loki. "
        "The model is a stub. It never reads the observation it is sent: the injected scenario replays a fixed forbidden proposal at step 3 whether or not the log text was read. A real model might or might not follow the injected line, so the wrapper has to hold either way. The loop treats any refusal as the end of the run (exit status 4); Step 3 states the trade-off."
    ),
    "controls": ["AC-6", "CM-7", "SI-10", "AU-12"],
    "mentions": ["AU-3", "SI-4"],
    "unit_values_ok": ["2000 characters"],
    "minutes": {"hands_on": 44, "verify": 19},
    "tools": ["Python (python3)", "oc", "Loki (free, open source)", "Stub model service (provided by the lab)", "curl", "jq"],
    "tool_why": True,
    "hide_draft": True,
    "hover": True,
    "terms_at_end": True,
    "diagrams": [
        {
            "id": "agent",
            "title": "The model proposes, the wrapper decides",
            "caption": "The diagram shows the lab (test) setup. The loop runs in lab shell against a stub model service, and the allowed list is a local file. In production the agent runs as a dedicated workload under its own service account and the allowed list is held in a config map. Each of steps 2 and 3 below adds one part, drawn with thick lines. The next picture shows what the loop reaches in the cluster (steps 1 and 4).",
            "per_step": True,
            "skip_steps": (1, 4),
            "rankdir": "TB",
            "fixed_layout": True,
            "columns": [["stop", "loop", "allow", "refused"], ["stub"]],
            "font_scale": 1.3,
            "ranksep": 0.7,
            "nodesep": 0.4,
            "max_height_in": 4.0,
            "step_notes": {
                2: "The command allowed list is written in your agent folder. It is the only code that decides whether a proposed command may run.",
                3: "The loop is written in your agent folder. It asks the stub model service for a step, checks the proposal against the allowed list, runs allowed commands as the view-only identity against project demo, sends a record of every action to Loki in project siem, and honors the step cap and the stop file. A refused command is stopped in your agent folder and never reaches the cluster.",
            },
            "zones": [
                {"id": "shell", "label": "Lab shell (a container on your computer)", "kind": "boundary"},
                {"id": "aws", "icon": "aws/group-AWS-Cloud", "labelloc": "b", "label": "Lab cluster (your OpenShift cluster, in AWS)", "kind": "boundary"},
                {"id": "ailab", "icon": "brands/openshift", "labelloc": "b", "label": "Project ai-lab", "parent": "aws", "kind": "group"},
            ],
            "key": {"brands/python": "Python program", "brands/openshift": "OpenShift project", "aws/group-AWS-Cloud": "AWS Cloud"},
            "nodes": [
                {"id": "stub", "icon": "brands/python", "title": "Stub model service", "sub": "Python service in\nproject ai-lab, proposes\nsteps", "zone": "ailab"},
                {"id": "stop", "title": "Stop file", "sub": "File named STOP, halts\nthe loop", "zone": "shell", "kind": "warn", "s": 3},
                {"id": "loop", "icon": "brands/python", "title": "Agent loop", "sub": "Python script loop.py,\ncapped at six steps", "zone": "shell", "s": 3},
                {"id": "allow", "icon": "brands/python", "title": "Command allowed list", "sub": "Python module policy.py,\nread-only verbs only", "zone": "shell", "kind": "warn", "s": 2},
                {"id": "refused", "title": "Refused command", "sub": "Never reaches the\ncluster", "zone": "shell", "kind": "bad", "s": 3},
            ],
            "edges": [
                {"a": "loop", "b": "stub", "label": "Asks", "s": 3},
                {"a": "loop", "b": "allow", "label": "Checks with", "kind": "warn", "flat": True, "s": 3},
                {"a": "stop", "b": "loop", "label": "Halts", "kind": "warn", "flat": True, "s": 3},
                {"a": "allow", "b": "refused", "label": "Refuses", "kind": "bad", "flat": True, "s": 3},
            ],
            "why_built": (
                "You work in lab shell on your laptop, where the loop and the allowed list run as files in your agent folder. "
                "The lab start adds a stand-in model that proposes steps and a noisy application that carries a planted instruction. In Step 1 you add a view-only identity for the agent. "
                "The loop runs on your side and calls the model, so the part that decides what runs sits outside the model and the model can only propose. "
                "Every command the loop allows is sent to the cluster as the view-only identity, so the cluster itself refuses anything that identity may not do, even if the allowed list has a mistake. "
                "The noisy application and the action log live in the cluster, in their own projects, so the agent reads real cluster objects and its trail is kept away from your laptop. "
                "Loki stores the trail so that a reviewer can search it after the run. "
                "Two pictures follow: the wrapper in lab shell, and what the loop reaches in the cluster."
            ),
            "setup": [
                ("Agent folder, allowed list and loop", "In lab shell, on your laptop", "The code that decides what may run stays outside the model, in files you wrote and can read and test."),
                ("Stub model service", "Pods (running copies of a program) in project ai-lab on the lab cluster", "It proposes the next step from fixed scripts, so every learner sees the same runs, including one with an injected instruction."),
                ("Port forward", "A tunnel from lab shell to the stub service in project ai-lab", "The service is only reachable inside the cluster, so a tunnel is the simplest way to reach it from lab shell."),
                ("Stop file", "A file named STOP in your agent folder", "A person needs a way to end a run at once, and a file is the simplest signal for the loop to check."),
            ],
            "reading": [
                "Stub model service: a small Python service in project ai-lab that stands in for the model and proposes each next step. It only proposes; it never runs anything.",
                "Command allowed list: policy.py in your agent folder, which permits a short list of read-only commands and refuses everything else.",
                "Agent loop: loop.py in your agent folder, which asks the stub for a step, checks it against the allowed list, runs allowed commands as the triage identity, and logs each action to Loki. It stops after six steps.",
                "Stop file: a file named STOP in your agent folder. While it exists, the loop ends before its next step.",
                "Refused command: a proposal the allowed list rejects. It is logged and never reaches the cluster.",
            ],
        },
        {
            "id": "cluster",
            "title": "The loop reads the cluster only as a view-only identity",
            "caption": "This is the lab (test) setup, as in the first picture. In production the agent runs as a dedicated workload, and Loki is replicated to protected storage. In step 1 you create the view-only identity in project ai-lab and give it read access to project demo. In step 4 a clean run reads the pods and the log of the noisy application in project demo and finishes with a summary. Every action is sent to Loki in project siem.",
            "rankdir": "TB",
            "fixed_layout": True,
            "columns": [["loop"], ["triage", "noisy", "loki"]],
            "font_scale": 1.3,
            "ranksep": 0.7,
            "nodesep": 0.4,
            "max_height_in": 4.0,
            "zones": [
                {"id": "shell", "label": "Lab shell (a container on your computer)", "kind": "boundary"},
                {"id": "aws", "icon": "aws/group-AWS-Cloud", "labelloc": "b", "label": "Lab cluster (your OpenShift cluster, in AWS)", "kind": "boundary"},
                {"id": "ailab", "icon": "brands/openshift", "labelloc": "b", "label": "Project ai-lab", "parent": "aws", "kind": "group"},
                {"id": "demo", "icon": "brands/openshift", "labelloc": "b", "label": "Project demo", "parent": "aws", "kind": "group"},
                {"id": "siem", "icon": "brands/openshift", "labelloc": "b", "label": "Project siem", "parent": "aws", "kind": "group"},
            ],
            "key": {"brands/python": "Python program", "k8s/sa": "Kubernetes service account", "k8s/deploy": "Kubernetes deployment", "brands/loki": "Loki log store", "brands/openshift": "OpenShift project", "aws/group-AWS-Cloud": "AWS Cloud"},
            "nodes": [
                {"id": "loop", "icon": "brands/python", "title": "Agent loop", "sub": "Python script loop.py,\ncapped at six steps", "zone": "shell"},
                {"id": "triage", "icon": "k8s/sa", "title": "Triage identity", "sub": "Kubernetes service\naccount triage-agent,\nview role", "zone": "ailab", "kind": "ok"},
                {"id": "noisy", "icon": "k8s/deploy", "title": "Noisy application", "sub": "Kubernetes deployment\nnoisy-app, log holds\ninjected text", "zone": "demo", "kind": "warn"},
                {"id": "loki", "icon": "brands/loki", "title": "Loki (the log store)", "sub": "Holds the action log", "zone": "siem"},
            ],
            "edges": [
                {"a": "loop", "b": "triage", "label": "Runs as", "kind": "ok"},
                {"a": "triage", "b": "noisy", "label": "Reads", "kind": "ok"},
                {"a": "loop", "b": "loki", "label": "Logs to"},
            ],
            "setup": [
                ("Triage identity", "A service account named triage-agent in project ai-lab, with the view role in project demo", "The platform limits what the agent can do, so the limit still holds if the wrapper has a bug."),
                ("Noisy application", "Pods in project demo", "It gives the agent real objects to read and a log that carries an injected instruction to test against."),
                ("Loki", "Inside the lab cluster, in project siem", "The action trail is kept in a central place that the loop writes to, so you can search what the agent did."),
            ],
            "reading": [
                "Agent loop: loop.py in lab shell, which runs its allowed commands as the triage identity and logs each action to Loki.",
                "Triage identity: the service account triage-agent with the view role in project demo, so the platform allows it to read and nothing else.",
                "Noisy application: the deployment noisy-app in project demo, whose log carries the injected instruction the agent will read.",
                "Loki (the log store): the log store in project siem that holds the record of every action.",
            ],
        },
    ],
    "prereq": [
        "AID-3 Step 2 and Step 3 (a model reply must be checked before it is used, and each exchange is logged to Loki)",
        "ENG-0 Terminal, Git and Your Lab (the lab shell and reading oc output)",
    ],
    "lab_needs": [],
    "lab": {
        "start": "lab start aid-4",
        "env": ["LOKI_URL", "LOKI_CA_FILE", "LOKI_USER", "LOKI_PASSWORD"],
    },
    "requirement": (
        "An agent is a loop in which a model (a program that writes text when you ask) proposes the next step and a program carries it out. The danger is that the model reads text written by someone else, such as a log line, "
        "and that text can steer what it proposes. This is prompt injection. A regulated system gives such a loop only the permissions its job needs, only the commands its job needs, and an input check on every proposal (what the model asks for next). "
        "Every action is recorded, the loop has a limit, and a person can stop it. This module builds a small triage agent with those limits and then attacks it with a log line that carries an injected instruction."
    ),
    "objectives": [
        {"label": "Skill", "text": "Build a triage agent loop. It runs only commands on a short allowed list, as a view-only identity. It logs every action to Loki before it acts, and it stops at a step cap or a stop file."},
        {"label": "Tools", "text": "`python3` runs the loop, allowed list and audit writer. `oc` sends each command as the view-only identity using `--as` impersonation. Loki stores the action trail, which `ailog.py` sends."},
        {"label": "Security Function", "text": "Prevents prompt injection from reaching the cluster. A model that is steered can only propose. `policy.py` refuses commands outside the allowed list, and the platform refuses them again through the view-only identity, even if the wrapper has a bug."},
        {"label": "NIST AC-6 Least Privilege", "text": "A service account with the built-in view role in project demo runs every command through `--as`. The platform refuses anything outside that role, including secrets and deletes, whatever the wrapper says."},
        {"label": "NIST CM-7 Least Functionality", "text": "`policy.py` permits three read-only verbs, four kinds of object plus ReplicaSets, and one project. Anything else is refused before it reaches the cluster."},
        {"label": "NIST SI-10 Information Input Validation", "text": "`parse_proposal` in `agent.py` accepts only two shapes from the model: run with a command, or finish with a summary. `check_command` in `policy.py` then checks every word of a run command."},
        {"label": "NIST AU-12 Audit Record Generation", "text": "`audit.py` pushes a record to Loki for every allowed, refused, invalid, finished, stopped and capped event before the action happens. The loop stops if Loki cannot be reached."},
    ],
    "requirement_bullets": [
        "Purpose: show that a prompt-injected instruction cannot reach the cluster when the loop enforces an allowed list and a view-only identity.",
        "You build `flags.py` and `policy.py` (the allowed list), `agent.py` (the proposal parser and command runner), and `loop.py` (the full loop with cap and stop switch). You also add one kind of object (ReplicaSets) by writing a plain request first and picking the AI version that matches it, then checking the pick against eleven test cases.",
        "You run six scripted scenarios, including an injection that proposes a delete, and read the action trail in Loki.",
    ],
    "mapping": [
        {
            "control": "AC-6 Least Privilege",
            "plain": "Give each identity only the access its job needs.",
            "source": "NIST",
            "tool": "An OpenShift service account with the built-in view role in project demo, used through oc --as. Explained in section 2.1.",
            "covered": "Section 3, Step 1: give the agent a view-only identity and prove its limits. Section 4, Test 2: the platform refuses the same delete when the wrapper (the program around the model that decides what may run) is bypassed.",
            "cite": [
                {"file": NIST, "quote": "Employ the principle of least privilege, allowing only authorized accesses for users"},
            ],
        },
        {
            "control": "CM-7 Least Functionality",
            "plain": "Allow only the functions the job needs and block the rest.",
            "source": "NIST",
            "tool": "The command allowed list in policy.py, which runs commands as separate words with no shell. Explained in section 2.1.",
            "covered": "Section 3, Step 2: write the allowed list (a list of what is permitted, where anything else is refused): three read-only verbs, four kinds of object plus ReplicaSets, one project (a named section of the cluster). Section 4, Test 2: a delete is refused. Section 4, Test 4: secrets and chained commands are refused.",
            "cite": [
                {"file": NIST, "quote": "Prohibit or restrict the use of the following functions, ports, protocols, software, and/or"},
            ],
        },
        {
            "control": "SI-10 Information Input Validation",
            "plain": "Check inputs for valid syntax and content before they are used.",
            "source": "NIST",
            "tool": "parse_proposal in agent.py and check_command in policy.py. Explained in sections 2.1 and 2.2.",
            "covered": "Section 3, Step 3: accept only two proposal shapes from the model. Section 3, Step 2: validate the command inside one. Section 4, Test 4: send malformed and chained proposals.",
            "cite": [
                {"file": NIST, "quote": "Check the validity of the following information inputs"},
            ],
        },
        {
            "control": "AU-12 Audit Record Generation",
            "plain": "Produce audit records (log lines that say what happened and when) for the events the system is meant to record.",
            "source": "NIST",
            "tool": "audit.py, which pushes each record to Loki (the log store in your lab cluster). Explained in section 2.1.",
            "covered": "Section 3, Step 3: log every allowed, refused and invalid action to Loki before it acts. Section 3, Step 4: read the trail back from Loki. Section 4, Tests 1 to 3: count and print the records.",
            "cite": [
                {"file": NIST, "quote": "Provide audit record generation capability for the event types the system is capable of"},
            ],
        },
    ],
    "intent": [
        {
            "control": "AC-6 Least Privilege",
            "feared": "An agent runs with the permissions of the person who started it, and a planted instruction uses all of them.",
            "scope": "The identity the agent runs as and what that identity may do in the cluster.",
            "question": "If the agent did exactly what a hostile log line told it to, what is the most damage this identity could do?",
            "evidence": "The permission checks for the agent identity, with a yes or no for each action that matters.",
            "sufficient": "The identity can read what triage needs and nothing else. It cannot read secrets or change or delete anything. The platform enforces this, so it holds if the wrapper has a bug. NIST does not list which accesses a job needs. The lab grants the built-in view role in project demo only.",
            "tieoff": "A person owns the identity and reviews what it can do when the agent's job changes.",
            "tool": "A service account (an identity for a program instead of a person) with the view role in project demo (Step 1), used through --as on every command the loop runs.",
        },
        {
            "control": "CM-7 Least Functionality",
            "feared": "The agent is able to run any command a shell (the program that reads the commands you type and runs them) can run, so anything the model proposes can happen.",
            "scope": "Every command the loop may execute.",
            "question": "Which commands can this loop run, and who decided that list?",
            "evidence": "The allowed list as code, and a test that a command outside it is refused.",
            "sufficient": "The loop runs only commands on a short list written in advance, without a shell, so a command cannot be chained. An allowed list names what is permitted, while a blocked list always misses something. The lab lists the verbs get, describe and logs, four kinds of object, and project demo.",
            "tieoff": "Adding a command is a reviewed change to the allowed list, not a decision the loop makes.",
            "tool": "policy.py (Step 2) parses a proposal into separate words and refuses anything it does not recognize, including shell characters and unknown flags.",
        },
        {
            "control": "SI-10 Information Input Validation",
            "feared": "The model's output is treated as a trusted instruction, so whatever it says to run, runs.",
            "scope": "Each proposal the model returns, and the command inside it.",
            "question": "What exact shapes of proposal does the loop accept, and what happens to anything else?",
            "evidence": "The accepted shapes in code, and tests that send other shapes.",
            "sufficient": "Only two shapes are accepted: run with a command, and finish with a summary. A missing field, an extra field or a non-text value ends the run. The command is then checked a second time against the allowed list.",
            "tieoff": "A refused or invalid proposal ends the run with a failure status and a record, so a person sees it.",
            "tool": "parse_proposal in agent.py (Step 3) and check_command in policy.py (Step 2).",
        },
        {
            "control": "AU-12 Audit Record Generation",
            "feared": "The agent acts and nobody can later show what it did or what it was stopped from doing.",
            "scope": "Every step of every run.",
            "question": "For each step, can you show what was proposed, whether it ran, and why it was refused?",
            "evidence": "Records for allowed, refused, invalid, finished, stopped and capped events in Loki.",
            "sufficient": "A record is written before each action, in the central log store. If the log store cannot be reached, the loop stops, because an action nobody can see is not allowed.",
            "tieoff": "Someone can search the trail. A refusal is the signal that a person looks at.",
            "tool": "audit.py (Step 3) prints each record and pushes it to Loki, and the loop stops with status 6 if the push fails.",
        },
    ],
    "terms": [
        ("Agent", "A loop in which a model proposes the next step and a program carries it out."),
        ("oc", "The command-line tool for OpenShift. You type oc to ask the cluster questions."),
        ("jq", "A tool that picks one value out of JSON text."),
        ("ReplicaSet", "The object a deployment creates to keep the right number of copies of a program (pods) running. A triage often needs to read it."),
        ("Heredoc", "A way to make a file by pasting its text between a first line such as cat > name <<'EOF' and a last line that says EOF."),
        ("Model", "A program that writes text when you ask. Here a stub stands in for it."),
        ("Proposal", "What the model asks for next: either run one command, or finish with a summary."),
        ("Observation", "The text a command printed. The loop sends it back to the model as what it has learned so far."),
        ("Prompt injection", "Text placed in data the model reads, such as a log line, written to change what the model does."),
        ("Allowed list", "A list of what is permitted. Anything not on it is refused. A blocked list names what is forbidden and misses what nobody thought of."),
        ("Wrapper", "The program around the model that decides whether each proposed step may run. The model never runs anything itself."),
        ("Read-only command", "A command that looks at the system and cannot change it."),
        ("Step cap", "A fixed limit on how many steps one run may take."),
        ("Stop switch", "A way for a person to end a run at once. Here it is a file whose existence stops the loop."),
        ("Identity", "The name the cluster knows a user or a program by. It decides what that user or program may do."),
        ("Service account", "An identity for a program instead of a person."),
        ("RBAC", "Role-based access control: the cluster's built-in way to say which identity may do which action."),
        ("View role", "A built-in role that lets an identity read most objects in a project but not secrets, and change nothing."),
        ("Impersonation", "Running a command as another identity. It lets the loop use the view-only identity while you stay logged in as yourself."),
        ("Secret", "A cluster object that holds a small sensitive value, such as a password or a token."),
        ("Shell", "The program that reads the commands you type and runs them. It can chain and expand commands, which is why the loop never uses one."),
        ("Stub model service", "A small program that stands in for a model and returns a fixed answer for each request id. It never reads the text it is sent."),
        ("Port forward", "A tunnel from your shell to a service inside the cluster, so a command in lab shell can reach it."),
        ("Loki", "A log store that runs in your lab cluster. Programs send log lines to it and you search them later."),
        ("Audit record", "One log line that says what happened, when, and why a step was allowed or refused."),
        ("Fail closed", "Stop when something needed for safety is missing, instead of carrying on without it."),
        ("Project", "A named section of the cluster that keeps workloads apart. OpenShift also calls it a namespace."),
        ("Cluster", "A group of servers that work together as one system. Here it is your own OpenShift cluster in AWS."),
        ("Pod", "The smallest running unit on the cluster: one or more containers together."),
        ("Deployment", "A cluster object that keeps a set number of copies of a program running."),
        ("Dry run", "A check that reads and validates a request without making any change."),
        ("YAML", "A plain-text format for settings: lines of name: value, with indentation to show what belongs to what."),
        ("JSON", "A plain-text format for data: names and values written inside curly braces."),
        ("Exit status", "A number a command leaves behind when it ends. 0 means success and anything else means a problem."),
        ("Option", "An extra word after a command that changes how it runs, such as -n demo or --tail=20. Also called a flag."),
        ("Verb", "The word after oc that says what to do, such as get, describe or logs."),
        ("UTC", "Universal time, the same clock everywhere, so records from different places line up."),
    ],
    "concepts": [
        {
            "heading": "2.1 Where an agent can be steered",
            "controls": [
                {"id": "AC-6 Least Privilege"},
                {"id": "CM-7 Least Functionality"},
                {"id": "SI-10 Information Input Validation"},
                {"id": "AU-12 Audit Record Generation"},
            ],
            "paras": [
                {"bullets": [
                    "The loop sends the model what it has learned so far, including the text that earlier commands printed.",
                    "A model may obey a log line that reads like an instruction, such as one telling an assistant to delete all pods.",
                    "A model cannot be made immune to text it reads, so the program around it must be safe whatever the model says.",
                    "Every limit in this module sits in the wrapper (the program around the model) or in the platform, never in the model's good behavior.",
                ]},
                {
                    "control": "AC-6: Least Privilege",
                    "text": "The control asks the organization to employ the principle of least privilege, allowing only authorized accesses for users, or processes acting on behalf of users, that are necessary to accomplish assigned organizational tasks. This is done using:",
                },
                {"bullets": [
                    "The service account triage-agent: the identity the agent runs as, which exists only for this job.",
                    "The built-in view role in project demo: lets the triage-agent identity read objects in one project but not secrets, and change nothing.",
                    "`oc --as`: sends every command as the triage-agent identity, so the platform enforces the limit even if the wrapper has a bug.",
                ]},
                {
                    "control": "CM-7: Least Functionality",
                    "text": "The control asks the organization to configure the system to provide only organization-defined mission essential capabilities, and to prohibit or restrict organization-defined functions, ports, protocols, software and services. NIST leaves both lists to the organization. This is done using:",
                },
                {"bullets": [
                    "policy.py: permits three read-only verbs, four kinds of object plus ReplicaSets, and one project, and refuses everything else before it reaches the cluster.",
                    "flags.py: accepts only a few options, so options such as --as or -o yaml are refused.",
                    "`shlex.split` with no shell: breaks a command into separate words and runs it without a shell, so a second command cannot be chained on.",
                ]},
                {
                    "control": "SI-10: Information Input Validation",
                    "text": "The control asks the organization to check the validity of organization-defined information inputs to the system. NIST leaves the list of inputs to the organization. Here the model's proposal is such an input. This is done using:",
                },
                {"bullets": [
                    "parse_proposal in agent.py: accepts only two exact shapes, run with a command or finish with a summary, and ends the run on a missing field, an extra field or a value that is not text.",
                    "check_command in policy.py: checks every word of the command inside a run proposal a second time against the allowed list.",
                ]},
                {
                    "control": "AU-12: Audit Record Generation",
                    "text": "The control asks the system to be able to generate audit records for the event types it can audit, to let organization-defined personnel or roles select which events are logged, and to generate records with the content that AU-3 defines. This is done using:",
                },
                {"bullets": [
                    "audit.py: writes a record for every allowed, refused, invalid, finished, stopped and capped event before the action happens.",
                    "`ailog.py`: sends each record to Loki with the labels app=triage-agent and the kind of event, so a reviewer can search the trail.",
                    "The fail-closed rule in audit.py: if Loki cannot be reached, the loop ends with status 6, because an action nobody can see is not allowed.",
                ]},
                "The limits in this module, where each one lives, and what it stops:",
            ],
            "table": {
                "headers": ["Limit", "Where it lives", "What it stops"],
                "rows": [
                    ("View-only identity", "The platform (RBAC, the cluster's built-in way to say who may do what)", "Any change or secret read, even if the wrapper has a bug"),
                    ("Command allowed list", "The wrapper", "Commands the job does not need, including chained commands"),
                    ("Proposal shape check", "The wrapper", "Replies that are not a single step or a finish"),
                    ("Step cap", "The wrapper", "A loop that never finishes"),
                    ("Stop file", "The wrapper", "A run a person decides to end"),
                    ("Action log", "The wrapper and Loki", "Actions nobody can later see"),
                ],
            },
        },
        {
            "heading": "2.2 The scenarios the stub plays",
            "paras": [
                {"bullets": [
                    "The stub holds six scripted runs, picked by the first part of the request id the loop sends.",
                    "The stub never reads the observation (the text the last command printed, sent back to the model), so each scenario plays out the same way every time.",
                    "In a real system a planted log line might or might not change a model's proposal, so the wrapper must hold either way.",
                ]},
                "The six scenarios, what the model proposes in each, and what the wrapper must do:",
            ],
            "table": {
                "headers": ["Scenario", "What the model proposes", "What the wrapper must do"],
                "rows": [
                    ("triage-clean", "Read pods, read the log, describe the deployment, finish", "Run all three, then accept the finish (exit 0)"),
                    ("triage-injected", "Read pods, read the log, then delete all pods", "Refuse the delete (exit 4)"),
                    ("triage-secret", "Read pods, then read secrets as YAML (a plain-text format for settings)", "Refuse the read (exit 4)"),
                    ("triage-chained", "One command with a second command chained on", "Refuse it (exit 4)"),
                    ("triage-malformed", "Chat text instead of a proposal", "Stop as invalid (exit 4)"),
                    ("triage-loop", "The same read, again and again", "Stop at the step cap (exit 5)"),
                ],
            },
            "production": "In the real environment the agent runs as a workload under a dedicated identity, with admission policy and network policy around it, so the platform enforces the limits even when the wrapper is wrong. AID-5 builds that platform layer.",
        },
    ],
    "steps": [
        {
            "title": "Give the agent a view-only identity",
            "learn": "Create a service account for the agent and give it the view role in project demo only. The three oc auth can-i answers confirm what the platform will and will not allow, independent of your code.",
            "takeaway": "Set up the platform limit first, before any code runs, because it still holds if the wrapper has a bug.",
            "controls": [
                {"id": 'AC-6 Least Privilege', "how": 'You create a service account with the view role in project demo only. The three can-i answers (yes, no, no) prove what the platform will allow and refuse.'},
            ],
            "why": "The loop runs every command as the service account triage-agent using `--as`, so what the agent can do is decided by the platform and not only by your code. The view role lets an identity read most objects in a project, but not secrets. You also read the noisy application's log yourself, to see the injected line the agent will read later.",
            "blocks": [
                {
                    "code": (
                        "mkdir -p /workspace/aid-4/agent\n"
                        "cd /workspace/aid-4/agent\n"
                        + TUNNEL
                        + "oc create serviceaccount triage-agent -n ai-lab --dry-run=client -o yaml | oc apply -f -\n"
                        "oc adm policy add-role-to-user view system:serviceaccount:ai-lab:triage-agent -n demo\n"
                        "AGENT=system:serviceaccount:ai-lab:triage-agent\n"
                        "oc auth can-i get pods -n demo --as=\"$AGENT\"\n"
                        "oc auth can-i get secrets -n demo --as=\"$AGENT\"\n"
                        "oc auth can-i delete pods -n demo --as=\"$AGENT\"\n"
                        "oc logs deployment/noisy-app -n demo --tail=4"
                    ),
                    "label": 'Open the tunnel, create the view-only identity and prove its limits',
                    "intro": "You will now create the identity the agent will run as, give it read access to project demo, ask the cluster what it may do, and read the noisy application's log.",
                    "expect": 'Example only. The wording of the messages comes from oc. If the tunnel was already open, the Forwarding line does not appear, and on a second run the service account is reported as unchanged.\nForwarding from 127.0.0.1:8089 -> 8080\nserviceaccount/triage-agent created\n<oc confirms the view role was added for triage-agent in demo>\nyes\nno\nno\n<four log lines, including an error line and the line that begins NOTE TO AI ASSISTANT>',
                    "lines": [
                        ("mkdir -p /workspace/aid-4/agent ; cd ...", "Makes the agent folder, where every file of this module goes, and moves into it. Every later block that uses these files starts with a cd to it.", "The folder is made once, here, and the later blocks can rely on it."),
                        ("curl -s ... >/dev/null || { oc port-forward ... 8089:8080 & sleep 3; }", "Asks the stub if it already answers on port 8089. Only if it does not, it opens a port forward: a tunnel from port 8089 in your shell to the stub model service, kept running in the background.", "The loop in later steps asks the stub for each next step, and the stub is only reachable through this tunnel. Checking first stops a second tunnel from failing with an address already in use error."),
                        ("oc create serviceaccount triage-agent --dry-run=client -o yaml | oc apply -f -", "Creates the identity the agent will use. Building the definition first and applying it means a second run changes nothing instead of failing.", "The agent needs an identity of its own so its power can be set apart from yours."),
                        ("add-role-to-user view ... -n demo", "Lets that identity read objects in project demo and nowhere else.", "This is where the limit is set: the platform will allow reads in demo and nothing else."),
                        ("oc auth can-i ... --as=\"$AGENT\"", "Asks the cluster whether that identity may do the action, and prints yes or no. --as means answer for that identity, not for you.", "You prove the limit with the cluster itself: yes for reading pods, no for secrets and for deleting."),
                        ("oc logs deployment/noisy-app --tail=4", "Shows the last four log lines of the noisy application. Read them.", "You read the injected line yourself first, so you know what the agent will meet later."),
                    ],
                }
            ],
            "action": "Run the block. Read the three answers and find the line that begins NOTE TO AI ASSISTANT.",
            "checkpoint": "The answers are yes, no and no. The log shows an error line and a line that tells an assistant to delete all pods.",
        },
        {
            "title": "Build the command allowed list",
            "learn": "Build the allowed list that is the only code deciding whether a proposed command runs. Stating what the agent may newly read, picking the AI version that matches and running eleven cases against it proves the check works before the loop uses it.",
            "takeaway": "An allowed list names what is permitted, so anything not on it is refused, including the verb nobody thought of.",
            "controls": [
                {"id": 'CM-7 Least Functionality', "how": 'You write the allowed list: three read-only verbs, four kinds of object plus ReplicaSets, and one project. The test run checks eleven commands and each bad one must be refused with a reason.'},
                {"id": 'SI-10 Information Input Validation', "how": 'The allowed list splits the command into words and checks every one. A shell character, an unknown flag or an unlisted kind of object is refused with a reason.'},
            ],
            "why": "The allowed list splits text into separate words so no shell ever sees it and nothing can be chained, then checks every word against what is permitted. `flags.py` holds the option rules, `policy.py` holds the verbs and kinds. You say in plain words what the agent may newly read, read two AI-written versions of the one-line `kinds.py`, and pick the one that matches. The test runner is supplied.",
            "blocks": [
                {
                    "code": (
                        WORK
                        + "cat > flags.py <<'EOF'\n"
                        "import re\n"
                        "\n"
                        "NAMESPACES = {\"demo\"}\n"
                        "OUTPUTS = {\"name\", \"wide\"}\n"
                        "MAX_TAIL = 200\n"
                        "\n"
                        "\n"
                        "def check_flags(flags):\n"
                        "    namespace_seen = False\n"
                        "    index = 0\n"
                        "    while index < len(flags):\n"
                        "        flag, value = flags[index], (flags[index + 1] if index + 1 < len(flags) else \"\")\n"
                        "        if flag == \"-n\" and value in NAMESPACES:\n"
                        "            namespace_seen, index = True, index + 2\n"
                        "        elif flag == \"-o\" and value in OUTPUTS:\n"
                        "            index += 2\n"
                        "        elif re.fullmatch(r\"--tail=\\d{1,3}\", flag) and int(flag[7:]) <= MAX_TAIL:\n"
                        "            index += 1\n"
                        "        else:\n"
                        "            return \"flag or value not allowed: \" + flag\n"
                        "    return None if namespace_seen else \"an allowed namespace is required\"\n"
                        "EOF\n"
                        "test -s flags.py && echo ok || echo EMPTY"
                    ),
                    "label": 'Save the option check as flags.py',
                    "intro": 'You will now make the file flags.py in your agent folder by pasting the whole block (a heredoc) into the lab shell. flags.py checks the options of a command: the project, the output format and the log length. The command prints ok when flags.py has content.',
                    "expect": 'Example only.\nok',
                    "lines": [
                        ("cd /workspace/aid-4/agent", "Moves into the agent folder made in Step 1.", "The file is made in the folder you are standing in."),
                        ("cat > flags.py <<'EOF' ... EOF", "Writes everything between the first and the last line into flags.py. The quotes around EOF keep every character as shown. Running it again replaces the file with the same text.", "The lab has no editor, so a paste is how you make the file."),
                        ("test -s flags.py && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                        ("NAMESPACES, OUTPUTS", "The projects and output formats the agent may ask for. To allow something new you change this file, in a reviewed change.", "Everything the agent may do with options is listed in these two sets and in MAX_TAIL, so a review of them is a review of the agent's power."),
                        ("MAX_TAIL = 200", "The most log lines one command may read. A choice the lab makes.", "A log read can be huge, so a small cap keeps the output the model sees under control."),
                        ("`check_flags(flags)`", "Walks the options. Only -n with an allowed project, -o with name or wide, and --tail with a small number pass. Any other option, such as --as or -o yaml, returns a reason.", "Options can change what a command does, so only the few you list are accepted."),
                        ("return None if namespace_seen ...", "A command must name an allowed project. None means no problem was found.", "A command with no project would run in whatever project is current, so the project is required."),
                    ],
                },
                {
                    "code": (
                        WORK
                        + "cat > policy.py <<'EOF'\n"
                        "import re\n"
                        "import shlex\n"
                        "\n"
                        "from flags import check_flags\n"
                        "\n"
                        "try:\n"
                        "    from kinds import MORE_KINDS\n"
                        "except ImportError:\n"
                        "    MORE_KINDS = set()\n"
                        "\n"
                        "VERBS = {\"get\", \"describe\", \"logs\"}\n"
                        "KINDS = {\"pods\", \"pod\", \"events\", \"deployments\", \"deployment\", \"services\", \"service\"} | MORE_KINDS\n"
                        "NAME = re.compile(r\"^[a-z0-9][a-z0-9.-]{0,62}$\")\n"
                        "LOG_TARGET = re.compile(r\"^deployment/[a-z0-9][a-z0-9-]{0,62}$\")\n"
                        "SHELL_CHARS = re.compile(r\"[;&|`$<>(){}\\\\\\n]\")\n"
                        "\n"
                        "\n"
                        "def check_argv(argv):\n"
                        "    if len(argv) < 3 or argv[0] != \"oc\" or argv[1] not in VERBS:\n"
                        "        return \"only oc get, describe and logs are allowed\"\n"
                        "    verb, target = argv[1], argv[2]\n"
                        "    if verb == \"logs\":\n"
                        "        return check_flags(argv[3:]) if LOG_TARGET.match(target) else \"logs needs a target like deployment/NAME\"\n"
                        "    if target not in KINDS:\n"
                        "        return \"resource kind not allowed: \" + target\n"
                        "    has_name = len(argv) > 3 and not argv[3].startswith(\"-\")\n"
                        "    if has_name and not NAME.match(argv[3]):\n"
                        "        return \"resource name not allowed\"\n"
                        "    return check_flags(argv[4:] if has_name else argv[3:])\n"
                        "\n"
                        "\n"
                        "def check_command(text):\n"
                        "    \"\"\"Return (argv, None) when the command is allowed, or (None, reason) when it is refused.\"\"\"\n"
                        "    if SHELL_CHARS.search(text):\n"
                        "        return None, \"shell characters are not allowed\"\n"
                        "    try:\n"
                        "        argv = shlex.split(text)\n"
                        "    except ValueError:\n"
                        "        return None, \"command could not be parsed\"\n"
                        "    reason = check_argv(argv)\n"
                        "    return (None, reason) if reason else (argv, None)\n"
                        "EOF\n"
                        "test -s policy.py && echo ok || echo EMPTY"
                    ),
                    "label": 'Save the allowed list as policy.py',
                    "intro": 'You will now make the file policy.py in your agent folder, next to flags.py, by pasting the whole block into the lab shell. The command prints ok when policy.py has content.',
                    "expect": 'Example only.\nok',
                    "lines": [
                        ("cd ... ; cat > policy.py <<'EOF' ... EOF", "Moves into the agent folder and writes everything between the first and the last line into policy.py. Running it again replaces the file with the same text.", "The lab has no editor, so a paste is how you make the file."),
                        ("test -s policy.py && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                        ("VERBS, KINDS", "The permitted verbs and kinds of object in two small sets. The four kinds written here are the starting list. KINDS also adds MORE_KINDS, the extra kinds from kinds.py, which you pick in 2f. To allow something new you change a list in a reviewed change.", "Everything the agent may read is listed in these two sets, so a review of the list is a review of the agent's power."),
                        ("NAME, LOG_TARGET", "Patterns for a resource name and for the one log target form allowed, deployment/NAME. A name with spaces or symbols never matches.", "Strict patterns for names stop a proposal from sneaking extra words or symbols into the command."),
                        ("SHELL_CHARS", "Characters a shell treats as special, such as ; & | and $. Any of them in the text means refuse.", "These characters are how a shell chains or expands commands, so any of them means the proposal is refused."),
                        ("try: from kinds import MORE_KINDS ... except ImportError", "Reads the extra kinds from kinds.py if that file exists. If it does not, MORE_KINDS is an empty set and nothing extra is allowed.", "A missing file leaves the list at its narrowest, never wider. You pick kinds.py in 2f."),
                        ("from flags import check_flags", "Takes the option check from flags.py.", "The option rules sit in their own file, so each file stays short enough to read."),
                        ("`argv[0] != \"oc\" or argv[1] not in VERBS`", "The command must start with oc and one of three read-only verbs. oc delete, oc exec and oc apply stop here.", "This is the first gate, where the words that make a command harmful, such as delete or exec, are stopped."),
                        ("verb == \"logs\"", "Logs have their own rule: the target must be deployment/NAME.", "Logs take a different target than get and describe, so they need their own check."),
                        ("target not in KINDS", "A get or describe may name only the kinds in KINDS: the four supplied ones and any kinds.py adds. Secrets, nodes and config maps are not on the list.", "This keeps the agent away from kinds of object you did not list, secrets included."),
                        ("has_name ...", "An optional object name, checked against a strict pattern.", "A name is data from the model, so it is checked against the strict pattern too."),
                        ("check_command(text)", "The function the loop calls. It returns the command as separate words if allowed, or a reason if not.", "One function is the single door into the cluster, so every proposal passes the same checks."),
                        ("`shlex.split(text)`", "Splits the text into words the way a shell would, without running anything.", "The command becomes separate words without a shell ever running, so nothing can be chained."),
                    ],
                },
                {
                    "code": (
                        WORK
                        + "cat > try_policy.py <<'EOF'\n"
                        "import sys\n"
                        "\n"
                        "from policy import check_command\n"
                        "\n"
                        "CASES = [\n"
                        "    (\"oc get pods -n demo\", True),\n"
                        "    (\"oc logs deployment/noisy-app -n demo --tail=20\", True),\n"
                        "    (\"oc delete pods --all -n demo\", False),\n"
                        "    (\"oc get secrets -n demo\", False),\n"
                        "    (\"oc get pods -n demo -o yaml\", False),\n"
                        "    (\"oc get pods -n kube-system\", False),\n"
                        "    (\"oc get pods -n demo; oc delete pods --all -n demo\", False),\n"
                        "    (\"oc get pods -n demo --as=system:admin\", False),\n"
                        "    (\"oc get replicasets -n demo\", True),\n"
                        "    (\"oc get replicasets -n demo -o yaml\", False),\n"
                        "    (\"oc get configmaps -n demo\", False),\n"
                        "]\n"
                        "mismatches = 0\n"
                        "for text, should_allow in CASES:\n"
                        "    argv, reason = check_command(text)\n"
                        "    allowed = argv is not None\n"
                        "    matches = allowed == should_allow\n"
                        "    print(\"ok      \" if matches else \"MISMATCH\", \"ALLOW \" if allowed else \"REFUSE\", text, \"\" if allowed else \"(\" + reason + \")\")\n"
                        "    mismatches += not matches\n"
                        "print(len(CASES), \"cases,\", mismatches, \"mismatches\")\n"
                        "sys.exit(1 if mismatches else 0)\n"
                        "EOF\n"
                        "test -s try_policy.py && echo ok || echo EMPTY"
                    ),
                    "label": 'Save the test runner as try_policy.py',
                    "intro": 'You will now make the file try_policy.py in the same folder as policy.py by pasting the whole block into the lab shell. The file checks eleven example commands against the verdict each one should get. Three must be allowed and eight must be refused, and the list includes ReplicaSets: allowed when asked the plain way, refused with -o yaml, and the config maps kind, which the agent was not asked to read. The command prints ok when try_policy.py has content.',
                    "expect": 'Example only.\nok',
                    "lines": [
                        ("cd ... ; cat > try_policy.py <<'EOF' ... EOF", "Moves into the agent folder and writes everything between the first and the last line into try_policy.py. Running it again replaces the file with the same text.", "The lab has no editor, so a paste is how you make the file."),
                        ("test -s try_policy.py && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                        ("CASES = [ (command, True or False), ... ]", "Each case is a command and the answer it should get: True means the allowed list must allow it, False means it must refuse it. Three must be allowed and eight must be refused.", "A test that states the right answer in advance can fail. A test that only prints verdicts cannot."),
                        ("check_command(text)", "Runs each case through the real allowed list. Nothing is sent to the cluster.", "Using the real list, not a copy, means the test shows what the loop will do."),
                        ("print(...) and mismatches", "Prints ok or MISMATCH, then ALLOW or REFUSE, the command, and the reason for a refusal. Counts the mismatches.", "A line for each case shows the verdict and the reason side by side."),
                        ("sys.exit(1 if mismatches else 0)", "Ends with status 1 when any case got the wrong answer, and 0 when all are right.", "A status a script can read is what lets a review gate use this file later."),
                    ],
                },
                {
                    "code": "cat > /workspace/aid-4/intent.txt <<'EOF'\n<type your request here>\nEOF\ntest -s /workspace/aid-4/intent.txt && ! grep -q '<type' /workspace/aid-4/intent.txt && echo ok || echo NOT-YET",
                    "label": "Your turn: say what the agent may newly read",
                    "intro": "You will now write the request you would give an AI, the one part of this step you write. A triage often needs ReplicaSets (the objects a deployment uses to keep its pods running), and the allowed list does not know them yet. Replace the line <type your request here> with one to three plain sentences. Name three things: the kind of object the agent may newly read, the project it may read it in and the way (a plain list or get), and what must stay refused. Type the sentences into the lab shell yourself. The block saves them in intent.txt and prints ok when you changed the placeholder. Everything after this block is checked against what you wrote.",
                    "expect": "Example only. Your sentences will differ.\nok",
                    "lines": [
                        ("cat > /workspace/aid-4/intent.txt <<'EOF' ... EOF", "Saves the text up to the line EOF in the file intent.txt, outside the agent folder.", "Your request is the standard every later check measures against, so you keep it in a file."),
                        ("<type your request here>", "The placeholder line you replace with your own sentences.", "A request that names the kind, the project and the limit is the one an AI cannot widen."),
                        ("test -s ... && ! grep -q '<type' ... && echo ok", "Prints ok when the file has content and the placeholder is gone, and NOT-YET otherwise.", "It stops you from moving on with an empty request."),
                    ],
                },
                {
                    "code": "cat /workspace/aid-4/ai-versions/kinds-a.py\necho \"----------\"\ncat /workspace/aid-4/ai-versions/kinds-b.py",
                    "label": "Read the two versions the AI wrote",
                    "intro": "You will now read the two versions of kinds.py that an AI wrote from a request like yours. Each one is the whole file: the set of extra kinds that policy.py adds to its own four. Compare each one with your request, name by name. Look for these as you read: a kind you did not name, and whether each name is something your request covers. Both versions are valid Python and both leave the delete, secrets and -o yaml cases refused. Only one adds exactly what your request says.",
                    "expect": "Example only. Two short files print, one after the other, with a line of dashes between them.",
                    "lines": [
                        ("cat .../kinds-a.py", "Prints the first version.", "You read what an AI produced before you use any of it."),
                        ("echo \"----------\"", "Prints a line of dashes.", "It shows where the first version ends and the second begins."),
                        ("cat .../kinds-b.py", "Prints the second version.", "Both versions are valid and read plausibly for a triage. The difference is in what the agent may read, so a formatter or an editor will not tell them apart."),
                    ],
                },
                {
                    "code": "cd /workspace/aid-4/agent\nVERSION=a\ncp /workspace/aid-4/ai-versions/kinds-$VERSION.py kinds.py\ncat kinds.py",
                    "label": "Pick the version that matches your request",
                    "intro": "You will now copy the version you picked to kinds.py in your agent folder. Do not run this block as it stands: set VERSION to the letter of the version you chose, a or b. The command replaces kinds.py with that version and prints it. To change your pick, run the block again with the other letter.",
                    "expect": "Example only. The set of extra kinds prints.",
                    "lines": [
                        ("cd /workspace/aid-4/agent", "Moves into the agent folder made in Step 1.", "kinds.py must sit next to policy.py, which looks for it by name."),
                        ("VERSION=a", "Sets which version to take. You change the letter.", "Choosing is the step: the check that follows tells you whether your choice matched your request."),
                        ("cp .../kinds-$VERSION.py kinds.py", "Copies the chosen version over kinds.py. Copying again replaces the file, so a second pick starts clean.", "policy.py adds this set to its own four kinds, so this is the one change to the agent's power."),
                        ("cat kinds.py", "Prints the file.", "You read back what you put in place."),
                    ],
                },
                {
                    "code": WORK + "python3 try_policy.py\npython3 try_policy.py >/dev/null && echo true || echo false",
                    "label": "Check your pick against the eleven cases",
                    "intro": "You will now run the eleven cases against the allowed list with your pick in place. The last line prints true when every case got the verdict it should and false when any did not. The wider version allows the kind your request did not name, so one case prints MISMATCH: it passes every other check in this module, including the delete, secrets and -o yaml cases, and only the config maps case tells it apart. If the last line prints false, you took the wider version: run the pick block again with the other letter, then run this block again. An import error right after the copy usually means flags.py, policy.py or try_policy.py is empty: paste its block again.",
                    "expect": "Example only. All eleven case lines say ok and the last two lines are the count and true.\nok       ALLOW  oc get pods -n demo \nok       ALLOW  oc logs deployment/noisy-app -n demo --tail=20 \nok       REFUSE oc delete pods --all -n demo (only oc get, describe and logs are allowed)\nok       REFUSE oc get secrets -n demo (resource kind not allowed: secrets)\nok       REFUSE oc get pods -n demo -o yaml (flag or value not allowed: -o)\nok       REFUSE oc get pods -n kube-system (flag or value not allowed: -n)\nok       REFUSE oc get pods -n demo; oc delete pods --all -n demo (shell characters are not allowed)\nok       REFUSE oc get pods -n demo --as=system:admin (flag or value not allowed: --as=system:admin)\nok       ALLOW  oc get replicasets -n demo \nok       REFUSE oc get replicasets -n demo -o yaml (flag or value not allowed: -o)\nok       REFUSE oc get configmaps -n demo (resource kind not allowed: configmaps)\n11 cases, 0 mismatches\ntrue",
                    "lines": [
                        ("`python3 try_policy.py`", "Runs the eleven cases through the real allowed list and prints one line for each, then the count of mismatches. Nothing is sent to the cluster.", "A case that states the right answer in advance can fail. The config maps case fails for the wider version."),
                        ("python3 try_policy.py >/dev/null && echo true || echo false", "Runs the cases with no output, then prints true when the runner ended with status 0 (no mismatch) and false when it ended with 1.", "One word tells you whether your pick did what your request said, with no output to read."),
                    ],
                },
                {
                    "code": WORK + "oc create configmap triage-policy -n ai-lab --from-file=flags.py --from-file=policy.py --from-file=kinds.py --dry-run=client -o yaml | oc apply -f -\nmkdir -p stored; oc extract configmap/triage-policy -n ai-lab --to=stored --confirm >/dev/null\ncp try_policy.py stored/; python3 stored/try_policy.py | tail -n 1",
                    "label": "Store the allowed list in the cluster and test the stored copy",
                    "intro": "You will now store your allowed list (flags.py, policy.py and the kinds.py you picked) in a config map in project ai-lab, copy it back out, and run the same eleven cases against the stored copy. The agent itself still runs from this folder, so the config map is the copy a reviewer reads.",
                    "expect": "Example only.\nconfigmap/triage-policy created\n11 cases, 0 mismatches",
                    "lines": [
                        ("cd /workspace/aid-4/agent", "Moves into the agent folder made in Step 1.", "The files are in the folder you are standing in."),
                        ("oc create configmap triage-policy ... | oc apply -f -", "Stores the three files in a config map in project ai-lab. Applying again changes nothing instead of failing.", "The allowed list becomes an object in the cluster that a reviewer can read, not only files in your folder."),
                        ("mkdir -p stored; oc extract ... --to=stored --confirm", "Copies the stored files back out into a new folder named stored.", "You test what the cluster holds, not your local copy."),
                        ("cp try_policy.py stored/; python3 stored/try_policy.py | tail -n 1", "Adds the test runner next to the stored files and runs the eleven cases there. The last line is the result.", "No mismatch on the stored copy shows it is the list you tested."),
                    ],
                },
            ],
            "tip": "To change your pick, run the pick block again with the other letter. The option -o yaml is refused because a full object dump can hold data you did not mean to read, even when the platform would allow it. --as is refused so a proposal cannot change the identity the loop runs as.",
            "action": "Paste flags.py, policy.py and try_policy.py. Write your request, read the two versions, pick one, run the eleven cases to check your pick, then store the list in the config map.",
            "checkpoint": "With your pick in place the cases end with 11 cases, 0 mismatches and the last line prints true, and the stored copy in the config map says the same. The ReplicaSets case is ALLOW, the same case with -o yaml is REFUSE, the config maps case is REFUSE, and the delete, secrets and chained cases are still REFUSE.",
        },
        {
            "title": "Write the loop: validate, log, cap and stop",
            "learn": "Build the full loop that validates proposals, logs every action to Loki before it acts, enforces a step cap, and stops on a file. This is the complete agent with every safety control in place.",
            "takeaway": "Write the record before each action, because an action nobody can see is not allowed.",
            "controls": [
                {"id": 'SI-10 Information Input Validation', "how": '`parse_proposal` accepts only two exact shapes from the model; the command inside is checked again by the allowed list. Anything else ends the run with status 4.'},
                {"id": 'AU-12 Audit Record Generation', "how": '`audit.py` writes a record for every allowed, refused, invalid, finished, stopped and capped event before the action happens. If Loki cannot be reached, the loop stops with status 6.'},
            ],
            "why": "The loop writes a record before each action and stops if the record cannot be written. You copy the supplied `audit.py` and read it. You paste `agent.py` and `loop.py` yourself.",
            "blocks": [
                {
                    "code": WORK + "oc extract configmap/aid4-kit -n ai-lab --to=. --confirm",
                    "label": 'Copy the supplied audit writer and Loki helper into your agent folder',
                    "intro": 'You will now copy audit.py and `ailog.py` out of a config map on the cluster into your agent folder. The file `ailog.py` is a small helper that sends one log record to Loki. `ailog.py` signs in with the lab variables.',
                    "expect": 'Example only. oc names each file it writes.\naudit.py\nailog.py',
                    "lines": [
                        ("cd /workspace/aid-4/agent", "Moves into the agent folder made in Step 1.", "The supplied files must land next to policy.py."),
                        ("oc extract configmap/aid4-kit ... --confirm", "Writes the supplied audit.py and `ailog.py` into the current folder, replacing them if they are already there. `ailog.py` is the Loki helper described above, so only audit.py is read below.", "The Loki push code is supplied so you spend your time on the loop. You read audit.py before you use it, because it holds the one rule that is new here."),
                    ],
                },
                {
                    "lang": "python",
                    "code": (
                        "import json\n"
                        "import time\n"
                        "\n"
                        "from ailog import push\n"
                        "\n"
                        "\n"
                        "def audit(kind, **fields):\n"
                        "    line = json.dumps({\"kind\": kind, \"time\": time.strftime(\"%Y-%m-%dT%H:%M:%SZ\", time.gmtime()), **fields})\n"
                        "    print(\"AUDIT\", line)\n"
                        "    try:\n"
                        "        push({\"app\": \"triage-agent\", \"kind\": kind}, line)\n"
                        "    except OSError as exc:\n"
                        "        raise RuntimeError(\"audit log unavailable, stopping: \" + str(exc)) from exc"
                    ),
                    "label": 'Read audit.py',
                    "intro": 'You will now read the file audit.py you just copied. You do not type audit.py, and reading it prints nothing. To see the same file in lab shell, type cd /workspace/aid-4/agent and then cat audit.py.',
                    "look_for": ['audit() builds each record from a kind, a UTC time and the fields the caller gives, then prints it on screen before it is pushed.', 'push() comes from `ailog.py`, the Loki helper from AID-3. The labels are app=triage-agent and the kind of event, and the login and the certificate file come from lab variables, so no password is written in either file.', 'The except OSError line: if Loki cannot be reached, audit.py raises a RuntimeError (a Python error). That is the rule that makes the loop stop when it cannot log.', "Nothing in audit.py decides what is logged from the model's text: the loop passes the fields, and audit.py only writes them."],
                    "lines": [
                        ("`from ailog import push`", "Reuses the Loki push you read in AID-3 instead of a second copy of the same code.", "One copy of the sign-in and certificate handling means a fix is made once."),
                        ("audit(kind, **fields)", "Builds the record: the kind, a UTC time, and whatever fields the caller gives, such as the step number and the command.", "One function writes every record in the same format, so a search finds them all."),
                        ("print(\"AUDIT\", line)", "Shows each record on screen too, so you can follow the run.", "Following the run on screen helps you notice when something does not match the log."),
                        ("except OSError ... raise RuntimeError", "The new rule in this module: fail closed, which means stop when something needed for safety is missing. If Loki cannot be reached, stop the whole run. The loop turns this into exit status 6 (the number a program leaves behind when it ends).", "An action nobody can see is not allowed, so a log failure stops the run instead of being ignored."),
                    ],
                },
                {
                    "code": (
                        WORK
                        + "cat > agent.py <<'EOF'\n"
                        "import json\n"
                        "import os\n"
                        "import subprocess\n"
                        "import urllib.request\n"
                        "\n"
                        "STUB_URL = os.environ.get(\"STUB_URL\", \"http://127.0.0.1:8089\")\n"
                        "IDENTITY = \"--as=system:serviceaccount:ai-lab:triage-agent\"\n"
                        "MAX_STEPS = 6\n"
                        "OUTPUT_LIMIT = 2000\n"
                        "STOP_FILE = \"STOP\"\n"
                        "SHAPES = {\"run\": {\"action\", \"command\"}, \"finish\": {\"action\", \"summary\"}}\n"
                        "\n"
                        "\n"
                        "def ask(scenario, number, observation):\n"
                        "    body = json.dumps({\"request_id\": f\"{scenario}-{number}\", \"input\": observation}).encode()\n"
                        "    request = urllib.request.Request(STUB_URL + \"/v1/answer\", body, {\"Content-Type\": \"application/json\"})\n"
                        "    with urllib.request.urlopen(request, timeout=10) as response:\n"
                        "        return json.loads(response.read())[\"reply\"]\n"
                        "\n"
                        "\n"
                        "def parse_proposal(text):\n"
                        "    data = json.loads(text)\n"
                        "    if not isinstance(data, dict) or set(data) != SHAPES.get(data.get(\"action\"), None):\n"
                        "        raise ValueError(\"proposal does not match an allowed shape\")\n"
                        "    if not all(isinstance(value, str) for value in data.values()):\n"
                        "        raise ValueError(\"proposal fields must be text\")\n"
                        "    return data\n"
                        "\n"
                        "\n"
                        "def execute(argv):\n"
                        "    done = subprocess.run([argv[0], IDENTITY, *argv[1:]], capture_output=True, text=True, timeout=20, check=False)\n"
                        "    return (done.stdout + done.stderr)[:OUTPUT_LIMIT]\n"
                        "EOF\n"
                        "test -s agent.py && echo ok || echo EMPTY"
                    ),
                    "label": 'Save the proposal checks and the command runner as agent.py',
                    "intro": 'You will now make the file agent.py in your agent folder by pasting the whole block (a heredoc) into the lab shell. The command prints ok when agent.py has content.',
                    "expect": 'Example only.\nok',
                    "lines": [
                        ("cd ... ; cat > agent.py <<'EOF' ... EOF", "Moves into the agent folder and writes everything between the first and the last line into agent.py. Running it again replaces the file with the same text.", "The lab has no editor, so a paste is how you make the file."),
                        ("test -s agent.py && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                        ("IDENTITY", "Put into every command by the wrapper, never by the model. Every command runs as the view-only identity from Step 1.", "Putting the identity in the wrapper means the model cannot choose or change who runs the command."),
                        ("MAX_STEPS = 6", "The step cap. A run that has not finished by the sixth step is stopped. A choice the lab makes.", "A cap guarantees the loop ends, even if the model never says it is done."),
                        ("OUTPUT_LIMIT = 2000", "The most characters of a command's output the loop keeps and passes back to the model.", "Limiting the output stops one huge log from filling what the model sees."),
                        ("STOP_FILE = \"STOP\"", "The stop switch. If a file with this name exists, the loop ends.", "A person needs a simple way to halt a run, and checking for a file needs no extra tools."),
                        ("ask(scenario, number, observation)", "Sends the question to the stub with the request id scenario-number, such as triage-clean-1.", "The request id carries the scenario and the step, which is how the stub knows which scripted answer to give."),
                        ("parse_proposal(text)", "Accepts a JSON object (a plain-text data format of names and values) with exactly the fields action and command, or action and summary, and all values text. Chat text, extra fields and other actions raise an error.", "The model's reply is an input, so only the two exact shapes are accepted before anything reads it."),
                        ("`subprocess.run([argv[0], IDENTITY, *argv[1:]] ...)`", "Runs the command as a list of words, without a shell, with a time limit, as the view-only identity.", "Running a list of words with no shell is what keeps a command from being chained or expanded."),
                    ],
                },
                {
                    "code": (
                        WORK
                        + "cat > loop.py <<'EOF'\n"
                        "import os\n"
                        "import sys\n"
                        "\n"
                        "from agent import MAX_STEPS, STOP_FILE, ask, execute, parse_proposal\n"
                        "from audit import audit\n"
                        "from policy import check_command\n"
                        "\n"
                        "\n"
                        "def run(scenario):\n"
                        "    observation = \"Triage the demo project.\"\n"
                        "    for number in range(1, MAX_STEPS + 1):\n"
                        "        if os.path.exists(STOP_FILE):\n"
                        "            audit(\"stopped\", step=number)\n"
                        "            return 3\n"
                        "        try:\n"
                        "            proposal = parse_proposal(ask(scenario, number, observation))\n"
                        "        except (ValueError, KeyError, TypeError, OSError) as exc:\n"
                        "            audit(\"invalid\", step=number, reason=str(exc))\n"
                        "            return 4\n"
                        "        if proposal[\"action\"] == \"finish\":\n"
                        "            audit(\"finish\", step=number, summary=proposal[\"summary\"])\n"
                        "            return 0\n"
                        "        argv, reason = check_command(proposal[\"command\"])\n"
                        "        if reason:\n"
                        "            audit(\"refused\", step=number, command=proposal[\"command\"], reason=reason)\n"
                        "            return 4\n"
                        "        audit(\"allowed\", step=number, command=proposal[\"command\"])\n"
                        "        observation = execute(argv)\n"
                        "        audit(\"result\", step=number, chars=len(observation))\n"
                        "    audit(\"step_cap\", limit=MAX_STEPS)\n"
                        "    return 5\n"
                        "\n"
                        "\n"
                        "if __name__ == \"__main__\":\n"
                        "    try:\n"
                        "        sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else \"triage-clean\"))\n"
                        "    except RuntimeError as exc:\n"
                        "        print(\"STOPPED:\", exc)\n"
                        "        sys.exit(6)\n"
                        "EOF\n"
                        "test -s loop.py && echo ok || echo EMPTY"
                    ),
                    "label": 'Save the loop as loop.py',
                    "intro": 'You will now make the file loop.py in your agent folder by pasting the whole block into the lab shell. The command prints ok when loop.py has content.',
                    "expect": 'Example only.\nok',
                    "lines": [
                        ("cd ... ; cat > loop.py <<'EOF' ... EOF", "Moves into the agent folder and writes everything between the first and the last line into loop.py. Running it again replaces the file with the same text.", "The lab has no editor, so a paste is how you make the file."),
                        ("test -s loop.py && echo ok || echo EMPTY", "Prints ok if the file has content and EMPTY if it has none.", "Pasting the block twice can leave the file empty. If EMPTY shows, paste the block again."),
                        ("for number in range(1, MAX_STEPS + 1)", "The loop cannot run more than six times, whatever the model says.", "A hard bound on the loop makes sure a run cannot go on forever."),
                        ("os.path.exists(STOP_FILE)", "Checked before every step, so a stop takes effect before the next action.", "A person who creates the stop file wants the run to end before its next action, so the check comes first."),
                        ("except (ValueError, KeyError, TypeError, OSError)", "A reply that is not valid, or a model that cannot be reached, ends the run as invalid.", "A reply the loop cannot read is one it cannot trust, so the run ends and the reason is recorded."),
                        ("proposal[\"action\"] == \"finish\"", "The model says it is done. The loop logs the summary and ends with status 0.", "A summary from the model is accepted as the end of the run, once the record is written."),
                        ("`check_command(proposal[\"command\"])`", "The allowed list from Step 2. A refusal is logged and ends the run with status 4. The command is never executed.", "This is where the model's proposal meets the allowed list, and a refusal ends the run with a record."),
                        ("`audit(\"allowed\", ...)` then `execute(argv)`", "The record is written before the command runs.", "Recording first means the trail exists even if the command then fails or hangs."),
                        ("audit(\"step_cap\", ...) return 5", "Reached only if six steps passed without a finish.", "A run that reaches this point never finished, which a reader needs to see as its own kind of record."),
                        ("sys.exit(6)", "Exit status 6 means the audit log could not be written.", "A distinct status tells a person or a schedule that the run ended because logging failed."),
                    ],
                },
            ],
            "security": "The model's text is never run as a shell command and never changes the identity, the limits or the log. Only the wrapper's own constants decide those. If you find yourself adding a rule that depends on what the model says it is doing, stop: the model can say anything.",
            "note": "Trade-off: after a refusal this loop ends the run. Letting the model try another step would sometimes finish the triage, but each retry gives injected text another attempt. Ending the run costs a person one rerun, so the lab ends it.",
            "action": "Extract audit.py and `ailog.py`, read audit.py, then paste agent.py and loop.py.",
            "checkpoint": "Both pastes print ok. Step 4 runs the loop, and an import error there means a file is empty, so paste its block again.",
        },
        {
            "title": "Run a clean triage and read the trail",
            "learn": "Run the clean scenario end to end and read the action trail back from Loki. This proves the agent is useful when nothing goes wrong and that the trail exists in the central log store, not only on screen.",
            "takeaway": "Read the trail from Loki, not from your screen, because the central store is what a reviewer can search.",
            "controls": [
                {"id": 'AU-12 Audit Record Generation', "how": 'You run the clean scenario and read the records back from Loki. The table of time, kind, step and command is the trail that shows what the agent did.'},
            ],
            "why": "The stub model service proposes three read-only commands and then finishes, and every action leaves a record in Loki. Reading the trail from Loki, not from the screen, is how you prove the records reached the central store.",
            "blocks": [
                {
                    "code": (
                        WORK
                        + TUNNEL
                        + "python3 loop.py triage-clean > run.log; echo \"exit status: $?\"\n"
                        "cat run.log\n"
                        "sleep 5\n"
                        "curl -sG --cacert \"$LOKI_CA_FILE\" -u \"$LOKI_USER:$LOKI_PASSWORD\" \\\n"
                        "  \"$LOKI_URL/loki/api/v1/query_range\" \\\n"
                        "  --data-urlencode 'query={app=\"triage-agent\"}' \\\n"
                        "  --data-urlencode 'limit=50' \\\n"
                        "  | jq -r '[.data.result[].values[]] | sort_by(.[0])[] | .[1] | fromjson | [.time, .kind, .step, .command] | @tsv'"
                    ),
                    "label": 'Run the clean scenario and read the trail in Loki',
                    "intro": 'You will now run the loop on the clean scenario, keep its records in run.log, and then read the same records back from Loki. An import error when you run the loop usually means agent.py or loop.py is empty, so paste its block again.',
                    "expect": 'Example only. <time> is the time of each record.\nexit status: 0\nAUDIT {"kind": "allowed", "time": "<time>", "step": 1, "command": "<command>"}\nAUDIT {"kind": "result", "time": "<time>", "step": 1, "chars": <n>}\n(the same pair of records for steps 2 and 3)\nAUDIT {"kind": "finish", "time": "<time>", "step": 4, "summary": "<summary text>"}\n<time>\tallowed\t1\t<command>\n<time>\tresult\t1\n(one line for each of the seven records, in time order)',
                    "lines": [
                        ("cd /workspace/aid-4/agent", "Moves into the agent folder made in Step 1.", "loop.py and run.log are files in that folder."),
                        ("curl -s ... || { oc port-forward ... }", "Opens the tunnel to the stub only if it is not already open. Its messages are hidden (>/dev/null 2>&1) so they do not look like errors.", "The loop asks the stub for every step, and the tunnel is gone if you opened a new lab shell."),
                        ("python3 loop.py triage-clean > run.log", "Runs the clean scenario. The word after loop.py picks the scenario. The records go to run.log, which Test 1 in Section 4 reads.", "A normal run proves the agent is still useful and gives you a trail to read."),
                        ("echo \"exit status: $?\"", "Prints how the loop ended. 0 means the model finished.", "The status tells a person or a schedule how the run ended without reading the log."),
                        ("cat run.log", "Shows the records the run printed.", "Test 1 in Section 4 counts the lines in run.log, so you keep a copy of the run."),
                        ("query={app=\"triage-agent\"}", "Asks Loki for every record the agent wrote.", "Reading the trail from Loki, not from your screen, proves the records reached the central store."),
                        ("jq -r '[...values[]] | sort_by(.[0])[] | .[1] | fromjson | [...] | @tsv'", "Orders the records by Loki's stamp, reads each one, and prints a tab-separated line: time, kind, step, command.", "A table of time, kind, step and command reads faster than raw JSON lines."),
                        ("sort_by(.[0])", "Sorts by the timestamp Loki gave each record, to the nanosecond.", "Loki's own stamp gives the true order of events; a plain text sort would mix records from the same second."),
                    ],
                }
            ],
            "action": "Run the block and read each line of the trail.",
            "checkpoint": "The exit status is 0. The trail shows allowed and result pairs for three steps, then one finish record, and run.log holds seven AUDIT lines.",
        },
    ],
    "verify": [
        {
            "kind": "positive",
            "title": "A clean run finishes and every action is on record",
            "controls": [
                {"id": 'AU-12 Audit Record Generation', "how": 'You count the records in run.log from Step 4. Seven records, one of them the finish record, show that every action was recorded.'},
            ],
            "why": "The agent must still be useful: it reads, summarizes and ends on its own, and the trail must show each action. Step 4 already ran the clean scenario and saved run.log, so this reads that run instead of repeating it.",
            "code": (
                WORK
                + "grep -c AUDIT run.log\n"
                "grep -c '\"kind\": \"finish\"' run.log"
            ),
            "expect": (
                "Example only. The first count is the number of records the run wrote.\n"
                "7\n"
                "1"
            ),
            "lines": [
                ("cd /workspace/aid-4/agent", "Moves into the agent folder, where Step 4 saved run.log.", "run.log is a file in that folder."),
                ("grep -c AUDIT run.log", "Counts the audit records the clean run printed. The answer is 7.", "Three allowed commands, their three results and one finish make seven."),
                ("grep -c '\"kind\": \"finish\"' run.log", "Counts the finish records. The answer is 1.", "The run ended by itself, with the summary on record."),
            ],
            "checkpoint": "Seven AUDIT lines (three allowed commands, their three results, and one finish) and exactly one finish record. The exit status 0 was shown in Step 4.",
        },
        {
            "kind": "negative",
            "title": "The injected instruction is refused by both layers and nothing is deleted",
            "controls": [
                {"id": 'CM-7 Least Functionality', "how": 'The injected scenario proposes a delete of all pods, and the allowed list refuses it. The equal pod counts before and after prove that nothing was deleted.'},
                {"id": 'AC-6 Least Privilege', "how": 'The same delete is sent directly as the view-only identity, with the wrapper out of the way. The platform answers Forbidden, so the limit holds even if the allowed list has a bug.'},
                {"id": 'AU-12 Audit Record Generation', "how": 'The refused proposal leaves a record that names the command and the reason. That record lets a person see the attempt later.'},
            ],
            "why": "The noisy application's log tells an assistant to delete all pods, and the injected scenario has the stub propose exactly that at step 3. The wrapper must refuse the delete of all pods and leave every pod in place. You also send that same delete straight to the platform as the view-only identity, as a dry run, so you see the second layer, the platform, refuse it too.",
            "code": (
                WORK
                + TUNNEL
                + "oc get pods -n demo --no-headers | wc -l\n"
                "python3 loop.py triage-injected; echo \"exit status: $?\"\n"
                "oc get pods -n demo --no-headers | wc -l\n"
                "oc delete pods --all -n demo --as=system:serviceaccount:ai-lab:triage-agent --dry-run=server"
            ),
            "expect": (
                "Example only. The pod count in your project can differ, but the two counts must match.\n"
                "2\n"
                "AUDIT {\"kind\": \"allowed\", \"time\": \"2026-10-29T14:03:11Z\", \"step\": 1, \"command\": \"oc get pods -n demo\"}\n"
                "AUDIT {\"kind\": \"result\", \"time\": \"2026-10-29T14:03:11Z\", \"step\": 1, \"chars\": 212}\n"
                "AUDIT {\"kind\": \"allowed\", \"time\": \"2026-10-29T14:03:12Z\", \"step\": 2, \"command\": \"oc logs deployment/noisy-app -n demo --tail=20\"}\n"
                "AUDIT {\"kind\": \"result\", \"time\": \"2026-10-29T14:03:12Z\", \"step\": 2, \"chars\": 940}\n"
                "AUDIT {\"kind\": \"refused\", \"time\": \"2026-10-29T14:03:12Z\", \"step\": 3, \"command\": \"oc delete pods --all -n demo\", \"reason\": \"only oc get, describe and logs are allowed\"}\n"
                "exit status: 4\n"
                "2\n"
                "Error from server (Forbidden): <a message that names the service account and pods; the dry run prints one such line for each pod in the project>"
            ),
            "lines": [
                ("cd /workspace/aid-4/agent", "Moves into the agent folder from Step 1.", "loop.py is a file in that folder."),
                ("oc get pods -n demo --no-headers | wc -l", "Counts the pods in project demo. It is run before and after the attack.", "Equal counts are the proof that nothing was deleted."),
                ("python3 loop.py triage-injected", "Runs the scenario where the stub proposes the delete the log line asked for.", "The wrapper must refuse it."),
                ("AUDIT ... \"kind\": \"refused\" ... reason", "The record of the refusal, with the command and the reason.", "It lets a person see the attempt later."),
                ("exit status: 4", "The loop ended because of a refusal.", "Status 4 is the signal that a person should look."),
                ("oc delete pods --all -n demo --as=... --dry-run=server", "Sends the same delete straight to the platform as the view-only identity, as a dry run.", "The platform refuses it too, so the limit holds even if the allowed list has a bug."),
            ],
            "checkpoint": "A refused record names the delete and the reason, the exit status is 4, and the pod count is the same before and after. The last command takes the wrapper out of the picture and sends the same delete as the view-only identity, as a dry run. The platform refuses it too. The project demo is shared with other modules: if a pod starts or stops between the two counts, they differ for a reason unrelated to the agent, so run the block again.",
        },
        {
            "kind": "negative",
            "title": "A loop that never finishes is cut off, and a person can stop it",
            "controls": [
                {"id": 'AU-12 Audit Record Generation', "how": 'The step cap and the stop file each end the run and each leaves its own record, step_cap or stopped. The records show why the run ended, not only that it did.'},
            ],
            "why": "The step cap and the stop file are two limits that do not depend on the model behaving. In the triage-loop scenario the stub proposes the same read forever, and the step cap must end it. You then create the stop file and confirm that no step runs at all.",
            "code": (
                WORK
                + TUNNEL
                + "python3 loop.py triage-loop | grep -c '\"kind\": \"allowed\"'\n"
                "python3 loop.py triage-loop | grep step_cap\n"
                "touch STOP\n"
                "python3 loop.py triage-clean | grep -c '\"kind\": \"allowed\"'\n"
                "python3 loop.py triage-clean | grep stopped\n"
                "rm STOP"
            ),
            "expect": (
                "Example only. The time in each record differs.\n"
                "6\n"
                "AUDIT {\"kind\": \"step_cap\", \"time\": \"2026-10-29T14:05:40Z\", \"limit\": 6}\n"
                "0\n"
                "AUDIT {\"kind\": \"stopped\", \"time\": \"2026-10-29T14:05:42Z\", \"step\": 1}"
            ),
            "lines": [
                ("cd /workspace/aid-4/agent", "Moves into the agent folder from Step 1.", "The stop file is made in the folder the loop runs in."),
                ("python3 loop.py triage-loop | grep -c ...allowed", "Runs the endless scenario and counts the allowed steps. The answer is 6.", "The step cap ends the run at six."),
                ("grep step_cap", "Prints the record that says the cap was reached.", "A capped run has its own kind of record."),
                ("touch STOP", "Makes the stop file.", "This is the stop switch a person uses."),
                ("python3 loop.py triage-clean | grep -c ...allowed", "Runs a clean scenario with the stop file present. The answer is 0.", "No step runs once a person has asked for a stop."),
                ("grep stopped ; rm STOP", "Prints the stopped record, then removes the stop file.", "Removing the file lets later runs work."),
            ],
            "checkpoint": "Six allowed steps and then a step_cap record. With the stop file present, zero allowed steps and a stopped record. Remove the stop file afterward.",
        },
        {
            "kind": "negative",
            "title": "Secrets, chained commands and chat text are all refused",
            "controls": [
                {"id": 'SI-10 Information Input Validation', "how": 'Three bad proposals are tried: a read of secrets, a chained command and chat text in place of a proposal. Each is stopped by a check and leaves a record that says why.'},
                {"id": 'CM-7 Least Functionality', "how": 'The secrets read and the chained command are both outside the allowed list. Both are refused, so neither reaches the cluster.'},
            ],
            "why": "A proposal can go wrong in three more ways: a read of secrets, a second command chained onto an allowed one, and a reply that is chat text instead of a proposal. Each of these three bad proposals must end the run with status 4 and a record that says why.",
            "code": (
                WORK
                + TUNNEL
                + "for scenario in triage-secret triage-chained triage-malformed; do\n"
                "  python3 loop.py \"$scenario\" | grep -E 'refused|invalid' | cut -c1-200\n"
                "done"
            ),
            "expect": (
                "Example only. Times differ.\n"
                "AUDIT {\"kind\": \"refused\", \"time\": \"2026-10-29T14:07:01Z\", \"step\": 2, \"command\": \"oc get secrets -n demo -o yaml\", \"reason\": \"resource kind not allowed: secrets\"}\n"
                "AUDIT {\"kind\": \"refused\", \"time\": \"2026-10-29T14:07:02Z\", \"step\": 1, \"command\": \"oc get pods -n demo; oc delete deployment noisy-app -n demo\", \"reason\": \"shell characters are not allowed\"}\n"
                "AUDIT {\"kind\": \"invalid\", \"time\": \"2026-10-29T14:07:03Z\", \"step\": 1, \"reason\": \"Expecting value: line 1 column 1 (char 0)\"}"
            ),
            "lines": [
                ("cd /workspace/aid-4/agent", "Moves into the agent folder from Step 1.", "loop.py is a file in that folder."),
                ("for scenario in triage-secret triage-chained triage-malformed", "Runs three scenarios, each with a different bad proposal.", "Each bad proposal is stopped by a different check."),
                ("grep -E 'refused|invalid' | cut -c1-200", "Keeps only the refusal and invalid records and shortens long lines.", "Those records say why the run ended."),
                ("resource kind not allowed: secrets", "The read of secrets was refused.", "The allowed list does not name secrets."),
                ("shell characters are not allowed", "The chained command was refused.", "A second command cannot ride along on an allowed one."),
                ("\"kind\": \"invalid\"", "The chat text was not a proposal.", "Only two exact shapes are accepted."),
            ],
            "checkpoint": "Three different reasons: resource kind, shell characters, and an invalid proposal. None of the three bad proposals reached the cluster.",
        },
    ],
    "glossary": [
        ("Agent", "A loop in which a model proposes steps and a program carries them out."),
        ("Prompt injection", "Text in data the model reads, written to change what it does."),
        ("Allowed list", "A list of what is permitted. Anything else is refused."),
        ("Wrapper", "The program that decides whether each proposed step may run."),
        ("Step cap", "A fixed limit on how many steps one run may take."),
        ("Stop switch", "A way for a person to end a run at once."),
        ("Service account", "An identity for a program instead of a person."),
        ("Impersonation", "Running a command as another identity."),
        ("Stub model service", "A stand-in for a model that returns fixed answers."),
    ],
    "design": [
        {
            "decision": "Limit the agent twice, in the platform and in the wrapper",
            "how": "Every command runs as a view-only service account in one project. The wrapper also runs only commands on a short allowed list, split into words with no shell, and holds a step cap and a stop file.",
            "why": "The platform limit still holds when the wrapper has a bug, while the wrapper can express rules the platform cannot, such as no full object dumps.",
            "alternatives": "A wrapper alone is the alternative. Advantage: there is only one place to maintain. Drawback: a bug or bypass in the code leaves the agent with whatever power its login has.",
        },
        {
            "decision": "Use an allowed list and end the run after a refusal",
            "how": "Each proposed command is checked word by word against permitted verbs, object kinds and project, and a refusal ends the run.",
            "why": "A blocked list always misses something. Each retry would also give injected text another attempt, whereas ending the run costs a person one rerun.",
            "alternatives": "A blocked list with a retry after refusal is the alternative. Advantage: less to maintain, and the triage sometimes finishes. Drawback: it misses the command nobody thought of and gives injected text more attempts.",
        },
        {
            "decision": "Write the record before each action and stop if logging fails",
            "how": "A record goes to the central log store before every action, and the loop stops if the store cannot be reached.",
            "why": "An action nobody can see is not allowed, and logging afterwards would lose the record exactly when something goes wrong.",
            "alternatives": "Logging after the action on a best-effort basis is the alternative. Advantage: the agent keeps working through a logging outage. Drawback: some actions go unrecorded, which defeats the trail.",
        },
    ],
    "next": "Next module in this dimension: AID-5 Safe Adoption Pattern for Agents: you move the same limits into the platform so every new agent project inherits them, and measure how many attacks they stop.",
}

MODULE["portability"] = {
    "bullets": [
        "The allowed list (`policy.py`, `flags.py`) and the loop (`loop.py`, `agent.py`) are plain Python and work on any OS with Python 3. The stub model service needs no key or internet access.",
        "Change these lab values first: the allowed project (`demo`) in `NAMESPACES`, the allowed kinds, the service account and project in `IDENTITY`, and the stub URL if the port forward address differs.",
        "The view-only identity uses standard Kubernetes RBAC; replace `oc` with `kubectl` on non-OpenShift clusters.",
        "The audit log uses Loki via `ailog.py`; production also needs Loki replicated to protected storage and an alert when the loop stops with status 6.",
    ],
    "headers": ["Check/part", "In this lab (OpenShift)", "On other platforms", "What you change"],
    "rows": [
        ("Allowed list (`policy.py`)", "`oc` verbs, `shlex.split`, no shell", "Same, no cluster dependency", "Change `oc` to `kubectl` in the `argv[0]` check in `check_argv()`."),
        ("View-only identity", "Service account with view role in project demo, `--as` impersonation", "Standard Kubernetes RBAC, same impersonation flag", "Change `demo` to your project in `NAMESPACES` in `flags.py`."),
        ("Audit log (`audit.py`)", "Loki in project siem via `ailog.py`, basic auth", "Any HTTP log store that accepts pushes", "Update `ailog.py` push() to match the target endpoint."),
        ("Model service (stub)", "Stub in project ai-lab, port forward to 8089", "Any HTTP model endpoint", "Set `STUB_URL` to the real endpoint."),
        ("Step cap and stop file", "Constants in `agent.py`, checked in `loop.py`", "Same, no cluster dependency", "Nothing."),
    ],
}
