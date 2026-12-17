"""check_prose gates converted chapters and only reports the rest (AC-K02-02-1)."""
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_prose  # noqa: E402

GOOD = "## Chapter 2: Latency\n\n### 2.1 The problem: why a busy server feels slow\n\nA queue grows when work arrives faster than it leaves.\n"


def book(tmp_path, body, name="part1.md"):
    p = tmp_path / name
    p.write_text(body, encoding="utf-8")
    return p


def kinds(tmp_path, body, conv=("2",)):
    rows, _ = check_prose.run([book(tmp_path, body)], conv=set(conv))
    return [k for _, _, found, _ in rows for _, k, _ in found]


def test_clean_chapter_passes(tmp_path):
    assert kinds(tmp_path, GOOD) == []


def test_heading_without_subtitle(tmp_path):
    assert kinds(tmp_path, GOOD.replace(": why a busy server feels slow", "")) == ["heading"]


def test_american_spelling_and_filler(tmp_path):
    assert sorted(kinds(tmp_path, GOOD + "\nThe behavior is robust.\n")) == ["filler", "spelling"]


def test_british_spelling_and_inline_code_are_not_flagged(tmp_path):
    assert kinds(tmp_path, GOOD + "\nThe behaviour of `color` is fine.\n") == []


def test_float_for_money_in_python_block_only(tmp_path):
    bad = GOOD + "\n```python\nprice = float(12.50)\n```\n"
    ok = GOOD + "\n```python\nprice_ugx = 1250\n```\n\n```text\nprice = 12.50\n```\n"
    assert kinds(tmp_path, bad) == ["money"]
    assert kinds(tmp_path, ok) == []


@pytest.mark.parametrize("spec,expected", [
    ("F1-F3", {"F1", "F2", "F3"}), ("1-3", {"1", "2", "3"}), ("77-79,2", {"77", "78", "79", "2"}), ("F10", {"F10"}), (None, None)])
def test_ranges(spec, expected):
    assert check_prose.parse_range(spec) == expected


def test_bad_ranges():
    for bad in ("F1-3", "x", "3-"):
        with pytest.raises(ValueError):
            check_prose.parse_range(bad)


def test_chapter_selects_and_unconverted_not_gated(tmp_path):
    body = GOOD.replace(": why a busy server feels slow", "") + "\n## Chapter 3: CAP\n\n### 3.1 Bad\n"
    p = book(tmp_path, body)
    rows, failed = check_prose.run([p], chapter_spec="3", gate=True, conv={"2"})
    assert [r[0] for r in rows] == ["3"] and not failed            # chapter 3 not converted: report only
    rows, failed = check_prose.run([p], chapter_spec="2", gate=True, conv={"2"})
    assert failed                                                  # chapter 2 converted: gated


def run_cli(*args):
    return subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "check_prose.py"), *args], cwd=ROOT,
                          capture_output=True, text=True)


def test_cli_exit_codes_and_report(tmp_path):
    assert run_cli("--gate", "--chapter", "bogus", "book").returncode == 2
    out = tmp_path / "r.md"
    r = run_cli("--report", str(out), "book")
    assert r.returncode == 0 and out.read_text(encoding="utf-8").startswith("# Prose report")
    assert run_cli("--gate", "--chapter", "1-6", "book").returncode == 0   # nothing converted yet


def test_real_wordlists_load():
    filler, american = check_prose.load_lists()
    assert "leverage" in filler and american["color"] == "colour"
