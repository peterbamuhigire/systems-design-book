"""extract: cut part and chapter PDFs out of a compiled master PDF (K03-02, D12, D19).

Usage:
  python -B tools/extract.py --master build/master/part1.pdf --part 1
  python -B tools/extract.py --master build/master/part1.pdf --chapter 3
Options: --out DIR (default build/pdf), --meta FILE (default tools/pdf_meta.csv).

Method (PLAN section 7, option b, adopted because it passes the page-identity, tag,
bookmark and metadata checks): the pages of the master are copied unchanged with
PyMuPDF. Page content is not touched, so every extracted page is identical to the
master page. The tag tree is pruned to the kept pages (an element on a dropped
page is removed, the parent tree is rebuilt), the bookmarks are rebuilt for the new
page numbers, a cover page is put in front and a back page at the end, and the
document information and XMP metadata are written from one row of tools/pdf_meta.csv.
The row is written by this tool from the master's text, never by hand.

The whole book gets the cover picture, book/cover.png, as its first page.

The cover and back page of an extract are drawn with the book's own fonts (embedded) and carry no
tags, so a reader skips them; the title is in the metadata and the first bookmark.
A master without a Part or Chapter bookmark of the wanted number is an error.
Needs PyMuPDF (pip install pymupdf).
"""
import argparse
import csv
import pathlib
import re
import sys
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "typeset" / "fonts"
META = ROOT / "tools" / "pdf_meta.csv"
COVER = ROOT / "book" / "cover.png"
COLUMNS = ["file", "title", "author", "subject", "keywords", "language", "rights", "publisher",
           "identifier", "relation", "version", "date", "creator", "producer", "pages", "license"]
TITLE = "Systems Design by Doing"
AUTHOR = "Peter Bamuhigire"
SITE = "systemsdesignbook.com"
LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"
RIGHTS = f"\u00a9 2026 Peter Bamuhigire. CC BY 4.0, {LICENCE_URL}"
VERSION = "1.0.0"
DATE = "2026-12-22"
CREATOR = "Systems Design by Doing typesetting tool (tools/typeset.py, Typst)"
PRODUCER = "Systems Design by Doing extract tool (tools/extract.py, PyMuPDF)"
KEEP_KEYWORDS = ["systems design"]
PAGE_W, PAGE_H = 432, 648


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ------------------------------------------------------------ locating pages
def sections(doc):
    """Return [(kind, label, title, first, last)] for every level-1 bookmark (pages are 0-based)."""
    toc = [t for t in doc.get_toc() if t[0] == 1]
    out = []
    for i, (_, text, page) in enumerate(toc):
        m = re.match(r"(Part|Chapter) (F\d+|\d+): (.*)$", text)
        if not m:
            continue
        end = toc[i + 1][2] - 1 if i + 1 < len(toc) else doc.page_count
        out.append((m.group(1).lower(), m.group(2), m.group(3), page - 1, end - 1))
    return out


def nest(toc):
    """The bookmarks with each chapter, and what it holds, one level below its Part."""
    out, inside = [], 0
    for level, title, *rest in toc:
        if level == 1:
            inside = 1 if title.startswith("Chapter ") and any(t[1].startswith("Part ") for t in out) else 0
        out.append([level + inside, title, *rest])
    return out


def find_range(doc, kind, label):
    """Return (title, first, last) master page indexes for a part or chapter."""
    secs = sections(doc)
    for i, (k, lab, title, first, last) in enumerate(secs):
        if k == kind and lab == label:
            if kind == "part":                      # a part runs to the end of its last chapter
                for s in secs[i + 1:]:
                    if s[0] == "part":
                        break
                    last = s[4]
            return title, first, last
    raise SystemExit(f"extract: no {kind} {label} in the master")


def chapters_of(doc, part_label):
    """Return the chapter labels that lie inside a part, in order."""
    secs = sections(doc)
    inside, on = [], False
    for k, lab, _, _, _ in secs:
        if k == "part":
            on = lab == part_label
        elif on:
            inside.append(lab)
    return inside


