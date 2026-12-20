"""SK-21: Ch 5 and Ch 37 name quota, rate limit and spike arrest and the atomic fix."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def chapter(path, start, end):
    text = (ROOT / path).read_text(encoding="utf-8")
    a = text.index(start)
    return text[a:text.index(end, a)]


def test_chapter_5_names_three_limits():
    ch = chapter("book/part1.md", "## Chapter 5:", "## Chapter 6:")
    for term in ("quota", "spike arrest", "atomic"):
        assert re.search(term, ch, re.I), term
    assert "national ID" in ch


def test_chapter_37_names_quota_spike_and_race():
    ch = chapter("book/part5.md", "## Chapter 37:", "## Chapter 38:")
    for term in ("quota", "spike", "atomic", "lost update"):
        assert re.search(term, ch, re.I), term
    assert "N times L" in ch
