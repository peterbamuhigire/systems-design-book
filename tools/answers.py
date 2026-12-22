"""answers: set the answers to every chapter's questions as one book (Typst, then PDF).

Usage: python -B tools/answers.py [--typ-only] [--out DIR]     -> build/master/pdf/answers.pdf

The text comes from the ANSWERS.md file beside each chapter's code (solutions/chNN_*, labs/fNN_*,
labs/chNN_*), which the tests also read. Chapter titles and order come from the book. The page
design is the book's own (tools/typeset.py), except that chapters run on instead of each starting a
page, and the running head names the last chapter that starts on or before the page.
tools/extract.py --answers adds the marked cover and the metadata. Needs the `typst` command.
"""
import argparse
import pathlib
import re
import sys
import textwrap

import typeset as T

ROOT = T.ROOT
FRONT = T.BOOK / "answers-front.md"
NAME = "Answers to the Questions"
ITEM = re.compile(r"^([-*]|\d+\.) (.*)$")
EXERCISE = re.compile(r"(?m)^(Exercise \d+:) ")
HEADER = '''context {
    let page-no = counter(page).get().first()
    if page-no > 1 {
      let here-page = here().page()
      let opener = query(heading.where(level: 1)).any(h => h.location().page() == here-page)
      let heads = query(heading.where(level: 2)).filter(h => h.location().page() <= here-page)
      set text(font: "Public Sans", size: 7.5pt, fill: luma(90))
      if opener { align(if calc.even(page-no) { left } else { right })[#page-no] }
      else if calc.even(page-no) { [#page-no #h(1fr) Answers to the Questions] }
      else { [#if heads.len() > 0 { heads.last().body } #h(1fr) #page-no] }
    }
  }'''
# A chapter here is a level-2 heading that runs on, under a rule, so that short answers do not waste pages.
STYLE = '''#show heading.where(level: 2): it => block(sticky: true, breakable: false, width: 100%, above: 2.4em, below: 1em)[
  #line(length: 100%, stroke: 0.6pt) #v(0.1em) #text(size: 15pt)[#it.body]]
#set enum(spacing: 0.9em)
#set list(spacing: 0.9em)
#show outline.entry.where(level: 1): set text(weight: "bold")
#show outline.entry.where(level: 1): set block(above: 1.2em)
'''

# Parts set a little tighter, so that their last page carries more than a few lines.
COPYFIT = {5: 0.59, 6: 0.60, 8: 0.61}


def answer_files():
    """{chapter label: ANSWERS.md}, one file for each chapter of the book."""
    out = {}
    for f in [*(ROOT / "labs").glob("*/ANSWERS.md"), *(ROOT / "solutions").glob("*/ANSWERS.md")]:
        m = re.match(r"(f|ch)(\d+)_", f.parent.name)
        if not m:
            raise SystemExit(f"answers: cannot tell the chapter of {f.parent.name}")
        label = ("F" if m.group(1) == "f" else "") + str(int(m.group(2)))
        if label in out:
            raise SystemExit(f"answers: chapter {label} has two answer files")
        out[label] = f
    return out


def convert(conv, md):
    """Like Converter.convert, but text and code indented under a list item stay inside that item."""
    lines = EXERCISE.sub(r"**\1** ", md).splitlines()
    out, plain, i = [], [], 0

    def flush():
        if any(s.strip() for s in plain):
            out.append(conv.convert("\n".join(plain)))
        plain.clear()

    while i < len(lines):
        m = ITEM.match(lines[i])
        j = i + 1
        while m and j < len(lines) and (not lines[j].strip() or lines[j].startswith(" ")):
            j += 1
        item = [m.group(2), *lines[i + 1:j]] if m else []
        gap = next((k for k, s in enumerate(item) if not s.strip()), len(item))
        rest = "\n".join(item[gap:]).strip("\n")
        if not rest.strip():
            plain.append(lines[i])
            i += 1
            continue
        flush()
        marker = "-" if m.group(1) in "-*" else m.group(1)
        first = T.inline(" ".join(s.strip() for s in item[:gap]))
        out.append(f"{marker} {first}\n\n" + textwrap.indent(conv.convert(textwrap.dedent(rest)), "    ") + "\n")
        i = j
    flush()
    return "\n\n".join(out)


def title_page():
    return (f'#align(center + horizon)[#text(size: 26pt, weight: "bold")[{T.TITLE}]\n'
            f'#v(0.3in)\n#text(size: 18pt)[{NAME}]\n'
            '#v(0.3in)\n#text(size: 12pt, style: "italic")[The answers to the questions in all 100 chapters,\\\n'
            'with the mistakes that readers most often make]\n'
            f'#v(0.6in)\n#text(size: 14pt)[{T.AUTHOR}]]\n#pagebreak()')


def answers_source(parts):
    conv, files = T.Converter(), answer_files()
    front = T.matter_source(conv, FRONT, "##")
    body = [T.preamble(f"{T.TITLE}: {NAME}", NAME, HEADER), STYLE, title_page(), front[0],
            "#outline(title: [Contents], target: heading.where(level: 1).or(heading.where(level: 2)), depth: 2)",
            *front[1:]]
    for n in sorted(parts):
        title, _, chapters = parts[n]
        body.append(f"#set par(leading: {COPYFIT.get(n, T.LEADING)}em)\n\n= Part {n}: {T.inline(title)}")
        for label, md in chapters:
            name = T.CHAPTER.match(md.splitlines()[0]).group(2)
            if label not in files:
                raise SystemExit(f"answers: chapter {label} has no answer file")
            conv.reset_chapter(label)
            text = files[label].read_text(encoding="utf-8").partition("\n")[2]
            text = re.sub(r"(?m)^## ", "#### ", text)
            body += [f"== Chapter {label}: {T.inline(name)}", convert(conv, text)]
    return "\n\n".join(body) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--typ-only", action="store_true", help="write the Typst source and stop")
    ap.add_argument("--out", default=str(ROOT / "build" / "master"), help="output folder (default build/master)")
    a = ap.parse_args(argv)
    T.build("answers", answers_source(T.split_parts()), pathlib.Path(a.out), a.typ_only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
