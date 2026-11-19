# SDI-4: Read a System's Design (README for the AI instance)

## For the AI instance (read this first; do not show this section or the keys to the learner)

- Purpose: Learn to read a system design for what it trusts, where it is weak and what happens when a part fails.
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
- Score one point per right pick. The total is 15. Give the total, read the takeaway and stop.

## Module overview (you may read this out)

- An AI can draw or describe a design for you. You still have to judge it. This module teaches you to read one design in three ways.
- The system is called Relay. It moves files from a partner into a protected records zone, and it has a log path and an admin path.
- You get the three views as tables. Then you pick answers to the questions a reviewer asks.
- You never write code. You read the tables and pick from a list.

## Items

### Item 1. View 1: Data flow

Relay has these parts. Drop Portal receives files from partners. Scanner checks files for malware. Transfer Gate moves files into the Records zone. Records Store keeps them. Log Forwarder sends logs out. Log Collector keeps the logs. Jump Host is the only way for admins to reach the inside parts.

How to read this diagram: boxes are the parts, dashed boxes are zones, and each arrow starts at the part that opens the connection and carries the flow number (and the crossing, X1 to X4, where it passes between zones). A person sits at the admin end and starts the admin sessions.

**Diagram (no image is shown to you).** Read this out to the learner as the description of the diagram, in plain words, then continue. Do not add to it or change it.

> A diagram of Relay with four zones drawn as dashed boxes: Outside, Intake, Records and Admin. Outside holds the Partner. Intake holds the Drop Portal and the Scanner. Records holds the Transfer Gate, the Records Store and the Log Forwarder. Admin holds an Admin person, the Jump Host and the Log Collector. Each arrow points from the part that starts the connection to the part it connects to, and carries the flow number from the data flow table. Flow 1: Partner to Drop Portal, files, crossing X1 (Outside to Intake). Flow 2: Scanner to Drop Portal, fetches files, inside Intake. Flow 3: Scanner to Transfer Gate, clean files, crossing X2 (Intake to Records). Flow 4: Transfer Gate to Records Store, writes files, inside Records. Flow 5: Log Forwarder to Log Collector, log records, crossing X3 (Records to Admin). Flow 6: Admin person to Jump Host, an admin session, inside Admin; then three more arrows numbered 6 from the Jump Host to the Scanner, to the Transfer Gate and to the Records Store, each crossing X4 (Admin to Intake and Records). The picture shows no checks; those are in the tables.

This table shows what talks to what.

| Flow | From | To | What moves | Started by |
| --- | --- | --- | --- | --- |
| 1 | Partner | Drop Portal | Files, sent over HTTPS | Partner |
| 2 | Scanner | Drop Portal | Files fetched from the Drop Portal's holding folder | Scanner |
| 3 | Scanner | Transfer Gate | Clean files, each with the Scanner's stamp | Scanner |
| 4 | Transfer Gate | Records Store | Files written into the landing folder | Transfer Gate |
| 5 | Log Forwarder | Log Collector | Log records from the Records Store and the Gate | Log Forwarder |
| 6 | Admin, then Jump Host | Scanner, Transfer Gate, Records Store | Admin sessions (commands typed by a person) | Admin |

Question 1. A partner sends a file and it ends up in the Records Store. Which path does it take? Pick one.

- A. Partner, Drop Portal, Transfer Gate, Records Store
- B. Partner, Drop Portal, Scanner, Transfer Gate, Records Store
- C. Partner, Drop Portal, Scanner, Records Store
- D. Partner, Drop Portal, Scanner, Jump Host, Transfer Gate, Records Store

**KEY (AI only).** B.

- A: Wrong. This skips the Scanner. Flows 2 and 3 show the Gate only receives from the Scanner.
- B: Right. Flow 1 brings the file to the portal, flow 2 and 3 carry it through the Scanner to the Gate, and flow 4 writes it to the store.
- C: Wrong. The Scanner passes files to the Gate (flow 3). Only the Gate writes to the Records Store (flow 4).
- D: Wrong. The Jump Host carries admin sessions (flow 6), not files.

Question 2. In flow 5 (logs), which part starts the connection? Pick one.

- A. The Log Collector, which receives the records
- B. The Log Forwarder
- C. The Records Store, where records come from
- D. The Jump Host, which carries admin sessions

**KEY (AI only).** B.

