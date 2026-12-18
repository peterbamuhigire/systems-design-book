"""Template form is strict: fixed names in order (AC-K05-01-2); TEMPLATE.md covers the sections (AC-K05-01-1)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import test_book_structure as st  # noqa: E402
from test_labels import NAMES  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]


def chapter(names):
    return "\n".join(["## Chapter 4: T", *[f"### 4.{k} {n}: why" for k, n in enumerate(names, 1)]])


def test_template_form_accepts_the_fixed_names_in_order():
    assert st.section_problem("4", chapter(NAMES), template=True) is None
    assert st.section_problem("4", chapter(NAMES[:-1]), template=True) is not None


def test_template_form_rejects_swapped_or_renamed_sections():
    swapped = NAMES[:]
    swapped[3], swapped[4] = swapped[4], swapped[3]
    assert st.section_problem("4", chapter(swapped), template=True) is not None
    assert st.section_problem("4", chapter(["Intro"] + NAMES[1:]), template=True) is not None


def test_template_md_covers_every_plan_section():
    text = (ROOT / "docs/plans/kaizen/TEMPLATE.md").read_text(encoding="utf-8").lower()
    for need in ["needs", "you will meet", "time", "learning goals", "worked example", "trade-offs",
                 "common mistakes", "exercises", "design record", "notes for practitioners",
                 "evidence labels", "formulas", "point-stating"]:
        assert need in text, need
