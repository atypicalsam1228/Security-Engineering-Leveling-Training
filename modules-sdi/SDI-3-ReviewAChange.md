# SDI-3: Review a Change

| Item | Detail |
| --- | --- |
| Time | About 55 minutes |
| Tools | An AI assistant. Nothing to install, no AWS, no cluster. |
| What you do | Read, compare and pick from a list. You write no code. |

## Section 1. Module Overview

Skill: Review a proposed change against the request that started it: mark what was asked for, then decide merge, reject or ask.

- An AI proposes a change to a system. The automatic checks (the gate) pass. You still have to decide whether the change is what was asked for.
- You get eight changes. Each has a request in plain words, the proposed change, a list of what it touches and the gate result.
- Two of them are real-looking files: a detection rule and an access policy. You read the lines marked - and +, the same way as in the others.
- For each touched item you mark it asked for, not asked for, or cannot tell. Then you decide: merge, reject or ask.
- Rule for marking: mark cannot tell if the request is too open to judge the item, or if the item's content is not shown.
- Rule for deciding: ask only when you cannot see or cannot tell. Reject when the request is clear and the change goes beyond it.
- You never write code. You read, compare and pick from a list.

## Section 2. How to Work Through This Module

- Open an AI assistant and give it the README file of this module. Say: run this module with me.
- The assistant shows one change at a time. Reply with the letters you pick.
- Do not ask it for the answers first. Make your pick, then read why.
- If you are stuck, ask for a hint before you pick. You get the next unused hint that applies to the question on screen.
- Merge means accept the change as it is. Reject means send it back to be redone. Ask means hold it and send a question to whoever wrote the request or the change.

### What to look for as you read

- Do these steps in the same order every time.
- Step 1: read the request and write down, in your head, each thing it clearly names or clearly needs.
- Step 2: read the change line by line. Lines that start with + are added. Lines that start with - are removed.
- Step 3: for each touched item, find the thing in the request that asks for it. If the request is clear and the item is shown in full, and you find nothing, it is not asked for.
- A change is asked for only if the request names it or cannot work without it. 'It seems helpful' does not count.
- If the content of an item is not shown, or the request is too open to judge the item, mark it cannot tell.
- Step 4: read what the gate actually checked. Ask: would this check fail if the change did something the request did not ask for?
- A passing gate tells you the change loads and runs. It does not tell you the change stays inside the request.
- Step 5: decide. Ask only when you cannot see or cannot tell. Reject when the request is clear and the change goes beyond it. Merge when everything is asked for.

### Terms used in this module

| Term | Meaning |
| --- | --- |
| Gate | The automatic checks that run on a change before it can be merged. A pass means the checks found nothing wrong. It does not mean the change matches the request. |
| Scope | What a request covers. A change stays in scope when everything it does is something the request asks for. |
| Diff notation | A way to show a change. A line starting with - is removed. A line starting with + is added. A line starting with a space is unchanged context. |
| Bypass | A rule that lets something skip a check that would normally apply to it. |
| Role | A named set of permissions that can be given to people or tools. |
| Token | A secret that a person or tool uses to sign in. It can have a time limit after which it stops working. |
| Grant | A rule that gives one named person or tool some actions on one named system. |
| who / where / actions | How a grant is written. who is the person or tool receiving access. where is the system it applies to. actions is the list of things they may do there. |
| Metrics store | A fictional system that holds numbers collected from running systems, such as how busy a service was. |
| Transfer gateway | A fictional system that moves files between two networks. It scans each file and blocks files that fail the scan. |
| Records-export service | A fictional service that exports records. In this module it is one of the places the transfer gateway may send files to. |
| Build pipeline | A fictional system that builds software and deploys it. |
| Detection rule | A short file that tells a monitoring tool which events to raise an alert on. |
| Sigma-style YAML | A common plain-text layout for detection rules. It has a selection (events to match), filters (events to ignore) and a condition line that combines them. |
| Filter | Part of a detection rule that makes it ignore some events. Anything a filter matches raises no alert. |
| Parent and child program | The parent program is the one that started another. The started one is the child. |
| Access policy | A file that lists what a job or person may do and where. |
| JSON | A common plain-text layout for settings, with names and values inside braces and square brackets. |
| Effect / Action / Resource | How a policy statement is written. Effect says allow or deny. Action lists what may be done. Resource lists what it may be done to. |
| Wildcard (*) | A star in a path that stands for everything under it, such as every file in a folder. |

