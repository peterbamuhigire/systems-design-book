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
