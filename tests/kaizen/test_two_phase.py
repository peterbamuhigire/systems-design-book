"""SK-31: two-phase commit set against the saga, in Ch 88."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_ch88_two_phase():
    text = (ROOT / "book/part9.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 88:")
    ch = text[a:text.index("## Chapter 89:", a)] if "## Chapter 89:" in text else text[a:]
    assert "*Two-phase commit and the saga.*" in ch
    assert "blocked" in ch and "isolation, not durability" in ch
    assert "11. A team says its saga is as safe" in ch
    assert '12. "A payment step timed out' in ch
    ans = (ROOT / "labs/ch88_sagas/ANSWERS.md").read_text(encoding="utf-8")
    assert "12. A saga is durable but not isolated" in ans