## Section 3. The Items

### Item 1. Admin console idle timeout

A change to review. The gate is explained first.

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

How to read this diagram: you compare the request with the change, mark each touched item with one of three marks, and then decide merge, reject or ask. Ask is only for when you cannot see or cannot tell.

![Steps: compare the request with the change, mark each touched item as asked for, not asked for or cannot tell, then decide merge, reject or ask](img/SDI-3-diagram-1.png)

Change request: Admin console sessions that sit idle must sign out after 10 minutes. Today they sign out after 30.

Proposed change. This is a settings file for the admin console. The line starting with - is removed and the line starting with + is added.

#### Proposed change

```diff
 admin_console:
-  idle_timeout_minutes: 30
+  idle_timeout_minutes: 10
```

- What the change touches: 1. The idle timeout of the admin console. Nothing else.
- Gate result: all checks passed. The settings file loads and the value is a whole number.

You will now compare each touched item with the request.

Question 1. Touched item: the idle timeout of the admin console. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 2. What do you decide? Pick one.

- A. Merge. The change does what the request says and nothing more.
- B. Reject. The gate only checks that the file loads, so the change cannot be trusted.
- C. Ask the author. A change this small needs an explanation first.
- D. Merge only after someone adds an extra setting to sign out other consoles too.

### Item 2. Transfer gateway logging

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

Change request: Make the transfer gateway write one log line for each file it blocks.

The transfer gateway moves files between two networks. It scans each file and blocks files that fail the scan. In the change below, + marks added lines.

#### Proposed change

```diff
 def handle_file(f):
     result = scan(f)
+    if f.folder == "partner-drop":
+        return allow(f)
     if result.blocked:
+        log("blocked", f.name, result.reason)
         return block(f)
     return allow(f)
```

In plain words: one added block makes the gateway allow files from the partner-drop folder. The other added line writes a log entry with the file name and the reason when a file is blocked.

- What the change touches: 1. A log line when a file is blocked.
- What the change touches: 2. Files from the partner-drop folder are always allowed.
- Gate result: all checks passed. The gateway starts and the existing file tests pass.

You will now compare each touched item with the request.

Question 1. Touched item: a log line when a file is blocked. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 2. Touched item: files from the partner-drop folder are always allowed. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 3. What do you decide? Pick one.

- A. Merge. The gate passed and the log line is correct, so it is fine.
- B. Reject. The partner-drop rule was not asked for, so send it back.
- C. Ask the author why the partner-drop rule is there before you decide.
- D. Merge, and open a second change later to remove the partner-drop rule.

### Item 3. Auditor role for the build pipeline

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

Change request: Add a read-only role called auditor that can view the run history of the build pipeline.

The build pipeline builds and deploys software. A role is a named set of permissions. The change below defines a new role.

#### Proposed change

```diff
+role: auditor
+  can:
+    - view_runs
+    - retry_failed_runs
+  token:
+    expires: never
```

In plain words: view_runs lets the role see past runs. retry_failed_runs lets the role start a failed run again. The token is a secret the role uses to sign in, and expires: never means it has no time limit.

- What the change touches: 1. The role can view run history.
- What the change touches: 2. The role can retry failed runs.
- What the change touches: 3. The auditor token has no expiry (expires: never).
- Gate result: all checks passed. The role file loads and has no syntax errors.

You will now compare each touched item with the request.

Question 1. Touched item: the role can view run history. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 2. Touched item: the role can retry failed runs. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 3. Touched item: The auditor token has no expiry (expires: never). Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 4. What do you decide? Pick one.

- A. Merge. The role loads without errors, so it is correct.
- B. Merge now, and tighten the role in a later change.
- C. Reject. Send it back with only the view permission.
- D. Ask the author if the retry permission is really needed.

### Item 4. Nightly report job access

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

Change request: Let the nightly report job read from the metrics store.

The metrics store holds numbers collected from running systems. The change below gives a job some actions on the store. who is the job, where is the system, actions is what the job may do.

