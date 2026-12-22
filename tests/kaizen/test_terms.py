"""check_terms gates converted chapters against the glossary (AC-K02-03-1)."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_terms  # noqa: E402

PART = ("## Chapter 1: Load\n\n**Contention (sigma).** Work done one at a time.\n\n"
        "- **Queue**: waiting work.\n\n**Example.** Not a term.\n\n"
        "## Chapter 2: More\n\nA queue grows. **Throughput** is work per second.\n\n**Throughput** is work per second.\n")


def setup(tmp_path, glossary, part=PART):
    p = tmp_path / "part1.md"
    p.write_text(part, encoding="utf-8")
    g = tmp_path / "glossary.md"
    if glossary is not None:
        g.write_text(glossary, encoding="utf-8")
    return p, g


def kinds(tmp_path, glossary, conv, **kw):
    p, g = setup(tmp_path, glossary)
    rows, failed = check_terms.run([p], conv=set(conv), glossary=g, **kw)
    return sorted((l, k) for l, _, f, _ in rows for _, k, _ in f), failed


def test_complete_glossary_passes(tmp_path):
    g = "**Contention** - x\n**Queue** - x\n**Throughput** - x\n"
    found, failed = kinds(tmp_path, g, {"1", "2"}, gate=True)
    assert [k for _, k in found if k != "early"] == [] and not failed


def test_term_missing_from_glossary_fails_converted_only(tmp_path):
    g = "**Contention** - x\n**Throughput** - x\n"
    found, failed = kinds(tmp_path, g, {"1"}, gate=True)
    assert ("1", "missing") in found and failed
    found, failed = kinds(tmp_path, g, set(), gate=True)
    assert ("1", "missing") in found and not failed


def test_glossary_term_defined_nowhere_fails(tmp_path):
    g = "**Contention** - x\n**Queue** - x\n**Throughput** - x\n**Sharding** - x\n"
    found, failed = kinds(tmp_path, g, {"1", "2"}, gate=True)
    assert ("glossary", "unused") in found and failed


def test_term_used_before_defined_is_reported_not_failed(tmp_path):
    part = "## Chapter 1: A\n\nA queue grows.\n\n## Chapter 2: B\n\n**Queue**: waiting work.\n"
    p, g = setup(tmp_path, "**Queue** - x\n", part)
    rows, failed = check_terms.run([p], conv={"2"}, glossary=g, gate=True)
    assert [k for _, _, f, _ in rows for _, k, _ in f] == ["early"] and not failed


def test_chapter_range_and_bad_range(tmp_path):
    g = "**Contention** - x\n"
    found, _ = kinds(tmp_path, g, {"1"}, chapter_spec="2")
    assert all(l == "2" for l, _ in found)
    p, gl = setup(tmp_path, g)
    r = subprocess.run([sys.executable, "-B", str(ROOT / "tools/check_terms.py"), "--chapter", "x", str(p)], capture_output=True)
    assert r.returncode == 2


def test_missing_glossary_fails_only_converted_chapters_with_terms(tmp_path):
    found, failed = kinds(tmp_path, None, {"1"}, gate=True)
    assert failed
    found, failed = kinds(tmp_path, None, set(), gate=True)
    assert not failed


def test_current_draft_gate_passes():
    r = subprocess.run([sys.executable, "-B", str(ROOT / "tools/check_terms.py"), "--gate"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_abbrev_first_use_must_be_expanded():
    lines = ["The Domain Name System (DNS) maps names.", "A DNS lookup is quick.",
             "A TLS handshake runs first.", "TLS (Transport Layer Security) comes later.",
             "Use the API and `XYZ` in code."]
    found = check_terms.abbrev_findings(lines)
    assert [m for _, _, m in found if "'TLS'" in m] and len(found) == 1


def test_opening_picture_caption_is_not_a_term():
    lines = ["**Opening picture.** One sale, two phones.", "", "**Queue**: waiting work."]
    assert list(check_terms.terms_in(lines)) == ["queue"]


def test_a_term_introduced_in_italics_mid_paragraph_counts_as_defined(tmp_path):
    book, gloss = tmp_path / "part1.md", tmp_path / "glossary.md"
    book.write_text("## Chapter 1: A\n\nThe app sends a *nonce*, a value used once.\n", encoding="utf-8")
    gloss.write_text("**Nonce.** A value used once.\n\n**Ghost.** In no chapter.\n", encoding="utf-8")
    rows, failed = check_terms.run([book], conv={"1"}, glossary=gloss, gate=True)
    unused = [m for _, _, fi, _ in rows for _, k, m in fi if k == "unused"]
    assert len(unused) == 1 and "ghost" in unused[0] and failed
