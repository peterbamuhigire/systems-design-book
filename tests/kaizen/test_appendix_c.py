"""Appendix C covers the whole book, and says nothing of how the book was made."""
import re
from pathlib import Path

BOOK = Path(__file__).resolve().parents[2] / "book"
APPENDICES = (BOOK / "appendices.md").read_text(encoding="utf-8")
PARTS = [p.read_text(encoding="utf-8") for p in sorted(BOOK.glob("part[0-9].md"))]


def table(label):
    body = APPENDICES.split(f"**Table {label}.**", 1)[1]
    rows = [l for l in body.split("\n**Table")[0].splitlines() if l.startswith("|")]
    return [[c.strip() for c in r.strip("|").split("|")] for r in rows[2:]]


def chapters_with(pattern):
    found = set()
    for part in PARTS:
        for chunk in re.split(r"(?m)^(?=## Chapter )", part)[1:]:
            if re.search(pattern, chunk):
                found.add(re.match(r"## Chapter (\w+)", chunk)[1])
    return found


def listed(rows):
    return {c.strip() for r in rows for c in r[-1].split(",")}


def test_every_chapter_with_a_displayed_formula_is_in_table_c2():
    assert chapters_with(r"(?m)^```latex") - listed(table("C.2")) == set()


def test_every_greek_symbol_in_the_book_is_in_table_c1():
    used = {c for part in PARTS for c in re.findall(r"[α-ωΑ-Ω]", part)} - {"π"}
    named = "".join(r[0] for r in table("C.1"))
    assert {c for c in used if c not in named} == set()


def test_reader_text_does_not_speak_of_converted_chapters():
    for name in ("appendices.md", "glossary.md", "front.md", "back.md"):
        path = BOOK / name
        if path.exists():
            text = path.read_text(encoding="utf-8")
            assert "converted chapter" not in text, name
            assert "tools/check_" not in text, name
