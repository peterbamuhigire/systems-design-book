"""Tests for tools/extract.py and tools/check_extracts.py (K03-02): cover, back page, page identity, metadata, tags."""
import pathlib
import shutil
import subprocess
import sys

import pytest

fitz = pytest.importorskip("fitz", reason="PyMuPDF is needed")
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_extracts as ce  # noqa: E402
import check_pdf as cp  # noqa: E402
import extract as ex  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("typst") is None, reason="the typst command is needed")

SRC = """#set document(title: "Master", author: "Peter Bamuhigire", keywords: ("a",))
#set page(width: 6in, height: 9in)
#set text(font: "Spectral", lang: "en")
#show heading.where(level: 1): it => { pagebreak(weak: true); it }
= Part 9: Test part
Part overview.
= Chapter 1: First chapter
#lorem(40)
#pagebreak()
Second page of chapter one.
#figure(rect(width: 1cm, height: 1cm), alt: "A small square", caption: [Square])
= Chapter 2: Second chapter
By the end of this chapter you will be able to: - first aim; - second aim 1.3
#lorem(30)
#table(columns: 2, table.header[Name][Value], [a], [b])
= Appendix A: Templates
A page that belongs to no part.
"""


@pytest.fixture(scope="module")
def master(tmp_path_factory):
    d = tmp_path_factory.mktemp("master")
    typ = d / "m.typ"
    typ.write_text(SRC, encoding="utf-8")
    pdf = d / "m.pdf"
    r = subprocess.run(["typst", "compile", "--font-path", str(ex.FONTS), "--ignore-system-fonts", str(typ), str(pdf)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return pdf


def run(master, tmp_path, *args):
    return ex.main(["--master", str(master), "--out", str(tmp_path / "out"), "--meta", str(tmp_path / "m.csv"), *args])


def test_sections_and_ranges(master):
    d = fitz.open(master)
    assert [s[:2] for s in ex.sections(d)] == [("part", "9"), ("chapter", "1"), ("chapter", "2")]
    assert ex.chapters_of(d, "9") == ["1", "2"]
    title, first, last = ex.find_range(d, "chapter", "1")
    assert title == "First chapter" and last > first
    with pytest.raises(SystemExit):
        ex.find_range(d, "chapter", "7")


def test_the_last_part_stops_before_the_appendices(master):
    d = fitz.open(master)
    _, _, last = ex.find_range(d, "part", "9")
    assert last == ex.find_range(d, "chapter", "2")[2]
    assert "belongs to no part" in d[last + 1].get_text()


def test_chapter_extract_has_cover_back_and_identity(master, tmp_path):
    assert run(master, tmp_path, "--chapter", "1") == 0
    pdf = next((tmp_path / "out").glob("*ch1-first-chapter.pdf"))
    e = fitz.open(pdf)
    _, first, last = ex.find_range(fitz.open(master), "chapter", "1")
    assert e.page_count == last - first + 3
    assert "Chapter 1: First chapter" in " ".join(e[0].get_text().split())
    assert "CC BY 4.0" in " ".join(e[-1].get_text().split())
    assert ce.compare(master, pdf, first, last) == []


def test_the_whole_book_opens_on_its_cover_and_keeps_its_page_numbers(master, tmp_path):
    assert run(master, tmp_path, "--book") == 0
    e, m = fitz.open(tmp_path / "out" / "systems-design-by-doing-complete-book.pdf"), fitz.open(master)
    assert e.page_count == m.page_count + 1
    image = e[0].get_image_info()[0]
    assert fitz.Rect(image["bbox"]).contains(e[0].rect + (1, 1, -1, -1))
    assert e[0].rect == m[0].rect
    for i in range(m.page_count):
        assert e[i + 1].get_text() == m[i].get_text()
        assert e[i + 1].get_label() == str(i + 1)
    assert [(lv, t, p - 1) for lv, t, p in e.get_toc()] == [tuple(t) for t in ex.nest(m.get_toc())]


def test_bookmarks_put_chapters_under_their_part():
    toc = [[1, "Preface", 1], [1, "Part 0: A", 2], [1, "Chapter F1: B", 3], [2, "F1.1 C", 3], [1, "Appendix A: D", 4], [2, "A.1 E", 4]]
    assert [t[0] for t in ex.nest(toc)] == [1, 1, 2, 3, 1, 2]


@pytest.mark.parametrize("answers", [False, True])
def test_the_cover_picture_is_a_tagged_figure_with_alt_text(master, tmp_path, answers):
    import fitz
    ex.extract_book(master, tmp_path, {}, answers=answers)
    with fitz.open(next(tmp_path.glob("*.pdf"))) as doc:
        page = doc[0]
        covers = [x for x in range(1, doc.xref_length())
                  if doc.xref_get_key(x, "S") == ("name", "/Figure")
                  and doc.xref_get_key(x, "Pg") == ("xref", f"{page.xref} 0 R")]
        assert len(covers) == 1
        alt = doc.xref_get_key(covers[0], "Alt")[1]
        assert "Systems Design by Doing" in alt and ("Answers to the Questions" in alt) == answers
        key = doc.xref_get_key(page.xref, "StructParents")[1]
        root = int(doc.xref_get_key(doc.pdf_catalog(), "StructTreeRoot")[1].split()[0])
        assert f" {key}[{covers[0]} 0 R]" in doc.xref_get_key(root, "ParentTree")[1]
        assert b"/Figure<</MCID 0>>BDC" in page.read_contents()


def test_identity_check_detects_a_difference(master, tmp_path):
    run(master, tmp_path, "--chapter", "1")
    pdf = next((tmp_path / "out").glob("*ch1-first-chapter.pdf"))
    _, first, last = ex.find_range(fitz.open(master), "chapter", "1")
    e = fitz.open(pdf)
    e[1].insert_text((50, 50), "tampered", fontname="helv")
    bad = tmp_path / "bad.pdf"
    e.save(bad)
    assert any("differs" in f for f in ce.compare(master, bad, first, last))
    assert any("pages" in f for f in ce.compare(master, bad, first, last + 1))


def test_part_option_writes_part_and_every_chapter(master, tmp_path):
    assert run(master, tmp_path, "--part", "9") == 0
    names = sorted(p.name for p in (tmp_path / "out").glob("*.pdf"))
    assert len(names) == 3 and any("part9-test-part" in n for n in names)
    assert all(ce.compare(master, tmp_path / "out" / n, *r) == [] for n, *r in ce.rows_for(tmp_path / "m.csv", "9"))


def test_metadata_tags_and_bookmarks_pass_the_checker(master, tmp_path):
    run(master, tmp_path, "--part", "9")
    assert cp.main(["--meta", str(tmp_path / "m.csv"), "--draft", str(tmp_path / "out")]) in (0, 1)
    rows, _ = cp.load_meta(tmp_path / "m.csv")
    for pdf in (tmp_path / "out").glob("*.pdf"):
        found = [m for m in cp.check(str(pdf), rows[pdf.name], True) if m[0] not in ("length",)]
        assert found == [], found
        d = fitz.open(pdf)
        assert d.get_toc()[0][1] == "Cover" and d.metadata["title"].startswith("Systems Design by Doing")


def test_tag_tree_has_no_element_on_a_dropped_page(master, tmp_path):
    run(master, tmp_path, "--chapter", "2")
    d = fitz.open(next((tmp_path / "out").glob("*ch2-*.pdf")))
    pages = {d.page_xref(i) for i in range(d.page_count)}
    for x in range(1, d.xref_length()):
        try:
            kind, val = d.xref_get_key(x, "Pg")
        except Exception:
            continue
        if kind == "xref":
            assert int(val.split()[0]) in pages


def test_extract_carries_no_dropped_page(master, tmp_path):
    """An index left pointing at dropped pages kept every page of the book inside each chapter file."""
    m = fitz.open(master)
    assert any("/IDTree" in m.xref_object(x) for x in range(1, m.xref_length()))
    for label in ("1", "2"):
        run(master, tmp_path, "--chapter", label)
        e = fitz.open(next((tmp_path / "out").glob(f"*ch{label}-*.pdf")))
        pages = [x for x in range(1, e.xref_length()) if e.xref_get_key(x, "Type")[1] == "/Page"]
        assert len(pages) == e.page_count
        ids = sum(e.xref_get_key(x, "IDTree")[0] == "dict" for x in range(1, e.xref_length()))
        assert ids == (label == "2"), "the chapter with the table keeps its index"


def test_tag_tree_is_out_of_the_way_while_pages_are_selected(master, tmp_path, monkeypatch):
    """PyMuPDF's own tag pruning corrupted memory in select() on the full book (crash 0xc0000005)."""
    seen, real = [], fitz.Document.select

    def select(doc, pages):
        seen.append(doc.xref_get_key(doc.pdf_catalog(), "StructTreeRoot")[0])
        return real(doc, pages)
    monkeypatch.setattr(fitz.Document, "select", select)
    run(master, tmp_path, "--chapter", "2")
    assert seen == ["null"]
    e = fitz.open(next((tmp_path / "out").glob("*ch2-*.pdf")))
    assert e.xref_get_key(e.pdf_catalog(), "StructTreeRoot")[0] == "xref", "the tags are back in the file"


def test_meta_file_keeps_other_rows_and_description_length(master, tmp_path):
    (tmp_path / "m.csv").write_text(",".join(ex.COLUMNS) + "\nold.pdf" + "," * 15 + "\n", encoding="utf-8")
    run(master, tmp_path, "--chapter", "2")
    rows, _ = cp.load_meta(tmp_path / "m.csv")
    assert "old.pdf" in rows and len(rows) == 2
    new = [r for k, r in rows.items() if k != "old.pdf"][0]
    assert 150 <= len(new["subject"]) <= 300 and "first aim" in new["subject"]


def test_check_extracts_main_and_missing_master(tmp_path, capsys):
    assert ce.main(["--part", "9", "--master", str(tmp_path / "none.pdf"), "--meta", str(tmp_path / "m.csv")]) == 1
    assert "not found" in capsys.readouterr().out


def test_describe_and_slug():
    d = ex.describe("chapter", "3", "Name", "x")
    assert 150 <= len(d) <= 300
    assert ex.slug("The CAP theorem!") == "the-cap-theorem"


BOOK = """# Part 9: Test part

*The problem.* A design can be clever and still be wrong. A second sentence.

*At the end of this part* you can test a design. More.

## Chapter 16: Load balancing

*Needs: nothing. You will meet: load balancer, round robin, `p99`. Time: about 1 hour.*

### 16.1 The problem: A fair balancer sends a failing server its full share

### 16.2 Learning goals: Compute a slow server's load and compare four algorithms
"""


def test_describes_a_chapter_and_a_part_from_the_book_text(tmp_path):
    (tmp_path / "part9.md").write_text(BOOK, encoding="utf-8")
    subject, words = ex.from_book("chapter", "16", "Load balancing", tmp_path)
    assert subject.startswith("Chapter 16 of Systems Design by Doing: Load balancing. A fair balancer sends a "
                              "failing server its full share. Compute a slow server\u2019s load")
    assert 150 <= len(subject) <= 300
    assert words == "systems design; load balancing; load balancer; round robin; p99"
    subject, words = ex.from_book("part", "9", "Test part", tmp_path)
    assert "A design can be clever and still be wrong. By the end you can test a design." in subject
    assert 150 <= len(subject) <= 300 and "Load balancing" in words
    assert ex.from_book("chapter", "16", "Another title", tmp_path) is None


def test_every_chapter_and_part_of_the_book_has_a_description():
    import re
    for path in sorted((ROOT / "book").glob("part[0-9].md")):
        for kind, label, title in re.findall(r"(?m)^##? (Part|Chapter) (F?\d+): (.*)$", path.read_text(encoding="utf-8")):
            made = ex.from_book(kind.lower(), label, title)
            assert made, f"{kind} {label}"
            assert 150 <= len(made[0]) <= 300, f"{kind} {label}: {len(made[0])} characters"
            assert not re.search(r"[*`]|\.\.\.|\d+ Systems Design", made[0]), made[0]
            assert len(made[1].split(";")) >= 3, f"{kind} {label}: {made[1]}"
