"""Tests for K03-03 (D20, D21): lists of figures and tables and the glossary appear in the whole book only."""
import pathlib
import re
import shutil
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import typeset as T  # noqa: E402

HAVE_TYPST = shutil.which("typst") is not None
NUMBER = re.compile(r'numbering: _ => "([^"]+)"')


@pytest.fixture(scope="module")
def parts():
    return T.split_parts()


def test_book_source_has_contents_and_both_lists(parts):
    src = T.book_source(parts)
    assert "List of figures" in src and "List of tables" in src and "title: [Contents]" in src
    assert "kind: image" in src and "kind: table" in src


def test_part_and_chapter_sources_have_no_lists(parts):
    for src in (T.part_source(1, parts), T.chapter_source("3", parts)):
        assert "#outline" not in src and "List of figures" not in src and "Glossary" not in src


def test_numbers_match_between_book_part_and_chapter(parts):
    book = NUMBER.findall(T.book_source(parts))
    part1 = NUMBER.findall(T.part_source(1, parts))
    ch3 = NUMBER.findall(T.chapter_source("3", parts))
    assert ch3 and part1 and ch3 == [n for n in book if n.startswith("3.")]
    numbered = [n for n in book if not n.startswith("F")]   # Part 0 (F1-F10) comes first in the book
    assert numbered[:len(part1)] == part1
    # a figure and a table may share a number string (Figure 1.1, Table 1.1); each kind is unique
    kinded = re.findall(r'#figure\((kind: table, supplement: \[Table\], )?numbering: _ => "([^"]+)"', T.book_source(parts))
    assert len(kinded) == len(book) and len(kinded) == len(set(kinded))


def test_glossary_only_in_the_whole_book(parts, tmp_path, monkeypatch):
    g = tmp_path / "glossary.md"
    g.write_text("# Glossary\n\n**Latency**: time for one request.\n", encoding="utf-8")
    monkeypatch.setattr(T, "GLOSSARY", g)
    assert "Appendix B: Glossary" in T.book_source(parts) and "Latency" in T.book_source(parts)
    assert "Glossary" not in T.part_source(1, parts) and "Glossary" not in T.chapter_source("3", parts)


def test_missing_glossary_is_skipped(parts, tmp_path, monkeypatch):
    monkeypatch.setattr(T, "GLOSSARY", tmp_path / "none.md")
    assert "Appendix B" not in T.book_source(parts)


@pytest.mark.skipif(not HAVE_TYPST, reason="typst not installed")
def test_built_pdfs_carry_lists_only_in_the_book(tmp_path):
    import fitz
    out = tmp_path / "master"
    T.main(["--book", "--out", str(out)])
    T.main(["--chapter", "1", "--out", str(out)])

    def text(name):
        return " ".join(" ".join(p.get_text().split()) for p in fitz.open(out / "pdf" / name))
    book, chapter = text("book.pdf"), text("chapter-1.pdf")
    assert "List of figures" in book and "List of tables" in book
    assert "List of figures" not in chapter and "List of tables" not in chapter
    assert "Table 1.1" in chapter and "Table 1.1" in book
