# SDI-4: Read a System's Design

| Item | Detail |
| --- | --- |
| Time | About 40 minutes |
| Tools | An AI assistant. Nothing to install, no AWS, no cluster. |
| What you do | Read, compare and pick from a list. You write no code. |

## Section 1. Module Overview

Skill: Read one system three ways (data flow, trust boundaries, failure points) and answer questions a reviewer would ask.

- An AI can draw or describe a design for you. You still have to judge it. This module teaches you to read one design in three ways.
- The system is called Relay. It moves files from a partner into a protected records zone, and it has a log path and an admin path.
- You get the three views as tables. Then you pick answers to the questions a reviewer asks.
- You never write code. You read the tables and pick from a list.

## Section 2. How to Work Through This Module

- You will now open an AI assistant and give it the README file of this module. Say: run this module with me.
- The assistant shows one item at a time. Reply with the letters you pick.
- Do not ask it for the answers first. Make your pick, then read why.

### What to look for as you read

- Data flow: for each line, note who starts the connection. The part that starts it decides what it will accept.
- Trust boundaries: look for the check at each crossing, and for the words none, any and nothing more.
- Failure points: for each failure, decide if the part stops, carries on with a weaker check, or carries on and loses records.
- A part that is trusted without a check is where an attacker looks first.

### Terms used in this module

| Term | Meaning |
| --- | --- |
| stamp | A mark the Scanner adds to a file it found clean. |
| landing folder | The folder in the Records Store where the Gate writes files. |
| holding folder | The folder in the Drop Portal where partner files wait for the Scanner to fetch them. |
| buffer | A temporary store on the Log Forwarder that holds log records until they can be sent. |
| log port | The network entry point on the Log Collector that receives log records. |
| token | A second login proof, such as a code from a device, used with a password. |
| certificate | A digital ID that proves who a partner is. |
| malware | Software built to cause harm. |
| address | The network identity a connection comes from. |
| Jump Host | The one machine admins log in to first, to reach the inside parts. |

## Section 3. The Items

### Item 1. View 1: Data flow

Relay has these parts. Drop Portal receives files from partners. Scanner checks files for malware. Transfer Gate moves files into the Records zone. Records Store keeps them. Log Forwarder sends logs out. Log Collector keeps the logs. Jump Host is the only way for admins to reach the inside parts.

How to read this diagram: boxes are the parts, dashed boxes are zones, and each arrow starts at the part that opens the connection and carries the flow number (and the crossing, X1 to X4, where it passes between zones). A person sits at the admin end and starts the admin sessions.

![Relay system diagram: parts inside the Outside, Intake, Records and Admin zones, with numbered flows 1 to 6 and crossings X1 to X4](img/SDI-4-diagram-1.png)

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

Question 2. In flow 5 (logs), which part starts the connection? Pick one.

- A. The Log Collector, which receives the records
- B. The Log Forwarder
- C. The Records Store, where records come from
- D. The Jump Host, which carries admin sessions

### Item 2. View 1 again: Who can reach what

Use the data flow table above, especially flow 6.

Question 1. Which parts can an admin reach through the Jump Host? Pick all that apply.

- A. Scanner
- B. Transfer Gate
- C. Records Store
- D. Drop Portal, the entry point for files

Question 2. Which flow is the only one that starts from a person typing commands? Pick one.

- A. Flow 1, Partner to Drop Portal
- B. Flow 3, Scanner to Transfer Gate
- C. Flow 5, Log Forwarder to Log Collector
- D. Flow 6, Admin then Jump Host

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

Question 2. What crosses from the Intake zone into the Records zone? Pick one.

- A. Partner files straight from the Drop Portal
- B. Clean files with the Scanner's stamp
- C. Log records
- D. Admin sessions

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

Question 2. The Records Store accepts connections from the Gate and from the Jump Host. What does it trust about the Jump Host's address? Pick one.

- A. That the Log Collector will block any bad connections
- B. That the Jump Host already identified the caller
- C. That every admin holds the partner certificate
- D. Nothing. It checks each connection by itself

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

Question 2. The Log Collector is unreachable for a long time. Which result is true? Pick one.

- A. Files stop reaching the Records Store, and logs wait until it returns
- B. The Scanner stops scanning until the logs are sent to the Collector
- C. Files keep flowing, but the oldest log records are lost
- D. Admins cannot log in to any inside part until the Collector returns

Question 3. Which failures let a part keep running with a weaker check? Pick all that apply.

- A. F3, the detection data update fails
- B. F5, the Collector is unreachable for a long time
- C. F7, the token check is unreachable
- D. F4, the Transfer Gate is down and nothing crosses

### Item 6. Where would an attacker go first?

Use all the tables above.

Question 1. The attacker cannot log in to the Jump Host. Which part, if the attacker controls it, lets a malicious file get past the Gate? Pick one.

- A. Drop Portal, because every file passes through it
- B. Scanner, because it gives the stamp
- C. Log Collector, because it has no check
- D. Log Forwarder, because it sits in the Records zone

Question 2. The attacker manages to send traffic from the Jump Host's address. Which fact about that address does the most for the attacker? Pick one.

- A. It holds the certificates for every partner account
- B. The Jump Host asks for a password and a token
- C. It sits in the Outside zone, closest to the partners
- D. Three parts accept it with no other check

### Item 7. What stops working if this part fails?

Use the failure table and the data flow table above.

Question 1. The Jump Host fails. What stops working? Pick all that apply.

- A. Admins logging in to the Scanner
- B. Admins logging in to the Gate
- C. Files flowing to the Records Store
- D. Logs flowing to the Collector

Question 2. The Scanner is down. Which statement is true? Pick one.

- A. Files still reach the Records Store without being scanned
- B. Logs stop reaching the Collector until scanned files resume
- C. Files wait in the holding folder; none reach the Gate
- D. Admins can no longer log in to the Jump Host itself

## Section 4. Takeaway

> **TAKEAWAY:** Read a design as three views. Follow the data to see who talks to whom. Look at each crossing for who checks it and what is trusted without a check. Walk each failure and ask whether the part stops, carries on weaker, or loses records.
