"""SK-38: what head-based sampling misses (Ch 8)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_ch08_worked_sampling_number():
    text = (ROOT / "book/part1.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 8:")
    ch = text[a:text.index("## Chapter 9:", a)]
    assert "mobile-money platform settles 2,000,000 payments" in ch
    # recompute the numbers in the paragraph
    slow = 2_000_000 * 5 // 10_000
    assert slow == 1000 and slow // 100 == 10
    assert "1,000 slow settlements" in ch and "about 10 of the 1,000" in ch
