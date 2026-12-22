"""typeset: Markdown to Typst to PDF for the book (K03-01, D10).

Usage:
  python -B tools/typeset.py --part N          build one part      -> build/master/pdf/partN.pdf
  python -B tools/typeset.py --chapter ID      build one chapter   -> build/master/pdf/chapter-ID.pdf
  python -B tools/typeset.py --book            build every part    -> build/master/pdf/book.pdf
  python -B tools/typeset.py --all             book, every part and every chapter
Options: --typ-only (write the .typ source, skip Typst), --out DIR (default build/master; build/pdf holds only the finished extracts).

Pages are 6 x 9 in. Fonts come from typeset/fonts only (the build ignores system
fonts), so the output does not depend on the machine. The source is plain
Markdown as in book/partN.md: headings, paragraphs, lists, tables, fenced code,
```latex``` display formulas (a small LaTeX subset is converted to Typst maths)
and figures written as ![alt text](path.svg). Tables and figures are numbered
per chapter ("Table 1.2"). Only the whole-book build (--book, --all) carries the contents, the
lists of figures and tables (generated from the captions, never typed) and, when book/glossary.md
exists, the glossary as Appendix B (D21). Part and chapter builds carry none of these but keep the
same figure and table numbers, because the numbers come from the chapter label.
Needs the `typst` command.
"""
import argparse
import os
import csv
import pathlib
import re
import shutil
import subprocess
import sys
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"
FONTS = ROOT / "typeset" / "fonts"
META = ROOT / "tools" / "pdf_meta.csv"
CHAPTER = re.compile(r"^## Chapter (F\d+|\d+): (.*)$")
FIGURE_RE = re.compile(r"^!\[(.*)\]\(([^)\s]+)\)\s*$")
CAPTION = re.compile(r"^\*\*(Figure|Table) ([\w.]+)\.\*\* (.+)$")
OPENING = re.compile(r"^\*\*Opening picture\.\*\* (.+)$")
CHECKBOX = re.compile(r"^- \[ \] (.*)$")
PART = re.compile(r"^# Part (\d+): (.*)$")
TITLE = "Systems Design by Doing"
AUTHOR = "Peter Bamuhigire"

GREEK = {"alpha", "beta", "gamma", "delta", "epsilon", "theta", "lambda", "mu", "pi", "rho", "sigma",
         "tau", "phi", "omega", "kappa", "Delta", "Sigma", "Omega"}
MATH_WORDS = {"times": "times", "dots": "dots.h", "cdots": "dots.h", "implies": "==>", "approx": "approx",
              "cdot": "dot", "ln": "ln", "log": "log", "max": "max", "min": "min", "le": "<=", "ge": ">=",
              "leq": "<=", "geq": ">=", "ne": "!=", "neq": "!=", "infty": "infinity", "to": "->",
              "sum": "sum", "prod": "product", "qquad": "wide", "quad": "quad", "pm": "plus.minus", "lceil": "ceil.l",
              "rceil": "ceil.r", "lfloor": "floor.l", "rfloor": "floor.r"}


# ---------------------------------------------------------------- maths
def _group(s, i):
    """Return (content, index after the closing brace) for s[i] == '{'."""
    depth, j = 0, i
    while j < len(s):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        j += 1
        if depth == 0:
            return s[i + 1:j - 1], j
    raise ValueError("unbalanced braces in formula: " + s)


def latex_to_typst(s):
    """Convert the small LaTeX subset used in the book's formulas to Typst maths."""
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:])
            name = m.group(1)
            i += len(m.group(0))
            if name == "frac" or name == "sqrt" or name == "text":
                while i < len(s) and s[i] == " ":
                    i += 1
                a, i = _group(s, i)
                if name == "text":
                    out.append('"' + a.replace("\\", "\\\\").replace('"', '\\"') + '"')
                elif name == "sqrt":
                    out.append(f"sqrt({latex_to_typst(a)})")
                else:
                    b, i = _group(s, i)
                    out.append(f"frac({latex_to_typst(a)}, {latex_to_typst(b)})")
            elif name == "bar":
                while i < len(s) and s[i] == " ":
                    i += 1
                a, i = _group(s, i)
                out.append(f"overline({latex_to_typst(a)})")
            elif name in GREEK:
                out.append(name)
            elif name in MATH_WORDS:
                out.append(MATH_WORDS[name])
            elif name in ("left", "right", "!", ";", ":"):
                pass
            elif name == ",":
                out.append("thin")
            elif name in "{}%&#_":
                out.append(name)
            else:
                raise ValueError(f"unsupported LaTeX command \\{name} in formula: {s}")
        elif c == "{":
            a, i = _group(s, i)
            out.append("(" + latex_to_typst(a) + ")")
        elif c in "_^":
            out.append(c)
            i += 1
        elif c.isspace():
            i += 1
        elif c.isalpha():
            out.append(c)
            i += 1
        else:
            out.append(c)
            i += 1
    text = " ".join(out)
    return re.sub(r"\s*([_^])\s*", r"\1", text)


