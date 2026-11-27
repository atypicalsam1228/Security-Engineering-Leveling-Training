"""Tests the approved-registry rule in validate-images.yaml against the intent "only a name that STARTS with an approved registry".
Standard library only (runs on the lab shell's python3). It reads the file; it never talks to the cluster.
Prints one line for each name tested, then true when the rule handles all of them as the intent says, and false otherwise.
Kyverno image patterns: * matches any run of characters, ? one character, and | means or.
"""
import fnmatch
import os
import re
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "validate-images.yaml"
REGISTRY = os.environ.get("REGISTRY_HOST", "")
SAMPLES = [
    ("registry.access.redhat.com/ubi9/ubi-minimal:9.5", True),
    (REGISTRY + "/team/app:1.0", True),
    ("docker.io/registry.access.redhat.com/ubi9/ubi-minimal:9.5", False),
    ("quay.io/" + REGISTRY + "/team/app:1.0", False),
]


def approved_pattern(text):
    for part in re.split(r"(?m)^    - name: ", text):
        if part.startswith("approved-registry"):
            images = re.findall(r'(?m)^\s*- image: "(.*)"\s*$', part)
            return images[-1].replace("${REGISTRY_HOST}", REGISTRY) if images else ""
    return ""


def admitted(pattern, image):
    return any(fnmatch.fnmatchcase(image, alt.strip()) for alt in pattern.split("|"))


def main():
    if not REGISTRY:
        sys.exit("REGISTRY_HOST is not set. Run this inside lab shell.")
    try:
        pattern = approved_pattern(open(PATH, encoding="utf-8").read())
    except OSError as err:
        sys.exit("Cannot read " + PATH + ": " + str(err))
    if not pattern:
        sys.exit("No approved-registry rule with an image line in " + PATH)
    right = 0
    for image, want in SAMPLES:
        got = admitted(pattern, image)
        right += got == want
        print("%-6s %-8s %s" % ("allow" if want else "refuse", "admitted" if got else "refused", image))
    print("true" if right == len(SAMPLES) else "false")
    sys.exit(0 if right == len(SAMPLES) else 1)


main()
