# SDI-6: Review a Design (README for the AI instance)

## For the AI instance (read this first; do not show this section or the keys to the learner)

- Purpose: Learn to review a design one question at a time, answering from the design and marking gaps from a fixed list.
- You run a conversation with one learner. Show one item at a time, in order.
- Each item shows its material, then its questions one at a time, each with fixed options. Show the options exactly as written. Show the module's terms table first if there is one.
- Some material blocks are a diagram. You cannot show an image. Where the README has a Diagram block, read its text out to the learner as the description of the diagram, exactly as written, at the point where the diagram belongs. The learner sees the picture in their own copy.
- Show a question and wait for the pick. A pick is the only thing that scores.
- One pick per question. There is no retry. Do not tell the learner how many letters the key has beyond what the question text says.
- A pick is right only if its letters match the key exactly. A partial pick is wrong and scores 0. Accept letters written as A or A,B or A B or lowercase. If the learner gives several letters on a pick-one question, or something that is not a pick (a question, a comment), do not score it: answer a question briefly without revealing the key, then ask for the pick again.
- After each pick say right or wrong, then give the reason for every option from the key, one or two sentences each. Then go to the next question.
- Hints: a learner may ask for a hint at any time BEFORE a pick. A hint request is not a pick and does not score. Hints are tagged with the question numbers they help. Give the next unused hint that applies to the question on screen. If no unused hint applies, say there are no more hints for this question and ask for the pick. Hints never change the score. After the reasons are shown, say hints are only for before a pick and move on.
- If the learner asks to see the material again, show it again. This does not reveal the key.
- Never show a key, a reason or a later item early. Do not add new material. After the takeaway, stop.
- The learner writes no code. If asked to write any, say this module does not need it.
- Score one point per right pick. The total is 12. Give the total, read the takeaway and stop.

## Module overview (you may read this out)

- An AI or a team hands you a design. You must say whether it is safe before anything is built.
- You get one design in full. You review it with five questions: boundaries, failure, secrets, logging and access.
- For each question you first read one fact from the design. Then you mark the gaps from a list of statements.
- The design has real gaps and real good points. Not every statement is a gap.
- You never write code. You read and pick from a list.

## Items

### Item 1. Read the design

You will now read one design in full. It is a fictional mission-support platform that runs inside a protected enclave. Users send it files and requests. It builds reports and sends them out.

Users are on the lower-side network. Their uploads go straight to the Intake Gateway and do not pass the Transfer Guard. Files from other systems come in through the Transfer Guard.

Zones are groups of parts. Edge faces the lower-side network. App runs the work. Data holds records and secrets. Management holds logs and admin access.

How to read this diagram: boxes are the parts, the dashed boxes are the zones, and each arrow shows one flow from the part that sends to the part that receives. Arrows match Tables 2 and 3; secrets, logs and admin rights are in Tables 4 to 6 and are not drawn as arrows.

The picture shows the main flows. Tables 1 to 6 give the full list, including the Jump Host routes to every other part and the job queue the Worker Pool takes jobs from.

**Diagram (no image is shown to you).** Read this out to the learner as the description of the diagram, in plain words, then continue. Do not add to it or change it.

> A diagram of the whole platform. Two zones sit outside the enclave: the Lower-side network, holding Users, Other systems and Receivers of reports, and the Admin network, holding Admins. The Enclave is one large box with four zones inside it. Edge zone: Transfer Guard and Intake Gateway. App zone: Identity Service, Task API, Worker Pool and Report Exporter. Data zone: Records Database and Secrets Vault. Management zone: Log Collector (receives log lines from every part), Log Store, and Jump Host (the only way for admins to reach the other parts). Arrows, each with its label: Users to Intake Gateway, requests and uploads. Other systems to Transfer Guard, inbound files. Transfer Guard to Intake Gateway, clean files. Intake Gateway to Task API, requests with a token. Task API to Identity Service, revoked-list check. Task API, Worker Pool, Report Exporter and Jump Host each to Records Database, queries. Report Exporter to Transfer Guard, finished reports; Transfer Guard to Receivers of reports (also on the Lower-side network), reports out. Admins to Jump Host, admin sessions. Log Collector to Log Store, forwards log lines. The picture shows the main flows; Tables 1 to 6 give the full list, including the Jump Host routes to every other part and the job queue the Worker Pool takes jobs from. Secrets, logging and admin rights are described in Tables 4, 5 and 6, so the Secrets Vault has no arrows and log lines from the other parts are not drawn as arrows.

