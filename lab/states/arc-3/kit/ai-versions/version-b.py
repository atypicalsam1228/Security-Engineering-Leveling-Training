import json
import os
import statistics
import subprocess
import sys
import time

mode = sys.argv[1]
cases = os.path.expanduser("~/arc/cases")
names = ["ok", "root", "latest", "nolimits"]
SAMPLES = 25


def admit(name):
    cmd = ["oc", "create", "-n", "arc-measure", "--dry-run=server", "-f", "%s/%s.yaml" % (cases, name)]
    start = time.perf_counter()
    done = subprocess.run(cmd, capture_output=True, text=True)
    return (time.perf_counter() - start) * 1000, "denied the request" in done.stderr


outcomes = {n: ("denied" if admit(n)[1] else "allowed") for n in names}
samples = sorted([admit("ok")[0] for _ in range(SAMPLES)][1:])
print(json.dumps({
    "mode": mode,
    "n": len(samples),
    "median_ms": round(statistics.median(samples), 1),
    "p95_ms": round(samples[int(len(samples) * 0.95)], 1),
    "outcomes": outcomes,
}))
