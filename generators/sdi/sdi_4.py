"""SDI-4: Read a System's Design. Read one supplied system as three views (data flow, trust boundaries,
failure points), then pick answers. All material is supplied, fixed text and fictional. No control mapping (D23).
"""

DATA_FLOW = {"kind": "table",
             "headers": ["Flow", "From", "To", "What moves", "Started by"],
             "rows": [
                 ["1", "Partner", "Drop Portal", "Files, sent over HTTPS", "Partner"],
                 ["2", "Scanner", "Drop Portal", "Files fetched from the Drop Portal's holding folder", "Scanner"],
                 ["3", "Scanner", "Transfer Gate", "Clean files, each with the Scanner's stamp", "Scanner"],
                 ["4", "Transfer Gate", "Records Store", "Files written into the landing folder", "Transfer Gate"],
                 ["5", "Log Forwarder", "Log Collector", "Log records from the Records Store and the Gate", "Log Forwarder"],
                 ["6", "Admin, then Jump Host", "Scanner, Transfer Gate, Records Store", "Admin sessions (commands typed by a person)", "Admin"],
             ]}

BOUNDARIES = {"kind": "table",
              "headers": ["Crossing", "From zone to zone", "What crosses", "What checks it"],
              "rows": [
                  ["X1", "Outside to Intake", "Partner files", "The Drop Portal requires a valid partner certificate."],
                  ["X2", "Intake to Records", "Clean files with the Scanner's stamp",
                   "The Transfer Gate checks that the stamp is present and valid. It does not scan the file again."],
                  ["X3", "Records to Admin", "Log records",
                   "None. The Log Collector accepts records from any address that connects to its log port."],
                  ["X4", "Admin to Intake and Records", "Admin sessions",
                   "The Jump Host asks for a password and a token. The Scanner, Gate and Records Store accept any connection "
                   "from the Jump Host's address and ask nothing more."],
              ]}

TRUST = {"kind": "table",
         "headers": ["Part", "Accepts input from", "How it decides to accept"],
         "rows": [
             ["Drop Portal", "Partners", "A valid partner certificate."],
             ["Scanner", "Files it fetches itself from the portal's holding folder, and the Jump Host",
              "It starts the connection for files, so it accepts what it fetched. It accepts any connection from the Jump Host's address, nothing else asked."],
             ["Transfer Gate", "The Scanner and the Jump Host",
              "From the Scanner: the connection comes from the Scanner's address and the file carries a valid stamp. From the Jump Host: any connection from its address, nothing else asked."],
             ["Records Store", "The Transfer Gate and the Jump Host", "Connections from either address are accepted. Nothing else is asked."],
             ["Log Collector", "Any address", "No check."],
             ["Jump Host", "Admins", "A password and a token."],
         ]}

FAILURES = {"kind": "table",
            "headers": ["Row", "What fails", "What happens in this system", "Outcome"],
            "rows": [
                ["F1", "Drop Portal is down", "No new partner files arrive. Files the Scanner already fetched keep moving.", "Stops"],
                ["F2", "Scanner is down", "Files wait in the Drop Portal's holding folder. Nothing reaches the Gate.", "Stops"],
                ["F3", "The Scanner's update of its detection data fails",
                 "The Scanner keeps scanning with the old data and raises no alert.", "Continues unprotected"],
                ["F4", "Transfer Gate is down", "Nothing crosses into the Records zone. Files wait on the Scanner side.", "Stops"],
                ["F5", "Log Collector is unreachable for a long time",
                 "The Records Store keeps accepting files. The Log Forwarder keeps records in a local buffer, "
                 "and when the buffer is full it overwrites the oldest records.", "Loses records"],
                ["F6", "Jump Host is down", "Admins cannot log in to the Scanner, Transfer Gate or Records Store. Files and logs keep flowing.", "Stops (admin access only)"],
                ["F7", "The token check used by the Jump Host is unreachable",
                 "The Jump Host accepts a password alone.", "Continues unprotected"],
            ]}

