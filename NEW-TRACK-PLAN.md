# Plan: reading and directing AI-written work (new local track + in-place changes)

Written 2026-11-18. Status: PLAN, nothing built. Track name: **SDI, Security Engineering Design and Intent** (owner, 2026-11-18).

## 1. Why

Security engineers will increasingly tell an AI what to build and then judge what comes back. The skill that matters is **intent**: state what you want, then check that what was produced does that, and no more. Reading code is how you check it. Architecture and trade-off knowledge is how you choose well.

## 2. Decisions already made (from the discussion on 2026-11-18)

| # | Decision | Source |
|---|---|---|
| D1 | Learners will not write detections, policies or checks. They instruct the AI, then check the result against their intent. | Owner |
| D2 | Teach intent-first reading: what is it for, what does it trust, what happens when it fails. | Owner: "1 and 2 are great" |
| D3 | No "find the hidden flaw" or "review AI output for flaws" exercises. Flaws vary too much and editors already flag them. What matters is intent. | Owner |
| D4 | Replace them with an **intent check**: the learner states intent, is given the AI's version, and finds where it differs from the intent (for example "read pods only" against a version that can also read secrets). The AI output is supplied in advance, one version that matches and one that is subtly wider, so the exercise is repeatable. | Agreed plan |
| D5 | A **guided change review**: supplied change request, supplied change, supplied list of what it touches. The learner marks each touched item as asked for or not asked for, then decides merge, reject or ask. The gate result is a second opinion, not the answer. Guidance is heavy: each module says exactly what to compare. Needs careful planning (section 6, phase 1). | Owner: "needs better explanation and planning" |
| D6 | Architecture: the module **supplies the trade-offs** and the learner chooses. No "defend your choice". | Owner |
| D7 | No decision-record writing. | Owner |
| D8 | Keep: the same system shown as data flow, trust boundaries and failure points (reading only); trade-offs in pairs (reading only). | Owner: "3 is good, 4 is good" |
| D9 | Keep: a design review, **heavily guided**: supplied design, supplied question list (trust boundaries, failure, secrets, logging, access), learner answers from the design, marks gaps, compares with a reference answer. | Owner |
| D10 | New track is separate and runs **entirely locally** (no AWS, no cluster). In-place changes to existing modules stay on the OpenShift lab. | Owner |
| D11 | Hybrid: a short separate track for the cross-cutting skills, plus a small in-place change to existing modules (code-writing becomes intent-writing). | Agreed |
| D12 | Pilot: IAC-2 (in place) and one new local module. | Proposed, not yet confirmed |
| D13 | Learner's own live AI assistant is optional, never graded. Graded work uses supplied AI output. | Agreed |
| D14 | Seeing the real consequence of a choice locally means recorded real output, not a live system. | Agreed |
| D15 | Intent statements are allowed (2 to 4 plain sentences, typed or chosen from a template). | Owner, 2026-11-18 ("Yes") |
| D16 | Supplied material **may be fictional**, but built on the IL5 reference material (SOP/SSP) as its basis, **never referenced directly**: no names, no document types, no quotes attributed to it. This overrides the contract line "no fictional company or story" for this track and its in-place changes. | Owner, 2026-11-18 |
| D17 | Trade-off content can live in both tracks (DIR and ARC). Avoid repeating the same exercise: ARC proves a trade-off on the cluster; DIR teaches the reading and choosing. | Owner, 2026-11-18 |
| D18 | Marking differences is done by picking from a supplied list, not by typing notes (confirmed by owner 2026-11-18: "pick from a list"). | Owner, 2026-11-18 |
| D20 | Two outputs per module: a README for the AI instance (runs the session, holds the answer key) and a Word copy for the learner (supplied material and option lists, no answer key). Pilot confirmed: IAC-2 plus one new local module (decision 6). | Owner, 2026-11-18 |
| D21 | Add a **security architecture design element** to the track: reading and choosing security architectures (zones and trust boundaries, where controls sit, defense in depth, failure behavior, secrets and access paths), using the supplied trade-offs (D6) and the guided design review (D9). Overlap with ARC-2 to ARC-5 is intended (D22). | Owner, 2026-11-18 |
| D24 | **No levels.** The leveling matrix and levels do not apply to SDI. | Owner, 2026-11-18 |
| D23 | **Controls do not matter in SDI.** SDI modules are not mapped to NIST controls: no control rows, tags, "What Each Control Is For" section or vault control lookup. If a module ever names a control, the vault review applies. Overrides the training-purpose rule that every step maps to a control, for this track only. | Owner, 2026-11-18 |
| D22 | **Deliberate overlap with ARC-2 to ARC-5.** The architecture element covers the same ideas as ARC (trace the stack, choose a mode from evidence, compare two designs, verify against a reference) but with **different material**, so the learner meets each idea twice, in two ways: ARC proves it on the cluster, SDI reads and chooses on supplied material. Each must be **standalone**: SDI needs nothing from ARC and ARC needs nothing from SDI, with no cross-references that a learner must follow. Supersedes the "do not repeat ARC" rule in section 3 and D17's "avoid repeating". | Owner, 2026-11-18 |
| D19 | **Delivery is a README per module**, not an app. Any AI instance reads the README and walks the learner through it in conversation: it shows the supplied material, the learner picks from the supplied list in chat, and the instance checks the pick against the answer key and explains. No quiz app, no `lab start`, no cluster. | Owner, 2026-11-18 |

