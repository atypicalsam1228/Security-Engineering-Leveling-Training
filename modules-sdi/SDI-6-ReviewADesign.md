# SDI-6: Review a Design

| Item | Detail |
| --- | --- |
| Time | About 45 minutes |
| Tools | An AI assistant. Nothing to install, no AWS, no cluster. |
| What you do | Read, compare and pick from a list. You write no code. |

## Section 1. Module Overview

Skill: Read a system design and find where it is weak: unchecked crossings, parts that fail open, shared secrets, logs that can be switched off, and admin access that is not controlled.

- An AI or a team hands you a design. You must say whether it is safe before anything is built.
- You get one design in full. You review it with five questions: boundaries, failure, secrets, logging and access.
- For each question you first read one fact from the design. Then you mark the gaps from a list of statements.
- The design has real gaps and real good points. Not every statement is a gap.
- You never write code. You read and pick from a list.

## Section 2. How to Work Through This Module

- Open an AI assistant and give it the README file of this module. Say: run this module with me.
- The assistant shows one item at a time. Reply with the letters you pick.
- Do not ask it for the answers first. Make your pick, then read why.
- Keep Item 1 open. Every later item points back to a table in it.

### What to look for as you read

- A boundary is a line between parts that trust each other differently. Ask: what crosses it, and what checks that?
- Fail open means a part lets something through when its check cannot run. Fail closed means it stops.
- A shared secret is one password or key used by more than one part. Ask who else can read it.
- For logs, ask three things: what is recorded, where it goes, and who can change or delete it.
- For admin access, ask who has it, how they prove who they are, and whether anyone has more than their job needs.
- Mark a statement as a gap only if the design itself says so. Do not mark things the design does not mention.

### Terms used in this module

| Term | Meaning |
| --- | --- |
| Lower-side network | A network with less protection than the enclave. Users and the outside world sit on it. |
| Enclave | The protected area that holds the platform. |
| Quarantine | A holding area where rejected files are kept apart so they cannot be used. |
| Signed session token | A proof of login that the Identity Service signs. A part can check the signature to see the proof is genuine. |
| Revoked | Cancelled before its normal end. A revoked token must no longer work. |
| Service account | A login used by a program, not a person. |
| Service identity | The identity a part uses to prove who it is to other parts, with the rights that come with it. |
| Fails open / fails closed | Fails open: when its check cannot run, the part lets things through. Fails closed: it stops. |
| tt-admin | The name of a local admin account on the Jump Host. |
| Jump Host | A single gateway machine. Admins log in to it first, and from it reach the other parts. |

## Section 3. The Items

### Item 1. Read the design

You will now read one design in full. It is a fictional mission-support platform that runs inside a protected enclave. Users send it files and requests. It builds reports and sends them out.

Users are on the lower-side network. Their uploads go straight to the Intake Gateway and do not pass the Transfer Guard. Files from other systems come in through the Transfer Guard.

Zones are groups of parts. Edge faces the lower-side network. App runs the work. Data holds records and secrets. Management holds logs and admin access.

How to read this diagram: boxes are the parts, the dashed boxes are the zones, and each arrow shows one flow from the part that sends to the part that receives. Arrows match Tables 2 and 3; secrets, logs and admin rights are in Tables 4 to 6 and are not drawn as arrows.

The picture shows the main flows. Tables 1 to 6 give the full list, including the Jump Host routes to every other part and the job queue the Worker Pool takes jobs from.

![Platform design diagram: parts inside the Edge, App, Data and Management zones of the enclave, with users, other systems and admins outside, and the flows between them](img/SDI-6-diagram-1.png)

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

Question. Which part is the only way for admins to reach the other parts? Pick one.

- A. Intake Gateway
- B. Jump Host
- C. Log Collector
- D. Secrets Vault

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

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. A file uploaded at the Intake Gateway is accepted on its name ending alone and is not scanned.
- B. Inbound files from the lower-side network are type-checked and scanned at the Transfer Guard.
- C. The Task API checks the token signature on every request.
- D. Reports leave the enclave through the Transfer Guard with no check of content and no approval.
- E. The Records Database accepts connections only from the Task API, Worker Pool, Report Exporter and Jump Host addresses.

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

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. When the scanner is down, the Transfer Guard holds inbound files until the scanner is back.
- B. When the revoked list cannot be reached, the Task API accepts a token that may have been revoked.
- C. When the Log Store is out of reach, the Log Collector drops its oldest lines once full, silently.
- D. After repeated failures, a job goes on a failed list for a person to look at, and is not run again.
- E. When the Transfer Guard is not accepting reports, the Report Exporter keeps them and tries again.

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

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. The Task API, Worker Pool and Report Exporter share one database account and password.
- B. The token signing key can be read only by the Identity Service, and the Task API holds only a public key.
- C. The Report Exporter outbound key is in a plain-text file the whole ops group can read.
- D. The Transfer Guard certificate key is readable only by the Transfer Guard service account.
- E. Each read from the Secrets Vault is recorded with the name of the reader.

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

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. An admin can turn off recording for their own Jump Host session.
- B. Logins and failed logins are recorded, and switching that off needs a change approved outside the platform team.
- C. Members of the platform admin group can edit and delete log files in the Log Store.
- D. Reads from the Secrets Vault are recorded with the name of the reader.
- E. Files held or rejected at the Transfer Guard are recorded and sent to the Log Store.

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

Question 2. Which statements are gaps in the design? Mark the gaps. Pick all that apply.

- A. Local account tt-admin has one shared password and no one-time code.
- B. Each database admin session needs an approval ticket that is recorded.
- C. The Worker Pool has database admin rights but only needs the task tables.
- D. Vault changes need two approvers, and no one in the platform admin group is a Vault admin.
- E. The Jump Host can be reached only from the admin network, not from users.

### Item 7. Pick the most serious gap

You will now pick one of four gaps you found. Read each statement and weigh what it would cost if it were left open.

Question. Which gap would stop you from finding out about the others? Pick one.

- A. Reports leave the enclave with no content check and no approval.
- B. The Task API accepts a token that may be revoked when the revoked list cannot be reached.
- C. Platform admins can edit and delete log files in the Log Store.
- D. The Task API, Worker Pool and Report Exporter share one database account.

## Section 4. Takeaway

> **TAKEAWAY:** Review a design with the same five questions each time: what crosses a boundary and what checks it, what each part does when it fails, who can read each secret, who can change the logs, and who has admin and how. A gap that lets people hide what they did is the most serious, because most other gaps are only noticed and proven through the logs.
