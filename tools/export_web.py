"""Export the book as one Markdown page per chapter for systemsdesignbook.com.

Usage:
    python tools/export_web.py                    # all 90 chapters into web/
    python tools/export_web.py --chapters 1,6,27  # only these chapters
    python tools/export_web.py --out DIR --updated 2026-12-16

Inputs (all in the repository):
    book/part0.md ... book/part9.md        the book's Markdown source
    book/Systems Design by Doing - complete book.pdf
                                           source of the diagram images
    tools/web_manifest.csv                 chapter numbers, slugs and titles
    tools/web_meta.csv                     per chapter: description, diagram file
                                           name and diagram alt text
Output: web/chapters/NN-slug.md, web/images/chNN-name.png, web/manifest.csv,
web/README.md. The output depends only on the inputs: run it twice and the
files are identical. Needs PyMuPDF (pip install pymupdf) for the diagrams.
"""
import argparse
import csv
import io
import pathlib
import re
import subprocess
import sys
import textwrap
import tokenize

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"
PDF = BOOK / "Systems Design by Doing - complete book.pdf"
CODE_WIDTH = 88

# Errors found in the book while exporting. The export keeps the book's text;
# these are listed in web/README.md for the author to fix in the book.
FOUND = []

CHAPTER_RE = re.compile(r"^## Chapter (F\d+|\d+): (.+)$", re.M)
DIAGRAM_RE = re.compile(r"^\*Diagram: (.+?)(?: \((.+)\))?\*$")
CHAPTER_REF_RE = re.compile(
    r"\b(Chapters?) (\d+)((?:(?:, | and | or | to )\d+)*)\b")


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def manifest():
    return {int(r["number"]): r for r in read_csv(ROOT / "tools" / "web_manifest.csv")}


def meta():
    return {int(r["number"]): r for r in read_csv(ROOT / "tools" / "web_meta.csv")}


def part_files():
    """Return [(part number, path)] for every book/partN.md that exists (0 to 9), in order."""
    found = []
    for path in BOOK.glob("part*.md"):
        m = re.fullmatch(r"part(\d)\.md", path.name)
        if m:
            found.append((int(m.group(1)), path))
    return sorted(found)


def book_chapters():
    """Return {number: (part, title, body_lines)} from book/part*.md."""
    out = {}
    for part, path in part_files():
        text = path.read_text(encoding="utf-8")
        starts = list(CHAPTER_RE.finditer(text))
        for i, m in enumerate(starts):
            end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
            chunk = text[m.end():end]
            cut = re.search(r"^#### Part \d+ closer", chunk, re.M)   # a part closer ends the part, not its last chapter
            if cut:
                chunk = chunk[:cut.start()]
            body = chunk.strip("\n").split("\n")
            if m.group(1).isdigit():          # F chapters (Part 0) join the export later
                out[int(m.group(1))] = (part, m.group(2), body)
    return out


def part_intros():
    """Return [(number, title, introduction)] from the top of each part file."""
    out = []
    for part, path in part_files():
        text = path.read_text(encoding="utf-8")
        head = text.split("\n## Chapter", 1)[0]
        title = re.search(r"^# Part \d+: (.+)$", head, re.M).group(1)
        intro = " ".join(head.split("\n", 1)[1].split()).strip()
        out.append((part, title, intro))
    return out


def needs(line):
    """Chapter numbers named in the 'Needs:' part of the needs line."""
    seg = line.split("Needs:", 1)[1].split("Time:", 1)[0]
    found = set()
    for m in CHAPTER_REF_RE.finditer(seg):
        nums = [int(m.group(2))]
        for sep, n in re.findall(r"(, | and | or | to )(\d+)", m.group(3)):
            if sep == " to ":
                nums.extend(range(nums[-1] + 1, int(n) + 1))
            else:
                nums.append(int(n))
        found.update(nums)
    return sorted(found)


def minutes(text):
    """'2 hours', '1.5 hours', '1 to 2 hours', '45 minutes' -> minutes (upper bound)."""
    m = re.search(r"([\d.]+)(?: to ([\d.]+))? (hour|minute)", text)
    value = float(m.group(2) or m.group(1))
    return round(value * 60) if m.group(3) == "hour" else round(value)


def times(line):
    seg = line.split("Time:", 1)[1]
    read, lab = seg.split(" to read", 1)[0], seg.split(",", 1)[1]
    return minutes(read), minutes(lab)


