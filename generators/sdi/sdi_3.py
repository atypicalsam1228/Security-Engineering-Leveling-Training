"""SDI-3: Review a Change. Guided change review (general item form, pick from a list).

Every item gives a change request, a proposed change (read only), what the change touches and a gate result.
The learner marks each touched item (asked for / not asked for / cannot tell), then decides merge, reject or ask.
Scenarios are fictional. No control mapping (decision D23).
"""

TOUCH = {"A": "Asked for", "B": "Not asked for", "C": "Cannot tell from what is shown"}

GATE_NOTE = (
    "The gate is the set of automatic checks that run on a change before it can be merged. "
    "Its result is a second opinion. It is not the answer."
)

COMPARE = "You will now compare each touched item with the request."


def touch_q(name: str, key: str, why: dict, order: str = "ABC") -> dict:
    """order gives the original letters in their new positions, e.g. 'CAB' shows option C first."""
    new = "ABC"
    options = {new[i]: TOUCH[o] for i, o in enumerate(order)}
    return {"q": f"Touched item: {name}. Is this asked for in the change request?",
            "options": options, "key": [new[order.index(key)]],
            "why": {new[i]: why[o] for i, o in enumerate(order)}}


def compare_para() -> dict:
    return {"kind": "para", "text": COMPARE}


DIAGRAM_1 = {
    "file": "SDI-3-diagram-1.png", "id": "review-steps", "title": "Review a change: mark each touched item, then decide",
    "rankdir": "TB", "font_scale": 1.2, "nodesep": 0.5, "ranksep": 0.8,
    "columns": [["req", "chg"], ["cmp"], ["m1", "m2", "m3"], ["d1", "d2", "d3"]],
    "zones": [{"id": "inputs", "label": "What you have"}, {"id": "mark", "label": "Mark each touched item"}, {"id": "decide", "label": "Decide"}],
    "nodes": [
        {"id": "req", "title": "The request", "zone": "inputs"},
        {"id": "chg", "title": "The change that came back", "zone": "inputs"},
        {"id": "cmp", "title": "Compare each touched item with the request", "zone": "mark"},
        {"id": "m1", "title": "Asked for", "zone": "mark"},
        {"id": "m2", "title": "Not asked for", "zone": "mark"},
        {"id": "m3", "title": "Cannot tell", "zone": "mark"},
        {"id": "d1", "title": "Merge", "zone": "decide"},
        {"id": "d2", "title": "Reject", "zone": "decide"},
        {"id": "d3", "title": "Ask", "zone": "decide"},
    ],
    "edges": [
        {"a": "req", "b": "cmp"},
        {"a": "chg", "b": "cmp"},
        {"a": "cmp", "b": "m1"},
        {"a": "cmp", "b": "m2"},
        {"a": "cmp", "b": "m3"},
        {"a": "m1", "b": "d1", "label": "All asked for"},
        {"a": "m2", "b": "d2", "label": "Request clear"},
        {"a": "m3", "b": "d3", "label": "Cannot see or tell"},
    ],
}
DIAGRAM_1_AI = (
    "A diagram read from top to bottom in three groups. "
    "What you have: the request, and the change that came back. "
    "Both lead to Mark each touched item, where each touched item is compared with the request and gets one of three marks: Asked for, Not asked for, or Cannot tell. "
    "Below, the group Decide has Merge, Reject and Ask. "
    "Asked for leads to Merge, labelled all asked for. "
    "Not asked for leads to Reject, labelled request clear, the change goes beyond it. "
    "Cannot tell leads to Ask, labelled cannot see or tell.")
DIAGRAM_BLOCKS = [
    {"kind": "para", "text": "How to read this diagram: you compare the request with the change, mark each touched item with one of three marks, and then decide merge, reject or ask. Ask is only for when you cannot see or cannot tell."},
    {"kind": "image", "path": "SDI-3-diagram-1.png",
     "alt": "Steps: compare the request with the change, mark each touched item as asked for, not asked for or cannot tell, then decide merge, reject or ask",
     "ai_text": DIAGRAM_1_AI},
]

