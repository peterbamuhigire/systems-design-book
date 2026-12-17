"""Prose checker for the book (kaizen task K02-02, PLAN.md sections 5 and 10).

Usage:
  python -B tools/check_prose.py [--gate] [--chapter RANGE] [--report FILE] [PATH ...]

PATH is a book Markdown file or a folder (default: book). RANGE is a label
range such as F1-F3, 1-6, 77-79 or a single label (2); several are joined by
commas. Checks, per chapter:
  heading   a section heading '### N.M Name' must carry a point-stating
            subtitle after a colon ('### 2.1 The problem: why a busy server feels slow')
  spelling  American spellings (tools/wordlists/prose.txt [american])
  filler    listed filler phrases ([filler])
  money     float or Decimal used for money in a python block (money is integer minor units)
Without --gate the findings are reported and the exit status is 0. With --gate
the exit status is 1 if a chapter listed in tools/converted.txt has a finding;
chapters not listed are reported only. --report FILE writes a Markdown report.
Standard library only.
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LISTS = ROOT / "tools" / "wordlists" / "prose.txt"
CONVERTED = ROOT / "tools" / "converted.txt"
CHAPTER = re.compile(r"^## Chapter (F\d+|\d+):")
MONEY_NAME = re.compile(r"(price|cost|amount|balance|total|fee|fare|salary|payment|ugx|shilling|money|revenue|charge)", re.I)
FLOATISH = re.compile(r"\bfloat\s*\(|\bDecimal\s*\(|\d+\.\d+")


def load_lists(path=LISTS):
    filler, american, sect = [], {}, None
    for raw in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            sect = line.strip("[]")
        elif sect == "filler":
            filler.append(line.lower())
        elif sect == "american":
            a, b = (x.strip() for x in line.split("=", 1))
            american[a] = b
    return filler, american


def order(label):
    return (0, int(label[1:])) if label.startswith("F") else (1, int(label))


def parse_range(spec):
    """'F1-F3,5,7-9' -> set of labels; None means every chapter."""
    if not spec:
        return None
    out = set()
    for part in spec.split(","):
        a, dash, b = part.strip().partition("-")
        b = b if dash else a
        if not re.fullmatch(r"(F\d+|\d+)", a) or not re.fullmatch(r"(F\d+|\d+)", b):
            raise ValueError(f"bad chapter range: {spec!r}")
        if a.startswith("F") != b.startswith("F"):
            raise ValueError(f"range mixes F-chapters and numbered chapters: {part!r}")
        lo, hi = order(a), order(b)
        prefix = "F" if a.startswith("F") else ""
        out.update(f"{prefix}{n}" for n in range(lo[1], hi[1] + 1))
    return out


def converted(path=CONVERTED):
    p = pathlib.Path(path)
    if not p.exists():
        return set()
    return {ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}


def chapters(text):
    """Yield (label, first_line_number, lines) for each chapter of a Markdown part."""
    cur = None
    for i, line in enumerate(text.splitlines(), 1):
        m = CHAPTER.match(line)
        if m:
            if cur:
                yield cur
            cur = (m.group(1), i, [])
        if cur:
            cur[2].append(line)
    if cur:
        yield cur


def check_chapter(lines, start, filler, american):
    """Return a list of (line_number, kind, message)."""
    found, in_code, lang = [], False, ""
    filler_re = re.compile(r"(?<![\w'-])(" + "|".join(map(re.escape, filler)) + r")(?![\w-])")
    american_re = re.compile(r"\b(" + "|".join(map(re.escape, american)) + ")")
    for off, line in enumerate(lines):
        n = start + off
        if line.startswith("```"):
            in_code = not in_code
            lang = line[3:].strip() if in_code else ""
            continue
        if in_code:
            if lang == "python":
                code = line.split("#", 1)[0]
                if FLOATISH.search(code) and MONEY_NAME.search(code) and "int(" not in code and "//" not in code:
                    found.append((n, "money", f"float or decimal used for money: {line.strip()[:60]!r}"))
            continue
        m = re.match(r"### ((?:F)?\d+\.\d+) (.+)$", line)
        if m and not re.search(r":\s+\S", m.group(2)):
            found.append((n, "heading", f"section {m.group(1)} has no point-stating subtitle after a colon"))
        body = re.sub(r"`[^`]*`", "", line).lower()
        for m in filler_re.finditer(body):
            found.append((n, "filler", f"filler phrase {m.group(1)!r}"))
        for m in american_re.finditer(body):
            found.append((n, "spelling", f"American spelling {m.group(1)!r}; write {american[m.group(1)]!r}"))
    return found


def collect(paths):
    files = []
    for p in paths:
        p = pathlib.Path(p)
        files += sorted(p.glob("part*.md")) if p.is_dir() else [p]
    return files


def run(paths, chapter_spec=None, gate=False, conv=None, lists=None):
    """Return (rows, failed): rows are (label, is_converted, findings, file)."""
    filler, american = lists or load_lists()
    want = parse_range(chapter_spec)
    conv = converted() if conv is None else conv
    rows = []
    for f in collect(paths):
        for label, start, lines in chapters(pathlib.Path(f).read_text(encoding="utf-8")):
            if want is not None and label not in want:
                continue
            rows.append((label, label in conv, check_chapter(lines, start, filler, american), pathlib.Path(f)))
    failed = gate and any(fi and c for _, c, fi, _ in rows)
    return rows, failed


def rel(p):
    p = pathlib.Path(p).resolve()
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.name


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="*", default=[str(ROOT / "book")])
    ap.add_argument("--gate", action="store_true", help="exit 1 on a finding in a converted chapter")
    ap.add_argument("--chapter", help="label range, for example F1-F3 or 1-6")
    ap.add_argument("--report", help="write a Markdown report to this file")
    a = ap.parse_args(argv)
    try:
        rows, failed = run(a.paths, a.chapter, a.gate)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    kinds = {}
    for label, conv, found, f in rows:
        tag = "GATED" if conv else "report only"
        print(f"chapter {label} ({rel(f)}, {tag}): {len(found)} finding(s)")
        for n, kind, msg in found[:20 if not a.report else 5]:
            print(f"   {rel(f)}:{n}: {kind}: {msg}")
        for _, kind, _ in found:
            kinds[kind] = kinds.get(kind, 0) + 1
    print("totals:", dict(sorted(kinds.items())) or "none")
    if a.report:
        out = pathlib.Path(a.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        lines = ["# Prose report (tools/check_prose.py)", "",
                 "Report mode: nothing here fails a gate. Chapters not in tools/converted.txt are not yet on the template.", "",
                 "| Chapter | Gated | Heading | Spelling | Filler | Money | Total |", "|---|---|---|---|---|---|---|"]
        for label, conv, found, _ in rows:
            c = {k: sum(1 for x in found if x[1] == k) for k in ("heading", "spelling", "filler", "money")}
            lines.append(f"| {label} | {'yes' if conv else 'no'} | {c['heading']} | {c['spelling']} | {c['filler']} | {c['money']} | {len(found)} |")
        lines += ["", "Totals: " + (", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) or "none"), ""]
        out.write_text("\n".join(lines), encoding="utf-8")
    if failed:
        print("check_prose: FAIL (finding in a converted chapter)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
