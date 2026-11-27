"""GRC-5: Continuous Control Monitoring Design (CA-7, CM-6, CM-3). Engineering track, level 5."""

NIST = "nist-sp-800-53r5-full.md"

SCOPE = '''{
  "max_age_minutes": 120,
  "controls": [
    {"id": "CM-6", "policies": ["grc-no-latest-tag"]},
    {"id": "CM-7", "policies": ["grc-no-privileged"]},
    {"id": "CM-8", "policies": ["grc-require-owner-label"]},
    {"id": "SI-7", "policies": ["grc-require-signed-images"]},
    {"id": "SA-11", "policies": []}
  ]
}
'''

CONVERT_A = '''import json
import subprocess
import sys
import uuid
from datetime import datetime, timezone

NAMESPACE, SCOPE = sys.argv[1], json.load(open(sys.argv[2]))
TIME = "%Y-%m-%dT%H:%M:%SZ"


def now():
    return datetime.now(timezone.utc).strftime(TIME)


def observations():
    cmd = ["oc", "get", "policyreports.wgpolicyk8s.io", "-n", NAMESPACE, "-o", "json"]
    run = subprocess.run(cmd, capture_output=True, text=True, check=True)
    found = []
    for report in json.loads(run.stdout)["items"]:
        for r in report.get("results", []):
            what = report.get("scope") or (r.get("resources") or [{}])[0]
            seen = datetime.fromtimestamp(r["timestamp"]["seconds"], timezone.utc)
            found.append({
                "uuid": str(uuid.uuid4()),
                "description": f"{r['policy']} on {what.get('kind')}/{what.get('name')}: {r['result']}",
                "methods": ["TEST"],
                "collected": seen.strftime(TIME),
                "props": [{"name": "policy", "value": r["policy"]}, {"name": "result", "value": r["result"]}],
            })
    return found
'''

CONVERT_B = '''def prop(item, name):
    return next(p["value"] for p in item["props"] if p["name"] == name)


def finding(control, observed):
    mine = [o for o in observed if prop(o, "policy") in control["policies"]]
    if not mine:
        return None
    bad = any(prop(o, "result") in ("fail", "error", "warn") for o in mine)
    state = "not-satisfied" if bad else "satisfied"
    target = {"type": "objective-id", "target-id": control["id"].lower(), "status": {"state": state}}
    return {"uuid": str(uuid.uuid4()), "title": control["id"], "target": target,
            "related-observations": [{"observation-uuid": o["uuid"]} for o in mine]}


observed = observations()
findings = [f for f in (finding(c, observed) for c in SCOPE["controls"]) if f]
run = {"uuid": str(uuid.uuid4()), "title": "Monitoring run for " + NAMESPACE, "start": now(),
       "end": now(), "observations": observed, "findings": findings}
metadata = {"title": "Team control monitoring", "last-modified": now(), "version": "1"}
print(json.dumps({"assessment-results": {"uuid": str(uuid.uuid4()), "metadata": metadata, "results": [run]}}))
'''

DRIFT_A = '''import json
import subprocess
import sys

MODE, NAMESPACE = sys.argv[1], sys.argv[2]


def listing(kind):
    cmd = ["oc", "get", kind, "-n", NAMESPACE, "-o", "json"]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)["items"]


def snapshot():
    state = {}
    for item in listing("deployments"):
        pod = item["spec"]["template"]["spec"]
        images = sorted(c["image"] for c in pod["containers"])
        state["deployment/" + item["metadata"]["name"]] = {"images": images, "security": pod.get("securityContext", {})}
    for item in listing("rolebindings"):
        subjects = sorted(s["kind"] + "/" + s["name"] for s in item.get("subjects", []))
        state["rolebinding/" + item["metadata"]["name"]] = {"role": item["roleRef"]["name"], "subjects": subjects}
    for item in listing("networkpolicies"):
        state["networkpolicy/" + item["metadata"]["name"]] = item["spec"]
    return state
'''

DRIFT_B = '''if MODE == "snapshot":
    print(json.dumps(snapshot(), sort_keys=True))
else:
    try:
        baseline = json.load(open(sys.argv[3]))
    except OSError:
        print(json.dumps({"drift": None, "reason": "no baseline"}))
    else:
        print(json.dumps(compare(baseline, snapshot())))
'''

WORK = "cd /workspace/grc-5/monitor-work\n"


def heredoc(name, text):
    return "cat > " + name + " <<'EOF'\n" + text + "EOF\n"


