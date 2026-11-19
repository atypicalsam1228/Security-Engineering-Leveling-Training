# SDI-5: Choose Between Designs

| Item | Detail |
| --- | --- |
| Time | About 40 minutes |
| Tools | An AI assistant. Nothing to install, no AWS, no cluster. |
| What you do | Read, compare and pick from a list. You write no code. |

## Section 1. Module Overview

Skill: Pick the design whose costs, protections and failure mode fit what the situation says matters most.

- An AI will often offer you two or three ways to do the same job. Each way costs something and protects something.
- You get seven situations. Each says what matters most and shows a table of the options.
- You pick the option that best fits those priorities. You do not defend it. You read what happens next.
- One situation has two options that are both right, for different priorities. You will be told which case you are in.

## Section 2. How to Work Through This Module

- Open an AI assistant and give it the README file of this module. Say: run this module with me.
- The assistant shows one situation at a time. Reply with the letter you pick.
- Do not ask it for the answers first. Make your pick, then read what happens next.

### What to look for as you read

- Read what matters most first. Rank it: which priority loses if it clashes with another?
- Read the last column of the table. How an option fails is often what decides.
- An option can be good and still be wrong for this situation. Pick by the priorities, not by what sounds safest.
- Ignore the option that protects the most if the situation does not ask for it.

### Terms used in this module

| Term | Meaning |
| --- | --- |
| Fails closed | When the control breaks, it blocks everything. Data stays safe but work stops. |
| Fails open | When the control breaks, it lets everything through. Work goes on but the protection is gone. |
| Protected internal network | The closed network where the platform runs. Outsiders cannot reach it directly. |
| Lower-trust network | A network you trust less than your own, such as one outside the protected internal network. |
| Pipeline | A chain of automatic steps that moves something along, such as logs to a search tool or a change to production. |
| Alert rule | A saved condition that sends a warning to a person when it is met. |
| Quick checks | Fast tests that run in a short time and catch common faults. |
| Full checks | The complete set of tests, including slow ones. They catch more but take much longer. |

## Section 3. The Items

### Item 1. Guarding the personnel-records store

A mission-support platform keeps a store of sensitive personnel records. Only the records service should ever read it. Two designs are offered.

What matters most:

- No unapproved reader may ever get a copy of the records.
- A short outage of the records service is acceptable.

The designs as pictures. Boxes are parts, dashed boxes are the options, and each arrow shows what one part sends or does to another. The table below says what each option costs and protects.

![Records store, two designs side by side.](img/SDI-5-diagram-4.png)

| Option | What it costs | What it protects | How it fails |
| --- | --- | --- | --- |
| A. Block at the store | A new reader must be approved before it works. A mistake in the approved list stops the records service. | An unapproved reader never gets data. | Fails closed. The records service is down until the list is fixed. |
| B. Alert after the read | Anyone with network access can read. A person must watch the alerts and respond. | You learn quickly who read what. | Fails open. A copy of the data is already gone by the time anyone looks. |

Question 1. Which option best fits the priorities? Pick one.

- A. Option A, block at the store
- B. Option B, alert after the read

Question 2. Which statement is the price you accept with the best option? Pick one.

- A. If someone edits the approved list wrongly, the records service goes down until the edit is corrected.
- B. Unapproved readers can still get a copy, but you will hear about it.
- C. Someone must keep the approved list current, but a wrong list only delays new readers and never the records service.
- D. Approved readers must ask for a fresh approval every time they read.

### Item 2. The nightly transfer job

A nightly job copies status files from the protected internal network to an internal reporting host. It sometimes reaches new internal hosts as teams add them. The security team reads an alert list every morning. Two designs are offered.

What matters most:

- The nightly job must keep running.
- The security team must hear about any destination nobody listed.
- The files are status summaries, not sensitive records.

The designs as pictures. Boxes are parts, dashed boxes are the options, and each arrow shows what one part sends or does to another. The table below says what each option costs and protects.

![Nightly transfer job, two designs side by side.](img/SDI-5-diagram-5.png)

| Option | What it costs | What it protects | How it fails |
| --- | --- | --- | --- |
| A. Block unlisted destinations | Every new host needs a list change before the job works. Teams wait on the list owner. Blocks are not reported to anyone. | Nothing goes to an unlisted place. | Fails closed. The nightly job stops until the list is changed. |
| B. Allow and alert | Someone reads the alert list each morning and decides what is wrong. | The team is told about every unlisted destination, usually the next morning. | Fails open. An unlisted destination works until a person acts on the alert. |

