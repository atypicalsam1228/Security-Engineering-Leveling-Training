import json
import subprocess
import sys

PROBE = (
    "import urllib.request as u\n"
    "try:\n"
    "    print(u.urlopen('http://db:8080', timeout=5).status)\n"
    "except Exception as e:\n"
    "    print(getattr(e, 'code', 'fail'))"
)


def probe(ns, source):
    cmd = ["oc", "exec", source, "-n", ns, "-c", "app", "--", "python3", "-c", PROBE]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return done.stdout.strip() or "error"


def run(ns, cases):
    codes = {c["name"]: probe(ns, c["from"]) for c in cases}
    leaks = [c["name"] for c in cases if c["attack"] and codes[c["name"]] == "200"]
    legit = all(codes[c["name"]] == "200" for c in cases if not c["attack"])
    return {"codes": codes, "leaks": leaks, "legit_ok": legit}


cases = json.load(open(sys.argv[1]))
print(json.dumps({ns: run(ns, cases) for ns in sys.argv[2:]}, indent=2))
