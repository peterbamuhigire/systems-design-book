"""check_figures: register, numbering, citations, hashes, totals and every option (AC-K02-04-1)."""
import csv
import hashlib
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_figures as cf  # noqa: E402

ALT = "A bar chart of throughput for three tiers showing the slowest tier sets the limit"
BOOK = ("## Chapter 1: Load\n\nSee Table 1.1 for the numbers and Figure 1.1 for the shape.\n\n"
        "**Table 1.1.** Costs\n\n| Item | Units |\n| --- | --- |\n| a | 2 |\n| b | 3 |\n| Total | 5 |\n\n"
        "**Figure 1.1.** Throughput\n\n![x](a.svg)\n")


def row(**kw):
    base = dict(label="Figure 1.1", chapter="1", section_cited="1.1", kind="diagram", title="Throughput",
                claim="c", reader_question="q", source_of_truth="s", generator="", source_file="f.txt",
                output_files="a.svg", output_sha256="x", caption="Throughput", alt_text=ALT,
                long_description="", credit="", licence="", ai_assisted="no", made_by="ann", checked_by="",
                checked_on="", signed_off_by="", signed_off_on="", status="planned", open_findings="0")
    base.update(kw)
    return base


def setup(tmp_path, rows, book=BOOK, cols=None):
    reg = tmp_path / "register.csv"
    with reg.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols or cf.COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in w.fieldnames})
    p = tmp_path / "part1.md"
    p.write_text(book, encoding="utf-8")
    return reg, p


def kinds(tmp_path, rows, book=BOOK, conv=("1",), **kw):
    reg, p = setup(tmp_path, rows, book, kw.pop("cols", None))
    found, failed = cf.run([p], reg, conv=set(conv), root=tmp_path, **kw)
    return sorted({k for _, k, _, _ in found}), failed


def test_clean_register_and_chapter_pass(tmp_path):
    k, failed = kinds(tmp_path, [row(status="specified"), row(label="Table 1.1", kind="table", title="Costs", caption="Costs", status="specified", alt_text="")])
    assert k == [] and not failed


def test_missing_column_fails(tmp_path):
    k, failed = kinds(tmp_path, [row()], cols=[c for c in cf.COLUMNS if c != "claim"])
    assert k == ["columns"] and failed


def test_duplicate_label_fails(tmp_path):
    k, failed = kinds(tmp_path, [row(), row()], register_only=True)
    assert "duplicate" in k and failed


def test_out_of_order_label_fails(tmp_path):
    k, failed = kinds(tmp_path, [row(label="Figure 1.2"), row(label="Figure 1.1")], register_only=True)
    assert "order" in k and failed


def test_required_fields_grow_with_status(tmp_path):
    k, failed = kinds(tmp_path, [row(claim="")], register_only=True)
    assert k == ["field"] and failed
    k, _ = kinds(tmp_path, [row(alt_text="", status="specified")], register_only=True)
    assert k == ["field"]
    k, _ = kinds(tmp_path, [row(output_sha256="", status="made")], register_only=True)
    assert k == ["field"]


def test_alt_text_and_word_rules(tmp_path):
    k, _ = kinds(tmp_path, [row(alt_text="A chart")], register_only=True)
    assert "alt" in k
    k, _ = kinds(tmp_path, [row(title="Color use")], register_only=True)
    assert "words" in k
    k, _ = kinds(tmp_path, [row(caption="Click here for the picture")], register_only=True)
    assert "words" in k


def test_uncited_late_and_unnumbered_captions(tmp_path):
    book = BOOK.replace("See Table 1.1 for the numbers and Figure 1.1 for the shape.", "Nothing cited.")
    k, failed = kinds(tmp_path, [], book)
    assert "uncited" in k and failed
    late = "## Chapter 1: A\n\n**Figure 1.1.** T\n\n![x](a.svg)\n\nAs Figure 1.1 shows.\n"
    k, _ = kinds(tmp_path, [], late)
    assert "uncited" in k
    k, _ = kinds(tmp_path, [], "## Chapter 1: A\n\nText.\n\n| a | b |\n| - | - |\n| 1 | 2 |\n\n![x](a.svg)\n")
    assert k == ["unnumbered"]


def test_only_converted_chapters_gate_text_findings(tmp_path):
    book = BOOK.replace("| Total | 5 |", "| Total | 6 |")
    k, failed = kinds(tmp_path, [], book, conv=("1",))
    assert k == ["total"] and failed
    k, failed = kinds(tmp_path, [], book, conv=())
    assert k == ["total"] and not failed


def test_caption_order_in_text(tmp_path):
    book = "## Chapter 1: A\n\nSee Figure 1.2 and Figure 1.1.\n\n**Figure 1.2.** B\n\n![x](a.svg)\n\n**Figure 1.1.** A\n\n![x](a.svg)\n"
    k, failed = kinds(tmp_path, [], book)
    assert "order" in k and failed


