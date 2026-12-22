"""Carry each drawing's hash and description from the SVG to the register and the book.

The SVG's <desc> is the alt text: written once, in the figure's script. This copies it to
alt_text in figures/register.csv and to the image lines of the book, and stores the
file's sha256. A figure that changed loses its checker and its sign-off, because those
were given to the old drawing.

Usage: python tools/sync_figures.py [--check] [part0 appendix ...]   (folders of figures/; default all)
"""
import csv
import hashlib
import io
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
NS = "{http://www.w3.org/2000/svg}"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    check = "--check" in args
    only = {a for a in args if a != "--check"}
    reg = ROOT / "figures" / "register.csv"
    raw = reg.read_bytes().decode("utf-8")
    reader = csv.DictReader(io.StringIO(raw, newline=""))
    rows, alts, changed = list(reader), {}, []
    for r in rows:
        out = r["output_files"].strip()
        if not out.endswith(".svg") or ";" in out or only and out.split("/")[1] not in only:
            continue
        data = (ROOT / out).read_bytes()
        alt = " ".join(ET.fromstring(data).find(NS + "desc").text.split())
        alts[pathlib.PurePosixPath(out).name] = alt
        sha = hashlib.sha256(data).hexdigest()
        if (sha, alt) != (r["output_sha256"], r["alt_text"]):
            changed.append(r["label"])
            if sha != r["output_sha256"]:
                r.update(status="made", checked_by="", checked_on="", signed_off_by="", signed_off_on="")
            r.update(output_sha256=sha, alt_text=alt)
    for part in [*sorted((ROOT / "book").glob("part*.md")), ROOT / "book" / "appendices.md"]:
        old = part.read_bytes().decode("utf-8")

        def line(m):
            alt = alts.get(m.group(2).rsplit("/", 1)[1], m.group(1))
            return f"![{alt}]({m.group(2)})"

        new = re.sub(r"(?m)^!\[(.*)\]\((\.\./figures/[^)]+\.svg)\)$", line, old)
        if new != old:
            changed.append(part.name)
            if not check:
                part.write_bytes(new.encode("utf-8"))
    if changed and not check:
        buf = io.StringIO(newline="")
        w = csv.DictWriter(buf, reader.fieldnames, lineterminator="\r\n" if "\r\n" in raw else "\n")
        w.writeheader()
        w.writerows(rows)
        reg.write_bytes(buf.getvalue().encode("utf-8"))
    print(f"sync_figures: {len(changed)} {'to change' if check else 'changed'}: {', '.join(changed)}")
    return 1 if check and changed else 0


if __name__ == "__main__":
    sys.exit(main())