# ------------------------------------------------------------ tags
def _tokens(value):
    """Split a /K value into ('ref', n), ('mcid', n) and ('mcr', dict text) tokens."""
    out = []
    for d, a, b in re.findall(r"(<<.*?>>)|(\d+) 0 R|(\d+)", value):
        out.append(("mcr", d) if d else ("ref", int(a)) if a else ("mcid", int(b)))
    return out


def prune_tags(doc):
    """Remove structure elements that lie on dropped pages and rebuild the parent tree."""
    cat = doc.pdf_catalog()
    kind, val = doc.xref_get_key(cat, "StructTreeRoot")
    if kind != "xref":
        return
    root = int(val.split()[0])
    kept = {doc.page_xref(i): i for i in range(doc.page_count)}
    elements = set()  # structure elements that stay

    def page_of(x):
        k, v = doc.xref_get_key(x, "Pg")
        return int(v.split()[0]) if k == "xref" else None

    def walk(x):
        pg = page_of(x)
        k, v = doc.xref_get_key(x, "K")
        new = []
        for t, n in (_tokens(v) if k != "null" else []):
            if t == "ref":
                if walk(n):
                    new.append(f"{n} 0 R")
            elif t == "mcr":
                m = re.search(r"/Pg (\d+) 0 R", n)
                if m is None or int(m.group(1)) in kept:
                    new.append(n)
            elif pg in kept:
                new.append(str(n))
        if new:
            elements.add(x)
            doc.xref_set_key(x, "K", "[" + " ".join(new) + "]")
            if pg is not None and pg not in kept:
                doc.xref_set_key(x, "Pg", "null")
        return bool(new)

    top = []
    for t, n in _tokens(doc.xref_get_key(root, "K")[1]):
        if walk(n):
            top.append(f"{n} 0 R")
    doc.xref_set_key(root, "K", "[" + " ".join(top) + "]")
    # The index of table headers: an entry left for a dropped page would keep that page in the file.
    names = re.findall(r"(\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f]*>)\s*(\d+) 0 R", doc.xref_get_key(root, "IDTree")[1])
    names = [f"{key} {ref} 0 R" for key, ref in names if int(ref) in elements]
    doc.xref_set_key(root, "IDTree", "<</Names[" + " ".join(names) + "]>>" if names else "null")
    # The parent tree: one entry per kept page, keyed by the page's /StructParents number.
    old = {}
    pt = doc.xref_get_key(root, "ParentTree")[1]
    for key, ref in re.findall(r"(\d+) (\d+) 0 R", re.search(r"/Nums\s*\[(.*?)\]", pt, re.S).group(1)):
        old[int(key)] = int(ref)
    nums = []
    for xref in kept:
        k, v = doc.xref_get_key(xref, "StructParents")
        if k == "int" and int(v) in old:
            nums.append(f"{int(v)} {old[int(v)]} 0 R")
    nums.sort(key=lambda s: int(s.split()[0]))
    doc.xref_set_key(root, "ParentTree", "<</Nums[" + " ".join(nums) + "]>>")


# ------------------------------------------------------------ cover, back page, metadata
def _font(page, name, file):
    page.insert_font(fontname=name, fontfile=str(FONTS / file))


def _text(page, rect, text, font, size, colour=(0.1, 0.1, 0.1), align=0):
    rest = page.insert_textbox(rect, text, fontname=font, fontsize=size, color=colour, align=align)
    if rest < 0:
        raise SystemExit(f"extract: text does not fit on the page: {text[:40]}")


def add_cover(doc, heading, subheading):
    page = doc.new_page(0, width=PAGE_W, height=PAGE_H)
    _font(page, "Spectral-B", "Spectral-Bold.ttf")
    _font(page, "Spectral-R", "Spectral-Regular.ttf")
    _font(page, "Public", "PublicSans-Regular.ttf")
    import fitz
    page.draw_rect(fitz.Rect(54, 150, 378, 154), color=None, fill=(0.1, 0.1, 0.1))
    _text(page, fitz.Rect(54, 170, 378, 290), TITLE, "Spectral-B", 34)
    _text(page, fitz.Rect(54, 300, 378, 400), heading, "Spectral-R", 18)
    if subheading:
        _text(page, fitz.Rect(54, 400, 378, 440), subheading, "Public", 10, (0.3, 0.3, 0.3))
    _text(page, fitz.Rect(54, 540, 378, 580), AUTHOR, "Public", 12)
    _text(page, fitz.Rect(54, 580, 378, 610), SITE, "Public", 9, (0.3, 0.3, 0.3))


