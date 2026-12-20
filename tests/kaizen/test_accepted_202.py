"""SK-24: 202 Accepted with a status link or callback appears in Ch 6, 9, 61 and 88."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _chapter(part, n, nxt):
    text = (ROOT / part).read_text(encoding="utf-8")
    a = text.index(f"## Chapter {n}:")
    return text[a:text.index(f"## Chapter {nxt}:", a)]


def test_chapters_name_202():
    for part, n, nxt in [("book/part1.md", 6, 7), ("book/part1.md", 9, 10),
                         ("book/part6.md", 61, 62), ("book/part9.md", 88, 89)]:
        assert "`202 Accepted`" in _chapter(part, n, nxt), n


def test_late_callback_case():
    assert "callback" in _chapter("book/part1.md", 9, 10)
    assert "callback" in _chapter("book/part9.md", 88, 89)