Question 1. Which option best fits the priorities? Pick one.

- A. Option A, block unlisted destinations
- B. Option B, allow and alert

Question 2. Which statement is the price you accept with the best option? Pick one.

- A. The nightly job stops whenever a new host appears.
- B. An unlisted destination can receive files until someone acts on the alert.
- C. The security team hears about an unlisted destination the same minute it first receives files.
- D. Every new host needs approval before it works.

### Item 3. Admin access during an incident

Platform admins sometimes need to change production fast when something breaks. Three designs are offered.

What matters most:

- Admins must be able to act quickly during an outage.
- Every admin action must be traceable to a named person.
- Admin power must not sit open when nobody needs it.

The designs as pictures. Boxes are parts, dashed boxes are the options, and each arrow shows what one part sends or does to another. The table below says what each option costs and protects.

![Admin access during an incident, three designs side by side.](img/SDI-5-diagram-6.png)

| Option | What it costs | What it protects | How it fails |
| --- | --- | --- | --- |
| A. Second-person approval for every admin session | Every session waits for a second person, day or night. | No admin session starts alone. | Fails closed. If the approver is asleep or unreachable, nobody can fix the outage. |
| B. Short admin session on request, recorded | The admin asks, gets a short session and gives a reason. Sessions end on their own. | Power exists only for a short time and every action is tied to a name. | If a person asks for a false reason, nobody stops them in the moment. It shows in the record afterwards. |
| C. Permanent shared admin accounts | None. Admins just work. | Nothing extra. It is quick only because there is no approval step. | Fails open. Admin power sits unused and open all day, and a stolen account has it all the time. |

Question 1. Which option best fits the priorities? Pick one.

- A. Option A, second-person approval for every session
- B. Option B, short recorded session on request
- C. Option C, permanent shared admin accounts for everyone

Question 2. Which statement is the price you accept with the best option? Pick one.

- A. A false reason is not stopped at the moment.
- B. Every session waits for a second person, day or night.
- C. Admin power stays open all day, even when nobody needs it.
- D. Admin actions cannot be tied to a named person afterwards.

### Item 4. Who sets the logging rules

Several teams run services on the platform. Each service writes logs. The security team needs to search all logs in one place. Teams also have their own needs, such as alerts for their own faults. Three designs are offered.

What matters most:

- Every team's logs must arrive in one place in the same layout.
- A team must be able to add alerts for its own service without waiting.
- A team must not be able to turn off its own logs.

How to read these diagrams: one small picture per option. Boxes are parts, dashed boxes show who owns them, and each arrow shows what one part sends or does to another.

![Diagram of option A: teams send every change to one central team that owns the pipeline, fields and alert rules](img/SDI-5-diagram-1.png)

![Diagram of option B: each team has its own pipeline, alert rules and logs, and the security team searches across them](img/SDI-5-diagram-2.png)

![Diagram of option C: the central team owns the pipeline and required fields, each team owns its alert rules](img/SDI-5-diagram-3.png)

| Option | What it costs | What it protects | How it fails |
| --- | --- | --- | --- |
| A. One central team sets everything | Every change, even a team's own alert, goes through the central team's queue. | One layout and nothing is switched off. | Teams wait, then work around the process with their own side tools that nobody sees. |
| B. Each team sets its own pipeline | Search across teams needs extra work and layouts differ. | Teams move fast. | Fails open. A team can turn off or change logs by mistake and nobody else notices. |
| C. Central team owns the pipeline and the required fields. Teams own their own alert rules. | The central team must keep the required fields small and stable. Teams must follow the layout. | One place and one layout, and teams still act on their own service. | A team can write a bad alert rule. It should affect only its own alerts, not the shared logs. |

Question 1. Which option best fits the priorities? Pick one.

- A. Option A, one central team sets the pipeline, fields and alert rules
- B. Option B, each team sets its own pipeline, fields and alert rules
- C. Option C, central pipeline and fields, team-owned alert rules

Question 2. Which statement is the price you accept with the best option? Pick one.

- A. Teams wait in a queue for every change, even their own alerts.
- B. The central team must keep the required fields small and stable.
- C. Search across teams needs extra work and the layouts differ.
- D. A bad alert rule from one team stops other teams' logs from arriving.

### Item 5. The scanner at the boundary is down

Files that cross from a lower-trust network into the protected internal network pass through a scanning service first. The scanner has just stopped responding. Files are waiting. Two designs for this case are offered.

