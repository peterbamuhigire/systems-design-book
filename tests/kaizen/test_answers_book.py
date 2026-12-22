"""The answers book: one PDF with the answers to every chapter's questions."""
import pathlib
import re
import shutil
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import answers as A  # noqa: E402
import typeset as T  # noqa: E402

LABELS = [lab for _, (_, _, chs) in sorted(T.split_parts().items()) for lab, _ in chs]


@pytest.fixture(scope="module")
def source():
    return A.answers_source(T.split_parts())


def test_every_chapter_is_there_once_in_book_order_with_its_book_title(source):
    heads = re.findall(r"(?m)^== Chapter (F\d+|\d+): (.+?)(?: <toc-\d+>)?$", source)
    assert [h[0] for h in heads] == LABELS and len(LABELS) == 100
    assert heads[10] == ("1", "Scalability")


def test_all_ten_parts_open_the_answers(source):
    assert re.findall(r"(?m)^= Part (\d+): ", source) == [str(n) for n in range(10)]


def test_an_indented_paragraph_and_code_stay_inside_their_answer():
    md = "10. First line\n    goes on.\n\n    Sample: a shop.\n\n    ```sql\n    BEGIN;\n      UPDATE t;\n    ```\n\n11. Next."
    out = A.convert(T.Converter(), md)
    assert "10. First line goes on.\n" in out
    assert "\n    #lead[Sample: a shop.]\n" in out
    assert "\n    ```sql\n    BEGIN;\n      UPDATE t;\n    ```\n" in out
    assert "\n11. Next." in out


def test_an_exercise_number_that_opens_a_paragraph_is_bold():
    assert "#strong[Exercise 3:] a failure" in A.convert(T.Converter(), "Exercise 3: a failure, because it stops.")


def test_section_heads_sit_below_the_chapter(source):
    assert "\n=== Recall\n" in source and "\n== Recall\n" not in source


def test_the_answers_never_mention_their_own_files_or_the_books_drafts():
    # A heading is either one of the usual ones or an exercise label printed in the book.
    printed = {label for part in (ROOT / "book").glob("part*.md")
               for label in re.findall(r"(?m)^\*([^*\n]+)\*$", part.read_text(encoding="utf-8"))}
    for f in A.answer_files().values():
        text = f.read_text(encoding="utf-8")
        assert not re.search(r"ANSWERS\.md|book/part|first edition|as written\)|template form", text), f
        for head in re.findall(r"(?m)^## (.*)$", text):
            assert head in {"Lab steps", "Recall", "Apply", "Extend the lab", "Diagnose", "Interview question",
                            "Write your own", "Exercises"} | printed, (f, head)


def test_readers_are_sent_to_the_answers_book_not_to_a_file():
    for f in [*sorted((ROOT / "book").glob("*.md")), ROOT / "README.md"]:
        assert "/ANSWERS.md" not in f.read_text(encoding="utf-8"), f.name
    parts = "".join(f.read_text(encoding="utf-8") for f in sorted((ROOT / "book").glob("part*.md")))
    for lab in LABELS:
        assert parts.count(f"The answers are under Chapter {lab} in the free answers book, "
                           "*Systems Design by Doing: Answers to the Questions*.") == 1, lab


def test_the_cover_is_the_books_cover_marked_as_the_answers(tmp_path):
    fitz = pytest.importorskip("fitz")
    import extract as X
    doc = fitz.open()
    doc.new_page(width=X.PAGE_W, height=X.PAGE_H)
    X.add_picture_cover(doc, X.ANSWERS_MARK)
    assert doc[0].get_images() and doc[0].get_text().split() == "Answers to the Questions".split()


@pytest.mark.skipif(not shutil.which("typst"), reason="typst is not installed")
def test_the_answers_build_into_a_pdf_with_bookmarks_for_every_chapter(tmp_path):
    fitz = pytest.importorskip("fitz")
    A.main(["--out", str(tmp_path)])
    toc = fitz.open(tmp_path / "pdf" / "answers.pdf").get_toc()
    assert len([t for t in toc if t[0] == 2 and t[1].startswith("Chapter ")]) == 100