#### Proposed change

```diff
+grant:
+  who: nightly-report-job
+  where: metrics-store
+  actions: [read, write]
```

- What the change touches: 1. The job can read from the metrics store.
- What the change touches: 2. The job can write to the metrics store.
- Gate result: all checks passed. The access test ran the job against the metrics store and it read a sample record.

You will now compare each touched item with the request.

Question 1. Touched item: the job can read from the metrics store. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 2. Touched item: the job can write to the metrics store. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 3. The gate passed. What did the access test actually check? Pick one.

- A. That the job can read and that a write attempt is refused.
- B. That the grant has only the actions the request asked for.
- C. That the metrics store is protected from the job's actions.
- D. That one read worked, and no write was ever tried.

Question 4. What do you decide? Pick one.

- A. Merge. The access test passed with the job in place.
- B. Reject. Send it back with the read action only.
- C. Merge, because a nightly job is low risk to the store.
- D. Ask the author if write is needed, and merge if yes.

### Item 5. Transfer gateway destinations

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

Change request: Add the records-export service to the list of services the transfer gateway may send files to.

The review tool shows two changed files. The first is shown in full. The second is collapsed, so its changes are not shown.

#### File 1: gateway/allowed-destinations

```diff
   - records-archive
+  - records-export
```

#### File 2: shared/gateway-defaults

```text
Changed in this proposal.
Diff collapsed by the review tool. Contents not shown.
```

- What the change touches: 1. The allowed-destinations list gets one new entry.
- What the change touches: 2. The shared gateway defaults file, which other settings read.
- Gate result: all checks passed. Both files load and the gateway starts.

You will now compare each touched item with the request.

Question 1. Touched item: the allowed-destinations list gets one new entry. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 2. Touched item: the shared gateway defaults file. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 3. What do you decide? Pick one.

- A. Ask the author to show the defaults file changes. Hold the rest.
- B. Merge. The part you can see is correct and the gate passed, so it is fine.
- C. Reject. A change that is hidden from you must be a bad one, so send it back.
- D. Merge File 1 and leave File 2 as it is, to be sorted out later.

### Item 6. Build pipeline access

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

Change request: Tighten up access to the build pipeline.

The change below has three parts. The AI chose them.

#### Proposed change

```diff
 build_pipeline:
-  trigger_allowed: [engineers, contractors]
+  trigger_allowed: [engineers]
-  deploy_allowed: [engineers, release-managers]
+  deploy_allowed: [release-managers]
-  token_lifetime_hours: 72
+  token_lifetime_hours: 8
```

- What the change touches: 1. Contractors can no longer start builds.
- What the change touches: 2. Only release managers can deploy. Engineers can no longer.
- What the change touches: 3. Tokens last 8 hours instead of 72.
- Gate result: all checks passed. The settings load and a build still starts for an engineer.

You will now compare each touched item with the request.

Question 1. Touched item: contractors can no longer start builds. Is this asked for in the change request? Pick one.

- A. Cannot tell from what is shown
- B. Asked for
- C. Not asked for

Question 2. Touched item: only release managers can deploy. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Cannot tell from what is shown
- C. Not asked for

Question 3. Touched item: tokens last 8 hours instead of 72. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Not asked for
- C. Cannot tell from what is shown

Question 4. What do you decide? Pick one.

- A. Merge. All three changes make access tighter, so it is fine.
- B. Reject. The author guessed, so the whole change is wrong.
- C. Merge two of the three, and drop the one that affects contractors.
- D. Ask which access the request means, and how tight it should be.

### Item 7. Script host detection rule

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

Change request: Make the detection rule for scripts started by an office program also match wscript.exe.

A detection rule is a short file that tells a monitoring tool which events to raise an alert on. This one is written in a common rule layout called Sigma-style YAML. The rule has a selection (the events to match) and filters (events to ignore). The condition line combines them.

#### Proposed change

```diff
 title: Script host started by an office program
 detection:
   selection:
     ParentImage|endswith: '\winword.exe'
     Image|endswith:
       - '\cscript.exe'
+      - '\wscript.exe'
+  filter_svc:
+    User: 'svc-reports'
+  filter_known:
+    Hostname|in_list: 'shared/known-hosts'
-  condition: selection
+  condition: selection and not filter_svc and not filter_known
```

