"""SDI-5: Choose Between Designs. Trade-off choice (pick the option that fits the stated priorities).

Every item states a situation and what matters most, then a trade-off table written by the module.
The learner picks; the reasons show what happens next in the scenario. No measurements, only worded
consequences. Scenarios are fictional. No control mapping.
"""

HEADERS = ["Option", "What it costs", "What it protects", "How it fails"]
COST_Q = "Which statement is the price you accept with the best option?"


def _situation(text, priorities):
    return [
        {"kind": "para", "text": text},
        {"kind": "para", "text": "What matters most:"},
        {"kind": "bullets", "items": priorities},
    ]


def _spec(n, title, zones, nodes, edges, columns=None, slug="logging"):
    return {"file": f"SDI-5-diagram-{n}.png", "id": f"{slug}-{n}", "title": title, "rankdir": "TB",
            "font_scale": 1.2, "zones": zones, "nodes": nodes, "edges": edges,
            **({"columns": columns} if columns else {})}


DIAGRAMS = [
    _spec(1, "Option A: one central team sets everything",
          [{"id": "t", "label": "Teams"}, {"id": "c", "label": "Central team owns everything", "labeljust": "r"}],
          [{"id": "svc", "title": "Team services", "zone": "t"},
           {"id": "q", "title": "Change queue", "zone": "c"},
           {"id": "pipe", "title": "Pipeline, fields and alert rules", "zone": "c"},
           {"id": "logs", "title": "One place, one layout", "sub": "Shared logs", "zone": "c"}],
          [{"a": "svc", "b": "pipe", "label": "Logs"},
           {"a": "svc", "b": "q", "label": "Every change, even a team's own alert"},
           {"a": "q", "b": "pipe", "label": "Central team applies it"},
           {"a": "pipe", "b": "logs", "label": "Logs in one layout"}]),
    _spec(2, "Option B: each team sets its own pipeline",
          [{"id": "t", "label": "Each team owns its own set (repeated for every team)"}, {"id": "s", "label": "Security team"}],
          [{"id": "svc", "title": "Team service", "zone": "t"},
           {"id": "pipe", "title": "Own pipeline and layout", "zone": "t"},
           {"id": "alert", "title": "Own alert rules", "zone": "t"},
           {"id": "logs", "title": "Own logs", "zone": "t"},
           {"id": "sec", "title": "Search", "sub": "Across the teams' logs", "zone": "s"}],
          [{"a": "svc", "b": "pipe", "label": "Logs"},
           {"a": "pipe", "b": "logs", "label": "Writes"},
           {"a": "alert", "b": "svc", "label": "Alerts on its service"},
           {"a": "sec", "b": "logs", "label": "Reads"}]),
    _spec(3, "Option C: central pipeline and fields, team-owned alert rules",
          [{"id": "t", "label": "Each team owns"}, {"id": "c", "label": "Central team owns"}],
          [{"id": "svc", "title": "Team service", "zone": "t"},
           {"id": "alert", "title": "Alert rules", "zone": "t"},
           {"id": "pipe", "title": "Pipeline and required fields", "zone": "c"},
           {"id": "logs", "title": "One place, one layout", "sub": "Shared logs", "zone": "c"}],
          [{"a": "svc", "b": "pipe", "label": "Logs"},
           {"a": "pipe", "b": "logs", "label": "Logs in one layout"},
           {"a": "alert", "b": "svc", "label": "Alerts on its own service"}],
          columns=[["alert", "svc"]]),
]
_AI = [
    "Option A, one central team sets everything. Two dashed boxes: Teams, holding Team services; and Central team owns everything, holding a Change queue, a box called Pipeline, fields and alert rules, and a box called One place, one layout (the shared logs). "
    "Arrows: Team services to the Pipeline (Logs); Team services to the Change queue (every change, even a team's own alert); Change queue to the Pipeline (the central team applies it); Pipeline to One place, one layout (logs in one layout).",
    "Option B, each team sets its own pipeline. Two dashed boxes: Each team owns its own set (repeated for every team), holding Team service, Own pipeline and layout, Own alert rules and Own logs; and Security team, holding Search across the teams' logs. "
    "Arrows: Team service to Own pipeline and layout (Logs); Own pipeline and layout to Own logs (Writes); Own alert rules to Team service (alerts on its service); Search to Own logs (Reads). There is no central part.",
    "Option C, central pipeline and fields, team-owned alert rules. Two dashed boxes: Each team owns, holding Team service and Alert rules; and Central team owns, holding Pipeline and required fields and One place, one layout (the shared logs). "
    "Arrows: Team service to the Pipeline (Logs); Pipeline to One place, one layout (logs in one layout); Alert rules to Team service (alerts on its own service).",
]
_ALT = ["Diagram of option A: teams send every change to one central team that owns the pipeline, fields and alert rules",
        "Diagram of option B: each team has its own pipeline, alert rules and logs, and the security team searches across them",
        "Diagram of option C: the central team owns the pipeline and required fields, each team owns its alert rules"]
