"""SDI-6: Review a Design. Heavily guided design review (general item form, tables).

One fictional design is supplied in full in Item 1. Five review items follow (boundaries, failure behavior,
secrets, logging, access). Each has Question 1 (read one fact from the design) and Question 2 (mark the gaps).
A final item asks for the most serious gap. Scenario is fictional. No control mapping (decision D23).
"""

PARTS = {"kind": "table", "headers": ["Part", "What it does", "Zone"], "rows": [
    ["Transfer Guard", "Moves files in and out between the lower-side network and the enclave. Scans inbound files.", "Edge"],
    ["Intake Gateway", "Receives user requests and user file uploads. Receives clean files from the Transfer Guard.", "Edge"],
    ["Identity Service", "Logs users in with a password and a one-time code. Issues signed session tokens. Keeps a list of revoked tokens.", "App"],
    ["Task API", "Checks tokens, creates tasks, reads and writes task records.", "App"],
    ["Worker Pool", "Takes jobs from a queue. Opens files, builds reports.", "App"],
    ["Report Exporter", "Sends finished reports out through the Transfer Guard.", "App"],
    ["Records Database", "Stores tasks and reports.", "Data"],
    ["Secrets Vault", "Stores passwords and keys. Hands them to parts that are allowed to read them.", "Data"],
    ["Log Collector", "Receives log lines from every part and forwards them to the Log Store.", "Management"],
    ["Log Store", "Keeps logs for review.", "Management"],
    ["Jump Host", "The only way for admins to reach the other parts.", "Management"],
]}

BOUNDARIES = {"kind": "table", "headers": ["Crossing", "What crosses", "What checks it"], "rows": [
    ["Lower-side network to Transfer Guard", "Inbound files", "File type must be on an allowed list. Every file is scanned. Rejected files are held in quarantine."],
    ["Users to Intake Gateway", "Requests and file uploads", "Requests need a valid token. An uploaded file is accepted if its name ends in .csv or .pdf. Uploads are not scanned."],
    ["Intake Gateway to Task API", "Requests with a token", "The Task API checks the token signature on every request."],
    ["Task API, Worker Pool, Report Exporter and Jump Host to Records Database", "Queries", "The database accepts connections only from the addresses of those three parts and the Jump Host, and needs the account password."],
    ["Report Exporter to Transfer Guard, then to the lower-side network", "Finished reports", "The Transfer Guard forwards everything the Report Exporter sends. It does not look at report content. No person approves."],
]}

FAILURE = {"kind": "table", "headers": ["Part", "What it does when something it depends on fails"], "rows": [
    ["Transfer Guard", "If the scanner is down, inbound files wait in a holding area. Nothing passes until the scanner is back."],
    ["Task API", "Checks each token signature. Then asks the Identity Service whether the token is on the revoked list. If the Identity Service cannot be reached, the Task API treats the token as not revoked and carries on."],
    ["Worker Pool", "If a worker stops in the middle of a job, the job goes back on the queue. After repeated failures it goes on a failed list for a person to look at."],
    ["Report Exporter", "If the Transfer Guard is not accepting reports, the Report Exporter keeps them and tries again later."],
    ["Log Collector", "If the Log Store cannot be reached, the Log Collector holds log lines in a buffer in memory. When the buffer is full it drops the oldest lines. No alarm is raised."],
]}

SECRETS = {"kind": "table", "headers": ["Secret", "Where it lives", "Who can read it"], "rows": [
    ["Records Database account password", "Secrets Vault", "One database account is used by the Task API, the Worker Pool and the Report Exporter. All three read the same password."],
    ["Token signing key (private)", "Secrets Vault", "The Identity Service only. The Task API holds the matching public key, which cannot sign."],
    ["Transfer Guard certificate key", "In a hardware key store on the Transfer Guard that cannot be read as a file", "The Transfer Guard service account only."],
    ["Report Exporter outbound key", "A settings file in the Report Exporter deployment, stored as plain text", "Anyone in the ops group. The ops group is the larger team that deploys and supports the platform."],
    ["Secrets Vault reads", "Each read is recorded with the name of the part that read it", "Not a secret. Listed so you know it is recorded."],
]}

