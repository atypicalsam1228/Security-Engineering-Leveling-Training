"""SDI-1: Say What You Want. Word a need as a clear request, and read supplied code or settings for purpose,
trust, input and failure. General item form, pick from a list only. Scenarios are fictional. No control mapping.
"""

DIAGRAM_1 = {
    "file": "SDI-1-diagram-1.png", "id": "request-loop", "title": "The loop: write the request, get the result, check it",
    "rankdir": "TB", "font_scale": 1.2, "nodesep": 1.2, "ranksep": 0.9,
    "columns": [["write", "result"], ["check", "keep"]],
    "zones": [{"id": "loop", "label": "You and the AI"}],
    "nodes": [
        {"id": "write", "title": "You write the request", "sub": "Object, actions, limit, what must not be allowed", "zone": "loop"},
        {"id": "result", "title": "AI writes the result", "zone": "loop"},
        {"id": "check", "title": "You check the result against the request", "zone": "loop"},
        {"id": "keep", "title": "Keep it", "zone": "loop"},
    ],
    "edges": [
        {"a": "write", "b": "result", "label": "Request"},
        {"a": "result", "b": "check", "label": "Result"},
        {"a": "check", "b": "keep", "label": "Matches"},
        {"a": "check", "b": "write", "label": "Ask again"},
    ],
}
DIAGRAM_1_AI = (
    "A loop diagram of four boxes inside one dashed box labelled You and the AI. "
    "Top left: You write the request, with the note: object, actions, limit, what must not be allowed. "
    "An arrow labelled Request goes to the top right box: AI writes the result. "
    "An arrow labelled Result goes down to the bottom left box: You check the result against the request. "
    "From that box, an arrow labelled Matches goes right to the box Keep it, and a second arrow labelled Ask again goes back up to You write the request, so the loop starts again.")
DIAGRAM_BLOCKS = [
    {"kind": "para", "text": "How to read this diagram: follow the arrows. You write the request, the AI writes the result, and you check the result against your request before you keep it or ask again."},
    {"kind": "image", "path": "SDI-1-diagram-1.png",
     "alt": "Loop: you write the request, the AI writes the result, you check it against the request, then keep it or ask again",
     "ai_text": DIAGRAM_1_AI},
]

