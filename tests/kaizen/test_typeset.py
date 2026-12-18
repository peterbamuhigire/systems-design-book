"""Tests for tools/typeset.py (K03-01): every option, the maths converter and the Markdown rules."""
import pathlib
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import typeset as T  # noqa: E402

HAVE_TYPST = shutil.which("typst") is not None


def run(*args):
    return subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "typeset.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)


def test_math_fraction_sqrt_text():
    assert T.latex_to_typst(r"N^{*} = \sqrt{\frac{1 - \sigma}{\kappa}}") == "N^(*) = sqrt(frac(1 - sigma, kappa))"
    assert T.latex_to_typst(r"t_{\text{drain}}") == 't_("drain")'
    assert "times" in T.latex_to_typst(r"A_1 \times A_2 \dots A_n")


def test_math_rejects_unknown_command():
    with pytest.raises(ValueError):
        T.latex_to_typst(r"\unknowncommand{x}")


def test_every_formula_in_the_book_converts():
    for f in (ROOT / "book").glob("part[0-9]*.md"):
        body, inside = [], False
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith("```latex"):
                inside, body = True, []
            elif line.startswith("```") and inside:
                inside = False
                T.latex_to_typst(" ".join(body))
            elif inside:
                body.append(line)


def test_inline_escapes_and_emphasis():
    s = T.inline("Price is $5 and **bold** and *it* and `a#b` and N\\*")
    assert "\\$5" in s and "#strong[bold]" in s and "#emph[it]" in s and '#raw("a#b")' in s and "N\\*" in s
    assert T.inline("- not a list").startswith("\\-")


def test_table_and_figure_numbering():
    c = T.Converter()
    md = "## Chapter 3: Name\n\n### 3.1 Sec\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\n![A chart of x](figures/x.svg)\n"
    out = c.convert(md)
    assert '"3.1"' in out and "kind: table" in out and 'alt: "A chart of x"' in out and "= Chapter 3: Name" in out


def test_lists_code_and_quotes():
    out = T.Converter().convert("- one\n- two\n\n1. first\n\n```python\nx = 1\n```\n\n> quoted\n")
    assert "- one\n- two" in out and "+ first" in out and "```python\nx = 1\n```" in out and "#quote" in out


def test_part_source_structure():
    parts = T.split_parts()
    src = T.part_source(1, parts)
    assert "= Part 1: Core concepts" in src and "= Chapter 1: Scalability" in src
    assert 'font: "Spectral"' in src and "6in" in src and "9in" in src
    assert src.count("#pagebreak(weak: true)") >= 11


def test_typ_only_part_chapter_book_all(tmp_path):
    for args, names in (
        (["--part", "1"], ["part1.typ"]),
        (["--chapter", "2"], ["chapter-2.typ"]),
        (["--book"], ["book.typ"]),
        (["--all"], ["book.typ", "part7.typ", "chapter-76.typ"]),
    ):
        r = run(*args, "--typ-only", "--out", str(tmp_path))
        assert r.returncode == 0, r.stderr
        for n in names:
            assert (tmp_path / "typ" / n).exists(), n


def test_unknown_part_and_chapter_fail(tmp_path):
    assert run("--part", "99", "--typ-only", "--out", str(tmp_path)).returncode != 0
    assert run("--chapter", "999", "--typ-only", "--out", str(tmp_path)).returncode != 0
    assert run("--typ-only").returncode != 0  # no target given


@pytest.mark.skipif(not HAVE_TYPST, reason="typst not installed")
def test_build_chapter_pdf_uses_committed_fonts_and_bookmarks(tmp_path):
    r = run("--chapter", "1", "--out", str(tmp_path))
    assert r.returncode == 0, r.stderr
    fitz = pytest.importorskip("fitz")
    doc = fitz.open(tmp_path / "pdf" / "chapter-1.pdf")
    assert doc.page_count >= 5
    assert any("Chapter 1" in t[1] for t in doc.get_toc())
    fonts = " ".join(f[3] for p in doc for f in p.get_fonts())
    assert "Spectral" in fonts and "PublicSans" in fonts and "JetBrainsMono" in fonts
    assert abs(doc[0].rect.width - 432) < 1 and abs(doc[0].rect.height - 648) < 1  # 6 x 9 in