LOGGING = {"kind": "table", "headers": ["What is recorded", "Recorded by", "Where it goes", "Who can change it"], "rows": [
    ["Logins and failed logins", "Identity Service", "Log Collector, then Log Store", "Switching it off needs a change approved outside the platform team."],
    ["Files held or rejected", "Transfer Guard", "Log Collector, then Log Store", "Switching it off needs a change approved outside the platform team."],
    ["Reports sent out", "Transfer Guard", "Log Collector, then Log Store", "Switching it off needs a change approved outside the platform team."],
    ["Task created or changed", "Task API", "Log Collector, then Log Store", "Switching it off needs a change approved outside the platform team."],
    ["Secrets Vault reads, with the name of the reader", "Secrets Vault", "Log Collector, then Log Store", "Switching it off needs a change approved outside the platform team."],
    ["What an admin types in a Jump Host session, including sessions to the Records Database", "Jump Host", "Log Collector, then Log Store", "Each admin has a session setting called recording. The admin can turn it off for their own session."],
    ["All logs kept", "Log Store", "Stays in the Log Store", "Members of the platform admin group can edit and delete log files in the Log Store."],
]}

ACCESS = {"kind": "table", "headers": ["Who", "Admin of what", "How it is controlled"], "rows": [
    ["Platform admin group", "Transfer Guard, Intake Gateway, Identity Service, Task API, Worker Pool, Report Exporter, Log Collector, Log Store and Jump Host, through the Jump Host. Not the Records Database and not the Secrets Vault.", "Password plus one-time code from the Identity Service. The Jump Host can be reached only from the admin network."],
    ["Database admins", "Records Database", "Through the Jump Host, with password plus one-time code. Each admin session needs an approval ticket that is recorded."],
    ["Vault admins", "Secrets Vault", "Through the Jump Host, with password plus one-time code. Any change needs two people to approve. No one in the platform admin group is a Vault admin."],
    ["Local account tt-admin", "The Jump Host", "Kept for when the Identity Service is down. One password, known to the whole platform team. No one-time code."],
    ["Worker Pool service identity", "Records Database", "The identity has database admin rights. The Worker Pool only reads and writes the task tables."],
]}

def _n(i, title, zone, sub=None):
    return {"id": i, "title": title, "zone": zone, **({"sub": sub} if sub else {})}


