# AID-3 start state: AI-Assisted Automation Under Review

Applied by `lab start` / `lab reset` in file-name order. `.sh` files run with bash and must be idempotent.

Implemented: the files listed below.
- 10-ensure-stub.sh calls ../aid-2/10-ensure-stub.sh. The stub model service lives in aid-2/stub/ (one copy).
- 20-pipelines-and-gate.sh installs the pipelines operator if needed, creates project build, the gitea-clone secret,
  the config map ai-review-gate (from review_gate.py) and the Pipeline ai-script-review.
- 30-gitea-ai-tools-repo.sh creates repo ai-tools with ailog.py (the supplied Loki helper: log_event, push, query) and seed_fixture.py (eight known sign-in events for Step 5) and scope.py (the supplied query scope check for Step 5) on main, protects main with required status context ai-script-review,
  and adds branch bad-summarizer (a summarizer that fails the gate). ailog.py and seed_fixture.py are files in this folder; the AID-4 kit reuses ailog.py.
- The stub serves logql-good, logql-wrongfield and logql-wide (Step 5 drafts). check_query.py is written by the learner and is not part of the start state.
- 40-ai-versions.sh copies ref/shape-a.py and ref/shape-b.py to /workspace/aid-3/ai-versions/, outside the repository folder: the two AI-written versions of shape.py the learner chooses between in Step 1. shape-a.py refuses a count of true; shape-b.py is valid and passes the four supplied tests, but accepts a count of true (isinstance treats true as a whole number). The fifth test (tests/test_boolean.py) is supplied in the module and tells them apart.
- review_gate.py is the review gate: compiles, secret scan, banned calls, required log and parse calls, at least
  4 negative tests, runs unittest. Tested locally with python3.

Still needed: see TODO.md. Nothing here has run on a live cluster.