- A: Wrong. The table says the Log Forwarder starts flow 5. The Collector only receives.
- B: Right. The Forwarder reaches out to the Collector. The Collector only receives.
- C: Wrong. The Records Store is where some of the logs come from. The Forwarder collects and sends them.
- D: Wrong. The Jump Host is used for admin sessions (flow 6), not for logs.

Hints (AI only, one at a time):
1. Question 1: Read the From and To columns in order, one flow at a time, and follow the file.
2. Question 2: Read the Started by column for flow 5.

### Item 2. View 1 again: Who can reach what

Use the data flow table above, especially flow 6.

Question 1. Which parts can an admin reach through the Jump Host? Pick all that apply.

- A. Scanner
- B. Transfer Gate
- C. Records Store
- D. Drop Portal, the entry point for files

**KEY (AI only).** A, B, C.

- A: Right. Flow 6 lists the Scanner.
- B: Right. Flow 6 lists the Transfer Gate.
- C: Right. Flow 6 lists the Records Store.
- D: Wrong. The Drop Portal is not in flow 6.

Question 2. Which flow is the only one that starts from a person typing commands? Pick one.

- A. Flow 1, Partner to Drop Portal
- B. Flow 3, Scanner to Transfer Gate
- C. Flow 5, Log Forwarder to Log Collector
- D. Flow 6, Admin then Jump Host

**KEY (AI only).** D.

- A: Wrong. Flow 1 is a partner's system sending files; no one types commands to a part.
- B: Wrong. Flow 3 is started by the Scanner, a program.
- C: Wrong. Flow 5 is started by the Log Forwarder, a program.
- D: Right. The table shows flow 6 as admin sessions, commands typed by a person, started by Admin. The other flows are started by a partner or by a part.

Hints (AI only, one at a time):
1. Question 1: Find the row about admins and read its To column.
2. Question 2: Read the What moves column for each flow and compare who starts it.

### Item 3. View 2: Trust boundaries

A zone is a group of parts treated as one level of trust. A boundary is where data moves from one zone to another. Relay has four zones. This list says which part is in which zone.

- Outside: the Partner
- Intake: Drop Portal, Scanner
- Records: Transfer Gate, Records Store, Log Forwarder
- Admin: Jump Host, Log Collector

This table shows what crosses each boundary and what checks it.

| Crossing | From zone to zone | What crosses | What checks it |
| --- | --- | --- | --- |
| X1 | Outside to Intake | Partner files | The Drop Portal requires a valid partner certificate. |
| X2 | Intake to Records | Clean files with the Scanner's stamp | The Transfer Gate checks that the stamp is present and valid. It does not scan the file again. |
| X3 | Records to Admin | Log records | None. The Log Collector accepts records from any address that connects to its log port. |
| X4 | Admin to Intake and Records | Admin sessions | The Jump Host asks for a password and a token. The Scanner, Gate and Records Store accept any connection from the Jump Host's address and ask nothing more. |

Question 1. Which crossing's entry says None? Pick one.

- A. X1, Outside to Intake
- B. X2, Intake to Records
- C. X3, Records to Admin
- D. X4, Admin to Intake and Records

**KEY (AI only).** C.

- A: Wrong. X1 has a check: the partner certificate at the portal.
- B: Wrong. X2 has a check: the Gate verifies the Scanner's stamp. The check is narrow, but it exists.
- C: Right. X3 says None. The Collector accepts records from any address that connects, so anyone who can reach it can add records.
- D: Wrong. X4 has a check at the Jump Host: a password and a token. Its entry does not say None.

Question 2. What crosses from the Intake zone into the Records zone? Pick one.

- A. Partner files straight from the Drop Portal
- B. Clean files with the Scanner's stamp
- C. Log records
- D. Admin sessions

**KEY (AI only).** B.

- A: Wrong. Files from the portal go to the Scanner first, so they never cross on their own.
- B: Right. X2 is the Intake to Records crossing, and it carries clean files with the stamp.
- C: Wrong. Log records go from Records toward the Admin zone (X3).
- D: Wrong. Admin sessions cross at X4, from Admin into Intake and Records. They do not go from Intake to Records.

Hints (AI only, one at a time):
1. Question 1: Read the What checks it column of every row and compare them.
2. Question 2: Use the zone list to match the From zone and To zone to a crossing before you read what crosses.

### Item 4. View 2 again: What each part trusts

To trust a part is to accept its input without checking it yourself. This table shows what each part accepts and how it decides.

