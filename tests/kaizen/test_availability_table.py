"""Recompute every cell of Table D.2 (availability and allowed downtime)."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
MIN_YEAR = 365 * 24 * 60


def table_rows():
    text = (ROOT / "book" / "appendices.md").read_text(encoding="utf-8")
    block = text.split("**Table D.2.**", 1)[1].split("\n\n", 2)[1]
    return [[c.strip() for c in r.strip("|").split("|")] for r in block.splitlines()[2:]]


def num(s):
    return float(re.search(r"[\d,]+\.?\d*", s).group().replace(",", ""))


def expected(row):
    case = row[0]
    if "series" in case:
        return 0.999 ** 3
    if "parallel" in case:
        return 1 - 0.01 ** 2
    return {"Two": 0.99, "Three": 0.999, "Four": 0.9999, "Five": 0.99999}[case.split()[0]]


def test_every_cell_recomputes():
    rows = table_rows()
    assert len(rows) == 6
    for row in rows:
        a = expected(row)
        assert abs(num(row[1]) / 100 - a) < 5e-7, row
        down = MIN_YEAR * (1 - a)
        assert abs(num(row[2]) - down) <= max(0.006 * down, 0.01), (row, down)