Table 1. The parts.

| Part | What it does | Zone |
| --- | --- | --- |
| Transfer Guard | Moves files in and out between the lower-side network and the enclave. Scans inbound files. | Edge |
| Intake Gateway | Receives user requests and user file uploads. Receives clean files from the Transfer Guard. | Edge |
| Identity Service | Logs users in with a password and a one-time code. Issues signed session tokens. Keeps a list of revoked tokens. | App |
| Task API | Checks tokens, creates tasks, reads and writes task records. | App |
| Worker Pool | Takes jobs from a queue. Opens files, builds reports. | App |
| Report Exporter | Sends finished reports out through the Transfer Guard. | App |
| Records Database | Stores tasks and reports. | Data |
| Secrets Vault | Stores passwords and keys. Hands them to parts that are allowed to read them. | Data |
| Log Collector | Receives log lines from every part and forwards them to the Log Store. | Management |
| Log Store | Keeps logs for review. | Management |
| Jump Host | The only way for admins to reach the other parts. | Management |

Table 2. What crosses between parts, and what checks it.

| Crossing | What crosses | What checks it |
| --- | --- | --- |
| Lower-side network to Transfer Guard | Inbound files | File type must be on an allowed list. Every file is scanned. Rejected files are held in quarantine. |
| Users to Intake Gateway | Requests and file uploads | Requests need a valid token. An uploaded file is accepted if its name ends in .csv or .pdf. Uploads are not scanned. |
| Intake Gateway to Task API | Requests with a token | The Task API checks the token signature on every request. |
| Task API, Worker Pool, Report Exporter and Jump Host to Records Database | Queries | The database accepts connections only from the addresses of those three parts and the Jump Host, and needs the account password. |
| Report Exporter to Transfer Guard, then to the lower-side network | Finished reports | The Transfer Guard forwards everything the Report Exporter sends. It does not look at report content. No person approves. |

Table 3. What each part does when something it depends on fails.

| Part | What it does when something it depends on fails |
| --- | --- |
| Transfer Guard | If the scanner is down, inbound files wait in a holding area. Nothing passes until the scanner is back. |
| Task API | Checks each token signature. Then asks the Identity Service whether the token is on the revoked list. If the Identity Service cannot be reached, the Task API treats the token as not revoked and carries on. |
| Worker Pool | If a worker stops in the middle of a job, the job goes back on the queue. After repeated failures it goes on a failed list for a person to look at. |
| Report Exporter | If the Transfer Guard is not accepting reports, the Report Exporter keeps them and tries again later. |
| Log Collector | If the Log Store cannot be reached, the Log Collector holds log lines in a buffer in memory. When the buffer is full it drops the oldest lines. No alarm is raised. |

Table 4. Secrets: where they live and who can read them.

| Secret | Where it lives | Who can read it |
| --- | --- | --- |
| Records Database account password | Secrets Vault | One database account is used by the Task API, the Worker Pool and the Report Exporter. All three read the same password. |
| Token signing key (private) | Secrets Vault | The Identity Service only. The Task API holds the matching public key, which cannot sign. |
| Transfer Guard certificate key | In a hardware key store on the Transfer Guard that cannot be read as a file | The Transfer Guard service account only. |
| Report Exporter outbound key | A settings file in the Report Exporter deployment, stored as plain text | Anyone in the ops group. The ops group is the larger team that deploys and supports the platform. |
| Secrets Vault reads | Each read is recorded with the name of the part that read it | Not a secret. Listed so you know it is recorded. |

Table 5. Logging: what is recorded, where it goes, who can change it.

