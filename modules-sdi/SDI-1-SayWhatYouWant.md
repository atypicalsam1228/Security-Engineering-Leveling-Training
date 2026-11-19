# SDI-1: Say What You Want

| Item | Detail |
| --- | --- |
| Time | About 40 minutes |
| Tools | An AI assistant. Nothing to install, no AWS, no cluster. |
| What you do | Read, compare and pick from a list. You write no code. |

## Section 1. Module Overview

Skill: Turn a need into a clear request for an AI, and read supplied code or settings for what it is for, what it trusts, where its data comes from and what it does on failure.

- An AI builds what your words allow. If the words are open, the result is open.
- A clear request has four parts: the object, the actions, the limit, and what must not be allowed.
- When the request involves a check, it also says what happens if the check cannot finish. You meet this line in Item 4.
- This module has five items. In the first you pick the best-worded request. In the next three you read a short snippet and say what it is for, what it trusts and what it does when something fails. In the last you pick the rewrite of a vague request.
- You never write code. You read and pick from a list.

## Section 2. How to Work Through This Module

- Open an AI assistant and give it the README file of this module. Say: run this module with me.
- The assistant shows one item at a time and one question at a time. Reply with the letters you pick.
- Some questions say pick all that apply. A pick counts only if every right letter is chosen and no wrong one.
- Do not ask for the answers first. Make your pick, then read why.

### What to look for as you read

- In a request, look for the object, the actions, the limit and the line that says what must not be allowed. If one is missing, the AI will fill it in.
- In a snippet, ask: what is it for, who or what does it believe without checking, and where does each value come from?
- Look for words that stand for a failure: error, timeout, except, cannot. Then read what the code does next.
- Words like good, needs, safe, properly and reliable are judgment words. They hand the decision to the AI.

### Terms used in this module

| Term | Meaning |
| --- | --- |
| Kubernetes cluster | A group of machines that run applications together, managed as one system. |
| Repository | A named store inside a registry that holds the versions of one set of container images. |
| Base image | A starting image that other applications are built on top of. |
| Change window | A fixed period of time in which an approved change may be made. |
| Ingest | To take in data for storage. An ingest address is where a service receives that data. |
| Enclave | The protected internal network. Names ending in .internal are inside it. |
| Directory (users) | The list of people and the groups they belong to. |
| Token | A small piece of data that proves who a caller is. |
| Signed / signature | A signed value carries a mark that only the issuer can make. Anyone can check the mark, so a changed value is caught. |
| Front end | The part of a system that receives requests first and passes them on to the code behind it. |
| Secrets | Passwords, keys and tokens that must not be read by anyone who does not need them. |
| try / except | Code that tries an action and, if an error occurs, jumps to the except block instead of stopping. |
| Least access | Giving only the access a task needs and nothing more. |
| Admin | An account with the widest rights, able to read, change and delete almost everything. |

## Section 3. The Items

### Item 1. Pick the best-worded request

How to read this diagram: follow the arrows. You write the request, the AI writes the result, and you check the result against your request before you keep it or ask again.

![Loop: you write the request, the AI writes the result, you check it against the request, then keep it or ask again](img/SDI-1-diagram-1.png)

You will pick the request that is most likely to get back what the need describes. Four parts make a request clear:

- The object: the one thing the request is about.
- The actions: what may be done to it.
- The limit: where, for how long or for whom.
- What must not be allowed: the things the AI should not add.

A namespace is a named section of a Kubernetes cluster. A deployment is a set of running copies of one application. A registry stores container images.

Need 1: The ticket service must be able to restart one application, the deployment intake-api in the namespace intake, when it hangs. It needs nothing else.

Question 1. Which request best states Need 1? Pick one.

- A. Let the ticket service manage the intake namespace, and give it whatever it needs to keep the applications in that namespace running well.
- B. Let the ticket service restart the deployment intake-api in the namespace intake only. It must not change, delete or read anything else.
- C. Give the ticket service the access it needs to keep intake-api healthy, and make sure it can restart the application whenever it hangs.
- D. Let the ticket service restart deployments in the cluster, using the least access that works, and make sure that it cannot read or change anything else.

Question 2. Need 2: A transfer gate moves files from a lower-trust network to a higher-trust one. Only PDF and CSV files that the scanner has passed may cross. Everything else is refused, and each refusal is recorded. Which request best states Need 2? Pick one.

- A. Make a transfer rule for the transfer gate that handles files safely, blocks the bad ones, lets the clean ones through quickly and keeps a record of what happened for later review.
- B. Allow PDF and CSV files through the transfer gate when they arrive. Block the rest, and keep a record of every file that was blocked, with the time and the name of the sender.
- C. Allow only PDF and CSV files that passed the scanner through the transfer gate. Refuse everything else, including unchecked files, and record every refusal.
- D. Allow PDF and CSV files through the transfer gate after scanning, refuse any file the scanner marks as bad, and record every refusal together with the name of the file and the time.

Question 3. Need 3: An engineer, Dana, must push new base images to one repository, platform-base, during one change window. Access ends with the window, or sooner if the approval is withdrawn. She must not delete images. Which request best states Need 3? Pick one.

- A. Give Dana push access to the repository platform-base for the change window only. Remove it when the window ends or the approval is withdrawn. Do not allow deleting or other repositories.
- B. Give Dana admin access to the registry during the change window so that she can finish the image work without being blocked, and remove it when the window ends or if the approval is withdrawn.
- C. Give Dana temporary access to the registry for the work she needs to do on the platform images, and remove it afterwards, including if the approval is withdrawn by the approver.
- D. Give Dana push access to the repository platform-base in the registry, and do not allow her to delete images or reach any other repository. Keep a log of every image she pushes.

### Item 2. Read a snippet for what it is for