def clean_text(line):
    for ch in ("​", "‌", "‍", "﻿"):
        line = line.replace(ch, "")
    return line.replace(" ", " ").replace("\t", "    ").rstrip()


def split_code_spans(line):
    """Yield (is_code, text) pieces of a line, splitting on `inline code`."""
    pos = 0
    for m in re.finditer(r"(`+)(.+?)\1", line):
        if m.start() > pos:
            yield False, line[pos:m.start()]
        yield True, m.group(0)
        pos = m.end()
    if pos < len(line):
        yield False, line[pos:]


def link_chapters(text, me, linked, total):
    """Link the first mention of each other chapter in this section."""
    def one(n, label):
        if n == me or n in linked or not 1 <= n <= total:
            return label
        linked.add(n)
        return f"[{label}](ch:{n})"

    def sub(m):
        word, first, rest = m.group(1), int(m.group(2)), m.group(3)
        if word == "Chapter" and not rest:
            return one(first, f"Chapter {first}")
        out = f"{word} {one(first, str(first))}"
        for sep, n in re.findall(r"(, | and | or | to )(\d+)", rest):
            out += sep + one(int(n), n)
        return out

    return CHAPTER_REF_RE.sub(sub, text)


def escape_dollars(text):
    """Escape each dollar sign not already escaped."""
    return re.sub(r"(?<!\\)\$", r"\\$", text)


def prose(line, me, linked, total):
    """Escape dollar signs and link chapters outside inline code and links."""
    out = []
    for is_code, piece in split_code_spans(line):
        if is_code:
            out.append(piece)
            continue
        piece = escape_dollars(piece)
        # leave existing Markdown links alone
        parts = re.split(r"(\[[^\]]*\]\([^)]*\))", piece)
        out.append("".join(p if p.startswith("[") and "](" in p
                           else link_chapters(p, me, linked, total) for p in parts))
    return "".join(out)


def comment_start(line):
    try:
        toks = tokenize.generate_tokens(io.StringIO(line + "\n").readline)
        return next((t.start[1] for t in toks if t.type == tokenize.COMMENT), None)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return None


def fit_code(lines):
    """Shorten long Python lines by moving trailing comments only.

    A trailing comment's alignment padding is cut to two spaces; if the line is
    still too long, the comment moves to its own line above, wrapped if needed.
    The code itself is never changed, so tools/check_book.py sees the same code.
    """
    out = []
    for i, line in enumerate(lines):
        cut = comment_start(line) if len(line) > CODE_WIDTH else None
        prev = out[-1] if out else ""
        if cut is None or prev.rstrip().endswith("\\"):
            out.append(line)
            continue
        code, comment = line[:cut].rstrip(), line[cut:].strip()
        if not code:                                   # a comment on its own line
            indent = line[:len(line) - len(line.lstrip())]
            out.extend(wrap_comment(indent, comment))
        elif len(code) + 2 + len(comment) <= CODE_WIDTH:
            out.append(f"{code}  {comment}")
        else:
            indent = code[:len(code) - len(code.lstrip())]
            out.extend(wrap_comment(indent, comment))
            out.append(code)
    return out


def wrap_comment(indent, comment):
    text = comment.lstrip("#").strip()
    width = max(CODE_WIDTH - len(indent) - 2, 30)
    return [f"{indent}# {w}" for w in textwrap.wrap(text, width)] or [f"{indent}#"]


FIGURE_RE = re.compile(r"^!\[([^\]]*)\]\(\.\./figures/(part\w+)/figure_(\d+)_(\d+)\.svg\)\s*$")