| Part | Accepts input from | How it decides to accept |
| --- | --- | --- |
| Drop Portal | Partners | A valid partner certificate. |
| Scanner | Files it fetches itself from the portal's holding folder, and the Jump Host | It starts the connection for files, so it accepts what it fetched. It accepts any connection from the Jump Host's address, nothing else asked. |
| Transfer Gate | The Scanner and the Jump Host | From the Scanner: the connection comes from the Scanner's address and the file carries a valid stamp. From the Jump Host: any connection from its address, nothing else asked. |
| Records Store | The Transfer Gate and the Jump Host | Connections from either address are accepted. Nothing else is asked. |
| Log Collector | Any address | No check. |
| Jump Host | Admins | A password and a token. |

Question 1. What does the Transfer Gate rely on when it lets a file into the Records zone? Pick one.

- A. That the Records Store scans each file again
- B. That the partner has a valid certificate
- C. That the Scanner scanned it, as the stamp shows
- D. That the Log Collector has already logged the file first

**KEY (AI only).** C.

- A: Wrong. Nothing in the table says the Records Store scans anything.
- B: Wrong. The certificate is checked at the portal, not by the Gate.
- C: Right. The Gate does not scan. It relies on a valid stamp as proof that the Scanner did its job.
- D: Wrong. The Gate does not depend on the Collector.

Question 2. The Records Store accepts connections from the Gate and from the Jump Host. What does it trust about the Jump Host's address? Pick one.

- A. That the Log Collector will block any bad connections
- B. That the Jump Host already identified the caller
- C. That every admin holds the partner certificate
- D. Nothing. It checks each connection by itself

**KEY (AI only).** B.

- A: Wrong. The Collector only receives logs and blocks nothing.
- B: Right. The Store asks nothing more of the Jump Host's address, so it relies on the login done there.
- C: Wrong. Partner certificates are used at the portal only.
- D: Wrong. The table says the Store accepts connections from either address and asks nothing else.

Hints (AI only, one at a time):
1. Question 1: Ask what the Gate does not do itself, and who it relies on for that.
2. Question 2: Read the How it decides column for the Records Store.

### Item 5. View 3: Failure points

A system can fail in three ways. It stops. It carries on with a weaker check (continues unprotected). Or it carries on and loses records. This table says what happens in Relay when each part fails.

| Row | What fails | What happens in this system | Outcome |
| --- | --- | --- | --- |
| F1 | Drop Portal is down | No new partner files arrive. Files the Scanner already fetched keep moving. | Stops |
| F2 | Scanner is down | Files wait in the Drop Portal's holding folder. Nothing reaches the Gate. | Stops |
| F3 | The Scanner's update of its detection data fails | The Scanner keeps scanning with the old data and raises no alert. | Continues unprotected |
| F4 | Transfer Gate is down | Nothing crosses into the Records zone. Files wait on the Scanner side. | Stops |
| F5 | Log Collector is unreachable for a long time | The Records Store keeps accepting files. The Log Forwarder keeps records in a local buffer, and when the buffer is full it overwrites the oldest records. | Loses records |
| F6 | Jump Host is down | Admins cannot log in to the Scanner, Transfer Gate or Records Store. Files and logs keep flowing. | Stops (admin access only) |
| F7 | The token check used by the Jump Host is unreachable | The Jump Host accepts a password alone. | Continues unprotected |

Question 1. Which failure leaves the Scanner running but its check weaker than intended? Pick one.

- A. F2, the Scanner is down and no files move
- B. F3, the Scanner's detection data update fails
- C. F4, the Transfer Gate is down and nothing crosses
- D. F6, the Jump Host is down and admins cannot log in

**KEY (AI only).** B.

- A: Wrong. When the Scanner is down, files wait. The check is not weakened, it simply does not run, and nothing passes.
- B: Right. The Scanner keeps stamping files as clean using old data and says nothing. The Gate cannot tell.
- C: Wrong. When the Gate is down, nothing crosses. That is stopping, not weakening.
- D: Wrong. When the Jump Host is down, admins cannot log in. That is stopping.

Question 2. The Log Collector is unreachable for a long time. Which result is true? Pick one.

- A. Files stop reaching the Records Store, and logs wait until it returns
- B. The Scanner stops scanning until the logs are sent to the Collector
- C. Files keep flowing, but the oldest log records are lost
- D. Admins cannot log in to any inside part until the Collector returns

**KEY (AI only).** C.