## 3. Fit with what exists

- **ARC dimension overlap.** ARC-2 to ARC-5 already cover architecture with live evidence (trace the stack, choose Audit or Enforce from test results, test two designs, verify a reference architecture). The new track overlaps them on purpose (D22). Rule: ARC keeps "prove it on the cluster"; the new track teaches "read, judge, choose" on supplied material. Trade-offs appear in both tracks (D17, D22). In phase 0, pair each ARC module with an SDI module on the same idea and choose different material for each, and check neither depends on the other.
- **Modules that already have a learner-written part** (found by headings "Your turn": AID-4, CPS-5, GRC-5, IAC-2, SDR-3, SDR-4, SDR-5, VM-3, VM-4; also written pieces without that heading: GRC-4 `admit.py`, AID-3 shape test). This list is not proven complete: grep for other "write" steps in phase 0. These are the in-place changes.
- **Existing rule "write ONE, paste the rest"** (memory `feedback_write_one_paste_rest`): it already says learners will not write code by hand. D1 goes one step further: the one written piece becomes the **intent statement**, and the code is supplied.
- **Existing rule "training purpose"** (memory `feedback_training_purpose`): every step must configure or build a tool for a control, write and deploy something, or prove a control holds (read-back, negative test that must fail). So every new exercise must end with a check that runs and a negative case that must fail. See open decision 2.
- **Control mapping.** Every module is tied to NIST SP 800-53 Rev 5 controls. Candidate controls for this track are **UNVERIFIED** and must be taken from the vault, not from memory: change control and review of changes (CM-3 family), impact analysis (CM-4), security engineering principles (SA-8), security architecture (PL-8, SA-17), developer testing (SA-11). The vault review (`/rmf-vault review`) is mandatory before any control wording is written.

## 4. Module format and rules the new work must follow

From `MODULE-VERIFY-CHECKLIST.md` (A to F), `FORMAT-ROLLOUT-CHECKLIST.md`, `LAB-CONTRACT.md`, `generators/` and the memory notes.

- **Source and output.** Content in `generators/content/<id>.py` (a `MODULE` dict); `render.py` makes `modules/<ID>-<Slug>.docx` and `.md`; `order.py` `TRACK` sets the order and numbering; `validate.py` must show 0 errors and 0 warnings; `accuracy_auto.py` must pass. Never hand-edit the `.docx` or `.md`.
- **Structure.** Section 1 Module Overview (Skill, Tools, Security Function, one NIST row per control, a 3 or 4 bullet requirement); Section 2 The Tools plus concepts and Design decisions; Section 3 Implement in lettered steps; Section 4 Verify with at least one negative test; Section 5 What Each Control Is For; Section 6 Next Steps with Portability ("Using this in other environments", a 4 column table); collapsed Command List and Terms at the end.
- **Wording.** Step intros start "You will now ..."; bullets, one fact each; no paragraph over 3 lines; each step has a learning point and a one sentence takeaway; control text follows "The control asks the organization to ... This is done using:"; "How this meets the control" notes are 1 to 2 short sentences; expected output marked "Example only"; hover definitions for technical words; control tags in plain text.
- **Diagrams.** Each has a lab (test) setup caption that says what production does differently, a numbered reading, a key row of icons, node titles with a capital. **Lesson from GRC-5 (today):** tall diagrams print about 2 inches wide and are unreadable. Draw new diagrams wide (left to right), and check the placed size, not only the picture (`GRC-5-VISUAL-REVIEW-HANDOFF.md`).
- **Scope rules.** Technical work only: no documents or narratives to write (allowed for intent statements, D15); no real organization names and no direct reference to the IL5 reference material (alias rule, memory `feedback_no_real_refs_in_project`: never name the document type, never write "SOP" learner-facing); a fictional company or story is allowed for this track only, built on the IL5 material as its basis (D16); no numbers without a source; no "SOP" wording; compliance claims use only hard requirements with a source parameter and say "organization-defined" where NIST leaves it open. Plain language: say what each tool does.
- **Word files.** Before regenerating any `.docx`, look for `word/comments.xml`, read the comments and back the file up. Regenerating wipes them. Fix the generator source, not the document.
- **Variants.** If a module must also work for hosted learners, build it as a variant of the base (as `eng_0h.py` does, with mandatory SWAPS), not a copy. The new track is local, so "your own computer" wording is correct.

