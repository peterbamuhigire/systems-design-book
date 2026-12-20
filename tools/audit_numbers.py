"""Check that the numbers the book and the answer keys print come out of the code.

  python tools/audit_numbers.py book book/part3.md book/part4.md
      For each chapter's "Results to expect" table, run the lab with the options
      shown in each row and report numbers in the row that no run printed.
  python tools/audit_numbers.py answers 27 28 ... 34
      For each chapter's ANSWERS.md, run solutions/<chapter>/extensions.py and
      report numbers under "Extend the lab" that it did not print.

A number counts as found if the same digits (commas removed) appear in the
output. Small numbers (0 to 10) are skipped: they match by chance. A miss is a
prompt to look, not proof of an error: some numbers are derived in the text
(a difference, a sum) or are machine-dependent timings.
"""
import pathlib
import re
import shlex
import subprocess
import sys
from functools import lru_cache

ROOT = pathlib.Path(__file__).resolve().parent.parent
NUM = re.compile(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?")


def numbers(text):
    out = set()
    text = re.sub(r"\bx(?=\d)", "x ", text)            # "x16.5" (times) holds the number 16.5
    for m in NUM.findall(text):
        n = m.replace(",", "").lstrip("-")
        if n.rstrip("0").rstrip(".") and not (n.isdigit() and int(n) <= 10):
            out.add(n)
    return out


@lru_cache(maxsize=None)
def run(module, args=()):
    r = subprocess.run([sys.executable, "-m", module, *args], cwd=ROOT, capture_output=True, text=True, timeout=900)
    return numbers(r.stdout) | {n.rstrip("0").rstrip(".") for n in numbers(r.stdout) if "." in n}


def audit_book(paths):
    total = missing = 0
    for path in paths:
        text = pathlib.Path(path).read_text(encoding="utf-8")
        for chap in re.split(r"\n## (?=Chapter \d+)", text)[1:]:
            title = chap.split("\n", 1)[0]
            mod = re.search(r"`python -m (labs\.[\w.]+)`", chap)
            table = re.search(r"\*\*Results to expect\.\*\*\n\n((?:\|.*\n)+)", chap)
            template = None
            if not table:
                # Template form: "*Results to expect.* text", then a numbered table.
                template = re.search(r"\*Results to expect\.\*[^\n]*\n(?:\n|\*\*Table[^\n]*\n)*((?:\|.*\n)+)", chap)
                table = template
            if not (mod and table):
                continue
            seen = run(mod.group(1))
            rows = [r for r in table.group(1).splitlines()[2:]]
            for row in rows:
                cells = [c.strip() for c in row.strip("|").split("|")]
                opts = re.findall(r"`(--[^`]*)`", cells[0])
                for o in opts:
                    seen = seen | run(mod.group(1), tuple(shlex.split(o)))
            n_ch = miss_ch = 0
            misses = []
            for row in rows:
                cells = [c.strip() for c in row.strip("|").split("|")]
                if len(cells) < 2:
                    continue
                want = numbers(cells[1]) - numbers(cells[0])
                for n in sorted(want):
                    n_ch += 1
                    if n not in seen and n.rstrip("0").rstrip(".") not in seen:
                        miss_ch += 1
                        misses.append(n)
            total += n_ch
            missing += miss_ch
            print(f"{title[:60]:60}  {n_ch - miss_ch:3} of {n_ch:3} found" + (f"; not printed: {', '.join(misses)}" if misses else ""))
    print(f"TOTAL {total - missing} of {total} numbers found in lab output")
    return missing


def audit_answers(chapters):
    total = missing = 0
    for ch in chapters:
        d = next((ROOT / "solutions").glob(f"ch{ch}_*"))
        text = (d / "ANSWERS.md").read_text()
        sec = re.search(r"## Extend the lab\n(.*?)\n## ", text, re.S)
        lines = [re.sub(r"^\d+\.\s", "", l) for l in sec.group(1).splitlines()]
        want = numbers("\n".join(re.sub(r"Chapter \d+", "", l) for l in lines))
        seen = run(f"solutions.{d.name}.extensions")
        miss = sorted(n for n in want if n not in seen and n.rstrip("0").rstrip(".") not in seen)
        total += len(want)
        missing += len(miss)
        print(f"ch{ch} {d.name[5:]:28} {len(want) - len(miss):3} of {len(want):3} found" + (f"; not printed: {', '.join(miss)}" if miss else ""))
    print(f"TOTAL {total - missing} of {total} extension-answer numbers found in solution output")
    return missing


if __name__ == "__main__":
    if len(sys.argv) < 2:   # default: the K25-06 files (Parts 0 to 3); pass "book <files>" for others
        sys.argv += ["book", *(f"book/part{n}.md" for n in range(4))]
    mode, rest = sys.argv[1], sys.argv[2:]
    audit_book(rest) if mode == "book" else audit_answers(rest)
