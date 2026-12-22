"""export_pack: put every figure and every numbered table of the book in one folder.

Usage: python -B tools/export_pack.py [--out build/pack] [--chapter 5]

Writes, for reuse in slides, on the web or in print:
  figures/svg, figures/pdf, figures/png   each diagram, chart and illustration as its own file
  tables/table_N_M.csv                    each table as data, UTF-8, one row per line
  all-figures.pdf, all-tables.pdf         every figure and every table with its caption
  index.csv                               label, kind, chapter, caption, description, files, credit, licence
Needs the typst command and PyMuPDF. The folder is not committed.
"""
import argparse
import collections
import csv
import pathlib
import re
import shutil
import sys
import tempfile

import typeset

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTER = ROOT / "figures" / "register.csv"
LICENCE = "CC BY 4.0"
PNG_WIDTH = 1800    # pixels: 6 inches at 300 dots an inch
Table = collections.namedtuple("Table", "number caption lines rows")
NOTE = """Systems Design by Doing: figures and tables
© 2026 Peter Bamuhigire. CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
You may use, share and adapt these files if you credit the author and the book.

figures/svg   the original drawings, best for the web and for editing
figures/pdf   the same drawings for print
figures/png   the same drawings as pictures, 1,800 pixels wide, for slides
tables        each table as a CSV file that opens in a spreadsheet
index.csv     what each file shows, with its caption, description and credit
"""


def text(cell):
    """A table cell without its Markdown marks."""
    cell = re.sub(r"\[([^\]]+)\]\([^)\s]+\)", r"\1", cell)
    code = re.split(r"`([^`]+)`", cell)
    return "".join(c if i % 2 else re.sub(r"\*\*(.+?)\*\*|\*([^*\s][^*]*?)\*", lambda m: m[1] or m[2], c).replace("\\", "")
                   for i, c in enumerate(code)).strip()


def tables():
    """Every captioned table, in book order."""
    found = []
    files = [*sorted((ROOT / "book").glob("part*.md")), ROOT / "book" / "appendices.md"]
    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            m = typeset.CAPTION.match(line)
            if not m or m[1] != "Table":
                continue
            k = typeset.next_text(lines, i + 1)
            j = k
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            grid = [[text(c) for c in r.strip().strip("|").split("|")] for r in lines[k:j]]
            width = len(grid[0])
            rows = [(r + [""] * width)[:width] for n, r in enumerate(grid) if n != 1]
            found.append(Table(m[2], m[3], lines[k:j], rows))
    return found


def figures():
    with open(REGISTER, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["kind"] != "table"]


def chapter_of(number):
    return number.split(".")[0]


def write(out, chapter=None):
    import fitz
    out = pathlib.Path(out).resolve()
    figs = [f for f in figures() if chapter in (None, f["chapter"])]
    tabs = [t for t in tables() if chapter in (None, chapter_of(t.number))]
    for sub in ("figures/svg", "figures/pdf", "figures/png", "tables"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    work = pathlib.Path(tempfile.mkdtemp(prefix="work-", dir=out))
    index = []

    # one page per drawing, cut apart afterwards: far quicker than one typst run each
    pages = ["#set page(width: 4.5in, height: auto, margin: 0pt)"]
    pages += [f'#image("@@ROOT@@/{f["output_files"].split(";")[0]}", width: 100%)' for f in figs]
    if figs:
        with fitz.open(typeset.build("single", "\n#pagebreak()\n".join(["\n".join(pages[:2]), *pages[2:]]), work, False)) as doc:
            if len(doc) != len(figs):
                raise SystemExit(f"export_pack: {len(figs)} figures but {len(doc)} pages")
            for i, f in enumerate(figs):
                source = ROOT / f["output_files"].split(";")[0]
                opening = f["kind"] == "illustration"
                stem = f"opening_{source.stem}" if opening else source.stem
                shutil.copyfile(source, out / "figures" / "svg" / f"{stem}.svg")
                with fitz.open() as one:
                    one.insert_pdf(doc, from_page=i, to_page=i)
                    one.set_metadata({"title": f"{f['label']}: {f['title']}", "author": typeset.AUTHOR,
                                      "subject": "Systems Design by Doing. CC BY 4.0."})
                    one.save(out / "figures" / "pdf" / f"{stem}.pdf", garbage=3, deflate=True)
                zoom = PNG_WIDTH / doc[i].rect.width
                doc[i].get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(out / "figures" / "png" / f"{stem}.png")
                files = " ".join(f"figures/{k}/{stem}.{k}" for k in ("svg", "pdf", "png"))
                index.append([f["label"], f["kind"], f["chapter"], f["caption"], f["alt_text"], files,
                              f["credit"] or typeset.AUTHOR, f["licence"] or LICENCE])
    for t in tabs:
        name = f"tables/table_{t.number.replace('.', '_').lower()}.csv"
        with open(out / name, "w", encoding="utf-8-sig", newline="") as fh:
            csv.writer(fh).writerows(t.rows)
        index.append([f"Table {t.number}", "table", chapter_of(t.number), text(t.caption), "", name, typeset.AUTHOR, LICENCE])

    conv = typeset.Converter()
    blocks = [conv.opening(f["alt_text"], ROOT / f["output_files"].split(";")[0], f"**{f['label']}.** {f['caption']}") if f["kind"] == "illustration"
              else conv.figure(f["alt_text"], ROOT / f["output_files"].split(";")[0], (f["label"].split()[1], f["caption"])) for f in figs]
    sheets = {"all-figures": ("Figures", blocks), "all-tables": ("Tables", [conv.table(t.lines, (t.number, t.caption)) for t in tabs])}
    for name, (title, body) in sheets.items():
        head = typeset.preamble(f"{typeset.TITLE}: {title}", typeset.TITLE)
        pdf = typeset.build(name, head + f"= {title}\n\n" + "\n\n#v(14pt)\n\n".join(body), work, False)
        shutil.copyfile(pdf, out / f"{name}.pdf")
    with open(out / "index.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow("label kind chapter caption description files credit licence".split())
        w.writerows(index)
    (out / "README.txt").write_text(NOTE, encoding="utf-8")
    shutil.rmtree(work)     # made above, holds only this run's Typst files
    print(f"export_pack: {len(figs)} figures and {len(tabs)} tables in {out.name}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(ROOT / "build" / "pack"))
    ap.add_argument("--chapter", help="one chapter only, for example 5 or F2")
    a = ap.parse_args(argv)
    write(a.out, a.chapter)
    return 0


if __name__ == "__main__":
    sys.exit(main())