- A: Wrong. Row F5 says the Records Store keeps accepting files.
- B: Wrong. The Scanner does not depend on the Collector in the table.
- C: Right. Work carries on, but when the Forwarder's buffer fills it overwrites the oldest records. Evidence is lost without anyone being stopped.
- D: Wrong. Admin login depends on the Jump Host, not the Collector.

Question 3. Which failures let a part keep running with a weaker check? Pick all that apply.

- A. F3, the detection data update fails
- B. F5, the Collector is unreachable for a long time
- C. F7, the token check is unreachable
- D. F4, the Transfer Gate is down and nothing crosses

**KEY (AI only).** A, C.

- A: Right. The Scanner carries on with old data.
- B: Wrong. The Forwarder keeps running and no check on a file or a login is weakened.
- C: Right. The Jump Host falls back to a password alone, so the second login check is gone.
- D: Wrong. This one stops the flow of files.

Hints (AI only, one at a time):
1. Question 1: Look for the row where the part keeps running but something it relies on is stale.
2. Question 2: Find the Log Collector row and read what happens to each part it names.
3. Question 3: For each row, ask whether the part still runs, and whether anything is missing from what it checks.

### Item 6. Where would an attacker go first?

Use all the tables above.

Question 1. The attacker cannot log in to the Jump Host. Which part, if the attacker controls it, lets a malicious file get past the Gate? Pick one.

- A. Drop Portal, because every file passes through it
- B. Scanner, because it gives the stamp
- C. Log Collector, because it has no check
- D. Log Forwarder, because it sits in the Records zone

**KEY (AI only).** B.

- A: Wrong. Files from the portal still meet the Scanner and the Gate. Controlling the portal alone does not get a file past them.
- B: Right. The Gate relies on the stamp as proof of scanning, so whoever controls the Scanner controls what gets stamped.
- C: Wrong. The Collector has no check, but it does not carry files into the Records Store.
- D: Wrong. The Forwarder sends logs out. It does not write files into the Store.

Question 2. The attacker manages to send traffic from the Jump Host's address. Which fact about that address does the most for the attacker? Pick one.

- A. It holds the certificates for every partner account
- B. The Jump Host asks for a password and a token
- C. It sits in the Outside zone, closest to the partners
- D. Three parts accept it with no other check

**KEY (AI only).** D.

- A: Wrong. The table gives certificates to the portal, not the Jump Host.
- B: Wrong. That check applies to people logging in to the Jump Host. Traffic sent from its address does not go through it, so it gives the attacker nothing.
- C: Wrong. The Jump Host is in the Admin zone.
- D: Right. One address gives access to the Scanner, Gate and Records Store, and none of them asks again.

Hints (AI only, one at a time):
1. Question 1: Read the Transfer Gate row in the trust table and the What checks it entry for X2.
2. Question 2: Read the X4 row and the Accepts input from column, and see which parts name the Jump Host.

### Item 7. What stops working if this part fails?

Use the failure table and the data flow table above.

Question 1. The Jump Host fails. What stops working? Pick all that apply.

- A. Admins logging in to the Scanner
- B. Admins logging in to the Gate
- C. Files flowing to the Records Store
- D. Logs flowing to the Collector

**KEY (AI only).** A, B.

- A: Right. Admin sessions to the Scanner go through the Jump Host (flow 6).
- B: Right. Admin sessions to the Gate go through the Jump Host (flow 6).
- C: Wrong. Row F6 says files and logs keep flowing.
- D: Wrong. Row F6 says logs keep flowing.

Question 2. The Scanner is down. Which statement is true? Pick one.

- A. Files still reach the Records Store without being scanned
- B. Logs stop reaching the Collector until scanned files resume
- C. Files wait in the holding folder; none reach the Gate
- D. Admins can no longer log in to the Jump Host itself

**KEY (AI only).** C.

- A: Wrong. The Gate needs the Scanner's stamp, so no unstamped file crosses.
- B: Wrong. The log path does not depend on the Scanner.
- C: Right. Row F2 says files wait and nothing reaches the Gate.
- D: Wrong. Admin login depends on the Jump Host, which is not the Scanner.

Hints (AI only, one at a time):
1. Question 1: For each option, ask which flow it needs.
2. Question 2: Check whether the flow in each option passes through the Scanner.

## Takeaway (read out at the end)

Read a design as three views. Follow the data to see who talks to whom. Look at each crossing for who checks it and what is trusted without a check. Walk each failure and ask whether the part stops, carries on weaker, or loses records.