MODULE = {
    "intent_at_end": True,
    "id": "GRC-5",
    "slug": "ContinuousMonitoring",
    "title": "Continuous Control Monitoring Design",
    "draft": (
        "Nothing here has run on a live cluster. The converter reads Kyverno policy reports through the API group `wgpolicyk8s.io`, and assumes each result carries a policy name, a result value and a timestamp in seconds; the Kyverno reports guide shows results with a policy, a result and a timestamp in seconds, and the resource in the report scope field; confirm on this release with `oc get policyreports.wgpolicyk8s.io -n demo -o yaml`. "
        "Reports for the Audit policies appear only after Kyverno scans existing objects, so the first run can show fewer results than the scan will eventually produce. The scan interval is a Kyverno setting that is not confirmed here. "
        "The output is assessment-results style JSON: it follows the main shape of the OSCAL assessment-results model (a result with observations and findings that point at them), but it is not checked against the full OSCAL schema, and it does not claim to be. "
        "The monitor runs as a scheduled job under a service account that has read access to the demo namespace only. The job runs in a public Python image and copies `oc` out of a public OpenShift CLI image first. "
        "The freshness limit of 120 minutes and the schedule of every 15 minutes are lab values chosen in the module, not requirements from any framework document."
    ),
    "controls": ["CA-7", "CM-6", "CM-3"],
    "mentions": ["CM-7", "CM-8", "SI-7", "SA-11", "VM-5"],
    "unit_values_ok": ["3 minutes", "15 minute", "120 minute", "15 minutes", "120 minutes", "3 hours", "2 minutes", "60 percent", "8 runs"],
    "tool_why": True,
    "hide_draft": True,
    "hover": True,
    "terms_at_end": True,
    "minutes": {"hands_on": 41, "verify": 19},
    "tools": [
        "Kyverno policy reports (free, open source)",
        "python3",
        "jq",
        "oc",
    ],
    "diagrams": [
        {
            "id": "flow",
            "title": "Cluster state in, three numbers out",
            "caption": "Lab (test) setup, part 1 of 2: scripts in your lab shell read the policy reports and cluster state of one team namespace and save an approved baseline in the build project. In production the baseline changes through a reviewed pull request, results go to storage that cannot be edited after writing, and a GitOps tool shows drift as a built-in feature. Each step below adds one part, drawn with thick lines. Step 5 is drawn in the second picture.",
            "per_step": True,
            "skip_steps": (5,),
            "rankdir": "TB",
            "columns": [["scope", "convert", "measure", "drift"], ["rep", "state", "base"]],
            "font_scale": 1.25,
            "ranksep": 1.1,
            "nodesep": 0.3,
            "max_height_in": 4.8,
            "step_notes": {
                1: "You decide which controls are in scope and which policy gives evidence for each, and save that as scope.json in your lab shell. Two controls will have none, on purpose.",
                2: "A converter script in your lab shell reads the policy reports from the demo namespace and writes assessment-results style JSON to a file in your lab shell, with observations and findings.",
                3: "A snapshot of approved state is saved as the baseline in a config map in the build project. A drift check script compares that baseline with the live objects in the demo namespace. You ask an AI for its compare function and pick the version that does the job.",
                4: "A measure script reads the converter's file and the scope file in your lab shell and prints the percent of controls with automated evidence, the percent that is fresh, and the oldest evidence age.",
            },
            "zones": [
                {"id": "lab", "label": "Lab shell (a container\non your computer)", "kind": "boundary"},
                {"id": "aws", "icon": "aws/group-AWS-Cloud", "label": "Lab cluster (your OpenShift\ncluster, in AWS)", "kind": "boundary", "labelloc": "b"},
                {"id": "demo", "icon": "brands/openshift", "label": "Demo project\n(the team's namespace)", "parent": "aws", "kind": "group", "labelloc": "b"},
                {"id": "build", "icon": "brands/openshift", "label": "Build project\n(where the monitor runs)", "parent": "aws", "kind": "group", "labelloc": "b"},
            ],
            "key": {"brands/json": "JSON file", "brands/python": "Python script", "k8s/cm": "Kubernetes config map", "aws/group-AWS-Cloud": "AWS Cloud", "brands/openshift": "OpenShift project"},
            "nodes": [
                {"id": "rep", "title": "Policy reports", "sub": "Kyverno results", "zone": "demo", "s": 1},
                {"id": "state", "title": "Live team objects", "sub": "Deployments, role bindings,\nnetwork policies", "zone": "demo", "s": 3},
                {"id": "scope", "icon": "brands/json", "title": "Scope file", "sub": "scope.json", "zone": "lab", "kind": "warn", "s": 1},
                {"id": "convert", "icon": "brands/python", "title": "Converter script", "sub": "convert.py", "zone": "lab", "s": 2},
                {"id": "measure", "icon": "brands/python", "title": "Measure script", "sub": "measure.py", "zone": "lab", "kind": "ok", "s": 4},
                {"id": "drift", "icon": "brands/python", "title": "Drift check script", "sub": "drift.py", "zone": "lab", "s": 3},
                {"id": "base", "icon": "k8s/cm", "title": "Baseline", "sub": "monitor-baseline", "zone": "build", "kind": "ok", "s": 3},
            ],
            "edges": [
                {"a": "scope", "b": "convert", "label": "Guides", "s": 2},
                {"a": "convert", "b": "rep", "n": 1, "label": "Reads", "s": 2},
                {"a": "drift", "b": "state", "n": 2, "label": "Reads", "s": 3},
                {"a": "drift", "b": "base", "n": 3, "label": "Saved as", "s": 3},
                {"a": "convert", "b": "measure", "n": 4, "label": "Feeds", "s": 4},
            ],
            "why_built": (
                "You work with the three scripts in the lab shell on your computer, the same workspace you used in the foundation module and in the earlier GRC modules. "
                "This module adds a monitor that runs in the build project on the cluster and looks at one other project, the demo project, which stands for a team's own namespace. "
                "The reports and the live objects stay in the demo project, because that is where Kyverno already records its results and where the team's objects live, so the monitor reads them and never copies or changes them. "
                "The scripts, the scope file and the baseline are stored as config maps in the build project, so a second team can copy the monitor and change little besides the scope file. "
                "The scheduled job runs as a service account that can only read the demo project, so a fault in a script cannot change the team's objects. "
                "Results go to their own volume so each run leaves a record that outlives its pod."
            ),
            "reading": [
                "Scope file: lists the controls to monitor, the policy that gives evidence for each, and the freshness limit.",
                "Policy reports: the results Kyverno records for objects in the demo namespace; the converter reads them.",
                "Converter script: turns the policy reports into assessment-results style JSON with observations and findings.",
                "Live team objects: deployments, role bindings and network policies in the demo namespace right now.",
                "Drift check script: takes a snapshot of the live objects and compares them with the approved baseline.",
                "Baseline: a saved snapshot of the approved state, kept as a config map in the build project.",
                "Measure script: reads the converter's results file and prints coverage, freshness and age numbers.",
            ],
            "setup": [
                ("Converter, drift check and measure scripts", "Config map monitor-scripts in the build namespace, run by the scheduled job", "The job needs the scripts inside the cluster, and one config map lets a second team copy the whole monitor."),
                ("Scope file", "In the same config map as the scripts", "It is the one team-specific part, so changing it is all another team has to do."),
                ("Baseline", "Config map monitor-baseline in the build namespace", "The approved state is a visible object that a reviewer can read and approve."),
            ],
        },
        {
            "id": "schedule",
            "title": "From scripts to a scheduled job",
            "caption": "Lab (test) setup, part 2 of 2 (step 5): you pack the scripts and the scope file into a config map in the build project. A scheduled job mounts it, runs all three scripts every 15 minutes as a read-only service account, and writes the results to the results volume. Other teams reuse it by changing the scope file and the namespace name.",
            "rankdir": "LR",
            "columns": [["measure"], ["kit", "sa"], ["cron"], ["out"]],
            "font_scale": 1.5,
            "ranksep": 0.5,
            "nodesep": 0.3,
            "max_height_in": 4.8,
            "zones": [
                {"id": "lab", "label": "Lab shell (a container\non your computer)", "kind": "boundary"},
                {"id": "build", "icon": "brands/openshift", "label": "Build project\n(where the monitor runs)", "kind": "boundary"},
            ],
            "key": {"brands/python": "Python script", "k8s/cm": "Kubernetes config map", "k8s/cronjob": "Kubernetes CronJob", "k8s/sa": "Kubernetes service account", "k8s/pvc": "Kubernetes volume claim", "brands/openshift": "OpenShift project"},
            "nodes": [
                {"id": "measure", "icon": "brands/python", "title": "The three scripts", "sub": "Converter, drift check\nand measure", "zone": "lab"},
                {"id": "kit", "icon": "k8s/cm", "title": "Script kit", "sub": "monitor-scripts", "zone": "build"},
                {"id": "sa", "icon": "k8s/sa", "title": "Service account", "sub": "monitor-reader", "zone": "build", "kind": "warn"},
                {"id": "cron", "icon": "k8s/cronjob", "title": "Scheduled job", "sub": "control-monitor\nevery 15 minutes", "zone": "build"},
                {"id": "out", "icon": "k8s/pvc", "title": "Results volume", "sub": "monitor-pvc", "zone": "build", "kind": "ok"},
            ],
            "edges": [
                {"a": "measure", "b": "kit", "n": 1, "label": "Packed into"},
                {"a": "kit", "b": "cron", "n": 2, "label": "Mounted"},
                {"a": "sa", "b": "cron", "n": 3, "label": "Runs as", "beside": True},
                {"a": "cron", "b": "out", "n": 4, "label": "Writes", "kind": "ok"},
            ],
            "reading": [
                "The three scripts: the converter, drift check and measure scripts from your lab shell, packed together with the scope file.",
                "Script kit: a config map in the build project that holds the three scripts and the scope file.",
                "Service account: the read-only identity monitor-reader that the scheduled job runs as.",
                "Scheduled job: a CronJob that mounts the script kit and runs all three scripts every 15 minutes.",
                "Results volume: each run writes its own set of result files here.",
            ],
            "setup": [
                ("Scheduled job", "A CronJob in the build namespace", "A monitor you run by hand is only a report, so the cluster starts it on a timetable."),
                ("Service account monitor-reader", "The build namespace, with read access to the demo namespace only", "The monitor can see the team's objects but cannot change them."),
                ("Results volume", "Volume claim monitor-pvc in the build namespace", "Each run leaves its own files that outlive the pod."),
            ],
        },
    ],
    "prereq": [
        "ENG-0 Terminal, Git and Your Lab (typing commands in lab shell, reading oc get output, and making a file with a heredoc)",
    ],
    "lab_needs": [],
    "lab": {
        "start": "lab start grc-5",
        "env": [],
    },
    "objectives": [
        {"label": "Skill", "text": "Build and run three scripts that turn Kyverno policy reports and cluster state into assessment-results JSON, a drift comparison, and coverage numbers, then deploy them as a scheduled job."},
        {"label": "Tools", "text": "`oc` reads the cluster and `jq` picks fields out of its JSON replies; a Python converter script reads Kyverno policy reports; a drift script compares live state with a baseline; a measure script computes coverage and age."},
        {"label": "Security Function", "text": "Answers three questions continuously: which controls have automated evidence, how old is it, and has the cluster state drifted from the approved baseline."},
        {"label": "NIST CA-7 Continuous Monitoring", "text": "A CronJob runs all three scripts every 15 minutes. Each run writes results and three numbers: coverage, freshness and oldest age. Controls with no evidence stay in the denominator so the gap shows."},
        {"label": "NIST CM-6 Configuration Settings", "text": "The drift script compares live deployments, role bindings and network policies against a baseline. Any difference is named. A missing baseline reports unknown, never no drift."},
        {"label": "NIST CM-3 Configuration Change Control", "text": "The baseline is the approved state, kept as a config map a reviewer can read. A difference names a change that did not arrive through the reviewed path."},
    ],
    "requirement": (
        "Continuous monitoring (checking controls again and again instead of once a year) is only useful if a team can answer three questions at any time: "
        "which controls have evidence produced by a machine, how old is that evidence, and has anything changed since the last approved state? "
        "This module builds that for one team namespace (a named section of the cluster, which is the group of servers that runs your lab). Policy reports (the results that Kyverno, a policy engine, records about cluster objects) and the objects themselves become a machine-readable result "
        "(assessment-results style JSON, meaning a result that holds observations and findings), "
        "a drift check (a comparison of live state against an approved baseline, a saved copy of the approved settings) reports changes, "
        "and a measurement turns it all into numbers you can track. The design is a scope file, so another team gets the same monitor by listing its own controls."
    ),
    "requirement_bullets": [
        "Purpose: answer three monitoring questions continuously (coverage, freshness, and drift) for one team namespace (CA-7, CM-6, CM-3).",
        "Three Python scripts read Kyverno policy reports, snapshot cluster objects, and compute coverage and age numbers.",
        "A scope file lists the controls in scope and the policy that gives evidence for each; another team changes this file and the namespace name in the job file.",
        "A CronJob in the build project runs all three scripts every 15 minutes and writes results to a volume.",
    ],
    "mapping": [
        {
            "control": "CA-7 Continuous Monitoring",
            "plain": "A monitoring strategy exists, controls are assessed on an ongoing basis, and results are reported.",
            "source": "NIST",
            "tool": "A CronJob that runs three Python scripts over Kyverno policy reports. Explained in sections 2.1 and 2.2.",
            "covered": "Section 3, Steps 2 and 4: the converter and the measure script produce the results and the numbers. Section 3, Step 5: a CronJob runs them on a schedule. Section 4, Tests 1 and 3: you read the numbers and see old evidence stop counting as current.",
            "cite": [
                {"file": NIST, "quote": "Ongoing control assessments in accordance with the continuous monitoring strategy"},
            ],
        },
        {
            "control": "CM-6 Configuration Settings",
            "plain": "Settings are implemented as approved, and changes to them are monitored and controlled.",
            "source": "NIST",
            "tool": "The drift script and a baseline kept in a config map. Explained in section 2.3.",
            "covered": "Section 3, Step 3: the drift script compares live settings with the baseline. Section 4, Test 2: an unapproved change is found. Section 4, Test 4: a missing baseline reports unknown.",
            "cite": [
                {"file": NIST, "quote": "Monitor and control changes to the configuration settings in accordance with organizational policies and procedures"},
            ],
        },
        {
            "control": "CM-3 Configuration Change Control",
            "plain": "Changes to the system are reviewed and approved before they are made.",
            "source": "NIST",
            "tool": "The baseline config map monitor-baseline and the drift script. Explained in section 2.3.",
            "covered": "Section 3, Step 3: the baseline is the approved state. Section 4, Test 2: a difference from it is reported by name.",
            "cite": [
                {"file": NIST, "quote": "Review proposed configuration-controlled changes to the system and approve or disapprove such changes"},
            ],
        },
    ],
    "intent": [
        {
            "control": "CA-7 Continuous Monitoring",
            "feared": "A control is assessed once, then silently stops working, and nobody learns until the next assessment.",
            "scope": "The controls in the team's scope file, in one namespace.",
            "question": "For each control, is there machine-made evidence, and how old is it right now?",
            "evidence": "Assessment-results style JSON per run, and a measurement with coverage, freshness and oldest age.",
            "sufficient": "Every control in scope either has evidence newer than the freshness limit or is listed as having none. NIST leaves the frequency and metrics organization-defined. The lab runs every 15 minutes and accepts evidence up to 120 minutes old, which are lab values.",
            "tieoff": "A control with no evidence, or with stale evidence, is named in the measurement so its owner can act. The team that owns the namespace owns the list.",
            "tool": "The converter (Step 2), the measure script (Step 4) and the scheduled job (Step 5).",
        },
        {
            "control": "CM-6 Configuration Settings",
            "feared": "A setting is changed by hand and nobody notices, because the only record is the original build.",
            "scope": "Deployments, role bindings and network policies in the team namespace.",
            "question": "Does the live state still equal the approved state?",
            "evidence": "The drift result: whether anything differs, and the names of what was added, removed or changed.",
            "sufficient": "The comparison is automated, runs on a schedule, and names every difference. A missing baseline reports unknown.",
            "tieoff": "A difference is either approved (the baseline is updated through review) or reversed. The team lead decides which.",
            "tool": "The drift script (Step 3), compared against a baseline kept as a config map.",
        },
        {
            "control": "CM-3 Configuration Change Control",
            "feared": "Changes reach the cluster by a path that skips review.",
            "scope": "The same objects as the drift check.",
            "question": "Is every difference from the baseline a change someone approved?",
            "evidence": "A baseline that was itself reviewed, and a drift list that is empty or matched to approvals.",
            "sufficient": "The baseline changes only through the same review as any other change. A difference with no matching approval is a finding.",
            "tieoff": "Updating the baseline is the act of approving a change, so it needs a reviewer other than the author.",
            "tool": "The baseline config map and the drift script (Step 3). Review of the baseline file is the one human step.",
        },
    ],
    "terms": [
        ("Continuous monitoring", "Checking controls on a schedule so problems appear in hours, not at the next yearly assessment."),
        ("Assessment results", "A standard way to write down what was checked and what was found. In OSCAL, a result holds observations and findings."),
        ("Observation", "One fact that was collected, with the time it was collected."),
        ("Finding", "A conclusion about a control, such as satisfied or not satisfied, that points at the observations behind it."),
        ("Policy report", "A list of the results Kyverno recorded when it checked objects against its policies."),
        ("Baseline", "A saved copy of the approved settings that live state is compared against."),
        ("Drift", "Any difference between live state and the baseline."),
        ("Evidence age", "How many minutes ago the newest observation for a control was collected."),
        ("Freshness limit", "The oldest age you accept for evidence to still count as current."),
        ("Scope file", "A small file that lists the controls a team monitors and the policy that gives evidence for each."),
        ("Control", "A written requirement for how a system is protected or run. Each one has an ID and a name."),
        ("Evidence", "A saved answer to a question about the system, with the time it was collected."),
        ("Machine-readable", "Written so that a program can read it without a person, for example as JSON."),
        ("Denominator", "The total a percentage is taken out of. Here it is every control in the scope file."),
        ("Stale evidence", "Evidence older than the freshness limit, so it no longer describes the system now."),
        ("Cluster", "A group of servers that work together as one system. Here it is your own OpenShift cluster in AWS."),
        ("Namespace", "A named section of the cluster that keeps workloads apart. OpenShift also calls it a project."),
        ("Pod", "One running copy of a program inside the cluster."),
        ("Deployment", "A cluster object that keeps a set of pods running from one image."),
        ("Label", "A name and value attached to a cluster object, such as an owner."),
        ("Security context", "Settings on a pod that limit what its programs may do."),
        ("Config map", "A stored file or setting that the cluster keeps and can hand to a program."),
        ("Service account", "An identity for a program instead of a person."),
        ("Role binding", "An object that gives a user or service account a role in one namespace."),
        ("Network policy", "A rule that limits which pods may talk to which."),
        ("CronJob", "A cluster object that starts a job on a repeating schedule."),
        ("Job", "A one-off piece of work the cluster runs once, to the end."),
        ("Volume claim", "A request for disk space that lasts longer than one pod."),
        ("Kyverno", "A policy engine that checks cluster objects against rules."),
        ("Policy", "A rule the cluster checks. Kyverno holds the policies in this lab."),
        ("Audit mode", "A policy setting that lets a request through and only records a report afterward."),
        ("OSCAL", "A set of standard data formats for security controls and their assessment."),
        ("JSON", "A plain-text format for data: names and values written inside curly braces."),
        ("Snapshot", "A saved copy of the state of chosen objects at one moment."),
        ("GitOps", "A way of running a cluster in which the approved state lives in a git repository and a tool keeps the cluster equal to it."),
        ("Python", "A programming language. The scripts in this module are written in it."),
        ("Function", "A named piece of code that takes inputs and gives back an answer. You pick the compare function in Step 3."),
        ("Coverage", "The share of controls in scope that have automated evidence."),
        ("Mount", "To make a config map or volume appear as files inside a running pod."),
        ("Dictionary", "A Python collection of names, each with a value. Here each name is an object such as rolebinding/extra-admin and its value is that object's settings."),
        ("oc", "The OpenShift command-line tool. It sends your commands to the cluster."),
        ("jq", "A command-line tool that reads and picks fields out of JSON."),
    ],
    "concepts": [
        {
            "heading": "2.1 Three questions, three numbers",
            "controls": [
                {"id": 'CA-7 Continuous Monitoring'},
            ],
            "paras": [
                {"bullets": [
                    "The monitor answers three questions: how much of the control set has automated evidence, how fresh is it, and has anything drifted.",
                    "Freshness gets two numbers, a percent and the oldest age. Drift is a true, false or null answer, not a number.",
                    "A single pass or fail hides the cases that matter most.",
                    "A control with no evidence looks the same as a passing control if only failures are counted.",
                    "The monitor keeps controls with no evidence in the denominator, so the gap stays visible.",
                ]},
                {
                    "control": 'CA-7: Continuous Monitoring',
                    "text": 'The control asks the organization to develop a system-level continuous monitoring strategy and carry it out: choose metrics, set frequencies for monitoring and assessment, assess and monitor on an ongoing basis, analyze the results, respond, and report. NIST leaves the metrics and frequencies organization-defined. This is done using:',
                },
                {"bullets": [
                    "The scope file: lists the controls to monitor and the policy that gives evidence for each.",
                    "The scheduled job: a CronJob that runs the three scripts and produces the results and the three numbers (automated evidence, freshness, drift).",
                    "The schedule and the freshness limit: the 15-minute schedule and the 120-minute limit are the lab's own values, not requirements.",
                ]},
                "The table shows the three questions as four values, because freshness gets two, and what a bad value means:",
            ],
            "table": {
                "headers": ["Question", "Number", "How it is computed", "What a bad value means"],
                "rows": [
                    ("Is it automated?", "automated_percent", "Controls with at least one finding, over controls in scope", "Part of the control set depends on people remembering"),
                    ("Is it current?", "fresh_percent", "Controls whose newest observation is within the freshness limit", "Evidence exists but may no longer describe the system"),
                    ("How old is the worst?", "oldest_age_minutes", "Largest evidence age across controls with evidence", "A collector may have stopped"),
                    ("Has it changed?", "drift", "True, false, or null (unknown) from the baseline comparison", "Null means the answer is not known, not that nothing changed"),
                ],
            },
        },
        {
            "heading": "2.2 Design choices and what each one trades",
            "paras": [
                {"bullets": [
                    "The scope file separates the team-specific part from the code, so a second team changes one file.",
                    "The scope file must be reviewed like code: a wrong entry makes the numbers wrong without any script failing.",
                    "A control with an empty policy list stays in scope and counts against the automated share.",
                    "Removing a control from the scope would raise the coverage number and hide the gap.",
                    "A short freshness limit raises false alarms, because one missed run flags a control. A long limit hides a collector that has stopped.",
                    "The lab uses 120 minutes with a 15-minute schedule, so about 8 runs can fail before a control goes stale.",
                ]},
            ],
        },
        {
            "heading": "2.3 Drift detection and its blind spots",
            "controls": [
                {"id": 'CM-6 Configuration Settings'},
                {"id": 'CM-3 Configuration Change Control'},
            ],
            "paras": [
                {"bullets": [
                    "The drift check records deployment images and security context, role binding roles and subjects, and network policy settings.",
                    "A change to a config map or secret is invisible to the drift check.",
                    "The list of what the snapshot holds is itself a design decision to review.",
                    "Fields that change on their own, such as a restart count, are left out to keep the output readable.",
                ]},
                {
                    "control": 'CM-6: Configuration Settings',
                    "text": 'The control asks the organization to establish and document configuration settings, implement them, approve deviations, and monitor and control changes to them. This is done using:',
                },
                {"bullets": [
                    "The drift script: snapshots deployments, role bindings and network policies and compares them with the baseline, naming what was added, removed or changed.",
                    "The baseline config map: holds the approved settings the snapshot is compared with.",
                    "The null answer: a missing baseline gives unknown, never no drift.",
                ]},
                {
                    "control": 'CM-3: Configuration Change Control',
                    "text": 'The control asks the organization to review proposed configuration-controlled changes, approve or disapprove them, and implement only approved changes. This is done using:',
                },
                {"bullets": [
                    "The baseline config map monitor-baseline: holds the approved state where a reviewer can read it.",
                    "The drift script: reports any difference from the baseline as a change that did not arrive through the approved path.",
                    "The limit: the monitor finds such a change after the fact and does not review or block it.",
                ]},
            ],
            "production": "In the real environment the baseline lives in a git repository and changes through a reviewed pull request, results go to storage that cannot be edited after writing, and a GitOps tool such as Argo CD shows drift as a built-in feature. The lab uses a config map so the comparison logic is visible.",
        },
    ],
    "steps": [
        {
            "title": "Choose the scope and look at what the cluster already records",
            "learn": "Reading the policy reports and saving scope.json fixes the denominator for every percentage the monitor will produce.",
            "takeaway": "Start from the evidence that exists, not from the control list.",
            "controls": [
                {"id": 'CA-7 Continuous Monitoring', "how": 'You save scope.json with the controls in scope, the policy for each, and the freshness limit. Two controls have no policy on purpose, so the gap shows in the numbers.'},
            ],
            "why": "Start from the evidence that exists. The scope file links each control to a policy. A control with no policy stays in the denominator and shows as a gap.",
            "blocks": [
                {
                    "code": (
                        "mkdir -p /workspace/grc-5/monitor-work\n"
                        "cd /workspace/grc-5/monitor-work\n"
                        "oc get clusterpolicy\n"
                        "oc get policyreports.wgpolicyk8s.io -n demo -o json | jq '[.items[].results[]? | {policy, result}] | group_by(.policy) | map({policy: .[0].policy, results: map(.result)})'"
                    ),
                    "label": 'List the policies and read the reports',
                    "intro": 'You will now make a working folder, then list the Kyverno policies and read the policy reports (the results Kyverno recorded about objects). The last command reads every result for the demo namespace. The commands only read, so running them again is safe.',
                    "expect": 'Example only. Your policies and results will differ. (A Kyverno deprecation warning may print before the policy list.)\nNAME  ADMISSIONS  BACKGROUND  VALIDATE ACTION  READY ...\n(the policies, including grc-no-latest-tag, grc-no-privileged and grc-require-owner-label)\n[\n  {\n    "policy": "<policy name>",\n    "results": [ "<result>", "..." ]\n  }\n]\n(one entry for each policy that has reported)',
                    "lines": [
                        ("mkdir -p ... ; cd ...", "Makes a working folder and moves into it.", "All the scripts and results for this module sit in one folder, apart from other modules."),
                        ("oc get clusterpolicy", "Lists the policies Kyverno enforces or audits. Their names go in the scope file.", "The scope file names policies, so you need to see which ones exist before you write it."),
                        ("`oc get policyreports.wgpolicyk8s.io -n demo -o json` | jq ...", "Reads the policy reports of the team namespace as JSON, then keeps the policy name and result and groups them by policy.", "These reports are the evidence the monitor will use. Grouping by policy shows which policies produce results at all, so you can match each one to a control."),
                    ],
                },
                {
                    "code": WORK + heredoc("scope.json", SCOPE),
                    "label": 'Save the scope file',
                    "intro": 'You will now save this JSON as scope.json in the monitor-work folder. Paste all the lines at once into the lab shell.',
                    "expect": 'Example only. Saving the file prints nothing.',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder from the block above.", "The file is made in the folder you stand in."),
                        ("cat > scope.json <<'EOF' ... EOF", "Saves everything between the first and last line as scope.json. The quotes around EOF keep every character as typed.", "No editor is needed; the paste is the whole file."),
                        ("max_age_minutes", "The freshness limit. Evidence older than this does not count as current.", "A monitor must say how old is too old. Putting the number in a file makes it a reviewed choice and not a hidden one."),
                        ("controls", "One entry per control in scope, in the order you want them reported.", "This list is the denominator for every percentage later, so a control left out here is also left out of the numbers."),
                        ("id", "The control the entry is about.", "The measure script matches findings to controls by this ID."),
                        ("policies", "The Kyverno policies whose results count as evidence for that control. An empty list means no automated evidence yet.", "This links each control to a machine source. An empty list is how you record that no machine evidence exists yet."),
                    ],
                },
            ],
            "action": "Run the first block, then paste the second.",
            "checkpoint": "The policy list shows at least the three policies `grc-no-latest-tag`, `grc-no-privileged` and `grc-require-owner-label` (a policy left from another module may also be listed), the report summary shows results for them, and scope.json exists. SI-7 names a signed-images policy that this lab does not create, and SA-11 lists none, so those two controls have no evidence, on purpose.",
        },
        {
            "title": "Convert policy reports into assessment-results JSON",
            "learn": "Running the converter turns Kyverno results into standard-shaped observations and findings that other tools can read.",
            "takeaway": "Each observation carries the time Kyverno recorded, so the age measurement is honest.",
            "controls": [
                {"id": 'CA-7 Continuous Monitoring', "how": 'Each Kyverno result becomes an observation, and each control becomes a finding. The output is results.json, which the measure script reads.'},
            ],
            "why": "Policy reports are Kyverno-specific. The converter turns them into assessment-results style JSON other tools can read. The first block reads the cluster, the second builds findings from observations, and the third runs the converter.",
            "blocks": [
                {
                    "code": WORK + heredoc("convert_a.py", CONVERT_A),
                    "label": 'Save the first part of the converter',
                    "intro": 'You will now save this first part as convert_a.py in the monitor-work folder. The second part follows in the next block. Paste all the lines at once into the lab shell.',
                    "expect": 'Example only. Saving the file prints nothing.',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder.", "The file is made in the folder you stand in."),
                        ("cat > convert_a.py <<'EOF' ... EOF", "Saves everything between the first and last line as convert_a.py.", "No editor is needed; the paste is the whole file."),
                        ("NAMESPACE, SCOPE = ...", "Reads the namespace and the scope file from the command line.", "The same script then works for any team, because the namespace and the scope arrive as inputs."),
                        ("now()", "The current time in UTC (the world standard time), to the second.", "Several parts of the output need the current time, so one helper gives them all the same format."),
                        ("observations()", "Runs oc, walks every result in every report, and builds one observation per result.", "This is the part that touches the cluster, so keeping it in one function makes the rest easy to read and to test."),
                        ("check=True", "A failed oc call stops the script.", "Silence would look like a healthy system, so the script must stop when it cannot read the reports."),
                        ("scope", "Per-resource reports name the object in the report's scope field, not in each result, so the description takes the kind and name from there.", "Without this the description would not say which object a result is about, and a reader could not trace it."),
                        ("timestamp seconds", "Uses the time Kyverno recorded for the result, not the time you ran the script. That is what makes the age honest.", "The freshness number in Step 4 is honest only if it is based on when Kyverno checked and not on when you ran this script."),
                    ],
                },
                {
                    "code": WORK + heredoc("convert_b.py", CONVERT_B) + "cat convert_a.py convert_b.py > convert.py\n",
                    "label": 'Add the second part of the converter',
                    "intro": 'You will now save the second part as convert_b.py, then join both parts into convert.py. Paste all the lines at once into the lab shell.',
                    "expect": 'Example only. Saving the files prints nothing.',
                    "lines": [
                        ("cat > convert_b.py <<'EOF' ... EOF", "Saves the second part as convert_b.py.", "No editor is needed; the paste is the whole file."),
                        ("cat convert_a.py convert_b.py > convert.py", "Joins the two parts, first part first. It replaces convert.py each time, so repeating the step never doubles the code.", "The converter is one complete script."),
                        ("prop()", "Reads one named property from an observation.", "Both the finding and later steps need to read a property, so one helper does it."),
                        ("finding()", "For one control, collects the observations of its policies. With none, it returns nothing, so that control gets no finding.", "This is where the evidence for one control becomes a conclusion about that control."),
                        ("any(... in (\"fail\", \"error\", \"warn\"))", "One bad result makes the control not satisfied. Skipped results are neither good nor bad here.", "In this monitor one bad result is enough to mark the control not satisfied, so a failure cannot be averaged away."),
                        ("related-observations", "Links the finding to the facts behind it, so a reader can trace a conclusion to its evidence.", "A reader who doubts a conclusion can follow the link to the facts behind it."),
                        ("the last lines", "Builds the result, wraps it with the metadata, and prints one JSON document.", "The output is one document that other tools can read, and the numbers in Step 4 come from this file."),
                    ],
                },
                {
                    "code": (
                        WORK +
                        "python3 -m py_compile convert.py\n"
                        "python3 convert.py demo scope.json > results.json\n"
                        "jq '.\"assessment-results\".results[0].findings[] | {title, state: .target.status.state, evidence: (.\"related-observations\" | length)}' results.json"
                    ),
                    "label": 'Run the converter and read the findings',
                    "intro": 'You will now check convert.py, run it on the demo namespace, and print each finding.',
                    "expect": 'Example only. Your counts will differ.\n(py_compile prints nothing)\n{\n  "title": "CM-6",\n  "state": "<state>",\n  "evidence": <n>\n}\n(a block like this for CM-7, then CM-8 with state not-satisfied; no block for SI-7 or SA-11)',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder.", "The scripts and scope.json are found from here."),
                        ("py_compile", "Checks the file is valid Python. It prints nothing when it is.", "A typing mistake is easier to find here than in the output of a run."),
                        ("python3 convert.py demo scope.json > results.json", "Runs the converter for the demo namespace and saves the result.", "This produces the results.json file that the measure script reads in Step 4."),
                        ("jq ... findings[]", "Prints one block per finding: the control, its state, and how many observations back it.", "You check the conclusions against what you expect before anything else uses them."),
                    ],
                },
            ],
            "action": "Paste the two file blocks in order, then run the commands.",
            "checkpoint": "Findings appear for CM-6, CM-7 and CM-8 only, each with at least one observation. SI-7 and SA-11 have no finding. CM-8 reads not-satisfied because the lab's demo-app deployment has no owner label.",
        },
        {
            "title": "Capture a baseline and detect drift",
            "learn": "Taking the baseline and choosing between two AI versions of the compare function makes the drift check name any difference from the approved state.",
            "takeaway": "A missing baseline must report unknown, never no drift.",
            "controls": [
                {"id": 'CM-6 Configuration Settings', "how": 'You take a snapshot and store it as the baseline, so drift is false until something changes. Any difference is named.'},
                {"id": 'CM-3 Configuration Change Control', "how": 'The baseline is the approved state, kept in a config map a reviewer can read. A difference names a change that skipped review.'},
            ],
            "why": "The drift script has two modes: snapshot and compare. The baseline is kept as a config map so a reviewer can read it. You say what counts as drift and pick the AI version of the compare function that does it.",
            "blocks": [
                {
                    "code": WORK + heredoc("drift_a.py", DRIFT_A) + heredoc("drift_b.py", DRIFT_B),
                    "label": 'Save the supplied parts of the drift check',
                    "intro": 'You will now save two supplied files in the monitor-work folder: drift_a.py (takes the snapshot) and drift_b.py (the last part, which reads the baseline file and calls compare). The compare function goes between them, and you pick it in the next blocks. Paste all the lines at once into the lab shell.',
                    "expect": 'Example only. Saving the files prints nothing.',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder.", "The files are made in the folder you stand in."),
                        ("cat > drift_a.py <<'EOF' ... EOF", "Saves the first part as drift_a.py.", "No editor is needed; the paste is the whole file."),
                        ("MODE, NAMESPACE", "snapshot or compare, and the namespace to look at.", "One script serves both jobs, taking the baseline and comparing with it, so the two always look at the same things."),
                        ("listing(kind)", "Runs oc for one kind of object and returns the list.", "The snapshot reads three kinds of object, and this helper keeps that repeated work in one place."),
                        ("snapshot()", "Builds one dictionary of the state worth watching: deployment images and security context, role binding role and subjects, and network policy specs. Each key is an object name such as rolebinding/extra-admin.", "What goes into the snapshot decides what drift can be seen, so this is the function to review. You will compare two of these dictionaries."),
                        ("sorted(...)", "Sorts lists so the same state always produces the same text.", "Two snapshots of the same state must give the same text, or every comparison would report a false change."),
                        ("cat > drift_b.py <<'EOF' ... EOF", "Saves the last part as drift_b.py. It prints a snapshot, or reads the baseline file and prints what compare returns.", "The baseline is made by the same code that is later compared with it, so the two always match in shape."),
                        ("except OSError", "If the baseline file is missing, the answer is null with a reason. Unknown is never reported as no drift.", "A monitor that cannot compare must not say that all is well."),
                    ],
                },
                {
                    "code": (
                        "cat > /workspace/grc-5/intent.txt <<'EOF'\n"
                        "<type your request here>\n"
                        "EOF\n"
                        "test -s /workspace/grc-5/intent.txt && ! grep -q '<type' /workspace/grc-5/intent.txt && echo ok || echo NOT-YET"
                    ),
                    "label": 'Your turn: say what counts as drift',
                    "intro": 'You will now write the request you would give an AI, the one part of this step you write. Replace the line <type your request here> with one to three plain sentences. Name three things: the two states the function compares, what it must report, and what counts as drift. Type the sentences into the lab shell yourself. The block saves them in intent.txt and prints ok when you changed the placeholder. Everything after this block is checked against what you wrote.',
                    "expect": 'Example only. Your sentences will differ.\nok',
                    "lines": [
                        ("cat > /workspace/grc-5/intent.txt <<'EOF' ... EOF", "Saves the text up to the line EOF in the file intent.txt, outside the monitor-work folder.", "Your request is the standard every later check measures against, so you keep it in a file."),
                        ("<type your request here>", "The placeholder line you replace with your own sentences.", "A request that names the two states, the report and the test for drift is the one an AI cannot quietly narrow."),
                        ("test -s ... && ! grep -q '<type' ... && echo ok", "Prints ok when the file has content and the placeholder is gone, and NOT-YET otherwise.", "It stops you from moving on with an empty request."),
                    ],
                },
                {
                    "code": (
                        "cat /workspace/grc-5/ai-versions/version-a.py\n"
                        "echo \"----------\"\n"
                        "cat /workspace/grc-5/ai-versions/version-b.py"
                    ),
                    "label": 'Read the two versions the AI wrote',
                    "intro": 'You will now read two versions of the compare function that an AI wrote from a request like yours. compare(base, now) gets two snapshots, each a dictionary of object name to settings: base is the approved one and now is the live one. It returns four fields in this order: drift, added, removed and changed. Compare each version with your request, line by line. Look for these as you read: how each of the three lists is built, and which of them can make drift true. Only one version does exactly what your request says.',
                    "expect": 'Example only. Two short functions print, one after the other, with a line of dashes between them.',
                    "lines": [
                        ("added = sorted(now.keys() - base.keys())", "The names in now that are not in base, sorted.", "A new object that the baseline never approved is the clearest kind of drift."),
                        ("removed = sorted(base.keys() - now.keys())", "The names in base that are not in now, sorted.", "An approved object that has gone is also a difference."),
                        ("changed = sorted(k for k in base.keys() & now.keys() if base[k] != now[k])", "The names in both whose settings differ, sorted.", "The object is still there but is no longer as approved."),
                        ("`drift = bool(...)`", "True when the test inside it finds anything. The test is the line that differs between the two versions.", "This single answer is the one the schedule and the team lead read first."),
                        ("return {...}", "The four fields in a fixed order.", "Other scripts read these field names, so they must not change."),
                        ("cat .../version-b.py", "Prints the second version.", "Both versions are valid Python and both give the right answer when something is added or changed. The difference shows only in one kind of change, so a code editor will not flag it."),
                    ],
                },
                {
                    "code": (
                        WORK +
                        "VERSION=a\n"
                        "cp /workspace/grc-5/ai-versions/version-$VERSION.py compare.py\n"
                        "cat compare.py"
                    ),
                    "label": 'Pick the version that matches your request',
                    "intro": 'You will now copy the version you picked to compare.py. Do not run this block as it stands: set VERSION to the letter of the version you chose, a or b. The command copies that version and prints it. If you want to change your pick, run this block again with the other letter: it replaces compare.py.',
                    "expect": 'Example only. The picked function prints.\ndef compare(base, now):\n    added = sorted(now.keys() - base.keys())\n    ...',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder.", "compare.py is made in the folder you stand in, beside drift_a.py and drift_b.py."),
                        ("VERSION=a", "Sets which version to take. You change the letter.", "Choosing is the step: the check that follows tells you whether your choice matched your request."),
                        ("cp .../version-$VERSION.py compare.py", "Copies the chosen version to compare.py. A second copy replaces the first.", "The block that joins the parts reads compare.py."),
                        ("cat compare.py", "Prints the file.", "You read back what you chose."),
                    ],
                },
                {
                    "code": WORK + "python3 /workspace/grc-5/ai-versions/check_compare.py compare.py",
                    "label": 'Check your pick against your request',
                    "intro": 'You will now run your pick on three pairs of small snapshots where you know the answer, with no cluster. In the first, one object changed, one was added and one was removed. In the second, the same snapshot is compared with itself. In the third, one object was removed and nothing else changed. The last line prints true when all three answers are exactly right and false otherwise. The narrower version passes the first two pairs and every later check in this step, including the compare against the live cluster, because nothing has been removed there: only your request tells you it is narrower than asked. If it prints false, you took the narrower version: run the pick block again with the other letter, then run this block again.',
                    "expect": 'Example only.\ntrue',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder.", "compare.py is read from here."),
                        ("python3 .../check_compare.py compare.py", "Runs your pick on the three pairs and compares each answer with the known one.", "A known answer lets you test your function without a cluster."),
                        ("pair 1: base and now", "deployment/a changes its image, rolebinding/b is gone, rolebinding/d is new, networkpolicy/c is the same. The answer must list one name in each of added, removed and changed, with drift true.", "Each of the four fields is exercised once, so a mistake in any one shows."),
                        ("pair 2: base and base", "The same snapshot twice. The answer must be drift false with three empty lists.", "It proves that no change is not reported as drift."),
                        ("pair 3: only a removal", "rolebinding/b is gone and nothing else differs. The answer must be drift true and removed lists rolebinding/b.", "A monitor that does not call a removal drift would stay quiet while an approved control disappears."),
                        ("false", "At least one of the three answers was wrong.", "It means the version you took reports less than you asked: pick the other one."),
                    ],
                },
                {
                    "code": (
                        WORK +
                        "cat drift_a.py compare.py drift_b.py > drift.py\n"
                        "python3 -m py_compile drift.py\n"
                        "python3 drift.py snapshot demo > baseline.json\n"
                        "oc create configmap monitor-baseline -n build --from-file=baseline.json --dry-run=client -o yaml | oc apply -f -\n"
                        "python3 drift.py compare demo baseline.json"
                    ),
                    "label": 'Join the parts, take the baseline and compare with it',
                    "intro": 'You will now join drift_a.py, the compare.py you picked and drift_b.py into drift.py, check it, save a snapshot as the approved baseline, store it as a config map, and compare. Running this block again replaces the baseline. An error right after the join usually means compare.py is missing: run the pick block again.',
                    "expect": 'Example only. (py_compile prints nothing)\nconfigmap/monitor-baseline created (or configured when you repeat the step)\n{"drift": false, "added": [], "removed": [], "changed": []}',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder.", "The parts are found from here."),
                        ("cat drift_a.py compare.py drift_b.py > drift.py", "Joins the three parts, in that order. It replaces drift.py each time, so repeating the step never doubles the code.", "The compare function must come before the part that calls it. The drift check is one complete script."),
                        ("drift.py snapshot demo > baseline.json", "Saves the current state as the approved baseline.", "This is the state you are treating as approved, and everything later is compared with it."),
                        ("oc create configmap monitor-baseline ... | oc apply -f -", "Stores the baseline in the cluster so the scheduled job can read it. Going through apply means a repeat run replaces the baseline instead of failing.", "The scheduled job runs inside the cluster and cannot see files in your lab shell, so the baseline is stored as a config map."),
                        ("drift.py compare demo baseline.json", "Compares live state with the baseline you just took, using the function you picked.", "Nothing has changed yet, so a false answer here shows the comparison works before you test it with a change."),
                    ],
                },
            ],
            "action": "Paste the first block. Then write your request, read the two versions of compare.py, pick one and run the check until it prints true. Then run the last block.",
            "checkpoint": "The pick check prints true. The compare against the live cluster then prints drift false with empty added, removed and changed lists.",
        },
        {
            "title": "Measure coverage and evidence age",
            "learn": "Running the measure script on the results file turns per-control findings into three numbers a team lead can track.",
            "takeaway": "Controls with no evidence stay in the denominator so the gap shows in the numbers.",
            "controls": [
                {"id": 'CA-7 Continuous Monitoring', "how": 'The script prints three numbers and the names behind them. Controls with no evidence stay in the count.'},
            ],
            "why": "Findings are per control; a team lead needs totals. The script reads the converter output and the scope, so its denominator is always the scope. The script reports three numbers and the names behind each.",
            "blocks": [
                {
                    "code": (
                        WORK +
                        "oc extract configmap/monitor-kit -n build --keys=measure.py --to=. --confirm\n"
                        "python3 -m py_compile measure.py\n"
                        "python3 measure.py results.json scope.json | jq ."
                    ),
                    "label": 'Fetch the supplied measure script and run it',
                    "intro": 'You will now write the supplied script measure.py into your folder, check it, and run it on the results from Step 2. You picked the compare function. measure.py is supplied, so you fetch it and run it. Running this block again is safe.',
                    "expect": 'Example only. Your time and ages will differ.\n(a line for the file written)\n{\n  "as_of": "<time>",\n  "controls_in_scope": 5,\n  "automated_percent": 60,\n  "fresh_percent": 60,\n  "oldest_age_minutes": <n>,\n  "no_evidence": ["SI-7", "SA-11"],\n  "stale": [],\n  "not_satisfied": ["CM-8"]\n}',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder, where results.json from Step 2 is.", "The script reads results.json and scope.json from here."),
                        ("oc extract configmap/monitor-kit ... --keys=measure.py", "Writes the supplied measure.py into the current folder.", "The script is supplied, so you fetch it instead of retyping it."),
                        ("run, scope, as_of (inside measure.py)", "Loads the results, the scope, and the time to measure against. A third argument overrides the time so you can test aging.", "Reading the scope as well as the results means the denominator is the scope and not whatever happened to produce evidence."),
                        ("age_minutes() and fresh (inside measure.py)", "Age is the minutes since the newest observation for a control. Fresh means that age is within the freshness limit.", "A control is fresh only when something recent supports it, and a control with no evidence still counts in the total, so the gap shows in the numbers."),
                        ("measure.py results.json scope.json | jq .", "Measures the run you saved in Step 2 against the scope and prints the numbers readably.", "You can check the numbers against your own scope file."),
                    ],
                },
            ],
            "action": "Run the block and read the numbers.",
            "checkpoint": "controls_in_scope is 5 and automated_percent is 60. no_evidence lists SI-7 and SA-11, and not_satisfied lists CM-8.",
        },
        {
            "title": "Run it on a schedule and make it reusable",
            "learn": "Applying the CronJob and running it once shows the monitor producing its three outputs on a schedule from approved scripts.",
            "takeaway": "A second team gets the same monitor by changing the scope file and the namespace name.",
            "controls": [
                {"id": 'CA-7 Continuous Monitoring', "how": 'The job runs the three scripts every 15 minutes as a read-only service account. Each run leaves its own result files.'},
            ],
            "why": "A monitor you run by hand is a report, so the cluster runs it on a timetable. The job file is supplied, so you do not read it line by line. The CronJob runs in a public Python image and first copies the oc program out of a public OpenShift CLI image. The CronJob mounts the config map monitor-scripts at /scripts. The config map monitor-scripts holds the scripts and the scope file. The lab start already created the service account monitor-reader, which can only read the team namespace, and the volume claim monitor-pvc. Each run writes its own files to the volume claim monitor-pvc at /out. The CronJob runs convert, then measure, then drift, in that order, because the measure script reads the file the converter wrote. The scripts and the baseline are mounted read-only, so the job cannot change them. A second team gets the same monitor by changing the scope file and the namespace name in the job file.",
            "blocks": [
                {
                    "code": (
                        WORK +
                        "oc extract configmap/monitor-kit -n build --keys=control-monitor.yaml --to=. --confirm\n"
                        "oc create configmap monitor-scripts -n build --from-file=convert.py --from-file=drift.py --from-file=measure.py --from-file=scope.json --dry-run=client -o yaml | oc apply -f -\n"
                        "oc get configmap monitor-scripts -n build -o jsonpath='{.data.drift\\.py}' | grep -c 'def compare'\n"
                        "oc apply -f control-monitor.yaml\n"
                        "oc delete job monitor-first -n build --ignore-not-found\n"
                        "oc create job monitor-first --from=cronjob/control-monitor -n build\n"
                        "oc wait --for=condition=complete job/monitor-first -n build --timeout=180s"
                    ),
                    "label": 'Store the scripts, apply the supplied job and run it once',
                    "intro": 'You will now write the supplied job file, control-monitor.yaml, into your folder, store your scripts and scope in a config map, apply the job, and start one run by hand. Step 5 needs the cluster to reach the internet: the first run pulls two public images, which can take a minute.',
                    "expect": 'Example only. Your names will differ.\n(a line naming control-monitor.yaml)\nconfigmap/monitor-scripts created\n1\ncronjob.batch/control-monitor created\njob.batch/monitor-first created\njob.batch/monitor-first condition met',
                    "lines": [
                        ("cd (the working folder)", "Moves into the working folder.", "The scripts and the job file are found from here."),
                        ("oc extract configmap/monitor-kit ... --keys=control-monitor.yaml", "Writes the supplied control-monitor.yaml into the current folder.", "The job file is supplied, so you fetch it instead of writing it."),
                        ("oc create configmap monitor-scripts ... | oc apply -f -", "Packs the scripts and the scope file into one object the job mounts at /scripts. Going through apply means a repeat run replaces it.", "The job needs the scripts inside the cluster, and one config map keeps them with the scope file, so a second team changes one place."),
                        ("oc get configmap monitor-scripts ... | grep -c 'def compare'", "Reads drift.py back out of the cluster and counts the lines that define compare. It prints 1.", "It shows the job will run the compare function you picked. 0 means the stored drift.py lacks it; redo Step 3."),
                        ("oc apply -f control-monitor.yaml", "Saves the CronJob.", "The job runs the three scripts from the config map on a schedule."),
                        ("control-monitor.yaml: schedule and concurrencyPolicy", "Runs every 15 minutes. Forbid stops a new run from starting while the last one is still running.", "A short gap shows several runs in one session, and two overlapping runs would write at the same time."),
                        ("control-monitor.yaml: serviceAccountName monitor-reader", "Runs the job as the read-only identity the lab made, which can read only the team namespace.", "A flaw in a script cannot change the cluster."),
                        ("control-monitor.yaml: initContainers get-oc", "Copies the oc program out of the public image quay.io/openshift/origin-cli:4.22.0 into the oc-bin scratch folder, then ends.", "The Python image has no oc and the scripts call it."),
                        ("control-monitor.yaml: the shell command", "Runs convert, then measure, then drift, in that order. Each writes a file with the run time in its name into /out, and the numbers are printed to the log.", "Measure reads the file convert wrote, so the order is fixed, and the time in the names keeps every run's files."),
                        ("control-monitor.yaml: volumes", "The scripts and the baseline are config maps mounted read-only. out is the volume claim monitor-pvc, and oc-bin is the scratch folder.", "The job can read its scripts and baseline but cannot change them, and only /out keeps files."),
                        ("oc delete job monitor-first ... --ignore-not-found", "Removes a manual job left from an earlier run, if there is one.", "Lets you run this block twice."),
                        ("oc create job monitor-first --from=cronjob/...", "Starts one run now without waiting for the schedule.", "You can read the numbers now instead of waiting up to 15 minutes."),
                        ("oc wait --for=condition=complete", "Waits up to three minutes for the run to finish. The first run is slower because the images are pulled.", "The log is complete only when the job has finished."),
                    ],
                },
            ],
            "action": "Run the commands. The job runs the three scripts from the config map and writes its results to the results volume.",
            "checkpoint": "The job completes. Its log, with the numbers, is read in the first Verify step.",
        },
    ],
    "verify": [
        {
            "kind": "positive",
            "title": "The monitor reports the numbers you expect",
            "controls": [
                {"id": 'CA-7 Continuous Monitoring', "how": 'The control asks for monitoring whose results can be read and reported. You read the log of the scheduled run and compare it with the numbers worked out above: 3 of 5 controls with automated evidence, all fresh, and the two without named.'},
            ],
            "why": "Read the log of the scheduled run and compare it with the numbers worked out here. Five controls are in scope and three have a policy that reports results, so the share with automated evidence is 3 of 5. The freshness limit is 120 minutes, so with recent reports every control that has evidence is fresh.",
            "code": "oc logs job/monitor-first -c monitor -n build | jq -c .",
            "expect": (
                "Example only. Ages and names will differ.\n"
                "{\"as_of\":\"2026-10-29T21:45:02Z\",\"controls_in_scope\":5,\"automated_percent\":60,\"fresh_percent\":60,\"oldest_age_minutes\":14,\"no_evidence\":[\"SI-7\",\"SA-11\"],\"stale\":[],\"not_satisfied\":[\"CM-8\"]}\n"
                "{\"drift\":false,\"added\":[],\"removed\":[],\"changed\":[]}"
            ),
            "lines": [
                ("oc logs job/monitor-first -c monitor -n build", "Prints what the scheduled run wrote (-c monitor picks the main container, so no Defaulted container line appears first): the measurement, then the drift result.", "You read the real output of the scheduled run, not a copy."),
                ("| jq -c .", "Prints each JSON line on one line.", "Easy to compare with the numbers worked out above."),
                ("automated_percent 60, fresh_percent 60", "Three of five controls have evidence and all three are fresh.", "A number you cannot explain means the monitor is not yet trustworthy."),
                ("no_evidence SI-7, SA-11 / not_satisfied CM-8", "The controls with no evidence are named, and CM-8 fails because the lab's demo-app deployment has no owner label.", "The gaps and the failures have names, so an owner can act."),
            ],
            "checkpoint": "The first line shows 60 and 60, SI-7 and SA-11 under no_evidence, and CM-8 under not_satisfied. The second line is the drift result and shows drift false.",
        },
        {
            "kind": "negative",
            "title": "An unapproved change is detected as drift",
            "controls": [
                {"id": 'CM-6 Configuration Settings', "how": 'The control asks that changes to settings be monitored. You add a role binding that is not in the baseline and the drift list must name it.'},
                {"id": 'CM-3 Configuration Change Control', "how": 'The control asks that only approved changes be implemented. The unapproved role binding is reported by name after the fact; reporting does not block it, so review stays a human step.'},
            ],
            "why": "Add a role binding the baseline does not know about, as someone might do by hand in a hurry. The next run uses the compare function you picked and must report the binding by name. Then remove the extra role binding so the lab returns to the approved state.",
            "code": (
                "oc create rolebinding extra-admin --clusterrole=admin --user=contractor -n demo --dry-run=client -o yaml | oc apply -f -\n"
                "oc delete job monitor-drift -n build --ignore-not-found\n"
                "oc create job monitor-drift --from=cronjob/control-monitor -n build\n"
                "oc wait --for=condition=complete job/monitor-drift -n build --timeout=120s\n"
                "oc logs job/monitor-drift -c monitor -n build | jq -c 'select(.drift != null)'\n"
                "oc delete rolebinding extra-admin -n demo"
            ),
            "expect": (
                "Example only. (oc also prints created, condition met and deleted lines around it.)\n"
                "{\"drift\":true,\"added\":[\"rolebinding/extra-admin\"],\"removed\":[],\"changed\":[]}"
            ),
            "lines": [
                ("oc create rolebinding extra-admin ...", "Adds a role binding the baseline does not know about. Going through apply keeps a repeat run safe.", "This is the unapproved change the monitor must find."),
                ("oc delete job monitor-drift ... ; oc create job ...", "Starts a fresh monitor run now.", "You do not wait for the schedule."),
                ("jq -c 'select(.drift != null)'", "Keeps only the drift line of the log.", "The measurement line has no drift field."),
                ("added: rolebinding/extra-admin", "The drift result names the new binding.", "A change is reported by name."),
                ("oc delete rolebinding extra-admin", "Removes the extra binding.", "Returns the namespace to the approved state."),
            ],
            "checkpoint": "drift is true and the added list names rolebinding/extra-admin. If drift is false, either the snapshot cannot see role bindings or the compare function you picked in Step 3 is the narrower version; run its check again.",
        },
        {
            "kind": "negative",
            "title": "Old evidence stops counting as current",
            "controls": [
                {"id": 'CA-7 Continuous Monitoring', "how": 'The control asks for monitoring that stays current. You measure the same results as if it were three hours later: every control with evidence goes stale while coverage stays the same.'},
            ],
            "why": "Evidence that is three hours old should not be reported as fresh just because it exists. Measure the same results as if it were three hours later and check that every control with evidence goes stale while coverage stays the same.",
            "code": (
                WORK +
                "LATER=$(date -u -d '+3 hours' +%Y-%m-%dT%H:%M:%SZ)\n"
                "python3 measure.py results.json scope.json \"$LATER\" | jq -c '{automated_percent, fresh_percent, stale}'"
            ),
            "expect": (
                "Example only.\n"
                "{\"automated_percent\":60,\"fresh_percent\":0,\"stale\":[\"CM-6\",\"CM-7\",\"CM-8\"]}"
            ),
            "lines": [
                ("cd (the working folder)", "Moves into the working folder, where results.json and scope.json are.", "measure.py reads them from here."),
                ("LATER=$(date -u -d '+3 hours' ...)", "Works out the time three hours from now.", "The test measures the same results as if it were later."),
                ("measure.py results.json scope.json \"$LATER\"", "Measures against that later time.", "The third argument overrides the time, so aging can be tested without waiting."),
                ("fresh_percent 0, stale CM-6 CM-7 CM-8", "Every control with evidence is now too old to count.", "Old evidence must stop counting as current, while coverage stays 60."),
            ],
            "checkpoint": "automated_percent stays 60 while fresh_percent falls to 0 and the three controls are listed as stale. If fresh_percent stays at 60, age is not being checked.",
        },
        {
            "kind": "negative",
            "title": "A missing baseline reports unknown, not no drift",
            "controls": [
                {"id": 'CM-6 Configuration Settings', "how": 'The control asks that changes to settings be monitored. You point the drift check at a missing baseline file and the answer must be null with a reason, never false.'},
            ],
            "why": "If the baseline is deleted or the mount fails, the monitor must say it cannot tell. Point the drift check at a file that does not exist.",
            "code": WORK + "python3 drift.py compare demo /nonexistent/baseline.json",
            "expect": "Example only.\n{\"drift\": null, \"reason\": \"no baseline\"}",
            "lines": [
                ("cd (the working folder)", "Moves into the working folder, where drift.py is.", "The script is found from here."),
                ("drift.py compare demo /nonexistent/baseline.json", "Compares live state with a baseline file that does not exist.", "The fault is a missing baseline."),
                ("\"drift\": null, \"reason\": \"no baseline\"", "The answer is unknown, with a reason.", "A monitor that cannot compare must say so and must never say false."),
            ],
            "checkpoint": "drift is null with the reason no baseline. It must never print false here: a monitor that reports no drift when it has nothing to compare would hide the worst case.",
        },
    ],
    "glossary": [
        ("OSCAL", "A set of standard data formats for security controls and their assessment, defined by NIST."),
        ("Assessment-results style JSON", "JSON shaped like the OSCAL assessment-results model, as used in this module. It is not checked against the full standard."),
        ("CronJob", "A Kubernetes object that starts a job on a schedule."),
        ("Config map", "A cluster object that holds small files or settings."),
        ("Kyverno", "A policy engine that checks cluster objects against rules."),
        ("jq", "A command-line tool for reading and reshaping JSON."),
        ("Role binding", "An object that gives a user or service account a role in one namespace."),
        ("Network policy", "A rule that limits which pods may talk to which."),
    ],
    "design": [
        {
            "decision": "A scope file whose entries stay in the denominator",
            "how": "A scope file lists each control and the policies that count as its evidence, and every percentage is computed over that list. A control with an empty policy list stays in scope and appears under no evidence.",
            "why": "A second team adopts the monitor by editing one file, and the gap stays visible instead of vanishing from the numbers.",
            "alternatives": "Advantage of counting only controls that already have evidence: the coverage number looks better and needs no scope file. Drawback: it hides exactly the gaps the measure exists to expose, and the number rises whenever a control is dropped.",
        },
        {
            "decision": "Drift against a reviewed baseline, with unknown kept separate",
            "how": "The drift script snapshots deployments, role bindings and network policies and compares them with a baseline stored as a config map. When the baseline is missing it prints null with a reason, never false.",
            "why": "Unknown must not read as no drift, and a config map makes the approved state a visible object that a reviewer can approve.",
            "alternatives": "Advantage of a GitOps tool that reconciles live state against a repository: drift is shown and can be corrected automatically. Drawback: it adds a controller and a repository process to learn and run, and automatic correction can erase the evidence of the change.",
        },
        {
            "decision": "Evidence age comes from the recorded result time",
            "how": "The converter takes each observation time from the timestamp Kyverno records on each result, not from the moment the script ran. The output follows the main shape of an assessment-results model.",
            "why": "Age then reflects how old the evidence really is, which is what the freshness limit needs to judge.",
            "alternatives": "Advantage of stamping observations with the script's own run time: it is simple and every observation looks fresh. Drawback: that makes stale evidence look current and defeats the freshness measure.",
        },
    ],
    "next": "This is the last module in the GRC engineering dimension. Next module: VM-5 Risk-Based Gate in Delivery: start the vulnerability management dimension at its top level by building a gate in delivery that decides by risk.",
}

