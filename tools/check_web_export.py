"""Check web/ against the manifest and the book. Exit status 1 on any failure.

Usage:
    python tools/check_web_export.py                    # the full export (76 chapters)
    python tools/check_web_export.py --chapters 1,6,27  # a partial (pilot) export

Prints one line per failure (file:line: message), then a summary.
"""
import argparse
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check_book import clean                              # noqa: E402
from export_web import book_chapters, CHAPTER_REF_RE      # noqa: E402

WEB = ROOT / "web"
FIELDS = ["title", "description", "chapter", "part", "needs", "read_minutes",
          "lab_minutes", "updated"]
BAD_CHARS = {" ": "non-breaking space", "​": "zero-width space",
             "‌": "zero-width non-joiner", "‍": "zero-width joiner",
             "﻿": "byte-order mark", "\t": "tab"}
LEFTOVERS = re.compile(r"\bTODO\b|\bTBC\b|\[review\]|@[A-Za-z]\w+ ?·|"
                       r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2}, \d{4} ·")

failures = []


def fail(path, line, msg):
    rel = path.relative_to(ROOT) if path.is_absolute() else path
    failures.append(f"{rel.as_posix()}:{line}: {msg}")


def words(text):
    return len(re.findall(r"[A-Za-z0-9]+", text))


def book_words(body):
    text = "\n".join(l for l in body if not l.startswith(("```", "![")))
    return words(text)


def web_words(lines):
    keep = [l for l in lines if not l.startswith(("```", "$$", "!["))]
    text = re.sub(r"\]\(ch:\d+\)", "]", "\n".join(keep))
    text = re.sub(r"^\*Diagram \d+\.\d+:", "*Diagram:", text, flags=re.M)
    return words(text)


def python_blocks(lines):
    blocks, cur = [], None
    for l in lines:
        if cur is None and l.strip() == "```python":
            cur = []
        elif cur is not None and l.strip() == "```":
            blocks.append(clean(cur))
            cur = None
        elif cur is not None:
            cur.append(l)
    return blocks


def front_matter(path, lines, row, man):
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        fail(path, 1, "no front matter")
        return {}, 0
    end = lines.index("---", 1)
    fm = {}
    for i, l in enumerate(lines[1:end], 2):
        m = re.match(r"^(\w+): (.*)$", l)
        if not m:
            fail(path, i, f"front matter line not 'key: value': {l!r}")
            continue
        fm[m.group(1)] = (i, m.group(2))
    if list(fm) != FIELDS:
        fail(path, 2, f"front matter fields {list(fm)} should be {FIELDS}")
    n = int(row["number"])
    get = lambda k: fm.get(k, (1, ""))
    i, v = get("title")
    if v != f'"{row["title"]}"':
        fail(path, i, f"title {v} is not the manifest title \"{row['title']}\"")
    i, v = get("description")
    d = v[1:-1] if v.startswith('"') and v.endswith('"') else None
    if d is None or '"' in d or re.search(r"[*_`\[\]<>#]", d or ""):
        fail(path, i, "description must be one quoted plain sentence, no quotes or Markdown")
    elif not 110 <= len(d) <= 155:
        fail(path, i, f"description is {len(d)} characters, not 110 to 155")
    for key, want in (("chapter", str(n)), ("part", row["part"])):
        i, v = get(key)
        if v != want:
            fail(path, i, f"{key} is {v!r}, should be {want}")
    i, v = get("needs")
    m = re.fullmatch(r"\[((?:\d+(?:, \d+)*)?)\]", v)
    if not m:
        fail(path, i, f"needs {v!r} is not a list of chapter numbers")
    else:
        for x in (int(x) for x in m.group(1).split(", ") if x):
            if x not in man or x >= n:
                fail(path, i, f"needs {x}: not a real, earlier chapter")
    for key in ("read_minutes", "lab_minutes"):
        i, v = get(key)
        if not v.isdigit() or not 0 < int(v) <= 600:
            fail(path, i, f"{key} {v!r} is not a number of minutes")
    i, v = get("updated")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        fail(path, i, f"updated {v!r} is not YYYY-MM-DD")
    return {k: v for k, (_, v) in fm.items()}, end + 1


