"""Tests a picked root_pods function on four sample deployments, without a cluster. Usage: check_pick.py FILE
Prints true when the function lists exactly the deployments that do not require non-root on every container."""
import json
import os
import sys

SAMPLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture.json")
EXPECTED = ["legacy-batch", "mixed-sidecar"]

sample = json.load(open(SAMPLE))


def oc_json(*args):
    return sample


scope = {"oc_json": oc_json}
exec(open(sys.argv[1]).read(), scope)
answer = scope["root_pods"]()
print(str(answer["total"] == 4 and answer["names"] == EXPECTED).lower())
