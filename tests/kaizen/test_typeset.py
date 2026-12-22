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
    md = "## Chapter 3: Name\n\n### 3.1 Sec\n\n**Table 3.1.** Costs\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\n![A chart of x](figures/x.svg)\n"
    out = c.convert(md)
    assert '"3.1"' in out and "kind: table" in out and 'alt: "A chart of x"' in out and "= Chapter 3: Name" in out


CAPTIONED = """## Chapter 3: Name

### 3.1 Sec

**Table 3.1.** Costs of `a [b]`. Read the last row.

| A | B |
| --- | --- |
| 1 | 2 |

![A chart of x](figures/x.svg)

**Figure 3.1.** What x does. Look at the end. Source: section 3.1.

| Plain | One |
| --- | --- |
| 1 | 2 |
"""


def test_caption_lines_become_the_captions():
    """The description is for screen readers; the reader of the page sees one caption, the book's own."""
    out = T.Converter().convert(CAPTIONED)
    assert out.count("What x does") == 2 and out.count("Look at the end") == 1   # list entry, caption
    assert out.count("A chart of x") == 1 and "Figure 3.1." not in out and "Table 3.1." not in out
    assert out.count("Read the last row") == 1 and out.count("#figure(") == 2      # the last table has no number
    assert "caption: [3.1 Sec]" not in out


def test_long_trailing_comments_move_above_the_line_they_explain():
    keep = "x = 1  # short"
    assert T.fit_code([keep], "python") == [keep]
    tight = "    expires = done_at + ttl" + " " * 30 + "# goes into the cache"
    assert T.fit_code(["a:", tight], "python")[1:] == ["    expires = done_at + ttl  # goes into the cache"]
    long = "        lag = 0.05 + rng.expovariate(1 / mean_lag_s)          # time until the replica has the payment"
    assert T.fit_code(["a:", long], "python")[1:] == ["        # time until the replica has the payment",
                                            "        lag = 0.05 + rng.expovariate(1 / mean_lag_s)"]
    quoted = 'print("a  # b' + "x" * 80 + '")'
    assert T.fit_code([quoted], "python") == [quoted] and T.fit_code([long], "text") == [long]


def test_code_excerpts_start_at_the_left_edge():
    assert T.fit_code(["        if a:", "", "            b()"], "python") == ["if a:", "", "    b()"]


def test_inline_code_stays_in_its_sentence(tmp_path):
    if not HAVE_TYPST:
        pytest.skip("typst not installed")
    fitz = pytest.importorskip("fitz")
    src = tmp_path / "x.typ"
    src.write_text(T.preamble("T", "T") + T.Converter().convert("Run `x = 1` now, and `a >= b` too."), encoding="utf-8")
    T.compile_typst(src, tmp_path / "x.pdf")
    words = fitz.open(tmp_path / "x.pdf")[0].get_text("words")
    assert max(w[3] for w in words) - min(w[3] for w in words) < 6


def test_semicolon_after_code_or_bold_is_printed(tmp_path):
    """Typst ends an expression such as #raw("x") at a semicolon and drops it."""
    if not HAVE_TYPST:
        pytest.skip("typst not installed")
    fitz = pytest.importorskip("fitz")
    src = tmp_path / "x.typ"
    src.write_text(T.preamble("T", "T") + T.Converter().convert("Use `code`; or **bold**; or *slant*; now."), encoding="utf-8")
    T.compile_typst(src, tmp_path / "x.pdf")
    assert "Use code; or bold; or slant; now." in " ".join(fitz.open(tmp_path / "x.pdf")[0].get_text().split())


def test_checklist_items_are_boxes():
    out = T.Converter().convert("Before.\n\n- [ ] one\n- [ ] two\n  more\n\n- three\n")
    assert "\\[" not in out and out.count("marker: checkbox") == 1 and "[two more]" in out and "- three" in out


