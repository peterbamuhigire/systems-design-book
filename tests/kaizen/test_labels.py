"""Tools and the structure test accept Part 0 (F1-F10), Part 8 and Part 9 (AC-K02-01-1)."""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))

import test_book_structure as st  # noqa: E402
import export_web  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]

OLD = "\n".join(["## Chapter 5: T", *[f"### 5.{k} Name" for k in range(1, 10)]])
NAMES = ["The problem", "Learning goals", "Core ideas", "Worked example", "Trade-offs",
         "Common mistakes", "The lab", "Exercises", "Design record", "Notes for practitioners", "Summary"]
TEMPLATE = "\n".join(["## Chapter F3: T", *[f"### F3.{k} {n}: a point" for k, n in enumerate(NAMES, 1)]])
GAP = "\n".join(["## Chapter F3: T", "### F3.1 A", "### F3.3 B"])


def test_label_order_puts_part_zero_first():
    assert sorted(["10", "F2", "2", "F10"], key=st.label_key) == ["F2", "F10", "2", "10"]


def test_old_form_needs_nine_sections():
    assert st.section_problem("5", OLD, template=False) is None
    assert st.section_problem("5", OLD.rsplit("\n", 1)[0], template=False) is not None


def test_template_form_accepts_contiguous_sections_only():
    assert st.section_problem("F3", TEMPLATE, template=True) is None
    assert st.section_problem("F3", GAP, template=True) is not None
    assert st.section_problem("F3", "## Chapter F3: T", template=True) is not None


def test_a_label_f_chapter_is_read_from_a_part_file(tmp_path, monkeypatch):
    (tmp_path / "part0.md").write_text("# Part 0: Start\n\nIntro.\n\n" + TEMPLATE + "\n", encoding="utf-8")
    monkeypatch.setattr(st, "BOOK", tmp_path)
    found = st.chapters()
    assert list(found) == ["F3"] and found["F3"][0] == "T"
    assert st.numbered() == {}


def test_export_reads_parts_0_to_9_that_exist(tmp_path, monkeypatch):
    for n in (0, 1, 8, 9):
        (tmp_path / f"part{n}.md").write_text(f"# Part {n}: Name\n\nIntro.\n\n## Chapter F1: A\nx\n\n## Chapter {77 + n}: B\ny\n",
                                              encoding="utf-8")
    monkeypatch.setattr(export_web, "BOOK", tmp_path)
    assert [p for p, _ in export_web.part_files()] == [0, 1, 8, 9]
    chapters = export_web.book_chapters()
    assert sorted(chapters, key=export_web.label_key) == ["F1", "77", "78", "85", "86"]
    assert [n for n, _, _ in export_web.part_intros()] == [0, 1, 8, 9]


def test_export_links_and_needs_know_f_chapters():
    known = {"F1", "F2", "F3", "6", "7"}
    line = "See Chapter F2, then Chapters F3, 6 and 7. Chapter F9 is not known; Chapter F2 again."
    assert export_web.link_chapters(line, "F1", set(), known) == (
        "See [Chapter F2](ch:F2), then Chapters [F3](ch:F3), [6](ch:6) and [7](ch:7). "
        "Chapter F9 is not known; Chapter F2 again.")
    assert export_web.needs("*Needs: Chapter F3 (bytes); Chapters 4 to 6. Time: x*") == ["F3", "4", "5", "6"]


def test_every_chapter_of_the_book_is_exported():
    assert set(export_web.book_chapters()) == set(export_web.manifest()) == set(export_web.meta())
    assert len(export_web.manifest()) == 100


def test_check_book_reads_f_chapters_and_prints_relative_paths(tmp_path):
    part = ROOT / "book" / "part1.md"
    r = subprocess.run([sys.executable, "-B", "tools/check_book.py", str(part)], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout
    assert "== book/part1.md" in r.stdout


def test_check_book_accepts_front_back_glossary_and_appendices(tmp_path):
    files = []
    for name in ("front.md", "back.md", "glossary.md", "appendix-a.md"):
        f = tmp_path / name
        f.write_text("# Title\n\nWords with `--not-a-lab-option` nowhere near a lab.\n\n## Chapter F1: X\nBody.\n", encoding="utf-8")
        files.append(str(f))
    r = subprocess.run([sys.executable, "-B", "tools/check_book.py", *files], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout
    assert r.stdout.count("code blocks: 0 exact") == 4


def test_every_captioned_table_and_figure_is_registered():
    """A reader's table or figure that is not in the register is checked by nobody."""
    import csv
    import pathlib
    import re
    root = pathlib.Path(__file__).resolve().parents[2]
    with open(root / "figures/register.csv", encoding="utf-8", newline="") as f:
        known = {r["label"] for r in csv.DictReader(f)}
    book = "\n".join(p.read_text(encoding="utf-8") for p in sorted((root / "book").glob("*.md")))
    shown = re.findall(r"^\*\*((?:Table|Figure) [A-Z]?\d*\.\d+)\.\*\*", book, re.M)
    assert len(shown) > 400
    assert sorted(set(shown) - known) == []
