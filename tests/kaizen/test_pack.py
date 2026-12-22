"""The pack of figures and tables holds every numbered table and every drawn figure of the book."""
import csv
import pathlib
import re
import shutil
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import export_pack as pack  # noqa: E402


def test_every_captioned_table_is_found():
    text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "book").glob("*.md"))
    wanted = set(re.findall(r"(?m)^\*\*Table ([\w.]+)\.\*\*", text))
    got = [t.number for t in pack.tables()]
    assert set(got) == wanted
    assert len(got) == len(set(got))
    assert all(len(r) == len(t.rows[0]) for t in pack.tables() for r in t.rows)


def test_cells_are_plain_text():
    assert pack.text("**Peak** of `x_1` in [the lab](ch:3)") == "Peak of x_1 in the lab"


def test_every_drawn_figure_is_listed():
    with open(ROOT / "figures" / "register.csv", encoding="utf-8", newline="") as f:
        drawn = {r["label"] for r in csv.DictReader(f) if r["kind"] != "table"}
    assert {f["label"] for f in pack.figures()} == drawn


@pytest.mark.skipif(not shutil.which("typst"), reason="needs typst")
def test_pack_of_one_chapter(tmp_path):
    pytest.importorskip("fitz")
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "mine.txt").write_text("keep me", encoding="utf-8")
    pack.write(tmp_path, chapter="5")
    assert (tmp_path / "work" / "mine.txt").read_text(encoding="utf-8") == "keep me"
    names = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()}
    for n in ("index.csv", "README.txt", "all-figures.pdf", "all-tables.pdf", "tables/table_5_3.csv",
              "figures/svg/figure_5_1.svg", "figures/pdf/figure_5_1.pdf", "figures/png/figure_5_1.png"):
        assert n in names
    assert not any("figure_6" in n or "table_6" in n for n in names)