DIAGRAM_1 = {
    "file": "SDI-6-diagram-1.png", "id": "platform", "title": "The platform: parts, zones and flows",
    "rankdir": "TB", "font_scale": 1.1, "nodesep": 0.35, "ranksep": 0.75,
    "columns": [["other", "recv", "users"], ["guard", "gateway"], ["export", "worker", "ident", "task"],
                ["vault", "db"], ["coll", "store", "jump"], ["admins"]],
    "zones": [
        {"id": "lower", "label": "Lower-side network"},
        {"id": "adminnet", "label": "Admin network"},
        {"id": "enclave", "label": "Enclave"},
        {"id": "edge", "label": "Edge zone", "parent": "enclave", "kind": "group", "labeljust": "r", "labelloc": "b"},
        {"id": "app", "label": "App zone", "parent": "enclave", "kind": "group"},
        {"id": "data", "label": "Data zone", "parent": "enclave", "kind": "group"},
        {"id": "mgmt", "label": "Management zone", "parent": "enclave", "kind": "group"},
    ],
    "nodes": [
        _n("users", "Users", "lower"),
        _n("other", "Other systems", "lower"),
        _n("recv", "Receivers of reports", "lower"),
        _n("admins", "Admins", "adminnet"),
        _n("guard", "Transfer Guard", "edge"),
        _n("gateway", "Intake Gateway", "edge"),
        _n("ident", "Identity Service", "app"),
        _n("task", "Task API", "app"),
        _n("worker", "Worker Pool", "app"),
        _n("export", "Report Exporter", "app"),
        _n("db", "Records Database", "data"),
        _n("vault", "Secrets Vault", "data"),
        _n("coll", "Log Collector", "mgmt", "Receives log lines from every part"),
        _n("store", "Log Store", "mgmt"),
        _n("jump", "Jump Host", "mgmt", "Only way for admins to reach the other parts"),
    ],
    "edges": [
        {"a": "users", "b": "gateway", "label": "Requests and uploads"},
        {"a": "other", "b": "guard", "label": "Inbound files"},
        {"a": "guard", "b": "gateway", "label": "Clean files"},
        {"a": "gateway", "b": "task", "label": "Requests with a token"},
        {"a": "task", "b": "ident", "label": "Revoked-list check"},
        {"a": "task", "b": "db", "label": "Queries"},
        {"a": "worker", "b": "db", "label": "Queries"},
        {"a": "export", "b": "db", "label": "Queries"},
        {"a": "jump", "b": "db", "label": "Queries"},
        {"a": "export", "b": "guard", "label": "Finished reports"},
        {"a": "guard", "b": "recv", "label": "Reports out"},
        {"a": "admins", "b": "jump", "label": "Admin sessions"},
        {"a": "coll", "b": "store", "label": "Forwards log lines"},
    ],
}
DIAGRAMS = [DIAGRAM_1]
DIAGRAM_AI = (
    "A diagram of the whole platform. Two zones sit outside the enclave: the Lower-side network, holding Users, Other systems and Receivers of reports, and the Admin network, holding Admins. "
    "The Enclave is one large box with four zones inside it. "
    "Edge zone: Transfer Guard and Intake Gateway. "
    "App zone: Identity Service, Task API, Worker Pool and Report Exporter. "
    "Data zone: Records Database and Secrets Vault. "
    "Management zone: Log Collector (receives log lines from every part), Log Store, and Jump Host (the only way for admins to reach the other parts). "
    "Arrows, each with its label: Users to Intake Gateway, requests and uploads. Other systems to Transfer Guard, inbound files. Transfer Guard to Intake Gateway, clean files. "
    "Intake Gateway to Task API, requests with a token. Task API to Identity Service, revoked-list check. "
    "Task API, Worker Pool, Report Exporter and Jump Host each to Records Database, queries. "
    "Report Exporter to Transfer Guard, finished reports; Transfer Guard to Receivers of reports (also on the Lower-side network), reports out. "
    "Admins to Jump Host, admin sessions. Log Collector to Log Store, forwards log lines. "
    "The picture shows the main flows; Tables 1 to 6 give the full list, including the Jump Host routes to every other part and the job queue the Worker Pool takes jobs from. Secrets, logging and admin rights are described in Tables 4, 5 and 6, so the Secrets Vault has no arrows and log lines from the other parts are not drawn as arrows.")
DIAGRAM_BLOCKS = [
    {"kind": "para", "text": "How to read this diagram: boxes are the parts, the dashed boxes are the zones, and each arrow shows one flow from the part that sends to the part that receives. Arrows match Tables 2 and 3; secrets, logs and admin rights are in Tables 4 to 6 and are not drawn as arrows."},
    {"kind": "para", "text": "The picture shows the main flows. Tables 1 to 6 give the full list, including the Jump Host routes to every other part and the job queue the Worker Pool takes jobs from."},
    {"kind": "image", "path": "SDI-6-diagram-1.png",
     "alt": "Platform design diagram: parts inside the Edge, App, Data and Management zones of the enclave, with users, other systems and admins outside, and the flows between them",
     "ai_text": DIAGRAM_AI},
]


SEE = "You will now look at the part of the design that this item is about. It is the same table you saw in Item 1."


def _item(name, intro, table, q1, q2, hints):
    return {"name": name,
            "material": [{"kind": "para", "text": SEE}, {"kind": "para", "text": intro}, table],
            "questions": [q1, q2], "hints": hints}


