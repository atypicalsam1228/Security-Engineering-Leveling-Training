"""Learner diagrams inside a module: Graphviz rendering and checks.

A module may define `diagrams`, a list of at most MAX_DIAGRAMS dicts:
  id       short slug, unique in the module
  title    what the picture shows (the claim); starts with a capital letter
  caption  one or two plain sentences telling the learner what to look for
  reading  list of plain sentences that say the same thing in words (alt text and the .md text)
  rankdir  "LR" (default) or "TB"
  zones    list of boundaries: {"id", "label", "parent"?, "kind"?, "s"?}; kind is "boundary" (dashed, default)
           or "group" (solid, light)
  nodes    list of boxes: {"id", "title", "sub"?, "zone"?, "kind"?, "s"?, "icon"?}; icon is a name under generators/icons, such as "k8s/pod" or "brands/python"
  key      optional {icon name: what it is}; the renderer adds a "Key to the icons" row under the picture for the icons on visible nodes
  edges    list of arrows: {"a", "b", "label"?, "n"?, "kind"?, "s"?, "pad"?, "minlen"?, "beside"?}; beside puts the label next to the arrow, pad adds blank space before the label,
           minlen lengthens the arrow; n is the flow number shown as a badge
  flat     True on an edge keeps both ends on the same row or column
  max_height_in  optional height limit in inches for the placed picture (default MAX_HEIGHT_IN)
  font_scale  optional number (default 1) that enlarges every label, so a wide picture stays readable when it is shrunk to the page
  columns  optional list of node-id lists; each list is forced into one column (one row when rankdir is TB), and the lists
           run in the order given, so a picture can be made wide instead of tall
  kind     neutral (default), ok, bad, warn
  per_step True to draw one picture per module step; "step_notes": {1: "...", ...} adds one sentence under it.

Every node must sit inside a zone, so nothing is accidentally drawn outside the boundary. Every title, sub and
label starts with a capital letter. `s=N` on a zone, node or edge means "added in step N": for step k the renderer
draws parts with s<=k, outlines the ones with s==k in blue, and keeps later parts invisible so nothing moves.
"""

from __future__ import annotations

import re

import html
import shutil
import subprocess
from pathlib import Path

import sources

MAX_DIAGRAMS = 3
MAX_NODES = 12
MAX_WIDTH_IN = 6.5
MAX_HEIGHT_IN = 5.2
DPI = 200
FONT = "Segoe UI,Arial,sans-serif"
STEP_ACCENT = "#1565C0"
IMG_DIR = Path(__file__).resolve().parent.parent / "modules" / "img"
ICON_DIR = Path(__file__).resolve().parent / "icons"
ICON_PX = 44
ZONE_ICON_PX = 34
KEY_FONT = "C:/Windows/Fonts/segoeui.ttf"
KEY_FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
REQUIRED_KEYS = ("id", "title", "caption", "reading", "nodes", "edges", "zones")
DOT_CANDIDATES = (
    "dot",
    "C:/Program Files/Graphviz/bin/dot.exe",
    "/usr/bin/dot",
    "/opt/homebrew/bin/dot",
)
# kind -> (fill, line, header text)
KINDS = {
    "neutral": ("#F4F6F8", "#455A64", "#263238"),
    "ok": ("#E8F5E9", "#2E7D32", "#1B5E20"),
    "bad": ("#FFEBEE", "#C62828", "#8E1B1B"),
    "warn": ("#FFF8E1", "#B26A00", "#7A4A00"),
}
ZONE_STYLE = {
    "boundary": ('"dashed,rounded"', "#455A64", "#FFFFFF"),
    "group": ('"rounded,filled"', "#B0BEC5", "#F8FAFB"),
}


def find_dot() -> str | None:
    for candidate in DOT_CANDIDATES:
        found = shutil.which(candidate) or (candidate if Path(candidate).is_file() else None)
        if found:
            return found
    return None


