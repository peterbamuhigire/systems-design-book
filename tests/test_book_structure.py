"""The exported book is consistent with itself and with the repository: every
chapter has its nine numbered sections, one diagram, a prerequisites line that
names only earlier chapters, and a lab that exists and takes options; titles
agree across the book, its contents and CHAPTERS.md; and every command an
answer key quotes can be run."""
import importlib.util
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"


def chapters():
    out = {}
    for path in sorted(BOOK.glob("part*.md")):
        text = path.read_text(encoding="utf-8")
        for chap in re.split(r"\n(?=## Chapter \d+:)", text)[1:]:
            m = re.match(r"## Chapter (\d+): (.+)", chap)
            out[int(m.group(1))] = (m.group(2).strip(), chap)
    return out


def test_every_chapter_has_nine_numbered_sections():
    bad = {}
    for n, (_, chap) in chapters().items():
        heads = re.findall(r"^### (\S+) ", chap, re.M)
        if heads != [f"{n}.{k}" for k in range(1, 10)]:
            bad[n] = heads
    assert not bad


def test_titles_agree_across_book_contents_and_chapter_list():
    titles = {n: t for n, (t, _) in chapters().items()}
    listed = dict((int(n), t) for n, t in re.findall(r"^\| (\d+) \| ([^|]+?) \| \w+ \|$",
                                                       (ROOT / "CHAPTERS.md").read_text(encoding="utf-8"), re.M))
    front = (BOOK / "front.md").read_text(encoding="utf-8")
    contents = {int(n): t for n, t in re.findall(r"^\| (\d+) \| ([^|]+?) \|", front, re.M)}
    wrong = {n: (t, listed.get(n), contents.get(n)) for n, t in titles.items()
             if (listed.get(n) != t or contents.get(n) != t.replace("A*", "A\\*"))}
    assert not wrong


def test_one_diagram_and_earlier_prerequisites():
    problems = []
    for n, (_, chap) in chapters().items():
        if chap.count("*Diagram:") != 1:
            problems.append((n, "diagrams", chap.count("*Diagram:")))
        needs = re.search(r"^\*Needs: (.+?)\*\s*$", chap, re.M)
        if not needs:
            problems.append((n, "no Needs line"))
            continue
        earlier = [int(x) for x in re.findall(r"\b(\d+)\b", needs.group(1).split("Time")[0])]
        if any(x >= n for x in earlier):
            problems.append((n, "needs a later chapter", needs.group(1)))
    assert not problems


def test_every_chapter_names_a_lab_that_exists_and_takes_options():
    problems = []
    for n, (_, chap) in chapters().items():
        paths = re.findall(r"`(labs/[^`]+\.py)`", chap)
        if not paths:
            problems.append((n, "no lab path"))
        for p in paths:
            f = ROOT / p
            if not f.exists():
                problems.append((n, "missing", p))
            elif "add_argument" not in f.read_text(encoding="utf-8") and f.parent.name.startswith("ch"):
                problems.append((n, "no options", p))
    assert not problems


def test_answer_key_commands_exist():
    missing = []
    for f in sorted((ROOT / "solutions").glob("ch*/ANSWERS.md")):
        for mod in re.findall(r"`python -m ([\w.]+)", f.read_text(encoding="utf-8")):
            if importlib.util.find_spec(mod) is None:
                missing.append((f.parent.name, mod))
    assert not missing


def test_no_lab_step_asks_the_reader_to_edit_code():
    """Steps that need a code change are lab options, so their answers come from a run."""
    edits = []
    for n, (_, chap) in chapters().items():
        steps = re.search(r"\*\*Steps\.\*\*(.*?)\*\*Results to expect", chap, re.S)
        for line in (steps.group(1).splitlines() if steps else []):
            if re.search(r"edit the code|add `input\(\)`|\bChange Part [A-D]\b|Remove the lock", line):
                edits.append((n, line.strip()[:80]))
    assert not edits
