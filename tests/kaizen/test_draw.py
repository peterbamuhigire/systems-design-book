"""The drawing library refuses a figure with a layout fault, and the layout checker finds one."""
import importlib.util
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "figures"))
import draw  # noqa: E402
from icons import ICONS  # noqa: E402

spec = importlib.util.spec_from_file_location("check_svg_layout", ROOT / "tools" / "check_svg_layout.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


def canvas():
    return draw.Canvas(200, "Title", "A description")


@pytest.mark.parametrize("fault", [
    lambda c: c.service(10, 10, 40, 30, "Unreasonably"),
    lambda c: c.service(10, 10, 90, 16, "two\nlines"),
    lambda c: c.text(400, 20, "runs off the page"),
    lambda c: (c.text(10, 20, "one"), c.text(12, 22, "two")),
    lambda c: c.text(10, 20, "tiny", size=8),
    lambda c: c.text(10, 20, "orange", colour=draw.ORANGE),
    lambda c: draw.Canvas(600, "t", "d"),
])
def test_layout_faults_are_refused(fault):
    with pytest.raises(draw.LayoutError):
        fault(canvas())


def test_a_good_figure_passes_the_checker(tmp_path):
    c = canvas()
    a = c.client(10, 20, 90, 44, "Phone")
    b = c.store(200, 14, 90, 56, "Fees", state="bad")
    c.request(a.right, b.left, "balance?")
    c.queue(10, 120, 150, 30, 5, 2, name="Queue")
    c.icon("shop", 330, 100)
    c.save(tmp_path / "x.svg")
    assert lint.check(tmp_path / "x.svg") == []


def test_checker_finds_small_orange_and_crossing_text(tmp_path):
    (tmp_path / "x.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 100"><rect x="0" y="0" width="60" height="40" stroke="#000"/>'
        '<text x="5" y="20" font-size="11" fill="#C25A00">much too long for the box</text></svg>', encoding="utf-8")
    assert {k for k, _ in lint.check(tmp_path / "x.svg")} == {"SMALL", "ORANGE", "CROSS"}


def test_every_icon_is_well_formed():
    c = canvas()
    for name in ICONS:
        c.icon(name, 10, 10)
    import xml.etree.ElementTree as ET
    ET.fromstring(c.svg())


def test_a_line_through_words_is_refused():
    c = draw.Canvas(60, "t", "d")
    c.line(100, 0, 100, 60)
    c.text(100, 30, "struck through", anchor="middle")
    with pytest.raises(draw.LayoutError, match="runs through"):
        c.svg()
    ok = draw.Canvas(60, "t", "d")
    ok.line(100, 0, 100, 60)
    ok.text(100, 30, "struck through", anchor="middle", clear=True)
    ok.svg()
