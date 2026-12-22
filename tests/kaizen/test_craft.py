"""Tests for tools/check_craft.py (K25-01)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import check_craft  # noqa: E402

GOOD = """# Part 9: T

## Chapter 90: Demo

### 90.1 The problem: x

Text.

The question: why?

### 90.2 Learning goals: x

- compare apples and pears;

### 90.3 Core ideas: x

apples and pears.

### 90.4 Worked example: x

1. Step.

Try it with a changed number.

### 90.5 Trade-offs: x

Choose this when a. Choose this when b.

### 90.7 The lab: x

When your result differs, expect noise in apples and pears. The lab's limits: a laptop.

### 90.8 Exercises: x

Compare apples and pears.

### 90.10 Notes: x

Skippable on a first reading.

### 90.11 Summary: x

- one
"""


def test_trade_offs_say_when_to_choose(tmp_path):
    """The option may be named first; a section that never says when still fails."""
    f = tmp_path / "part9.md"
    old = "Choose this when a. Choose this when b."
    f.write_text(GOOD.replace(old, "Fail open when a gap hurts less. Choose push when the link is idle."), encoding="utf-8")
    assert check_craft.check_template([tmp_path]) == []
    f.write_text(GOOD.replace(old, "Push is fast. Pull is cheap."), encoding="utf-8")
    assert any("when to choose" in x for x in map(str, check_craft.check_template([tmp_path])))


def test_template_clean(tmp_path):
    f = tmp_path / "part9.md"
    f.write_text(GOOD, encoding="utf-8")
    assert check_craft.check_template([tmp_path]) == []
    assert check_craft.check_goals([tmp_path]) == []


def test_template_findings(tmp_path):
    f = tmp_path / "part9.md"
    f.write_text(GOOD.replace("Skippable on a first reading.", "").replace("- one", "- 1\n- 2\n- 3\n- 4\n- 5\n- 6"), encoding="utf-8")
    out = check_craft.check_template([tmp_path])
    assert any("Skippable" in x for x in out) and any("6 lines" in x for x in out)


def test_report_mode_exits_zero():
    assert check_craft.main(["--report"]) == 0


def test_a_picture_and_its_caption_do_not_count_as_opener_text(tmp_path):
    picture = "![" + "seen " * 200 + "](x.svg)\n\n**Opening picture.** " + "caption " * 25 + "\n\n"
    text = "# Part 1: X\n\n" + picture + "word " * 200
    assert check_craft.words(text) == 3 + 2 + 25 + 200  # the hidden description is not counted
    (tmp_path / "part1.md").write_text(text + "\n\n## Chapter 1: Y\n", encoding="utf-8")
    assert not any("opener has" in x for x in map(str, check_craft.check_parts([tmp_path])))