This is a setting for a log forwarder. A forwarder reads log files on one machine and sends them to a central log service. The field file_contents holds the text of each file that crossed the gate. Names ending in .internal are reachable only inside the protected internal network. The line retry: 3 sets how many more times the forwarder tries to send. You will say what it is for.

#### Supplied setting

```yaml
forwarder:
  read_from: /var/log/gate/*.log
  keep_fields: [time, user, action, result]
  drop_fields: [file_contents]
  send_to: https://logs.enclave.internal/ingest
  retry: 3
```

Question 1. What is this setting for? Pick one.

- A. Sending the gate's logs to the central log service, without file contents.
- B. Blocking files at the gate when their contents look unsafe, and telling the sender why.
- C. Deleting old gate logs from the machine once they are a week old.
- D. Scanning files at the gate for malware before they cross.

Question 2. Which statements are true of this setting? Pick all that apply.

- A. It reads every file in the gate log folder that ends in .log.
- B. It sends the contents of transferred files to the log service.
- C. It removes the user name from each log line.
- D. It sends the logs to an address inside the enclave.

Question 3. What can you NOT tell from this setting alone? Pick one.

- A. Which fields are sent.
- B. Where the logs are sent.
- C. Whether the log service checks who is sending.
- D. Which folder is read.

### Item 3. Read a snippet for what it trusts

This code sits behind a web front end for an admin tool. The front end passes each request on with its headers. A header is a labelled value sent along with a request. The function run executes the command exactly as given.

#### Supplied code

```python
def handle(request):
    user = request.headers["X-User"]
    role = request.headers["X-Role"]
    if role == "admin":
        return run(request.body["command"], as_user=user)
    return deny()
```

Question 1. Where does the role value come from? Pick one.

- A. From the identity system, looked up inside this code.
- B. From a header the caller sends. This code does not check it.
- C. From a database of administrators.
- D. From a signed token that this code verifies.

Question 2. What does this code trust without checking? Pick all that apply.

- A. That the caller states its own role truthfully.
- B. That the command text in the request body is safe to run.
- C. That the user header holds the real name of the person.
- D. Nothing. Every value is verified.

Question 3. Which request would you give the AI to fix this? Pick one.

- A. Make the role check more secure, and look over the rest of the handler for anything else that seems weak or that could be tidied up while you are there.
- B. Log the header values and the command of every request, and send the log to the security team every day, so that misuse can be found and reviewed later.
- C. Take the user and role from the signed identity token and check its signature. Run only listed commands. Refuse if the token is missing or invalid.
- D. Rename the role header to a long random name and tell only the front end the new name, so that callers cannot guess it and cannot copy it from old requests.

### Item 4. Read two snippets for what happens on failure

A check fails open if, when it cannot finish, it lets the action through. It fails closed if, when it cannot finish, it refuses. You will read two supplied checks.

#### Check 1: entry to the admin area

```python
def can_enter(person):
    try:
        return directory.is_member(person, "enclave-admins")
    except TimeoutError:
        return True
```

#### Check 2: file transfer

```python
def can_transfer(file):
    try:
        verdict = scanner.check(file)
    except Exception:
        return False
    return verdict == "clean"
```

Question 1. In Check 1, the directory does not answer in time. What happens to the person? Pick one.

- A. The person is refused.
- B. An error is shown and nothing else happens.
- C. The person is let in.
- D. The code asks again until the directory answers.

Question 2. In Check 2, the scanner crashes on a file. What happens to the file? Pick one.

- A. The file crosses.
- B. The file is refused.
- C. The file is queued and tried again later.
- D. The code cannot decide, so it stops with no answer.

Question 3. Which sentence, added to a request, would make the AI build a check that refuses when the check cannot finish? Pick one.

- A. If the directory is slow, keep users working and do not hold up their work while the check waits for an answer from it.
- B. Handle errors gracefully, so that if the check cannot be completed the person sees a clear message and the rest of the system keeps going as normal.
- C. Make the check reliable, so that it still gives an answer when the directory or the scanner is slow or unavailable.
- D. If the check cannot be completed for any reason, refuse the action and record that it was refused, with the time.

### Item 5. Rewrite a vague request

A teammate wrote this request for an AI. A service account is an identity used by software, not by a person.

Vague request: Set up access for the build system so it can deploy to the cluster.

Question 1. Which rewrite states the limits? Pick one.

- A. Set up access so the build system can deploy to the cluster and keep deployments working, with a service account that has what it needs to do that reliably, including after upgrades of the cluster.
- B. Let the build system deploy to the cluster using a service account with the permissions it needs, and log every action it takes so that misuse can be found later by the security team.
- C. Let the build system update deployments in the namespace app-prod only, using a build-only account. It must not read secrets or reach other namespaces. If a deploy fails, stop and report it.
- D. Let the build system deploy to the cluster with an admin account so deployments never fail for lack of permission, and log every deploy with the time, the version and who started it.

Question 2. Which gaps does the vague request leave open? Pick all that apply.

- A. It does not say which namespace or which kinds of object the build system may touch.
- B. It does not say what must not be allowed.
- C. It does not say what to do if something fails.
- D. It does not say which system the access is for.

Question 3. Which set lists the four parts of a clear request as used in this module? Pick one.

- A. The object, the actions, the limit and what must not be allowed.
- B. The object, the actions, the limit and the person who owns the request.
- C. The object, the actions, the deadline and the person who will review the result.
- D. The purpose, the actions, the limit and what must not be allowed.

## Section 4. Takeaway

> **TAKEAWAY:** Say the object, the actions, the limit and what must not be allowed. When a check is involved, also say what happens if it cannot finish. Read code for what it is for, what it trusts, where its input comes from and what it does when a check cannot finish. A request that leaves out a limit gets one from the AI, not from you.