LOGGING_DIAGRAMS = [{"kind": "para", "text": "How to read these diagrams: one small picture per option. Boxes are parts, dashed boxes show who owns them, and each arrow shows what one part sends or does to another."}]
for _i in range(3):
    LOGGING_DIAGRAMS.append({"kind": "image", "path": f"SDI-5-diagram-{_i + 1}.png", "alt": _ALT[_i], "ai_text": _AI[_i]})


# One picture per item for the other six items: the options side by side, each option in its own box.
def _z(i, label):
    return {"id": i, "label": label}


def _n(i, title, zone, sub=None):
    return {"id": i, "title": title, "zone": zone, **({"sub": sub} if sub else {})}


def _e(a, b, label):
    return {"a": a, "b": b, "label": label}


DIAGRAMS += [
    _spec(4, "Guarding the personnel-records store: the two designs",
          [_z("a", "Option A: block at the store"), _z("b", "Option B: alert after the read")],
          [_n("a_rs", "Records service", "a"), _n("a_new", "New reader", "a"), _n("a_gate", "Approved list", "a", "At the store"),
           _n("a_store", "Records store", "a"),
           _n("b_any", "Any reader with network access", "b"), _n("b_store", "Records store", "b"),
           _n("b_alert", "Alert", "b"), _n("b_person", "Person watching alerts", "b")],
          [_e("a_rs", "a_gate", "Read"), _e("a_new", "a_gate", "Read"), _e("a_gate", "a_store", "Only approved readers pass"),
           _e("b_any", "b_store", "Read"), _e("b_store", "b_alert", "Read is reported"), _e("b_alert", "b_person", "Person responds")],
          slug="items"),
    _spec(5, "The nightly transfer job: the two designs",
          [_z("a", "Option A: block unlisted destinations"), _z("b", "Option B: allow and alert")],
          [_n("a_job", "Nightly job", "a"), _n("a_list", "Destination list", "a", "Checked before sending"),
           _n("a_listed", "Listed host", "a"), _n("a_unl", "Unlisted host", "a"),
           _n("b_job", "Nightly job", "b"), _n("b_host", "Any internal host", "b", "Listed or not"),
           _n("b_alert", "Alert list", "b"), _n("b_team", "Security team", "b")],
          [_e("a_job", "a_list", "Send"), _e("a_list", "a_listed", "Passes"), _e("a_list", "a_unl", "Does not pass"),
           _e("b_job", "b_host", "Send"), _e("b_host", "b_alert", "Added"), _e("b_alert", "b_team", "Read each morning")],
          slug="items"),
    _spec(6, "Admin access during an incident: the three designs",
          [_z("a", "Option A: second-person approval"), _z("b", "Option B: short session, recorded"), _z("c", "Option C: shared accounts")],
          [_n("a_adm", "Admin", "a"), _n("a_app", "Second person", "a", "Every session"), _n("a_prod", "Production", "a"),
           _n("b_adm", "Admin", "b"), _n("b_ses", "Short admin session", "b", "Ends on its own"), _n("b_rec", "Record", "b", "Named person and reason"),
           _n("b_prod", "Production", "b"),
           _n("c_adm", "Admins", "c"), _n("c_acc", "Shared admin accounts", "c"), _n("c_prod", "Production", "c")],
          [_e("a_adm", "a_app", "Ask"), _e("a_app", "a_prod", "Approves"),
           _e("b_adm", "b_ses", "Ask, with a reason"), _e("b_ses", "b_prod", "Acts"), _e("b_ses", "b_rec", "Every action"),
           _e("c_adm", "c_acc", "Log in"), _e("c_acc", "c_prod", "Acts")],
          slug="items"),
    _spec(7, "The scanner at the boundary is down: the two designs",
          [_z("a", "Option A: hold files"), _z("b", "Option B: let through, scan later")],
          [_n("a_low", "Lower-trust network", "a"), _n("a_q", "Waiting queue", "a"), _n("a_scan", "Scanner", "a", "Down"),
           _n("a_int", "Protected internal network", "a"),
           _n("b_low", "Lower-trust network", "b"), _n("b_int", "Protected internal network", "b"), _n("b_scan", "Scanner", "b", "Down")],
          [_e("a_low", "a_q", "Files arrive"), _e("a_q", "a_scan", "Wait for the scanner"), _e("a_scan", "a_int", "Scanned files enter"),
           _e("b_low", "b_int", "Files enter at once"), _e("b_int", "b_scan", "Scanned later")],
          slug="items"),
    _spec(8, "The login service is down: the two designs",
          [_z("a", "Option A: refuse everyone"), _z("b", "Option B: stay visible on the on-call network")],
          [_n("a_staff", "On-call staff", "a"), _n("a_page", "Status page", "a", "Up or down only"),
           _n("a_login", "Login service", "a", "Down"),
           _n("b_staff", "On-call staff", "b"), _n("b_page", "Status page", "b", "Up or down only"),
           _n("b_login", "Login service", "b", "Down")],
          [_e("a_staff", "a_page", "View"), _e("a_page", "a_login", "Checks"),
           _e("b_staff", "b_page", "View, on-call network only")],
          slug="items"),
    _spec(9, "Releasing a change: the two designs",
          [_z("a", "Option A: full checks before every release"), _z("b", "Option B: quick checks now, full checks nightly")],
          [_n("a_chg", "Change", "a"), _n("a_full", "Full checks", "a", "Including the slow ones"), _n("a_prod", "Production", "a"),
           _n("b_chg", "Change", "b"), _n("b_quick", "Quick checks", "b"), _n("b_gate", "Release gate", "b", "Needs last night's full checks to have passed"),
           _n("b_night", "Full checks", "b", "Every night"), _n("b_prod", "Production", "b")],
          [_e("a_chg", "a_full", "Wait for all"), _e("a_full", "a_prod", "Release"),
           _e("b_chg", "b_quick", "Check"), _e("b_quick", "b_gate", "Passed"), _e("b_gate", "b_prod", "Release"),
           _e("b_night", "b_gate", "Last night's result")],
          slug="items"),
]

