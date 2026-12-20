"""SK-35: OAuth 2, OpenID Connect, PKCE and TLS in Ch 43."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_ch43_modern_auth():
    text = (ROOT / "book/part5.md").read_text(encoding="utf-8")
    a = text.index("## Chapter 43:")
    ch = text[a:text.index("## Chapter 44:", a)]
    for s in ("**OAuth 2.**", "**OpenID Connect.**", "**PKCE.**", "RFC 7636", "RFC 8446", "obsolete"):
        assert s in ch
    g = (ROOT / "book/glossary.md").read_text(encoding="utf-8")
    for s in ("**OAuth 2.**", "**OpenID Connect.**", "**PKCE.**"):
        assert s in g
