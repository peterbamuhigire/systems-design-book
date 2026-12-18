"""check_pdf: metadata and structure checker for the book's PDFs (K02-05, D19).

Usage: python tools/check_pdf.py [--draft] [--meta tools/pdf_meta.csv] FILE.pdf|FOLDER ...

Every PDF has one row in tools/pdf_meta.csv (the file name is the key). The
checker reads the document information and the XMP packet of each PDF and
fails on: a missing, empty, default or mismatched field; a description outside
150 to 300 characters; private data in the metadata; a wrong page count; a
missing bookmark tree; missing tags; a figure without alt text; an image with
no figure tag; a font that is not embedded.

--draft accepts an illustration placeholder: a Figure whose alt text starts
with "Illustration placeholder:". Every other check still gates.
With no PDF given, only the metadata file itself is checked.
Needs PyMuPDF (pip install pymupdf).
"""
import argparse
import csv
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
META = ROOT / "tools" / "pdf_meta.csv"
COLUMNS = ["file", "title", "author", "subject", "keywords", "language", "rights", "publisher",
           "identifier", "relation", "version", "date", "creator", "producer", "pages", "license"]
OPTIONAL = {"relation"}          # the whole book has no relation row
DEFAULTS = {"untitled", "anonymous", "unknown", "microsoft word", "none", "n/a", "title", "author",
            "document", "pdf", "(anonymous)", "(unspecified)", "microsoft\u00ae word"}
PUBLIC_EMAIL = "peter@techguypeter.com"
# Written with character classes so this file does not itself match the privacy scan.
PRIVATE = [r"[A-Za-z]:[\\/]+Us[e]rs[\\/]", r"/(home|Us[e]rs)/[A-Za-z]", r"wamp[6]4", r"App[D]ata",
           r"info@chwezi[c]ore", r"Shared dri[v]es"]
PLACEHOLDER = "Illustration placeholder:"
NS = {"rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#", "dc": "http://purl.org/dc/elements/1.1/",
      "xmp": "http://ns.adobe.com/xap/1.0/", "pdf": "http://ns.adobe.com/pdf/1.3/",
      "xmpRights": "http://ns.adobe.com/xap/1.0/rights/", "prism": "http://prismstandard.org/namespaces/basic/2.0/"}


def load_meta(path):
    """Return ({file: row}, findings) for the metadata CSV."""
    findings, rows = [], {}
    if not path.exists():
        return rows, [("meta", f"{path.name} is missing")]
    with path.open(encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (rd.fieldnames or [])]
        if missing:
            return rows, [("meta", "columns missing: " + ", ".join(missing))]
        for i, r in enumerate(rd, 2):
            name = r["file"]
            if name in rows:
                findings.append(("meta", f"{name}: duplicate row"))
            rows[name] = r
            for c in COLUMNS:
                if not r[c].strip() and c not in OPTIONAL:
                    findings.append(("empty", f"{name}: {c} is empty in the metadata file (line {i})"))
            n = len(r["subject"].strip())
            if r["subject"].strip() and not 150 <= n <= 300:
                findings.append(("length", f"{name}: description is {n} characters, not 150 to 300"))
    return rows, findings


def xmp_values(xml):
    """Return {key: [text, ...]} from an XMP packet; keys are 'dc:title' and so on."""
    out = {}
    start = xml.find("<x:xmpmeta")
    if start < 0:
        start = xml.find("<rdf:RDF")
    if start < 0:
        return out
    root = ET.fromstring(xml[start:xml.rfind(">") + 1] if "<?xpacket end" in xml else xml[start:])
    rev = {v: k for k, v in NS.items()}
    for el in root.iter():
        if not el.tag.startswith("{"):
            continue
        uri, local = el.tag[1:].split("}")
        if uri not in rev or uri == NS["rdf"]:
            continue
        key = f"{rev[uri]}:{local}"
        items = [li.text or "" for li in el.iter(f"{{{NS['rdf']}}}li")]
        if not items and (el.text or "").strip():
            items = [el.text.strip()]
        if items:
            out[key] = items
    for el in root.iter(f"{{{NS['rdf']}}}Description"):      # attribute form
        for k, v in el.attrib.items():
            if k.startswith("{"):
                uri, local = k[1:].split("}")
                if uri in rev and uri != NS["rdf"]:
                    out.setdefault(f"{rev[uri]}:{local}", [v])
    return out


def find_figures(doc):
    """Return the alt text of every /Figure structure element ('' when absent)."""
    figs = []
    for x in range(1, doc.xref_length()):
        try:
            if doc.xref_get_key(x, "S") != ("name", "/Figure"):
                continue
        except Exception:
            continue
        kind, val = doc.xref_get_key(x, "Alt")
        figs.append("" if kind == "null" else val.strip("()") if kind == "string" else val)
    return figs


