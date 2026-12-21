"""Tests for tools/check_paraphrase.py (K25-08, SK-44 and SK-46)."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "check_paraphrase.py"


def run(*args):
    return subprocess.run([sys.executable, "-B", str(TOOL), *args], capture_output=True,
                          text=True, encoding="utf-8")


def test_outline_lists_first_sentences(tmp_path):
    (tmp_path / "part0.md").write_text(
        "## Chapter 1: A\n\n### 1.1 The problem: x\n\nFirst one. Second one.\n", encoding="utf-8")
    r = run("--outline", str(tmp_path))
    assert r.returncode == 0
    assert "1.1\tFirst one." in r.stdout


def test_overlap_counts_without_printing_note_text(tmp_path):
    book = tmp_path / "book"
    notes = tmp_path / "notes"
    book.mkdir()
    notes.mkdir()
    (book / "part0.md").write_text("one two three four five six seven eight nine\nunrelated words here\n",
                                   encoding="utf-8")
    (notes / "n.md").write_text("zero one two three four five six seven eight ten", encoding="utf-8")
    r = run("--overlap", str(notes), "--n", "8", str(book))
    assert r.returncode == 0
    assert "part0.md\tlines with a shared 8-word run: 1" in r.stdout
    assert "zero" not in r.stdout