MODULE = {
    "diagrams": DIAGRAMS,
    "id": "SDI-6",
    "slug": "ReviewADesign",
    "title": "Review a Design",
    "minutes": 45,
    "skill": "Read a system design and find where it is weak: unchecked crossings, parts that fail open, shared secrets, logs that can be switched off, and admin access that is not controlled.",
    "purpose": "Learn to review a design one question at a time, answering from the design and marking gaps from a fixed list.",
    "glossary": [
        ("Lower-side network", "A network with less protection than the enclave. Users and the outside world sit on it."),
        ("Enclave", "The protected area that holds the platform."),
        ("Quarantine", "A holding area where rejected files are kept apart so they cannot be used."),
        ("Signed session token", "A proof of login that the Identity Service signs. A part can check the signature to see the proof is genuine."),
        ("Revoked", "Cancelled before its normal end. A revoked token must no longer work."),
        ("Service account", "A login used by a program, not a person."),
        ("Service identity", "The identity a part uses to prove who it is to other parts, with the rights that come with it."),
        ("Fails open / fails closed", "Fails open: when its check cannot run, the part lets things through. Fails closed: it stops."),
        ("tt-admin", "The name of a local admin account on the Jump Host."),
        ("Jump Host", "A single gateway machine. Admins log in to it first, and from it reach the other parts."),
    ],
    "overview": [
        "An AI or a team hands you a design. You must say whether it is safe before anything is built.",
        "You get one design in full. You review it with five questions: boundaries, failure, secrets, logging and access.",
        "For each question you first read one fact from the design. Then you mark the gaps from a list of statements.",
        "The design has real gaps and real good points. Not every statement is a gap.",
        "You never write code. You read and pick from a list.",
    ],
    "how_to": [
        "Open an AI assistant and give it the README file of this module. Say: run this module with me.",
        "The assistant shows one item at a time. Reply with the letters you pick.",
        "Do not ask it for the answers first. Make your pick, then read why.",
        "Keep Item 1 open. Every later item points back to a table in it.",
    ],
    "reading_help": [
        "A boundary is a line between parts that trust each other differently. Ask: what crosses it, and what checks that?",
        "Fail open means a part lets something through when its check cannot run. Fail closed means it stops.",
        "A shared secret is one password or key used by more than one part. Ask who else can read it.",
        "For logs, ask three things: what is recorded, where it goes, and who can change or delete it.",
        "For admin access, ask who has it, how they prove who they are, and whether anyone has more than their job needs.",
        "Mark a statement as a gap only if the design itself says so. Do not mark things the design does not mention.",
    ],
    "items": [
        {
            "name": "Read the design",
            "material": [
                {"kind": "para", "text": "You will now read one design in full. It is a fictional mission-support platform that runs inside a protected enclave. Users send it files and requests. It builds reports and sends them out."},
                {"kind": "para", "text": "Users are on the lower-side network. Their uploads go straight to the Intake Gateway and do not pass the Transfer Guard. Files from other systems come in through the Transfer Guard."},
                {"kind": "para", "text": "Zones are groups of parts. Edge faces the lower-side network. App runs the work. Data holds records and secrets. Management holds logs and admin access."},
                *DIAGRAM_BLOCKS,
                {"kind": "para", "text": "Table 1. The parts."},
                PARTS,
                {"kind": "para", "text": "Table 2. What crosses between parts, and what checks it."},
                BOUNDARIES,
                {"kind": "para", "text": "Table 3. What each part does when something it depends on fails."},
                FAILURE,
                {"kind": "para", "text": "Table 4. Secrets: where they live and who can read them."},
                SECRETS,
                {"kind": "para", "text": "Table 5. Logging: what is recorded, where it goes, who can change it."},
                LOGGING,
                {"kind": "para", "text": "Table 6. Admin access: who has it and how it is controlled."},
                ACCESS,
                {"kind": "para", "text": "One warm-up question before the review starts."},
            ],
            "questions": [
                {"q": "Which part is the only way for admins to reach the other parts?",
                 "options": {"A": "Intake Gateway", "B": "Jump Host", "C": "Log Collector", "D": "Secrets Vault"},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. The Intake Gateway receives user requests and uploads, not admin sessions.",
                     "B": "Right. Table 1 says the Jump Host is the only way for admins to reach the other parts.",
                     "C": "Wrong. The Log Collector only receives log lines and forwards them.",
                     "D": "Wrong. The Secrets Vault stores secrets. Admins reach it through the Jump Host like the rest."}},
            ],
            "hints": ["Q1: Look at the last column of Table 1 and the Management zone.", "Q1: Look for the words only way in the description column."],
        },
        _item(
            "Review 1. Trust boundaries",
            "The question for this review: what crosses each boundary, and what checks it?",
            BOUNDARIES,
            {"q": "Which crossing has no check of any kind before data passes, and no approval?",
             "options": {
                 "A": "Lower-side network to Transfer Guard (inbound files)",
                 "B": "Users to Intake Gateway (uploads)",
                 "C": "Intake Gateway to Task API (requests)",
                 "D": "Report Exporter to Transfer Guard (reports out)"},
             "key": ["D"],
             "why": {
                 "A": "Wrong. Inbound files have a type list, a scan and quarantine.",
                 "B": "Wrong. Uploads have a check, but it is weak: it looks only at the file name. That is a different gap, marked in Question 2. This crossing is not the one with no check.",
                 "C": "Wrong. The Task API checks the token signature on every request. It does not read content, but it is a check.",
                 "D": "Right. The Transfer Guard forwards everything the Report Exporter sends. It does not look at content and no person approves."}},
            {"q": "Which statements are gaps in the design? Mark the gaps.",
             "options": {
                 "A": "A file uploaded at the Intake Gateway is accepted on its name ending alone and is not scanned.",
                 "B": "Inbound files from the lower-side network are type-checked and scanned at the Transfer Guard.",
                 "C": "The Task API checks the token signature on every request.",
                 "D": "Reports leave the enclave through the Transfer Guard with no check of content and no approval.",
                 "E": "The Records Database accepts connections only from the Task API, Worker Pool, Report Exporter and Jump Host addresses."},
             "key": ["A", "D"],
             "why": {
                 "A": "Right, a gap. A name ending can be faked, and nothing scans the file. Any file type can be renamed .pdf.",
                 "B": "Not a gap. This is a real check on a crossing.",
                 "C": "Not a gap. Checking on every request is what you want.",
                 "D": "Right, a gap. Data can leave the enclave and nothing looks at it first.",
                 "E": "Not a gap. Limiting who can connect, plus a password, is a real check."}},
            ["Q1: Find the crossing that goes out of the enclave, not into it. What does its third column say about a check?",
             "Q2: For each row, read the third column. Does it say a check, no check, or a weak check?"]),
        _item(
            "Review 2. Failure behavior",
            "The question for this review: what does each part do when something it depends on fails? Does it stop, or carry on?",
            FAILURE,
            {"q": "Which part treats a request as allowed when its check cannot run?",
             "options": {
                 "A": "Transfer Guard",
                 "B": "Task API",
                 "C": "Worker Pool",
                 "D": "Report Exporter"},
             "key": ["B"],
             "why": {
                 "A": "Wrong. The Transfer Guard holds files when the scanner is down. It fails closed.",
                 "B": "Right. When the Identity Service cannot be reached, the Task API treats the token as not revoked and carries on. It fails open.",
                 "C": "Wrong. The Worker Pool puts failed jobs back or on a failed list. It does not skip a check.",
                 "D": "Wrong. The Report Exporter waits and retries. It does not skip a step."}},
            {"q": "Which statements are gaps in the design? Mark the gaps.",
             "options": {
                 "A": "When the scanner is down, the Transfer Guard holds inbound files until the scanner is back.",
                 "B": "When the revoked list cannot be reached, the Task API accepts a token that may have been revoked.",
                 "C": "When the Log Store is out of reach, the Log Collector drops its oldest lines once full, silently.",
                 "D": "After repeated failures, a job goes on a failed list for a person to look at, and is not run again.",
                 "E": "When the Transfer Guard is not accepting reports, the Report Exporter keeps them and tries again."},
             "key": ["B", "C"],
             "why": {
                 "A": "Not a gap. Stopping when the check cannot run is the safe behavior.",
                 "B": "Right, a gap. A revoked token is one that should no longer work. While the list is out of reach, it works.",
                 "C": "Right, a gap. Log lines are lost without anyone being told, so a person reviewing logs cannot know there is a hole.",
                 "D": "Not a gap. A person is brought in rather than the failure being hidden.",
                 "E": "Not a gap. Nothing is dropped; it waits."}},
            ["Q1: Read each row for the words carries on or treats as. Those describe a part that does not stop.",
             "Q2: Ask what a person would see if the failure happened. Which failures leave no sign?"]),
        _item(
            "Review 3. Secrets",
            "The question for this review: where does each secret live, and who can read it?",
            SECRETS,
            {"q": "Which secret is read by more than one part?",
             "options": {
                 "A": "Token signing key (private)",
                 "B": "Database account password",
                 "C": "Transfer Guard certificate key",
                 "D": "Secrets Vault read records"},
             "key": ["B"],
             "why": {
                 "A": "Wrong. Only the Identity Service reads the signing key. The Task API holds a public key, which cannot sign.",
                 "B": "Right. The Task API, the Worker Pool and the Report Exporter all use one database account and read the same password.",
                 "C": "Wrong. Only the Transfer Guard service account can read it.",
                 "D": "Wrong. These are records, not a secret."}},
            {"q": "Which statements are gaps in the design? Mark the gaps.",
             "options": {
                 "A": "The Task API, Worker Pool and Report Exporter share one database account and password.",
                 "B": "The token signing key can be read only by the Identity Service, and the Task API holds only a public key.",
                 "C": "The Report Exporter outbound key is in a plain-text file the whole ops group can read.",
                 "D": "The Transfer Guard certificate key is readable only by the Transfer Guard service account.",
                 "E": "Each read from the Secrets Vault is recorded with the name of the reader."},
             "key": ["A", "C"],
             "why": {
                 "A": "Right, a gap. One account for three parts means a record of database use cannot say which part acted, and if one part is broken into, the other two share the loss.",
                 "B": "Not a gap. One reader for the most powerful key is what you want.",
                 "C": "Right, a gap. A secret in plain text, readable by a large group, is not protected by the Secrets Vault at all.",
                 "D": "Not a gap. One reader, and the key never leaves the hardware, so it cannot be copied as a file.",
                 "E": "Not a gap. Knowing who read a secret is a strength."}},
            ["Q1: Count the readers in the third column of each row.",
             "Q2: Look for a secret stored as plain text in a file."]),
        _item(
            "Review 4. Logging",
            "The question for this review: what is recorded, where does it go, and who can change it?",
            LOGGING,
            {"q": "Who can switch off the recording of an admin session on the Jump Host?",
             "options": {
                 "A": "Nobody on the platform team",
                 "B": "Only the Log Collector",
                 "C": "The admin of that session",
                 "D": "Only a Vault admin"},
             "key": ["C"],
             "why": {
                 "A": "Wrong. The other rows need a change approved outside the platform team, but the Jump Host row gives each admin a recording setting.",
                 "B": "Wrong. The Log Collector only forwards lines. The setting belongs to the admin.",
                 "C": "Right. Each admin can turn recording off for their own session. The person being watched controls the watching.",
                 "D": "Wrong. Vault admins have no part in Jump Host recording."}},
            {"q": "Which statements are gaps in the design? Mark the gaps.",
             "options": {
                 "A": "An admin can turn off recording for their own Jump Host session.",
                 "B": "Logins and failed logins are recorded, and switching that off needs a change approved outside the platform team.",
                 "C": "Members of the platform admin group can edit and delete log files in the Log Store.",
                 "D": "Reads from the Secrets Vault are recorded with the name of the reader.",
                 "E": "Files held or rejected at the Transfer Guard are recorded and sent to the Log Store."},
             "key": ["A", "C"],
             "why": {
                 "A": "Right, a gap. Admin actions are the ones most worth keeping, and the admin can stop them being kept.",
                 "B": "Not a gap. It is recorded, and switching it off needs a change approved outside the platform team. Deleting logs afterwards is a separate weakness, marked in option C.",
                 "C": "Right, a gap. The people whose actions are logged can change or erase the logs.",
                 "D": "Not a gap. It records who and what, and switching it off needs a change approved outside the platform team.",
                 "E": "Not a gap. It is recorded and sent on."}},
            ["Q1: Read the last column of the Jump Host row. Who controls the setting?",
             "Q2: Look at the last row. Where do logs end up, and who can touch them there?"]),
        _item(
            "Review 5. Access",
            "The question for this review: who has admin, and how is it controlled?",
            ACCESS,
            {"q": "Which admin path does not need the one-time code?",
             "options": {
                 "A": "Platform admin group through the Jump Host",
                 "B": "Database admins",
                 "C": "Local account tt-admin",
                 "D": "Vault admins"},
             "key": ["C"],
             "why": {
                 "A": "Wrong. The platform admin group uses a password plus a one-time code.",
                 "B": "Wrong. Database admins use a password plus one-time code through the Jump Host, and also need an approval ticket.",
                 "C": "Right. tt-admin has one shared password and no one-time code.",
                 "D": "Wrong. Vault admins use a password plus one-time code through the Jump Host. The two-person approval is an extra control, not a replacement."}},
            {"q": "Which statements are gaps in the design? Mark the gaps.",
             "options": {
                 "A": "Local account tt-admin has one shared password and no one-time code.",
                 "B": "Each database admin session needs an approval ticket that is recorded.",
                 "C": "The Worker Pool has database admin rights but only needs the task tables.",
                 "D": "Vault changes need two approvers, and no one in the platform admin group is a Vault admin.",
                 "E": "The Jump Host can be reached only from the admin network, not from users."},
             "key": ["A", "C"],
             "why": {
                 "A": "Right, a gap. A shared password cannot say which person acted, and without a code, anyone who learns it can use it.",
                 "B": "Not a gap. An approval that is recorded is a real control.",
                 "C": "Right, a gap. If the Worker Pool is broken into, the attacker gets admin rights over the whole database, not just the task tables.",
                 "D": "Not a gap. Two approvers and separate groups limit what any one person can do.",
                 "E": "Not a gap. Limiting where admin sessions can start is a real control."}},
            ["Q1: Read the third column of each row for the words one-time code.",
             "Q2: Ask whether the rights match the job, and which row has no way to tell one person from another."]),
        {
            "name": "Pick the most serious gap",
            "material": [
                {"kind": "para", "text": "You will now pick one of four gaps you found. Read each statement and weigh what it would cost if it were left open."},
            ],
            "questions": [
                {"q": "Which gap would stop you from finding out about the others?",
                 "options": {
                     "A": "Reports leave the enclave with no content check and no approval.",
                     "B": "The Task API accepts a token that may be revoked when the revoked list cannot be reached.",
                     "C": "Platform admins can edit and delete log files in the Log Store.",
                     "D": "The Task API, Worker Pool and Report Exporter share one database account."},
                 "key": ["C"],
                 "why": {
                     "A": "Serious, but you could still find out about it. While the logs can be trusted, the record of reports sent out shows what left.",
                     "B": "Real but narrow, and the logs would still show it. It matters only while the revoked list is out of reach, and only for tokens already revoked.",
                     "C": "Right. The people with the most power can change the record itself. Most other gaps are only noticed and proven through logs, so this one hides the others and cannot be found out afterwards.",
                     "D": "Real but contained, and the logs would still show it. It spreads the damage of one break-in and weakens who-did-what, but it does not by itself hide other actions or erase the record."}},
            ],
            "hints": [
                "Q1: For each gap, ask what it leaves you able to see afterwards.",
                "Q1: Ask which gaps you could still prove from the logs, and which would leave the logs themselves in doubt.",
            ],
        },
    ],
    "takeaway": "Review a design with the same five questions each time: what crosses a boundary and what checks it, what each part does when it fails, who can read each secret, who can change the logs, and who has admin and how. A gap that lets people hide what they did is the most serious, because most other gaps are only noticed and proven through the logs.",
}
