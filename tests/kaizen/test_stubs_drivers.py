"""SK-40: stubs and drivers in Ch 84."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_ch84_stub_driver():
    text = (ROOT / "book/part8.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 84:")
    ch = text[a:text.index("## Chapter 85:", a)]
    assert "**Stub.**" in ch and "**Driver.**" in ch
    assert "sandbox" in ch and "contract test" in ch
    g = (ROOT / "book/glossary.md").read_text(encoding="utf-8")
    assert "**Stub.**" in g and "**Driver.**" in g
