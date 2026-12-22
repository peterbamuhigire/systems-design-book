"""Craft checks for the book (kaizen task K25-01, SUPER-KAIZEN.md).

Usage:
  python -B tools/check_craft.py [--report] [--template] [--goals] [--readability]
                                 [--parts] [--front] [--growth] [--gate] [--base REF] [PATH ...]

PATH is a book Markdown file or folder (default: book). With no mode flag, or
with --report, every check runs. Modes:
  --template     per-chapter template craft rules (SK-01, 05, 08, 12, 16, 17)
  --goals        learning goals traced to core ideas, lab and exercises (SK-09)
  --readability  sentence length report for second-language readers (SK-15, D9)
  --parts        part openers and closers (SK-13, SK-14)
  --front        front and back matter sections (SK-03, SK-04, SK-19)
  --growth       word count per part against a base commit (SK-47)
Report mode (the default) prints findings and exits 0. --gate exits 1 when a
selected check has findings; K25-09 moves checks from report to gate.
Standard library only.
"""
import argparse
import pathlib
import re
import statistics
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHAPTER = re.compile(r"^## Chapter (F\d+|\d+):", re.M)
SECTION = re.compile(r"^### (F?\d+)\.(\d+) ", re.M)
BASE_DEFAULT = "fca0188~1"  # last commit before phase P25 was added
VERBS = {
    "remember": ("define", "name", "list", "state", "recall"),
    "apply": ("apply", "compute", "size", "write", "run", "measure", "fit", "use", "build", "draw"),
    "analyse": ("analyse", "analyze", "compare", "find", "explain", "tell", "diagnose", "trace", "distinguish"),
    "evaluate": ("evaluate", "judge", "choose", "decide", "justify", "recognise", "recognize", "predict", "defend"),
    "create": ("create", "design", "plan", "propose", "compose", "frame"),
}
HIGH = ("analyse", "evaluate", "create")


def chapters(paths):
    """Yield (label, {section number: text}, full text) for every chapter."""
    files = []
    for p in paths:
        p = pathlib.Path(p)
        files += sorted(p.glob("part*.md")) if p.is_dir() else [p]
    for f in files:
        text = f.read_text(encoding="utf-8")
        marks = list(CHAPTER.finditer(text))
        for i, m in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
            body = text[m.start():end]
            secs = {}
            sm = list(SECTION.finditer(body))
            for j, s in enumerate(sm):
                se = sm[j + 1].start() if j + 1 < len(sm) else len(body)
                secs[int(s.group(2))] = body[s.start():se]
            yield m.group(1), secs, body


def words(text):
    """Count the words a reader sees: a picture's hidden description and path are left out."""
    return len(re.findall(r"[A-Za-z0-9']+", re.sub(r"(?m)^!\[.*\]\([^)]*\)\s*$", "", text)))


def paragraphs(sec):
    return [p.strip() for p in re.split(r"\n\s*\n", sec.split("\n", 1)[1] if "\n" in sec else "") if p.strip()]


def check_template(paths):
    out = []
    for label, secs, body in chapters(paths):
        f = lambda msg: out.append(f"Ch {label}: {msg}")
        if "Skippable on a first reading." not in secs.get(10, ""):
            f("1 *.10 lacks 'Skippable on a first reading.'")
        summary = [l for l in secs.get(11, "").splitlines() if l.startswith("- ")]
        if len(summary) > 5:
            f(f"*.11 summary has {len(summary)} lines (max 5)")
        paras = paragraphs(secs.get(1, ""))
        if not paras or "?" not in paras[-1] and "The question:" not in paras[-1]:
            f("*.1 last paragraph names no question")
        if "when your result differs" not in secs.get(7, "").lower():
            f("*.7 lacks 'When your result differs'")
        if not re.search(r"(?i)\blimits?\b", secs.get(7, "")):
            f("*.7 lacks a note on the lab's limits")
        if not re.search(r"(?i)last checked", secs.get(10, "")) and re.search(r"(?i)\b(price|version|v\d+\.\d+)\b", secs.get(10, "")):
            f("*.10 has time-sensitive facts without 'last checked'")
        if not re.search(r"(?m)^\s*1\.\s", secs.get(4, "")) or not re.search(r"(?i)try it with", secs.get(4, "")):
            f("*.4 lacks numbered steps or a 'Try it with' line")
        t5 = secs.get(5, "")
        if len(re.findall(r"(?im)(?:^|[.;:]\s+)[a-z][^.;:|\n]{1,110}? (?:when|only (?:for|if|when)|once)\b", t5)) < 2:
            f("*.5 has fewer than two sentences that say when to choose an option")
    return out


def level(goal):
    first = re.sub(r"[^a-z ]", "", goal.lower()).split()[:1]
    for name, vs in VERBS.items():
        if first and first[0] in vs:
            return name
    return "unknown"


