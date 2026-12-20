"""SK-37: keep heavy reports off the live store (Ch 18)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_ch18_reporting_row():
    text = (ROOT / "book/part2.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 18:")
    ch = text[a:text.index("## Chapter 19:", a)]
    assert "Five ways a replica tier fails" in ch
    assert "*Running the monthly report on the live store.*" in ch
    assert "reporting copy" in ch and "lag" in ch
