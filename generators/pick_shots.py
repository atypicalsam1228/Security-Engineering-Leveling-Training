"""Pick one real capture per step (and per test) for each module and render it into modules/img.

Usage: python pick_shots.py [ID ...]     (no ID = every module except ENG-0, which names its own)
Names: <ID>-shot-<step><letter>.png and <ID>-shot-test<n>.png; render.py picks them up by name.
"""
import re
import sys
from pathlib import Path

import capture_png as cp

ROOT = cp.ROOT
IMG = ROOT / "modules" / "img"
SKIP_SUFFIX = ("stacked", "retry", "rerun", "again", "diag", "prev", "usedefault", "placeholder", "patch", "sim", "redo", "with")
VERSION_RANK = ["-v3", "-r3", "-v2", "-r2", ""]
SENSITIVE = re.compile(r"(?i)(password\s*[:=]\s*\S{4,}|BEGIN [A-Z ]*PRIVATE KEY|[\w.+-]+@[\w-]+\.[\w.]+|eyJ[A-Za-z0-9_-]{10,}|AKIA[0-9A-Z]{16}|sha256:[0-9a-f]{20,}|xox[bp]-)")
STEP = re.compile(r"^(?:step|i)?(\d+)([a-z])(?:(-v3|-r3|-v2|-r2))?$")
TEST = re.compile(r"^(?:test|t|stept)-?(\d)(?:(-v3|-r3|-v2|-r2))?$", re.I)


def out_lines(path):
    _, out, _ = cp.parse(path)
    return [l for l in out if l.strip()]


def candidates(folder):
    steps, tests = {}, {}
    for f in folder.glob("*.txt"):
        stem = f.stem
        if any(s in stem for s in SKIP_SUFFIX):
            continue
        m = STEP.match(stem)
        if m:
            key, ver = m.group(1) + m.group(2), m.group(3) or ""
            steps.setdefault(key, {})[ver] = f
            continue
        m = TEST.match(stem)
        if m:
            tests.setdefault(m.group(1), {})[m.group(2) or ""] = f
    return steps, tests


def best(versions):
    for v in VERSION_RANK:
        if v in versions:
            return versions[v]


def choose(group, per_step):
    """Per step number keep the block with the most informative output (3 to 45 lines)."""
    picked = {}
    for key, versions in group.items():
        f = best(versions)
        n = len(out_lines(f))
        if n < 2:
            continue
        step = re.match(r"\d+", key).group() if per_step else key
        score = n if n <= 45 else 45 - (n - 45) * 0.1
        if step not in picked or score > picked[step][0]:
            picked[step] = (score, key, f)
    return {k: v[1:] for k, v in picked.items()}



HEADING = re.compile(r"^#{3,4} (?:(\d+[a-z])\. |Test (\d) )")
RERUN_FIRST = ("rr-", "-v3", "-r3", "-v2", "-r2")  # a later run of a step beats the first one


def sections(mod):
    """Module text per block: {"2a": "...", "test3": "..."} from the heading to the next heading, whitespace collapsed."""
    md = next(iter((ROOT / "modules").glob(f"{mod}-*.md")), None)
    if not md:
        return {}
    found, key, buf = {}, None, []
    for line in md.read_text(encoding="utf8").splitlines() + ["# end"]:
        if line.startswith("#"):
            if key:
                found[key] = re.sub(r"\s+", " ", " ".join(buf))
            m = HEADING.match(line)
            key, buf = (m.group(1) or f"test{m.group(2)}") if m else None, []
        else:
            buf.append(line)
    return found


def matches_text(path, flat):
    """True when every command line of the capture appears in the text of its block."""
    cmd, _, _ = cp.parse(path)
    return all(re.sub(r"\s+", " ", c.strip()) in flat for c in cmd if c.strip())


def rank(path):
    return 0 if any(tag in path.stem for tag in RERUN_FIRST) else 1


def file_key(path):
    """The block or test a capture file name claims (2a, test3), or None."""
    m = re.search(r"(?<!\d)(\d+[a-z])(?![a-z0-9])", path.stem) or None
    if m:
        return m.group(1)
    m = re.search(r"(?i)(?:test|stept|t)[-_]?(\d)(?!\d)", path.stem)
    return f"test{m.group(1)}" if m else None


def score(path):
    n = len(out_lines(path))
    return n if n <= 45 else 45 - (n - 45) * 0.1


def pick(mod, blocks):
    """One screenshot per step (and per test): a capture whose command lines all sit in one block's text.
    The block is found from the commands, not from the capture's file name, so an old lettering cannot mislabel it."""
    best = {}
    for f in sorted((cp.CAPTURES / mod).glob("*.txt"), key=lambda f: (rank(f), f.name)):
        if any(s in f.stem for s in SKIP_SUFFIX) or len(out_lines(f)) < 2:
            continue
        cmd, _, _ = cp.parse(f)
        if not any(c.strip() for c in cmd):
            continue
        hits = [k for k, flat in blocks.items() if matches_text(f, flat)]
        if not hits:
            continue
        key = file_key(f) if file_key(f) in hits else hits[0]
        group = key if key.startswith("test") else re.match(r"\d+", key).group()
        if group not in best or score(f) > best[group][0] or (score(f) == best[group][0] and rank(f) < rank(best[group][2])):
            best[group] = (score(f), key, f)
    return [(key, f, f"{mod}-shot-{key}.png") for _, key, f in best.values()]


def main(argv):
    ids = argv or sorted(d.name for d in cp.CAPTURES.iterdir() if d.is_dir() and d.name not in ("ENG-0", "WALK") and not d.name.endswith("-prev"))
    flagged = []
    for mod in ids:
        if mod == "ENG-0":
            print("ENG-0 names its own shots; skipped")
            continue
        blocks = sections(mod)
        chosen = pick(mod, blocks) if blocks else []
        keep = {name for _, _, name in chosen}
        for old in IMG.glob(f"{mod}-shot-*.png"):
            if re.fullmatch(rf"{re.escape(mod)}-shot-(\d+[a-z]|test\d)\.png", old.name) and old.name not in keep:
                old.unlink()
                print(f"  no capture matches its block, no screenshot: {old.name}")
        for key, f, name in chosen:
            raw = f.read_text(encoding="utf-8", errors="replace")
            for hit in SENSITIVE.findall(raw):
                flagged.append((mod, f.name, hit if isinstance(hit, str) else hit[0]))
            cp.render(f, IMG / name)
        print(mod, len(chosen), "shots:", " ".join(c[0] for c in chosen))
    if flagged:
        print("REVIEW THESE (possible sensitive text):")
        for item in flagged:
            print("  ", item)


if __name__ == "__main__":
    main(sys.argv[1:])
