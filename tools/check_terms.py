"""Term and glossary checker (kaizen task K02-03, PLAN.md sections 4 and 10).

Usage:
  python -B tools/check_terms.py [--gate] [--chapter RANGE] [--glossary FILE] [PATH ...]

A term is *defined* in a chapter where a bold span of one to six words opens a
paragraph or list item ('**Contention (sigma).** Some work ...'); a trailing
full stop or colon and a bracketed gloss are dropped, and case is ignored.
Labels such as 'Example' are not terms (IGNORE below). The glossary
(default book/glossary.md) holds one entry per line starting with the bold term.
Findings, per converted chapter (tools/converted.txt):
  missing   a term defined in the chapter has no glossary entry
  unused    a glossary entry is defined in no chapter of the book (whole book);
            a term introduced in italics inside a paragraph counts as defined
  abbrev    (report only, never fails; SK-10) an abbreviation of 2 to 6 capitals
            whose first use in a chapter is neither 'long form (ABBR)' nor
            'ABBR (long form)'; common ones are listed in KNOWN_ABBREV
  early     (report only, never fails) a term used in an earlier chapter than
            the one that defines it
Without --gate the exit status is 0. With --gate it is 1 on any 'missing'
finding in a converted chapter, or on any 'unused' finding once a glossary file
exists. With no glossary file yet, 'missing' is reported once and not failed on
unless a converted chapter defines terms. Standard library only.
"""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_prose as cp  # noqa: E402

ROOT = cp.ROOT
GLOSSARY = ROOT / "book" / "glossary.md"
BOLD_OPEN = re.compile(r"^\s*(?:[-*]\s+|\d+\.\s+)?\*\*([^*]+?)\*\*")
IGNORE = {"example", "exercise", "exercises", "note", "warning", "key point", "key points",
          "you will meet", "in practice", "answer", "try it", "check", "quiz", "lab", "labs",
          "summary", "figure", "opening picture", "table", "why it matters", "worked example"}


# Abbreviations that need no expansion (units, standards bodies, publishers and venues in citations, file types, places).
KNOWN_ABBREV = {"UK", "US", "USA", "EU", "AM", "PM", "UTC", "GMT", "OK", "ID", "IDS", "URL", "URLS",
                "HTML", "CSS", "JSON", "PDF", "CSV", "SQL", "API", "APIS", "UTF", "ASCII", "TODO",
                "KB", "MB", "GB", "TB", "MS", "FAQ", "CPU", "RAM", "USD", "UGX", "KES", "TZS", "ISO",
                "SIGMOD", "USENIX", "AFIPS", "SIGACT", "SOSP", "PODC", "VLDB", "IETF", "ANSI", "CHECK", "BEGIN", "COMMIT", "PATCH", "ONE", "QUORUM", "ALL", "ATC", "UC", "IEEE", "ACM", "FIDE", "IBM", "NSDI", "STOC", "OSDI", "FAST", "RFC", "SCAN", "SEARCH", "USING", "INDEX", "QUERY", "PLAN", "LIKE", "UAB", "UAC",
                "PKCE", "WWW", "SIGOPS", "OWASP", "SSS", "PXLN", "PXLA", "PXLAN", "PLA", "STOP", "INCR", "AWS", "IP", "CRYPTO", "SODA", "PVLDB", "PLOS", "ML", "ROC", "ICCV", "IJCAI", "KDD", "MIT", "ICML", "NIPS", "CVPR", "ORDER", "BY", "SELECT", "INSERT", "UPDATE", "DELETE", "JOIN", "NOT", "AND", "OR", "NULL", "WHERE", "FROM", "GET", "POST", "PUT", "AI", "PC", "TV", "IT", "II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII"}
ABBREV = re.compile(r"(?<![\w-])([A-Z][A-Z0-9]{1,5})(?![\w-])")


def abbrev_findings(lines, start=1):
    """First use of each abbreviation in a chapter must carry its expansion (SK-10)."""
    out, seen, in_code = [], set(), False
    for off, line in enumerate(lines):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.lstrip().startswith(("#", "|", "<", "!")):
            continue
        text = re.sub(r"`[^`]*`", "", line)
        for m in ABBREV.finditer(text):
            a = m.group(1)
            if a in seen or a in KNOWN_ABBREV or a.isdigit() or re.match(r"[A-Z]\d", a):
                continue
            seen.add(a)
            before, after = text[:m.start()], text[m.end():]
            if before.rstrip().endswith("(") and after.startswith(")"):
                continue  # 'long form (ABBR)'
            if after.startswith(" (") or after.startswith("("):
                continue  # 'ABBR (long form)'
            out.append((start + off, "abbrev", f"abbreviation {a!r} is used before it is spelled out in this chapter"))
    return out


