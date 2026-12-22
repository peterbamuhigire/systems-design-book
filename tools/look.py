"""Render figures at print size, enlarged, on one sheet to look at.

Usage: python tools/look.py [--out build/look/out.png] [--grey] figure.svg ...
Needs typst on the PATH and PyMuPDF. Up to about six figures make a readable sheet.
"""
import argparse
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--out", default="build/look/out.png")
    p.add_argument("--grey", action="store_true", help="greyscale (needs pillow)")
    a = p.parse_args()
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    body = "#set page(width: 4.9in, height: auto, margin: 0.2in)\n#set text(font: \"Public Sans\", size: 7pt, fill: luma(120))\n"
    for name in a.files:
        rel = pathlib.Path(name).resolve().relative_to(ROOT).as_posix()
        body += f'#raw("{rel}")\n#image("/{rel}", width: 4.5in)\n#v(6pt)\n'
    src = out.with_suffix(".typ")
    src.write_text(body, encoding="utf-8")
    pdf = out.with_suffix(".pdf")
    r = subprocess.run(["typst", "compile", "--root", str(ROOT), "--font-path", str(ROOT / "typeset" / "fonts"),
                        "--ignore-system-fonts", str(src), str(pdf)], capture_output=True, text=True)
    if r.returncode:
        print(r.stderr)
        return 1
    import fitz     # through the PDF, as in the book: Typst's own PNG output can slice glyphs
    with fitz.open(pdf) as doc:
        doc[0].get_pixmap(dpi=170).save(out)
    if a.grey:
        from PIL import Image
        Image.open(out).convert("L").save(out)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