def _run_dot(source: str, fmt: str, out: Path | None = None) -> subprocess.CompletedProcess:
    dot = find_dot()
    if dot is None:
        raise FileNotFoundError("Graphviz dot not found")
    args = [dot, f"-T{fmt}"]
    if fmt == "png":
        args += [f"-Gdpi={DPI}"]
    if out is not None:
        args += ["-o", str(out)]
    return subprocess.run(args, input=source.encode("ascii"), capture_output=True, check=False)


def _q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _icon_path(name: str) -> str | None:
    """Absolute forward-slash path of icons/<name>.png (for example k8s/pod), or None if missing."""
    path = ICON_DIR / f"{name}.png"
    return path.as_posix() if path.is_file() else None


def _node_label(node: dict, text_color: str, scale: float = 1.0) -> str:
    title = html.escape(node["title"])
    rows = ""
    icon = _icon_path(node["icon"]) if node.get("icon") else None
    if icon:
        rows += f'<TR><TD FIXEDSIZE="TRUE" WIDTH="{ICON_PX}" HEIGHT="{ICON_PX}"><IMG SRC="{icon}" SCALE="TRUE"/></TD></TR>'
    rows += f'<TR><TD ALIGN="CENTER"><FONT POINT-SIZE="{15 * scale:g}" COLOR="{text_color}"><B>{title}</B></FONT></TD></TR>'
    for line in (node.get("sub") or "").split("\n"):
        if line:
            rows += f'<TR><TD ALIGN="CENTER"><FONT POINT-SIZE="{12 * scale:g}" COLOR="#546E7A">{html.escape(line)}</FONT></TD></TR>'
    return f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3">{rows}</TABLE>>'


def _visible(part: dict, k: int | None) -> bool:
    if k is None:
        return "until" not in part
    return part.get("s", 0) <= k and k < part.get("until", 10**6)


def _is_new(part: dict, k: int | None) -> bool:
    return k is not None and part.get("s", 0) == k and k > 0


def _node_line(node: dict, k: int | None, scale: float = 1.0) -> str:
    fill, line, text = KINDS[node.get("kind", "neutral")]
    if not _visible(node, k):
        return f'  {node["id"]} [label={_node_label(node, text, scale)}, style=invis];'
    pen = 1.6
    if _is_new(node, k):
        line, pen = STEP_ACCENT, 4.0
    return (
        f'  {node["id"]} [label={_node_label(node, text, scale)}, fillcolor="{fill}", color="{line}", penwidth={pen}];'
    )


def _edge_label(text: str, color: str, pad: int = 0, trailing: bool = False, scale: float = 1.0) -> str:
    """HTML label on a white box, so an arrow or a boundary line never runs through the words."""
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    safe = safe + "&#160;" * pad if trailing else "&#160;" * pad + safe
    return (
        f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4">'
        f'<TR><TD BGCOLOR="white"><FONT POINT-SIZE="{13 * scale:g}" COLOR="{color}">{safe}</FONT></TD></TR></TABLE>>'
    )


def _edge_line(edge: dict, k: int | None, scale: float = 1.0) -> str:
    kind = edge.get("kind", "neutral")
    _, line, text = KINDS[kind]
    label = edge.get("label", "")
    if edge.get("n"):
        label = f'{edge["n"]}  {label}'.strip()
    flat = ", constraint=false" if edge.get("flat") else ""
    flat += f", minlen={edge['minlen']}" if edge.get("minlen") else ""
    attr = "xlabel" if edge.get("beside") else "label"
    lab = f", {attr}={_edge_label(label, text, edge.get('pad', 0), bool(edge.get('beside')), scale)}" if label else ""
    if not _visible(edge, k):
        # Same attributes as a visible edge, so the layout does not shift between steps.
        return f'  {edge["a"]} -> {edge["b"]} [style=invis{lab}{flat}];'
    pen = 4.0 if _is_new(edge, k) else 2.0
    color = line
    style = "dashed" if kind == "bad" else "solid"
    return f'  {edge["a"]} -> {edge["b"]} [color="{color}", fontcolor="{text}", penwidth={pen}, style={style}{lab}{flat}];'