ANSWERS_MARK = "Answers to the Questions"


COVER_ALT = "Front cover: Systems Design by Doing, by Peter Bamuhigire."


def _tag_cover(doc, page, alt):
    """Make the whole cover one tagged figure, so that a screen reader can say what it is."""
    kind, ref = doc.xref_get_key(doc.pdf_catalog(), "StructTreeRoot")
    if kind != "xref":
        return
    root = int(ref.split()[0])
    top = int(doc.xref_get_key(root, "K")[1].strip("[]").split()[0])
    key = int(doc.xref_get_key(root, "ParentTreeNextKey")[1])
    fig = doc.get_new_xref()
    doc.update_object(fig, f"<</Type/StructElem/S/Figure/P {top} 0 R/Pg {page.xref} 0 R/K 0/Alt({alt})>>")
    kids = doc.xref_get_key(top, "K")[1].strip("[]")
    doc.xref_set_key(top, "K", f"[{fig} 0 R {kids}]")
    nums = doc.xref_get_key(root, "ParentTree/Nums")[1].rstrip().removesuffix("]")
    doc.xref_set_key(root, "ParentTree", f"<</Nums{nums} {key}[{fig} 0 R]]>>")
    doc.xref_set_key(root, "ParentTreeNextKey", str(key + 1))
    doc.xref_set_key(page.xref, "StructParents", str(key))
    body = doc.get_new_xref()
    doc.update_object(body, "<<>>")
    doc.update_stream(body, b"/Figure<</MCID 0>>BDC\n" + page.read_contents() + b"\nEMC\n")
    page.set_contents(body)


def add_picture_cover(doc, mark=""):
    """Put the cover picture in front; page labels keep the printed numbers.

    A mark is printed on an orange band under the author's name, to tell the answers book from the book.
    """
    import fitz
    page = doc.new_page(0, width=PAGE_W, height=PAGE_H)
    # A JPEG of the same picture is a fraction of the size of the PNG.
    page.insert_image(page.rect, stream=fitz.Pixmap(str(COVER)).tobytes("jpeg", jpg_quality=92))
    if mark:
        _font(page, "Public-B", "PublicSans-Bold.ttf")
        band = fitz.Rect(0, PAGE_H - 40, PAGE_W, PAGE_H)
        page.draw_rect(band, color=None, fill=(0.961, 0.651, 0.137))
        _text(page, band + (0, 8, 0, 0), mark, "Public-B", 18, (0.02, 0.153, 0.298), align=1)
    _tag_cover(doc, page, COVER_ALT + (f" {mark}." if mark else ""))
    doc.set_page_labels([{"startpage": 0, "prefix": "Cover", "style": "", "firstpagenum": 1},
                         {"startpage": 1, "prefix": "", "style": "D", "firstpagenum": 1}])


def add_back(doc):
    import fitz
    page = doc.new_page(-1, width=PAGE_W, height=PAGE_H)
    _font(page, "Spectral-B", "Spectral-Bold.ttf")
    _font(page, "Public", "PublicSans-Regular.ttf")
    _text(page, fitz.Rect(54, 150, 378, 190), TITLE, "Spectral-B", 20)
    _text(page, fitz.Rect(54, 195, 378, 250), f"{AUTHOR}\nLead consultant, Chwezi Core Systems", "Public", 11)
    _text(page, fitz.Rect(54, 270, 378, 310), f"{SITE}\npeter@techguypeter.com", "Public", 11)
    _text(page, fitz.Rect(54, 340, 378, 440),
          "\u00a9 2026 Peter Bamuhigire. This book is free to use, share and distribute, commercial use "
          "included. Please acknowledge the author and cite the book when you use it. Licence: CC BY 4.0.",
          "Public", 9, (0.3, 0.3, 0.3))


