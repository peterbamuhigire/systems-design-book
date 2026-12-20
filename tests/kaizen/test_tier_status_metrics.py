"""SK-36: entitlement by tier (Ch 82), status page (Ch 83), usage metrics (Ch 64)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _ch(part, start, end):
    t = (ROOT / part).read_text(encoding="utf-8")
    a = t.index(start)
    return t[a:t.index(end, a)]


def test_sk36():
    c82 = _ch("book/part8.md", "## Chapter 82:", "## Chapter 83:")
    for s in ("**Entitlement.**", "Table 82.2", "free tier", "Paid tier"):
        assert s in c82
    c83 = _ch("book/part8.md", "## Chapter 83:", "## Chapter 84:")
    assert "**Status page.**" in c83
    c64 = _ch("book/part6.md", "## Chapter 64:", "## Chapter 65:")
    for s in ("**Usage metrics.**", "traffic", "latency", "business use"):
        assert s in c64
    g = (ROOT / "book/glossary.md").read_text(encoding="utf-8")
    for s in ("**Entitlement.**", "**Status page.**", "**Usage metrics.**"):
        assert s in g
