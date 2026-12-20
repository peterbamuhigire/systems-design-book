"""SK-25: source of record in F5, Ch 7 and Ch 81, a glossary entry and a drift exercise with an answer."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _chapter(part, n, nxt):
    text = (ROOT / part).read_text(encoding="utf-8")
    a = text.index(f"## Chapter {n}:")
    return text[a:text.index(f"## Chapter {nxt}:", a)]


def test_chapters_name_source_of_record():
    assert "**Source of record.**" in _chapter("book/part0.md", "F5", "F6")
    assert "source of record" in _chapter("book/part1.md", 7, 8)


def test_glossary_entry():
    g = (ROOT / "book/glossary.md").read_text(encoding="utf-8")
    assert "**Source of record.**" in g


def test_ch81_drift_exercise_and_answer():
    ch = _chapter("book/part8.md", 81, 82)
    assert "10. A school holds each pupil" in ch
    assert "11. \"A payment call timed out" in ch
    assert "bank holds a copy" in ch and "source of record" in ch
    ans = (ROOT / "labs/ch81_money/ANSWERS.md").read_text(encoding="utf-8")
    assert "\n10. The school's ledger is the source of record" in ans
