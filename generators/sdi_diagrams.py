"""Diagrams for the SDI modules, drawn from a spec with the same Graphviz renderer as module_diagrams.py.

A module (generators/sdi/sdi_n.py) defines DIAGRAMS = [spec, ...]. Each spec is a dict:
  file     output name, for example "SDI-4-diagram-1.png" (written to modules-sdi/img/)
  id       short slug
  title    what the picture shows (starts with a capital)
  rankdir  "LR" (default) or "TB"
  zones    [{"id", "label", "parent"?, "kind"?: "boundary"|"group"}]
  nodes    [{"id", "title", "sub"?, "zone", "icon"?, "kind"?}]   every node sits in a zone
  edges    [{"a", "b", "label"?, "n"?, "beside"?, "minlen"?, "flat"?}]   n is the flow number badge
  key      optional {icon name: meaning}; adds the "Key to the icons" row for icons on nodes
  font_scale, nodesep, ranksep, columns   optional layout tuning (see module_diagrams.py)
Use kind "neutral" only: the picture must not mark gaps, failures or answers.

In the module's items, place the picture with the material block
  {"kind": "image", "path": "SDI-4-diagram-1.png", "alt": "...", "ai_text": "..."}
and a para block above it saying how to read it. sdi_build.py calls render_all(MODULE) before building.
"""
from __future__ import annotations

from pathlib import Path

import module_diagrams as md

IMG_DIR = Path(__file__).resolve().parent.parent / "modules-sdi" / "img"
MAX_WIDTH_IN = 6.3
MAX_HEIGHT_IN = 8.0


def check_spec(spec: dict) -> None:
    errors: list[str] = []
    probe = {"caption": "x", "reading": ["x"], **spec}
    md.check_diagrams({"diagrams": [probe], "steps": []}, errors.append, lambda w: None)
    for node in spec["nodes"]:
        if node.get("kind", "neutral") != "neutral":
            errors.append(f"node {node['id']}: SDI diagrams use the neutral kind only")
    errors = [e for e in errors if "nodes, at most" not in e]  # SDI designs may be larger than a lab diagram
    if errors:
        raise ValueError(f"{spec.get('id', '?')}: " + "; ".join(errors))


def render(spec: dict) -> Path:
    """Check the spec, draw it, add the icon key row if any, and return the PNG path."""
    check_spec(spec)
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    png = IMG_DIR / spec["file"]
    probe = {"caption": "x", "reading": ["x"], **spec}
    result = md._run_dot(md.full_source(probe), "png", png)
    if result.returncode != 0:
        raise RuntimeError(f"{spec['file']}: {result.stderr.decode(errors='replace')[:200]}")
    md._append_key(probe, None, png)
    return png


def render_all(module: dict) -> list[Path]:
    return [render(s) for s in module.get("diagrams", [])]


def width_in(png: Path) -> float:
    from PIL import Image

    with Image.open(png) as im:
        w, h = im.size
    return min(MAX_WIDTH_IN, MAX_HEIGHT_IN * w / h)