def _zone_label(zone: dict, scale: float = 1.0, hidden: bool = False) -> str:
    """Zone title as a quoted string, or an HTML label with the zone icon and/or line breaks (a newline in the title).

    hidden=True keeps the label's size, so the layout holds still, but draws it in white with a blank icon cell."""
    icon = _icon_path(zone["icon"]) if zone.get("icon") else None
    if not hidden and not icon and "\n" not in zone["label"]:
        return _q(zone["label"])
    text = "<BR/>".join(html.escape(line) for line in zone["label"].split("\n"))
    color = "#FFFFFF" if hidden else "#37474F"
    picture = "" if hidden else f'<IMG SRC="{icon}" SCALE="TRUE"/>'
    cell = f'<TD FIXEDSIZE="TRUE" WIDTH="{ZONE_ICON_PX}" HEIGHT="{ZONE_ICON_PX}">{picture}</TD>' if icon else ""
    return (
        f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="2"><TR>{cell}'
        f'<TD><FONT POINT-SIZE="{13 * scale:g}" COLOR="{color}">{text}</FONT></TD></TR></TABLE>>'
    )


def _has_visible_node(zone: dict, zones: list[dict], nodes: list[dict], k: int | None) -> bool:
    """True when the zone, or a zone inside it, holds a node that is drawn at step k."""
    if any(n.get("zone") == zone["id"] and _visible(n, k) for n in nodes):
        return True
    return any(_has_visible_node(z, zones, nodes, k) for z in zones if z.get("parent") == zone["id"])


def _zone_block(zone: dict, zones: list[dict], nodes: list[dict], k: int | None, indent: int = 1, scale: float = 1.0) -> list[str]:
    pad = "  " * indent
    style, line, fill = ZONE_STYLE[zone.get("kind", "boundary")]
    # A step picture draws a frame only once something sits inside it; the space stays so nothing moves.
    if not _visible(zone, k) or (k is not None and not _has_visible_node(zone, zones, nodes, k)):
        out = [f'{pad}subgraph cluster_{zone["id"]} {{ style=invis; label={_zone_label(zone, scale, True)}; labeljust={zone.get("labeljust", "l")}; labelloc={zone.get("labelloc", "t")}; fontsize={13 * scale:g}; margin=18;']
    else:
        out = [
            f'{pad}subgraph cluster_{zone["id"]} {{',
            f'{pad}  label={_zone_label(zone, scale)}; labeljust={zone.get('labeljust', 'l')}; labelloc={zone.get('labelloc', 't')}; fontsize={13 * scale:g}; fontcolor="#37474F";',
            f'{pad}  style={style}; color="{line}"; fillcolor="{fill}"; penwidth=1.6; margin=18;',
        ]
    for child in (z for z in zones if z.get("parent") == zone["id"]):
        out += _zone_block(child, zones, nodes, k, indent + 1, scale)
    for node in (n for n in nodes if n.get("zone") == zone["id"]):
        out.append("  " * (indent + 1) + _node_line(node, k, scale).strip())
    out.append(f"{pad}}}")
    return out


def _column_lines(columns: list[list[str]]) -> list[str]:
    """Pin each list of nodes to one rank, and keep the ranks in the order given with hidden arrows."""
    lines = [f"  {{rank=same; {'; '.join(ids)};}}" for ids in columns]
    lines += [f"  {a[0]} -> {b[0]} [style=invis, weight=10];" for a, b in zip(columns, columns[1:])]
    return lines


def full_source(diagram: dict, k: int | None = None) -> str:
    """DOT source for the finished picture (k=None) or for module step k."""
    zones, nodes = diagram["zones"], diagram["nodes"]
    scale = diagram.get("font_scale", 1.0)
    lines = [
        "digraph G {",
        f'  graph [rankdir={diagram.get("rankdir", "LR")}, bgcolor="white", pad=0.3, nodesep={diagram.get("nodesep", 0.6)}, ranksep={diagram.get("ranksep", 1.0)}, '
        f'fontname="{FONT}", forcelabels=true, splines=true{", newrank=true" if diagram.get("columns") else ""}];',
        f'  node [shape=box, style="rounded,filled", fontname="{FONT}", margin="0.25,0.14", width=1.6, height=0.7];',
        f'  edge [fontname="{FONT}", fontsize={13 * scale:g}, arrowsize=1.0];',
    ]
    for top in (z for z in zones if not z.get("parent")):
        lines += _zone_block(top, zones, nodes, k, 1, scale)
    lines += [_edge_line(e, k, scale) for e in diagram["edges"]]
    lines += _column_lines(diagram.get("columns") or [])
    lines.append("}")
    return "\n".join(lines) + "\n"