def test_every_figure_line_of_the_book_becomes_a_figure():
    """Alternative text may hold square brackets, as the traceback in Figure F7.1 does."""
    import export_web as W
    lines = [(p.name, l) for p in sorted((ROOT / "book").glob("*.md"))
             for l in p.read_text(encoding="utf-8").split("\n") if l.startswith("![")]
    assert len(lines) > 130
    assert [(n, l[:60]) for n, l in lines if not T.FIGURE_RE.match(l)] == []
    assert [(n, l[:60]) for n, l in lines if n.startswith("part")
            and not (W.FIGURE_RE.match(l) or W.OPENING_RE.match(l))] == []


def test_lists_code_and_quotes():
    out = T.Converter().convert("- one\n- two\n\n1. first\n\n```python\nx = 1\n```\n\n> quoted\n")
    assert "- one\n- two" in out and "1. first" in out and "```python\nx = 1\n```" in out and "#quote" in out


def test_exercise_numbers_do_not_restart_in_each_group(tmp_path):
    """The answer keys number exercises 1 to n across the groups, so the page must too."""
    md = "*Recall*\n\n1. one\n2. two\n\n*Apply*\n\n3. three\n   more of three\n4. four\n"
    out = T.Converter().convert(md)
    assert "3. three" in out and "4. four" in out and "\n+ " not in out
    if not HAVE_TYPST:
        pytest.skip("typst not installed")
    src = tmp_path / "x.typ"
    lead = next(line for line in T.preamble("x", "x").splitlines() if line.startswith("#let lead"))
    src.write_text(lead + "\n" + out, encoding="utf-8")
    subprocess.run(["typst", "compile", str(src), str(tmp_path / "x.pdf")], check=True)
    fitz = pytest.importorskip("fitz")
    text = "".join(p.get_text() for p in fitz.open(tmp_path / "x.pdf"))
    assert [n for n in ("1.", "2.", "3.", "4.") if text.count(n) != 1] == []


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


def test_copyright_text_is_printed_under_its_own_heading():
    src = T.book_source({})
    head = src.index("= Copyright and how this book was made")
    assert head < src.index("Suggested citation") < src.index("#outline(title: [Contents]")


@pytest.mark.skipif(not HAVE_TYPST, reason="typst is not installed")
def test_running_head_never_names_the_chapter_before(tmp_path):
    fitz = pytest.importorskip("fitz")
    body = "= Chapter 1: Alpha\n\ntext\n\n#pagebreak()\n\ntext\n\n= Chapter 2: Beta\n\ntext\n\n#pagebreak()\n#pagebreak()\n\ntext\n"
    typ, pdf = tmp_path / "t.typ", tmp_path / "t.pdf"
    typ.write_text(T.preamble("T", "T") + body, encoding="utf-8")
    T.compile_typst(typ, pdf)
    pages = [p.get_text() for p in fitz.open(pdf)]
    assert "Alpha" not in pages[2] and "3" in pages[2]   # opener: page number, no running head
    assert "Beta" in pages[4]


def test_symbol_with_a_lower_letter_prints_as_a_subscript():
    assert T.inline("W = 1 + C_s²") == "W = 1 + C#sub[s]²"
    assert "#sub" not in T.inline("`C_s` and user_id and MAX_ITEMS")


def test_powers_print_raised():
    assert T.inline("1 − (1 − q)^N") == "1 − (1 − q)#super[N]"
    assert T.inline("2^10, is") == "2#super[10], is"
    assert T.inline("(e^(600/150) − 1)") == "(e#super[600/150] − 1)"
    assert "#super" not in T.inline("`2^10`")


def test_wide_table_gives_the_wordy_column_the_room():
    rows = [["S", "seconds; replicas; writes per second", "word " * 30], ["T", "none, 0 to 1; bits per second", "word " * 20]]
    widths = T.column_widths(["Symbol", "Unit", "Meaning"], rows)
    assert float(widths[0][:-2]) < 50
    unit, meaning = (float(w[:-2]) for w in widths[1:])
    assert meaning > 1.5 * unit


def test_table_that_fits_keeps_its_natural_widths():
    assert T.column_widths(["A", "B"], [["one", "two"]]) == ["auto", "auto"]


def test_column_is_never_narrower_than_its_longest_word():
    rows = [["antidisestablishmentarianism", "word " * 60, "word " * 60]]
    first = T.column_widths(["A", "B", "C"], rows)[0]
    assert float(first[:-2]) >= 28 * T.TABLE_CHAR


