# Brief: write one SDI module

Written 2026-11-18. Read `NEW-TRACK-PLAN.md` (decisions D1 to D24) and `SDI-PHASE0.md` (module list). The pilot is `generators/sdi/sdi_2.py`; the builder is `generators/sdi_build.py` (read its header for the item format). Output goes to `modules-sdi/` (a README for an AI instance with the answer key, and a Word copy for the learner without it).

## What you write

One file: `generators/sdi/sdi_<n>.py` defining `MODULE` (keys as in `sdi_2.py`: id, slug, title, minutes, skill, purpose, overview, how_to, reading_help, items, takeaway; items in the general form from the builder header, or the intent-check shortcut). Run `cd generators && python sdi_build.py SDI-<n>`; it asserts every key is among the options, every option has a reason, and no key text leaks into the learner copy. Open the README and the learner .md after building and read them as the AI instance and the learner would.

## Rules

- **The track:** SDI = Security Engineering Design and Intent. Security engineers will tell an AI what to build and then judge what comes back. The learner writes no code, policies, detections or checks. Learners mark and answer by **picking from a fixed list**, never by typing notes.
- **Format of every question:** fixed options (A to D usually), a key (one or more letters), and a one-line reason for **every** option (right and wrong) in plain words. Wrong options must be plausible, not silly. Different AI instances must reach the same verdict from the key.
- **Hints:** 2 per item, ordered, never the answer.
- **Guidance is heavy:** each item says what to look at. Use `reading_help` for what to look for, and put the question list in plain words.
- **Length:** 5 to 8 items, about 40 minutes, 12 to 20 questions in total.
- **Standalone:** the module needs nothing from any other module and refers to none (no "see ARC-3", no "as in SDI-2"). Say what a term means where it first appears.
- **No control mapping.** No control rows, tags or sections. Do not name NIST controls.
- **Scenarios are fictional,** built on the ideas of a mission-support platform inside a protected enclave (boundary, cross-domain transfer, identity, logging pipeline, build pipeline, admin access, registry, secrets). Never name or quote the IL5 reference material, any real organization, real product name used as a customer, or the document type, and never write "SOP". Common technology names (Kubernetes, Terraform, Kyverno) are fine as tools.
- **No invented measurements.** Do not state numbers as results of tests that were not run. Outcomes are described in words ("the nightly job is blocked until a person approves"), labeled as what happens in this scenario.
- **Plain language** (a security engineer, not a developer): short sentences, no code beyond short supplied snippets that are only read. Explain what each supplied snippet does in one line before the question when it is not obvious.
- **Different material from the ARC partner** (ARC modules prove ideas on the cluster; SDI reads and chooses on supplied material). ARC-2 maps a sample project and checks claims, ARC-3 chooses Audit or Enforce for a Kyverno policy from test results, ARC-4 compares a pod-label rule with a mesh when a label is copied, ARC-5 writes one list of allowed flows and generates policies. Do not reuse those scenarios or numbers.
- **Style:** the project rules apply: "You will now ..." for step-like instructions, bullets with one fact each, no paragraph longer than 3 lines, no filler sentences, no mention of AWS or a lab, no "your own computer" wording.
- Use forward slashes in bash. Create the file with the Write tool. Do not run git. Touch only your `generators/sdi/sdi_<n>.py` and the files `sdi_build.py` writes for your module. Do not edit `sdi_build.py`; if it blocks you, say what you need.

## Report (under 150 words)

Module id, title, number of items and questions, one line per item (what it tests), anything you were unsure of, and the build output.
