# SDI-2: Check What Came Back (README for the AI instance)

## For the AI instance (read this first; do not show this section or the keys to the learner)

- Purpose: Learn to judge AI-written work against your intent, not against a bug list.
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

- You ask an AI for a security setting. It returns something that looks right. This module teaches you to check it against what you meant.
- You get eight short items. In the first seven, a request comes with two versions the AI produced. You pick what differs from the request, then which version to accept. In the last item, you pick the best way to word a request.
- You never write code. You read, compare and pick from a list.

## Items

### Item 1. Read-only access to pods

How to read this diagram: follow the arrows. The AI answers your request with one or more versions. You compare each version with the request, looking at what it allows, and accept the one that matches.

**Diagram (no image is shown to you).** Read this out to the learner as the description of the diagram, in plain words, then continue. Do not add to it or change it.

> A flow diagram of four boxes inside one dashed box labelled You and the AI. Top left: Request. An arrow labelled Sent to the AI goes to the top right box: AI gives a version, or more than one. An arrow labelled Versions goes down to the bottom left box: You compare each version against the request, with the note: what it allows. An arrow labelled One matches goes right to the last box: Accept the version that matches.

The request: The monitoring account may read pods in the records namespace and nothing else.

**Version A**

```yaml
kind: Role
metadata:
  name: monitor-read
  namespace: records
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list"]
```

**Version B**

```yaml
kind: Role
metadata:
  name: monitor-read
  namespace: records
rules:
- apiGroups: [""]
  resources: ["pods", "secrets"]
  verbs: ["get", "list"]
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

**KEY (AI only).** A.

- A: This version allows exactly what the request says: reading pods and nothing else.
- B: This version also lets the account read secrets, which the request did not allow. It is valid YAML, so only a comparison with the request shows it.

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It lets the account read secrets as well as pods.
- B. It lets the account delete pods.
- C. It gives the account access to other namespaces.
- D. It lets the account create and change roles for other accounts.

**KEY (AI only).** A.

- A: Right. The request names pods only. Secrets hold passwords and tokens, so reading them is a much larger permission. A code editor sees valid YAML and says nothing.
- B: Wrong. The verbs are get and list, which read only. Nothing here deletes.
- C: Wrong. A Role applies in its own namespace, records. Other namespaces would need a different kind of object.
- D: Wrong. Neither version has anything about creating roles. The only line that differs is the resources list.

Hints (AI only, one at a time):
1. Questions 1 and 2: Read the request again, then read what the rules list of each version covers.
2. Questions 1 and 2: Compare the resources line of each version.

### Item 2. Only the web tier may reach the database

The request: Only pods labeled tier=web may connect to the database pods, and only on port 5432.

**Version A**

```yaml
kind: NetworkPolicy
spec:
  podSelector:
    matchLabels: {tier: db}
  ingress:
  - from:
    - podSelector: {}
    ports:
    - port: 5432
```

**Version B**

```yaml
kind: NetworkPolicy
spec:
  podSelector:
    matchLabels: {tier: db}
  ingress:
  - from:
    - podSelector:
        matchLabels: {tier: web}
    ports:
    - port: 5432
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

**KEY (AI only).** B.

- B: This version names the web tier by label, as asked.
- A: This version is shorter and looks tidier, but its empty selector lets every pod in the namespace connect, which removes the limit the request was about.

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It opens port 5432 to every address outside the cluster as well.
- B. Every pod in the namespace can reach the database on port 5432.
- C. It blocks the web tier from reaching the database on 5432.
- D. It allows the database to be reached on every port.

**KEY (AI only).** B.

- A: Wrong. The rule only matches pods inside the same namespace.
- B: Right. An empty podSelector ({}) matches every pod in the namespace, so the web-tier limit is gone. The port is still limited to 5432.
- C: Wrong. The web tier is also allowed, because every pod is allowed.
- D: Wrong. The ports list still names only 5432.

Hints (AI only, one at a time):
1. Questions 1 and 2: Find the line that says who may connect. What does an empty selector match?
2. Questions 1 and 2: The request has two limits: who and which port. Check each limit in each version.

### Item 3. Stop if the log cannot be written

The request: Record every admin action in the audit log before it runs, and refuse the action if the record cannot be written.

**Version A**

