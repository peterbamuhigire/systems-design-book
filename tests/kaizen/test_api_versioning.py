"""SK-22: Ch 6 covers optional fields, Sunset, contract tests and a Diagnose exercise."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_chapter_6_versioning():
    text = (ROOT / "book/part1.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 6:")
    ch = text[a:text.index("## Chapter 7:", a)]
    for term in ("Sunset", "Deprecation", "contract test", "optional fields", "SACCO"):
        assert term in ch, term
    assert "9. A SACCO member API renames" in ch


def test_answer_present():
    ans = (ROOT / "solutions/ch06_api_design/ANSWERS.md").read_text(encoding="utf-8")
    assert "Sunset" in ans and "contract test" in ans