def _step_diagram(m: dict) -> dict | None:
    return next((d for d in (m.get("diagrams") or []) if d.get("per_step")), None)


def _width_for(png: Path, max_height_in: float = MAX_HEIGHT_IN, cut_rows: int = 0) -> float:
    """Fit the image into the page, keeping its shape; cut_rows are rows cropped away, so the scale matches the uncropped picture."""
    from PIL import Image

    with Image.open(png) as im:
        w, h = im.size
    return min(MAX_WIDTH_IN, max_height_in * w / (h + cut_rows))


CROP_PAD_PX = 40


def _crop_blank_rows(png: Path) -> int:
    """Cut the empty bands above and below a step picture; the width stays, so the scale is the same in every step.

    Returns how many rows were cut away."""
    from PIL import Image, ImageChops

    with Image.open(png) as im:
        im = im.convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    if box is None:
        return 0
    top, bottom = max(0, box[1] - CROP_PAD_PX), min(im.height, box[3] + CROP_PAD_PX)
    im.crop((0, top, im.width, bottom)).save(png)
    return im.height - (bottom - top)


def _draw(diagram: dict, k: int | None, png: Path, label: str) -> int:
    """Render one picture and return the rows cropped from it (0 unless it is a step picture)."""
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    result = _run_dot(full_source(diagram, k), "png", png)
    if result.returncode != 0:
        raise RuntimeError(f"{label}: {result.stderr.decode(errors='replace')[:200]}")
    cut = _crop_blank_rows(png) if k is not None else 0
    _append_key(diagram, k, png)
    return cut


def _key_entries(diagram: dict, k: int | None) -> list[tuple[Path, str]]:
    """One (icon file, meaning) pair for each distinct icon on a visible node, in node order."""
    meanings = diagram.get("key") or {}
    seen: list[str] = []
    entries: list[tuple[Path, str]] = []
    for node in [*diagram["zones"], *diagram["nodes"]]:
        name = node.get("icon")
        if name and name in meanings and name not in seen and _visible(node, k) and _icon_path(name):
            seen.append(name)
            entries.append((ICON_DIR / f"{name}.png", meanings[name]))
    return entries


def _append_key(diagram: dict, k: int | None, png: Path) -> None:
    """Add a one-row-per-icon key under the picture so the learner knows what each icon is."""
    entries = _key_entries(diagram, k)
    if not entries:
        return
    from PIL import Image, ImageDraw, ImageFont

    with Image.open(png) as base:
        base = base.convert("RGB")
    probe = ImageDraw.Draw(base)
    # Size the key from the picture width so it prints at about 8 pt when the picture is fitted to the page.
    size = max(28, int(base.width * 0.019))
    icon_px, gap, pad = int(size * 1.6), int(size * 0.6), int(size * 1.1)
    row_h = icon_px + 20
    font = ImageFont.truetype(KEY_FONT, size)
    cell_w = [icon_px + gap + int(probe.textlength(text, font=font)) + 50 for _, text in entries]
    rows: list[list[int]] = [[]]
    used = pad
    for i, w in enumerate(cell_w):
        if used + w > base.width - pad and rows[-1]:
            rows.append([])
            used = pad
        rows[-1].append(i)
        used += w
    header_h = int(size * 1.7)
    height = base.height + header_h + row_h * len(rows) + pad
    out = Image.new("RGB", (base.width, height), "white")
    out.paste(base, (0, 0))
    draw = ImageDraw.Draw(out)
    y = base.height
    draw.text((pad, y + 6), "Key to the icons", font=ImageFont.truetype(KEY_FONT_BOLD, size), fill="#37474F")
    y += header_h
    for row in rows:
        x = pad
        for i in row:
            icon_file, text = entries[i]
            with Image.open(icon_file) as raw:
                icon = raw.convert("RGBA").resize((icon_px, icon_px))
            out.paste(icon, (x, y), icon)
            draw.text((x + icon_px + gap, y + 8), text, font=font, fill="#263238")
            x += cell_w[i]
        y += row_h
    out.save(png)


