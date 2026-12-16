"""Baseline measures of the draft book (kaizen task K01-01, PLAN.md section 10).

Usage: python -B tools/baseline_measure.py [--audit CSV]

Prints the prose measures (sentence statistics, filler phrases, heading scan,
money-pattern scan, figure count, undefined-term scan) for book/part*.md and,
with --audit, writes one row per diagram and table to CSV with automated
defect counts. Judgement checks (truth, claim) are not automated; the CSV
marks them NOT_ASSESSED. Standard library only.
"""
import csv
import glob
import pathlib
import re
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = sorted(glob.glob(str(ROOT / "book" / "part*.md")))

FILLER = [
    "it is important to note", "it's important to note", "it is worth noting",
    "it should be noted", "in today's", "in the world of", "in the realm of",
    "plays a crucial role", "plays a vital role", "a wide range of",
    "game-changer", "game changer", "delve", "leverage", "seamless",
    "robust", "cutting-edge", "state-of-the-art", "at the end of the day",
    "needless to say", "in order to", "very", "really", "basically",
    "simply put", "let's dive", "let us dive", "in conclusion",
    "it goes without saying", "tapestry", "landscape", "unlock", "empower",
]

# American spellings that the British English standard rejects.
AMERICAN = [
    "color", "behavior", "organization", "optimize", "optimization", "analyze",
    "center", "favor", "license ", "defense", "catalog ", "gray", "modeling",
    "modeled", "labeled", "canceled", "traveler", "serialize", "normalize",
    "initialize", "summarize", "recognize", "minimize", "maximize", "utilize",
    "artifact", "fulfill ", "judgment", "sizeable",
]

TERM_PATTERN = re.compile(r"\*\*([A-Za-z][^*]{1,60})\*\*\.?")
MONEY_FLOAT = re.compile(r"\b(float|Decimal|round\()|\d+\.\d{2}\b.*(shilling|UGX|USD|\$)", re.I)


def strip_code(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)


def prose_lines(text):
    for line in strip_code(text).splitlines():
        s = line.strip()
        if not s or s.startswith(("#", "|", "- ", "*Needs", "*Diagram", "```")):
            continue
        yield s


def sentences(text):
    out = []
    for line in prose_lines(text):
        line = re.sub(r"\*+|`[^`]*`", "", line)
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"(])", line):
            if len(s.split()) >= 3:
                out.append(len(s.split()))
    return out


def measures():
    rows = {}
    all_sent = []
    per_part = {}
    for p in PARTS:
        name = pathlib.Path(p).name
        text = pathlib.Path(p).read_text(encoding="utf-8")
        s = sentences(text)
        all_sent += s
        per_part[name] = (len(s), statistics.median(s), sum(1 for x in s if x > 25) / len(s))
        low = strip_code(text).lower()
        for f in FILLER:
            n = len(re.findall(r"\b" + re.escape(f) + r"\b", low))
            if n:
                rows.setdefault("filler", {}).setdefault(f.strip(), 0)
                rows["filler"][f.strip()] += n
        for a in AMERICAN:
            n = len(re.findall(r"\b" + re.escape(a.strip()) + (r"\b" if a.endswith(" ") else r""), low))
            if n:
                rows.setdefault("american", {}).setdefault(a.strip(), 0)
                rows["american"][a.strip()] += n
        for i, line in enumerate(text.splitlines(), 1):
            if re.match(r"#{2,4} ", line) and re.search(r"(?i)^#+ (introduction|overview|miscellaneous|other|notes)$", line):
                rows.setdefault("vague_headings", []).append(f"{name}:{i}")
        rows["money"] = rows.get("money", 0) + len(MONEY_FLOAT.findall(text))
    rows["sentences"] = (len(all_sent), statistics.median(all_sent), statistics.mean(all_sent),
                         sum(1 for x in all_sent if x > 25) / len(all_sent),
                         sum(1 for x in all_sent if x > 35) / len(all_sent))
    rows["per_part"] = per_part
    return rows


