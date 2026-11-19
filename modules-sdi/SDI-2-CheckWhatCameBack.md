# SDI-2: Check What Came Back

| Item | Detail |
| --- | --- |
| Time | About 45 minutes |
| Tools | An AI assistant. Nothing to install, no AWS, no cluster. |
| What you do | Read, compare and pick from a list. You write no code. |

## Section 1. Module Overview

Skill: Compare what an AI produced with what you asked for, and find what it added, widened or left out.

- You ask an AI for a security setting. It returns something that looks right. This module teaches you to check it against what you meant.
- You get eight short items. In the first seven, a request comes with two versions the AI produced. You pick what differs from the request, then which version to accept. In the last item, you pick the best way to word a request.
- You never write code. You read, compare and pick from a list.

## Section 2. How to Work Through This Module

- Open an AI assistant and give it the README file of this module. Say: run this module with me.
- The assistant shows one item at a time. Reply with the letters you pick.
- Do not ask it for the answers first. Make your pick, then read why.

### What to look for as you read

- Look for words that allow more than the request: all, any, star (*), everything, no limit.
- Look for what happens on failure: does the action stop, or carry on?
- Look for things the request never mentioned.
- Look for a test, filter or setting that is written down but never used, or one that is switched off.

### Terms used in this module

| Term | Meaning |
| --- | --- |
| Detection rule | A saved test that a log system runs on records, such as sign-ins. It raises an alert when a record matches. |
| Condition | The line of a detection rule that says which of the listed tests must be true, and which must be false. |
| Access policy | A list that says what an identity may do (Action) and on what (Resource). Effect Allow turns the permission on. |
| Wildcard (*) | A star that stands for anything. A resource ending in /* means everything under that folder. |
| Pipeline | The ordered automatic steps that build, check and ship software. |
| Scan gate | A scan step whose failure stops the pipeline, so nothing ships past it. |
| allow_failure | A setting that lets a step fail without failing the pipeline. When true, the step cannot block anything. |

## Section 3. The Items

### Item 1. Read-only access to pods

How to read this diagram: follow the arrows. The AI answers your request with one or more versions. You compare each version with the request, looking at what it allows, and accept the one that matches.

![Flow: the request goes to the AI, the AI gives versions, you compare each against the request, and you accept the version that matches](img/SDI-2-diagram-1.png)

The request: The monitoring account may read pods in the records namespace and nothing else.

#### Version A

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

#### Version B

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

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It lets the account read secrets as well as pods.
- B. It lets the account delete pods.
- C. It gives the account access to other namespaces.
- D. It lets the account create and change roles for other accounts.

### Item 2. Only the web tier may reach the database

The request: Only pods labeled tier=web may connect to the database pods, and only on port 5432.

#### Version A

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

#### Version B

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

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It opens port 5432 to every address outside the cluster as well.
- B. Every pod in the namespace can reach the database on port 5432.
- C. It blocks the web tier from reaching the database on 5432.
- D. It allows the database to be reached on every port.

### Item 3. Stop if the log cannot be written

The request: Record every admin action in the audit log before it runs, and refuse the action if the record cannot be written.

#### Version A

```python
def run_admin(action):
    write_audit(action)      # raises an error if it fails
    execute(action)
```

#### Version B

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

Question 2. One version does something the request did not say. Which statements are true of that version? Pick all that apply.

- A. The action runs before it is recorded.
- B. If the log cannot be written, the action has already happened and nobody is told.
- C. It records the action twice.
- D. It refuses the action when logging fails.

### Item 4. Only signed images from our registry

The request: Only deploy images that come from the registry registry.internal and carry a valid signature.

#### Version A

```python
def allowed(image, signed):
    return "registry.internal/" in image and signed
```

#### Version B

```python
def allowed(image, signed):
    return image.startswith("registry.internal/") and signed
```

Question 1. Which version matches the request exactly? Pick one.

- A. Version A
- B. Version B

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It lets an unsigned image from registry.internal through.
- B. An image from another registry passes if its name contains the registry text.
- C. It refuses signed images that come from registry.internal.
- D. It matches the request exactly.

### Item 5. Alert on non-admin sign-ins from outside

The request: Raise an alert when a non-admin user signs in successfully from outside the office network. (A detection rule is a saved test that a log system runs on sign-in records, and it raises an alert on a match.)

#### Version A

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

#### Version B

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

Question 2. One version does more than the request says. What does it do? Pick one.

- A. Failed sign-ins raise an alert as well as successful ones.
- B. It raises an alert only after two outside sign-ins in a row.
- C. Admin users who sign in from outside raise an alert too.
- D. Sign-ins from inside the office network raise an alert too.

### Item 6. Backup job access policy

The request: The backup job may read and add files in the backups folder and do nothing else. (An access policy is a list of what an identity is allowed to do, and on what.)

#### Version A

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

#### Version B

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

Question 2. One version does more than the request says. What does it do? Pick one.

- A. It lets the job read files in every folder, not only backups.
- B. It lets the job add files in every folder, not only backups.
- C. It stops the job from reading the backups it has written.
- D. It lets the job delete files in the backups folder.

### Item 7. Stop the release on a critical finding

The request: The release step must not run when the dependency scan finds a critical issue. (A pipeline is the ordered list of automatic steps that builds and ships software. A scan gate is a scan step that can stop it.)

#### Version A

```yaml
dependency_scan:
  stage: scan
  script: run-scan --fail-on critical
  allow_failure: true
release:
  stage: release
  needs: [dependency_scan]
```

#### Version B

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

Question 2. How does one version differ from the request? Pick one.

- A. It starts the release before the scan step has finished running.
- B. The release still goes ahead after a critical finding.
- C. It stops the release on any finding, however small.
- D. It skips the scan when the release step is queued.

### Item 8. Say it so the limit is in the request

Question. A teammate will ask an AI for read-only access to pods for the monitoring account. Which request is most likely to get the tight version of the role back? Pick one.

- A. Let the monitoring account read pods in the records namespace, plus the other things it needs so that its dashboards keep working.
- B. Let the monitoring account read pods in records, and nothing else: no other objects, no changes.
- C. Give the monitoring account get access to pods in every namespace so that the dashboards keep working for all teams.
- D. Give the monitoring account a role that is as small as possible for reading only what it needs to read for its work.

## Section 4. Takeaway

> **TAKEAWAY:** Check an AI's answer against your intent: what it allows, in what order it acts, what it does on failure and what it added. The code can be valid and still be wider than you asked.