MODULE["portability"] = {
    "bullets": [
        "Works on any Kubernetes cluster with Kyverno that produces PolicyReports (API group wgpolicyk8s.io).",
        "Change these lab values first: the demo namespace, the build namespace, the schedule (*/15 * * * * is a lab value), the freshness limit in scope.json, and the monitor-scripts config map.",
        "The drift check reads deployments, role bindings and network policies. Add or remove kinds by editing the snapshot function in drift.py.",
        "On GitOps clusters the drift check is redundant; use the GitOps tool's own drift view and keep only the coverage and age measurement.",
    ],
    "headers": ["Check/part", "In this lab (OpenShift + Kyverno)", "On other Kubernetes", "What you change"],
    "rows": [
        ("Policy reports", "Kyverno PolicyReports in API group wgpolicyk8s.io", "Any tool that writes PolicyReports", "Nothing if the report format matches; otherwise rewrite the observations() function."),
        ("Drift check", "oc get deployments/rolebindings/networkpolicies in the team namespace", "kubectl get with the same resource kinds", "Replace oc with kubectl."),
        ("Baseline", "Config map monitor-baseline in the build namespace", "Git-managed file or any config store", "The load path and the oc apply command that stores it."),
        ("Scheduled job", "Kubernetes CronJob in the build namespace", "Any scheduler that can mount a config map and a volume", "The job spec and namespace names."),
        ("Measure script", "Python script reading assessment-results style JSON", "Any language; the JSON shape is documented in the script", "Nothing if Python 3 is available."),
    ],
}
