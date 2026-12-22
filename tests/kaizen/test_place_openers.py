"""place_openers: put each finished opening picture in the book and in the register."""
import csv
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_figures as cf  # noqa: E402
import export_web  # noqa: E402
import place_openers as po  # noqa: E402

ALT = "A woman and an older shopkeeper stand at a counter and each looks at a phone."
SVG = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1000"><title>Two phones</title><desc>{ALT}</desc></svg>\n'
PART = ("# Part 0: Foundations\n\nThis part is for new readers.\n\n*The problem.* Words.\n\n"
        "## Chapter F1: What a system is\n\n*Needs: nothing.*\n\n### F1.1 The problem: A payment fails\n\nText.\n")


@pytest.fixture
def book(tmp_path):
    for d in ("book", "figures/illustrations/scenes", "figures/illustrations/out"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "book/part0.md").write_text(PART, encoding="utf-8")
    (tmp_path / "figures/illustrations/SCENES.md").write_text(
        "# Scenes\n\nF1 | A shop scene | the phones | two people\nPart 0 | A learner | a shape | one learner\n", encoding="utf-8")
    with open(tmp_path / "figures/register.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cf.COLUMNS)
        w.writeheader()
        w.writerow({"label": "Figure F1.1", "chapter": "F1", "kind": "diagram"})
    return tmp_path


def draw(root, name, caption="One sale, two phones."):
    (root / f"figures/illustrations/scenes/{name}.py").write_text(f"CAPTION = {caption!r}\n", encoding="utf-8")
    (root / f"figures/illustrations/out/{name}.svg").write_text(SVG, encoding="utf-8")


def register(root):
    with open(root / "figures/register.csv", encoding="utf-8", newline="") as f:
        return {r["label"]: r for r in csv.DictReader(f)}


def text(root):
    return (root / "book/part0.md").read_text(encoding="utf-8")


def test_chapter_picture_goes_between_the_needs_line_and_the_problem(book):
    draw(book, "f1")
    po.main([], book)
    assert (f"*Needs: nothing.*\n\n![{ALT}](../figures/illustrations/out/f1.svg)\n\n"
            "**Opening picture.** One sale, two phones.\n\n### F1.1") in text(book)


def test_part_picture_goes_before_the_part_problem(book):
    draw(book, "part0")
    po.main([], book)
    assert ("new readers.\n\n![" + ALT + "](../figures/illustrations/out/part0.svg)\n\n"
            "**Opening picture.** One sale, two phones.\n\n*The problem.*") in text(book)


def test_register_row_records_the_picture(book):
    draw(book, "f1")
    po.main([], book)
    rows = register(book)
    r = rows["Opening picture F1"]
    assert list(rows) == ["Opening picture F1", "Figure F1.1"]
    assert (r["chapter"], r["kind"], r["status"], r["ai_assisted"], r["alt_text"], r["title"]) == ("F1", "illustration", "made", "yes", ALT, "Two phones")
    assert r["generator"] == "python figures/illustrations/scenes/f1.py" and r["licence"] == "CC BY 4.0"
    assert [m for k, m in cf.row_findings(r, [], {})] == []


def test_second_run_changes_nothing(book):
    draw(book, "f1")
    po.main([], book)
    before = text(book), register(book)
    assert po.main(["--check"], book) == 0
    po.main([], book)
    assert (text(book), register(book)) == before


def test_new_caption_replaces_the_old_one_and_clears_the_check(book):
    draw(book, "f1")
    po.main([], book)
    p = book / "figures/register.csv"
    p.write_bytes(p.read_bytes().replace(b"made,", b"checked,"))
    draw(book, "f1", "A new caption.")
    assert po.main(["--check"], book) == 1
    po.main([], book)
    assert text(book).count("**Opening picture.**") == 1 and "A new caption." in text(book)
    assert register(book)["Opening picture F1"]["status"] == "made"


def test_scenes_not_drawn_are_named_only_when_all_are_required(book, capsys):
    draw(book, "f1")
    po.main([], book)
    assert po.main(["--check"], book) == 0
    assert po.main(["--check", "--all"], book) == 1
    assert "part0" in capsys.readouterr().out


def test_web_export_copies_an_opening_picture():
    line = f"![{ALT}](../figures/illustrations/out/f1.svg)"
    alt, name, source = export_web.web_figure("F1", line)
    assert (alt, name) == (ALT, "chf01-opening.svg") and source.as_posix().endswith("figures/illustrations/out/f1.svg")
