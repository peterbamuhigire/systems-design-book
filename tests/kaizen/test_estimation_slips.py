"""Recompute the corrected lines of the Appendix D.3 slip exercises."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
TEXT = (ROOT / "book" / "appendices.md").read_text(encoding="utf-8")


def test_slips_recompute():
    assert 9000 / 3600 == 2.5
    peak = 0.6 * 1_000_000 / 3600
    assert round(peak, 1) == 166.7
    assert round(peak / (1_000_000 / 86_400)) == 14
    assert 8 * (1000 // 40) == 200
    assert 2_000_000 * 500 == 1_000_000_000
    assert abs(150 * 0.020 - 3) < 1e-9 and abs(3 / 4 - 0.75) < 1e-9


def test_book_prints_them():
    section = TEXT.split("**Table D.4.**", 1)[1]
    for s in ("2.5 requests per second", "166.7", "200 requests per second",
              "1,000,000,000 bytes", "0.75 busy"):
        assert s in section, s
    assert section.count("\n| ") >= 7