_ITEM_AI = {
    4: ("Records store, two designs side by side.",
        "Option A, block at the store: the Records service and a New reader each send a Read to an Approved list kept at the store; the Approved list lets only approved readers pass to the Records store. "
        "Option B, alert after the read: Any reader with network access sends a Read to the Records store; the Records store reports the read to an Alert; the Alert goes to a Person watching alerts, who responds."),
    5: ("Nightly transfer job, two designs side by side.",
        "Option A, block unlisted destinations: the Nightly job sends to a Destination list, which is checked before sending; a Listed host passes; an Unlisted host does not pass. "
        "Option B, allow and alert: the Nightly job sends to Any internal host, listed or not; an unlisted destination is added to the Alert list; the Security team reads the Alert list each morning."),
    6: ("Admin access during an incident, three designs side by side.",
        "Option A, second-person approval: the Admin asks a Second person, needed for every session; the Second person approves, and the session then reaches Production. "
        "Option B, short session, recorded: the Admin asks with a reason for a Short admin session that ends on its own; the session acts on Production and every action goes to a Record of the named person and reason. "
        "Option C, shared accounts: the Admins log in to Shared admin accounts, and those accounts act on Production."),
    7: ("Scanner at the boundary is down, two designs side by side. In both the Scanner is shown as down.",
        "Option A, hold files: files from the Lower-trust network arrive in a Waiting queue and wait for the Scanner; scanned files then enter the Protected internal network. "
        "Option B, let through and scan later: files from the Lower-trust network enter the Protected internal network at once, and are scanned later by the Scanner."),
    8: ("Login service is down, two designs side by side. In both the Login service is shown as down.",
        "Option A, refuse everyone: On-call staff view a Status page that shows up or down only, and the Status page checks with the Login service who may view. "
        "Option B, stay visible on the on-call network: On-call staff view the Status page, which shows up or down only, from the on-call network only. In Option B the Status page makes no check with the Login service."),
    9: ("Releasing a change, two designs side by side.",
        "Option A, full checks before every release: a Change waits for all the Full checks, including the slow ones, then is released to Production. "
        "Option B, quick checks now, full checks nightly: a Change goes through Quick checks, then passes to a Release gate, then to Production. The Release gate needs last night's full checks to have passed, and the Full checks that run every night send their last result to the Release gate."),
}