def xmp_packet(row):
    f = {"dc:title": row["title"], "dc:creator": row["author"], "dc:description": row["subject"],
         "dc:language": row["language"], "dc:rights": row["rights"], "dc:publisher": row["publisher"],
         "dc:identifier": row["identifier"], "dc:relation": row["relation"],
         "prism:versionIdentifier": row["version"], "xmpRights:WebStatement": row["license"],
         "xmp:CreatorTool": row["creator"], "pdf:Producer": row["producer"],
         "xmp:CreateDate": row["date"] + "T00:00:00Z"}
    body = "".join(f"<{k}>{escape(v)}</{k}>" for k, v in f.items() if v)
    kws = [k.strip() for k in row["keywords"].split(";") if k.strip()]
    body += "<dc:subject><rdf:Bag>" + "".join(f"<rdf:li>{escape(k)}</rdf:li>" for k in kws) + "</rdf:Bag></dc:subject>"
    ns = {"rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#", "dc": "http://purl.org/dc/elements/1.1/",
          "xmp": "http://ns.adobe.com/xap/1.0/", "pdf": "http://ns.adobe.com/pdf/1.3/",
          "xmpRights": "http://ns.adobe.com/xap/1.0/rights/",
          "prism": "http://prismstandard.org/namespaces/basic/2.0/"}
    decl = " ".join(f'xmlns:{k}="{v}"' for k, v in ns.items())
    return ('<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/">'
            f'<rdf:RDF {decl}><rdf:Description rdf:about="">{body}</rdf:Description></rdf:RDF></x:xmpmeta>'
            '<?xpacket end="w"?>')


def write_metadata(doc, row):
    doc.set_metadata({"title": row["title"], "author": row["author"], "subject": row["subject"],
                      "keywords": row["keywords"], "creator": row["creator"], "producer": row["producer"],
                      "creationDate": "D:" + row["date"].replace("-", "") + "000000Z",
                      "modDate": "D:" + row["date"].replace("-", "") + "000000Z"})
    doc.set_xml_metadata(xmp_packet(row))


# ------------------------------------------------------------ descriptions
def _plain(text):
    return re.sub(r"\s+", " ", re.sub(r"[*`]", "", text)).replace("'", "\u2019").strip()


def _join(parts, limit=300):
    """The first sentence, then each later one that still fits."""
    out = parts[0]
    for p in parts[1:]:
        if len(out) + 1 + len(p) <= limit:
            out += " " + p
    return out


def from_book(kind, label, title, book=ROOT / "book"):
    """(description, keywords) from the book's own Markdown, or None when it has no such chapter or part.

    A chapter is described by its problem and goals headings and the terms it introduces;
    a part by its problem, what the reader can do at the end, and its chapter titles.
    """
    head = re.compile(rf"(?m)^##? {kind.capitalize()} {re.escape(label)}: (.*)$")
    for path in sorted(pathlib.Path(book).glob("part[0-9].md")):
        text = path.read_text(encoding="utf-8")
        m = head.search(text)
        if m and _plain(m.group(1)) == _plain(title):
            break
    else:
        return None
    name = _plain(title)
    lead = f"{kind.capitalize()} {label} of {TITLE}: {name}."
    if kind == "part":
        problem = re.search(r"\*The problem\.\*\s+(.*?[.?!])(?=\s)", text)
        end = re.search(r"\*At the end of this part\*,? (you can .*?\.)(?=\s)", text)
        parts = [lead] + ([_plain(problem.group(1))] if problem else [])
        parts += ["By the end " + _plain(end.group(1))] if end else []
        parts.append("Every chapter ends in a lab you run on your own computer.")
        words = [_plain(t) for t in re.findall(r"(?m)^## Chapter F?\d+: (.*)$", text)]
    else:
        body = re.split(r"(?m)^## ", text[m.end():])[0]
        heads = [re.search(rf"(?m)^### {re.escape(label)}\.{n} (?:The problem: |Learning goals: )?(.*)$", body)
                 for n in (1, 2)]
        parts = [lead] + [_plain(h.group(1)).rstrip(".") + "." for h in heads if h]
        parts.append("With a lab you run on your own computer.")
        met = re.search(r"You will meet: (.*?)\. Time:", body)
        terms = re.sub(r" \([^)]*\)", "", _plain(met.group(1))) if met else ""
        words = [w.strip() for w in re.split(r"[,;] ", terms) if w.strip()][:8]
    keys = []
    for w in KEEP_KEYWORDS + [name if name[:2].isupper() else name[0].lower() + name[1:]] + words:
        w = w.replace(";", ",")
        if w.lower() not in [k.lower() for k in keys]:
            keys.append(w)
    return _join(parts), "; ".join(keys)


