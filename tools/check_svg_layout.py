"""Check how each SVG figure is laid out at its printed size.

Usage: python tools/check_svg_layout.py [--summary] [--min-pt 7] [paths...]
Standard library only. Text is measured in Public Sans with the widths that
figures/draw.py uses. A figure is printed 4.5 in (324 pt) wide.

Findings: SMALL text under the minimum print size, OFF text outside the picture,
CROSS text crossing the edge of a shape, CLASH two texts overlapping, ORANGE
text set in the accent colour, TALL a figure over 6 in high.
"""
import argparse
import math
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
PRINT_PT = 324.0
NS = "{http://www.w3.org/2000/svg}"
sys.path.insert(0, str(ROOT / "figures"))
from draw import WIDTHS  # noqa: E402


def width(s, size, bold=False, mono=False):
    table = WIDTHS["bold" if bold else "regular"]
    return sum(0.6 if mono else table.get(c, 0.7) for c in s) * size


def num(e, k, d=0.0):
    return float(e.get(k, d))


def text_box(e):
    """Bounding box of a text element, after its own rotation."""
    s, size = "".join(e.itertext()), num(e, "font-size", 11)
    x, y, w = num(e, "x"), num(e, "y"), width(s, size, e.get("font-weight") == "700", "Mono" in e.get("font-family", ""))
    x0 = x - {"middle": w / 2, "end": w}.get(e.get("text-anchor"), 0)
    pts = [(x0, y - 0.72 * size), (x0 + w, y - 0.72 * size), (x0, y + 0.2 * size), (x0 + w, y + 0.2 * size)]
    m = re.match(r"rotate\(([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)\)", e.get("transform", ""))
    if m:
        a, cx, cy = math.radians(float(m[1])), float(m[2]), float(m[3])
        pts = [(cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a),
                cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a)) for px, py in pts]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return s, size, (min(xs), min(ys), max(xs), max(ys))


def overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])


def check(path, min_pt=7.0):
    root = ET.parse(path).getroot()
    _, _, w, h = (float(v) for v in root.get("viewBox").split())
    scale = PRINT_PT / w
    out, texts, rects = [], [], []
    for e in root:
        if e.tag == NS + "text":
            texts.append((*text_box(e), e.get("fill", "").upper()))
        elif e.tag == NS + "rect" and e.get("stroke"):
            r = (num(e, "x"), num(e, "y"), num(e, "x") + num(e, "width"), num(e, "y") + num(e, "height"))
            if r[2] - r[0] < w - 1:
                rects.append(r)
    if h * scale > 432.5:
        out.append(("TALL", f"{h * scale / 72:.1f} in high"))
    small = [t for t in texts if t[1] * scale < min_pt - 0.05]
    if small:
        out.append(("SMALL", f"{len(small)} texts, smallest {min(t[1] for t in small) * scale:.1f} pt"))
    for i, (s, _, b, fill) in enumerate(texts):
        if fill == "#C25A00":
            out.append(("ORANGE", s))
        if b[0] < 0 or b[1] < 0 or b[2] > w or b[3] > h:
            out.append(("OFF", s))
        for r in rects:
            ox, oy = overlap(b, r)
            inside = b[0] >= r[0] - 0.5 and b[2] <= r[2] + 0.5 and b[1] >= r[1] - 0.5 and b[3] <= r[3] + 0.5
            around = b[0] <= r[0] and b[2] >= r[2] and b[1] <= r[1] and b[3] >= r[3]
            if ox > 1.5 and oy > 1.5 and not inside and not around:
                out.append(("CROSS", s))
                break
        for s2, _, b2, _ in texts[i + 1:]:
            ox, oy = overlap(b, b2)
            if ox > 1 and oy > 1.5:
                out.append(("CLASH", f"{s} | {s2}"))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("paths", nargs="*")
    p.add_argument("--summary", action="store_true")
    p.add_argument("--min-pt", type=float, default=7.0)
    a = p.parse_args()
    given = [pathlib.Path(x) for x in a.paths] or [ROOT / "figures"]
    files = [f for g in given for f in (sorted(g.rglob("*.svg")) if g.is_dir() else [g])]
    total, kinds, bad = 0, {}, 0
    for f in files:
        found = check(f, a.min_pt)
        bad += bool(found)
        total += len(found)
        for k, d in found:
            kinds[k] = kinds.get(k, 0) + 1
            if not a.summary:
                print(f"{f.name}: {k}: {d}")
    print(f"check_svg_layout: {len(files)} figures, {bad} with findings, {total} findings {kinds or ''}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
