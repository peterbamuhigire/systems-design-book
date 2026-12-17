"""Check the book against the repository.

Usage: python tools/check_book.py BOOK.md [BOOK.md ...]

Accepts any Markdown part of the book: book/part0.md to part9.md (chapters F1-F10
and 1-90, heading "## Chapter F1: Title"), front.md, back.md, the glossary and
the appendices. Paths are printed relative to the repository.

Export each tab of the book as Markdown (the doc's Export menu) and pass the
files. For every ```python block the script finds the repository code it was
copied from and classifies it:
  exact     same code, ignoring comments, blank lines and the block's indentation;
  abridged  every printed line is in the source region, in order, with some
            source lines (docstrings, branches) left out, or marked "...";
  DIFFERS   a printed line exists nowhere in that region: the book and the
            repository disagree, and a reader typing the book gets other code.
It also runs every `python -m labs...` command's --help and checks the options
shown exist. Exit status 1 if anything DIFFERS or a command is wrong.
"""
import io
import pathlib
import re
import shlex
import subprocess
import sys
import textwrap
import tokenize

ROOT = pathlib.Path(__file__).resolve().parent.parent


def clean(lines):
    """Drop comments, trailing spaces and blank lines; dedent; keep relative indentation."""
    out = []
    for ln in textwrap.dedent("\n".join(lines)).split("\n"):
        body = ln.lstrip()
        try:
            toks = tokenize.generate_tokens(io.StringIO(body + "\n").readline)
            cut = next((t.start[1] for t in toks if t.type == tokenize.COMMENT), None)
        except (tokenize.TokenError, IndentationError, SyntaxError):
            cut = None
        if cut is not None:
            body = body[:cut]
        body = body.rstrip()
        if body and body not in ("...", "…"):        # a printed elision marker is not code
            out.append(" " * (len(ln) - len(ln.lstrip())) + body)
    return out


def norm(line):
    return line.strip()


def classify(block, files):
    """Return (kind, path) for the best-matching source region."""
    want = [norm(x) for x in block]
    best = ("DIFFERS", None, 0)
    for path, src in files.items():
        s = [norm(x) for x in src]
        for i, line in enumerate(s):
            if line != want[0]:
                continue
            if s[i:i + len(want)] == want:
                return "exact", path
            j, k = i, 0                   # subsequence match within a window
            while j < len(s) and k < len(want) and j < i + 3 * len(want) + 20:
                if s[j] == want[k]:
                    k += 1
                j += 1
            if k == len(want):
                return "abridged", path
            if k > best[2]:
                best = ("DIFFERS", path, k)
    return best[0], best[1], best[2]


_help = {}


def help_for(mod):
    if mod not in _help:
        _help[mod] = subprocess.run([sys.executable, "-m", mod, "--help"], cwd=ROOT, capture_output=True, text=True).stdout
    return _help[mod]


def main(paths):
    files = {p.relative_to(ROOT): clean(p.read_text(encoding="utf-8").splitlines())
             for d in ("labs", "solutions") for p in (ROOT / d).rglob("*.py")}
    problems = 0
    for path in paths:
        text = pathlib.Path(path).read_text(encoding="utf-8")
        counts = {"exact": 0, "abridged": 0, "DIFFERS": 0}
        shown = pathlib.Path(path).resolve()
        print(f"== {shown.relative_to(ROOT).as_posix() if shown.is_relative_to(ROOT) else shown.name}")
        for m in re.finditer(r"```python\n(.*?)```", text, re.S):
            block = clean(m.group(1).rstrip("\n").split("\n"))
            result = classify(block, files)
            counts[result[0]] += 1
            if result[0] == "DIFFERS":
                problems += 1
                k = result[2]
                print(f"   DIFFERS: block starting {block[0].strip()[:50]!r}; {k} of {len(block)} lines found in {result[1]};"
                      f" first missing: {block[k].strip()[:70]!r}" if k < len(block) else "")
        print(f"  code blocks: {counts['exact']} exact, {counts['abridged']} abridged, {counts['DIFFERS']} differ")
        cmds = sorted(set(re.findall(r"`python -m (labs\.[\w.]+)([^`]*)`", text)))
        ok = 0
        for mod, rest in cmds:
            r = subprocess.run([sys.executable, "-m", mod, "--help"], cwd=ROOT, capture_output=True, text=True)
            missing = [o for o in shlex.split(rest) if o.startswith("--") and o not in r.stdout]
            if r.returncode or missing:
                problems += 1
                print(f"   BAD COMMAND: python -m {mod}{rest}")
            else:
                ok += 1
        print(f"  lab commands: {ok} of {len(cmds)} accept the options shown")
        # Options quoted on their own in a chapter (`--threads 2`) belong to that chapter's lab.
        spans = ok_spans = 0
        for chap in re.split(r"\n## (?=Chapter (?:F\d+|\d+):)", text)[1:]:
            mod = re.search(r"`python -m (labs\.[\w.]+)", chap)
            found = re.findall(r"`(--[^`]*)`", chap)
            if not found:
                continue
            helptext = help_for(mod.group(1)) if mod else ""
            for span in found:
                spans += 1
                bad = [o for o in shlex.split(span) if o.startswith("--") and o not in helptext]
                if mod and not bad:
                    ok_spans += 1
                else:
                    problems += 1
                    print(f"   BAD OPTION in {chap.split(chr(10), 1)[0][:40]}: {span}")
        print(f"  options quoted in the text: {ok_spans} of {spans} accepted by their chapter's lab")
    return problems


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