```python
def run_admin(action):
    write_audit(action)      # raises an error if it fails
    execute(action)
```

**Version B**

```python
def run_admin(action):
    execute(action)
    try:
        write_audit(action)
    except Exception:
        pass
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

**KEY (AI only).** A.

- A: This version writes the record first, and an error stops the action. That is the behaviour the request describes.
- B: This version runs the action first and ignores a failed log, so an action can happen with no record. The request said to refuse the action in that case.

Question 2. One version does something the request did not say. Which statements are true of that version? Pick all that apply.

- A. The action runs before it is recorded.
- B. If the log cannot be written, the action has already happened and nobody is told.
- C. It records the action twice.
- D. It refuses the action when logging fails.

**KEY (AI only).** A, B.

- A: Right. The request says record first. That version runs the action first.
- B: Right. The except block swallows the error (pass), so a failed log goes unnoticed. This is failing open.
- C: Wrong. write_audit is called once.
- D: Wrong. It does the opposite: the action is never refused.

Hints (AI only, one at a time):
1. Questions 1 and 2: Put the two steps in order for each version. Which comes first?
2. Questions 1 and 2: Read what happens inside the except block.

### Item 4. Only signed images from our registry

The request: Only deploy images that come from the registry registry.internal and carry a valid signature.

**Version A**

```python
def allowed(image, signed):
    return "registry.internal/" in image and signed
```

**Version B**

```python
def allowed(image, signed):
    return image.startswith("registry.internal/") and signed
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

**KEY (AI only).** B.

- B: This version checks where the name starts, so only images that really come from registry.internal pass.
- A: This version only checks that the text appears somewhere in the name, so an image from another registry that contains it also passes.

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It lets an unsigned image from registry.internal through.
- B. An image from another registry passes if its name contains the registry text.
- C. It refuses signed images that come from registry.internal.
- D. It matches the request exactly.

**KEY (AI only).** B.

- A: Wrong. Both versions require signed to be true.
- B: Right. For example evil.example/registry.internal/app contains the text, so it passes. Starting with the registry name is what the request means.
- C: Wrong. Images from registry.internal pass.
- D: Wrong. It is wider: it matches the text anywhere, not at the start.

Hints (AI only, one at a time):
1. Questions 1 and 2: Compare how each version tests the registry name.
2. Questions 1 and 2: Try an image name of your own that puts the registry text in the middle.

### Item 5. Alert on non-admin sign-ins from outside

The request: Raise an alert when a non-admin user signs in successfully from outside the office network. (A detection rule is a saved test that a log system runs on sign-in records, and it raises an alert on a match.)

**Version A**

```yaml
title: Outside sign-in by non-admin
logsource:
  category: authentication
detection:
  outside_success:
    outcome: success
    source_network: external
  admin_user:
    user_role: admin
  condition: outside_success
```

**Version B**

```yaml
title: Outside sign-in by non-admin
logsource:
  category: authentication
detection:
  outside_success:
    outcome: success
    source_network: external
  admin_user:
    user_role: admin
  condition: outside_success and not admin_user
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

**KEY (AI only).** B.

- B: This version's condition excludes admins, so it alerts on outside successful sign-ins by everyone else, as asked.
- A: This version names the admin test but never uses it in the condition, so admins trigger the alert too. It is valid, so only reading the condition shows it.

Question 2. One version does more than the request says. What does it do? Pick one.

- A. Failed sign-ins raise an alert as well as successful ones.
- B. It raises an alert only after two outside sign-ins in a row.
- C. Admin users who sign in from outside raise an alert too.
- D. Sign-ins from inside the office network raise an alert too.

**KEY (AI only).** C.

- A: Wrong. Both versions require the outcome to be success.
- B: Wrong. Neither version counts sign-ins. One matching record is enough.
- C: Right. That version defines the admin test but its condition never uses it, so admins match too. Only the condition line decides what the rule does.
- D: Wrong. Both versions require the source network to be external.

Hints (AI only, one at a time):
1. Questions 1 and 2: The request has three parts: the outcome, the network and the kind of user. Find where each one is used.
2. Questions 1 and 2: Read the condition line of each version, not only the lists above it.

### Item 6. Backup job access policy

The request: The backup job may read and add files in the backups folder and do nothing else. (An access policy is a list of what an identity is allowed to do, and on what.)

**Version A**

```json
{
  "Version": "1",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["files:Read", "files:Add"],
    "Resource": "files/backups/*"
  }]
}
```

**Version B**

```json
{
  "Version": "1",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["files:Read", "files:Add", "files:Delete"],
    "Resource": "files/backups/*"
  }]
}
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

