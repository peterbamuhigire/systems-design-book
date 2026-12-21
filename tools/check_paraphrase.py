"""Paraphrase spot check and reverse outline (kaizen K25-08, SK-44 and SK-46).

Usage:
  python -B tools/check_paraphrase.py --outline [--chapter N] [book]
  python -B tools/check_paraphrase.py --overlap NOTES_DIR [--n 8] [book]

--outline   one line per chapter: the first sentence of every section, so the
            order structure, sections, paragraphs can be read top down (SK-44).
--overlap   counts runs of N consecutive words (default 8) that appear in both
            the book and the private notes folder. Prints counts and book line
            numbers only; it never prints or stores note text (SK-46).
Report only: exits 0. Standard library only.
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHAPTER = re.compile(r"^## Chapter (F?\d+):", re.M)
SECTION = re.compile(r"^### (F?\d+\.\d+) (.*)$", re.M)
WORD = re.compile(r"[a-z0-9']+")


def parts(path):
    p = pathlib.Path(path)
    return sorted(p.glob("part*.md")) if p.is_dir() else [p]


def outline(paths, only):
    rows = 0
    for f in parts(paths):
        text = f.read_text(encoding="utf-8")
        chap = None
        lines = text.splitlines()
        for i, ln in enumerate(lines):
            m = CHAPTER.match(ln)
            if m:
                chap = m.group(1)
                continue
            s = SECTION.match(ln)
            if s and chap and (only is None or only == chap):
                first = ""
                for nxt in lines[i + 1:i + 12]:
                    if nxt.strip() and not nxt.startswith(("#", "|", "```", "-", "!")):
                        first = re.split(r"(?<=[.?!])\s", nxt.strip())[0]
                        break
                print(f"{s.group(1)}\t{first[:100]}")
                rows += 1
    print(f"sections listed: {rows}")


def shingles(text, n):
    w = WORD.findall(text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def overlap(paths, notes, n):
    note_set = set()
    for f in pathlib.Path(notes).rglob("*.md"):
        note_set |= shingles(f.read_text(encoding="utf-8", errors="ignore"), n)
    total = 0
    for f in parts(paths):
        hits = []
        for no, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if ln.startswith(("```", "|")):
                continue
            if shingles(ln, n) & note_set:
                hits.append(no)
        total += len(hits)
        print(f"{f.name}\tlines with a shared {n}-word run: {len(hits)}\t{hits[:20]}")
    print(f"total lines: {total}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", action="store_true")
    ap.add_argument("--overlap")
    ap.add_argument("--chapter")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("path", nargs="?", default=str(ROOT / "book"))
    a = ap.parse_args()
    if a.outline:
        outline(a.path, a.chapter)
    if a.overlap:
        overlap(a.path, a.overlap, a.n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
