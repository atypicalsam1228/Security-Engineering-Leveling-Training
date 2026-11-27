"""Pick a layout for a module diagram so its text stays readable when the picture is shrunk to the page.

A diagram is drawn in a few ways (flow direction, wrapped captions, tight spacing, larger type). Each way is
rendered once and scored by the size its title text will have on paper; the best one is kept in
generators/diagram_fit.json, keyed by a hash of the diagram, so a re-render reuses it.

A diagram that sets "fixed_layout": True (or "columns") is left exactly as written.
"""

from __future__ import annotations

import copy
import hashlib
import json
import tempfile
import textwrap
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CACHE = Path(__file__).resolve().parent / "diagram_fit.json"
SUB_WRAPS = (None, 26, 20, 15)
ZONE_WRAP_FACTOR = 1.4
FONT_SCALE = 1.25
TIGHT = {"nodesep": 0.35, "ranksep": 0.6}
MAX_HEIGHT_IN = 6.6
KEY_ROW_PX = 200


def _signature(diagram: dict) -> str:
    keep = {k: diagram.get(k) for k in ("id", "rankdir", "zones", "nodes", "edges", "per_step", "key")}
    return hashlib.sha1(json.dumps(keep, sort_keys=True, default=str).encode()).hexdigest()[:16]


def _wrap(text: str, width: int | None) -> str:
    if not width:
        return text
    lines = []
    for line in text.split("\n"):
        lines += textwrap.wrap(line, width) or [""]
    return "\n".join(lines)


def _variant(diagram: dict, choice: dict) -> dict:
    d = copy.deepcopy(diagram)
    d["rankdir"] = choice["rankdir"]
    d["font_scale"] = choice["font_scale"]
    d["max_height_in"] = MAX_HEIGHT_IN
    if choice["tight"]:
        d.update(TIGHT)
    width = choice["wrap"]
    for node in d["nodes"]:
        if node.get("sub"):
            node["sub"] = _wrap(node["sub"], width)
    if width:
        for zone in d["zones"]:
            zone["label"] = _wrap(zone["label"], int(width * ZONE_WRAP_FACTOR))
    return d


def _choices(diagram: dict) -> list[dict]:
    first = diagram.get("rankdir", "LR")
    other = "TB" if first == "LR" else "LR"
    return [
        {"rankdir": r, "wrap": w, "tight": t, "font_scale": FONT_SCALE}
        for r in (first, other)
        for w in SUB_WRAPS
        for t in (False, True)
    ]


POINTS = 72.0
PAD_PT = 43.2
KEY_ROW_IN = 1.0
SAMPLES_PER_CURVE = 14
HIT_COST = 2.0
CROSS_COST = 0.3
NODE_SHRINK_PT = 3.0


def _floats(text: str) -> list[float]:
    return [float(v) for v in text.replace(",", " ").split()]


def _bezier(points: list[list[float]]) -> list[tuple[float, float]]:
    """Points along a Graphviz spline (a chain of cubic curves)."""
    out: list[tuple[float, float]] = [tuple(points[0])]
    for i in range(0, len(points) - 3, 3):
        p0, p1, p2, p3 = points[i : i + 4]
        for step in range(1, SAMPLES_PER_CURVE + 1):
            t = step / SAMPLES_PER_CURVE
            u = 1 - t
            out.append(tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def _inside(point: tuple[float, float], rect: tuple[float, float, float, float]) -> bool:
    return rect[0] <= point[0] <= rect[2] and rect[1] <= point[1] <= rect[3]


def _segments_cross(a, b, c, d) -> bool:
    def turn(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    return turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0


def _crossings(one: list, two: list) -> int:
    count = 0
    for i in range(len(one) - 1):
        for j in range(len(two) - 1):
            if _segments_cross(one[i], one[i + 1], two[j], two[j + 1]):
                count += 1
    return min(count, 3)


def _layout_cost(layout: dict) -> float:
    """Penalty for arrows through zone titles or other boxes, labels on lines, and crossing arrows."""
    objects = layout.get("objects", [])
    titles = []
    nodes = {}
    for o in objects:
        if "lp" in o and "lwidth" in o:
            cx, cy = _floats(o["lp"])
            w, h = float(o["lwidth"]) * POINTS / 2, float(o["lheight"]) * POINTS / 2
            titles.append((cx - w, cy - h, cx + w, cy + h))
        elif "pos" in o:
            cx, cy = _floats(o["pos"])
            w, h = float(o["width"]) * POINTS / 2 - NODE_SHRINK_PT, float(o["height"]) * POINTS / 2 - NODE_SHRINK_PT
            nodes[o["_gvid"]] = (cx - w, cy - h, cx + w, cy + h)
    curves, labels = [], []
    for e in layout.get("edges", []):
        pts = next((op["points"] for op in e.get("_draw_", []) if op.get("op") == "b"), None)
        curves.append((e, _bezier(pts) if pts else []))
        poly = next((op["points"] for op in e.get("_ldraw_", []) if op.get("op") == "P"), None)
        if poly:
            xs, ys = [q[0] for q in poly], [q[1] for q in poly]
            labels.append((e["_gvid"], (min(xs), min(ys), max(xs), max(ys))))
    hits = 0
    for e, line in curves:
        for rect in titles:
            hits += any(_inside(p, rect) for p in line)
        for gvid, rect in nodes.items():
            if gvid not in (e["tail"], e["head"]):
                hits += any(_inside(p, rect) for p in line)
    for gvid, rect in labels:
        hits += sum(_overlap(rect, t) for t in titles)
        hits += sum(_overlap(rect, n) for n in nodes.values())
        hits += sum(any(_inside(p, rect) for p in line) for e, line in curves if e["_gvid"] != gvid)
    cross = 0
    for i, (e1, l1) in enumerate(curves):
        for e2, l2 in curves[i + 1 :]:
            if {e1["tail"], e1["head"]} & {e2["tail"], e2["head"]}:
                continue
            cross += _crossings(l1, l2)
    return HIT_COST * hits + CROSS_COST * cross


def _overlap(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _score(diagram: dict) -> float:
    """Printed title size in points minus a penalty for crossings; 0 when the picture cannot be drawn."""
    import module_diagrams as md

    result = md._run_dot(md.full_source(diagram, None), "json")
    if result.returncode != 0 or not result.stdout:
        return 0.0
    layout = json.loads(result.stdout)
    _, _, w_pt, h_pt = _floats(layout["bb"])
    width_in = (w_pt + PAD_PT) / POINTS
    height_in = (h_pt + PAD_PT) / POINTS + KEY_ROW_IN
    placed = min(md.MAX_WIDTH_IN, diagram["max_height_in"] * width_in / height_in)
    return 15 * diagram["font_scale"] * placed / width_in - _layout_cost(layout)


def _load() -> dict:
    try:
        return json.loads(CACHE.read_text(encoding="utf8"))
    except (OSError, ValueError):
        return {}


def fitted(diagram: dict) -> dict:
    """The diagram with its best layout applied (the diagram itself when it fixes its own layout)."""
    if diagram.get("fixed_layout") or diagram.get("columns"):
        return diagram
    key = _signature(diagram)
    cache = _load()
    choice = cache.get(key)
    if choice is None:
        choices = _choices(diagram)
        with ThreadPoolExecutor(max_workers=6) as pool:
            scores = list(pool.map(lambda c: _score(_variant(diagram, c)), choices))
        best = max(range(len(choices)), key=lambda i: scores[i])
        choice = {**choices[best], "pt": round(scores[best], 1)}
        cache = _load()
        cache[key] = choice
        CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf8")
    return _variant(diagram, choice)
