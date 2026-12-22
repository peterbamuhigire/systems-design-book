"""Small faults in the printed text and the release set-up that no other gate looks for."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]


def prose():
    """Yield (file, line number, line) of the book outside code fences, with inline code removed."""
    for p in sorted((ROOT / "book").glob("*.md")):
        if p.name.startswith("review-log"):     # kept beside the book, never printed
            continue
        fenced = False
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced:
                yield p.name, n, re.sub(r"`[^`]*`", "", line)


def test_command_options_are_in_code_type():
    """Typesetting turns a bare -- into a dash, so a reader would copy a wrong command."""
    assert [(f, n) for f, n, line in prose() if re.search(r"(?<![-|:])--[a-z]", line)] == []


def test_the_book_does_not_mention_its_own_source_files():
    text = (ROOT / "book" / "appendices.md").read_text(encoding="utf-8")
    assert "book/glossary.md" not in text and "This file holds" not in text


def test_library_fine_answer_matches_its_rule():
    """Common mistake in Chapter 84's key: the two days named must miss a rule that starts a day early."""
    text = (ROOT / "labs" / "ch84_testing_design" / "ANSWERS.md").read_text(encoding="utf-8")
    days = [int(d) for d in re.search(r"testing day (\d+) and day (\d+) only", text).groups()]
    assert all(200 * max(0, d - 14) == 200 * max(0, d - 13) for d in days)


def test_ci_fetches_the_history_that_dates_the_web_export():
    """export_web.py dates pages by the last commit to book/; a shallow clone gives the wrong commit."""
    assert re.search(r"actions/checkout@\S+\s+with:\s+fetch-depth: 0\b",
                     (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8"))