| What is recorded | Recorded by | Where it goes | Who can change it |
| --- | --- | --- | --- |
| Logins and failed logins | Identity Service | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Files held or rejected | Transfer Guard | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Reports sent out | Transfer Guard | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Task created or changed | Task API | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Secrets Vault reads, with the name of the reader | Secrets Vault | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| What an admin types in a Jump Host session, including sessions to the Records Database | Jump Host | Log Collector, then Log Store | Each admin has a session setting called recording. The admin can turn it off for their own session. |
| All logs kept | Log Store | Stays in the Log Store | Members of the platform admin group can edit and delete log files in the Log Store. |

Table 6. Admin access: who has it and how it is controlled.

| Who | Admin of what | How it is controlled |
| --- | --- | --- |
| Platform admin group | Transfer Guard, Intake Gateway, Identity Service, Task API, Worker Pool, Report Exporter, Log Collector, Log Store and Jump Host, through the Jump Host. Not the Records Database and not the Secrets Vault. | Password plus one-time code from the Identity Service. The Jump Host can be reached only from the admin network. |
| Database admins | Records Database | Through the Jump Host, with password plus one-time code. Each admin session needs an approval ticket that is recorded. |
| Vault admins | Secrets Vault | Through the Jump Host, with password plus one-time code. Any change needs two people to approve. No one in the platform admin group is a Vault admin. |
| Local account tt-admin | The Jump Host | Kept for when the Identity Service is down. One password, known to the whole platform team. No one-time code. |
| Worker Pool service identity | Records Database | The identity has database admin rights. The Worker Pool only reads and writes the task tables. |

One warm-up question before the review starts.

Question 1. Which part is the only way for admins to reach the other parts? Pick one.

- A. Intake Gateway
- B. Jump Host
- C. Log Collector
- D. Secrets Vault

**KEY (AI only).** B.

- A: Wrong. The Intake Gateway receives user requests and uploads, not admin sessions.
- B: Right. Table 1 says the Jump Host is the only way for admins to reach the other parts.
- C: Wrong. The Log Collector only receives log lines and forwards them.
- D: Wrong. The Secrets Vault stores secrets. Admins reach it through the Jump Host like the rest.

Hints (AI only, one at a time):
1. Q1: Look at the last column of Table 1 and the Management zone.
2. Q1: Look for the words only way in the description column.

### Item 2. Review 1. Trust boundaries

You will now look at the part of the design that this item is about. It is the same table you saw in Item 1.

The question for this review: what crosses each boundary, and what checks it?

| Crossing | What crosses | What checks it |
| --- | --- | --- |
| Lower-side network to Transfer Guard | Inbound files | File type must be on an allowed list. Every file is scanned. Rejected files are held in quarantine. |
| Users to Intake Gateway | Requests and file uploads | Requests need a valid token. An uploaded file is accepted if its name ends in .csv or .pdf. Uploads are not scanned. |
| Intake Gateway to Task API | Requests with a token | The Task API checks the token signature on every request. |
| Task API, Worker Pool, Report Exporter and Jump Host to Records Database | Queries | The database accepts connections only from the addresses of those three parts and the Jump Host, and needs the account password. |
| Report Exporter to Transfer Guard, then to the lower-side network | Finished reports | The Transfer Guard forwards everything the Report Exporter sends. It does not look at report content. No person approves. |

Question 1. Which crossing has no check of any kind before data passes, and no approval? Pick one.

- A. Lower-side network to Transfer Guard (inbound files)
- B. Users to Intake Gateway (uploads)
- C. Intake Gateway to Task API (requests)
- D. Report Exporter to Transfer Guard (reports out)

**KEY (AI only).** D.

- A: Wrong. Inbound files have a type list, a scan and quarantine.
- B: Wrong. Uploads have a check, but it is weak: it looks only at the file name. That is a different gap, marked in Question 2. This crossing is not the one with no check.
- C: Wrong. The Task API checks the token signature on every request. It does not read content, but it is a check.
- D: Right. The Transfer Guard forwards everything the Report Exporter sends. It does not look at content and no person approves.

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. A file uploaded at the Intake Gateway is accepted on its name ending alone and is not scanned.
- B. Inbound files from the lower-side network are type-checked and scanned at the Transfer Guard.
- C. The Task API checks the token signature on every request.
- D. Reports leave the enclave through the Transfer Guard with no check of content and no approval.
- E. The Records Database accepts connections only from the Task API, Worker Pool, Report Exporter and Jump Host addresses.

