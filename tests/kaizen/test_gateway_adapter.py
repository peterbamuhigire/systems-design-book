"""SK-27: gateway adapter layer stays thin, in Ch 25."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_ch25_adapter():
    text = (ROOT / "book/part2.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 25:")
    ch = text[a:text.index("## Chapter 26:", a)]
    assert "*Adapter layer.*" in ch and "taxpayer_number" in ch
    assert "deciding who may file late is a business rule" in ch
    assert "9. The tax service renames" in ch
    assert '10. "Design the gateway' in ch
    ans = (ROOT / "solutions/ch25_api_gateway/ANSWERS.md").read_text(encoding="utf-8")
    assert "9. First flaw" in ans and "10. Put a gateway tier" in ans