def headings():
    chap = sec = 0
    bad = []
    for p in PARTS:
        for i, line in enumerate(pathlib.Path(p).read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("## Chapter "):
                chap += 1
            elif line.startswith("### "):
                sec += 1
                if not re.match(r"### \d+\.\d+ \S", line):
                    bad.append(f"{pathlib.Path(p).name}:{i}")
    return chap, sec, bad


def undefined_terms():
    """Bold terms are definitions; count distinct terms and those used before bold."""
    defined = {}
    first_use_before = 0
    texts = [(pathlib.Path(p).name, strip_code(pathlib.Path(p).read_text(encoding="utf-8"))) for p in PARTS]
    full = "\n".join(t for _, t in texts)
    for m in TERM_PATTERN.finditer(full):
        term = m.group(1).strip().rstrip(".")
        if 2 < len(term) < 40 and term.lower() not in defined:
            defined[term.lower()] = m.start()
    for term, pos in defined.items():
        if full.lower().find(term) < pos - 0 and full.lower().find(term) != -1 and len(term) > 4:
            first_use_before += 1
    return len(defined), first_use_before


def audit(path):
    rows = []
    for p in PARTS:
        name = pathlib.Path(p).name
        lines = pathlib.Path(p).read_text(encoding="utf-8").splitlines()
        chap = "?"
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.match(r"## Chapter (\d+):", line)
            if m:
                chap = m.group(1)
            if line.startswith("*Diagram:"):
                txt = line
                defects = []
                if "(" not in txt or "·" not in txt:
                    defects.append("caption lacks the 'what · scale' form")
                for a in AMERICAN:
                    if re.search(r"\b" + re.escape(a.strip()), txt.lower()):
                        defects.append("american spelling: " + a.strip())
                rows.append([name, chap, i + 1, "diagram", txt[:80], len(defects), "; ".join(defects),
                             "NOT_ASSESSED", "NOT_ASSESSED"])
            if line.startswith("|") and i + 1 < len(lines) and re.match(r"\|(\s*-+\s*\|)+\s*$", lines[i + 1]):
                ncols = line.count("|") - 1
                j = i + 2
                defects = []
                body = []
                while j < len(lines) and lines[j].startswith("|"):
                    body.append(lines[j])
                    if lines[j].count("|") - 1 != ncols:
                        defects.append(f"row {j - i - 1} has a different column count")
                    j += 1
                if any(not c.strip() for r in body for c in r.strip("|").split("|")):
                    defects.append("empty cell")
                if any(a in line.lower() + "".join(body).lower() for a in ("color", "behavior", "optimiz")):
                    defects.append("american spelling")
                rows.append([name, chap, i + 1, "table", line[:80], len(defects), "; ".join(defects),
                             "NOT_ASSESSED", "NOT_ASSESSED"])
                i = j
                continue
            i += 1
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "chapter", "line", "kind", "first_80_chars", "automated_defects",
                    "automated_defect_detail", "truth_and_claim_check", "consistency_check"])
        w.writerows(rows)
    return rows


def main():
    m = measures()
    n, med, mean, p25, p35 = m["sentences"]
    print(f"sentences: {n}; median {med} words; mean {mean:.1f}; over 25 words {p25:.1%}; over 35 words {p35:.1%}")
    for k, v in m["per_part"].items():
        print(f"  {k}: {v[0]} sentences, median {v[1]}, over 25 words {v[2]:.1%}")
    print("filler:", dict(sorted(m.get("filler", {}).items(), key=lambda kv: -kv[1])), "total",
          sum(m.get("filler", {}).values()))
    print("american spellings:", m.get("american", {}))
    print("money-pattern hits (float/Decimal/round or decimal money):", m["money"])
    chap, sec, bad = headings()
    print(f"headings: {chap} chapters, {sec} sections, {len(bad)} sections not numbered N.N: {bad[:5]}")
    print("vague headings:", m.get("vague_headings", []))
    d, b = undefined_terms()
    print(f"bold terms defined: {d}; used (4+ letters) earlier in the book than their bold definition: {b}")
    if "--audit" in sys.argv:
        out = sys.argv[sys.argv.index("--audit") + 1]
        rows = audit(out)
        k = {}
        for r in rows:
            k.setdefault(r[3], [0, 0])
            k[r[3]][0] += 1
            k[r[3]][1] += r[5]
        print("figure audit:", {a: {"items": b[0], "automated_defects": b[1]} for a, b in k.items()})


if __name__ == "__main__":
    main()