def convert(number, row, part, body, info, image, total):
    """Return the chapter page as a string, and the list of missing diagrams."""
    needs_line = body[0]
    assert needs_line.startswith("*Needs:"), f"chapter {number}: no Needs line"
    read_min, lab_min = times(needs_line)
    out, missing, linked = [], [], set()
    fence = None
    diagrams = 0
    has_figures = any(FIGURE_RE.match(l) for l in body)
    for raw in body:
        line = clean_text(raw) if fence != "python" else raw.replace("\t", "    ").rstrip()
        if fence:
            if line.strip() == "```":
                if fence == "latex":
                    out.append("$$")
                else:
                    out.extend(fit_code(code_buf))
                    out.append("```")
                fence = None
            elif fence == "latex":
                out.append(line.strip())
            else:
                code_buf.append(line)
            continue
        m = re.match(r"^(\s*)```(\w*)\s*$", line)
        if m:
            fence = m.group(2) or "text"
            if fence == "latex":
                out.append("$$")
            else:
                out.append(f"```{fence}")
                code_buf = []
            continue
        h = re.match(r"^(#{3,6}) (.*)$", line)
        if h:
            linked = set()
            out.append("#" * (len(h.group(1)) - 1) + " " + h.group(2))
            continue
        fig = FIGURE_RE.match(line)
        if fig:                                       # a built figure: the site keeps a copy in images/
            out.append(f"![{escape_dollars(fig.group(1))}](../images/ch{number:02d}-figure-{fig.group(3)}-{fig.group(4)}.svg)")
            continue
        d = DIAGRAM_RE.match(line)
        if d:
            diagrams += 1
            title, sub = d.group(1), d.group(2)
            caption = f"*Diagram {number}.{diagrams}: {title}" + (f" ({sub})" if sub else "") + ".*"
            if image and diagrams == 1 and not has_figures:
                out.append(f"![{info['diagram_alt']}](../images/{image})")
                out.append("")
            elif not (diagrams == 1 and has_figures):
                missing.append(f"{number}.{diagrams} {title}")
            out.append(caption)
            continue
        out.append(prose(line, number, linked, total))
    assert fence is None, f"chapter {number}: unclosed code fence"
    while out and not out[-1]:
        out.pop()
    front = [
        "---",
        f'title: "{row["title"]}"',
        f'description: "{info["description"]}"',
        f"chapter: {number}",
        f"part: {part}",
        f"needs: [{', '.join(str(n) for n in needs(needs_line))}]",
        f"read_minutes: {read_min}",
        f"lab_minutes: {lab_min}",
        f"updated: {UPDATED}",
        "---",
        "",
    ]
    text = "\n".join(front + out) + "\n"
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text, missing


def diagram_images():
    """Return {chapter: png_bytes} for the diagram drawn in each chapter of the PDF."""
    if not PDF.exists():                                  # legacy PDF retired in K20-01; built figures carry the diagrams
        return {}
    import fitz                                          # PyMuPDF
    doc = fitz.open(PDF)
    chapter, found = 0, {}
    for page in doc:
        items = []
        for block in page.get_text("blocks"):
            m = re.match(r"Chapter (\d+): ", block[4])
            if m:
                items.append((block[1], 0, int(m.group(1))))
        for img in page.get_images(full=True):
            rects = page.get_image_rects(img[0])
            if rects:
                items.append((rects[0].y0, 1, img[0]))
        for _, kind, value in sorted(items):
            if kind == 0:
                chapter = value
            elif chapter:                                 # images before chapter 1 are the cover
                if chapter in found:
                    raise SystemExit(f"chapter {chapter} has more than one image in the PDF")
                found[chapter] = doc.extract_image(value)["image"]
    return found


def book_date():
    r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "book"],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode or not r.stdout.strip():
        raise SystemExit("cannot read the book's date from git; pass --updated YYYY-MM-DD")
    return r.stdout.strip()


README = """# Web export of the book

These files are generated. Do not edit them by hand: change the book, export it
again into `book/part*.md` and the complete PDF, then run one command from the
repository root:

```bash
python tools/export_web.py && python tools/check_web_export.py
```

`tools/export_web.py` writes `chapters/` (one page per chapter, named from
`manifest.csv`) and `images/` (one diagram per chapter, taken from the complete
PDF). `tools/check_web_export.py` checks the result and exits non-zero on any
failure; `pytest` runs both, so the tests fail if this folder drifts from the
book. Descriptions, diagram file names and diagram alt text are not in the book:
they live in `tools/web_meta.csv`.

## Rules the export follows

- Front matter: `title` (as in the manifest), `description` (110 to 155
  characters), `chapter`, `part`, `needs` (from the "Needs:" line), `read_minutes`
  and `lab_minutes` (from the "Time:" line, taking the upper figure of a range),
  `updated` (date of the last commit that changed `book/`).
- No H1. Chapter sections are `##`, numbered as in the book.
- Plain Markdown, UTF-8, LF line endings, no raw HTML, no trailing spaces.
- Dollar signs in prose are escaped (`\\$`) so they are not read as maths.
- Code is fenced with a language. Long Python lines are shortened only by
  moving trailing comments; the code itself is as printed in the book, and
  `tools/check_book.py` still matches it to the repository.
- Display maths is between `$$` lines (KaTeX syntax). The book has no inline maths.
- Links to other chapters are `[Chapter N](ch:N)`, on the first mention in each
  section; for "Chapters 4, 6 and 26" each number is linked.
- Diagrams are PNG, 1344 px wide, as drawn in the book's shared document; no
  SVG source is available in this repository.

## Part introductions

| Part | Title | Introduction |
| --- | --- | --- |
{parts}

## Missing diagrams

{missing}

## Found while exporting

{found}
"""


