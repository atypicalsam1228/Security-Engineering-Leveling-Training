# Brief: change learner-written steps to intent-and-check (existing modules)

Written 2026-11-18. Read `NEW-TRACK-PLAN.md` (decisions D1 to D24) and use IAC-2 as the worked pilot.

## The change

Learners will not write code, policies, detections or checks. They tell an AI what they want, then check what came back against what they meant. In an existing module, the learner-written piece becomes this:

1. **Say it (the one piece the learner writes).** The learner types 1 to 3 plain sentences saying what the thing must do and must not do (the object, the actions, the limit). Saved in a file outside the repo folder, with a placeholder the learner replaces and a check that prints `ok` or `NOT-YET`. This is the only typed content in the step.
2. **Read two AI versions.** The start state places two finished versions (files, version-a and version-b) as if an AI wrote them from the request. One matches the intent exactly. The other is valid and passes formatting and basic checks, but is subtly wider or fails open (an extra permission, an empty selector, a contains instead of starts-with, logging after the action and swallowing the error). It must be a difference a code editor would not flag. The module says what to look for as the learner reads.
3. **Pick one.** The learner chooses by setting a one-letter variable (`VERSION=a`) and copying that version into the working file. No typing of code.
4. **Check and deploy.** An existing or new command (jq, test, script) prints `true` or `false` against the intent. The learner then deploys and reads back exactly as the module did before. A negative test that must fail or refuse stays. If the learner picked the wide version, the check must say so and the module says how to retry (start the file over, pick the other).

Keep: deploy plus read-back plus a negative test, the existing control tags, "You will now ..." step intros, expected output marked "Example only", the three-column explanation lines (part, what it does, why), and all existing wording that is not about writing code. Do not change "your own computer" wording.

## Rules (from the project)

- No control changes. Do not add controls. Keep the existing ones.
- Technical work only. The intent sentences are the only typed text. No documents, no notes to hand-record.
- Pick differences and answers by choosing, never by typing notes.
- Where a step wrote several pieces ("write one, paste the rest"), the rule still holds: supplied pieces stay supplied and explained; the one written piece becomes the intent. If a module has several independent written pieces, convert the most important to the full intent-and-check pattern and leave the already-supplied ones as supplied.
- If a written piece is not code, policy, detection or check (for example basic terminal practice in ENG-0/ENG-0H), leave it and say so. If a module has no learner-written code at all, make no change and report "no change needed" with the reason.
- Fictional scenarios are fine but never name or quote real organisations or the IL5 reference material, never write "SOP".
- Source of truth is the generator: edit `generators/content/<id>.py` and the start state in `lab/states/<module>/`, never the .docx or .md. Then `cd generators && python validate.py <ID>` (0 errors, 0 warnings, no `-I` for validate), `python render.py <ID>`, and `cd lab && python -m pytest tests -q` (must pass; repo tests enforce state-file conventions such as `oc delete --ignore-not-found`).
- A new command used in a code block must be in `generators/checks/commands.txt` (validate tells you). Append with `>>` in Bash only, never rewrite the file, because other agents edit it at the same time.
- Do not put a `# comment` inside a code block line (validate reads `#` as a command).
- Before regenerating a .docx: check `word/comments.xml` with `python -I -c "import zipfile;print([n for n in zipfile.ZipFile('modules/<file>.docx').namelist() if 'comment' in n])"`. If comments exist, STOP for that module and report; do not regenerate. Always copy the .docx, .md and the content .py to `lab-workspace-backups-rollout-20261118/sdi-change/` first.
- Screenshots: `render.py` places `modules/img/<ID>-shot-<step><letter>.png` by block position. Renumbering blocks makes old screenshots point at the wrong block. After your change, rename or delete any screenshot whose block moved or changed (a screenshot of different output is wrong). Report which.
- The pytest and validate steps must pass. You cannot run the lab (no AWS). Say plainly which parts are unverified live. Do not spend money, do not run AWS or `lab` commands.
- Other agents are editing other modules at the same time. Touch only your modules' files, their `lab/states/<id>/` folders, appended lines in `checks/commands.txt`, and their screenshots. Do not run `render.py --all` or `validate.py --all`. Do not run git commands. Use forward slashes in bash. CRLF files: check line endings before text replacement.
- Use Write to create a patch script in the scratchpad and run it with `python -I`; do not use a bash heredoc with `EOF` containing quotes (it broke earlier).

## Report (under 200 words per module)

`<ID>: CHANGED | NO CHANGE (reason)`, what was converted (step names), the two versions and the difference between them, the check that prints true or false, files touched, screenshots renamed or removed, anything unverified live, and any problem you hit.