## 5. Lessons from this session that apply

- **Check before stating** (memory `feedback_check_before_stating`): verify files, state and counts before saying them.
- **Test learner-written parts with the reference answer**, in a separate pass. Starter text alone fails later steps for expected reasons and hides real bugs.
- **My test harness caused several false failures:** back-to-back module runs contaminate each other (reset first); a reset right after a change may hit a half-restarted system; prose in a reference file broke a test. Keep the harness honest and read the logs.
- **Start states and resets must be repeat-safe**, including on a system where the module never ran (CPS-2 reset failed; AI-3 re-applied an unchangeable pod; CPS-5 reset raced an API restart).
- **CRLF files** silently defeat naive text replacement (`order.py`, tests). Check line endings before editing.
- **On Windows** use Git Bash for scripts; Python's `bash` can resolve to WSL; run Python that reads generated data with `-I`.
- **Hosted lab cost**: teardown can time out on slow deletes; check for leftovers. Not relevant to the local track, which is the point of D10.

## 6. Plan and checklist

### Phase 0: decisions and facts (no building)
- [ ] Owner answers the remaining open decisions in section 7 (none).
- [ ] Check ARC-2 to ARC-5 content against the track outline; list what moves where.
- [ ] Grep every module for learner-written steps (headings and text such as "write", "type your", "replace the dots"); finish the in-place change list.
- [x] Control lookup: not needed (D23).
- [ ] Confirm `lab shell` and `lab start` work on a learner's computer with **no cluster** (no kubeconfig). If not, list the change needed (a local-only module flag, or start scripts that need no `oc`). `cmd_start` runs steps inside the tools container; check whether it requires a cluster before it gets there.
- [ ] Confirm what the local lab shell image already has for local checks (`jq`, `terraform` for plan JSON, `python3` 3.9, and so on) and what a supplied check may use.
- [ ] Write the README template (D19): sections for the AI instance (how to run the session, what to show, when to reveal the answer key, how to give feedback), then the learner material. Test it by having a fresh AI instance, given only the README, run a module with a person.
- [ ] Word copy for the learner (D20): built with the existing generators (`content/<id>.py`, `render.py`) so it matches the other modules; the answer key stays in the README only. Keep the README and the Word copy generated from one source so they cannot drift.

### Phase 1: design (paper)
- [ ] Define the exercise types and their fixed shapes, one page each:
  - [ ] Intent check (D4): intent, supplied matching version, supplied wider version, the check that exposes the difference, the negative case that must fail.
  - [ ] Guided change review (D5): change request, change, touched-item list, guidance script (what is shown, what is withheld), gate result as second opinion, decision, reference answer.
  - [ ] Trade-off choice (D6): context and priorities, supplied trade-off table, learner chooses, recorded real result shown.
  - [ ] Data flow, trust boundary and failure point reading (D8).
  - [ ] Trade-off pairs (D8).
  - [ ] Guided design review (D9): supplied design, question list, hints, reference answer.
- [ ] Choose the supplied material: fictional scenarios built on the IL5 reference material (D16), plus real lab systems where a check must run (gateway, plan gate, pipelines, Kyverno policies). Keep the private source map outside the project; cite by alias only; run the banned-name scan before anything is shared.
- [ ] Outline 4 to 6 modules (title, controls, steps, tests, minutes) and slot them into `order.py`.
- [ ] Write the in-place change pattern for existing modules: the "your turn" block becomes "state the intent, receive the supplied version, check it", then deploy and read back as before.

### Phase 2: pilot
- [ ] IAC-2: replace the learner-written rule with an intent statement and a supplied matching and wider version; keep the plan gate, the wildcard negative test and the drift check.
- [ ] One new local module (intent check, then guided change review).
- [ ] Run `validate.py`, `accuracy_auto.py`, render; vault review of control text.
- [ ] Run the module as a learner on a computer with no cluster (new track) and on the OpenShift lab (IAC-2), including the reference-answer pass and every negative test.
- [ ] Export through Word and read every page at full size. Check diagram size and page flow. Back up `.docx` first.
- [ ] Owner reviews the pilot before anything else is built.

