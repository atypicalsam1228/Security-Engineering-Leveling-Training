# TODO: start state for AI-1 (Put the Model Behind a Gateway)

+ [done] 1: stub model service (shared with aid-2).
+ [done] 2: clean start: reset.d removes the gateway objects and /workspace/ai-1 and keeps the stub.
- [live] 1: image registry.access.redhat.com/ubi9/nginx-124:1 exists and runs as non-root with a read-only root file system and the nginx command the module gives (the module marks the tag unconfirmed).
- [live] 2: image registry.access.redhat.com/ubi9/ubi-minimal:9.5 includes curl, and `oc run probe ... sleep infinity` starts on the cluster.
- [live] 3: OVN-Kubernetes enforces the NetworkPolicy stub-from-gateway-only, and a blocked request times out (curl code 000, exit status 28 passed through by oc exec).
- [live] 4: the ten-request burst test: with no rate rule all ten answers are 200; with the rule burst=2 nodelay the split is about 3 and 7 (429).
- [live] 5: client_max_body_size 1k answers 413 to the oversize body used in the tests.