def norm(raw):
    t = re.sub(r"\([^)]*\)", "", raw).strip().rstrip(".:;,").strip().lower()
    return re.sub(r"\s+", " ", t)


def terms_in(lines, start=1):
    """Return {term: line_number} for bold-defined terms in chapter lines (code skipped)."""
    out, in_code = {}, False
    for off, line in enumerate(lines):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = BOLD_OPEN.match(line)
        if not m:
            continue
        t = norm(m.group(1))
        if t and len(t.split()) <= 6 and t not in IGNORE and not re.match(r"(figure|table|chapter|part)\b", t):
            out.setdefault(t, start + off)
    return out


def glossary_terms(path):
    p = pathlib.Path(path)
    if not p.exists():
        return None
    found = {}
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        m = BOLD_OPEN.match(line)
        if m and norm(m.group(1)):
            found.setdefault(norm(m.group(1)), n)
    return found


def run(paths, chapter_spec=None, gate=False, conv=None, glossary=GLOSSARY):
    """Return (rows, failed); rows are (label, is_converted, findings, file)."""
    want = cp.parse_range(chapter_spec)
    conv = cp.converted() if conv is None else conv
    gloss = glossary_terms(glossary)
    book = []  # (label, file, start, lines, defined)
    for f in cp.collect(paths):
        for label, start, lines in cp.chapters(pathlib.Path(f).read_text(encoding="utf-8")):
            book.append((label, pathlib.Path(f), start, lines, terms_in(lines, start)))
    book.sort(key=lambda b: cp.order(b[0]))
    defined_in = {}
    for label, _, _, _, d in book:
        for t in d:
            defined_in.setdefault(t, label)
    bodies = {b[0]: "\n".join(l for l in b[3] if not l.startswith("```")).lower() for b in book}
    rows = []
    for idx, (label, f, start, lines, defined) in enumerate(book):
        if want is not None and label not in want:
            continue
        isconv, found = label in conv, []
        for t, n in defined.items():
            if gloss is not None and t not in gloss:
                found.append((n, "missing", f"term {t!r} is defined here but not in the glossary"))
            elif gloss is None and isconv:
                found.append((n, "missing", f"term {t!r} is defined here but there is no glossary file"))
        for t, n in defined.items():
            if defined_in[t] != label:
                continue
            pat = re.compile(r"(?<![\w-])" + re.escape(t) + r"(?![\w-])", re.I)
            if not isconv:
                break
            for plabel, pf, pstart, plines, _ in book[:idx]:
                if cp.order(plabel) >= cp.order(label):
                    continue
                if t in bodies[plabel] and pat.search(bodies[plabel]):
                    found.append((n, "early", f"term {t!r} is used in chapter {plabel} before this chapter defines it"))
                    break
        found.extend(abbrev_findings(lines, start))
        rows.append((label, isconv, found, f))
    if gloss is not None and want is None:
        for t, n in gloss.items():
            if t not in defined_in and not any(f"*{t}*" in body for body in bodies.values()):
                rows.append(("glossary", True, [(n, "unused", f"glossary term {t!r} is defined in no chapter")], pathlib.Path(glossary)))
    failed = gate and any(k in ("missing", "unused") and c for _, c, fi, _ in rows for _, k, _ in fi)
    return rows, failed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="*", default=[str(ROOT / "book")])
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--chapter")
    ap.add_argument("--glossary", default=str(GLOSSARY))
    a = ap.parse_args(argv)
    try:
        rows, failed = run(a.paths, a.chapter, a.gate, glossary=a.glossary)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    totals = {}
    for label, conv, found, f in rows:
        if not found:
            continue
        print(f"chapter {label} ({cp.rel(f)}, {'GATED' if conv else 'report only'}): {len(found)} finding(s)")
        for n, kind, msg in found[:10]:
            print(f"   {cp.rel(f)}:{n}: {kind}: {msg}")
        for _, kind, _ in found:
            totals[kind] = totals.get(kind, 0) + 1
    print("totals:", dict(sorted(totals.items())) or "none")
    if failed:
        print("check_terms: FAIL")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