What matters most:

- Nothing unscanned may enter the protected internal network.
- Delays are acceptable. Waiting files are not urgent.

The designs as pictures. Boxes are parts, dashed boxes are the options, and each arrow shows what one part sends or does to another. The table below says what each option costs and protects.

![Scanner at the boundary is down, two designs side by side. In both the Scanner is shown as down.](img/SDI-5-diagram-7.png)

| Option | What it costs | What it protects | How it fails |
| --- | --- | --- | --- |
| A. Hold files until the scanner is back | Files queue up. Teams wait and may complain. | Nothing unscanned enters. | Fails closed. Transfers pause for as long as the scanner is down. |
| B. Let files through while the scanner is down and scan them later | Files can reach people before they are scanned. | Transfers continue. | Fails open. A harmful file may be opened before the later scan finds it. |

Question 1. Which option best fits the priorities? Pick one.

- A. Option A, hold files
- B. Option B, let files through and scan later

Question 2. Which statement is the price you accept with the best option? Pick one.

- A. Teams wait for their files for as long as the scanner is out.
- B. A harmful file may be opened before it is scanned.
- C. Held files are lost and must be sent again.
- D. Held files are released after a set time even if the scanner is still down.

### Item 6. The login service is down

The on-call team uses a status page that shows only whether each service is up or down. It shows no data, no names and no settings. The page is reachable only from the on-call network. The login service that checks who may view the page is down, which is part of why the on-call team needs the page. Two designs for this case are offered.

What matters most:

- On-call staff must see service health during a login outage.
- The page must not show data, names or settings.

The designs as pictures. Boxes are parts, dashed boxes are the options, and each arrow shows what one part sends or does to another. The table below says what each option costs and protects.

![Login service is down, two designs side by side. In both the Login service is shown as down.](img/SDI-5-diagram-8.png)

| Option | What it costs | What it protects | How it fails |
| --- | --- | --- | --- |
| A. Page refuses everyone when login is down | On-call staff are blind exactly when they need the page. | The page is never shown without a login check. | Fails closed. A login outage also removes the view of what else is broken. |
| B. Page stays visible on the on-call network when login is down | Anyone who can reach the on-call network can see up or down for each service. | On-call staff can see health during the outage. | Fails open. The page holds only up or down. |

Question 1. Which option best fits the priorities? Pick one.

- A. Option A, refuse everyone while login is down, no exceptions
- B. Option B, stay visible on the on-call network

Question 2. Which statement is the price you accept with the best option? Pick one.

- A. On-call staff cannot see health during the login outage.
- B. Anyone on the on-call network can read service status.
- C. The page now shows data and names.
- D. The status of the login service itself is hidden while login is down.

### Item 7. Releasing a change in two cases

A build pipeline can check a change in two ways. Both options are real designs. Which is right depends on the case. Quick checks are fast tests for common faults. Full checks are the complete set, including slow ones. There are two cases, and you answer for each.

The designs as pictures. Boxes are parts, dashed boxes are the options, and each arrow shows what one part sends or does to another. The table below says what each option costs and protects.

![Releasing a change, two designs side by side.](img/SDI-5-diagram-9.png)

| Option | What it costs | What it protects | How it fails |
| --- | --- | --- | --- |
| A. Full checks before every release | A release waits for every check, including the slow ones. | Everything is checked before it reaches production. | A release is late if a check is slow or broken. |
| B. Quick checks before release, full checks every night, release only if last night's full checks passed | A flaw that only the full checks find may be released and found the next night. | Releases stay fast and the full checks still happen regularly. | If last night's full checks did not run, the rule may block releases or allow a stale result. |

Case 1. A service is down because one line of configuration text for that service is wrong. The fix changes only that line. Last night's full checks passed. The priority is to restore service as fast as possible.

Case 2. A new component is being added that handles files crossing the boundary of the protected internal network. There is no deadline. The priority is to be sure nothing is wrong before it reaches production.

Question 1. For Case 1, which option best fits the priority? Pick one.

- A. Option A, full checks before every release, slow ones included
- B. Option B, quick checks now, full checks nightly

Question 2. For Case 2, which option best fits the priority? Pick one.

- A. Option A, full checks before every release
- B. Option B, quick checks now, full checks nightly

## Section 4. Takeaway

> **TAKEAWAY:** There is rarely one best design. Read what matters most, then pick the option whose cost you can accept and whose failure you can live with. When the priorities change, the best option can change too.