def _chapter_text(master, first, last):
    return " ".join(master[i].get_text() for i in range(first, last + 1))


def describe(kind, label, title, text):
    """Build a 150 to 300 character description from the master's own text."""
    flat = re.sub(r"\s+", " ", re.sub("[\u00ad\u200b\x00]", "", text))
    goals = re.search(r"you will be able to:?\s*(.*?)(?:\d+\.\d+ |$)", flat)
    items = []
    if goals:
        items = [g.strip(" ;.") for g in re.split(r"[\u2022\u25cf\u2013-]\s+", goals.group(1)) if g.strip(" ;.")]
    lead = (f"Chapter {label} of {TITLE}: {title}." if kind == "chapter"
            else f"Part {label} of {TITLE}: {title}.")
    desc = lead
    if items:
        desc += " By the end you can " + items[0][0].lower() + items[0][1:]
        if len(desc) + len(items[1] if len(items) > 1 else "") < 270 and len(items) > 1:
            desc += " and " + items[1][0].lower() + items[1][1:]
        desc += "."
    while len(desc) < 150:
        desc += " It comes with a lab you run on your own computer."
    if len(desc) > 300:
        desc = desc[:297].rsplit(" ", 1)[0] + "..."
    return desc


def keywords_for(title, text):
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z-]{3,}", title.lower())]
    return "; ".join(KEEP_KEYWORDS + [title.lower()] + [w for w in words if w not in KEEP_KEYWORDS][:3])


# ------------------------------------------------------------ extraction
def extract(master_path, kind, label, out, meta_rows):
    import fitz
    master = fitz.open(master_path)
    title, first, last = find_range(master, kind, label)
    text = _chapter_text(master, first, last)
    toc = [t for t in master.get_toc() if first + 1 <= t[2] <= last + 1]
    name_part = f"part{label}" if kind == "part" else f"ch{label.lower()}"
    fname = f"systems-design-by-doing-{name_part}-{slug(title)}.pdf"
    heading = f"Part {label}: {title}" if kind == "part" else f"Chapter {label}: {title}"
    # Close the first handle before select(): two open handles on one file made
    # PyMuPDF 1.27 corrupt its heap in select() on Windows (crash 0xc0000374).
    master.close()
    doc = fitz.open(master_path)
    # select() also prunes the tag tree, and on the full book that corrupted memory in most runs
    # (crash 0xc0000005). Hide the tree from it; prune_tags() does that work.
    cat = doc.pdf_catalog()
    found, tree = doc.xref_get_key(cat, "StructTreeRoot")
    doc.xref_set_key(cat, "StructTreeRoot", "null")
    doc.select(list(range(first, last + 1)))
    if found == "xref":
        doc.xref_set_key(cat, "StructTreeRoot", tree)
    prune_tags(doc)
    doc.xref_set_key(cat, "MarkInfo", "<</Marked true>>")
    doc.xref_set_key(cat, "Lang", "(en-GB)")
    add_cover(doc, heading, f"Pages {first + 1} to {last + 1} of the book")
    add_back(doc)
    doc.set_toc([[1, "Cover", 1]] + nest([[lv, t, p - first + 1] for lv, t, p in toc]))
    subject, words = from_book(kind, label, title) or (describe(kind, label, title, text), keywords_for(title, text))
    row = {"file": fname, "title": f"{TITLE}, {heading}", "author": AUTHOR,
           "subject": subject, "keywords": words,
           "language": "en-GB", "rights": RIGHTS, "publisher": SITE,
           "identifier": f"https://{SITE}/pdf/{fname}",
           "relation": f"Extract of {TITLE}, pages {first + 1} to {last + 1}",
           "version": VERSION, "date": DATE, "creator": CREATOR, "producer": PRODUCER,
           "pages": str(doc.page_count), "license": LICENCE_URL}
    write_metadata(doc, row)
    out.mkdir(parents=True, exist_ok=True)
    target = out / fname
    doc.save(target, garbage=4, deflate=True, clean=False)
    meta_rows[fname] = row
    print(f"extract: wrote {fname} ({doc.page_count} pages, master pages {first + 1} to {last + 1})")
    return target, (first, last)