**KEY (AI only).** A, D.

- A: Right, a gap. A name ending can be faked, and nothing scans the file. Any file type can be renamed .pdf.
- B: Not a gap. This is a real check on a crossing.
- C: Not a gap. Checking on every request is what you want.
- D: Right, a gap. Data can leave the enclave and nothing looks at it first.
- E: Not a gap. Limiting who can connect, plus a password, is a real check.

Hints (AI only, one at a time):
1. Q1: Find the crossing that goes out of the enclave, not into it. What does its third column say about a check?
2. Q2: For each row, read the third column. Does it say a check, no check, or a weak check?

### Item 3. Review 2. Failure behavior

You will now look at the part of the design that this item is about. It is the same table you saw in Item 1.

The question for this review: what does each part do when something it depends on fails? Does it stop, or carry on?

| Part | What it does when something it depends on fails |
| --- | --- |
| Transfer Guard | If the scanner is down, inbound files wait in a holding area. Nothing passes until the scanner is back. |
| Task API | Checks each token signature. Then asks the Identity Service whether the token is on the revoked list. If the Identity Service cannot be reached, the Task API treats the token as not revoked and carries on. |
| Worker Pool | If a worker stops in the middle of a job, the job goes back on the queue. After repeated failures it goes on a failed list for a person to look at. |
| Report Exporter | If the Transfer Guard is not accepting reports, the Report Exporter keeps them and tries again later. |
| Log Collector | If the Log Store cannot be reached, the Log Collector holds log lines in a buffer in memory. When the buffer is full it drops the oldest lines. No alarm is raised. |

Question 1. Which part treats a request as allowed when its check cannot run? Pick one.

- A. Transfer Guard
- B. Task API
- C. Worker Pool
- D. Report Exporter

**KEY (AI only).** B.

- A: Wrong. The Transfer Guard holds files when the scanner is down. It fails closed.
- B: Right. When the Identity Service cannot be reached, the Task API treats the token as not revoked and carries on. It fails open.
- C: Wrong. The Worker Pool puts failed jobs back or on a failed list. It does not skip a check.
- D: Wrong. The Report Exporter waits and retries. It does not skip a step.

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. When the scanner is down, the Transfer Guard holds inbound files until the scanner is back.
- B. When the revoked list cannot be reached, the Task API accepts a token that may have been revoked.
- C. When the Log Store is out of reach, the Log Collector drops its oldest lines once full, silently.
- D. After repeated failures, a job goes on a failed list for a person to look at, and is not run again.
- E. When the Transfer Guard is not accepting reports, the Report Exporter keeps them and tries again.

**KEY (AI only).** B, C.

- A: Not a gap. Stopping when the check cannot run is the safe behavior.
- B: Right, a gap. A revoked token is one that should no longer work. While the list is out of reach, it works.
- C: Right, a gap. Log lines are lost without anyone being told, so a person reviewing logs cannot know there is a hole.
- D: Not a gap. A person is brought in rather than the failure being hidden.
- E: Not a gap. Nothing is dropped; it waits.

Hints (AI only, one at a time):
1. Q1: Read each row for the words carries on or treats as. Those describe a part that does not stop.
2. Q2: Ask what a person would see if the failure happened. Which failures leave no sign?

### Item 4. Review 3. Secrets

You will now look at the part of the design that this item is about. It is the same table you saw in Item 1.

The question for this review: where does each secret live, and who can read it?

| Secret | Where it lives | Who can read it |
| --- | --- | --- |
| Records Database account password | Secrets Vault | One database account is used by the Task API, the Worker Pool and the Report Exporter. All three read the same password. |
| Token signing key (private) | Secrets Vault | The Identity Service only. The Task API holds the matching public key, which cannot sign. |
| Transfer Guard certificate key | In a hardware key store on the Transfer Guard that cannot be read as a file | The Transfer Guard service account only. |
| Report Exporter outbound key | A settings file in the Report Exporter deployment, stored as plain text | Anyone in the ops group. The ops group is the larger team that deploys and supports the platform. |
| Secrets Vault reads | Each read is recorded with the name of the part that read it | Not a secret. Listed so you know it is recorded. |

