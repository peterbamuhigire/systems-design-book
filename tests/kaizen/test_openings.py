"""Tests for tools/check_openings.py: sentences that open the same way in many chapters."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import check_openings  # noqa: E402


def chapter(number, text):
    return f"## Chapter {number}: Demo\n\n{text}\n\n"


def book(count, text):
    return "".join(chapter(n, text) for n in range(1, count + 1))


def test_counts_chapters_not_paragraphs():
    text = chapter(1, "The artefact here is a plan.\n\nThe artefact here is a form.")
    assert check_openings.openings(text)["the artefact here is"] == {"1"}


def test_gate_reports_an_opening_used_in_too_many_chapters():
    found = check_openings.too_common(book(13, "The artefact here is a plan."), limit=12)
    assert [(words, len(chapters)) for words, chapters in found] == [("the artefact here is", 13)]


def test_opening_at_the_limit_passes():
    assert check_openings.too_common(book(12, "The artefact here is a plan."), limit=12) == []


def test_sentence_inside_a_paragraph_is_counted():
    text = book(13, "Table 1 is filled in. Now do the same for your own system.")
    assert [words for words, _ in check_openings.too_common(text, limit=12)] == ["now do the same"]


def test_code_tables_captions_and_labels_are_ignored():
    skipped = "```\nThe same line of code\n```\n\n| The same table row | x |\n\n**Figure 1.1** The same caption here"
    assert check_openings.too_common(book(20, skipped), limit=12) == []


def test_working_labels_are_allowed():
    text = book(20, "By the end of this chapter you can:")
    assert check_openings.too_common(text, limit=12) == []


def test_run_in_label_is_dropped_but_its_sentence_is_counted():
    text = book(13, "*Limits of the lab.* The network here is only simulated today.")
    assert [words for words, _ in check_openings.too_common(text, limit=12)] == ["the network here is"]


def test_tick_boxes_and_commands_are_ignored():
    text = book(20, "- [ ] I can say why the total is wrong.\n\nRun `python -m labs.ch01.lab --seed 1`.")
    assert check_openings.too_common(text, limit=12) == []