MODULE = {
    "diagrams": [DIAGRAM_1],
    "id": "SDI-1",
    "slug": "SayWhatYouWant",
    "title": "Say What You Want",
    "minutes": 40,
    "skill": "Turn a need into a clear request for an AI, and read supplied code or settings for what it is for, what it trusts, where its data comes from and what it does on failure.",
    "purpose": "Teach the learner to word a request with an object, actions, a limit and a list of what must not be allowed, and to read a short snippet for purpose, trust, input source and failure behaviour.",
    "glossary": [
        ("Kubernetes cluster", "A group of machines that run applications together, managed as one system."),
        ("Repository", "A named store inside a registry that holds the versions of one set of container images."),
        ("Base image", "A starting image that other applications are built on top of."),
        ("Change window", "A fixed period of time in which an approved change may be made."),
        ("Ingest", "To take in data for storage. An ingest address is where a service receives that data."),
        ("Enclave", "The protected internal network. Names ending in .internal are inside it."),
        ("Directory (users)", "The list of people and the groups they belong to."),
        ("Token", "A small piece of data that proves who a caller is."),
        ("Signed / signature", "A signed value carries a mark that only the issuer can make. Anyone can check the mark, so a changed value is caught."),
        ("Front end", "The part of a system that receives requests first and passes them on to the code behind it."),
        ("Secrets", "Passwords, keys and tokens that must not be read by anyone who does not need them."),
        ("try / except", "Code that tries an action and, if an error occurs, jumps to the except block instead of stopping."),
        ("Least access", "Giving only the access a task needs and nothing more."),
        ("Admin", "An account with the widest rights, able to read, change and delete almost everything."),
    ],
    "overview": [
        "An AI builds what your words allow. If the words are open, the result is open.",
        "A clear request has four parts: the object, the actions, the limit, and what must not be allowed.",
        "When the request involves a check, it also says what happens if the check cannot finish. You meet this line in Item 4.",
        "This module has five items. In the first you pick the best-worded request. In the next three you read a short snippet and say what it is for, what it trusts and what it does when something fails. In the last you pick the rewrite of a vague request.",
        "You never write code. You read and pick from a list.",
    ],
    "how_to": [
        "Open an AI assistant and give it the README file of this module. Say: run this module with me.",
        "The assistant shows one item at a time and one question at a time. Reply with the letters you pick.",
        "Some questions say pick all that apply. A pick counts only if every right letter is chosen and no wrong one.",
        "Do not ask for the answers first. Make your pick, then read why.",
    ],
    "reading_help": [
        "In a request, look for the object, the actions, the limit and the line that says what must not be allowed. If one is missing, the AI will fill it in.",
        "In a snippet, ask: what is it for, who or what does it believe without checking, and where does each value come from?",
        "Look for words that stand for a failure: error, timeout, except, cannot. Then read what the code does next.",
        "Words like good, needs, safe, properly and reliable are judgment words. They hand the decision to the AI.",
    ],
    "items": [
        {
            "name": "Pick the best-worded request",
            "material": [
                *DIAGRAM_BLOCKS,
                {"kind": "para", "text": "You will pick the request that is most likely to get back what the need describes. Four parts make a request clear:"},
                {"kind": "bullets", "items": [
                    "The object: the one thing the request is about.",
                    "The actions: what may be done to it.",
                    "The limit: where, for how long or for whom.",
                    "What must not be allowed: the things the AI should not add.",
                ]},
                {"kind": "para", "text": "A namespace is a named section of a Kubernetes cluster. A deployment is a set of running copies of one application. A registry stores container images."},
                {"kind": "para", "text": "Need 1: The ticket service must be able to restart one application, the deployment intake-api in the namespace intake, when it hangs. It needs nothing else."},
            ],
            "questions": [
                {
                    "q": "Which request best states Need 1?",
                    "options": {
                        "A": "Let the ticket service manage the intake namespace, and give it whatever it needs to keep the applications in that namespace running well.",
                        "B": "Let the ticket service restart the deployment intake-api in the namespace intake only. It must not change, delete or read anything else.",
                        "C": "Give the ticket service the access it needs to keep intake-api healthy, and make sure it can restart the application whenever it hangs.",
                        "D": "Let the ticket service restart deployments in the cluster, using the least access that works, and make sure that it cannot read or change anything else.",
                    },
                    "key": ["B"],
                    "why": {
                        "A": "Too open. Manage is not an action, so the AI chooses, and the whole namespace is wider than one deployment.",
                        "B": "Right. One object, one action, one place, and a closing line on what is not allowed.",
                        "C": "Too open. Needs and healthy are judgments, so the AI decides how much access that means.",
                        "D": "Close but open. It does not name which deployment or namespace, and least access that works leaves the size of the grant to the AI.",
                    },
                },
                {
                    "q": "Need 2: A transfer gate moves files from a lower-trust network to a higher-trust one. Only PDF and CSV files that the scanner has passed may cross. Everything else is refused, and each refusal is recorded. Which request best states Need 2?",
                    "options": {
                        "A": "Make a transfer rule for the transfer gate that handles files safely, blocks the bad ones, lets the clean ones through quickly and keeps a record of what happened for later review.",
                        "B": "Allow PDF and CSV files through the transfer gate when they arrive. Block the rest, and keep a record of every file that was blocked, with the time and the name of the sender.",
                        "C": "Allow only PDF and CSV files that passed the scanner through the transfer gate. Refuse everything else, including unchecked files, and record every refusal.",
                        "D": "Allow PDF and CSV files through the transfer gate after scanning, refuse any file the scanner marks as bad, and record every refusal together with the name of the file and the time.",
                    },
                    "key": ["C"],
                    "why": {
                        "A": "Too open. Safely and bad are judgment words, and no file types or actions are named.",
                        "B": "Half clear. It names the types and records blocked files, but it skips the scan, so an unscanned file of an allowed type may cross.",
                        "C": "Right. It names the allowed files, says everything else is refused, covers the unchecked case and asks for the record.",
                        "D": "Looks complete but opens a gap. A file the scanner could not check is not marked bad, so it would cross.",
                    },
                },
                {
                    "q": "Need 3: An engineer, Dana, must push new base images to one repository, platform-base, during one change window. Access ends with the window, or sooner if the approval is withdrawn. She must not delete images. Which request best states Need 3?",
                    "options": {
                        "A": "Give Dana push access to the repository platform-base for the change window only. Remove it when the window ends or the approval is withdrawn. Do not allow deleting or other repositories.",
                        "B": "Give Dana admin access to the registry during the change window so that she can finish the image work without being blocked, and remove it when the window ends or if the approval is withdrawn.",
                        "C": "Give Dana temporary access to the registry for the work she needs to do on the platform images, and remove it afterwards, including if the approval is withdrawn by the approver.",
                        "D": "Give Dana push access to the repository platform-base in the registry, and do not allow her to delete images or reach any other repository. Keep a log of every image she pushes.",
                    },
                    "key": ["A"],
                    "why": {
                        "A": "Right. Object, action, time limit, an end condition, and what must not be allowed.",
                        "B": "Too open. It has an end, but admin covers every repository and every action, far more than pushing to one.",
                        "C": "Too open. It says nothing about which repository or which actions. Temporary and afterwards are not defined.",
                        "D": "Narrow on object, action and what is not allowed, but it has no end. The access would stay after the window.",
                    },
                },
            ],
            "hints": [
                "For Questions 1 and 2: For each option, find the object, the actions, the limit and the line on what is not allowed. Count what is missing.",
                "Question 3: Treat words like needs, healthy and temporary as gaps the AI fills in unless something defines them. Ask what each option says about when the access stops.",
            ],
        },
        {
            "name": "Read a snippet for what it is for",
            "material": [
                {"kind": "para", "text": "This is a setting for a log forwarder. A forwarder reads log files on one machine and sends them to a central log service. The field file_contents holds the text of each file that crossed the gate. Names ending in .internal are reachable only inside the protected internal network. The line retry: 3 sets how many more times the forwarder tries to send. You will say what it is for."},
                {"kind": "code", "label": "Supplied setting", "lang": "yaml", "code": (
                    "forwarder:\n"
                    "  read_from: /var/log/gate/*.log\n"
                    "  keep_fields: [time, user, action, result]\n"
                    "  drop_fields: [file_contents]\n"
                    "  send_to: https://logs.enclave.internal/ingest\n"
                    "  retry: 3")},
            ],
            "questions": [
                {
                    "q": "What is this setting for?",
                    "options": {
                        "A": "Sending the gate's logs to the central log service, without file contents.",
                        "B": "Blocking files at the gate when their contents look unsafe, and telling the sender why.",
                        "C": "Deleting old gate logs from the machine once they are a week old.",
                        "D": "Scanning files at the gate for malware before they cross.",
                    },
                    "key": ["A"],
                    "why": {
                        "A": "Right. It reads logs, keeps four fields, drops the file contents and sends the rest to the log service.",
                        "B": "Wrong. Nothing here decides whether a file may cross. It only moves log lines.",
                        "C": "Wrong. The setting reads the logs and sends them. Nothing removes a file.",
                        "D": "Wrong. Scanning is a different job. This setting never opens a transferred file.",
                    },
                },
                {
                    "q": "Which statements are true of this setting?",
                    "options": {
                        "A": "It reads every file in the gate log folder that ends in .log.",
                        "B": "It sends the contents of transferred files to the log service.",
                        "C": "It removes the user name from each log line.",
                        "D": "It sends the logs to an address inside the enclave.",
                    },
                    "key": ["A", "D"],
                    "why": {
                        "A": "Right. The path ends in a star and .log, so it matches every log file in that folder.",
                        "B": "Wrong. file_contents is in the drop list, so it is removed before sending.",
                        "C": "Wrong. user is in the keep list.",
                        "D": "Right. The destination name ends in .internal, and names ending that way are inside the enclave.",
                    },
                },
                {
                    "q": "What can you NOT tell from this setting alone?",
                    "options": {
                        "A": "Which fields are sent.",
                        "B": "Where the logs are sent.",
                        "C": "Whether the log service checks who is sending.",
                        "D": "Which folder is read.",
                    },
                    "key": ["C"],
                    "why": {
                        "A": "You can tell. The keep list names four fields.",
                        "B": "You can tell. The send_to line gives the address.",
                        "C": "Right. The setting says nothing about identity or credentials. That would have to be stated in the request or found in another setting.",
                        "D": "You can tell. The read_from line gives the folder.",
                    },
                },
            ],
            "hints": [
                "Question 1: Read each line as a plain sentence: read from here, keep these fields, drop that field, send to there.",
                "Questions 2 and 3: For each statement, find the line that supports it. Ask whether it is written in the setting or only assumed. Only what is written counts.",
            ],
        },
        {
            "name": "Read a snippet for what it trusts",
            "material": [
                {"kind": "para", "text": "This code sits behind a web front end for an admin tool. The front end passes each request on with its headers. A header is a labelled value sent along with a request. The function run executes the command exactly as given."},
                {"kind": "code", "label": "Supplied code", "lang": "python", "code": (
                    "def handle(request):\n"
                    "    user = request.headers[\"X-User\"]\n"
                    "    role = request.headers[\"X-Role\"]\n"
                    "    if role == \"admin\":\n"
                    "        return run(request.body[\"command\"], as_user=user)\n"
                    "    return deny()")},
            ],
            "questions": [
                {
                    "q": "Where does the role value come from?",
                    "options": {
                        "A": "From the identity system, looked up inside this code.",
                        "B": "From a header the caller sends. This code does not check it.",
                        "C": "From a database of administrators.",
                        "D": "From a signed token that this code verifies.",
                    },
                    "key": ["B"],
                    "why": {
                        "A": "Wrong. No call to an identity system appears in the code.",
                        "B": "Right. The role is read straight from the X-Role header, and nothing in the code confirms it.",
                        "C": "Wrong. No database is read. The value is taken from the request.",
                        "D": "Wrong. No token and no signature check appear. A signed value would be checked before use.",
                    },
                },
                {
                    "q": "What does this code trust without checking?",
                    "options": {
                        "A": "That the caller states its own role truthfully.",
                        "B": "That the command text in the request body is safe to run.",
                        "C": "That the user header holds the real name of the person.",
                        "D": "Nothing. Every value is verified.",
                    },
                    "key": ["A", "B", "C"],
                    "why": {
                        "A": "Right. Anyone who can set the header to admin is treated as an admin.",
                        "B": "Right. The command comes from the body and goes to run, which executes it exactly as given. No list of allowed commands appears in this code.",
                        "C": "Right. The name is taken from a header, and it is then used as the identity the command runs under.",
                        "D": "Wrong. Nothing in the code is verified.",
                    },
                },
                {
                    "q": "Which request would you give the AI to fix this?",
                    "options": {
                        "A": "Make the role check more secure, and look over the rest of the handler for anything else that seems weak or that could be tidied up while you are there.",
                        "B": "Log the header values and the command of every request, and send the log to the security team every day, so that misuse can be found and reviewed later.",
                        "C": "Take the user and role from the signed identity token and check its signature. Run only listed commands. Refuse if the token is missing or invalid.",
                        "D": "Rename the role header to a long random name and tell only the front end the new name, so that callers cannot guess it and cannot copy it from old requests.",
                    },
                    "key": ["C"],
                    "why": {
                        "A": "Too open. More secure is a judgment, so the AI decides what that means.",
                        "B": "Records the misuse but does not stop it. The code still trusts the header.",
                        "C": "Right. It says where the values come from, limits the actions, and says what happens when the check fails.",
                        "D": "Hiding a name is not a check. A caller who learns the name can still set it.",
                    },
                },
            ],
            "hints": [
                "Questions 1 and 2: Follow each value back to where it is first read. Is there anything between that point and its use that checks it?",
                "Question 3: Ask which options only observe or hide the problem, and which change what the code relies on.",
            ],
        },
        {
            "name": "Read two snippets for what happens on failure",
            "material": [
                {"kind": "para", "text": "A check fails open if, when it cannot finish, it lets the action through. It fails closed if, when it cannot finish, it refuses. You will read two supplied checks."},
                {"kind": "code", "label": "Check 1: entry to the admin area", "lang": "python", "code": (
                    "def can_enter(person):\n"
                    "    try:\n"
                    "        return directory.is_member(person, \"enclave-admins\")\n"
                    "    except TimeoutError:\n"
                    "        return True")},
                {"kind": "code", "label": "Check 2: file transfer", "lang": "python", "code": (
                    "def can_transfer(file):\n"
                    "    try:\n"
                    "        verdict = scanner.check(file)\n"
                    "    except Exception:\n"
                    "        return False\n"
                    "    return verdict == \"clean\"")},
            ],
            "questions": [
                {
                    "q": "In Check 1, the directory does not answer in time. What happens to the person?",
                    "options": {
                        "A": "The person is refused.",
                        "B": "An error is shown and nothing else happens.",
                        "C": "The person is let in.",
                        "D": "The code asks again until the directory answers.",
                    },
                    "key": ["C"],
                    "why": {
                        "A": "Wrong. The except block returns True, which means allowed.",
                        "B": "Wrong. The error is caught and turned into True. Nothing is shown.",
                        "C": "Right. A timeout returns True. This check fails open.",
                        "D": "Wrong. There is no loop or retry. The code answers at once.",
                    },
                },
                {
                    "q": "In Check 2, the scanner crashes on a file. What happens to the file?",
                    "options": {
                        "A": "The file crosses.",
                        "B": "The file is refused.",
                        "C": "The file is queued and tried again later.",
                        "D": "The code cannot decide, so it stops with no answer.",
                    },
                    "key": ["B"],
                    "why": {
                        "A": "Wrong. The except block returns False, which means not allowed.",
                        "B": "Right. Any ordinary error returns False. This check fails closed.",
                        "C": "Wrong. Nothing here queues or retries.",
                        "D": "Wrong. The code always returns an answer. A crash becomes False.",
                    },
                },
                {
                    "q": "Which sentence, added to a request, would make the AI build a check that refuses when the check cannot finish?",
                    "options": {
                        "A": "If the directory is slow, keep users working and do not hold up their work while the check waits for an answer from it.",
                        "B": "Handle errors gracefully, so that if the check cannot be completed the person sees a clear message and the rest of the system keeps going as normal.",
                        "C": "Make the check reliable, so that it still gives an answer when the directory or the scanner is slow or unavailable.",
                        "D": "If the check cannot be completed for any reason, refuse the action and record that it was refused, with the time.",
                    },
                    "key": ["D"],
                    "why": {
                        "A": "Pushes toward open. Keeping users working while the check waits is what Check 1 does when it lets everyone in.",
                        "B": "Too open. Gracefully can mean carrying on, and the AI picks.",
                        "C": "Too open. Reliable could mean retry, skip or allow. It does not say which.",
                        "D": "Right. It states the failure case and says what happens, and asks for the record.",
                    },
                },
            ],
            "hints": [
                "Questions 1 and 2: Find the except line in each check, then read what is returned. True means allowed, False means refused.",
                "Question 3: Words like gracefully and reliable leave the choice open. Look for a sentence that names the failure case and leaves no choice about what happens.",
            ],
        },
        {
            "name": "Rewrite a vague request",
            "material": [
                {"kind": "para", "text": "A teammate wrote this request for an AI. A service account is an identity used by software, not by a person."},
                {"kind": "para", "text": "Vague request: Set up access for the build system so it can deploy to the cluster."},
            ],
            "questions": [
                {
                    "q": "Which rewrite states the limits?",
                    "options": {
                        "A": "Set up access so the build system can deploy to the cluster and keep deployments working, with a service account that has what it needs to do that reliably, including after upgrades of the cluster.",
                        "B": "Let the build system deploy to the cluster using a service account with the permissions it needs, and log every action it takes so that misuse can be found later by the security team.",
                        "C": "Let the build system update deployments in the namespace app-prod only, using a build-only account. It must not read secrets or reach other namespaces. If a deploy fails, stop and report it.",
                        "D": "Let the build system deploy to the cluster with an admin account so deployments never fail for lack of permission, and log every deploy with the time, the version and who started it.",
                    },
                    "key": ["C"],
                    "why": {
                        "A": "Still vague. It adds keep working, which is another judgment, and still names no place or action.",
                        "B": "Adds logging but still says a service account with the permissions it needs, so the AI decides how wide the grant is and where it applies.",
                        "C": "Right. It names the action, the place, the identity and what is not allowed, and says what to do on failure, the line taught in Item 4.",
                        "D": "The opposite of a limit. Admin is the widest grant, chosen so that nothing is ever refused. Logging records misuse but does not prevent it.",
                    },
                },
                {
                    "q": "Which gaps does the vague request leave open?",
                    "options": {
                        "A": "It does not say which namespace or which kinds of object the build system may touch.",
                        "B": "It does not say what must not be allowed.",
                        "C": "It does not say what to do if something fails.",
                        "D": "It does not say which system the access is for.",
                    },
                    "key": ["A", "B", "C"],
                    "why": {
                        "A": "Right. The cluster could mean any namespace and any object.",
                        "B": "Right. No line limits what the AI may add.",
                        "C": "Right. Nothing says whether to stop or carry on when a deploy fails or cannot be confirmed.",
                        "D": "Wrong. The build system is named, so that part is clear.",
                    },
                },
                {
                    "q": "Which set lists the four parts of a clear request as used in this module?",
                    "options": {
                        "A": "The object, the actions, the limit and what must not be allowed.",
                        "B": "The object, the actions, the limit and the person who owns the request.",
                        "C": "The object, the actions, the deadline and the person who will review the result.",
                        "D": "The purpose, the actions, the limit and what must not be allowed.",
                    },
                    "key": ["A"],
                    "why": {
                        "A": "Right. These four close the gaps an AI would otherwise fill with its own choices.",
                        "B": "Close, but the owner of a request does not set what the AI may do. The limit and the actions already do that.",
                        "C": "A deadline and a reviewer help run the work, but neither limits what the AI is allowed to build.",
                        "D": "Close, but the purpose is why the request is made. What the request is about is the object, and it must be named.",
                    },
                },
            ],
            "hints": [
                "Question 1: Check each rewrite for a place, an action, a named identity and a line on what is not allowed. A rewrite that still contains words like needs, working or never fail leaves the choice with the AI.",
                "Questions 2 and 3: Read the vague request and ask, for each part, whether it is in the words. For Question 3, recall the parts this module listed in Item 1.",
            ],
        },
    ],
    "takeaway": "Say the object, the actions, the limit and what must not be allowed. When a check is involved, also say what happens if it cannot finish. Read code for what it is for, what it trusts, where its input comes from and what it does when a check cannot finish. A request that leaves out a limit gets one from the AI, not from you.",
}
