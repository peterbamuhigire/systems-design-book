"""Find sentences that open the same way in many chapters.

A phrase list cannot see this fault: each sentence is plain, but the reader who
goes from chapter to chapter meets the same one again and again.

    python tools/check_openings.py            # report the commonest openings
    python tools/check_openings.py --gate     # fail when one passes the limit
"""
import argparse
import collections
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS = 4        # how many words make an opening
LIMIT = 12       # chapters that may share one opening
# Working lines that should read the same in every chapter: a reader uses them
# to find a place, set up a lab, compare a result or choose between options.
ALLOWED = {
    "by the end of",
    "the answers are under",
    "each states the answer",
    "skippable on a first",
    "python or later standard",
    "the full file is",
    "run the command above",
    "random choices use a",
    "table gives the results",
    "if it differs check",
    "if they differ check",
    "in part a compare",
    "in part b compare",
    "choose this when a",
    "choose this when the",
    "the lab not an",
    "decision record for the",       # table captions, which name the record
    "section and the lab",           # source lines under tables
    "the lab is run",                # where the lab is and how to start it
    "the lab has no",                # what a lab leaves out, or why output must match
    "what is the difference",        # recall questions in the exercises
}
CHAPTER = re.compile(r"^## Chapter (F?\d+)\b.*$", re.M)


def sentences(text):
    """Yield prose sentences, leaving out code, tables, headings and captions."""
    text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    text = re.sub(r"^\s*[-*] \[[ x]\].*$", "", text, flags=re.M)      # tick boxes
    text = re.sub(r"`[^`\n]*`", "", text)                            # commands and names
    text = re.sub(r"(?m)^(\s*(?:[-*]|\d+\.)?\s*)(\*{1,2})[^*\n]+[.:?]\2\s", r"\1", text)  # run-in labels
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block or re.match(r"[#|!<>]|\*\*(Figure|Table|Listing)\b", block):
            continue
        for sentence in re.split(r"(?<=[.!?:])\s+", block):
            yield sentence


def opening(sentence):
    words = re.findall(r"[a-z][a-z'’-]*", sentence.lower())
    return " ".join(words[:WORDS]) if len(words) > WORDS else None


def openings(text):
    """Map each opening to the set of chapters that use it."""
    found = collections.defaultdict(set)
    marks = list(CHAPTER.finditer(text))
    for index, mark in enumerate(marks):
        end = marks[index + 1].start() if index + 1 < len(marks) else len(text)
        for sentence in sentences(text[mark.end():end]):
            words = opening(sentence)
            if words and words not in ALLOWED:
                found[words].add(mark.group(1))
    return found


def too_common(text, limit=LIMIT):
    rows = [(words, chapters) for words, chapters in openings(text).items() if len(chapters) > limit]
    return sorted(rows, key=lambda row: (-len(row[1]), row[0]))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gate", action="store_true", help="exit 1 when an opening passes the limit")
    parser.add_argument("--limit", type=int, default=LIMIT)
    args = parser.parse_args()
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / "book").glob("part*.md")))
    rows = too_common(text, args.limit)
    for words, chapters in rows:
        print(f"{len(chapters):4}  {words} ...")
    print(f"check_openings: {len(rows)} opening(s) shared by more than {args.limit} chapters")
    return 1 if args.gate and rows else 0


if __name__ == "__main__":
    sys.exit(main())