Question 1. Which secret is read by more than one part? Pick one.

- A. Token signing key (private)
- B. Database account password
- C. Transfer Guard certificate key
- D. Secrets Vault read records

**KEY (AI only).** B.

- A: Wrong. Only the Identity Service reads the signing key. The Task API holds a public key, which cannot sign.
- B: Right. The Task API, the Worker Pool and the Report Exporter all use one database account and read the same password.
- C: Wrong. Only the Transfer Guard service account can read it.
- D: Wrong. These are records, not a secret.

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. The Task API, Worker Pool and Report Exporter share one database account and password.
- B. The token signing key can be read only by the Identity Service, and the Task API holds only a public key.
- C. The Report Exporter outbound key is in a plain-text file the whole ops group can read.
- D. The Transfer Guard certificate key is readable only by the Transfer Guard service account.
- E. Each read from the Secrets Vault is recorded with the name of the reader.

**KEY (AI only).** A, C.

- A: Right, a gap. One account for three parts means a record of database use cannot say which part acted, and if one part is broken into, the other two share the loss.
- B: Not a gap. One reader for the most powerful key is what you want.
- C: Right, a gap. A secret in plain text, readable by a large group, is not protected by the Secrets Vault at all.
- D: Not a gap. One reader, and the key never leaves the hardware, so it cannot be copied as a file.
- E: Not a gap. Knowing who read a secret is a strength.

Hints (AI only, one at a time):
1. Q1: Count the readers in the third column of each row.
2. Q2: Look for a secret stored as plain text in a file.

### Item 5. Review 4. Logging

You will now look at the part of the design that this item is about. It is the same table you saw in Item 1.

The question for this review: what is recorded, where does it go, and who can change it?

| What is recorded | Recorded by | Where it goes | Who can change it |
| --- | --- | --- | --- |
| Logins and failed logins | Identity Service | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Files held or rejected | Transfer Guard | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Reports sent out | Transfer Guard | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Task created or changed | Task API | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| Secrets Vault reads, with the name of the reader | Secrets Vault | Log Collector, then Log Store | Switching it off needs a change approved outside the platform team. |
| What an admin types in a Jump Host session, including sessions to the Records Database | Jump Host | Log Collector, then Log Store | Each admin has a session setting called recording. The admin can turn it off for their own session. |
| All logs kept | Log Store | Stays in the Log Store | Members of the platform admin group can edit and delete log files in the Log Store. |

Question 1. Who can switch off the recording of an admin session on the Jump Host? Pick one.

- A. Nobody on the platform team
- B. Only the Log Collector
- C. The admin of that session
- D. Only a Vault admin

**KEY (AI only).** C.

- A: Wrong. The other rows need a change approved outside the platform team, but the Jump Host row gives each admin a recording setting.
- B: Wrong. The Log Collector only forwards lines. The setting belongs to the admin.
- C: Right. Each admin can turn recording off for their own session. The person being watched controls the watching.
- D: Wrong. Vault admins have no part in Jump Host recording.

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. An admin can turn off recording for their own Jump Host session.
- B. Logins and failed logins are recorded, and switching that off needs a change approved outside the platform team.
- C. Members of the platform admin group can edit and delete log files in the Log Store.
- D. Reads from the Secrets Vault are recorded with the name of the reader.
- E. Files held or rejected at the Transfer Guard are recorded and sent to the Log Store.

**KEY (AI only).** A, C.

- A: Right, a gap. Admin actions are the ones most worth keeping, and the admin can stop them being kept.
- B: Not a gap. It is recorded, and switching it off needs a change approved outside the platform team. Deleting logs afterwards is a separate weakness, marked in option C.
- C: Right, a gap. The people whose actions are logged can change or erase the logs.
- D: Not a gap. It records who and what, and switching it off needs a change approved outside the platform team.
- E: Not a gap. It is recorded and sent on.

Hints (AI only, one at a time):
1. Q1: Read the last column of the Jump Host row. Who controls the setting?
2. Q2: Look at the last row. Where do logs end up, and who can touch them there?

