"""Design faults that must never reach a finished page."""
import pathlib
import shutil
import sys

import pytest

fitz = pytest.importorskip("fitz", reason="PyMuPDF is needed")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "figures")]
import check_house_style as H  # noqa: E402
import typeset as T  # noqa: E402

FIVE = "\n\n".join(f"Line {i} of the page." for i in range(1, 7))

needs_typst = pytest.mark.skipif(shutil.which("typst") is None, reason="typst not installed")


def pdf(tmp_path, markdown):
    """Page 1 stands for the cover; the text under test starts on page 2."""
    src, out = tmp_path / "x.typ", tmp_path / "x.pdf"
    src.write_text(T.preamble("T", "T") + "Cover\n#pagebreak()\n" + T.Converter().convert(markdown), encoding="utf-8")
    T.compile_typst(src, out)
    return out


def rules(path):
    return {r for _, r, _ in H.check(path)}


@needs_typst
def test_clean_page_passes(tmp_path):
    assert H.check(pdf(tmp_path, FIVE)) == []


@needs_typst
def test_apostrophe_after_a_digit_is_curly(tmp_path):
    out = pdf(tmp_path, FIVE + "\n\nT2 reads T1's write, and `c2`'s retry follows.")
    assert "quote" not in rules(out)
    text = fitz.open(out)[1].get_text()
    assert "T1\u2019s" in text and "\u2019s retry" in text


@needs_typst
def test_table_figures_have_equal_widths(tmp_path):
    out = pdf(tmp_path, FIVE + "\n\n| Item | Cost |\n|---|---|\n| One | 1111 |\n| Two | 8888 |\n")
    spans = [s for b in fitz.open(out)[1].get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
    width = {s["text"].strip(): s["bbox"][2] - s["bbox"][0] for s in spans if s["text"].strip() in ("1111", "8888")}
    assert width["1111"] == pytest.approx(width["8888"], abs=0.05)


@needs_typst
def test_greek_letters_use_the_named_fallback(tmp_path):
    assert '"Libertinus Serif"' in T.preamble("T", "T")
    assert "font" not in rules(pdf(tmp_path, FIVE + "\n\nUtilisation is \u03c1 and rate is \u03bb."))


def test_straight_quote_and_short_page_are_found(tmp_path):
    doc = fitz.open()
    doc.new_page(width=432, height=648)
    doc.new_page(width=432, height=648).insert_text((80, 100), "Parent's phone")
    path = tmp_path / "bad.pdf"
    doc.save(path)
    assert {"quote", "short", "font"} <= rules(path)


def test_figure_text_gets_curly_quotes_but_code_does_not():
    import draw
    assert draw.curly("Parent's phone") == "Parent\u2019s phone"
    assert draw.curly('say "yes" now') == "say \u201cyes\u201d now"


def test_blank_page_is_found(tmp_path):
    doc = fitz.open()
    doc.new_page(width=432, height=648)
    doc.new_page(width=432, height=648).insert_text((80, 40), "running head")
    path = tmp_path / "blank.pdf"
    doc.save(path)
    assert "short" in rules(path)


def test_a_title_page_after_a_picture_cover_may_be_sparse(tmp_path):
    def book(name, cover_text):
        doc = fitz.open()
        cover = doc.new_page(width=432, height=648)
        if cover_text:
            cover.insert_text((80, 100), cover_text)
        else:
            cover.insert_image(cover.rect, pixmap=fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 4, 4)))
        doc.new_page(width=432, height=648).insert_text((80, 100), "Systems Design by Doing")
        doc.new_page(width=432, height=648).insert_text((80, 100), "A stranded line")
        doc.save(tmp_path / name)
        return [(n, r) for n, r, _ in H.check(tmp_path / name)]
    picture = book("picture.pdf", "")
    assert (2, "short") not in picture and (3, "short") in picture
    assert (2, "font") in picture  # every other rule still holds on the title page
    assert (2, "short") in book("lettered.pdf", "Title")