def main(argv=None):
    global UPDATED
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--chapters", help="comma-separated chapter numbers (default: all)")
    ap.add_argument("--out", default=str(ROOT / "web"))
    ap.add_argument("--updated", help="date for front matter (default: from git)")
    args = ap.parse_args(argv)
    UPDATED = args.updated or book_date()
    out = pathlib.Path(args.out)
    man, info, book = manifest(), meta(), book_chapters()
    wanted = sorted(int(n) for n in args.chapters.split(",")) if args.chapters else sorted(man)
    if sorted(book) != sorted(man):
        raise SystemExit("book chapters and manifest differ")
    lacking = [n for n in wanted if n not in info]
    if lacking:
        raise SystemExit(f"tools/web_meta.csv has no row for chapters {lacking}")
    images = diagram_images()
    (out / "chapters").mkdir(parents=True, exist_ok=True)
    (out / "images").mkdir(parents=True, exist_ok=True)
    missing_all, written_md, written_img = [], set(), set()
    found = list(FOUND)
    for n in wanted:
        part, title, body = book[n]
        if title != man[n]["title"]:
            raise SystemExit(f"chapter {n}: book title {title!r} differs from the manifest")
        image = None
        figs = [FIGURE_RE.match(l) for l in body]
        for m in filter(None, figs):                  # copy each built figure beside the chapter images
            name = f"ch{n:02d}-figure-{m.group(3)}-{m.group(4)}.svg"
            src = ROOT / "figures" / m.group(2) / f"figure_{m.group(3)}_{m.group(4)}.svg"
            (out / "images" / name).write_bytes(src.read_bytes())
            written_img.add(name)
        if n in images and not any(figs):
            image = f"ch{n:02d}-{info[n]['diagram_name']}.png"
            (out / "images" / image).write_bytes(images[n])
            written_img.add(image)
        text, missing = convert(n, man[n], part, body, info[n], image, len(man))
        name = f"{man[n]['slug']}.md"
        (out / "chapters" / name).write_bytes(text.encode("utf-8"))
        written_md.add(name)
        missing_all += missing
        in_code, wide = False, False
        for i, l in enumerate(text.split("\n"), 1):
            if l.startswith("```"):
                in_code = not in_code
            elif in_code and len(l) > 100:
                found.append(f"Chapter {n}: a code line of {len(l)} characters (`{name}` "
                             f"line {i}) cannot be shortened without changing the code; "
                             "wrap it in the book and in the repository.")
            elif not in_code and not wide and l.startswith("|") and l.count("|") - 1 > 5:
                wide = True
                found.append(f"Chapter {n} has a table with more than 5 columns "
                             f"(`{name}` line {i}); the site may need to scroll it.")
    if not args.chapters:                                 # full run: drop stale files
        for p in (out / "chapters").glob("*.md"):
            if p.name not in written_md:
                p.unlink()
        for p in [*(out / "images").glob("ch*.png"), *(out / "images").glob("ch*.svg")]:
            if p.name not in written_img:
                p.unlink()
    with open(ROOT / "tools" / "web_manifest.csv", encoding="utf-8") as f:
        (out / "manifest.csv").write_bytes(f.read().encode("utf-8"))
    parts = "\n".join(f"| {p} | {t} | {i} |" for p, t, i in part_intros())
    readme = README.replace("{parts}", parts)
    readme = readme.replace("{missing}", "\n".join(f"- Diagram {m}" for m in missing_all) or "None.")
    readme = readme.replace("{found}", "\n".join(f"- {f}" for f in found) or "Nothing.")
    (out / "README.md").write_bytes(readme.encode("utf-8"))
    print(f"wrote {len(written_md)} chapters and {len(written_img)} images to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
