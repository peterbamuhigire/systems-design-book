"""The pass merger stamps rows, replaces repeats and refuses unknown figures."""
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_passes  # noqa: E402
import merge_passes  # noqa: E402


def row(label, n="1", open_="0"):
    return {"label": label, "pass": n, "reviewer": "r" + n, "found": "1", "open": open_, "notes": "n"}


def test_merge_stamps_orders_and_replaces(tmp_path):
    a, b = tmp_path / "a.svg", tmp_path / "b.svg"
    a.write_bytes(b"<svg>\n</svg>")
    b.write_bytes(b"x")
    files = {"Figure 1.1": a, "Figure 1.2": b}
    first = merge_passes.merge([], [row("1.2"), row("Figure 1.1", open_="2")], files, "2026-12-22")
    assert [r["label"] for r in first] == ["Figure 1.1", "Figure 1.2"]
    assert first[0]["sha256"] == check_passes.digest(a) and first[0]["date"] == "2026-12-22"
    again = merge_passes.merge(first, [row("Figure 1.1")], files, "2026-12-23")
    assert len(again) == 2 and again[0]["open"] == "0" and again[0]["date"] == "2026-12-23"


def test_unknown_figure_is_refused():
    with pytest.raises(SystemExit):
        merge_passes.merge([], [row("Figure 99.9")], {}, "2026-12-22")


def test_an_opening_picture_keeps_its_own_label(tmp_path):
    a = tmp_path / "a.svg"
    a.write_bytes(b"x")
    files = {"Opening picture 5": a}
    rows = merge_passes.merge([], [row("Opening picture 5")], files, "2026-12-22")
    assert [r["label"] for r in rows] == ["Opening picture 5"]