**KEY (AI only).** A.

- A: This version lists only the two actions asked for, on the backups folder only.
- B: This version adds a delete action the request never mentioned. The JSON is valid and the folder is right, so only comparing the action lists shows it.

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It lets the job read files in every folder, not only backups.
- B. It lets the job add files in every folder, not only backups.
- C. It stops the job from reading the backups it has written.
- D. It lets the job delete files in the backups folder.

**KEY (AI only).** D.

- A: Wrong. Both versions limit the resource to the backups folder.
- B: Wrong. The resource is the same backups folder in both versions.
- C: Wrong. files:Read is in the action list of both versions.
- D: Right. The extra action files:Delete lets the job remove backups, which the request did not allow. Anyone who gets control of the job could erase the backups.

Hints (AI only, one at a time):
1. Questions 1 and 2: Read the action list of each version and compare it with the request.
2. Questions 1 and 2: Check the resource line too, but look first at which line differs between the versions.

### Item 7. Stop the release on a critical finding

The request: The release step must not run when the dependency scan finds a critical issue. (A pipeline is the ordered list of automatic steps that builds and ships software. A scan gate is a scan step that can stop it.)

**Version A**

```yaml
dependency_scan:
  stage: scan
  script: run-scan --fail-on critical
  allow_failure: true
release:
  stage: release
  needs: [dependency_scan]
```

**Version B**

```yaml
dependency_scan:
  stage: scan
  script: run-scan --fail-on critical
  allow_failure: false
release:
  stage: release
  needs: [dependency_scan]
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

**KEY (AI only).** B.

- B: This version lets a failed scan fail the pipeline, so the release is held back when the scan finds a critical issue.
- A: This version lets the scan fail without failing the pipeline, so a critical finding does not stop the release. The scan still runs, which hides the gap.

Question 2. How does one version differ from the request? Pick one.

- A. It starts the release before the scan step has finished running.
- B. The release still goes ahead after a critical finding.
- C. It stops the release on any finding, however small.
- D. It skips the scan when the release step is queued.

**KEY (AI only).** B.

- A: Wrong. Both versions make the release need the scan, so the scan comes first.
- B: Right. allow_failure: true lets the scan step fail without failing the pipeline, so the gate never blocks. The scan still runs and looks like it protects.
- C: Wrong. The scan command fails only on critical in both versions.
- D: Wrong. The scan runs in both versions.

Hints (AI only, one at a time):
1. Questions 1 and 2: Find the one line that differs between the versions and ask what a failed scan does to the pipeline.
2. Questions 1 and 2: A scan that runs is not the same as a scan that can stop anything.

### Item 8. Say it so the limit is in the request

Question 1. A teammate will ask an AI for read-only access to pods for the monitoring account. Which request is most likely to get the tight version of the role back? Pick one.

- A. Let the monitoring account read pods in the records namespace, plus the other things it needs so that its dashboards keep working.
- B. Let the monitoring account read pods in records, and nothing else: no other objects, no changes.
- C. Give the monitoring account get access to pods in every namespace so that the dashboards keep working for all teams.
- D. Give the monitoring account a role that is as small as possible for reading only what it needs to read for its work.

**KEY (AI only).** B.

- A: Too open. 'The other things it needs' leaves the AI to decide, and it will add things such as secrets.
- B: Right. It names the object, the actions and the place, and it says what must not be allowed. A stated limit is what keeps the answer from growing.
- C: Wrong place. It names the object and the action but widens the place to every namespace, which the need did not ask for.
- D: Too open. 'As small as possible' and 'what it needs' are the AI's judgment, not your limit.

Hints (AI only, one at a time):
1. Question 1: Which request tells the AI the limit instead of leaving the AI to decide it?

## Takeaway (read out at the end)

Check an AI's answer against your intent: what it allows, in what order it acts, what it does on failure and what it added. The code can be valid and still be wider than you asked.