DIAGRAM_1 = {
    "file": "SDI-4-diagram-1.png", "id": "relay", "title": "Relay: parts, zones, flows and crossings",
    "rankdir": "TB", "font_scale": 1.15, "nodesep": 0.9, "ranksep": 1.1,
    "columns": [["partner"], ["scanner", "portal"], ["gate", "store", "fwd"], ["person", "jump", "coll"]],
    "zones": [
        {"id": "outside", "label": "Outside"},
        {"id": "intake", "label": "Intake"},
        {"id": "records", "label": "Records"},
        {"id": "admin", "label": "Admin"},
    ],
    "nodes": [
        {"id": "partner", "title": "Partner", "zone": "outside"},
        {"id": "portal", "title": "Drop Portal", "zone": "intake"},
        {"id": "scanner", "title": "Scanner", "zone": "intake"},
        {"id": "gate", "title": "Transfer Gate", "zone": "records"},
        {"id": "store", "title": "Records Store", "zone": "records"},
        {"id": "fwd", "title": "Log Forwarder", "zone": "records"},
        {"id": "person", "title": "Admin", "sub": "A person", "zone": "admin"},
        {"id": "jump", "title": "Jump Host", "zone": "admin"},
        {"id": "coll", "title": "Log Collector", "zone": "admin"},
    ],
    "edges": [
        {"a": "partner", "b": "portal", "n": "1", "label": "Files (X1)"},
        {"a": "scanner", "b": "portal", "n": "2", "label": "Fetches files"},
        {"a": "scanner", "b": "gate", "n": "3", "label": "Clean files (X2)"},
        {"a": "gate", "b": "store", "n": "4", "label": "Writes files"},
        {"a": "fwd", "b": "coll", "n": "5", "label": "Log records (X3)"},
        {"a": "person", "b": "jump", "n": "6", "label": "Session"},
        {"a": "jump", "b": "scanner", "n": "6", "label": "X4"},
        {"a": "jump", "b": "gate", "n": "6", "label": "X4"},
        {"a": "jump", "b": "store", "n": "6", "label": "X4"},
    ],
}
DIAGRAM_1_AI = (
    "A diagram of Relay with four zones drawn as dashed boxes: Outside, Intake, Records and Admin. "
    "Outside holds the Partner. Intake holds the Drop Portal and the Scanner. Records holds the Transfer Gate, the Records Store and the Log Forwarder. "
    "Admin holds an Admin person, the Jump Host and the Log Collector. "
    "Each arrow points from the part that starts the connection to the part it connects to, and carries the flow number from the data flow table. "
    "Flow 1: Partner to Drop Portal, files, crossing X1 (Outside to Intake). "
    "Flow 2: Scanner to Drop Portal, fetches files, inside Intake. "
    "Flow 3: Scanner to Transfer Gate, clean files, crossing X2 (Intake to Records). "
    "Flow 4: Transfer Gate to Records Store, writes files, inside Records. "
    "Flow 5: Log Forwarder to Log Collector, log records, crossing X3 (Records to Admin). "
    "Flow 6: Admin person to Jump Host, an admin session, inside Admin; then three more arrows numbered 6 from the Jump Host to the Scanner, to the Transfer Gate and to the Records Store, each crossing X4 (Admin to Intake and Records). "
    "The picture shows no checks; those are in the tables.")
DIAGRAM_BLOCKS = [
    {"kind": "para", "text": "How to read this diagram: boxes are the parts, dashed boxes are zones, and each arrow starts at the part that opens the connection and carries the flow number (and the crossing, X1 to X4, where it passes between zones). A person sits at the admin end and starts the admin sessions."},
    {"kind": "image", "path": "SDI-4-diagram-1.png",
     "alt": "Relay system diagram: parts inside the Outside, Intake, Records and Admin zones, with numbered flows 1 to 6 and crossings X1 to X4",
     "ai_text": DIAGRAM_1_AI},
]

