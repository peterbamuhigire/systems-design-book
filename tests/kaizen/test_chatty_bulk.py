"""SK-26: chatty versus bulk calls, with the worked sums, in Ch 2 and Ch 30."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _chapter(part, n, nxt):
    text = (ROOT / part).read_text(encoding="utf-8")
    a = text.index(f"## Chapter {n}:")
    b = text.find(f"## Chapter {nxt}:", a)
    return text[a:] if b < 0 else text[a:b]


def test_sums_are_right():
    assert 5 * (15 + 25) == 200
    assert 5 * (400 + 25) == 2125
    assert 400 + 200 == 600
    assert 4 * (400 + 30) == 1720
    assert 400 + 4 * (15 + 30) == 580


def test_ch30_text_exercise_and_answer():
    ch = _chapter("book/part3.md", 30, 31)
    assert "*Latency adds hop by hop.*" in ch
    assert "2,125 ms" in ch and "600 ms" in ch and "start with coarse services" in ch
    assert "5. The advice app calls four services itself" in ch
    ans = (ROOT / "solutions/ch30_microservices/ANSWERS.md").read_text(encoding="utf-8")
    assert "5. The app's four calls cost 4 × (400 + 30) = 1,720 ms" in ans and "580 ms" in ans


def test_ch2_points_to_ch30():
    assert "adds hop by hop" in _chapter("book/part1.md", 2, 3)