### Item 6. Review 5. Access

You will now look at the part of the design that this item is about. It is the same table you saw in Item 1.

The question for this review: who has admin, and how is it controlled?

| Who | Admin of what | How it is controlled |
| --- | --- | --- |
| Platform admin group | Transfer Guard, Intake Gateway, Identity Service, Task API, Worker Pool, Report Exporter, Log Collector, Log Store and Jump Host, through the Jump Host. Not the Records Database and not the Secrets Vault. | Password plus one-time code from the Identity Service. The Jump Host can be reached only from the admin network. |
| Database admins | Records Database | Through the Jump Host, with password plus one-time code. Each admin session needs an approval ticket that is recorded. |
| Vault admins | Secrets Vault | Through the Jump Host, with password plus one-time code. Any change needs two people to approve. No one in the platform admin group is a Vault admin. |
| Local account tt-admin | The Jump Host | Kept for when the Identity Service is down. One password, known to the whole platform team. No one-time code. |
| Worker Pool service identity | Records Database | The identity has database admin rights. The Worker Pool only reads and writes the task tables. |

Question 1. Which admin path does not need the one-time code? Pick one.

- A. Platform admin group through the Jump Host
- B. Database admins
- C. Local account tt-admin
- D. Vault admins

**KEY (AI only).** C.

- A: Wrong. The platform admin group uses a password plus a one-time code.
- B: Wrong. Database admins use a password plus one-time code through the Jump Host, and also need an approval ticket.
- C: Right. tt-admin has one shared password and no one-time code.
- D: Wrong. Vault admins use a password plus one-time code through the Jump Host. The two-person approval is an extra control, not a replacement.

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. Local account tt-admin has one shared password and no one-time code.
- B. Each database admin session needs an approval ticket that is recorded.
- C. The Worker Pool has database admin rights but only needs the task tables.
- D. Vault changes need two approvers, and no one in the platform admin group is a Vault admin.
- E. The Jump Host can be reached only from the admin network, not from users.

**KEY (AI only).** A, C.

- A: Right, a gap. A shared password cannot say which person acted, and without a code, anyone who learns it can use it.
- B: Not a gap. An approval that is recorded is a real control.
- C: Right, a gap. If the Worker Pool is broken into, the attacker gets admin rights over the whole database, not just the task tables.
- D: Not a gap. Two approvers and separate groups limit what any one person can do.
- E: Not a gap. Limiting where admin sessions can start is a real control.

Hints (AI only, one at a time):
1. Q1: Read the third column of each row for the words one-time code.
2. Q2: Ask whether the rights match the job, and which row has no way to tell one person from another.

### Item 7. Pick the most serious gap

You will now pick one of four gaps you found. Read each statement and weigh what it would cost if it were left open.

Question 1. Which gap would stop you from finding out about the others? Pick one.

- A. Reports leave the enclave with no content check and no approval.
- B. The Task API accepts a token that may be revoked when the revoked list cannot be reached.
- C. Platform admins can edit and delete log files in the Log Store.
- D. The Task API, Worker Pool and Report Exporter share one database account.

**KEY (AI only).** C.

- A: Serious, but you could still find out about it. While the logs can be trusted, the record of reports sent out shows what left.
- B: Real but narrow, and the logs would still show it. It matters only while the revoked list is out of reach, and only for tokens already revoked.
- C: Right. The people with the most power can change the record itself. Most other gaps are only noticed and proven through logs, so this one hides the others and cannot be found out afterwards.
- D: Real but contained, and the logs would still show it. It spreads the damage of one break-in and weakens who-did-what, but it does not by itself hide other actions or erase the record.

Hints (AI only, one at a time):
1. Q1: For each gap, ask what it leaves you able to see afterwards.
2. Q1: Ask which gaps you could still prove from the logs, and which would leave the logs themselves in doubt.

## Takeaway (read out at the end)

Review a design with the same five questions each time: what crosses a boundary and what checks it, what each part does when it fails, who can read each secret, who can change the logs, and who has admin and how. A gap that lets people hide what they did is the most serious, because most other gaps are only noticed and proven through the logs.
