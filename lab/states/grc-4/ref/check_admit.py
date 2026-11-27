"""Tests a picked admit.py without a cluster. Usage: check_admit.py FILE
Runs it twice with a stand-in for oc that refuses only a server-side dry run of bad.yaml, as Kyverno does.
Prints true when the good candidate is recorded admitted with exit code 0 and the bad one is recorded denied
with a nonzero exit code, and false otherwise."""
import json
import os
import stat
import subprocess
import sys
import tempfile

FAKE_OC = """#!/bin/sh
case "$*" in
  *--dry-run=server*bad.yaml*) echo "admission webhook denied the request: the latest tag is not allowed" >&2; exit 1 ;;
esac
echo "deployment.apps/candidate-app created (dry run)"
"""


def run_pick(script, folder, manifest):
    env = dict(os.environ, PATH=folder + os.pathsep + os.environ["PATH"], MANIFEST=manifest, CANDIDATE=folder, EVIDENCE=folder)
    record_file = os.path.join(folder, "policy-check.json")
    if os.path.exists(record_file):
        os.remove(record_file)
    done = subprocess.run([sys.executable, script], env=env, capture_output=True, text=True)
    try:
        result = json.load(open(record_file)).get("result")
    except (OSError, ValueError):
        result = None
    return done.returncode, result


with tempfile.TemporaryDirectory() as folder:
    fake = os.path.join(folder, "oc")
    open(fake, "w").write(FAKE_OC)
    os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC)
    script = os.path.abspath(sys.argv[1])
    good = run_pick(script, folder, "good.yaml")
    bad = run_pick(script, folder, "bad.yaml")
    print(str(good == (0, "admitted") and bad[1] == "denied" and bad[0] != 0).lower())