def check(path, row, draft=False):
    import fitz
    found = []
    name = pathlib.Path(path).name
    try:
        doc = fitz.open(path)
    except Exception as e:
        return [("open", f"{name}: cannot open ({e})")]
    if row is None:
        found.append(("meta", f"{name}: no row in the metadata file"))
        row = {c: "" for c in COLUMNS}
        row_missing = True
    else:
        row_missing = False
    info = doc.metadata or {}
    try:
        xmp = xmp_values(doc.get_xml_metadata() or "")
    except ET.ParseError:
        xmp = {}
        found.append(("xmp", f"{name}: the XMP packet does not parse"))
    if not xmp:
        found.append(("xmp", f"{name}: no XMP metadata"))

    def first(k):
        return (xmp.get(k) or [""])[0]

    # info dictionary: field -> (info key, expected)
    for label, key in (("title", "title"), ("author", "author"), ("subject", "subject"),
                       ("keywords", "keywords"), ("creator", "creator"), ("producer", "producer")):
        val = (info.get(key) or "").strip()
        if not val:
            found.append(("missing", f"{name}: info {label} is missing or empty"))
        elif val.lower() in DEFAULTS:
            found.append(("default", f"{name}: info {label} is a tool default ({val})"))
        elif not row_missing and row.get(label) and val != row[label].strip():
            found.append(("mismatch", f"{name}: info {label} differs from the metadata file"))
    # XMP: field -> (xmp key, expected)
    pairs = (("title", "dc:title"), ("author", "dc:creator"), ("subject", "dc:description"),
             ("language", "dc:language"), ("rights", "dc:rights"), ("publisher", "dc:publisher"),
             ("identifier", "dc:identifier"), ("relation", "dc:relation"), ("version", "prism:versionIdentifier"),
             ("license", "xmpRights:WebStatement"), ("creator", "xmp:CreatorTool"), ("producer", "pdf:Producer"))
    for label, key in pairs:
        if xmp == {}:
            break
        want = row.get(label, "").strip()
        val = first(key).strip()
        if not val:
            if label == "relation" and not want:
                continue
            found.append(("missing", f"{name}: XMP {key} is missing or empty"))
        elif val.lower() in DEFAULTS:
            found.append(("default", f"{name}: XMP {key} is a tool default ({val})"))
        elif want and val != want:
            found.append(("mismatch", f"{name}: XMP {key} differs from the metadata file"))
    if xmp:
        kw = [k.strip() for k in (xmp.get("dc:subject") or []) if k.strip()]
        want = [k.strip() for k in row.get("keywords", "").split(";") if k.strip()]
        if not kw:
            found.append(("missing", f"{name}: XMP dc:subject (keywords) is missing or empty"))
        elif want and kw != want:
            found.append(("mismatch", f"{name}: XMP keywords differ from the metadata file"))
        date = first("xmp:CreateDate")[:10]
        if not date:
            found.append(("missing", f"{name}: XMP xmp:CreateDate is missing or empty"))
        elif row.get("date") and date != row["date"].strip()[:10]:
            found.append(("mismatch", f"{name}: XMP date differs from the metadata file"))
    # private data anywhere in the metadata
    blob = " ".join(str(v) for v in info.values()) + " " + (doc.get_xml_metadata() or "")
    for pat in PRIVATE:
        if re.search(pat, blob):
            found.append(("private", f"{name}: private data in the metadata (pattern {pat})"))
    for m in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", blob):
        if m != PUBLIC_EMAIL:
            found.append(("private", f"{name}: an email address other than the public one in the metadata"))
            break
    # pages
    if row.get("pages") and str(doc.page_count) != row["pages"].strip():
        found.append(("pages", f"{name}: {doc.page_count} pages, the metadata file says {row['pages'].strip()}"))
    # bookmarks, tags
    if not doc.get_toc():
        found.append(("bookmarks", f"{name}: no bookmark tree"))
    cat = doc.pdf_catalog()
    marked = doc.xref_get_key(cat, "MarkInfo")[1].replace(" ", "")
    if "/Markedtrue" not in marked or doc.xref_get_key(cat, "StructTreeRoot")[0] == "null":
        found.append(("tags", f"{name}: not a tagged PDF (no MarkInfo or no structure tree)"))
    # figures and images
    alts = find_figures(doc)
    for alt in alts:
        if not alt:
            found.append(("alt", f"{name}: a Figure has no alt text"))
        elif alt.startswith(PLACEHOLDER) and not draft:
            found.append(("alt", f"{name}: an illustration placeholder in a final PDF"))
    images = {x[0] for p in doc for x in p.get_images(full=True)}
    if len(images) > len(alts):
        found.append(("alt", f"{name}: {len(images)} images but {len(alts)} Figure elements with alt text"))
    # fonts
    seen = set()
    for p in doc:
        for xref, ext, typ, base, *_ in p.get_fonts():
            if xref in seen:
                continue
            seen.add(xref)
            if ext == "n/a" and typ != "Type3":
                found.append(("font", f"{name}: font {base} is not embedded"))
    return found


def run(pdfs, meta_path=META, draft=False):
    rows, found = load_meta(meta_path)
    found = [(None, k, m) for k, m in found]
    for p in pdfs:
        name = pathlib.Path(p).name
        found += [(name, k, m) for k, m in check(p, rows.get(name), draft)]
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdfs", nargs="*")
    ap.add_argument("--meta", default=str(META))
    ap.add_argument("--draft", action="store_true", help="accept illustration placeholders")
    a = ap.parse_args(argv)
    pdfs = []
    for p in a.pdfs:                      # a folder stands for every PDF in it
        pdfs += sorted(str(f) for f in pathlib.Path(p).glob("*.pdf")) if pathlib.Path(p).is_dir() else [p]
    found = run(pdfs, pathlib.Path(a.meta), a.draft)
    for _, kind, msg in found:
        print(f"{kind}: {msg}")
    print(f"check_pdf: {len(pdfs)} PDFs, {len(found)} findings")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