def extract_book(master_path, out, meta_rows, answers=False):
    """Write the whole book, or the answers book, with its cover in front and its metadata."""
    import fitz
    doc = fitz.open(master_path)
    cat = doc.pdf_catalog()
    doc.xref_set_key(cat, "MarkInfo", "<</Marked true>>")
    doc.xref_set_key(cat, "Lang", "(en-GB)")
    add_picture_cover(doc, ANSWERS_MARK if answers else "")
    if answers:
        add_back(doc)
    else:
        doc.set_toc(nest(doc.get_toc(simple=False)))
    fname = f"systems-design-by-doing-{'answers' if answers else 'complete-book'}.pdf"
    row = {"file": fname, "title": f"{TITLE}: {ANSWERS_MARK}" if answers else TITLE, "author": AUTHOR,
           "subject": ("Answers to the questions in all one hundred chapters of Systems Design by Doing, in the "
                       "book's order and with its numbers. Most answers also name the wrong answer that readers "
                       "often give and say why it is wrong.") if answers else (
                       "Systems Design by Doing is a practical guide to systems design for beginners and "
                       "working engineers: ten chapters of foundations, ninety chapters of design, and a "
                       "lab for every chapter that runs on your own computer."),
           "keywords": "systems design; software architecture; distributed systems; labs; "
                       + ("answers to exercises" if answers else "practical guide"),
           "language": "en-GB", "rights": RIGHTS, "publisher": SITE,
           "identifier": f"https://{SITE}/pdf/{fname}",
           "relation": f"Goes with {TITLE}, the complete book" if answers else "",
           "version": VERSION, "date": DATE, "creator": CREATOR, "producer": PRODUCER,
           "pages": str(doc.page_count), "license": LICENCE_URL}
    write_metadata(doc, row)
    out.mkdir(parents=True, exist_ok=True)
    # garbage=4 compares every object with every other: minutes here, and Typst writes no duplicates.
    doc.save(out / fname, garbage=1, deflate=True, clean=False)
    meta_rows[fname] = row
    print(f"extract: wrote {fname} ({doc.page_count} pages, the {'answers' if answers else 'whole'} book)")


def update_meta(path, rows):
    existing = {}
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                existing[r["file"]] = r
    existing.update(rows)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        for k in sorted(existing):
            w.writerow({c: existing[k].get(c, "") for c in COLUMNS})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--master", required=True, help="compiled master PDF")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--book", action="store_true", help="write the whole book with its metadata")
    g.add_argument("--answers", action="store_true", help="write the answers book, from answers.pdf")
    g.add_argument("--part", help="part number: extract the part and every chapter in it")
    g.add_argument("--chapter", help="chapter label, for example 3 or F2")
    ap.add_argument("--out", default=str(ROOT / "build" / "pdf"), help="output folder (default build/pdf)")
    ap.add_argument("--meta", default=str(META), help="metadata CSV to update (default tools/pdf_meta.csv)")
    a = ap.parse_args(argv)
    import fitz
    rows = {}
    out = pathlib.Path(a.out)
    if a.book or a.answers:
        extract_book(a.master, out, rows, a.answers)
    elif a.chapter:
        extract(a.master, "chapter", a.chapter, out, rows)
    else:
        extract(a.master, "part", a.part, out, rows)
        for lab in chapters_of(fitz.open(a.master), a.part):
            extract(a.master, "chapter", lab, out, rows)
    update_meta(pathlib.Path(a.meta), rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