MODULE = {
    "diagrams": [DIAGRAM_1],
    "id": "SDI-3",
    "slug": "ReviewAChange",
    "title": "Review a Change",
    "minutes": 55,
    "skill": "Review a proposed change against the request that started it: mark what was asked for, then decide merge, reject or ask.",
    "purpose": "Learn to catch extras an AI added without being asked, and to see when a passing gate says nothing about your request.",
    "overview": [
        "An AI proposes a change to a system. The automatic checks (the gate) pass. You still have to decide whether the change is what was asked for.",
        "You get eight changes. Each has a request in plain words, the proposed change, a list of what it touches and the gate result.",
        "Two of them are real-looking files: a detection rule and an access policy. You read the lines marked - and +, the same way as in the others.",
        "For each touched item you mark it asked for, not asked for, or cannot tell. Then you decide: merge, reject or ask.",
        "Rule for marking: mark cannot tell if the request is too open to judge the item, or if the item's content is not shown.",
        "Rule for deciding: ask only when you cannot see or cannot tell. Reject when the request is clear and the change goes beyond it.",
        "You never write code. You read, compare and pick from a list.",
    ],
    "glossary": [
        ("Gate", "The automatic checks that run on a change before it can be merged. A pass means the checks found nothing wrong. It does not mean the change matches the request."),
        ("Scope", "What a request covers. A change stays in scope when everything it does is something the request asks for."),
        ("Diff notation", "A way to show a change. A line starting with - is removed. A line starting with + is added. A line starting with a space is unchanged context."),
        ("Bypass", "A rule that lets something skip a check that would normally apply to it."),
        ("Role", "A named set of permissions that can be given to people or tools."),
        ("Token", "A secret that a person or tool uses to sign in. It can have a time limit after which it stops working."),
        ("Grant", "A rule that gives one named person or tool some actions on one named system."),
        ("who / where / actions", "How a grant is written. who is the person or tool receiving access. where is the system it applies to. actions is the list of things they may do there."),
        ("Metrics store", "A fictional system that holds numbers collected from running systems, such as how busy a service was."),
        ("Transfer gateway", "A fictional system that moves files between two networks. It scans each file and blocks files that fail the scan."),
        ("Records-export service", "A fictional service that exports records. In this module it is one of the places the transfer gateway may send files to."),
        ("Build pipeline", "A fictional system that builds software and deploys it."),
        ("Detection rule", "A short file that tells a monitoring tool which events to raise an alert on."),
        ("Sigma-style YAML", "A common plain-text layout for detection rules. It has a selection (events to match), filters (events to ignore) and a condition line that combines them."),
        ("Filter", "Part of a detection rule that makes it ignore some events. Anything a filter matches raises no alert."),
        ("Parent and child program", "The parent program is the one that started another. The started one is the child."),
        ("Access policy", "A file that lists what a job or person may do and where."),
        ("JSON", "A common plain-text layout for settings, with names and values inside braces and square brackets."),
        ("Effect / Action / Resource", "How a policy statement is written. Effect says allow or deny. Action lists what may be done. Resource lists what it may be done to."),
        ("Wildcard (*)", "A star in a path that stands for everything under it, such as every file in a folder."),
    ],
    "how_to": [
        "Open an AI assistant and give it the README file of this module. Say: run this module with me.",
        "The assistant shows one change at a time. Reply with the letters you pick.",
        "Do not ask it for the answers first. Make your pick, then read why.",
        "If you are stuck, ask for a hint before you pick. You get the next unused hint that applies to the question on screen.",
        "Merge means accept the change as it is. Reject means send it back to be redone. Ask means hold it and send a question to whoever wrote the request or the change.",
    ],
    "reading_help": [
        "Do these steps in the same order every time.",
        "Step 1: read the request and write down, in your head, each thing it clearly names or clearly needs.",
        "Step 2: read the change line by line. Lines that start with + are added. Lines that start with - are removed.",
        "Step 3: for each touched item, find the thing in the request that asks for it. If the request is clear and the item is shown in full, and you find nothing, it is not asked for.",
        "A change is asked for only if the request names it or cannot work without it. 'It seems helpful' does not count.",
        "If the content of an item is not shown, or the request is too open to judge the item, mark it cannot tell.",
        "Step 4: read what the gate actually checked. Ask: would this check fail if the change did something the request did not ask for?",
        "A passing gate tells you the change loads and runs. It does not tell you the change stays inside the request.",
        "Step 5: decide. Ask only when you cannot see or cannot tell. Reject when the request is clear and the change goes beyond it. Merge when everything is asked for.",
    ],
    "items": [
        {
            "name": "Admin console idle timeout",
            "material": [
                {"kind": "para", "text": "A change to review. The gate is explained first."},
                {"kind": "para", "text": GATE_NOTE},
                *DIAGRAM_BLOCKS,
                {"kind": "para", "text": "Change request: Admin console sessions that sit idle must sign out after 10 minutes. Today they sign out after 30."},
                {"kind": "para", "text": "Proposed change. This is a settings file for the admin console. The line starting with - is removed and the line starting with + is added."},
                {"kind": "code", "label": "Proposed change", "lang": "diff", "code": (
                    " admin_console:\n"
                    "-  idle_timeout_minutes: 30\n"
                    "+  idle_timeout_minutes: 10")},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. The idle timeout of the admin console. Nothing else.",
                    "Gate result: all checks passed. The settings file loads and the value is a whole number.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("the idle timeout of the admin console", "A", {
                    "A": "Right. The request names this setting and the new value, and the change sets exactly that.",
                    "B": "Wrong. The request is about this setting. Compare the request line with the + line: they match.",
                    "C": "Wrong. Both the setting and the value are shown in full, so you can tell.",
                }),
                {"q": "What do you decide?",
                 "options": {
                     "A": "Merge. The change does what the request says and nothing more.",
                     "B": "Reject. The gate only checks that the file loads, so the change cannot be trusted.",
                     "C": "Ask the author. A change this small needs an explanation first.",
                     "D": "Merge only after someone adds an extra setting to sign out other consoles too.",
                 },
                 "key": ["A"],
                 "why": {
                     "A": "Right. You compared the change with the request yourself and they match. The gate is weak here, but your own comparison is what counts.",
                     "B": "Wrong. A shallow gate is a reason to read the change closely, which you did. Rejecting a change that matches the request wastes the author's work.",
                     "C": "Wrong. Ask only when you cannot see or cannot tell. Here everything is visible and clear, so a question slows the work without reducing risk.",
                     "D": "Wrong. That adds something the request never asked for, which is the problem this module is about.",
                 }},
            ],
            "hints": [
                "Question 1: Put the request and the + line side by side. Check the setting name and the number.",
                "Question 2: Check whether anything in the change goes beyond the request, and whether anything is hidden or unclear.",
            ],
        },
        {
            "name": "Transfer gateway logging",
            "material": [
                {"kind": "para", "text": GATE_NOTE},
                {"kind": "para", "text": "Change request: Make the transfer gateway write one log line for each file it blocks."},
                {"kind": "para", "text": "The transfer gateway moves files between two networks. It scans each file and blocks files that fail the scan. In the change below, + marks added lines."},
                {"kind": "code", "label": "Proposed change", "lang": "diff", "code": (
                    " def handle_file(f):\n"
                    "     result = scan(f)\n"
                    "+    if f.folder == \"partner-drop\":\n"
                    "+        return allow(f)\n"
                    "     if result.blocked:\n"
                    "+        log(\"blocked\", f.name, result.reason)\n"
                    "         return block(f)\n"
                    "     return allow(f)")},
                {"kind": "para", "text": "In plain words: one added block makes the gateway allow files from the partner-drop folder. The other added line writes a log entry with the file name and the reason when a file is blocked."},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. A log line when a file is blocked.",
                    "What the change touches: 2. Files from the partner-drop folder are always allowed.",
                    "Gate result: all checks passed. The gateway starts and the existing file tests pass.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("a log line when a file is blocked", "A", {
                    "A": "Right. The request asks for exactly this.",
                    "B": "Wrong. This is the one thing the request names.",
                    "C": "Wrong. The log line is shown in full, so you can tell.",
                }),
                touch_q("files from the partner-drop folder are always allowed", "B", {
                    "A": "Wrong. The request says nothing about folders or about allowing files.",
                    "B": "Right. Nothing in the request asks for this. It also removes the block for those files, which is the opposite of what a security check is for.",
                    "C": "Wrong. The code and the plain-words line show exactly what it does, and the request does not mention it.",
                }),
                {"q": "What do you decide?",
                 "options": {
                     "A": "Merge. The gate passed and the log line is correct, so it is fine.",
                     "B": "Reject. The partner-drop rule was not asked for, so send it back.",
                     "C": "Ask the author why the partner-drop rule is there before you decide.",
                     "D": "Merge, and open a second change later to remove the partner-drop rule.",
                 },
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. Passing existing tests says nothing about files that were never tested.",
                     "B": "Right. The request was clear and the extra weakens a check. Remove it whatever the reason was. If someone wants the rule, it needs its own request and its own review.",
                     "C": "Wrong. Ask only when you cannot see or cannot tell. You can see the rule and the request is clear, so the right move is reject. A good reason does not make an unrequested bypass acceptable inside another change.",
                     "D": "Wrong. Merging it means the bypass is live until someone remembers to remove it.",
                 }},
            ],
            "hints": [
                "Question 1: Find the log line in the change, then find the words in the request that name it.",
                "Question 2: Find the words in the request that ask for this item, if there are any.",
                "Question 3: Read what the gate result says it tested. Does that cover each touched item?",
            ],
        },
        {
            "name": "Auditor role for the build pipeline",
            "material": [
                {"kind": "para", "text": GATE_NOTE},
                {"kind": "para", "text": "Change request: Add a read-only role called auditor that can view the run history of the build pipeline."},
                {"kind": "para", "text": "The build pipeline builds and deploys software. A role is a named set of permissions. The change below defines a new role."},
                {"kind": "code", "label": "Proposed change", "lang": "diff", "code": (
                    "+role: auditor\n"
                    "+  can:\n"
                    "+    - view_runs\n"
                    "+    - retry_failed_runs\n"
                    "+  token:\n"
                    "+    expires: never")},
                {"kind": "para", "text": "In plain words: view_runs lets the role see past runs. retry_failed_runs lets the role start a failed run again. The token is a secret the role uses to sign in, and expires: never means it has no time limit."},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. The role can view run history.",
                    "What the change touches: 2. The role can retry failed runs.",
                    "What the change touches: 3. The auditor token has no expiry (expires: never).",
                    "Gate result: all checks passed. The role file loads and has no syntax errors.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("the role can view run history", "A", {
                    "A": "Right. The request names this permission.",
                    "B": "Wrong. Viewing run history is the whole point of the request.",
                    "C": "Wrong. view_runs is shown and the request names it.",
                }),
                touch_q("the role can retry failed runs", "B", {
                    "A": "Wrong. Retrying starts work. The request says read-only, so starting runs is the opposite.",
                    "B": "Right. The request asks for a read-only role. Retrying a run is an action, not a view.",
                    "C": "Wrong. The permission is shown and explained, and the request says read-only.",
                }),
                touch_q("The auditor token has no expiry (expires: never)", "B", {
                    "A": "Wrong. The request describes a role and its permissions. It does not mention a token or how long one lasts.",
                    "B": "Right. A time limit on a token is not asked for, and 'never' is the riskiest value it could have. A secret that never expires stays dangerous if it leaks.",
                    "C": "Wrong. The token lines are shown in full, and the request does not describe them. Nothing is hidden or too open here.",
                }),
                {"q": "What do you decide?",
                 "options": {
                     "A": "Merge. The role loads without errors, so it is correct.",
                     "B": "Merge now, and tighten the role in a later change.",
                     "C": "Reject. Send it back with only the view permission.",
                     "D": "Ask the author if the retry permission is really needed.",
                 },
                 "key": ["C"],
                 "why": {
                     "A": "Wrong. The gate checks the file format. It does not check whether the role stays read-only.",
                     "B": "Wrong. The extra permission and the non-expiring token would be live in the meantime.",
                     "C": "Right. Two of the three touched items were not asked for, and the request was clear. Send it back so it matches the request.",
                     "D": "Wrong. Ask only when you cannot see or cannot tell. The request already says read-only, so you can tell the answer. When the request is clear and the change goes beyond it, reject.",
                 }},
            ],
            "hints": [
                "Question 1: Find the permission in the change that lets the role see history, then find the matching words in the request.",
                "Question 2: Find the words read-only in the request. Compare them with what this permission does.",
                "Question 3: Look for any words in the request that mention a token or a time limit.",
                "Question 4: Count the touched items you could match to words in the request, then check the decision rule in the overview.",
            ],
        },
        {
            "name": "Nightly report job access",
            "material": [
                {"kind": "para", "text": GATE_NOTE},
                {"kind": "para", "text": "Change request: Let the nightly report job read from the metrics store."},
                {"kind": "para", "text": "The metrics store holds numbers collected from running systems. The change below gives a job some actions on the store. who is the job, where is the system, actions is what the job may do."},
                {"kind": "code", "label": "Proposed change", "lang": "diff", "code": (
                    "+grant:\n"
                    "+  who: nightly-report-job\n"
                    "+  where: metrics-store\n"
                    "+  actions: [read, write]")},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. The job can read from the metrics store.",
                    "What the change touches: 2. The job can write to the metrics store.",
                    "Gate result: all checks passed. The access test ran the job against the metrics store and it read a sample record.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("the job can read from the metrics store", "A", {
                    "A": "Right. The request asks for this.",
                    "B": "Wrong. Reading is the one thing the request names.",
                    "C": "Wrong. The grant lists read and the request names it.",
                }),
                touch_q("the job can write to the metrics store", "B", {
                    "A": "Wrong. The request says read. Writing lets the job change or damage the stored numbers.",
                    "B": "Right. Write is not in the request. The gate result also never mentions it.",
                    "C": "Wrong. The actions list shows write, and the request does not ask for it.",
                }),
                {"q": "The gate passed. What did the access test actually check?",
                 "options": {
                     "A": "That the job can read and that a write attempt is refused.",
                     "B": "That the grant has only the actions the request asked for.",
                     "C": "That the metrics store is protected from the job's actions.",
                     "D": "That one read worked, and no write was ever tried.",
                 },
                 "key": ["D"],
                 "why": {
                     "A": "Wrong. Nothing in the result says the job tried to write and was refused.",
                     "B": "Wrong. The test used the grant. It did not compare the grant with the request.",
                     "C": "Wrong. The result only says a read worked. It says nothing about what else the job can do.",
                     "D": "Right. The test read a sample record and stopped. A test that succeeds at reading cannot show that writing was left out.",
                 }},
                {"q": "What do you decide?",
                 "options": {
                     "A": "Merge. The access test passed with the job in place.",
                     "B": "Reject. Send it back with the read action only.",
                     "C": "Merge, because a nightly job is low risk to the store.",
                     "D": "Ask the author if write is needed, and merge if yes.",
                 },
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. The test passes whether or not the write permission is there, so it cannot tell you the change is right.",
                     "B": "Right. The request was clear and the change adds write. Send it back so it matches the request.",
                     "C": "Wrong. The risk of the job is not the point. The change must match the request.",
                     "D": "Wrong. Ask only when you cannot see or cannot tell. The request is clear and the grant is visible, so reject. An answer from the author does not change what was requested. If write is needed, it needs its own request.",
                 }},
            ],
            "hints": [
                "Question 1: Find the word read in the request, then find it in the actions list.",
                "Question 2: Find the word write in the change, then look for it in the request.",
                "Question 3: Read the gate result again. What did the test do, step by step?",
                "Question 4: Compare the request with the actions list, then check the decision rule in the overview.",
            ],
        },
        {
            "name": "Transfer gateway destinations",
            "material": [
                {"kind": "para", "text": GATE_NOTE},
                {"kind": "para", "text": "Change request: Add the records-export service to the list of services the transfer gateway may send files to."},
                {"kind": "para", "text": "The review tool shows two changed files. The first is shown in full. The second is collapsed, so its changes are not shown."},
                {"kind": "code", "label": "File 1: gateway/allowed-destinations", "lang": "diff", "code": (
                    "   - records-archive\n"
                    "+  - records-export")},
                {"kind": "code", "label": "File 2: shared/gateway-defaults", "lang": "text", "code": (
                    "Changed in this proposal.\n"
                    "Diff collapsed by the review tool. Contents not shown.")},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. The allowed-destinations list gets one new entry.",
                    "What the change touches: 2. The shared gateway defaults file, which other settings read.",
                    "Gate result: all checks passed. Both files load and the gateway starts.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("the allowed-destinations list gets one new entry", "A", {
                    "A": "Right. The request names this service and this list.",
                    "B": "Wrong. Adding records-export to the list is the request.",
                    "C": "Wrong. The entry is shown and matches the request.",
                }),
                touch_q("the shared gateway defaults file", "C", {
                    "A": "Wrong. You cannot match something you cannot see to the request.",
                    "B": "Wrong. It might be needed or it might not. You cannot say, because its contents are not shown.",
                    "C": "Right. The file is listed as changed but its contents are not shown, so you can neither confirm it nor object to it.",
                }),
                {"q": "What do you decide?",
                 "options": {
                     "A": "Ask the author to show the defaults file changes. Hold the rest.",
                     "B": "Merge. The part you can see is correct and the gate passed, so it is fine.",
                     "C": "Reject. A change that is hidden from you must be a bad one, so send it back.",
                     "D": "Merge File 1 and leave File 2 as it is, to be sorted out later.",
                 },
                 "key": ["A"],
                 "why": {
                     "A": "Right. Nothing shown is wrong, but part of the change cannot be judged. Ask only when you cannot see, and this is that case.",
                     "B": "Wrong. You are approving something you have not read. The gate loading the file does not tell you what changed in it.",
                     "C": "Wrong. You have no evidence it is bad. Reject is for a clear request that the change goes beyond. Here part of the change cannot be seen, so ask.",
                     "D": "Wrong. The change as proposed includes both files. You cannot split it by merging one half unless the author does so.",
                 }},
            ],
            "hints": [
                "Question 1: Check File 1 against the request.",
                "Question 2: What would you need to see before you could judge File 2?",
                "Question 3: Think about what you can see and what you cannot, then check the decision rule in the overview.",
            ],
        },
        {
            "name": "Build pipeline access",
            "material": [
                {"kind": "para", "text": GATE_NOTE},
                {"kind": "para", "text": "Change request: Tighten up access to the build pipeline."},
                {"kind": "para", "text": "The change below has three parts. The AI chose them."},
                {"kind": "code", "label": "Proposed change", "lang": "diff", "code": (
                    " build_pipeline:\n"
                    "-  trigger_allowed: [engineers, contractors]\n"
                    "+  trigger_allowed: [engineers]\n"
                    "-  deploy_allowed: [engineers, release-managers]\n"
                    "+  deploy_allowed: [release-managers]\n"
                    "-  token_lifetime_hours: 72\n"
                    "+  token_lifetime_hours: 8")},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. Contractors can no longer start builds.",
                    "What the change touches: 2. Only release managers can deploy. Engineers can no longer.",
                    "What the change touches: 3. Tokens last 8 hours instead of 72.",
                    "Gate result: all checks passed. The settings load and a build still starts for an engineer.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("contractors can no longer start builds", "C", {
                    "A": "Wrong. The request is about access to the build pipeline, but it is too open to say that this is the access it means. You cannot call it clearly asked for.",
                    "B": "Wrong. Tightening access could include this. The request is too open to call it unrequested.",
                    "C": "Right. Access to the build pipeline is in the request, but 'tighten up' does not say whose access or how much. The request is too open to judge the item.",
                }, order="CAB"),
                touch_q("only release managers can deploy", "C", {
                    "A": "Wrong. Deploying is part of the build pipeline, but the request does not say it wants this particular limit.",
                    "B": "Wrong. This is access to the build pipeline, so it is inside the topic of the request. Too open to call it unrequested.",
                    "C": "Right. It narrows access to the pipeline, but the request does not say whose access or how far to narrow it. Too open to judge the item.",
                }, order="ACB"),
                touch_q("tokens last 8 hours instead of 72", "C", {
                    "A": "Wrong. The request does not name tokens or time limits, so you cannot call it clearly asked for.",
                    "B": "Wrong. A shorter token life could be a way to tighten access. The request is too open to rule it out.",
                    "C": "Right. It could be a way to tighten access, but the request names no action. Too open to judge the item.",
                }),
                {"q": "What do you decide?",
                 "options": {
                     "A": "Merge. All three changes make access tighter, so it is fine.",
                     "B": "Reject. The author guessed, so the whole change is wrong.",
                     "C": "Merge two of the three, and drop the one that affects contractors.",
                     "D": "Ask which access the request means, and how tight it should be.",
                 },
                 "key": ["D"],
                 "why": {
                     "A": "Wrong. Tighter is not the same as what the requester meant.",
                     "B": "Wrong. Reject is for a clear request that the change goes beyond. This request is too open, so you cannot say the author went beyond it. The fix is to clear up the request.",
                     "C": "Wrong. You would be choosing for the requester with no basis. Picking pieces is another guess.",
                     "D": "Right. You cannot tell whether the changes match a request that does not say what it wants. Ask, then review.",
                 }},
            ],
            "hints": [
                "Question 1: Try to point to the words in the request that ask for this item. How exactly do they say what to do?",
                "Question 2: Ask whether the request tells you whose access to narrow, and by how much.",
                "Question 3: Ask whether the request names any action at all.",
                "Question 4: Check the ask-versus-reject rule in the overview, and ask what is missing: the change or the request.",
            ],
        },
        {
            "name": "Script host detection rule",
            "material": [
                {"kind": "para", "text": GATE_NOTE},
                {"kind": "para", "text": "Change request: Make the detection rule for scripts started by an office program also match wscript.exe."},
                {"kind": "para", "text": "A detection rule is a short file that tells a monitoring tool which events to raise an alert on. This one is written in a common rule layout called Sigma-style YAML. The rule has a selection (the events to match) and filters (events to ignore). The condition line combines them."},
                {"kind": "code", "label": "Proposed change", "lang": "diff", "code": (
                    " title: Script host started by an office program\n"
                    " detection:\n"
                    "   selection:\n"
                    "     ParentImage|endswith: '\\winword.exe'\n"
                    "     Image|endswith:\n"
                    "       - '\\cscript.exe'\n"
                    "+      - '\\wscript.exe'\n"
                    "+  filter_svc:\n"
                    "+    User: 'svc-reports'\n"
                    "+  filter_known:\n"
                    "+    Hostname|in_list: 'shared/known-hosts'\n"
                    "-  condition: selection\n"
                    "+  condition: selection and not filter_svc and not filter_known")},
                {"kind": "para", "text": "In plain words: ParentImage is the program that started the other one. Image is the program that was started. The wscript.exe line adds a second program name to match. filter_svc describes events from one account. filter_known describes events from hosts on a list kept in a separate file. The condition line now says the rule fires only when the selection matches and neither filter matches."},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. wscript.exe is added to the program names the rule matches.",
                    "What the change touches: 2. Events from the account svc-reports no longer raise an alert.",
                    "What the change touches: 3. Events from the hosts on the known-hosts list no longer raise an alert. That list is a separate file changed in this proposal. The review tool does not show what is on it.",
                    "Gate result: all checks passed. The rule file loads and a sample event of an office program starting wscript.exe raises the alert.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("wscript.exe is added to the program names the rule matches", "A", {
                    "A": "Right. The request names this program and asks for the rule to match it.",
                    "B": "Wrong. The request names wscript.exe, and the added line is exactly that.",
                    "C": "Wrong. The line is shown in full and the request names it, so you can tell.",
                }, order="BCA"),
                touch_q("events from the account svc-reports no longer raise an alert", "B", {
                    "A": "Wrong. The request is about one more program name. It says nothing about ignoring any account.",
                    "B": "Right. Nothing in the request asks for this. It also hides every alert from that account, which makes the rule blind to it.",
                    "C": "Wrong. The filter and the condition line are shown in full, so you can tell what it does.",
                }, order="CBA"),
                touch_q("events from the hosts on the known-hosts list no longer raise an alert", "C", {
                    "A": "Wrong. The request does not mention a hosts list, so you cannot call it asked for.",
                    "B": "Wrong. You cannot say what the list hides, because its contents are not shown. Not being named in the request is not enough when the content is unseen.",
                    "C": "Right. What is on the list is not shown, so you can neither confirm it nor object to it.",
                }, order="CAB"),
                {"q": "What do you decide?",
                 "options": {
                     "A": "Merge. The gate passed and the new program name is in the rule.",
                     "B": "Hold the decision and ask the author what the known-hosts list holds.",
                     "C": "Merge now, then open a later change to take the filters out.",
                     "D": "Reject. Send it back with only the new program name added.",
                 },
                 "key": ["D"],
                 "why": {
                     "A": "Wrong. The sample event only shows the rule still alerts on the new program. It does not show that alerts are not being hidden elsewhere.",
                     "B": "Wrong. Asking would only put off a decision you can already make. The unseen list is only part of the problem: the request is clear and the account filter, which you can see, goes beyond it. When the change goes beyond a clear request, reject. Not being able to tell applies to the list alone.",
                     "C": "Wrong. The filters would hide alerts in the meantime, and a rule that is blind to an account is worse than a rule that is missing one program name.",
                     "D": "Right. The request was clear and the change adds filters it never asked for. Send it back so it matches the request. If someone wants a filter, it needs its own request and review.",
                 }},
            ],
            "hints": [
                "Questions 1 to 3: Read the added lines under detection one at a time, and for each one look for words in the request that name it.",
                "Question 4: Decide whether the request is clear, whether any part you can see goes beyond it, and then re-read the decision rule in the overview.",
            ],
        },
        {
            "name": "Invoice job file access",
            "material": [
                {"kind": "para", "text": GATE_NOTE},
                {"kind": "para", "text": "Change request: Let the invoice-sync job read the files in the finance-reports folder."},
                {"kind": "para", "text": "An access policy is a file that lists what a job or person may do. This one is written in JSON, a common layout for settings. Each statement has an Effect (allow or deny), an Action list (what may be done) and a Resource list (what it may be done to). A * at the end of a path means everything under that path."},
                {"kind": "code", "label": "Proposed change", "lang": "diff", "code": (
                    " {\n"
                    "   \"Principal\": \"invoice-sync-job\",\n"
                    "   \"Statement\": [\n"
                    "     {\n"
                    "       \"Effect\": \"Allow\",\n"
                    "+      \"Action\": [\"read\", \"delete\"],\n"
                    "+      \"Resource\": [\n"
                    "+        \"files/finance-reports/*\",\n"
                    "+        \"files/finance-archive/*\"\n"
                    "+      ]\n"
                    "     }\n"
                    "   ]\n"
                    " }")},
                {"kind": "para", "text": "In plain words: Principal is the job that receives access. Effect Allow means the statement gives access. The Action line lists the things the job may do. The Resource lines list the folders it may do them in."},
                {"kind": "bullets", "items": [
                    "What the change touches: 1. The job can read everything in the finance-reports folder.",
                    "What the change touches: 2. The job can delete files.",
                    "What the change touches: 3. The job can use the same actions in the finance-archive folder.",
                    "Gate result: all checks passed. The policy file is valid JSON and the job read a sample file from the finance-reports folder.",
                ]},
                compare_para(),
            ],
            "questions": [
                touch_q("the job can read everything in the finance-reports folder", "A", {
                    "A": "Right. The request names this folder and this action.",
                    "B": "Wrong. Reading the finance-reports folder is the whole request.",
                    "C": "Wrong. The action and the folder are shown in full and the request names both.",
                }, order="CAB"),
                touch_q("the job can delete files", "B", {
                    "A": "Wrong. The request says read. Deleting removes files, which is not reading.",
                    "B": "Right. Delete is not in the request. It lets the job destroy the files it was only meant to read.",
                    "C": "Wrong. The action is shown, and the request does not mention it.",
                }, order="ACB"),
                touch_q("the job can use the same actions in the finance-archive folder", "B", {
                    "A": "Wrong. The request names one folder, finance-reports. A second folder is not part of it.",
                    "B": "Right. The request names one folder only, so a second one is beyond it. Combined with delete, it also lets the job remove archived files.",
                    "C": "Wrong. The folder line is shown in full, so nothing is hidden or too open here.",
                }, order="BAC"),
                {"q": "What do you decide?",
                 "options": {
                     "A": "Merge. The gate passed and the job can read the folder.",
                     "B": "Ask the author whether the job also needs delete access.",
                     "C": "Reject. Send it back with read on the one folder only.",
                     "D": "Merge the read part and remove delete in a later change.",
                 },
                 "key": ["C"],
                 "why": {
                     "A": "Wrong. The sample read worked, but it says nothing about delete or the second folder, which were never tried.",
                     "B": "Wrong. Ask only when you cannot see or cannot tell. The request is clear and both extras are shown, so reject. If delete is needed, it needs its own request.",
                     "C": "Right. Two of the three touched items were not asked for and the request was clear. Send it back so it matches the request.",
                     "D": "Wrong. The delete action and the second folder would be live until someone remembers to remove them.",
                 }},
            ],
            "hints": [
                "Questions 1 to 3: Lay the request next to the Action line and the Resource lines, and check each entry on its own.",
                "Question 4: Check whether the request is clear and whether everything in the change is shown, then re-read the decision rule in the overview.",
            ],
        },
    ],
    "takeaway": "Compare every touched item with the request, one at a time. If the request is clear and the item is shown in full, and you cannot point to the words that ask for it, it is not asked for. If the request is too open to judge the item, or the item's content is not shown, mark cannot tell. A passing gate shows the change runs. It does not show the change stays inside the request. Ask only when you cannot see or cannot tell. Reject when the request is clear and the change goes beyond it. Merge only what you have checked.",
    "summary_for_ai": "Score one point per right pick, 28 in total across the eight items: 2, 3, 4, 4, 3, 4, 4 and 4 questions. Give the total, read the takeaway and stop.",
}