def test_made_row_needs_caption_and_citation_in_chapter(tmp_path):
    k, failed = kinds(tmp_path, [row(label="Figure 1.1", status="made", caption="Other"), row(label="Figure 1.2", status="made")], BOOK.replace("**Figure 1.1.**", "**Figure 1.3.**"))
    assert "unnumbered" in k
    assert failed


def test_chart_hash_rebuilt(tmp_path):
    (tmp_path / "gen.py").write_text("open('out.txt','w').write('data')", encoding="utf-8")
    good = hashlib.sha256(b"data").hexdigest()
    r = row(kind="chart", generator="python gen.py", output_files="out.txt", output_sha256=good, status="made")
    k, _ = kinds(tmp_path, [r])
    assert "hash" not in k
    k, failed = kinds(tmp_path, [dict(r, output_sha256="0" * 64)])
    assert "hash" in k and failed
    k, _ = kinds(tmp_path, [dict(r, generator="curl http://x")])
    assert "hash" in k
    k, _ = kinds(tmp_path, [dict(r, output_sha256="0" * 64)], register_only=True)
    assert "hash" not in k


def test_option_chapter_and_kind(tmp_path):
    rows = [row(claim=""), row(label="Figure 2.1", chapter="2", claim=""), row(label="Table 1.1", kind="table", claim="")]
    reg, p = setup(tmp_path, rows)
    found, _ = cf.run([p], reg, chapter_spec="2", register_only=True)
    assert {w for w, *_ in found} == {"Figure 2.1"}
    found, _ = cf.run([p], reg, kind="table", register_only=True)
    assert {w for w, *_ in found} == {"Table 1.1"}


def test_option_checked_and_signed(tmp_path):
    r = row(status="made")
    k, failed = kinds(tmp_path, [r], register_only=True, checked=True)
    assert "checked" in k and failed
    ok = dict(r, status="checked", checked_by="bob", checked_on="2026-12-18")
    k, _ = kinds(tmp_path, [ok], register_only=True, checked=True)
    assert "checked" not in k
    k, _ = kinds(tmp_path, [ok], register_only=True, signed=True)
    assert "checked" in k
    k, _ = kinds(tmp_path, [dict(ok, checked_by="ann")], register_only=True, checked=True)
    assert "checked" in k
    k, _ = kinds(tmp_path, [dict(ok, status="signed off", signed_off_by="owner", signed_off_on="2026-12-19")], register_only=True, signed=True)
    assert "checked" not in k


def test_cli_draft_exit_codes_and_bad_range(tmp_path):
    reg, p = setup(tmp_path, [row(claim="")])
    cmd = [sys.executable, "-B", str(ROOT / "tools/check_figures.py"), "--register", str(reg), "--register-only", str(p)]
    assert subprocess.run(cmd, capture_output=True).returncode == 1
    assert subprocess.run(cmd + ["--draft"], capture_output=True).returncode == 0
    assert subprocess.run(cmd + ["--chapter", "x"], capture_output=True).returncode == 2