def _fitted(diagram: dict) -> dict:
    from diagram_fit import fitted

    return fitted(diagram)


def render_step_diagram(b, m: dict, n: int) -> None:
    """Add the picture for module step n (what this step is about to build) if the module has one."""
    diagram = _step_diagram(m)
    if diagram is None or n in diagram.get("skip_steps", ()):
        return
    diagram = _fitted(diagram)
    png = IMG_DIR / f"{m['id']}-step-{n}.png"
    cut = _draw(diagram, n, png, f"{m['id']} step {n} diagram")
    b.para("What this step adds (thick lines and outlines are new):")
    b.doc.paragraphs[-1].paragraph_format.keep_with_next = True
    b.image(png, f"{diagram['title']}, after step {n}", "", width_in=_width_for(png, diagram.get("max_height_in", MAX_HEIGHT_IN), cut))
    note = (diagram.get("step_notes") or {}).get(n)
    if note:
        b.bullet(note)


def render_concept_diagram(b, m: dict, diagram_id: str) -> None:
    """Draw a diagram that belongs to one concept section (a diagram with a `concept` key) at that spot."""
    for index, diagram in enumerate(m.get("diagrams") or [], start=1):
        if diagram["id"] != diagram_id:
            continue
        diagram = _fitted(diagram)
        png = IMG_DIR / f"{m['id']}-diagram-{index}.png"
        _draw(diagram, None, png, f"{m['id']} diagram {diagram['id']}")
        b.para("What the picture shows:")
        b.prose(diagram["caption"])
        b.image(png, diagram["title"], "", width_in=_width_for(png, diagram.get("max_height_in", MAX_HEIGHT_IN)))
        for line in diagram["reading"]:
            b.lead_bullet(line)


def render_diagrams(b, m: dict) -> None:
    """Add every finished-picture diagram of module `m` to the document builder `b`."""
    diagrams = m.get("diagrams") or []
    if not any(not d.get("concept") for d in diagrams):
        return
    b.h2("How it fits together")
    for index, diagram in enumerate(diagrams, start=1):
        if diagram.get("concept"):
            continue
        diagram = _fitted(diagram)
        b.h3(diagram["title"])
        b.prose(re.sub(r"^This is the lab \(test\) setup[.:]\s+", "Lab (test) setup: ", diagram["caption"]))
        if diagram.get("why_built"):
            b.para("How the lab is set up, and why:")
            b.prose(diagram["why_built"])
        png = IMG_DIR / f"{m['id']}-diagram-{index}.png"
        _draw(diagram, None, png, f"{m['id']} diagram {diagram['id']}")
        b.image(png, diagram["title"], "", width_in=_width_for(png, diagram.get("max_height_in", MAX_HEIGHT_IN)))
        if diagram.get("legend"):
            b.hover_names("Boxes in this picture (in Word, hover over a name to read what it is):", diagram["legend"])
        for line in diagram["reading"]:
            b.lead_bullet(line)
        if diagram.get("setup"):
            b.para("Where each part runs, and why:")
            b.table(["Part", "Where it runs", "Why it is built this way"], [list(r) for r in diagram["setup"]])


def _capital(text: str) -> bool:
    return bool(text) and (text[0].isupper() or text[0].isdigit())


def _texts(d: dict) -> list[tuple[str, str]]:
    out = [("title", d["title"])]
    out += [("zone label", z["label"]) for z in d["zones"]]
    for n in d["nodes"]:
        out.append(("node title", n["title"]))
        if n.get("sub"):
            out.append(("node sub", n["sub"]))
    out += [("edge label", e["label"]) for e in d["edges"] if e.get("label")]
    return out