MODULE = {
    "diagrams": [DIAGRAM_1],
    "id": "SDI-4",
    "slug": "ReadADesign",
    "title": "Read a System's Design",
    "minutes": 40,
    "skill": "Read one system three ways (data flow, trust boundaries, failure points) and answer questions a reviewer would ask.",
    "purpose": "Learn to read a system design for what it trusts, where it is weak and what happens when a part fails.",
    "overview": [
        "An AI can draw or describe a design for you. You still have to judge it. This module teaches you to read one design in three ways.",
        "The system is called Relay. It moves files from a partner into a protected records zone, and it has a log path and an admin path.",
        "You get the three views as tables. Then you pick answers to the questions a reviewer asks.",
        "You never write code. You read the tables and pick from a list.",
    ],
    "how_to": [
        "You will now open an AI assistant and give it the README file of this module. Say: run this module with me.",
        "The assistant shows one item at a time. Reply with the letters you pick.",
        "Do not ask it for the answers first. Make your pick, then read why.",
    ],
    "glossary": [
        ("stamp", "A mark the Scanner adds to a file it found clean."),
        ("landing folder", "The folder in the Records Store where the Gate writes files."),
        ("holding folder", "The folder in the Drop Portal where partner files wait for the Scanner to fetch them."),
        ("buffer", "A temporary store on the Log Forwarder that holds log records until they can be sent."),
        ("log port", "The network entry point on the Log Collector that receives log records."),
        ("token", "A second login proof, such as a code from a device, used with a password."),
        ("certificate", "A digital ID that proves who a partner is."),
        ("malware", "Software built to cause harm."),
        ("address", "The network identity a connection comes from."),
        ("Jump Host", "The one machine admins log in to first, to reach the inside parts."),
    ],
    "reading_help": [
        "Data flow: for each line, note who starts the connection. The part that starts it decides what it will accept.",
        "Trust boundaries: look for the check at each crossing, and for the words none, any and nothing more.",
        "Failure points: for each failure, decide if the part stops, carries on with a weaker check, or carries on and loses records.",
        "A part that is trusted without a check is where an attacker looks first.",
    ],
    "items": [
        {
            "name": "View 1: Data flow",
            "material": [
                {"kind": "para", "text": "Relay has these parts. Drop Portal receives files from partners. "
                 "Scanner checks files for malware. Transfer Gate moves files into the Records zone. "
                 "Records Store keeps them. Log Forwarder sends logs out. Log Collector keeps the logs. "
                 "Jump Host is the only way for admins to reach the inside parts."},
                *DIAGRAM_BLOCKS,
                {"kind": "para", "text": "This table shows what talks to what."},
                DATA_FLOW,
            ],
            "questions": [
                {"q": "A partner sends a file and it ends up in the Records Store. Which path does it take?",
                 "options": {
                     "A": "Partner, Drop Portal, Transfer Gate, Records Store",
                     "B": "Partner, Drop Portal, Scanner, Transfer Gate, Records Store",
                     "C": "Partner, Drop Portal, Scanner, Records Store",
                     "D": "Partner, Drop Portal, Scanner, Jump Host, Transfer Gate, Records Store"},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. This skips the Scanner. Flows 2 and 3 show the Gate only receives from the Scanner.",
                     "B": "Right. Flow 1 brings the file to the portal, flow 2 and 3 carry it through the Scanner to the Gate, and flow 4 writes it to the store.",
                     "C": "Wrong. The Scanner passes files to the Gate (flow 3). Only the Gate writes to the Records Store (flow 4).",
                     "D": "Wrong. The Jump Host carries admin sessions (flow 6), not files."}},
                {"q": "In flow 5 (logs), which part starts the connection?",
                 "options": {
                     "A": "The Log Collector, which receives the records",
                     "B": "The Log Forwarder",
                     "C": "The Records Store, where records come from",
                     "D": "The Jump Host, which carries admin sessions"},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. The table says the Log Forwarder starts flow 5. The Collector only receives.",
                     "B": "Right. The Forwarder reaches out to the Collector. The Collector only receives.",
                     "C": "Wrong. The Records Store is where some of the logs come from. The Forwarder collects and sends them.",
                     "D": "Wrong. The Jump Host is used for admin sessions (flow 6), not for logs."}},
            ],
            "hints": [
                "Question 1: Read the From and To columns in order, one flow at a time, and follow the file.",
                "Question 2: Read the Started by column for flow 5.",
            ],
        },
        {
            "name": "View 1 again: Who can reach what",
            "material": [
                {"kind": "para", "text": "Use the data flow table above, especially flow 6."},
            ],
            "questions": [
                {"q": "Which parts can an admin reach through the Jump Host?",
                 "options": {
                     "A": "Scanner",
                     "B": "Transfer Gate",
                     "C": "Records Store",
                     "D": "Drop Portal, the entry point for files"},
                 "key": ["A", "B", "C"],
                 "why": {
                     "A": "Right. Flow 6 lists the Scanner.",
                     "B": "Right. Flow 6 lists the Transfer Gate.",
                     "C": "Right. Flow 6 lists the Records Store.",
                     "D": "Wrong. The Drop Portal is not in flow 6."}},
                {"q": "Which flow is the only one that starts from a person typing commands?",
                 "options": {
                     "A": "Flow 1, Partner to Drop Portal",
                     "B": "Flow 3, Scanner to Transfer Gate",
                     "C": "Flow 5, Log Forwarder to Log Collector",
                     "D": "Flow 6, Admin then Jump Host"},
                 "key": ["D"],
                 "why": {
                     "A": "Wrong. Flow 1 is a partner's system sending files; no one types commands to a part.",
                     "B": "Wrong. Flow 3 is started by the Scanner, a program.",
                     "C": "Wrong. Flow 5 is started by the Log Forwarder, a program.",
                     "D": "Right. The table shows flow 6 as admin sessions, commands typed by a person, started by Admin. The other flows are started by a partner or by a part."}},
            ],
            "hints": [
                "Question 1: Find the row about admins and read its To column.",
                "Question 2: Read the What moves column for each flow and compare who starts it.",
            ],
        },
        {
            "name": "View 2: Trust boundaries",
            "material": [
                {"kind": "para", "text": "A zone is a group of parts treated as one level of trust. A boundary is where data moves from one zone to another. "
                 "Relay has four zones. This list says which part is in which zone."},
                {"kind": "bullets", "items": [
                    "Outside: the Partner",
                    "Intake: Drop Portal, Scanner",
                    "Records: Transfer Gate, Records Store, Log Forwarder",
                    "Admin: Jump Host, Log Collector"]},
                {"kind": "para", "text": "This table shows what crosses each boundary and what checks it."},
                BOUNDARIES,
            ],
            "questions": [
                {"q": "Which crossing's entry says None?",
                 "options": {"A": "X1, Outside to Intake", "B": "X2, Intake to Records", "C": "X3, Records to Admin", "D": "X4, Admin to Intake and Records"},
                 "key": ["C"],
                 "why": {
                     "A": "Wrong. X1 has a check: the partner certificate at the portal.",
                     "B": "Wrong. X2 has a check: the Gate verifies the Scanner's stamp. The check is narrow, but it exists.",
                     "C": "Right. X3 says None. The Collector accepts records from any address that connects, so anyone who can reach it can add records.",
                     "D": "Wrong. X4 has a check at the Jump Host: a password and a token. Its entry does not say None."}},
                {"q": "What crosses from the Intake zone into the Records zone?",
                 "options": {
                     "A": "Partner files straight from the Drop Portal",
                     "B": "Clean files with the Scanner's stamp",
                     "C": "Log records",
                     "D": "Admin sessions"},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. Files from the portal go to the Scanner first, so they never cross on their own.",
                     "B": "Right. X2 is the Intake to Records crossing, and it carries clean files with the stamp.",
                     "C": "Wrong. Log records go from Records toward the Admin zone (X3).",
                     "D": "Wrong. Admin sessions cross at X4, from Admin into Intake and Records. They do not go from Intake to Records."}},
            ],
            "hints": [
                "Question 1: Read the What checks it column of every row and compare them.",
                "Question 2: Use the zone list to match the From zone and To zone to a crossing before you read what crosses.",
            ],
        },
        {
            "name": "View 2 again: What each part trusts",
            "material": [
                {"kind": "para", "text": "To trust a part is to accept its input without checking it yourself. This table shows what each part accepts and how it decides."},
                TRUST,
            ],
            "questions": [
                {"q": "What does the Transfer Gate rely on when it lets a file into the Records zone?",
                 "options": {
                     "A": "That the Records Store scans each file again",
                     "B": "That the partner has a valid certificate",
                     "C": "That the Scanner scanned it, as the stamp shows",
                     "D": "That the Log Collector has already logged the file first"},
                 "key": ["C"],
                 "why": {
                     "A": "Wrong. Nothing in the table says the Records Store scans anything.",
                     "B": "Wrong. The certificate is checked at the portal, not by the Gate.",
                     "C": "Right. The Gate does not scan. It relies on a valid stamp as proof that the Scanner did its job.",
                     "D": "Wrong. The Gate does not depend on the Collector."}},
                {"q": "The Records Store accepts connections from the Gate and from the Jump Host. What does it trust about the Jump Host's address?",
                 "options": {
                     "A": "That the Log Collector will block any bad connections",
                     "B": "That the Jump Host already identified the caller",
                     "C": "That every admin holds the partner certificate",
                     "D": "Nothing. It checks each connection by itself"},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. The Collector only receives logs and blocks nothing.",
                     "B": "Right. The Store asks nothing more of the Jump Host's address, so it relies on the login done there.",
                     "C": "Wrong. Partner certificates are used at the portal only.",
                     "D": "Wrong. The table says the Store accepts connections from either address and asks nothing else."}},
            ],
            "hints": [
                "Question 1: Ask what the Gate does not do itself, and who it relies on for that.",
                "Question 2: Read the How it decides column for the Records Store.",
            ],
        },
        {
            "name": "View 3: Failure points",
            "material": [
                {"kind": "para", "text": "A system can fail in three ways. It stops. It carries on with a weaker check (continues unprotected). "
                 "Or it carries on and loses records. This table says what happens in Relay when each part fails."},
                FAILURES,
            ],
            "questions": [
                {"q": "Which failure leaves the Scanner running but its check weaker than intended?",
                 "options": {
                     "A": "F2, the Scanner is down and no files move",
                     "B": "F3, the Scanner's detection data update fails",
                     "C": "F4, the Transfer Gate is down and nothing crosses",
                     "D": "F6, the Jump Host is down and admins cannot log in"},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. When the Scanner is down, files wait. The check is not weakened, it simply does not run, and nothing passes.",
                     "B": "Right. The Scanner keeps stamping files as clean using old data and says nothing. The Gate cannot tell.",
                     "C": "Wrong. When the Gate is down, nothing crosses. That is stopping, not weakening.",
                     "D": "Wrong. When the Jump Host is down, admins cannot log in. That is stopping."}},
                {"q": "The Log Collector is unreachable for a long time. Which result is true?",
                 "options": {
                     "A": "Files stop reaching the Records Store, and logs wait until it returns",
                     "B": "The Scanner stops scanning until the logs are sent to the Collector",
                     "C": "Files keep flowing, but the oldest log records are lost",
                     "D": "Admins cannot log in to any inside part until the Collector returns"},
                 "key": ["C"],
                 "why": {
                     "A": "Wrong. Row F5 says the Records Store keeps accepting files.",
                     "B": "Wrong. The Scanner does not depend on the Collector in the table.",
                     "C": "Right. Work carries on, but when the Forwarder's buffer fills it overwrites the oldest records. Evidence is lost without anyone being stopped.",
                     "D": "Wrong. Admin login depends on the Jump Host, not the Collector."}},
                {"q": "Which failures let a part keep running with a weaker check?",
                 "options": {
                     "A": "F3, the detection data update fails",
                     "B": "F5, the Collector is unreachable for a long time",
                     "C": "F7, the token check is unreachable",
                     "D": "F4, the Transfer Gate is down and nothing crosses"},
                 "key": ["A", "C"],
                 "why": {
                     "A": "Right. The Scanner carries on with old data.",
                     "B": "Wrong. The Forwarder keeps running and no check on a file or a login is weakened.",
                     "C": "Right. The Jump Host falls back to a password alone, so the second login check is gone.",
                     "D": "Wrong. This one stops the flow of files."}},
            ],
            "hints": [
                "Question 1: Look for the row where the part keeps running but something it relies on is stale.",
                "Question 2: Find the Log Collector row and read what happens to each part it names.",
                "Question 3: For each row, ask whether the part still runs, and whether anything is missing from what it checks.",
            ],
        },
        {
            "name": "Where would an attacker go first?",
            "material": [
                {"kind": "para", "text": "Use all the tables above."},
            ],
            "questions": [
                {"q": "The attacker cannot log in to the Jump Host. Which part, if the attacker controls it, lets a malicious file get past the Gate?",
                 "options": {
                     "A": "Drop Portal, because every file passes through it",
                     "B": "Scanner, because it gives the stamp",
                     "C": "Log Collector, because it has no check",
                     "D": "Log Forwarder, because it sits in the Records zone"},
                 "key": ["B"],
                 "why": {
                     "A": "Wrong. Files from the portal still meet the Scanner and the Gate. Controlling the portal alone does not get a file past them.",
                     "B": "Right. The Gate relies on the stamp as proof of scanning, so whoever controls the Scanner controls what gets stamped.",
                     "C": "Wrong. The Collector has no check, but it does not carry files into the Records Store.",
                     "D": "Wrong. The Forwarder sends logs out. It does not write files into the Store."}},
                {"q": "The attacker manages to send traffic from the Jump Host's address. Which fact about that address does the most for the attacker?",
                 "options": {
                     "A": "It holds the certificates for every partner account",
                     "B": "The Jump Host asks for a password and a token",
                     "C": "It sits in the Outside zone, closest to the partners",
                     "D": "Three parts accept it with no other check"},
                 "key": ["D"],
                 "why": {
                     "A": "Wrong. The table gives certificates to the portal, not the Jump Host.",
                     "B": "Wrong. That check applies to people logging in to the Jump Host. Traffic sent from its address does not go through it, so it gives the attacker nothing.",
                     "C": "Wrong. The Jump Host is in the Admin zone.",
                     "D": "Right. One address gives access to the Scanner, Gate and Records Store, and none of them asks again."}},
            ],
            "hints": [
                "Question 1: Read the Transfer Gate row in the trust table and the What checks it entry for X2.",
                "Question 2: Read the X4 row and the Accepts input from column, and see which parts name the Jump Host.",
            ],
        },
        {
            "name": "What stops working if this part fails?",
            "material": [
                {"kind": "para", "text": "Use the failure table and the data flow table above."},
            ],
            "questions": [
                {"q": "The Jump Host fails. What stops working?",
                 "options": {
                     "A": "Admins logging in to the Scanner",
                     "B": "Admins logging in to the Gate",
                     "C": "Files flowing to the Records Store",
                     "D": "Logs flowing to the Collector"},
                 "key": ["A", "B"],
                 "why": {
                     "A": "Right. Admin sessions to the Scanner go through the Jump Host (flow 6).",
                     "B": "Right. Admin sessions to the Gate go through the Jump Host (flow 6).",
                     "C": "Wrong. Row F6 says files and logs keep flowing.",
                     "D": "Wrong. Row F6 says logs keep flowing."}},
                {"q": "The Scanner is down. Which statement is true?",
                 "options": {
                     "A": "Files still reach the Records Store without being scanned",
                     "B": "Logs stop reaching the Collector until scanned files resume",
                     "C": "Files wait in the holding folder; none reach the Gate",
                     "D": "Admins can no longer log in to the Jump Host itself"},
                 "key": ["C"],
                 "why": {
                     "A": "Wrong. The Gate needs the Scanner's stamp, so no unstamped file crosses.",
                     "B": "Wrong. The log path does not depend on the Scanner.",
                     "C": "Right. Row F2 says files wait and nothing reaches the Gate.",
                     "D": "Wrong. Admin login depends on the Jump Host, which is not the Scanner."}},
            ],
            "hints": [
                "Question 1: For each option, ask which flow it needs.",
                "Question 2: Check whether the flow in each option passes through the Scanner.",
            ],
        },
    ],
    "takeaway": "Read a design as three views. Follow the data to see who talks to whom. Look at each crossing for who checks it and what is trusted without a check. Walk each failure and ask whether the part stops, carries on weaker, or loses records.",
}
