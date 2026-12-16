"""Fail if a tracked file carries private material.

Usage: python tools/check_private.py

The book is public. Private engine names, local machine paths, the private
study notes and the owner's private email address must never reach the
repository. This scans every file Git tracks (plus staged new files) and exits 1
on any hit. The plan folder may name the private notes folder, because the
runner needs to find it; nothing else may. The public JAD runner files in
auto-agents/ may name the engines and paths they work with.
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# (pattern, paths exempt from it)
# The JAD runner (auto-agents/) is a public tool that names its own engines.
JAD = ("auto-agents/",)
RULES = [
    (r"wamp64", JAD),
    (r"chwezi-(development|writing|sdlc|dev|design)-(engine|documentation)", JAD),
    (r"chwezi-knowledge-bank|chwezi-accounting-doctrine|chwezi-engine-agents", JAD),
    (r"political-essay|political doctrine", ()),
    (r"info@chwezicore", ()),
    (r"systems-design_markdown|_kaizen-notes", ()),
    (r"systems-design-book-notes", ("docs/plans/",)),
    (r"Company Profile|05-founder", ()),
    (r"[A-Za-z]:[\\/]+Users[\\/]+|/c/Users/|AppData[\\/]", JAD),
    (r"Shared drives|H:[\\/]+My Drive", ()),
    (r"PDPO-\d|Knowledge Bank|skills-web-dev", JAD),
]
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".ico", ".woff", ".woff2", ".ttf", ".otf"}
SELF = "tools/check_private.py"
SELF_TEST = "tests/test_check_private.py"


def tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    return [line for line in out.splitlines() if line]


def scan(paths, read=lambda p: (ROOT / p).read_text(encoding="utf-8", errors="ignore")):
    hits = []
    compiled = [(re.compile(p, re.IGNORECASE), exempt) for p, exempt in RULES]
    for rel in paths:
        rel = rel.replace("\\", "/")
        if rel in (SELF, SELF_TEST) or pathlib.PurePosixPath(rel).suffix.lower() in SKIP_SUFFIXES:
            continue
        try:
            text = read(rel)
        except (FileNotFoundError, IsADirectoryError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for rx, exempt in compiled:
                if rx.search(line) and not rel.startswith(exempt or ("\0",)):
                    hits.append(f"{rel}:{number}: matches {rx.pattern!r}")
    return hits


def main():
    hits = scan(tracked_files())
    for hit in hits:
        print(hit)
    print(f"check_private: {len(hits)} hit(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
