"""The book's printed code and lab commands match the repository.

book/*.md are Markdown exports of the book's tabs. Re-export them after
editing the book, then run this test (or tools/check_book.py directly)."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_printed_code_and_commands_match():
    parts = sorted(str(p) for p in (ROOT / "book").glob("part*.md"))
    assert parts, "no book exports in book/"
    r = subprocess.run([sys.executable, "tools/check_book.py", *parts], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
