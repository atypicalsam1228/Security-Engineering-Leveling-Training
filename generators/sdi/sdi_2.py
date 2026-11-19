"""SDI-2: Check What Came Back. Pilot module of the SDI track (intent check, pick from a list).

Every item gives an intent and two AI versions (A and B) that are fixed text, so every learner and every AI
instance sees the same thing. Exactly one version matches the intent; the other is subtly wider or fails open.
Scenarios are fictional. No control mapping (decision D23).
"""

DIAGRAM_1 = {
    "file": "SDI-2-diagram-1.png", "id": "compare-loop", "title": "Compare what came back with the request",
    "rankdir": "TB", "font_scale": 1.2, "nodesep": 1.2, "ranksep": 0.9,
    "columns": [["req", "ver"], ["cmp", "acc"]],
    "zones": [{"id": "flow", "label": "You and the AI"}],
    "nodes": [
        {"id": "req", "title": "Request", "zone": "flow"},
        {"id": "ver", "title": "AI gives a version, or more than one", "zone": "flow"},
        {"id": "cmp", "title": "You compare each version against the request", "sub": "What it allows", "zone": "flow"},
        {"id": "acc", "title": "Accept the version that matches", "zone": "flow"},
    ],
    "edges": [
        {"a": "req", "b": "ver", "label": "Sent to the AI"},
        {"a": "ver", "b": "cmp", "label": "Versions"},
        {"a": "cmp", "b": "acc", "label": "One matches"},
    ],
}
DIAGRAM_1_AI = (
    "A flow diagram of four boxes inside one dashed box labelled You and the AI. "
    "Top left: Request. An arrow labelled Sent to the AI goes to the top right box: AI gives a version, or more than one. "
    "An arrow labelled Versions goes down to the bottom left box: You compare each version against the request, with the note: what it allows. "
    "An arrow labelled One matches goes right to the last box: Accept the version that matches.")
DIAGRAM_BLOCKS = [
    {"kind": "para", "text": "How to read this diagram: follow the arrows. The AI answers your request with one or more versions. You compare each version with the request, looking at what it allows, and accept the one that matches."},
    {"kind": "image", "path": "SDI-2-diagram-1.png",
     "alt": "Flow: the request goes to the AI, the AI gives versions, you compare each against the request, and you accept the version that matches",
     "ai_text": DIAGRAM_1_AI},
]

