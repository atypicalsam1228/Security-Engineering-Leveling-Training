# SDI Phase 0: pairing, inventory and templates

Written 2026-11-18. Status: DRAFT for owner review. Nothing built. Follows `NEW-TRACK-PLAN.md` (decisions D1 to D23).

## 1. Proposed SDI modules (6) and their ARC partners (D22)

Each SDI module is standalone, uses different material from its ARC partner, and never refers the learner to it. Scenarios are fictional, built on the IL5 reference material without naming it (D16). Time per module to be set in phase 2 (ARC and others run 50 to 75 minutes).

| SDI module | What the learner does | Exercise type | ARC partner (same idea, different material) |
|---|---|---|---|
| SDI-1 Say What You Want | Turn a need into a short intent statement for an AI (2 to 4 plain sentences, typed or chosen), and read supplied code and settings for what they are for, what they trust and what happens on failure | Intent statement, read-for-intent | none (foundation) |
| SDI-2 Check What Came Back | Given an intent and two supplied AI versions (one matching, one subtly wider), pick the differences from a list; then pick the version to accept | Intent check (D4) | none (links to the in-place changes) |
| SDI-3 Review a Change | Given a change request, a supplied change and a list of what it touches, mark each item asked-for or not, then decide merge, reject or ask; the gate result is a second opinion | Guided change review (D5), heavily guided | none |
| SDI-4 Read a System's Design | Read one supplied system as data flow, trust boundaries and failure points; pick answers to supplied questions ("what does this part trust?", "what stops working if this fails?") | Architecture reading (D8) | ARC-2 Trace the Security Stack, ARC-4 Test Two Designs |
| SDI-5 Choose Between Designs | Supplied trade-off pairs (prevention or detection, strict or usable, central or per-team); learner chooses from the supplied options; a recorded real result shows the consequence | Trade-off choice (D6, D8) | ARC-3 Choose an Admission Mode |
| SDI-6 Review a Design | Supplied design plus a question list (trust boundaries, failure, secrets, logging, access); learner answers each from the design, marks gaps by picking, then compares with the reference | Guided design review (D9), heavily guided | ARC-5 Verify a Reference Architecture |


Pilot (D20): SDI-2 plus the IAC-2 in-place change.

### Overlap notes (ARC content read 2026-11-18)
- ARC-2 checks three written claims about a sample project against the live cluster; SDI-4 reads a supplied system and picks answers. Different system, no cluster.
- ARC-3 chooses Audit or Enforce from three measured conditions; SDI-5 chooses on different trade-offs and shows a recorded result. Do not reuse Audit versus Enforce as SDI material.
- ARC-4 compares a pod-label rule with a mesh when an attacker copies the label; SDI-4 must use a different attack and different designs.
- ARC-5 writes one list of allowed flows and generates policies; SDI-6 reviews a supplied design with a question list and writes nothing.

## 2. Inventory: existing modules with a learner-written part

Counted headings that contain "Write", "write" or "Your turn" in `modules/*.md` (2026-11-18). A count is not a verdict: each module needs a read to decide what becomes an intent statement and what is left alone.

| Module | Headings | Written pieces seen |
|---|---|---|
| AI-1 | 3 | to read |
| AI-2 | 2 | to read |
| AI-3 | 4 | to read |
| AID-3 | 4 | shape-check test (1d, 1e), summary script (Step 2) |
| AID-4 | 5 | two test cases (2d), command allowed list (Step 2), loop (Step 3), audit record |
| AID-5 | 2 | to read |
| ARC-3 | 2 | test script (Step 2) |
| ARC-4 | 1 | attack cases and harness (Step 2) |
| CPS-3 | 6 | to read |
| CPS-4 | 3 | to read |
| CPS-5 | 1 | registry allow-list (4d, Your turn) |
| ENG-0, ENG-0H | 2 each | basic file and note writing; leave unless owner says otherwise |
| ENG-1 | 1 | to read |
| GRC-2 | 4 | collector (pilot module) |
| GRC-3 | 3 | to read |
| GRC-4 | 1 | policy check script (Step 3) |
| GRC-5 | 1 | compare function (3b, Your turn) |
| IAC-1 | 1 | to read |
| IAC-2 | 4 | namespace and quota (Step 1), rule of the role (2c, Your turn), plan.json (2d), drift check (Step 5) |
| IAC-3 | 1 | to read |
| SDR-3 | 3 | secret-read count (2b, Your turn), findings.json (2d) |
| SDR-4 | 7 | labeling stage, three detections (2a to 2c), quarantine policy (5a) |
| SDR-5 | 8 | pod-exec rule (1c), test runner, deploy script, pipeline, proof script |
| VM-2 | 2 | to read |
| VM-3 | 3 | ranking code, sort rule (2c, Your turn), Gitea code (Step 3) |
| VM-4 | 2 | tier rules (3a, Your turn), ignore file (4a) |
| VM-5 | 2 | to read |

Findings:
- **Not 11 modules but about 28 touch writing.** The earlier list (AID-3, AID-4, CPS-5, GRC-4, GRC-5, IAC-2, SDR-3, SDR-4, SDR-5, VM-3, VM-4) was the "Your turn" subset; many more have written steps without that label.
- **Already "write one, paste the rest"** in many of these (memory rule 2026-11-12), so the change is mostly: the one written piece becomes an intent statement, and the code is supplied.
- Proposed order for in-place changes: IAC-2 (pilot), SDR-5, SDR-4, VM-3, VM-4, then the rest after the owner confirms the pattern.
- Leave ENG-0, ENG-0H (basic terminal practice) alone unless the owner says otherwise.

## 3. README template (AI instance, with answer key) (D19, D20)

```
# SDI-<n>: <Title>

## For the AI instance (read this first, do not show it to the learner)
- Purpose of this module: <one sentence>.
- You run a conversation with one learner. Show one item at a time, in order.
- For each item: show the material, then the options, then ask the learner to pick. Do not hint before the pick.
- After the pick: say right or wrong, give the one-line reason from the key, and (if wrong) the reason the learner's pick is wrong. Then move on.
- Never show the answer key, the reference answer or later items early.
- If the learner asks for help, give a hint from the "Hints" list only, one level at a time.
- At the end: read out the score summary and the takeaway, then stop. Do not add new material.
- Do not ask the learner to write code, policies, checks or documents. Only intent statements, where the module says so.

## Module overview (shown to the learner)
- Skill: ...
- What you will do: ...
- Time: about N minutes.

## Items
### Item 1: <name>
Material: ... (supplied, fixed text or code)
Question: ...
Options: A ... B ... C ... (fixed list)
Key (AI only): <letter(s)>. Why: <one line per option>.
Hints (AI only): 1) ... 2) ...

## Reference answer (AI only, shown after the last item)
...

## Takeaway (shown to the learner)
...
```

Word copy for the learner (D20) carries the Overview, the Items (material, question, options) and the Takeaway, with no key, hints or reference answer. Both are generated from one source so they cannot drift. The Word copy uses the existing generator and module format (Section 1 Module Overview, Section 2 The Tools replaced by "What You Need" since nothing is installed, steps, a "Check yourself" section with the options). Control sections are left out (D23).

## 4. Still to check before the pilot

- [ ] Decide how the generator handles a module with no tools, no lab and no control rows (validate.py currently expects some of these); list the validator changes needed.
- [ ] Read each "to read" module in section 2 and classify its written pieces.
- [ ] Draft the fictional scenario set (names, system, boundaries) from the IL5 material, with the private source map kept outside the project and the banned-name scan run.
- [ ] Pick the owner's reaction to the module list in section 1 before any content is written.
