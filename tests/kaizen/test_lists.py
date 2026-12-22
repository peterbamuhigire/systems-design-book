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
    assert "= Appendix B: Glossary" not in T.book_source(parts)  # front matter may still name Appendix B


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


def test_book_carries_front_appendices_and_back(parts):
    src = T.book_source(parts)
    heads = re.findall(r"(?m)^= (.*?)(?: <toc-\d+>)?$", src)
    assert heads[0] == "Copyright and how this book was made"
    assert "Table of contents" not in heads and "Preface" in heads
    assert heads.index("Preface") < heads.index("Part 0: Foundations")
    apps = [h[:11] for h in heads if h.startswith("Appendix ")]
    assert apps == [f"Appendix {c}:" for c in "ABCDEFG"]
    assert heads[-2:] == ["About the Author", "Back page"]
    # front tables are unnumbered, so the list of tables only holds chapter and appendix tables
    assert 'numbering: _ => "Front' not in src
    assert "Appendix A" not in T.part_source(1, parts).split("\n", 3)[0]


def test_a_listing_line_that_looks_like_a_heading_is_not_in_the_contents():
    rows = T.contents_rows("= Part 0: A\n\n```\n= not a heading\n```\n\n= Chapter F1: B\n")
    assert [r["title"] for r in rows] == ["A", "B"]


def test_the_list_of_figures_credits_the_pictures_made_with_ai(parts):
    src = T.book_source(parts)
    credit = src.index("Claude Opus 5.6, directed by Peter Bamuhigire")
    assert src.index("\n= List of figures") < credit < src.index("\n= List of tables")


@pytest.mark.skipif(not HAVE_TYPST, reason="typst not installed")
def test_every_part_overview_fits_on_one_page(parts, tmp_path):
    import fitz
    src = [T.preamble("Overviews", "Overviews")]
    src += [T.overview(T.Converter(), n, parts[n]) for n in sorted(parts)]
    pdf = T.build("overviews", "\n\n".join(src), tmp_path, False)
    with fitz.open(pdf) as doc:
        starts = [p for level, title, p in doc.get_toc() if title.startswith("Part ")]
        assert starts == list(range(1, 11)) and doc.page_count == 10


def test_the_lists_of_figures_and_tables_come_after_the_appendices(parts):
    heads = re.findall(r"(?m)^= (.*?)(?: <toc-\d+>)?$", T.book_source(parts))
    at = heads.index("Appendix G: Diagram vocabulary")
    assert heads[at + 1:] == ["List of figures", "List of tables", "About the Author", "Back page"]


def test_the_front_has_no_placement_check_and_no_reading_paths(parts):
    text = T.FRONT.read_text(encoding="utf-8").lower()
    for gone in ("start here", "reading path", "choose your path", "if you missed"):
        assert gone not in text, gone


def test_the_contents_group_every_chapter_under_its_part(parts):
    rows = T.contents_rows(T.book_source(parts))
    chapters = {}
    for r in rows:
        if r["kind"] == "part":
            part = r["title"]
            chapters[part] = []
        elif r["kind"] == "chapter":
            chapters[part].append(r["num"])
    assert len(chapters) == 10 and sum(map(len, chapters.values())) == 100
    assert chapters["Foundations"] == [f"F{i}" for i in range(1, 11)]
    assert chapters["Core concepts"] == [str(i) for i in range(1, 12)]
    over = {r["title"]: r["over"] for r in rows if r["kind"] == "part"}
    assert over["Foundations"] == "Part 0 · Chapters F1 to F10" and over["Core concepts"] == "Part 1 · Chapters 1 to 11"
    assert [r["group"] for r in rows if r["group"]] == ["Before you begin", "Appendices", "Lists and author"]


@pytest.mark.skipif(not HAVE_TYPST, reason="typst not installed")
def test_the_printed_contents_use_size_and_indent(tmp_path, parts):
    import fitz
    some = {n: (parts[n][0], parts[n][1], parts[n][2][:2]) for n in (0, 1, 4)}
    pdf = T.build("small", T.book_source(some), tmp_path, False)
    with fitz.open(pdf) as doc:
        spans = [s for p in list(doc)[2:5] for b in p.get_text("dict")["blocks"] for l in b.get("lines", [])
                 for s in l["spans"]]
    part = next(s for s in spans if s["text"].startswith("Core concepts"))
    chapter = next(s for s in spans if s["text"].startswith("Scalability"))
    assert part["size"] >= chapter["size"] + 2 and "Bold" in part["font"]
    assert chapter["bbox"][0] >= part["bbox"][0] + 30
    over = next(s for s in spans if s["text"].startswith("Part 1 "))
    assert part["origin"][1] - over["origin"][1] >= 15, "the small line touches the Part title"
    numbers = [s for s in spans if s["text"].strip().isdigit() and s["bbox"][1] > 60]
    pages = [s for s in numbers if "Bold" not in s["font"]]
    assert pages and all(s["bbox"][0] > 300 for s in pages), "a page number fell to the start of a line"
