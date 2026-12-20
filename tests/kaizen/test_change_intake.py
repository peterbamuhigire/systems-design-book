"""SK-33: change intake (Ch 78), strangler approach (Ch 87), matrix note in Appendix A."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _chapter(n, nxt):
    text = (ROOT / "book/part8.md").read_text(encoding="utf-8")
    a = text.index(f"## Chapter {n}:")
    return text[a:text.index(f"## Chapter {nxt}:", a)]


def test_ch78_change_intake():
    ch = _chapter(78, 79)
    assert "**Change intake.**" in ch
    for kind in ("*change request*", "*enhancement*", "*Maintenance*"):
        assert kind in ch


def test_ch87_strangler():
    text = (ROOT / "book/part8.md").read_text(encoding="utf-8")
    ch = text[text.index("## Chapter 87:"):]
    assert "**Strangler approach.**" in ch


def test_appendix_matrix_note():
    text = (ROOT / "book/appendices.md").read_text(encoding="utf-8")
    assert "enhancement or maintenance" in text
