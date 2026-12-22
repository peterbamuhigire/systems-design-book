"""Put each finished opening picture in the book and in the figure register.

A picture is finished when figures/illustrations/scenes/<id>.py and figures/illustrations/out/<id>.svg
both exist. The SVG gives the title and the description (alt text); the script's CAPTION gives the
caption. A chapter's picture goes after its "Needs" line, a part's before "The problem". Pictures
carry no figure number, so the numbered figures keep theirs. A changed picture loses its check.

Usage: python tools/place_openers.py [--check] [--all]
  --check   change nothing; exit 1 if the book or the register is out of date
  --all     also exit 1 while any scene of SCENES.md has no picture
"""
import argparse
import ast
import csv
import hashlib
import io
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
NS = "{http://www.w3.org/2000/svg}"
DIR = "figures/illustrations"
CREDIT = "Drawn as code with Claude Opus 5.6, directed by Peter Bamuhigire"


def scenes(root):
    """(chapter label, file id, scene) for each planned picture, in the order of SCENES.md."""
    found = re.findall(r"(?m)^(F?\d+|Part \d) \| ([^|]+) \|", (root / DIR / "SCENES.md").read_text(encoding="utf-8"))
    return [(label, label.lower().replace(" ", ""), scene.strip()) for label, scene in found]


def script_caption(path):
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "CAPTION":
            return " ".join(ast.literal_eval(node.value).split())
    raise SystemExit(f"{path.name}: no CAPTION")


def picture(root, label, name, scene):
    """The register row of one finished picture."""
    script, out = f"{DIR}/scenes/{name}.py", f"{DIR}/out/{name}.svg"
    data = (root / out).read_bytes()
    svg = ET.fromstring(data)
    title, alt = (" ".join(svg.find(NS + t).text.split()) for t in ("title", "desc"))
    part = label.startswith("Part")
    where = f"{label} opening" if part else f"Section {label}.1"
    return dict(label=f"Opening picture {label}", chapter=label, section_cited="" if part else f"{label}.1", kind="illustration",
                title=title, claim=scene, reader_question="What does the situation look like?", source_of_truth=where,
                generator=f"python {script}", source_file=script, output_files=out, output_sha256=hashlib.sha256(data).hexdigest(),
                caption=script_caption(root / script), alt_text=alt, credit=CREDIT, licence="CC BY 4.0", ai_assisted="yes",
                made_by="AI maker, pictures", status="made", open_findings="0")


def place(text, r):
    """The part file with this picture's block put in, or replaced where it stands."""
    name = re.escape(r["output_files"])
    text = re.sub(rf"(?m)^!\[.*\]\(\.\./{name}\)\n\n\*\*Opening picture\.\*\* .*\n\n", "", text)
    block = f"![{r['alt_text']}](../{r['output_files']})\n\n**Opening picture.** {r['caption']}\n\n"
    if r["chapter"].startswith("Part"):
        at = re.search(r"(?m)^\*The problem\.\*", text)
    else:
        head = re.search(rf"(?m)^## Chapter {r['chapter']}: ", text)
        at = head and re.compile(rf"(?m)^### {r['chapter']}\.1 ").search(text, head.end())
    if not at:
        raise SystemExit(f"{r['label']}: no place for it in the book")
    return text[:at.start()] + block + text[at.start():]


def part_file(root, chapter):
    head = rf"(?m)^# {chapter}: " if chapter.startswith("Part") else rf"(?m)^## Chapter {chapter}: "
    for p in sorted((root / "book").glob("part*.md")):
        if re.search(head, p.read_text(encoding="utf-8")):
            return p
    raise SystemExit(f"{chapter}: not in the book")


def main(argv=None, root=ROOT):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args(argv)
    reg = root / "figures" / "register.csv"
    raw = reg.read_bytes().decode("utf-8")
    reader = csv.DictReader(io.StringIO(raw, newline=""))
    rows, changed, missing, texts = list(reader), [], [], {}
    for label, name, scene in scenes(root):
        if not all((root / DIR / f).is_file() for f in (f"scenes/{name}.py", f"out/{name}.svg")):
            missing.append(name)
            continue
        new = picture(root, label, name, scene)
        old = next((r for r in rows if r["label"] == new["label"]), None)
        path = part_file(root, label)
        before = texts.get(path) or path.read_bytes().decode("utf-8").replace("\r\n", "\n")
        texts[path] = place(before, new)
        same = old and all(old[k] == new[k] for k in ("title", "claim", "output_sha256", "caption", "alt_text", "credit"))
        if texts[path] != before or not same:
            changed.append(name)
        if same:
            continue
        if old:
            old.update({k: "" for k in ("checked_by", "checked_on", "signed_off_by", "signed_off_on")} | new)
        else:
            at = next((i for i, r in enumerate(rows) if r["chapter"] == label), None)
            if at is None:                      # a part's picture stands before its first chapter
                first = re.search(r"(?m)^## Chapter (\w+): ", texts[path])[1]
                at = next((i for i, r in enumerate(rows) if r["chapter"] == first), len(rows))
            rows.insert(at, {k: new.get(k, "") for k in reader.fieldnames})
    if changed and not a.check:
        for path, text in texts.items():
            crlf = b"\r\n" in path.read_bytes()
            path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
        buf = io.StringIO(newline="")
        w = csv.DictWriter(buf, reader.fieldnames, lineterminator="\r\n" if "\r\n" in raw else "\n")
        w.writeheader()
        w.writerows(rows)
        reg.write_bytes(buf.getvalue().encode("utf-8"))
    print(f"place_openers: {len(changed)} {'to change' if a.check else 'changed'}: {', '.join(changed)}")
    print(f"place_openers: {len(missing)} not drawn yet: {', '.join(missing)}")
    return 1 if a.check and changed or a.all and missing else 0


if __name__ == "__main__":
    sys.exit(main())
