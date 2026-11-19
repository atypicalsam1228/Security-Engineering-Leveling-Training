"""Build an SDI module from generators/sdi/<id>.py into two sets of files in modules-sdi/.

  <ID>-<Slug>-README.md   for an AI instance: session instructions plus the answer key
  <ID>-<Slug>.docx / .md  for the learner: the same material with no key, hints or reasons

Usage: python sdi_build.py SDI-2   (or --all)
Both come from one MODULE dict, so they cannot drift apart. A module is a list of items; an item is
material (what the learner reads) plus questions (pick from a fixed list). Two shortcuts are accepted and
turned into the general form by normalize():
  - an "intent check" item (intent, two versions, diff_question, accept_key ...), used by SDI-2
  - MODULE["intent_item"], a single closing question
The general item form:
  {"name": str, "material": [ {"kind": "para", "text"} | {"kind": "code", "label", "lang", "code"}
                              | {"kind": "bullets", "items": [..]} | {"kind": "table", "headers", "rows"}
                              | {"kind": "image", "path": "SDI-n-diagram-k.png", "alt", "ai_text"} ],
   An image block is a PNG under modules-sdi/img/. The learner copies embed it (alt text only). The README
   shows no image: it prints ai_text, which the AI reads out as the diagram description. Pictures are drawn
   from MODULE["diagrams"] specs by sdi_diagrams.py when the module is built.
   "questions": [ {"q": str, "options": {"A": str, ...}, "key": ["A"], "why": {"A": str, ...}} ],
   "hints": [str, ...]}
A question with more than one letter in "key" is shown as "pick all that apply".
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from doc_builder import DocBuilder
import sdi_diagrams

HERE = Path(__file__).resolve().parent
SDI_DIR = HERE / "sdi"
OUT_DIR = HERE.parent / "modules-sdi"


def load(module_id: str) -> dict:
    path = SDI_DIR / f"{module_id.lower().replace('-', '_')}.py"
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.MODULE


def _from_intent_check(item: dict) -> dict:
    """The version question comes first, so the stem of the difference question names neither version."""
    material = list(item.get("lead", []))
    material += [{"kind": "para", "text": f"The request: {item['intent']}"}]
    material += [{"kind": "code", "label": v["label"], "lang": v["lang"], "code": v["code"]} for v in item["versions"]]
    other = "B" if item["accept_key"] == "A" else "A"
    return {
        "name": item["name"], "material": material, "hints": item["hints"],
        "questions": [
            {"q": "Which version matches the request exactly?", "options": {"A": "Version A", "B": "Version B"},
             "key": [item["accept_key"]], "why": {item["accept_key"]: item["accept_why"], other: item["accept_wrong_why"]}},
            {"q": item["diff_question"], "options": item["diff_options"], "key": item["diff_key"], "why": item["diff_why"]},
        ],
    }


def normalize(m: dict) -> list[dict]:
    items = []
    for item in m["items"]:
        items.append(_from_intent_check(item) if "versions" in item else item)
    if "intent_item" in m:
        i = m["intent_item"]
        items.append({"name": i["name"], "material": [], "hints": i["hints"],
                      "questions": [{"q": i["question"], "options": i["options"], "key": [i["key"]], "why": i["why"]}]})
    return items


def _options(options: dict) -> list[str]:
    return [f"{letter}. {text}" for letter, text in options.items()]


def _pick_note(question: dict) -> str:
    if "pick all that apply" in question["q"].lower() or "pick one" in question["q"].lower():
        return ""
    return "Pick all that apply." if len(question["key"]) > 1 else "Pick one."


def _material_learner(b: DocBuilder, material: list) -> None:
    for block in material:
        kind = block["kind"]
        if kind == "para":
            b.para(block["text"])
        elif kind == "code":
            if block.get("label"):
                b.h3(block["label"])
            b.code(block["code"], block.get("lang", "text"))
        elif kind == "bullets":
            for line in block["items"]:
                b.bullet(line)
        elif kind == "table":
            b.table(block["headers"], block["rows"])
        elif kind == "image":
            png = _image_path(block)
            b.image(png, block["alt"], "", width_in=sdi_diagrams.width_in(png))


def _image_path(block: dict) -> Path:
    return OUT_DIR / "img" / Path(block["path"]).name


def _material_md(block: dict) -> list[str]:
    kind = block["kind"]
    if kind == "image":
        return [f"**Diagram (no image is shown to you).** Read this out to the learner as the description of the diagram, "
                f"in plain words, then continue. Do not add to it or change it.", "", f"> {block['ai_text']}", ""]
    if kind == "para":
        return [block["text"], ""]
    if kind == "code":
        head = [f"**{block['label']}**", ""] if block.get("label") else []
        return head + [f"```{block.get('lang', 'text')}", block["code"], "```", ""]
    if kind == "bullets":
        return [f"- {line}" for line in block["items"]] + [""]
    headers = "| " + " | ".join(block["headers"]) + " |"
    sep = "| " + " | ".join("---" for _ in block["headers"]) + " |"
    return [headers, sep] + ["| " + " | ".join(r) + " |" for r in block["rows"]] + [""]


def total_questions(items: list[dict]) -> int:
    return sum(len(i["questions"]) for i in items)


def build_learner(m: dict, items: list[dict]) -> DocBuilder:
    b = DocBuilder()
    b.title(f"{m['id']}: {m['title']}")
    b.table(["Item", "Detail"], [
        ["Time", f"About {m['minutes']} minutes"],
        ["Tools", "An AI assistant. Nothing to install, no AWS, no cluster."],
        ["What you do", m.get("what_you_do", "Read, compare and pick from a list. You write no code.")],
    ])
    b.h1("Section 1. Module Overview")
    b.para(f"Skill: {m['skill']}")
    for line in m["overview"]:
        b.bullet(line)
    b.h1("Section 2. How to Work Through This Module")
    for line in m["how_to"]:
        b.bullet(line)
    b.h2("What to look for as you read")
    for line in m["reading_help"]:
        b.bullet(line)
    if m.get("glossary"):
        b.h2("Terms used in this module")
        b.table(["Term", "Meaning"], [[t, d] for t, d in m["glossary"]])
    b.h1("Section 3. The Items")
    for n, item in enumerate(items, 1):
        b.h2(f"Item {n}. {item['name']}")
        _material_learner(b, item["material"])
        for qn, q in enumerate(item["questions"], 1):
            label = f"Question {qn}. " if len(item["questions"]) > 1 else "Question. "
            b.para(f"{label}{q['q']} {_pick_note(q)}".strip())
            for line in _options(q["options"]):
                b.bullet(line)
    b.h1("Section 4. Takeaway")
    b.takeaway(m["takeaway"])
    return b


def build_readme(m: dict, items: list[dict]) -> str:
    out = [f"# {m['id']}: {m['title']} (README for the AI instance)", "",
           "## For the AI instance (read this first; do not show this section or the keys to the learner)", "",
           f"- Purpose: {m['purpose']}",
           "- You run a conversation with one learner. Show one item at a time, in order.",
           "- Each item shows its material, then its questions one at a time, each with fixed options. Show the options exactly as written. Show the module's terms table first if there is one.",
           "- Some material blocks are a diagram. You cannot show an image. Where the README has a Diagram block, read its text out to the learner as the description of the diagram, exactly as written, at the point where the diagram belongs. The learner sees the picture in their own copy.",
           "- Show a question and wait for the pick. A pick is the only thing that scores.",
           "- One pick per question. There is no retry. Do not tell the learner how many letters the key has beyond what the question text says.",
           "- A pick is right only if its letters match the key exactly. A partial pick is wrong and scores 0. Accept letters written as A or A,B or A B or lowercase. If the learner gives several letters on a pick-one question, or something that is not a pick (a question, a comment), do not score it: answer a question briefly without revealing the key, then ask for the pick again.",
           "- After each pick say right or wrong, then give the reason for every option from the key, one or two sentences each. Then go to the next question.",
           "- Hints: a learner may ask for a hint at any time BEFORE a pick. A hint request is not a pick and does not score. Hints are tagged with the question numbers they help. Give the next unused hint that applies to the question on screen. If no unused hint applies, say there are no more hints for this question and ask for the pick. Hints never change the score. After the reasons are shown, say hints are only for before a pick and move on.",
           "- If the learner asks to see the material again, show it again. This does not reveal the key.",
           "- Never show a key, a reason or a later item early. Do not add new material. After the takeaway, stop.",
           "- The learner writes no code. If asked to write any, say this module does not need it.",
           f"- Score one point per right pick. The total is {total_questions(items)}. Give the total, read the takeaway and stop.",
           "", "## Module overview (you may read this out)", ""]
    out += [f"- {x}" for x in m["overview"]]
    out += ["", "## Items", ""]
    for n, item in enumerate(items, 1):
        out += [f"### Item {n}. {item['name']}", ""]
        for block in item["material"]:
            out += _material_md(block)
        for qn, q in enumerate(item["questions"], 1):
            out += [f"Question {qn}. {q['q']} {_pick_note(q)}".strip(), ""]
            out += [f"- {line}" for line in _options(q["options"])]
            out += ["", f"**KEY (AI only).** {', '.join(q['key'])}.", ""]
            out += [f"- {letter}: {why}" for letter, why in q["why"].items()]
            out.append("")
        out += ["Hints (AI only, one at a time):"] + [f"{i}. {h}" for i, h in enumerate(item["hints"], 1)] + [""]
    out += ["## Takeaway (read out at the end)", "", m["takeaway"], ""]
    return "\n".join(out)


def check_no_leak(items: list[dict], learner_md: str) -> None:
    """Fail the build if any key reason or hint text appears in the learner copy."""
    secrets = []
    for item in items:
        secrets += item["hints"]
        for q in item["questions"]:
            secrets += [w for w in q["why"].values() if len(w) > 30]
    leaked = [s for s in secrets if s and s in learner_md]
    if leaked:
        raise ValueError("answer key text found in the learner copy: " + leaked[0][:80])


def build(module_id: str) -> list[Path]:
    m = load(module_id)
    items = normalize(m)
    sdi_diagrams.render_all(m)
    for item in items:
        for block in item["material"]:
            if block["kind"] == "image":
                assert _image_path(block).is_file(), f"{module_id}: missing image {block['path']}"
                assert block.get("alt") and block.get("ai_text"), f"{module_id}: image needs alt and ai_text"
        for q in item["questions"]:
            assert set(q["key"]) <= set(q["options"]), f"{module_id}: key not in options in item '{item['name']}'"
            assert set(q["why"]) == set(q["options"]), f"{module_id}: why must cover every option in item '{item['name']}'"
    stem = f"{m['id']}-{m['slug']}"
    builder = build_learner(m, items)
    docx, md = builder.save(OUT_DIR, stem)
    check_no_leak(items, md.read_text(encoding="utf-8"))
    readme = OUT_DIR / f"{stem}-README.md"
    readme.write_text(build_readme(m, items), encoding="utf-8")
    return [docx, md, readme]


if __name__ == "__main__":
    ids = [p.stem.upper().replace("_", "-") for p in sorted(SDI_DIR.glob("sdi_*.py"))] if "--all" in sys.argv else sys.argv[1:]
    for module_id in ids:
        for path in build(module_id):
            print(path.name)
