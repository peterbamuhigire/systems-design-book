"""SK-23: Ch 6 and Ch 87 name the SQL-over-API anti-pattern; Diagnose exercise 10 has an answer."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _chapter(part, n, nxt):
    text = (ROOT / part).read_text(encoding="utf-8")
    a = text.index(f"## Chapter {n}:")
    return text[a:text.index(f"## Chapter {nxt}:", a)]


def test_chapter_6_mistake_and_exercise():
    ch = _chapter("book/part1.md", 6, 7)
    assert "*Accepting raw queries through the API.*" in ch
    assert "10. A school-fees API lets a bank partner send" in ch
    assert '11. "Design the API' in ch


def test_chapter_87_points_to_api():
    text = (ROOT / "book/part8.md").read_text(encoding="utf-8")
    assert "A partner who queries the tables directly is another; give them an API instead (Chapter 6)" in text


def test_answer_present():
    ans = (ROOT / "solutions/ch06_api_design/ANSWERS.md").read_text(encoding="utf-8")
    assert "coupling" in ans and "\n11." in ans
