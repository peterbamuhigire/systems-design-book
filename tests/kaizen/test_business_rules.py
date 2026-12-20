"""SK-32: business-analysis tools in Ch 77 (rules with IDs, flows, priority, quiet stakeholders)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _ch77():
    text = (ROOT / "book/part8.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 77:")
    return text[a:text.index("## Chapter 78:", a)]


def test_ch77_business_analysis():
    ch = _ch77()
    assert "*Why before what.*" in ch and "feasib" in ch
    assert "alternative flows" in ch and "exception flows" in ch
    assert "high value with low difficulty" in ch
    assert "quiet one" in ch or "has said nothing" in ch


def test_ch77_rule_table():
    ch = _ch77()
    assert "**Table 77.4.**" in ch
    for rid in ("BR-1", "BR-2", "BR-3"):
        assert f"| {rid} |" in ch