def _check_structure(d: dict, steps: int, err) -> None:
    did = d["id"]
    zone_ids = {z["id"] for z in d["zones"]}
    node_ids = {n["id"] for n in d["nodes"]}
    if len(node_ids) != len(d["nodes"]):
        err(f"diagram {did}: duplicate node id")
    for n in d["nodes"]:
        if n.get("zone") not in zone_ids:
            err(f"diagram {did}: node {n['id']} is not inside a zone (it would be drawn outside the boundary)")
        if n.get("kind", "neutral") not in KINDS:
            err(f"diagram {did}: node {n['id']} has unknown kind")
    for z in d["zones"]:
        if z.get("parent") and z["parent"] not in zone_ids:
            err(f"diagram {did}: zone {z['id']} has unknown parent")
    for e in d["edges"]:
        if e["a"] not in node_ids or e["b"] not in node_ids:
            err(f"diagram {did}: edge {e['a']}->{e['b']} names an unknown node")
    for kind, text in _texts(d):
        # A node sub that is a file or object name (monitor-pvc, scope.json) keeps its real, lowercase spelling.
        is_name = kind == "node sub" and re.match(r"^[a-z0-9_]+([.-][a-z0-9_]+)+(\s|$)", text)
        if not _capital(text) and not is_name:
            err(f"diagram {did}: {kind} '{text}' must start with a capital letter")
    if d.get("per_step"):
        notes = d.get("step_notes") or {}
        for part in [*d["zones"], *d["nodes"], *d["edges"]]:
            if part.get("s", 0) > steps:
                err(f"diagram {did}: s={part['s']} but the module has {steps} steps")
        missing = [n for n in range(1, steps + 1) if n not in notes and n not in d.get("skip_steps", ())]
        if missing:
            err(f"diagram {did}: step_notes missing for steps {missing}")
        for text in notes.values():
            if not _capital(text) or not text.rstrip().endswith("."):
                err(f"diagram {did}: step note '{text}' must be a capitalized sentence ending in a period")


def check_diagrams(m: dict, err, warn) -> None:
    """Report problems with module `m`'s diagrams through the err and warn callbacks."""
    diagrams = m.get("diagrams") or []
    if len(diagrams) > MAX_DIAGRAMS:
        err(f"diagrams: {len(diagrams)} given, at most {MAX_DIAGRAMS}")
    seen: set[str] = set()
    banned = [x.lower() for x in sources.banned_names() if x.strip()]
    for d in diagrams:
        missing = [k for k in REQUIRED_KEYS if k not in d]
        if missing:
            err(f"diagram {d.get('id', '?')}: missing {missing}")
            continue
        if d["id"] in seen:
            err(f"diagram {d['id']}: duplicate id")
        seen.add(d["id"])
        text = " ".join([d["title"], d["caption"], *d["reading"], *(t for _, t in _texts(d))])
        if not text.isascii():
            err(f"diagram {d['id']}: non-ASCII text")
            continue
        hit = [x for x in banned if x in text.lower()]
        if hit:
            err(f"diagram {d['id']}: banned words {hit}")
        if not d["reading"]:
            err(f"diagram {d['id']}: 'reading' is empty")
        if len(d["nodes"]) > MAX_NODES:
            err(f"diagram {d['id']}: {len(d['nodes'])} nodes, at most {MAX_NODES}")
        _check_structure(d, len(m.get("steps", [])), err)
        _check_render(d, err, warn)


def _check_render(d: dict, err, warn) -> None:
    if find_dot() is None:
        warn(f"diagram {d['id']}: Graphviz not installed, drawing not checked")
        return
    result = _run_dot(full_source(d), "plain")
    if result.returncode != 0:
        err(f"diagram {d['id']}: Graphviz error: {result.stderr.decode(errors='replace')[:160]}")
    elif result.stderr.strip():
        warn(f"diagram {d['id']}: Graphviz warning: {result.stderr.decode(errors='replace')[:120]}")