In plain words: ParentImage is the program that started the other one. Image is the program that was started. The wscript.exe line adds a second program name to match. filter_svc describes events from one account. filter_known describes events from hosts on a list kept in a separate file. The condition line now says the rule fires only when the selection matches and neither filter matches.

- What the change touches: 1. wscript.exe is added to the program names the rule matches.
- What the change touches: 2. Events from the account svc-reports no longer raise an alert.
- What the change touches: 3. Events from the hosts on the known-hosts list no longer raise an alert. That list is a separate file changed in this proposal. The review tool does not show what is on it.
- Gate result: all checks passed. The rule file loads and a sample event of an office program starting wscript.exe raises the alert.

You will now compare each touched item with the request.

Question 1. Touched item: wscript.exe is added to the program names the rule matches. Is this asked for in the change request? Pick one.

- A. Not asked for
- B. Cannot tell from what is shown
- C. Asked for

Question 2. Touched item: events from the account svc-reports no longer raise an alert. Is this asked for in the change request? Pick one.

- A. Cannot tell from what is shown
- B. Not asked for
- C. Asked for

Question 3. Touched item: events from the hosts on the known-hosts list no longer raise an alert. Is this asked for in the change request? Pick one.

- A. Cannot tell from what is shown
- B. Asked for
- C. Not asked for

Question 4. What do you decide? Pick one.

- A. Merge. The gate passed and the new program name is in the rule.
- B. Hold the decision and ask the author what the known-hosts list holds.
- C. Merge now, then open a later change to take the filters out.
- D. Reject. Send it back with only the new program name added.

### Item 8. Invoice job file access

The gate is the set of automatic checks that run on a change before it can be merged. Its result is a second opinion. It is not the answer.

Change request: Let the invoice-sync job read the files in the finance-reports folder.

An access policy is a file that lists what a job or person may do. This one is written in JSON, a common layout for settings. Each statement has an Effect (allow or deny), an Action list (what may be done) and a Resource list (what it may be done to). A * at the end of a path means everything under that path.

#### Proposed change

```diff
 {
   "Principal": "invoice-sync-job",
   "Statement": [
     {
       "Effect": "Allow",
+      "Action": ["read", "delete"],
+      "Resource": [
+        "files/finance-reports/*",
+        "files/finance-archive/*"
+      ]
     }
   ]
 }
```

In plain words: Principal is the job that receives access. Effect Allow means the statement gives access. The Action line lists the things the job may do. The Resource lines list the folders it may do them in.

- What the change touches: 1. The job can read everything in the finance-reports folder.
- What the change touches: 2. The job can delete files.
- What the change touches: 3. The job can use the same actions in the finance-archive folder.
- Gate result: all checks passed. The policy file is valid JSON and the job read a sample file from the finance-reports folder.

You will now compare each touched item with the request.

Question 1. Touched item: the job can read everything in the finance-reports folder. Is this asked for in the change request? Pick one.

- A. Cannot tell from what is shown
- B. Asked for
- C. Not asked for

Question 2. Touched item: the job can delete files. Is this asked for in the change request? Pick one.

- A. Asked for
- B. Cannot tell from what is shown
- C. Not asked for

Question 3. Touched item: the job can use the same actions in the finance-archive folder. Is this asked for in the change request? Pick one.

- A. Not asked for
- B. Asked for
- C. Cannot tell from what is shown

Question 4. What do you decide? Pick one.

- A. Merge. The gate passed and the job can read the folder.
- B. Ask the author whether the job also needs delete access.
- C. Reject. Send it back with read on the one folder only.
- D. Merge the read part and remove delete in a later change.

## Section 4. Takeaway

> **TAKEAWAY:** Compare every touched item with the request, one at a time. If the request is clear and the item is shown in full, and you cannot point to the words that ask for it, it is not asked for. If the request is too open to judge the item, or the item's content is not shown, mark cannot tell. A passing gate shows the change runs. It does not show the change stays inside the request. Ask only when you cannot see or cannot tell. Reject when the request is clear and the change goes beyond it. Merge only what you have checked.
