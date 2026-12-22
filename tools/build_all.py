"""build_all: build every PDF and the web export, then check them, in one command.

Usage:
  python -B tools/build_all.py                 build and check everything
  python -B tools/build_all.py --skip-typeset  reuse build/master/pdf/book.pdf
  python -B tools/build_all.py --final         check the PDFs as a release (no placeholders)

Steps, each from the repository root:
  1. tools/typeset.py --book                    the whole-book master, build/master/pdf/book.pdf
     tools/answers.py                           the answers book, build/master/pdf/answers.pdf
  2. tools/extract.py --master ... --part N     N = 0 to 9: each part and its chapters, into build/pdf
  3. tools/extract.py --master ... --book       the whole book with its own metadata row
     tools/extract.py --master ... --answers    the answers book, with its marked cover
  4. tools/check_extracts.py build/pdf          every extract page equals its master page
  5. tools/check_pdf.py [--draft] build/pdf     metadata and structure of all 112 PDFs
  6. tools/check_house_style.py                 fonts, headings, margins and page fill of every PDF
  7. tools/export_web.py                        one Markdown page per chapter into web/
  8. tools/check_web_export.py                  the web export is complete

Every part is cut from the same whole-book master, so page numbers and cross
references agree across the book, part and chapter PDFs. Extraction updates
tools/pdf_meta.csv. Stops at the first failing step and exits with its status.
Needs the typst command and PyMuPDF. The extracts run four at a time.
"""
import argparse
import concurrent.futures
import csv
import pathlib
import subprocess
import sys
import tempfile
import time

import extract

ROOT = pathlib.Path(__file__).resolve().parent.parent
MASTER = "build/master/pdf/book.pdf"
ANSWERS = "build/master/pdf/answers.pdf"
PARTS = range(10)
WORKERS = 4


def run(args):
    """Run one tool from the repository root; return (exit status, output)."""
    p = subprocess.run([sys.executable, "-B", *args], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def step(name, args):
    t = time.time()
    code, out = run(args)
    tail = "\n".join(out.splitlines()[-3:])
    print(f"build_all: {name}: exit {code} ({time.time() - t:.0f} s)\n{tail}", flush=True)
    if code:
        raise SystemExit(code)


def extract_all():
    """Extract the parts and the book, a few at a time.

    One process each, because PyMuPDF crashed when one process held two handles on the
    master (see extract.py), and one metadata file each, joined at the end.
    """
    jobs = [("book", MASTER, ["--book"]), ("answers", ANSWERS, ["--answers"])]
    jobs += [(f"part {n}", MASTER, ["--part", str(n)]) for n in PARTS]
    with tempfile.TemporaryDirectory() as tmp:
        def job(item):
            name, master, args = item
            meta = pathlib.Path(tmp) / (name.replace(" ", "") + ".csv")
            step(f"extract {name}", ["tools/extract.py", "--master", master, *args, "--meta", str(meta)])
            return meta
        with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
            metas = list(pool.map(job, jobs))
        rows = {}
        for meta in metas:
            with meta.open(encoding="utf-8", newline="") as f:
                rows.update({r["file"]: r for r in csv.DictReader(f)})
        extract.update_meta(extract.META, rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--skip-typeset", action="store_true", help="reuse the existing master")
    ap.add_argument("--final", action="store_true", help="release check: no placeholders allowed")
    a = ap.parse_args(argv)
    if not a.skip_typeset:
        step("typeset", ["tools/typeset.py", "--book"])
    step("typeset answers", ["tools/answers.py"])
    if not (ROOT / MASTER).exists():
        raise SystemExit(f"build_all: {MASTER} not found; run without --skip-typeset")
    extract_all()
    step("check extracts", ["tools/check_extracts.py", "build/pdf"])
    step("check pdf", ["tools/check_pdf.py", *([] if a.final else ["--draft"]), "build/pdf"])
    pdfs = [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "build/pdf").rglob("*.pdf"))]
    step("house style", ["tools/check_house_style.py", *pdfs])
    step("export web", ["tools/export_web.py"])
    step("check web export", ["tools/check_web_export.py"])
    print("build_all: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