def check_chapter(path, row, man, book, missing_listed):
    n = int(row["number"])
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail(path, 1, "not UTF-8")
        return None
    if "\r" in text:
        fail(path, 1, "CRLF or CR line endings (must be LF)")
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    fm, start = front_matter(path, lines, row, man)
    body_start = start
    while body_start < len(lines) and not lines[body_start]:
        body_start += 1
    if body_start >= len(lines) or not lines[body_start].startswith("*Needs:"):
        fail(path, body_start + 1, "the body does not start with the *Needs: ... Time: ...* line")
    fence, sections, level, image_count = None, [], 1, 0
    for i, l in enumerate(lines, 1):
        for ch, name in BAD_CHARS.items():
            if ch in l:
                fail(path, i, name)
        if l != l.rstrip():
            fail(path, i, "trailing space")
        if LEFTOVERS.search(l):
            fail(path, i, f"leftover or review note: {LEFTOVERS.search(l).group(0)!r}")
        if i <= start:
            continue
        if fence:
            if l.strip() == "```":
                fence = None
            elif len(l) > 100:
                fail(path, i, f"code line is {len(l)} characters (over 100)")
            continue
        f = re.match(r"^\s*```(.*)$", l)
        if f:
            if not f.group(1).strip():
                fail(path, i, "code fence without a language")
            fence = f.group(1).strip() or "?"
            continue
        if l == "$$":
            continue
        h = re.match(r"^(#+) (.*)$", l)
        if h:
            lv = len(h.group(1))
            if lv == 1:
                fail(path, i, "H1 heading (the site prints the title)")
            elif lv > level + 1:
                fail(path, i, f"heading level skips from {level} to {lv}")
            level = lv
            s = re.match(rf"^{n}\.(\d) ", h.group(2))
            if lv == 2 and s:
                sections.append(int(s.group(1)))
            continue
        prose = re.sub(r"(`+).+?\1", "", l)
        if re.search(r"(?<!\\)<[A-Za-z/!][^>]*>", prose):
            fail(path, i, "raw HTML")
        if re.search(r"(?<![\\$])\$(?!\$)", prose):
            fail(path, i, "unescaped $ in prose (would be read as maths)")
        for target in re.findall(r"\]\(([^)]*)\)", prose):
            if target.startswith("ch:"):
                if not target[3:].isdigit() or int(target[3:]) not in man:
                    fail(path, i, f"link {target} is not a real chapter")
            elif re.search(r"claude\.ai|docs\.google|book/|^\.\.?/(?!images/)|^[A-Za-z]:|^file:", target):
                fail(path, i, f"link to the shared document or a local path: {target}")
            elif "github.com" in target and not target.startswith(
                    "https://github.com/peterbamuhigire/systems-design-book"):
                fail(path, i, f"repository link is not the companion repository: {target}")
            elif not target.startswith(("https://", "../images/")):
                fail(path, i, f"link is not https:// or ch:N: {target}")
        for alt, src in re.findall(r"!\[([^\]]*)\]\(([^)]*)\)", prose):
            image_count += 1
            img = (path.parent / src).resolve()
            if not img.is_file():
                fail(path, i, f"image {src} does not exist")
            elif img.suffix == ".svg" and img.stat().st_size > 60_000:
                fail(path, i, f"image {src} is over 60 KB")
            elif img.suffix == ".png" and img.stat().st_size > 250_000:
                fail(path, i, f"image {src} is over 250 KB")
            if len(alt.split()) < 8:
                fail(path, i, "image alt text is missing or too short to describe the diagram")
    if fence:
        fail(path, len(lines), "unclosed code fence")
    if sections != list(range(1, 10)):
        fail(path, 1, f"sections {n}.1 to {n}.9 not all present in order (found {sections})")
    # against the book
    part, title, body = book[n]
    want = python_blocks(body)
    got = python_blocks(lines[start:])
    if len(want) != len(got):
        fail(path, 1, f"{len(got)} Python blocks, the book has {len(want)}")
    for k, (a, b) in enumerate(zip(want, got), 1):
        if a != b:
            fail(path, 1, f"Python block {k} differs from the book's code")
    book_latex = sum(1 for l in body if l.strip() == "```latex")
    web_latex = sum(1 for l in lines if l == "$$") // 2
    if book_latex != web_latex:
        fail(path, 1, f"{web_latex} display equations, the book has {book_latex}")
    captions = [l for l in body if l.startswith("*Diagram:")]
    shown = [l for l in lines if re.match(rf"^\*Diagram {n}\.\d+: ", l)]
    if len(shown) != len(captions):
        fail(path, 1, f"{len(shown)} diagram captions, the book has {len(captions)}")
    for k in range(1, len(captions) + 1):
        idx = next((j for j, l in enumerate(lines) if l.startswith(f"*Diagram {n}.{k}: ")), None)
        has_image = idx is not None and idx >= 2 and lines[idx - 2].startswith("![")
        if k == 1 and any(re.match(rf"^!\[.*\]\(\.\./images/ch{n:02d}-figure-", l) for l in lines):
            has_image = True      # a built figure stands for the first diagram
        if not has_image and f"{n}.{k}" not in missing_listed:
            fail(path, (idx or 0) + 1, f"diagram {n}.{k} has no image and is not under Missing diagrams")
    bw, ww = book_words(body), web_words(lines[start:])
    if abs(ww - bw) > 0.03 * bw:
        fail(path, 1, f"{ww} words, the book chapter has {bw} (more than 3 percent apart)")
    return fm.get("description"), image_count


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--chapters", help="comma-separated chapters of a partial export")
    args = ap.parse_args(argv)
    with open(WEB / "manifest.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    man = {int(r["number"]): r for r in rows}
    if len(man) < 76:
        fail(WEB / "manifest.csv", 1, f"manifest has {len(man)} chapters, fewer than the 76 of the first draft")
    wanted = sorted(int(x) for x in args.chapters.split(",")) if args.chapters else sorted(man)
    names = {f"{man[n]['slug']}.md": n for n in wanted}
    present = {p.name for p in (WEB / "chapters").glob("*")}
    allowed = {f"{r['slug']}.md" for r in rows}
    for extra in sorted(present - allowed):
        fail(WEB / "chapters" / extra, 1, "not in the manifest")
    if args.chapters:
        for extra in sorted(present & allowed - set(names)):
            fail(WEB / "chapters" / extra, 1, "outside the chapters being checked")
    for name in sorted(set(names) - present):
        fail(WEB / "chapters" / name, 1, "missing")
    readme = (WEB / "README.md").read_text(encoding="utf-8") if (WEB / "README.md").exists() else ""
    section = readme.split("## Missing diagrams", 1)[-1].split("\n## ", 1)[0]
    missing_listed = set(re.findall(r"Diagram (\d+\.\d+)", section))
    book = book_chapters()
    descriptions, images = {}, 0
    for name, n in sorted(names.items(), key=lambda x: x[1]):
        path = WEB / "chapters" / name
        if not path.exists():
            continue
        result = check_chapter(path, man[n], man, book, missing_listed)
        if result:
            d, count = result
            images += count
            if d in descriptions:
                fail(path, 3, f"description is the same as chapter {descriptions[d]}")
            descriptions[d] = n
    on_disk = sorted((WEB / "images").glob("*")) if (WEB / "images").exists() else []
    for p in on_disk:
        if not re.fullmatch(r"ch\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.(svg|png)", p.name):
            fail(p, 1, "image name is not chNN-short-kebab-name.svg or .png")
    for line in failures:
        print(line)
    print(f"files: {len(present & allowed)} chapters checked of {len(names)} expected, "
          f"images: {len(on_disk)} on disk, {images} referenced, failures: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