def _pic(n):
    head, body = _ITEM_AI[n]
    return [{"kind": "para", "text": "The designs as pictures. Boxes are parts, dashed boxes are the options, and each arrow shows what one part sends or does to another. The table below says what each option costs and protects."},
            {"kind": "image", "path": f"SDI-5-diagram-{n}.png", "alt": head, "ai_text": f"{head} {body}"}]


MODULE = {
    "diagrams": DIAGRAMS,
    "id": "SDI-5",
    "slug": "ChooseBetweenDesigns",
    "title": "Choose Between Designs",
    "minutes": 40,
    "skill": "Pick the design whose costs, protections and failure mode fit what the situation says matters most.",
    "purpose": "Learn to choose between security designs by the stated priorities, and to see that the right design changes when the priorities change.",
    "overview": [
        "An AI will often offer you two or three ways to do the same job. Each way costs something and protects something.",
        "You get seven situations. Each says what matters most and shows a table of the options.",
        "You pick the option that best fits those priorities. You do not defend it. You read what happens next.",
        "One situation has two options that are both right, for different priorities. You will be told which case you are in.",
    ],
    "how_to": [
        "Open an AI assistant and give it the README file of this module. Say: run this module with me.",
        "The assistant shows one situation at a time. Reply with the letter you pick.",
        "Do not ask it for the answers first. Make your pick, then read what happens next.",
    ],
    "reading_help": [
        "Read what matters most first. Rank it: which priority loses if it clashes with another?",
        "Read the last column of the table. How an option fails is often what decides.",
        "An option can be good and still be wrong for this situation. Pick by the priorities, not by what sounds safest.",
        "Ignore the option that protects the most if the situation does not ask for it.",
    ],
    "glossary": [
        ("Fails closed", "When the control breaks, it blocks everything. Data stays safe but work stops."),
        ("Fails open", "When the control breaks, it lets everything through. Work goes on but the protection is gone."),
        ("Protected internal network", "The closed network where the platform runs. Outsiders cannot reach it directly."),
        ("Lower-trust network", "A network you trust less than your own, such as one outside the protected internal network."),
        ("Pipeline", "A chain of automatic steps that moves something along, such as logs to a search tool or a change to production."),
        ("Alert rule", "A saved condition that sends a warning to a person when it is met."),
        ("Quick checks", "Fast tests that run in a short time and catch common faults."),
        ("Full checks", "The complete set of tests, including slow ones. They catch more but take much longer."),
    ],
    "items": [
        {
            "name": "Guarding the personnel-records store",
            "material": _situation(
                "A mission-support platform keeps a store of sensitive personnel records. Only the records service should ever read it. Two designs are offered.",
                [
                    "No unapproved reader may ever get a copy of the records.",
                    "A short outage of the records service is acceptable.",
                ]) + _pic(4) + [{"kind": "table", "headers": HEADERS, "rows": [
                    ["A. Block at the store", "A new reader must be approved before it works. A mistake in the approved list stops the records service.", "An unapproved reader never gets data.", "Fails closed. The records service is down until the list is fixed."],
                    ["B. Alert after the read", "Anyone with network access can read. A person must watch the alerts and respond.", "You learn quickly who read what.", "Fails open. A copy of the data is already gone by the time anyone looks."],
                ]}],
            "questions": [
                {"q": "Which option best fits the priorities?",
                 "options": {"A": "Option A, block at the store", "B": "Option B, alert after the read"},
                 "key": ["A"],
                 "why": {
                     "A": "Right. The first priority is that no unapproved reader gets a copy. Only a block gives that. What happens next in this scenario: a new tool tries to read, is refused, and its owner asks for approval.",
                     "B": "Not the best fit. An alert comes after the read. What happens next in this scenario: a copy of the records leaves and the alert only tells you it happened. The short outage was accepted, so availability can be traded for protection."}},
                {"q": COST_Q,
                 "options": {
                     "A": "If someone edits the approved list wrongly, the records service goes down until the edit is corrected.",
                     "B": "Unapproved readers can still get a copy, but you will hear about it.",
                     "C": "Someone must keep the approved list current, but a wrong list only delays new readers and never the records service.",
                     "D": "Approved readers must ask for a fresh approval every time they read."},
                 "key": ["A"],
                 "why": {
                     "A": "Right. That is the cost of blocking, and the situation accepts a short outage.",
                     "B": "Wrong. That describes Option B, not the one you picked.",
                     "C": "Wrong. A wrong list can also block the records service itself, not only new readers.",
                     "D": "Wrong. A reader is approved once, not on every read."}},
            ],
            "hints": [
                "Question 1: Rank the two priorities. Which one can never be given up?",
                "Questions 1 and 2: Ask when each option does its work, and what each one costs the records service.",
            ],
        },
        {
            "name": "The nightly transfer job",
            "material": _situation(
                "A nightly job copies status files from the protected internal network to an internal reporting host. It sometimes reaches new internal hosts as teams add them. The security team reads an alert list every morning. Two designs are offered.",
                [
                    "The nightly job must keep running.",
                    "The security team must hear about any destination nobody listed.",
                    "The files are status summaries, not sensitive records.",
                ]) + _pic(5) + [{"kind": "table", "headers": HEADERS, "rows": [
                    ["A. Block unlisted destinations", "Every new host needs a list change before the job works. Teams wait on the list owner. Blocks are not reported to anyone.", "Nothing goes to an unlisted place.", "Fails closed. The nightly job stops until the list is changed."],
                    ["B. Allow and alert", "Someone reads the alert list each morning and decides what is wrong.", "The team is told about every unlisted destination, usually the next morning.", "Fails open. An unlisted destination works until a person acts on the alert."],
                ]}],
            "questions": [
                {"q": "Which option best fits the priorities?",
                 "options": {"A": "Option A, block unlisted destinations", "B": "Option B, allow and alert"},
                 "key": ["B"],
                 "why": {
                     "A": "Not the best fit. The job must keep running, and blocking stops it whenever a new host appears. Blocks are also not reported, so the team never hears about the new destination. What happens next in this scenario: a team adds a host, the job is blocked that night and the reports are late.",
                     "B": "Right. The data is low sensitivity, the job must run, and the team is already reading alerts. What happens next in this scenario: the job runs to the new host, the alert shows up in the morning and the team decides to list it or remove it."}},
                {"q": COST_Q,
                 "options": {
                     "A": "The nightly job stops whenever a new host appears.",
                     "B": "An unlisted destination can receive files until someone acts on the alert.",
                     "C": "The security team hears about an unlisted destination the same minute it first receives files.",
                     "D": "Every new host needs approval before it works."},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. That is the cost of Option A.",
                     "B": "Right. That is the cost of allowing and alerting, and it is acceptable for low-sensitivity status files.",
                     "C": "Wrong. The team reads the alert list each morning, so it usually hears the next morning, not at once.",
                     "D": "Wrong. That is the cost of Option A."}},
            ],
            "hints": [
                "Question 1: Rank the three priorities. Which one loses if two clash?",
                "Questions 1 and 2: Check what the files are. How bad is it if one goes to the wrong internal host, and how soon would anyone hear?",
            ],
        },
        {
            "name": "Admin access during an incident",
            "material": _situation(
                "Platform admins sometimes need to change production fast when something breaks. Three designs are offered.",
                [
                    "Admins must be able to act quickly during an outage.",
                    "Every admin action must be traceable to a named person.",
                    "Admin power must not sit open when nobody needs it.",
                ]) + _pic(6) + [{"kind": "table", "headers": HEADERS, "rows": [
                    ["A. Second-person approval for every admin session", "Every session waits for a second person, day or night.", "No admin session starts alone.", "Fails closed. If the approver is asleep or unreachable, nobody can fix the outage."],
                    ["B. Short admin session on request, recorded", "The admin asks, gets a short session and gives a reason. Sessions end on their own.", "Power exists only for a short time and every action is tied to a name.", "If a person asks for a false reason, nobody stops them in the moment. It shows in the record afterwards."],
                    ["C. Permanent shared admin accounts", "None. Admins just work.", "Nothing extra. It is quick only because there is no approval step.", "Fails open. Admin power sits unused and open all day, and a stolen account has it all the time."],
                ]}],
            "questions": [
                {"q": "Which option best fits the priorities?",
                 "options": {"A": "Option A, second-person approval for every session", "B": "Option B, short recorded session on request", "C": "Option C, permanent shared admin accounts for everyone"},
                 "key": ["B"],
                 "why": {
                     "A": "Not the best fit. It protects well but it fails the speed priority when the approver cannot be reached. What happens next in this scenario: an outage at night waits for someone to wake up.",
                     "B": "Right. It meets all three priorities: quick to get, closed again on its own and tied to a name. What happens next in this scenario: the admin asks, fixes the fault and the session ends by itself with a record left behind.",
                     "C": "Not the best fit. It is quick but breaks the third priority because the power is always open. What happens next in this scenario: the power is always there to be stolen or misused, and shared accounts hide who did what."}},
                {"q": COST_Q,
                 "options": {
                     "A": "A false reason is not stopped at the moment.",
                     "B": "Every session waits for a second person, day or night.",
                     "C": "Admin power stays open all day, even when nobody needs it.",
                     "D": "Admin actions cannot be tied to a named person afterwards."},
                 "key": ["A"],
                 "why": {
                     "A": "Right. That is the remaining weakness of Option B: it relies on the record and a later review, not on a person in the moment.",
                     "B": "Wrong. That is the cost of Option A.",
                     "C": "Wrong. That is the cost of Option C.",
                     "D": "Wrong. Option B ties each action to a named person."}},
            ],
            "hints": [
                "Question 1: Check each option against all three priorities. Which options break one?",
                "Questions 1 and 2: Compare every option against all three priorities, and note which priority each one gives up.",
            ],
        },
        {
            "name": "Who sets the logging rules",
            "material": _situation(
                "Several teams run services on the platform. Each service writes logs. The security team needs to search all logs in one place. Teams also have their own needs, such as alerts for their own faults. Three designs are offered.",
                [
                    "Every team's logs must arrive in one place in the same layout.",
                    "A team must be able to add alerts for its own service without waiting.",
                    "A team must not be able to turn off its own logs.",
                ]) + LOGGING_DIAGRAMS + [{"kind": "table", "headers": HEADERS, "rows": [
                    ["A. One central team sets everything", "Every change, even a team's own alert, goes through the central team's queue.", "One layout and nothing is switched off.", "Teams wait, then work around the process with their own side tools that nobody sees."],
                    ["B. Each team sets its own pipeline", "Search across teams needs extra work and layouts differ.", "Teams move fast.", "Fails open. A team can turn off or change logs by mistake and nobody else notices."],
                    ["C. Central team owns the pipeline and the required fields. Teams own their own alert rules.", "The central team must keep the required fields small and stable. Teams must follow the layout.", "One place and one layout, and teams still act on their own service.", "A team can write a bad alert rule. It should affect only its own alerts, not the shared logs."],
                ]}],
            "questions": [
                {"q": "Which option best fits the priorities?",
                 "options": {"A": "Option A, one central team sets the pipeline, fields and alert rules", "B": "Option B, each team sets its own pipeline, fields and alert rules", "C": "Option C, central pipeline and fields, team-owned alert rules"},
                 "key": ["C"],
                 "why": {
                     "A": "Not the best fit. It fails the second priority. What happens next in this scenario: teams wait on the queue and some start keeping their own logs outside the shared place.",
                     "B": "Not the best fit. It fails the first and third priorities. What happens next in this scenario: one team changes its layout, the central search misses its logs and nobody notices for a while.",
                     "C": "Right. The shared parts are central because they must be the same and must not be switched off. The team-specific parts stay with the teams. What happens next in this scenario: a team adds its own alert the same day and the shared search keeps working."}},
                {"q": COST_Q,
                 "options": {
                     "A": "Teams wait in a queue for every change, even their own alerts.",
                     "B": "The central team must keep the required fields small and stable.",
                     "C": "Search across teams needs extra work and the layouts differ.",
                     "D": "A bad alert rule from one team stops other teams' logs from arriving."},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. That is the cost of Option A.",
                     "B": "Right. That is the price of the split: the central team must keep a small, stable set of fields, and teams give up choosing their own layout.",
                     "C": "Wrong. That is the cost of Option B.",
                     "D": "Wrong. A team's alert rule affects only its own alerts. The pipeline is central."}},
            ],
            "hints": [
                "Question 1: Sort the three priorities into things that must be the same everywhere and things that can differ per team.",
                "Questions 1 and 2: Look for the option that splits the job, then ask what the split asks of each side.",
            ],
        },
        {
            "name": "The scanner at the boundary is down",
            "material": _situation(
                "Files that cross from a lower-trust network into the protected internal network pass through a scanning service first. The scanner has just stopped responding. Files are waiting. Two designs for this case are offered.",
                [
                    "Nothing unscanned may enter the protected internal network.",
                    "Delays are acceptable. Waiting files are not urgent.",
                ]) + _pic(7) + [{"kind": "table", "headers": HEADERS, "rows": [
                    ["A. Hold files until the scanner is back", "Files queue up. Teams wait and may complain.", "Nothing unscanned enters.", "Fails closed. Transfers pause for as long as the scanner is down."],
                    ["B. Let files through while the scanner is down and scan them later", "Files can reach people before they are scanned.", "Transfers continue.", "Fails open. A harmful file may be opened before the later scan finds it."],
                ]}],
            "questions": [
                {"q": "Which option best fits the priorities?",
                 "options": {"A": "Option A, hold files", "B": "Option B, let files through and scan later"},
                 "key": ["A"],
                 "why": {
                     "A": "Right. Nothing unscanned entering is the first priority and delay is acceptable. What happens next in this scenario: files wait in the queue, teams are told to expect a delay and the queue clears when the scanner returns.",
                     "B": "Not the best fit. It breaks the first priority to save a delay that was said to be acceptable. What happens next in this scenario: a file reaches a user, is opened, and the later scan flags it after the harm is done."}},
                {"q": COST_Q,
                 "options": {
                     "A": "Teams wait for their files for as long as the scanner is out.",
                     "B": "A harmful file may be opened before it is scanned.",
                     "C": "Held files are lost and must be sent again.",
                     "D": "Held files are released after a set time even if the scanner is still down."},
                 "key": ["A"],
                 "why": {
                     "A": "Right. That is what failing closed costs.",
                     "B": "Wrong. That is the risk of Option B.",
                     "C": "Wrong. The files wait in a queue and are not lost.",
                     "D": "Wrong. They are held until the scanner is back, however long that takes."}},
            ],
            "hints": [
                "Question 1: Rank the two priorities. Which one loses if they clash?",
                "Questions 1 and 2: Ask what each option does to the file at the moment of the failure.",
            ],
        },
        {
            "name": "The login service is down",
            "material": _situation(
                "The on-call team uses a status page that shows only whether each service is up or down. It shows no data, no names and no settings. The page is reachable only from the on-call network. The login service that checks who may view the page is down, which is part of why the on-call team needs the page. Two designs for this case are offered.",
                [
                    "On-call staff must see service health during a login outage.",
                    "The page must not show data, names or settings.",
                ]) + _pic(8) + [{"kind": "table", "headers": HEADERS, "rows": [
                    ["A. Page refuses everyone when login is down", "On-call staff are blind exactly when they need the page.", "The page is never shown without a login check.", "Fails closed. A login outage also removes the view of what else is broken."],
                    ["B. Page stays visible on the on-call network when login is down", "Anyone who can reach the on-call network can see up or down for each service.", "On-call staff can see health during the outage.", "Fails open. The page holds only up or down."],
                ]}],
            "questions": [
                {"q": "Which option best fits the priorities?",
                 "options": {"A": "Option A, refuse everyone while login is down, no exceptions", "B": "Option B, stay visible on the on-call network"},
                 "key": ["B"],
                 "why": {
                     "A": "Not the best fit. It protects a page that holds nothing sensitive and costs the team its view during the outage. What happens next in this scenario: on-call staff cannot tell which services are down and take longer to find the fault.",
                     "B": "Right. What the page shows is limited and the team needs it most during a login outage. What happens next in this scenario: on-call staff see which services are down and start on the login service. Failing open is acceptable here because the page holds no data, names or settings and only the on-call network can reach it. Up or down status can still show weak spots, so do not widen who can see it. In practice, avoid depending on login for status pages."}},
                {"q": COST_Q,
                 "options": {
                     "A": "On-call staff cannot see health during the login outage.",
                     "B": "Anyone on the on-call network can read service status.",
                     "C": "The page now shows data and names.",
                     "D": "The status of the login service itself is hidden while login is down."},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. That is the cost of Option A.",
                     "B": "Right. That is the accepted cost. It is limited because the page shows only up or down and only the on-call network can reach it, but status can still show weak spots.",
                     "C": "Wrong. The page holds no data or names in either option.",
                     "D": "Wrong. The page shows the up or down state of every service, including login."}},
            ],
            "hints": [
                "Questions 1 and 2: Check what the page shows and who can reach it.",
                "Questions 1 and 2: Ask what would change if the page showed data.",
            ],
        },
        {
            "name": "Releasing a change in two cases",
            "material": [
                {"kind": "para", "text": "A build pipeline can check a change in two ways. Both options are real designs. Which is right depends on the case. Quick checks are fast tests for common faults. Full checks are the complete set, including slow ones. There are two cases, and you answer for each."},
                *_pic(9),
                {"kind": "table", "headers": HEADERS, "rows": [
                    ["A. Full checks before every release", "A release waits for every check, including the slow ones.", "Everything is checked before it reaches production.", "A release is late if a check is slow or broken."],
                    ["B. Quick checks before release, full checks every night, release only if last night's full checks passed", "A flaw that only the full checks find may be released and found the next night.", "Releases stay fast and the full checks still happen regularly.", "If last night's full checks did not run, the rule may block releases or allow a stale result."],
                ]},
                {"kind": "para", "text": "Case 1. A service is down because one line of configuration text for that service is wrong. The fix changes only that line. Last night's full checks passed. The priority is to restore service as fast as possible."},
                {"kind": "para", "text": "Case 2. A new component is being added that handles files crossing the boundary of the protected internal network. There is no deadline. The priority is to be sure nothing is wrong before it reaches production."},
            ],
            "questions": [
                {"q": "For Case 1, which option best fits the priority?",
                 "options": {"A": "Option A, full checks before every release, slow ones included", "B": "Option B, quick checks now, full checks nightly"},
                 "key": ["B"],
                 "why": {
                     "A": "Not the best fit for this case. A is right when speed is not the priority. What happens next in this scenario: the fix waits on slow checks while the service stays down.",
                     "B": "Right for this case. The change is tiny, last night's full checks passed and the priority is speed. What happens next in this scenario: the fix is released after the quick checks, the service returns and the full checks run again tonight."}},
                {"q": "For Case 2, which option best fits the priority?",
                 "options": {"A": "Option A, full checks before every release", "B": "Option B, quick checks now, full checks nightly"},
                 "key": ["A"],
                 "why": {
                     "A": "Right for this case. The component sits at the boundary, nothing forces speed and a missed flaw would cost more than a wait. What happens next in this scenario: the release waits for the full checks and goes out when they pass.",
                     "B": "Not the best fit for this case. What happens next in this scenario: a flaw only the full checks would find reaches production at the boundary and is found the next night, after real files have crossed it."}},
            ],
            "hints": [
                "Questions 1 and 2: Both options are acceptable somewhere. Read the priority of each case on its own.",
                "Questions 1 and 2: Ask what a missed flaw would cost in that case, and what a wait would cost.",
            ],
        },
    ],
    "takeaway": "There is rarely one best design. Read what matters most, then pick the option whose cost you can accept and whose failure you can live with. When the priorities change, the best option can change too.",
}
