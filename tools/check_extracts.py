"""check_extracts: every extracted page must equal the master page it came from (K03-02, D12).

Usage:
  python -B tools/check_extracts.py --build --part 1     build Part 1, extract it, compare
  python -B tools/check_extracts.py --part 1             compare the extracts already in build/pdf
Options: --master FILE (default build/master/pdf/partN.pdf), --pdf DIR (default build/pdf),
--meta FILE (default tools/pdf_meta.csv), --dpi N (default 72).

For each extract of the part (the part PDF and each chapter PDF) the master pages named
in its Relation field ("pages x to y") are rendered next to the extract's pages after the
cover; the pixels must match exactly. The cover is page 1 and the back page is the last
page; both must exist and the page count must be the master range plus two. Exit 1 on any
difference. Needs PyMuPDF and, for --build, the typst command.
"""
import argparse
import csv
import hashlib
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def render(page, dpi):
    import fitz
    z = dpi / 72
    return hashlib.sha256(page.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False).samples).hexdigest()


def compare(master_path, extract_path, first, last, dpi=72):
    """Return a list of findings comparing master[first..last] with extract[1..-2] (0-based)."""
    import fitz
    m, e = fitz.open(master_path), fitz.open(extract_path)
    name = pathlib.Path(extract_path).name
    found = []
    want = last - first + 1 + 2
    if e.page_count != want:
        return [f"{name}: {e.page_count} pages, expected {want} (master range plus cover and back page)"]
    flat = lambda t: " ".join(t.split())
    if "Systems Design by Doing" not in flat(e[0].get_text()):
        found.append(f"{name}: page 1 is not a cover")
    if "CC BY 4.0" not in flat(e[-1].get_text()):
        found.append(f"{name}: the last page is not the back page")
    for i in range(first, last + 1):
        if render(m[i], dpi) != render(e[i - first + 1], dpi):
            found.append(f"{name}: master page {i + 1} differs from extract page {i - first + 2}")
    return found


def rows_for(meta, part, master=None):
    """Return [(file, first, last)] for the part PDF and its chapter PDFs listed in the metadata."""
    out = []
    labels = None
    if master is not None and pathlib.Path(master).exists():
        sys.path.insert(0, str(ROOT / "tools"))
        import extract
        import fitz
        labels = {lab.lower() for lab in extract.chapters_of(fitz.open(master), part)}
    with open(meta, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            m = re.search(r"pages (\d+) to (\d+)$", r["relation"])
            if not m:
                continue
            is_part = f"-part{part}-" in r["file"]
            is_chapter = "-ch" in r["file"] and r["title"].split(", ")[-1].startswith("Chapter")
            if is_chapter and labels is not None:
                is_chapter = re.search(r"-ch([a-z0-9]+)-", r["file"]).group(1) in labels
            if is_part or is_chapter:
                out.append((r["file"], int(m.group(1)) - 1, int(m.group(2)) - 1))
    return out


def check_all(a):
    """Compare every extract row of the metadata file with the whole-book master."""
    master = pathlib.Path(a.master or ROOT / "build" / "master" / "pdf" / "book.pdf")
    if not master.exists():
        print(f"check_extracts: master {master.name} not found")
        return 1
    found, n = [], 0
    with open(a.meta, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            m = re.search(r"pages (\d+) to (\d+)$", r["relation"])
            if not m:
                continue
            n += 1
            path = pathlib.Path(a.pdf_dir) / r["file"]
            first, last = int(m.group(1)) - 1, int(m.group(2)) - 1
            found += compare(master, path, first, last, a.dpi) if path.exists() else [f"{r['file']}: not found"]
    for x in found:
        print(x)
    print(f"check_extracts: {n} extracts, {len(found)} findings")
    return 1 if found or n == 0 else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf_dir", nargs="?", help="check every extract in this folder against the whole-book master")
    ap.add_argument("--part", help="part number")
    ap.add_argument("--build", action="store_true", help="build the master and extract before comparing")
    ap.add_argument("--master")
    ap.add_argument("--pdf", default=str(ROOT / "build" / "pdf"))
    ap.add_argument("--meta", default=str(ROOT / "tools" / "pdf_meta.csv"))
    ap.add_argument("--dpi", type=int, default=72)
    a = ap.parse_args(argv)
    if a.pdf_dir:
        return check_all(a)
    if not a.part:
        ap.error("give a folder or --part")
    master = pathlib.Path(a.master or ROOT / "build" / "master" / "pdf" / f"part{a.part}.pdf")
    if a.build:
        for cmd in ([sys.executable, "-B", str(ROOT / "tools" / "typeset.py"), "--part", a.part,
                     "--out", str(ROOT / "build" / "master")],
                    [sys.executable, "-B", str(ROOT / "tools" / "extract.py"), "--master", str(master),
                     "--part", a.part, "--out", a.pdf, "--meta", a.meta]):
            # A native crash inside PyMuPDF (heap corruption, exit code not 0, 1 or 2)
            # is retried up to three times. Output is deterministic and every page is
            # compared below, so a retry cannot hide a wrong extract.
            for attempt in range(3):
                code = subprocess.run(cmd, cwd=ROOT).returncode
                if code in (0, 1, 2):
                    break
                print(f"check_extracts: build step crashed (exit {code}), retrying")
            if code:
                print("check_extracts: a build step failed")
                return 1
    if not master.exists():
        print(f"check_extracts: master {master.name} not found (use --build)")
        return 1
    todo = rows_for(a.meta, a.part, master)
    if not todo:
        print("check_extracts: no extract rows for this part in the metadata file")
        return 1
    found = []
    for fname, first, last in todo:
        path = pathlib.Path(a.pdf) / fname
        found += compare(master, path, first, last, a.dpi) if path.exists() else [f"{fname}: not found"]
    for f in found:
        print(f)
    print(f"check_extracts: {len(todo)} extracts, {len(found)} findings")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