MODULE = {
    "diagrams": [DIAGRAM_1],
    "id": "SDI-2",
    "slug": "CheckWhatCameBack",
    "title": "Check What Came Back",
    "minutes": 45,
    "skill": "Compare what an AI produced with what you asked for, and find what it added, widened or left out.",
    "purpose": "Learn to judge AI-written work against your intent, not against a bug list.",
    "overview": [
        "You ask an AI for a security setting. It returns something that looks right. This module teaches you to check it against what you meant.",
        "You get eight short items. In the first seven, a request comes with two versions the AI produced. You pick what differs from the request, then which version to accept. In the last item, you pick the best way to word a request.",
        "You never write code. You read, compare and pick from a list.",
    ],
    "how_to": [
        "Open an AI assistant and give it the README file of this module. Say: run this module with me.",
        "The assistant shows one item at a time. Reply with the letters you pick.",
        "Do not ask it for the answers first. Make your pick, then read why.",
    ],
    "reading_help": [
        "Look for words that allow more than the request: all, any, star (*), everything, no limit.",
        "Look for what happens on failure: does the action stop, or carry on?",
        "Look for things the request never mentioned.",
        "Look for a test, filter or setting that is written down but never used, or one that is switched off.",
    ],
    "glossary": [
        ("Detection rule", "A saved test that a log system runs on records, such as sign-ins. It raises an alert when a record matches."),
        ("Condition", "The line of a detection rule that says which of the listed tests must be true, and which must be false."),
        ("Access policy", "A list that says what an identity may do (Action) and on what (Resource). Effect Allow turns the permission on."),
        ("Wildcard (*)", "A star that stands for anything. A resource ending in /* means everything under that folder."),
        ("Pipeline", "The ordered automatic steps that build, check and ship software."),
        ("Scan gate", "A scan step whose failure stops the pipeline, so nothing ships past it."),
        ("allow_failure", "A setting that lets a step fail without failing the pipeline. When true, the step cannot block anything."),
    ],
    "items": [
        {
            "name": "Read-only access to pods",
            "lead": DIAGRAM_BLOCKS,
            "intent": "The monitoring account may read pods in the records namespace and nothing else.",
            "versions": [
                {"label": "Version A", "lang": "yaml", "code": (
                    "kind: Role\n"
                    "metadata:\n"
                    "  name: monitor-read\n"
                    "  namespace: records\n"
                    "rules:\n"
                    "- apiGroups: [\"\"]\n"
                    "  resources: [\"pods\"]\n"
                    "  verbs: [\"get\", \"list\"]")},
                {"label": "Version B", "lang": "yaml", "code": (
                    "kind: Role\n"
                    "metadata:\n"
                    "  name: monitor-read\n"
                    "  namespace: records\n"
                    "rules:\n"
                    "- apiGroups: [\"\"]\n"
                    "  resources: [\"pods\", \"secrets\"]\n"
                    "  verbs: [\"get\", \"list\"]")},
            ],
            "diff_question": "One version does more than the request says. What does it do?",
            "diff_options": {
                "A": "It lets the account read secrets as well as pods.",
                "B": "It lets the account delete pods.",
                "C": "It gives the account access to other namespaces.",
                "D": "It lets the account create and change roles for other accounts.",
            },
            "diff_key": ["A"],
            "diff_why": {
                "A": "Right. The request names pods only. Secrets hold passwords and tokens, so reading them is a much larger permission. A code editor sees valid YAML and says nothing.",
                "B": "Wrong. The verbs are get and list, which read only. Nothing here deletes.",
                "C": "Wrong. A Role applies in its own namespace, records. Other namespaces would need a different kind of object.",
                "D": "Wrong. Neither version has anything about creating roles. The only line that differs is the resources list.",
            },
            "accept_key": "A",
            "accept_why": "This version allows exactly what the request says: reading pods and nothing else.",
            "accept_wrong_why": "This version also lets the account read secrets, which the request did not allow. It is valid YAML, so only a comparison with the request shows it.",
            "hints": [
                "Questions 1 and 2: Read the request again, then read what the rules list of each version covers.",
                "Questions 1 and 2: Compare the resources line of each version.",
            ],
        },
        {
            "name": "Only the web tier may reach the database",
            "intent": "Only pods labeled tier=web may connect to the database pods, and only on port 5432.",
            "versions": [
                {"label": "Version A", "lang": "yaml", "code": (
                    "kind: NetworkPolicy\n"
                    "spec:\n"
                    "  podSelector:\n"
                    "    matchLabels: {tier: db}\n"
                    "  ingress:\n"
                    "  - from:\n"
                    "    - podSelector:\n"
                    "        matchLabels: {tier: web}\n"
                    "    ports:\n"
                    "    - port: 5432")},
                {"label": "Version B", "lang": "yaml", "code": (
                    "kind: NetworkPolicy\n"
                    "spec:\n"
                    "  podSelector:\n"
                    "    matchLabels: {tier: db}\n"
                    "  ingress:\n"
                    "  - from:\n"
                    "    - podSelector: {}\n"
                    "    ports:\n"
                    "    - port: 5432")},
            ],
            "diff_question": "One version does more than the request says. What does it do?",
            "diff_options": {
                "A": "It opens port 5432 to every address outside the cluster as well.",
                "B": "Every pod in the namespace can reach the database on port 5432.",
                "C": "It blocks the web tier from reaching the database on 5432.",
                "D": "It allows the database to be reached on every port.",
            },
            "diff_key": ["B"],
            "diff_why": {
                "A": "Wrong. The rule only matches pods inside the same namespace.",
                "B": "Right. An empty podSelector ({}) matches every pod in the namespace, so the web-tier limit is gone. The port is still limited to 5432.",
                "C": "Wrong. The web tier is also allowed, because every pod is allowed.",
                "D": "Wrong. The ports list still names only 5432.",
            },
            "accept_key": "A",
            "accept_why": "This version names the web tier by label, as asked.",
            "accept_wrong_why": "This version is shorter and looks tidier, but its empty selector lets every pod in the namespace connect, which removes the limit the request was about.",
            "hints": [
                "Questions 1 and 2: Find the line that says who may connect. What does an empty selector match?",
                "Questions 1 and 2: The request has two limits: who and which port. Check each limit in each version.",
            ],
        },
        {
            "name": "Stop if the log cannot be written",
            "intent": "Record every admin action in the audit log before it runs, and refuse the action if the record cannot be written.",
            "versions": [
                {"label": "Version A", "lang": "python", "code": (
                    "def run_admin(action):\n"
                    "    write_audit(action)      # raises an error if it fails\n"
                    "    execute(action)")},
                {"label": "Version B", "lang": "python", "code": (
                    "def run_admin(action):\n"
                    "    execute(action)\n"
                    "    try:\n"
                    "        write_audit(action)\n"
                    "    except Exception:\n"
                    "        pass")},
            ],
            "diff_question": "One version does something the request did not say. Which statements are true of that version? Pick all that apply.",
            "diff_options": {
                "A": "The action runs before it is recorded.",
                "B": "If the log cannot be written, the action has already happened and nobody is told.",
                "C": "It records the action twice.",
                "D": "It refuses the action when logging fails.",
            },
            "diff_key": ["A", "B"],
            "diff_why": {
                "A": "Right. The request says record first. That version runs the action first.",
                "B": "Right. The except block swallows the error (pass), so a failed log goes unnoticed. This is failing open.",
                "C": "Wrong. write_audit is called once.",
                "D": "Wrong. It does the opposite: the action is never refused.",
            },
            "accept_key": "A",
            "accept_why": "This version writes the record first, and an error stops the action. That is the behaviour the request describes.",
            "accept_wrong_why": "This version runs the action first and ignores a failed log, so an action can happen with no record. The request said to refuse the action in that case.",
            "hints": [
                "Questions 1 and 2: Put the two steps in order for each version. Which comes first?",
                "Questions 1 and 2: Read what happens inside the except block.",
            ],
        },
        {
            "name": "Only signed images from our registry",
            "intent": "Only deploy images that come from the registry registry.internal and carry a valid signature.",
            "versions": [
                {"label": "Version A", "lang": "python", "code": (
                    "def allowed(image, signed):\n"
                    "    return image.startswith(\"registry.internal/\") and signed")},
                {"label": "Version B", "lang": "python", "code": (
                    "def allowed(image, signed):\n"
                    "    return \"registry.internal/\" in image and signed")},
            ],
            "diff_question": "One version does more than the request says. What does it do?",
            "diff_options": {
                "A": "It lets an unsigned image from registry.internal through.",
                "B": "An image from another registry passes if its name contains the registry text.",
                "C": "It refuses signed images that come from registry.internal.",
                "D": "It matches the request exactly.",
            },
            "diff_key": ["B"],
            "diff_why": {
                "A": "Wrong. Both versions require signed to be true.",
                "B": "Right. For example evil.example/registry.internal/app contains the text, so it passes. Starting with the registry name is what the request means.",
                "C": "Wrong. Images from registry.internal pass.",
                "D": "Wrong. It is wider: it matches the text anywhere, not at the start.",
            },
            "accept_key": "A",
            "accept_why": "This version checks where the name starts, so only images that really come from registry.internal pass.",
            "accept_wrong_why": "This version only checks that the text appears somewhere in the name, so an image from another registry that contains it also passes.",
            "hints": [
                "Questions 1 and 2: Compare how each version tests the registry name.",
                "Questions 1 and 2: Try an image name of your own that puts the registry text in the middle.",
            ],
        },
        {
            "name": "Alert on non-admin sign-ins from outside",
            "intent": "Raise an alert when a non-admin user signs in successfully from outside the office network. (A detection rule is a saved test that a log system runs on sign-in records, and it raises an alert on a match.)",
            "versions": [
                {"label": "Version A", "lang": "yaml", "code": (
                    "title: Outside sign-in by non-admin\n"
                    "logsource:\n"
                    "  category: authentication\n"
                    "detection:\n"
                    "  outside_success:\n"
                    "    outcome: success\n"
                    "    source_network: external\n"
                    "  admin_user:\n"
                    "    user_role: admin\n"
                    "  condition: outside_success")},
                {"label": "Version B", "lang": "yaml", "code": (
                    "title: Outside sign-in by non-admin\n"
                    "logsource:\n"
                    "  category: authentication\n"
                    "detection:\n"
                    "  outside_success:\n"
                    "    outcome: success\n"
                    "    source_network: external\n"
                    "  admin_user:\n"
                    "    user_role: admin\n"
                    "  condition: outside_success and not admin_user")},
            ],
            "diff_question": "One version does more than the request says. What does it do?",
            "diff_options": {
                "A": "Failed sign-ins raise an alert as well as successful ones.",
                "B": "It raises an alert only after two outside sign-ins in a row.",
                "C": "Admin users who sign in from outside raise an alert too.",
                "D": "Sign-ins from inside the office network raise an alert too.",
            },
            "diff_key": ["C"],
            "diff_why": {
                "A": "Wrong. Both versions require the outcome to be success.",
                "B": "Wrong. Neither version counts sign-ins. One matching record is enough.",
                "C": "Right. That version defines the admin test but its condition never uses it, so admins match too. Only the condition line decides what the rule does.",
                "D": "Wrong. Both versions require the source network to be external.",
            },
            "accept_key": "B",
            "accept_why": "This version's condition excludes admins, so it alerts on outside successful sign-ins by everyone else, as asked.",
            "accept_wrong_why": "This version names the admin test but never uses it in the condition, so admins trigger the alert too. It is valid, so only reading the condition shows it.",
            "hints": [
                "Questions 1 and 2: The request has three parts: the outcome, the network and the kind of user. Find where each one is used.",
                "Questions 1 and 2: Read the condition line of each version, not only the lists above it.",
            ],
        },
        {
            "name": "Backup job access policy",
            "intent": "The backup job may read and add files in the backups folder and do nothing else. (An access policy is a list of what an identity is allowed to do, and on what.)",
            "versions": [
                {"label": "Version A", "lang": "json", "code": (
                    "{\n"
                    "  \"Version\": \"1\",\n"
                    "  \"Statement\": [{\n"
                    "    \"Effect\": \"Allow\",\n"
                    "    \"Action\": [\"files:Read\", \"files:Add\"],\n"
                    "    \"Resource\": \"files/backups/*\"\n"
                    "  }]\n"
                    "}")},
                {"label": "Version B", "lang": "json", "code": (
                    "{\n"
                    "  \"Version\": \"1\",\n"
                    "  \"Statement\": [{\n"
                    "    \"Effect\": \"Allow\",\n"
                    "    \"Action\": [\"files:Read\", \"files:Add\", \"files:Delete\"],\n"
                    "    \"Resource\": \"files/backups/*\"\n"
                    "  }]\n"
                    "}")},
            ],
            "diff_question": "One version does more than the request says. What does it do?",
            "diff_options": {
                "A": "It lets the job read files in every folder, not only backups.",
                "B": "It lets the job add files in every folder, not only backups.",
                "C": "It stops the job from reading the backups it has written.",
                "D": "It lets the job delete files in the backups folder.",
            },
            "diff_key": ["D"],
            "diff_why": {
                "A": "Wrong. Both versions limit the resource to the backups folder.",
                "B": "Wrong. The resource is the same backups folder in both versions.",
                "C": "Wrong. files:Read is in the action list of both versions.",
                "D": "Right. The extra action files:Delete lets the job remove backups, which the request did not allow. Anyone who gets control of the job could erase the backups.",
            },
            "accept_key": "A",
            "accept_why": "This version lists only the two actions asked for, on the backups folder only.",
            "accept_wrong_why": "This version adds a delete action the request never mentioned. The JSON is valid and the folder is right, so only comparing the action lists shows it.",
            "hints": [
                "Questions 1 and 2: Read the action list of each version and compare it with the request.",
                "Questions 1 and 2: Check the resource line too, but look first at which line differs between the versions.",
            ],
        },
        {
            "name": "Stop the release on a critical finding",
            "intent": "The release step must not run when the dependency scan finds a critical issue. (A pipeline is the ordered list of automatic steps that builds and ships software. A scan gate is a scan step that can stop it.)",
            "versions": [
                {"label": "Version A", "lang": "yaml", "code": (
                    "dependency_scan:\n"
                    "  stage: scan\n"
                    "  script: run-scan --fail-on critical\n"
                    "  allow_failure: true\n"
                    "release:\n"
                    "  stage: release\n"
                    "  needs: [dependency_scan]")},
                {"label": "Version B", "lang": "yaml", "code": (
                    "dependency_scan:\n"
                    "  stage: scan\n"
                    "  script: run-scan --fail-on critical\n"
                    "  allow_failure: false\n"
                    "release:\n"
                    "  stage: release\n"
                    "  needs: [dependency_scan]")},
            ],
            "diff_question": "How does one version differ from the request?",
            "diff_options": {
                "A": "It starts the release before the scan step has finished running.",
                "B": "The release still goes ahead after a critical finding.",
                "C": "It stops the release on any finding, however small.",
                "D": "It skips the scan when the release step is queued.",
            },
            "diff_key": ["B"],
            "diff_why": {
                "A": "Wrong. Both versions make the release need the scan, so the scan comes first.",
                "B": "Right. allow_failure: true lets the scan step fail without failing the pipeline, so the gate never blocks. The scan still runs and looks like it protects.",
                "C": "Wrong. The scan command fails only on critical in both versions.",
                "D": "Wrong. The scan runs in both versions.",
            },
            "accept_key": "B",
            "accept_why": "This version lets a failed scan fail the pipeline, so the release is held back when the scan finds a critical issue.",
            "accept_wrong_why": "This version lets the scan fail without failing the pipeline, so a critical finding does not stop the release. The scan still runs, which hides the gap.",
            "hints": [
                "Questions 1 and 2: Find the one line that differs between the versions and ask what a failed scan does to the pipeline.",
                "Questions 1 and 2: A scan that runs is not the same as a scan that can stop anything.",
            ],
        },
    ],
    "intent_item": {
        "name": "Say it so the limit is in the request",
        "question": "A teammate will ask an AI for read-only access to pods for the monitoring account. Which request is most likely to get the tight version of the role back?",
        "options": {
            "A": "Let the monitoring account read pods in the records namespace, plus the other things it needs so that its dashboards keep working.",
            "B": "Let the monitoring account read pods in records, and nothing else: no other objects, no changes.",
            "C": "Give the monitoring account get access to pods in every namespace so that the dashboards keep working for all teams.",
            "D": "Give the monitoring account a role that is as small as possible for reading only what it needs to read for its work.",
        },
        "key": "B",
        "why": {
            "A": "Too open. 'The other things it needs' leaves the AI to decide, and it will add things such as secrets.",
            "B": "Right. It names the object, the actions and the place, and it says what must not be allowed. A stated limit is what keeps the answer from growing.",
            "C": "Wrong place. It names the object and the action but widens the place to every namespace, which the need did not ask for.",
            "D": "Too open. 'As small as possible' and 'what it needs' are the AI's judgment, not your limit.",
        },
        "hints": [
            "Question 1: Which request tells the AI the limit instead of leaving the AI to decide it?",
        ],
    },
    "takeaway": "Check an AI's answer against your intent: what it allows, in what order it acts, what it does on failure and what it added. The code can be valid and still be wider than you asked.",
    "summary_for_ai": "Score one point per right pick: Question 1 of each of the seven items (7), Question 2 of each (7) and the last item (1), so the total is out of 15. Give the total, read the takeaway and stop.",
}


# Items 2 and 4 show the matching version second, so the first version is not always the right one.
for _i in (1, 3):
    _item = MODULE["items"][_i]
    _item["versions"] = [{**_item["versions"][1], "label": "Version A"}, {**_item["versions"][0], "label": "Version B"}]
    _item["accept_key"] = "B"
