"""check_house_style: look for design faults on the finished pages of a PDF.

Usage: python tools/check_house_style.py FILE.pdf ...

Reads the rendered pages, not the source, and fails on:
  font     a typeface that is not in the approved set (a silent substitute)
  quote    a straight quote or a prime used as an apostrophe outside code
  margin   text that runs into the outer 0.6 inch of the page
  heading  a heading left alone at the foot of a page
  short    a page that carries fewer than MIN_LINES lines of text and no picture
The cover (page 1) is not read. After a cover that is
only a picture, page 2 is the title page and may be short. The rules are in figures/STYLE.md section 12. Needs PyMuPDF.
"""
import pathlib
import re
import sys

import fitz

FONTS = ("Spectral", "PublicSans", "JetBrainsMono", "NewCMMath", "LibertinusSerif")
GREEK = re.compile(r"[\u0370-\u03ff\u2190-\u21ff\u2080-\u208e\u2070-\u207f\s]*\Z")   # all Libertinus may set
QUOTE = re.compile(r"[\"']|[0-9A-Za-z]\u2032s\b")
MIN_LINES, EDGE, HEAD, FOOT = 5, 0.6 * 72, 60, 60


def lines_of(page):
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            spans = [s for s in line["spans"] if s["text"].strip()]
            if spans:
                yield line["bbox"], spans


def page_findings(page, number):
    out, body = [], []
    width, height = page.rect.width, page.rect.height
    for box, spans in lines_of(page):
        text = "".join(s["text"] for s in spans).strip()
        for s in spans:
            font = s["font"].split("+")[-1]
            if not font.startswith(FONTS):
                out.append((number, "font", f"{font}: {text[:50]}"))
            elif font.startswith("LibertinusSerif") and not GREEK.match(s["text"]):
                out.append((number, "font", f"{font} outside Greek and arrows: {text[:50]}"))
        words = "".join(s["text"] for s in spans if "Mono" not in s["font"])
        if QUOTE.search(words):
            out.append((number, "quote", text[:60]))
        if box[0] < EDGE - 2 or box[2] > width - EDGE + 2:
            out.append((number, "margin", text[:60]))
        if HEAD < box[1] < height - FOOT:
            body.append((box, spans, text))
    if body:
        box, spans, text = max(body, key=lambda b: b[0][3])
        if len(body) > 1 and spans[0]["size"] >= 10.8 and "Bold" in spans[0]["font"]:
            out.append((number, "heading", text[:60]))
        rows = len({round(b[0][3] / 4) for b in body})
        drawn = any(d["rect"].height > 40 for d in page.get_drawings()) or page.get_images()
        if rows < MIN_LINES and not drawn:
            out.append((number, "short", f"{rows} lines: {body[0][2][:50]}"))
    elif not page.get_images() and not page.get_drawings():
        out.append((number, "short", "the page is blank"))
    return out


def check(path):
    with fitz.open(path) as doc:
        found = [f for i in range(1, len(doc)) for f in page_findings(doc[i], i + 1)]
        if doc[0].get_images() and not doc[0].get_text().strip():    # a picture cover: page 2 is the title page, sparse by design
            found = [f for f in found if f[:2] != (2, "short")]
        return found


def main(argv=None):
    files = [pathlib.Path(a) for a in (sys.argv[1:] if argv is None else argv)]
    if not files:
        raise SystemExit("check_house_style: name at least one PDF")
    sys.stdout.reconfigure(encoding="utf-8")
    total = 0
    for f in files:
        found = check(f)
        total += len(found)
        for number, rule, detail in found:
            print(f"{f.name}: page {number}: {rule}: {detail}")
    print(f"check_house_style: {len(files)} PDF(s), {total} finding(s)")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
