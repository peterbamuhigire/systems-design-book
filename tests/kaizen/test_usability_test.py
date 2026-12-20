"""SK-34: quick usability test in Ch 86, with its source."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_ch86_usability():
    text = (ROOT / "book/part8.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 86:")
    ch = text[a:text.index("## Chapter 87:", a)]
    assert "**Quick usability test.**" in ch
    assert "about five users" in ch
    assert "Nielsen and Landauer" in ch
    assert "INTERCHI" in ch
    assert "NEEDS SOURCE" not in ch