# ---------------------------------------------------------------- inline text
SPECIAL = re.compile(r"([\\#$@<>\[\]~*_`;])")  # a bare ";" after #raw(...) or #strong[...] would vanish
INLINE = re.compile(r"`([^`]+)`|\*\*(.+?)\*\*|\*((?:\\.|[^*\s\\])(?:\\.|[^*\\])*)\*|\[([^\]]+)\]\(([^)\s]+)\)|\\(.)")


def esc(text):
    return SPECIAL.sub(r"\\\1", text)


def typ_string(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def plain(text):
    """Text outside code: escaped, with C_s as a subscript and 2^10 as a power."""
    text = re.sub(r"(?:(?<=\w)|^)'(?=[a-z])", "\u2019", text)  # Typst would print the one in T1's as a prime
    text = esc(text)
    text = re.sub(r"(?<![\w\\])([A-Z])\\_([a-z])(?![A-Za-z0-9_])", r"\1#sub[\2]", text)  # C_s prints as a subscript
    text = re.sub(r"(?<=[\w)])\^(?:\(([^()]*)\)|(\w+))", lambda m: f"#super[{m.group(1) or m.group(2)}]", text)  # 2^10
    return text


def inline(text):
    """Convert Markdown inline syntax to Typst markup."""
    out, pos = [], 0
    for m in INLINE.finditer(text):
        out.append(plain(text[pos:m.start()]))
        code, bold, ital, ltxt, lurl, lit = m.groups()
        if code is not None:
            out.append(f"#raw({typ_string(code)})")
        elif bold is not None:
            out.append(f"#strong[{inline(bold)}]")
        elif ital is not None:
            out.append(f"#emph[{inline(ital)}]")
        elif ltxt is not None:
            out.append(f"#link({typ_string(lurl)})[{inline(ltxt)}]")
        else:
            out.append(esc(lit))
        pos = m.end()
    out.append(plain(text[pos:]))
    s = "".join(out)
    return re.sub(r"^(\s*)([-+/=]|\d+\.)(?=\s)", lambda m: m.group(1) + "\\" + m.group(2), s)


TABLE_WIDTH = 316.8  # points: the 4.4 in text block
TABLE_CHAR = 4.4     # points: an average character of 8 pt Public Sans, with a little to spare


def column_widths(head, body):
    """Typst widths for a table: natural when it fits, otherwise shared by the amount of text in each column.

    No column gets less than its longest word or more than its longest cell.
    """
    def points(word):
        """Width of a word: capitals and code are wider."""
        code = 1.15 if "`" in word else 1
        return sum(1.3 if c.isupper() or c in "mw%" else 1 for c in word.strip("`")) * code * TABLE_CHAR

    def size(cell):
        words = [points(w) for w in re.split(r"(?<=[-/])|\s+", cell.replace("**", "")) if w]
        return sum(words) + max(len(words) - 1, 0) * TABLE_CHAR / 2 + 10, max(words, default=0) + 10

    cols = [[size(r[i]) for r in [head] + body] for i in range(len(head))]
    whole = [max(c[0] for c in col) for col in cols]
    least = [max(c[1] for c in col) for col in cols]
    if sum(whole) <= TABLE_WIDTH:
        return ["auto"] * len(head)
    weight = [sum(c[0] for c in col) ** 0.5 for col in cols]

    def share(k):
        return [min(max(k * w, lo), hi) for w, lo, hi in zip(weight, least, whole)]
    low, high = 0, TABLE_WIDTH
    for _ in range(40):
        k = (low + high) / 2
        low, high = (k, high) if sum(share(k)) < TABLE_WIDTH else (low, k)
    return [f"{w:.0f}fr" for w in share(low)]


def caption(text):
    """Typst caption: the first sentence alone in the front lists, the whole caption on the page."""
    m = re.match(r"^(.+?[^.])[.](?=\s+[A-Z0-9`\"\u201c])", text)
    short = m.group(1) if m and m.group(1).count("`") % 2 == 0 else text.rstrip(".")
    return f"[#flex-caption([{inline(short)}], [{inline(text)}])]"


# ---------------------------------------------------------------- blocks
CODE_WIDTH = 69  # characters of 7.5 pt JetBrains Mono that fit across the page


def fit_code(lines, lang):
    """Printed form of code: a trailing comment that runs past the page is closed up or moved above its line."""
    if lang != "python":
        return lines
    out = []
    for line in textwrap.dedent("\n".join(lines)).split("\n"):
        m = re.match(r"^(\s*)([^#]*?\S)\s{2,}(# .*)$", line) if len(line) > CODE_WIDTH else None
        if not m or m.group(2).count('"') % 2 or m.group(2).count("'") % 2:
            out.append(line)
        elif len(m.group(1) + m.group(2) + m.group(3)) + 2 <= CODE_WIDTH:
            out.append(f"{m.group(1)}{m.group(2)}  {m.group(3)}")
        else:
            out += [m.group(1) + m.group(3), m.group(1) + m.group(2)]
    return out


def next_text(lines, i):
    """Index of the next line that is not blank."""
    while i < len(lines) and not lines[i].strip():
        i += 1
    return i


class Converter:
    def __init__(self, root=ROOT):
        self.root = root
        self.chapter = ""
        self.figures = 0
        self.opening_width = "100%"

    def reset_chapter(self, label):
        self.chapter, self.figures = label, 0

    def table(self, rows, cap=None):
        """cap is (number, text) from the book's caption line; a table without one carries no number."""
        cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
        head, body = cells[0], [r for r in cells[2:]]
        n = len(head)
        body = [(r + [""] * n)[:n] for r in body]
        columns = "(" + ", ".join(column_widths(head, body)) + ",)"
        if cap is None:
            lines = [f"#block(breakable: true, table(columns: {columns}, align: left, stroke: (x, y) => if y == 0 {{ (bottom: 0.7pt) }} else {{ (bottom: 0.25pt + luma(200)) }},",
                     "  table.header(" + ", ".join(f"[*{inline(c)}*]" for c in head) + "),"]
            for r in body:
                lines.append("  " + ", ".join(f"[{inline(c)}]" for c in r) + ",")
            lines.append("))")
            return "\n".join(lines)
        align = "left"
        num = cap[0]
        lines = [f"#figure(kind: table, supplement: [Table], numbering: _ => {typ_string(num)},",
                 f"  caption: {caption(cap[1])},",
                 "  table(", f"    columns: {columns}, align: {align}, stroke: (x, y) => if y == 0 {{ (bottom: 0.7pt) }} else {{ (bottom: 0.25pt + luma(200)) }},",
                 "    table.header(" + ", ".join(f"[*{inline(c)}*]" for c in head) + "),"]
        for r in body:
            lines.append("    " + ", ".join(f"[{inline(c)}]" for c in r) + ",")
        lines.append("  ))")
        return "\n".join(lines)

    def image(self, alt, path, width="100%"):
        src = (BOOK / path).resolve() if not pathlib.Path(path).is_absolute() else pathlib.Path(path)
        rel = "@@ROOT@@/" + src.relative_to(self.root).as_posix() if src.is_relative_to(self.root) else src.as_posix()
        return f"image({typ_string(rel)}, width: {width}, alt: {typ_string(alt)})"

    def figure(self, alt, path, cap=None):
        self.figures += 1
        num, text = cap or (f"{self.chapter}.{self.figures}", alt)
        return f"#figure(numbering: _ => {typ_string(num)}, caption: {caption(text)},\n  {self.image(alt, path)})"

    def opening(self, alt, path, text):
        """The picture that opens a chapter or part: a caption, no number, not in the list of figures."""
        return (f'#figure(kind: "opening", supplement: none, numbering: none, outlined: false, caption: [{inline(text)}],\n'
                f"  {self.image(alt, path, self.opening_width)})")

    def convert(self, md):
        """Markdown text to Typst body markup."""
        lines = md.splitlines()
        out, i, para, held, short = [], 0, [], None, set()

        def flush():
            if para:
                said = " ".join(s.strip() for s in para)
                if re.match(r"^\*[^*]+\*$", said) or said.endswith(":"):
                    out.append(f"#lead[{inline(said)}]")
                else:
                    if len(said) < 90:
                        short.add(len(out))
                    out.append(inline(said))
                para.clear()
            return None

        while i < len(lines):
            line = lines[i]
            if line.startswith("```"):
                flush()
                lang = line[3:].strip()
                j = i + 1
                while j < len(lines) and not lines[j].startswith("```"):
                    j += 1
                body = lines[i + 1:j]
                if lang == "latex":
                    out.append("$ " + latex_to_typst(" ".join(body)) + " $")
                else:
                    fence = "`" * max(3, 1 + max((len(m) for b in body for m in re.findall(r"`+", b)), default=0))
                    out.append(f"{fence}{lang}\n" + "\n".join(fit_code(body, lang)) + f"\n{fence}")
                i = j + 1
                continue
            m = PART.match(line)
            if m:
                flush()
                i += 1
                continue
            m = CHAPTER.match(line)
            if m:
                flush()
                self.reset_chapter(m.group(1))
                out.append(f"#pagebreak(weak: true)\n= Chapter {m.group(1)}: {inline(m.group(2))}")
                i += 1
                continue
            m = re.match(r"^(#{3,5}) (.*)$", line)
            if m:
                flush()
                out.append("=" * (len(m.group(1)) - 1) + " " + inline(m.group(2)))
                i += 1
                continue
            m = CAPTION.match(line)
            if m and m.group(1) == "Table":
                k = next_text(lines, i + 1)
                if k < len(lines) and lines[k].startswith("|"):
                    flush()
                    held = (m.group(2), m.group(3))
                    i = k
                    line = lines[i]
            if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
                flush()
                j = i
                while j < len(lines) and lines[j].startswith("|"):
                    j += 1
                out.append(self.table(lines[i:j], held))
                held = None
                i = j
                continue
            m = FIGURE_RE.match(line)
            if m:
                flush()
                k = next_text(lines, i + 1)
                o = OPENING.match(lines[k]) if k < len(lines) else None
                if o:
                    out.append(self.opening(m.group(1), m.group(2), o.group(1)))
                    i = k + 1
                    continue
                c = CAPTION.match(lines[k]) if k < len(lines) else None
                c = c if c and c.group(1) == "Figure" else None
                out.append(self.figure(m.group(1), m.group(2), (c.group(2), c.group(3)) if c else None))
                i = k + 1 if c else i + 1
                continue
            if CHECKBOX.match(line):
                flush()
                items = []
                while i < len(lines) and (CHECKBOX.match(lines[i]) or (items and re.match(r"^\s+\S", lines[i]))):
                    m = CHECKBOX.match(lines[i])
                    if m:
                        items.append(m.group(1))
                    else:
                        items[-1] += " " + lines[i].strip()
                    i += 1
                out.append("#list(marker: checkbox, " + ", ".join(f"[{inline(t)}]" for t in items) + ")")
                continue
            m = re.match(r"^(\s*)([-*]|\d+\.) (.*)$", line)
            if m:
                flush()
                marker = "-" if m.group(2) in "-*" else m.group(2)
                indent = " " * (len(m.group(1)) // 2 * 2)
                body = [m.group(3)]
                j = i + 1
                while j < len(lines) and lines[j].strip() and re.match(r"^\s+\S", lines[j]) and not re.match(r"^\s*([-*]|\d+\.) ", lines[j]):
                    body.append(lines[j].strip())
                    j += 1
                text = inline(" ".join(body))
                out.append(f"{indent}{marker} {text}")
                i = j
                continue
            if line.startswith(">"):
                flush()
                j = i
                quote = []
                while j < len(lines) and lines[j].startswith(">"):
                    quote.append(lines[j][1:].strip())
                    j += 1
                out.append("#quote(block: true)[" + inline(" ".join(quote)) + "]")
                i = j
                continue
            if not line.strip():
                flush()
                i += 1
                continue
            para.append(line)
            i += 1
        flush()
        # list items must stay on consecutive lines; everything else is a block
        text, prev_list = [], False
        for n, blk in enumerate(out):
            if n in short and n + 1 < len(out) and out[n + 1].startswith(("#figure(", "#block(", "```")):
                blk = f"#lead[{blk}]"                      # one line that introduces a table, figure or listing
            is_list = bool(re.match(r"^\s*([-+]|\d+\.) ", blk)) and "\n" not in blk
            text.append(blk if (is_list and prev_list) else ("\n" + blk if text else blk))
            prev_list = is_list
        return "\n".join(text)


LEADING, SINK = 0.62, 1.2     # the standard line spacing (em) and the space above a chapter title (inches)
# Copyfitting: chapters whose last page would carry only a line or two, or whose opening would not
# fit its page. {chapter or appendix label: (line spacing, space above the title)}
COPYFIT = {
    "F": (0.61, 1.2), "G": (0.62, 0.7), "F5": (0.59, 1.2), "Lists": (0.60, 1.2),
    "6": (0.60, 1.2), "21": (0.60, 1.2), "4": (0.60, 1.2), "29": (0.64, 1.2), "36": (0.60, 1.2),
    "51": (0.64, 1.2), "61": (0.63, 1.2),
    "74": (0.59, 1.2), "79": (0.63, 1.2), "87": (0.62, 0.9),
    "What this book covers and leaves out": (0.64, 1.2),
    "2": (0.67, 1.2), "9": (0.60, 1.2), "11": (0.64, 1.2), "16": (0.63, 1.2), "28": (0.63, 1.2),
    "38": (0.61, 1.2), "41": (0.63, 1.2), "50": (0.61, 1.2), "65": (0.65, 1.2),
}


def fit(label, body):
    """Set one chapter with its copyfit values and then go back to the standard ones."""
    if label not in COPYFIT:
        return body
    leading, sink = COPYFIT[label]
    return (f"#set par(leading: {leading}em)\n#sink.update({sink}in)\n\n{body}\n\n"
            f"#set par(leading: {LEADING}em)\n#sink.update({SINK}in)\n")


# A Part's overview is one page (D11): less space above the title, tighter lines and a smaller picture.
OVERVIEW_LEADING, OVERVIEW_SINK, OVERVIEW_PICTURE = 0.58, 0.1, 62
OVERVIEW_PICTURES = {5: 56, 7: 38, 8: 60, 9: 52}     # per cent of the width, where the words need more room


def overview(conv, n, part):
    """A Part's title and its one-page overview, set to fit; the standard values come back after it."""
    title, intro, _ = part
    conv.opening_width = f"{OVERVIEW_PICTURES.get(n, OVERVIEW_PICTURE)}%"
    text = conv.convert("\n".join(intro.splitlines()[1:]))
    conv.opening_width = "100%"
    return (f"#set par(leading: {OVERVIEW_LEADING}em)\n#sink.update({OVERVIEW_SINK}in)\n\n"
            f"= Part {n}: {inline(title)}\n\n#v(-0.2in)\n{text}\n\n"
            f"#set par(leading: {LEADING}em)\n#sink.update({SINK}in)\n")


def header(short):
    """The running head: the book on even pages, the chapter on odd ones."""
    return f'''context {{
    let page-no = counter(page).get().first()
    if page-no > 1 {{
      let heads = query(selector(heading.where(level: 1)).before(here()))
      let next = query(selector(heading.where(level: 1)).after(here()))
      let opener = next.len() > 0 and next.first().location().page() == here().page()
      let name = if heads.len() > 0 {{ heads.last().body }} else {{ [{inline(short)}] }}
      set text(font: "Public Sans", size: 7.5pt, fill: luma(90))
      if opener {{ align(if calc.even(page-no) {{ left }} else {{ right }})[#page-no] }} else if calc.even(page-no) {{ [#page-no #h(1fr) {inline(short)} ] }} else {{ [#name #h(1fr) #page-no] }}
    }}
  }}'''


def preamble(title, short, head=None):
    return f'''#set document(title: {typ_string(title)}, author: {typ_string(AUTHOR)},
  keywords: ("systems design", "software architecture", "distributed systems"))
#set page(width: 6in, height: 9in, margin: (inside: 0.9in, outside: 0.7in, top: 0.9in, bottom: 0.9in),
  header: {head or header(short)})
#set text(font: ("Spectral", "Libertinus Serif"), size: 10pt, lang: "en", region: "gb")
#set par(justify: true, leading: {LEADING}em, spacing: 0.9em)
#let sink = state("sink", {SINK}in)   // space above a chapter or Part title
#let lead(body) = block(sticky: true, above: 0.9em, below: 0.9em, body)   // stays on the page of what follows
#show raw: set text(font: "JetBrains Mono", size: 7.5pt, ligatures: false, features: (calt: 0))
#show raw.where(block: true): it => {{
  show raw.line: it => {{
    let lead = it.text.len() - it.text.trim(at: start).len()
    box(width: 100%, par(justify: false, hanging-indent: (lead + 4) * 4.5pt, it.body))
  }}
  block(width: 100%, fill: luma(245), inset: 6pt, radius: 2pt, it)
}}
#show heading: set text(font: "Spectral", weight: "bold", hyphenate: false)
#show heading: set par(justify: false)
#show heading.where(level: 1): it => {{ pagebreak(weak: true); context v(sink.get()); set text(size: 22pt); it; v(0.4in) }}
#show heading.where(level: 2): it => {{ set text(size: 13pt); v(0.15in); it; v(0.08in) }}
#show heading.where(level: 3): set text(size: 11pt)
#show figure.caption: set text(font: "Public Sans", size: 8pt)
#show figure.caption: it => align(left, block(width: 100%, sticky: it.position == top)[#set par(justify: false)
  #if it.numbering != none [#strong[#it.supplement #context it.counter.display(it.numbering).] ]#it.body])
#show figure.where(kind: "opening"): set block(above: 1.6em, below: 1.4em)
#show figure.where(kind: table): set figure.caption(position: top)
#let in-outline = state("in-outline", false)
#let flex-caption(short, long) = context if in-outline.get() {{ short }} else {{ long }}
#show outline: it => {{ in-outline.update(true); it; in-outline.update(false) }}
#let checkbox = box(width: 0.62em, height: 0.62em, stroke: 0.6pt, baseline: -0.04em)
#show figure.where(kind: table): set block(breakable: true)
#show figure.where(kind: table): set align(left)
#show table: set text(font: ("Public Sans", "Libertinus Serif"), size: 8pt, hyphenate: false, number-type: "lining", number-width: "tabular")
#show table: set par(justify: false)
#set table.cell(breakable: false)
#show link: set text(fill: rgb("#1A1A1A"))
'''


def split_parts():
    """Return {part number: (title, intro Markdown, [(label, chapter Markdown)])}."""
    parts = {}
    for f in sorted(BOOK.glob("part[0-9]*.md")):
        text = f.read_text(encoding="utf-8")
        m = PART.match(text.splitlines()[0])
        if not m:
            continue
        n = int(m.group(1))
        chunks = re.split(r"(?m)^(?=## Chapter )", text)
        intro, chs = chunks[0], []
        for ch in chunks[1:]:
            cm = CHAPTER.match(ch.splitlines()[0])
            if cm:
                chs.append((cm.group(1), ch))
        parts[n] = (m.group(2), intro, chs)
    return parts


def part_source(n, parts):
    title, intro, chs = parts[n]
    conv = Converter()
    body = [preamble(f"{TITLE}: Part {n}, {title}", f"Part {n}")]
    body.append(overview(conv, n, parts[n]))
    for lab, ch in chs:
        body.append(fit(lab, conv.convert(ch)))
    return "\n\n".join(body) + "\n"


def chapter_source(label, parts):
    for n, (title, intro, chs) in parts.items():
        for lab, ch in chs:
            if lab == label:
                conv = Converter()
                return preamble(f"{TITLE}: Chapter {label}", f"Chapter {label}") + fit(label, conv.convert(ch)) + "\n"
    raise SystemExit(f"typeset: chapter {label} not found")


BACK_LISTS = """#pagebreak(weak: true)
= List of figures

#outline(title: none, target: figure.where(kind: image))
#v(1em)
*Picture credits.* The picture that opens each chapter and each part has no number, so it is not in this list. These 110 pictures were drawn as code with Claude Opus 5.6, directed by Peter Bamuhigire. AI tools also helped to draw the diagrams and charts, under his direction. All are under CC BY 4.0.

#pagebreak(weak: true)
= List of tables

#outline(title: none, target: figure.where(kind: table))
"""
CONTENTS = "@@CONTENTS@@"          # where the contents go; with_contents() fills it in
FENCED = re.compile(r"(?ms)^(`{3,}).*?^\1[ \t]*$")


def heading_lines(source, depth):
    """The headings down to a level, without the lines inside listings that only look like headings."""
    fences = [m.span() for m in FENCED.finditer(source)]
    at = 0
    for m in re.finditer(r"(?m)^={1,%d} (.+)$" % depth, source):
        while at < len(fences) and fences[at][1] <= m.start():
            at += 1
        if at == len(fences) or m.start() < fences[at][0]:
            yield m


# The contents: a Part is large and bold under a small line that says which chapters it holds; its
# chapters are smaller and indented, with their numbers in a column of their own.
CONTENTS_STYLE = """#let toc-over(body) = text(font: "Public Sans", size: 7.5pt, weight: "semibold", fill: luma(90), body)
#let toc-line(title, page) = grid(columns: (1fr, auto), column-gutter: 0.04in, align: (left, right + bottom), par(justify: false)[#title #box(width: 1fr, text(size: 8pt, fill: luma(130), repeat(gap: 0.25em)[.]))], [#page])
#show outline.entry: it => {
  let r = toc-rows.at(str(it.element.at("label", default: "")), default: none)
  if r == none { it } else {
    let where = it.element.location()
    let page = counter(std.page).at(where).first()
    if r.group != "" {
      block(above: 2em, below: 0.9em, sticky: true, width: 100%)[#line(length: 100%, stroke: 0.6pt) #v(-0.3em) #text(size: 13pt, weight: "bold", r.group)]
    }
    if r.kind == "part" {
      block(above: 2em, below: 0.9em, sticky: true, width: 100%, breakable: false)[#line(length: 100%, stroke: 0.6pt) #v(-0.3em) #toc-over(r.over) #v(0.1em)
        #link(where, grid(columns: (1fr, auto), column-gutter: 1em, align: (left, right + bottom), par(justify: false, text(size: 14pt, weight: "bold", r.title)), text(size: 11pt, weight: "bold")[#page]))]
    } else if r.kind == "chapter" {
      block(above: 0.62em, below: 0.62em, breakable: false, pad(left: 0.3in, link(where, grid(columns: (0.3in, 1fr), text(weight: "bold", number-type: "lining", r.num), toc-line(r.title, page)))))
    } else {
      block(above: 0.62em, below: 0.62em, breakable: false, pad(left: 0.3in, link(where, text(size: 9pt, toc-line(r.title, page)))))
    }
  }
}
"""


def contents_rows(source, depth=1):
    """One row for each heading that the contents list: its kind, number, title and, before it, a group name."""
    rows, last = [], ""
    for found in heading_lines(source, depth):
        head = re.sub(r" <toc-\d+>$", "", found.group(1))
        m = re.match(r"(Part|Chapter|Appendix) (\w+): (.+)$", head)
        kind = m.group(1).lower() if m else "other"
        row = {"kind": kind, "num": m.group(2) if m else "", "title": m.group(3) if m else head, "over": "", "group": ""}
        if kind == "appendix":
            row["title"] = f"{row['num']}  {row['title']}"
        if kind == "other" and last == "":
            row["group"] = "Before you begin"
        elif kind == "appendix" and last != "appendix":
            row["group"] = "Appendices"
        elif kind == "other" and last not in ("", "other"):
            row["group"] = "Lists and author"
        rows.append(row)
        last = kind
    for i, row in enumerate(rows):
        if row["kind"] == "part":
            held = []
            for r in rows[i + 1:]:
                if r["kind"] != "chapter":
                    break
                held.append(r["num"])
            row["over"] = f"Part {row['num']}" + (f" · Chapters {held[0]} to {held[-1]}" if held else "")
    return rows


def with_contents(source, target="heading.where(level: 1)", depth=1):
    """Give each listed heading a label, and put the contents, built from those headings, at the marker."""
    rows, out, end = contents_rows(source, depth), [], 0
    for i, m in enumerate(heading_lines(source, depth)):
        out += [source[end:m.end()], f" <toc-{i}>"]
        end = m.end()
    source = "".join(out) + source[end:]
    items = [f'  "toc-{i}": (kind: "{r["kind"]}", num: "{r["num"]}", over: "{r["over"]}", group: "{r["group"]}", title: [{r["title"]}]),'
             for i, r in enumerate(rows)]
    table = "#let toc-rows = (\n" + "\n".join(items) + "\n)\n"
    return source.replace(CONTENTS, f"#[\n{table}{CONTENTS_STYLE}#outline(title: [Contents], target: {target}, depth: {depth})\n]")


GLOSSARY = BOOK / "glossary.md"


def glossary_source(conv):
    """Appendix B from book/glossary.md, or an empty string while that file does not exist."""
    if not GLOSSARY.exists():
        return ""
    lines = GLOSSARY.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    conv.reset_chapter("B")
    return "= Appendix B: Glossary\n\n" + conv.convert("\n".join(lines))


FRONT = BOOK / "front.md"
BACK = BOOK / "back.md"
APPENDICES = BOOK / "appendices.md"
SKIP_FRONT = {"Table of contents"}  # the build generates the contents and the lists (D21)


def split_sections(path, marker):
    """[(heading, body)] for each heading that starts with marker; text before the first heading is dropped."""
    if not path.exists():
        return []
    chunks = re.split(r"(?m)^(?=" + marker + r" )", path.read_text(encoding="utf-8"))
    out = []
    for c in chunks:
        if c.startswith(marker + " "):
            head, _, rest = c.partition("\n")
            out.append((head[len(marker) + 1:].strip(), rest))
    return out


def title_page(path=FRONT):
    """Title page from the first lines of front.md: title, subtitle, author."""
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()[:8] if l.strip()]
    lines = [re.sub(r"^#\s+|^\*\*|\*\*$", "", l) for l in lines]
    title, sub, author = (lines + ["", "", ""])[:3]
    return (f"#align(center + horizon)[#text(size: 26pt, weight: \"bold\")[{inline(title)}]\n"
            f"#v(0.3in)\n#text(size: 12pt, style: \"italic\")[{inline(sub)}]\n"
            f"#v(0.6in)\n#text(size: 14pt)[{inline(author)}]]\n#pagebreak()")


def matter_source(conv, path, marker, skip=()):
    """Front or back matter: each section becomes a level-1 heading with unnumbered tables."""
    out = []
    for head, rest in split_sections(path, marker):
        if head in skip:
            continue
        out.append(fit(head, f"#pagebreak(weak: true)\n= {inline(head)}\n\n" + conv.convert(rest)))
    return out


def appendix_sources(conv):
    """Appendices A and C to G from book/appendices.md with the glossary (B) in its place."""
    secs = {}
    for head, rest in split_sections(APPENDICES, "##"):
        m = re.match(r"Appendix ([A-G]): (.*)", head)
        if m:
            secs[m.group(1)] = (head, m.group(1), rest)
    out = []
    for letter in "ABCDEFG":
        if letter == "B":
            out.append(glossary_source(conv))
        elif letter in secs:
            head, lab, rest = secs[letter]
            conv.reset_chapter(lab)
            out.append(fit(lab, f"#pagebreak(weak: true)\n= {inline(head)}\n\n" + conv.convert(rest)))
    return out


def book_source(parts):
    conv = Converter()
    body = [preamble(TITLE, TITLE)]
    if FRONT.exists():
        body.append(title_page())
        front = matter_source(conv, FRONT, "##", SKIP_FRONT)
        body.extend(front[:1])  # copyright page first, then the contents, then the preface onwards
        body.append(CONTENTS)
        body.extend(front[1:])
    else:
        body.append(CONTENTS)
    for n in sorted(parts):
        body.append(overview(conv, n, parts[n]))
        for lab, ch in parts[n][2]:
            body.append(fit(lab, conv.convert(ch)))
    body.extend(appendix_sources(conv))
    body.append(fit("Lists", BACK_LISTS))
    body.extend(matter_source(conv, BACK, "#"))
    return with_contents("\n\n".join(body) + "\n")


def compile_typst(typ, pdf):
    root = pathlib.Path(os.path.commonpath([ROOT, typ.resolve()]))
    cmd = ["typst", "compile", "--root", str(root), "--font-path", str(FONTS), "--ignore-system-fonts",
           str(typ), str(pdf)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.stderr.write(r.stderr.replace(str(ROOT), "."))
        raise SystemExit(f"typeset: typst failed for {typ.name}")


def build(name, source, out, typ_only):
    typ = out / "typ" / f"{name}.typ"
    typ.parent.mkdir(parents=True, exist_ok=True)
    back = pathlib.PurePosixPath(os.path.relpath(ROOT, typ.parent).replace("\\", "/"))
    source = source.replace("@@ROOT@@", str(back))
    typ.write_text(source, encoding="utf-8", newline="\n")
    if typ_only:
        print(f"typeset: wrote {typ.relative_to(out.parent) if typ.is_relative_to(out.parent) else typ.name}")
        return typ
    if not shutil.which("typst"):
        raise SystemExit("typeset: the typst command is not installed")
    pdf = out / "pdf" / f"{name}.pdf"
    pdf.parent.mkdir(parents=True, exist_ok=True)
    compile_typst(typ, pdf)
    print(f"typeset: built {pdf.name}")
    return pdf


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--part", type=int, help="part number")
    g.add_argument("--chapter", help="chapter label, for example 1 or F2")
    g.add_argument("--book", action="store_true", help="every part in one PDF")
    g.add_argument("--all", action="store_true", help="book, every part and every chapter")
    ap.add_argument("--typ-only", action="store_true", help="write the Typst source and stop")
    ap.add_argument("--out", default=str(ROOT / "build" / "master"), help="output folder (default build/master)")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out)
    parts = split_parts()
    if a.part is not None:
        if a.part not in parts:
            raise SystemExit(f"typeset: part {a.part} not found")
        build(f"part{a.part}", part_source(a.part, parts), out, a.typ_only)
    elif a.chapter:
        build(f"chapter-{a.chapter}", chapter_source(a.chapter, parts), out, a.typ_only)
    elif a.book:
        build("book", book_source(parts), out, a.typ_only)
    else:
        build("book", book_source(parts), out, a.typ_only)
        for n in sorted(parts):
            build(f"part{n}", part_source(n, parts), out, a.typ_only)
            for lab, _ in parts[n][2]:
                build(f"chapter-{lab}", chapter_source(lab, parts), out, a.typ_only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