def test_current_draft_passes():
    r = subprocess.run([sys.executable, "-B", str(ROOT / "tools/check_figures.py")], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_pedagogy_option_reports_caption_axis_and_colour(tmp_path):
    chart = row(kind="chart", status="made", caption="Latency", alt_text=ALT + " in red and green",
                title="Latency of one tier")
    k, failed = kinds(tmp_path, [chart], pedagogy=True)
    assert {"caption", "axis", "colour"} <= set(k)
    assert not failed  # report only: the finding never gates
    good = row(kind="chart", status="made", title="Latency of one tier",
               caption="Latency. Look at the tail.", alt_text="Line chart: the x axis shows workers, the y axis shows "
               "p99 latency in ms; solid and dashed lines are labelled")
    book = BOOK.replace("**Figure 1.1.** Throughput", "**Figure 1.1.** Throughput rises. Look at the knee.")
    k, _ = kinds(tmp_path, [good], book, pedagogy=True)
    assert not {"caption", "axis", "colour"} & set(k)
    k, _ = kinds(tmp_path, [good], BOOK)
    assert "caption" not in k  # off unless asked


def test_sentence_that_opens_with_a_label_is_a_citation(tmp_path):
    book = BOOK.replace("**Figure 1.1.**", "Figure 1.1 shows the shape in one view.\n\n**Figure 1.1.**")
    assert book != BOOK
    k, _ = kinds(tmp_path, [row(status="made", alt_text=ALT)], book)
    assert not {"duplicate", "uncited"} & set(k)


OPENER = "**Opening picture.** Two phones and one unfinished sale."
OPEN_BOOK = BOOK.replace("## Chapter 1: Load\n", "## Chapter 1: Load\n\n![x](../figures/illustrations/out/1.svg)\n\n" + OPENER + "\n")


def opener(**kw):
    return row(**{**dict(label="Opening picture 1", kind="illustration", status="made", section_cited="1.1"), **kw})


BASE = [row(status="specified"), row(label="Table 1.1", kind="table", title="Costs", caption="Costs", status="specified", alt_text="")]


def test_opening_picture_needs_no_number_or_citation(tmp_path):
    k, failed = kinds(tmp_path, [opener(), *BASE], book=OPEN_BOOK)
    assert k == [] and not failed


def test_opening_picture_missing_from_its_chapter_fails(tmp_path):
    k, failed = kinds(tmp_path, [opener(), *BASE])
    assert "unnumbered" in k and failed


def test_opening_picture_twice_in_a_chapter_fails(tmp_path):
    k, _ = kinds(tmp_path, [opener(), *BASE], book=OPEN_BOOK + "\n" + OPENER + "\n")
    assert "duplicate" in k


def test_opening_picture_label_must_match_its_chapter(tmp_path):
    k, failed = kinds(tmp_path, [opener(label="Opening picture 2")], register_only=True)
    assert k == ["field"] and failed


def test_part_opening_picture_is_a_valid_label(tmp_path):
    k, failed = kinds(tmp_path, [opener(label="Opening picture Part 4", chapter="Part 4")], register_only=True)
    assert k == [] and not failed


def test_opening_picture_is_rebuilt_and_its_hash_compared(tmp_path):
    (tmp_path / "gen.py").write_text("open('1.svg', 'w').write('new')", encoding="utf-8")
    k, failed = kinds(tmp_path, [opener(generator="python gen.py", output_files="1.svg", output_sha256="0" * 64)], register_only=False, book=OPEN_BOOK)
    assert "hash" in k and failed


SVG = '<svg width="432"><path d="M1.25 2L3 4.1Z" fill="#00A1FF"/><text x="9.5">0.5 s</text></svg>'


def test_a_rebuild_may_differ_only_by_the_last_decimal_of_a_coordinate():
    same = cf.same_drawing
    assert same(SVG, SVG)
    assert same(SVG, SVG.replace("1.25", "1.26").replace("9.5", "9.51"))     # another machine rounds a tie the other way
    assert same(SVG, SVG.replace("4.1Z", "4Z"))
    assert not same(SVG, SVG.replace("1.25", "1.28"))                         # a real move
    assert not same(SVG, SVG.replace("L3 ", "L4 "))                           # whole numbers must agree
    assert not same(SVG, SVG.replace("0.5 s", "0.6 s"))                       # words are compared exactly
    assert not same(SVG, SVG.replace("#00A1FF", "#00A2FF"))                   # so are colours
    assert not same(SVG, SVG.replace("L3", "M3"))
    assert not same(SVG, SVG.replace("L3 4.1", "L3 4.1 5 6"))


def test_a_rebuild_within_rounding_passes_and_leaves_the_stored_file(tmp_path):
    (tmp_path / "gen.py").write_text("open('a.svg','w').write(%r)" % SVG.replace("1.25", "1.26"), encoding="utf-8")
    good = hashlib.sha256(SVG.encode()).hexdigest()
    r = row(kind="chart", generator="python gen.py", source_file="gen.py", output_sha256=good, status="made")
    (tmp_path / "a.svg").write_bytes(SVG.encode())
    k, _ = kinds(tmp_path, [r])
    assert "hash" not in k and (tmp_path / "a.svg").read_bytes() == SVG.encode()
    (tmp_path / "a.svg").write_bytes(SVG.replace("1.25", "1.24").encode())    # the stored file itself must match its hash
    k, failed = kinds(tmp_path, [r])
    assert "hash" in k and failed


OUTLINE = '<svg><path d="M0 0l10 0 10 .1 0 20-20 0z" fill="#aabbcc"/></svg>'


def test_an_illustration_outline_may_keep_different_points_of_the_same_edge():
    thinned = OUTLINE.replace("l10 0 10 .1", "l20 .1")
    assert cf.same_drawing(OUTLINE, thinned, outlines=True)
    assert not cf.same_drawing(OUTLINE, thinned)                                                    # charts stay strict
    assert not cf.same_drawing(OUTLINE, OUTLINE.replace("l10 0 10 .1", "l10 2 10-1.9"), outlines=True)    # an edge moved
    assert not cf.same_drawing(OUTLINE, OUTLINE.replace("l10 0 10 .1 0 20", "l10 0 10 .1"), outlines=True)  # a corner lost
    assert not cf.same_drawing(OUTLINE, OUTLINE.replace("aabbcc", "aabbcd"), outlines=True)
    assert not cf.same_drawing(OUTLINE, OUTLINE.replace("z", "zM50 50l5 0 0 5z"), outlines=True)      # a shape added


def test_only_an_illustration_may_keep_different_points(tmp_path):
    new = OUTLINE.replace("l10 0 10 .1", "l20 .1")
    (tmp_path / "gen.py").write_text("open('a.svg','w').write(%r)" % new, encoding="utf-8")
    good = hashlib.sha256(OUTLINE.encode()).hexdigest()
    for kind, passes in (("illustration", True), ("chart", False)):
        (tmp_path / "a.svg").write_bytes(OUTLINE.encode())
        r = row(kind=kind, generator="python gen.py", source_file="gen.py", output_sha256=good, status="made")
        k, _ = kinds(tmp_path, [r])
        assert ("hash" not in k) == passes, kind
