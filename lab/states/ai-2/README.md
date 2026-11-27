# AI-2 start state: Check a Model File Before You Use It

Applied by `lab start` / `lab reset` in file-name order. `.sh` files run with bash and must be idempotent;
.yaml/.json files are applied with `oc apply -f`. Files in `reset.d/` run first on `lab reset` only.

Implemented: the files listed below.
- 10-clean.sh runs the same removal as lab reset (reset.d/10-remove-ai-2-work.sh): it deletes the learner's working folder
  /workspace/ai-2, so a model file, key pair or signing password from an earlier run is never picked up.
- 20-check-tools.sh changes nothing; it checks that cosign, jq, openssl, python3 (3.7 or later) and curl are in lab shell
  and that /workspace is writable.
- 30-reference.sh copies ref/version-a.txt and ref/version-b.txt (the two AI-written versions of the hash check: a reads the file in the folder it was given, b always reads the approved folder) to /workspace/ai-2/ai-versions/, where Step 3 reads them.
- The module needs no cluster resource. The learner makes everything else: the stand-in model file and its record
  (Step 1), the key pair, signature and bundle (Step 2), the loader and the choice of hash check (Step 3), and the tampered copies (tests).

Still needed (live cluster or lab build): see TODO.md.

Prerequisites: GRC-4 Evidence Signing (the idea only; this state does not need GRC-4's objects). Scripts here have not been
run on a live cluster. Shared helpers: ../_common/lib.sh.