def test_eight_columns_leave_every_word_whole():
    head = ["ID", "Asset", "Threat (who, how)", "Likelihood", "Impact", "Control", "Owner", "Status"]
    rows = [["T1", "Member balances", "A member edits the account number in a request to read another account",
             "Medium", "High", "Check on the server that the account belongs to the signed-in member", "API lead", "Done"]]
    widths = [float(w[:-2]) for w in T.column_widths(head, rows)]
    assert sum(widths) <= T.TABLE_WIDTH + 8
    assert widths[5] > widths[4]
    assert widths[3] >= len("Likelihood") * T.TABLE_CHAR


def test_short_lead_ins_stay_with_what_follows():
    """A group heading or a line ending in a colon must not be the last line of a page."""
    out = T.Converter().convert("*Recall*\n\n1. First.\n\nThe rules are:\n\n- one\n\nA plain sentence.\n\nSee Table 1.1.\n\n| a |\n| --- |\n| b |\n")
    stuck = [ln for ln in out.splitlines() if ln.startswith("#lead[")]
    assert len(stuck) == 3
    assert "Recall" in stuck[0] and "rules are:" in stuck[1] and "See Table" in stuck[2]
    assert "sticky: true" in T.preamble("T", "T")


OPENING = "![Two people at a counter each look at a phone](../figures/part0/figure_f1_1.svg)\n\n**Opening picture.** One sale, two phones.\n"


def test_opening_picture_has_a_caption_but_no_number():
    body = T.Converter().convert(OPENING)
    assert body.count("#figure(") == 1 and 'kind: "opening"' in body and "numbering: none" in body
    assert "One sale, two phones." in body and "Opening picture" not in body


@pytest.mark.skipif(not HAVE_TYPST, reason="typst not installed")
def test_opening_picture_stays_out_of_the_list_of_figures(tmp_path):
    import fitz
    src = T.preamble("t", "t") + "#outline(title: [List], target: figure.where(kind: image))\n#pagebreak()\n" + T.Converter().convert(OPENING)
    with fitz.open(T.build("opening", src, tmp_path, False)) as doc:
        pages = [p.get_text() for p in doc]
    assert "One sale" not in pages[0] and "One sale" in pages[-1]


@pytest.mark.skipif(not HAVE_TYPST, reason="typst not installed")
def test_opening_picture_has_clear_space_above_it(tmp_path):
    """The picture must not touch the paragraph before it: at least 10 pt of white."""
    import fitz
    src = T.preamble("t", "t") + T.Converter().convert("The line above.\n\n" + OPENING)
    with fitz.open(T.build("gap", src, tmp_path, False)) as doc:
        page = next(p for p in doc if "The line above." in p.get_text())
        text = page.search_for("The line above.")[0]
        top = min(d["rect"].y0 for d in page.get_drawings() if d["rect"].y0 > text.y0)
    assert top - text.y1 >= 10


def test_copyfit_changes_one_chapter_and_then_returns_to_the_standard(monkeypatch):
    monkeypatch.setattr(T, "COPYFIT", {"4": (0.6, 0.9)})
    fitted = T.fit("4", "BODY")
    assert fitted.index("leading: 0.6em") < fitted.index("BODY") < fitted.index("leading: 0.62em")
    assert fitted.index("sink.update(0.9in)") < fitted.index("BODY") < fitted.index("sink.update(1.2in)")
    assert T.fit("5", "BODY") == "BODY"


def test_copyfit_stays_within_limits_no_reader_would_notice():
    for label, (leading, sink) in T.COPYFIT.items():
        assert 0.56 <= leading <= 0.68 and 0.6 <= sink <= 1.2, label


def test_escaped_star_inside_italics_does_not_end_them():
    """Chapter 62's Needs line has "A\\* search" inside italics; it used to print a backslash and a loose star."""
    assert T.inline("*You will meet: A\\* search. Time: 1 hour.*") == "#emph[You will meet: A\\* search. Time: 1 hour.]"