### Phase 3: build the rest
- [ ] Remaining new modules, each passing the checklist in section 8.
- [ ] In-place changes to AID-3, AID-4, CPS-5, GRC-4, GRC-5, SDR-3, SDR-4, SDR-5, VM-3, VM-4 (and any found in phase 0), one at a time, re-running each module live after the change.

### Phase 4: catalog and docs
- [ ] `order.py` `TRACK` and numbering; the lab catalog and its tests (the catalog test expects a module count, now 32).
- [ ] `ENGINEERING-TRACK.md`, `MODULES.md`, `README.md`, `TOOL-REFERENCE.md` if tools are added.
- [ ] Local start states (if the track needs supplied files), with `TODO.md` and `README.md` as the other states have; run `lab/tests` in full.
- [ ] Rollout checklist rows for every new module (`FORMAT-ROLLOUT-CHECKLIST.md`).

## 7. Open decisions

Answered 2026-11-18: 1 (intent statements allowed, D15), 2 (pick from a list, D18), 3 (fiction allowed on IL5 basis, D16), 4 (trade-offs in both tracks, D17).


## 8. Acceptance checklist for every new or changed module

Use items A to F of `MODULE-VERIFY-CHECKLIST.md`, plus:

### G. Intent and reading (new)
- [ ] G1 Every exercise starts from a stated intent, not from "find the problem".
- [ ] G2 The learner never writes code, a policy, a detection or a check. Writing is limited to the intent (if decision 1 allows it).
- [ ] G3 The supplied AI output is fixed in the module, so every learner and every run sees the same thing. A matching version and at least one subtly wider version exist, and the wider one differs in a way an editor would not flag.
- [ ] G4 A check that runs (a supplied command or a form with a fixed answer key) shows the difference. A negative case must fail or refuse.
- [ ] G5 Learners mark things by choosing or running, not by writing notes.
- [ ] G6 A reference answer exists, is opened only after trying, and its text matches what the check really produces (test with the reference answer, as for IAC-2, SDR-5 and AID-3 today).
- [ ] G7 Guidance is heavy and explicit: each item says what to look at, and hints are given one step at a time.
- [ ] G8 Material is fictional or lab-based, built on the IL5 reference material without naming it or its document type; the banned-name scan is clean; the private source map stays outside the project.
- [ ] G9 For trade-offs: the module supplies the trade-offs; the learner chooses; no "defend your choice"; a recorded real result is shown after the choice.
- [ ] G10 For architecture reading: data flow, trust boundaries and failure points are drawn, and each question can be answered from the picture or text supplied.
- [x] G11 Not applicable to SDI (D23). If a control is named anyway, its wording comes from the vault.
- [ ] G12 Runs with no AWS and no cluster (new track). For in-place changes: still runs on the OpenShift lab and still ends with deploy, read-back and a negative test.

- [ ] G17 Each SDI architecture module has an ARC partner on the same idea but different material (different system, different numbers, different scenario); neither module refers the learner to the other.
- [ ] G13 The README runs with no tools but an AI instance and the learner: no install, no AWS, no cluster, no app. The Word copy contains no answer key.
- [ ] G14 The README opens with instructions to the AI instance: purpose, how to pace the session, show one item at a time, take the learner's pick, check it against the answer key, explain, and never reveal the key before the pick.
- [ ] G15 Every pick has a fixed list of options and a fixed key with a one-line reason for each wrong option, so different AI instances give the same verdict.
- [ ] G16 A fresh AI instance given only the README can run the module end to end (tested before release).

### H. Release
- [ ] H1 `validate.py` 0 errors and 0 warnings; `accuracy_auto.py` passes.
- [ ] H2 Only if a module names a control: `/rmf-vault review` run on that wording. Otherwise N/A (D23).
- [ ] H3 Word file checked for comments and backed up before regenerating; exported through Word; every page read at full size; diagram placed size checked.
- [ ] H4 Full `lab/tests` run passes; catalog count and order tests updated.
- [ ] H5 Run as a learner with the reference answers, in a separate pass from the starter-text pass; logs read, not just exit codes.
- [ ] H6 Any "your own computer" wording left as is for the existing modules; no change to ENG-0 or hosted variants unless asked.
- [ ] H7 Owner opened the Word file.

## 9. To-dos carried over from today (not part of this plan)
- Walk ENG-0H Steps 1 to 4 on a hosted lab (needs a rebuild, about 1 hour). `lab start eng-0` still prints "the lab command on your laptop" for hosted learners.
- GRC-5 visual fixes and the full-size page read: `GRC-5-VISUAL-REVIEW-HANDOFF.md`.
- Apply the 6pm and 7pm teardown schedules (written, not applied).
- Nothing from this session is committed.