def check_goals(paths):
    out = []
    for label, secs, body in chapters(paths):
        goals = [l[2:].strip() for l in secs.get(2, "").splitlines() if l.startswith("- ")]
        levels = [level(g) for g in goals]
        if goals and not any(v in HIGH for v in levels):
            out.append(f"Ch {label}: no learning goal above 'apply' ({len(goals)} goals)")
        ex = secs.get(8, "").lower()
        for g in goals:
            keys = {w for w in re.findall(r"[a-z]{5,}", g.lower())} - {"between", "which", "their", "about"}
            traced = lambda sec: sum(w in secs.get(sec, "").lower() for w in keys) >= 1
            missing = [n for n, s in (("core ideas", 3), ("lab", 7), ("exercise", 8)) if not traced(s)]
            if missing:
                out.append(f"Ch {label}: goal '{g[:50]}' not traced to {', '.join(missing)}")
    return out


def sentences(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"^\s*(#|\||\*Diagram|\*Needs).*$", " ", text, flags=re.M)
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) >= 2]


def check_readability(paths):
    out = []
    for label, secs, body in chapters(paths):
        lens = [len(s.split()) for s in sentences(body)]
        if not lens:
            continue
        over25 = 100 * sum(n > 25 for n in lens) / len(lens)
        out.append(f"Ch {label}: sentences {len(lens)}, median {statistics.median(lens):.0f}, "
                   f"over 25 words {over25:.1f}%, longest {max(lens)}")
    return out


def check_parts(paths):
    out = []
    for p in paths:
        p = pathlib.Path(p)
        for f in sorted(p.glob("part*.md")) if p.is_dir() else [p]:
            text = f.read_text(encoding="utf-8")
            opener = text.split("## Chapter", 1)[0]
            n = words(re.sub(r"(?m)^\*\*Opening picture\.\*\*.*$", "", opener))
            if not 120 <= n <= 250:
                out.append(f"{f.name}: opener has {n} words (target 120 to 250)")
            for lab in ("problem", "ordering", "map", "end"):
                if lab not in opener.lower():
                    out.append(f"{f.name}: opener lacks '{lab}'")
            if not re.search(r"(?im)^#{3,4} .*(closer|part review|looking back)", text):
                out.append(f"{f.name}: no part closer")
    return out


def check_front(paths):
    out = []
    book = pathlib.Path(paths[0])
    front = (book / "front.md").read_text(encoding="utf-8").lower() if (book / "front.md").exists() else ""
    back = (book / "back.md").read_text(encoding="utf-8").lower() if (book / "back.md").exists() else ""
    both = front + back
    for need in ("what this book covers and leaves out", "plain english", "report", "competing interests", "attribution", "skim"):
        if need not in both:
            out.append(f"front/back matter lacks '{need}'")
    return out


def check_growth(paths, base):
    out = []
    for p in paths:
        for f in sorted(pathlib.Path(p).glob("part*.md")):
            rel = f.relative_to(ROOT).as_posix() if f.is_absolute() else f.as_posix()
            r = subprocess.run(["git", "show", f"{base}:{rel}"], cwd=ROOT, capture_output=True)
            if r.returncode != 0:
                out.append(f"{f.name}: not in {base}")
                continue
            old = words(r.stdout.decode("utf-8"))
            new = words(f.read_text(encoding="utf-8"))
            pct = 100 * (new - old) / old if old else 0
            flag = "  OVER 5%" if pct > 5 else ""
            out.append(f"{f.name}: {old} -> {new} words ({pct:+.1f}%){flag}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for m in ("report", "template", "goals", "readability", "parts", "front", "growth", "gate"):
        ap.add_argument(f"--{m}", action="store_true")
    ap.add_argument("--base", default=BASE_DEFAULT)
    ap.add_argument("paths", nargs="*", default=[str(ROOT / "book")])
    a = ap.parse_args(argv)
    selected = [m for m in ("template", "goals", "readability", "parts", "front", "growth") if getattr(a, m)]
    if not selected:
        selected = ["template", "goals", "readability", "parts", "front", "growth"]
    funcs = {"template": check_template, "goals": check_goals, "readability": check_readability,
             "parts": check_parts, "front": check_front,
             "growth": lambda p: check_growth(p, a.base)}
    total = 0
    for m in selected:
        res = funcs[m](a.paths)
        info = m in ("readability", "growth")
        print(f"== {m}: {len(res)} {'lines' if info else 'findings'}")
        for line in res[:40]:
            print("  " + line)
        if len(res) > 40:
            print(f"  ... {len(res) - 40} more")
        if not info:
            total += len(res)
    print(f"check_craft: {'REPORT' if not a.gate else 'GATE'} - {total} findings")
    return 1 if a.gate and total else 0


if __name__ == "__main__":
    sys.exit(main())
