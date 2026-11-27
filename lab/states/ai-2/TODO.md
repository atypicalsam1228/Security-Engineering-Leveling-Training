# TODO: start state for AI-2 (Check a Model File Before You Use It)

The module lists no lab needs (it uses no cluster resource). The lines below cover what the start state does and what a live run must confirm.

+ [done] 1: working folder removal at start and on reset (10-clean.sh, reset.d/10-remove-ai-2-work.sh).
+ [done] 2: tool and workspace check (20-check-tools.sh).
- [lab-build] 3: lab shell image has cosign 3.1.4, jq, openssl, python3 and curl (lab/image/Dockerfile installs them; confirm in the built image).
- [live] 1: cosign generate-key-pair with COSIGN_PASSWORD set writes cosign.key and cosign.pub in the current folder without a prompt.
- [live] 2: cosign sign-blob --yes --key --use-signing-config=false --tlog-upload=false --bundle, and verify-blob --insecure-ignore-tlog=true, work in lab shell as they do in the GRC-4 pipeline image.
- [live] 3: python3 in lab shell is 3.7 or later (capture_output); the module text and loader run on the image's python3.
- [live] 4: the run of Steps 1 to 3 and the three tests behaves as the module states (the load that must succeed, and the two refusals).
