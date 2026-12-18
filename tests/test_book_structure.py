"""The exported book is consistent with itself and with the repository: every
chapter (labels F1-F10 and 1-90) has its nine numbered sections (old form) or,
once listed in tools/converted.txt, contiguous template sections, one diagram, a prerequisites line that
names only earlier chapters, and a lab that exists and takes options; titles
agree across the book, its contents and CHAPTERS.md; and every command an
answer key quotes can be run."""
import importlib.util
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"


def label_key(label):
    """Sort and compare labels: F1-F10 first (Part 0), then 1-90."""
    return (0, int(label[1:])) if label.startswith("F") else (1, int(label))


def converted():
    """Labels listed in tools/converted.txt (chapters already on the template)."""
    path = ROOT / "tools" / "converted.txt"
    if not path.exists():
        return set()
    lines = (ln.strip() for ln in path.read_text(encoding="utf-8").splitlines())
    return {ln for ln in lines if ln and not ln.startswith("#")}


def chapters():
    """{label: (title, text)} for every chapter in book/part*.md; label is 'F1' or '12'."""
    found = {}
    for path in sorted(BOOK.glob("part*.md")):
        text = path.read_text(encoding="utf-8")
        for chap in re.split(r"\n(?=## Chapter (?:F\d+|\d+):)", text)[1:]:
            m = re.match(r"## Chapter (F\d+|\d+): (.+)", chap)
            found[m.group(1)] = (m.group(2).strip(), chap)
    return {k: found[k] for k in sorted(found, key=label_key)}


def numbered():
    """The old-form chapters of Parts 1-7: those with an integer label."""
    return {int(k): v for k, v in chapters().items() if not k.startswith("F")}


# Section names of the chapter template (docs/plans/kaizen/TEMPLATE.md), in order.
TEMPLATE_NAMES = [r"the problem", r"learning goals", r"core ideas", r"worked example",
                  r"trade-offs", r"common mistakes", r"(the )?lab\b", r"exercises",
                  r"design record", r"notes for practitioners", r"summary"]


def section_problem(label, chap, template):
    """None when the chapter's sections are right for its form, else the sections found."""
    heads = re.findall(r"^### (\S+) ", chap, re.M)
    if template:      # template form: label.1 .. label.11, the fixed names in order
        names = re.findall(r"^### \S+ ([^:\n]+)", chap, re.M)
        ok = (len(heads) == len(TEMPLATE_NAMES)
              and heads == [f"{label}.{k}" for k in range(1, len(heads) + 1)]
              and all(re.match(p, n.strip(), re.I) for p, n in zip(TEMPLATE_NAMES, names)))
    else:             # old form: exactly nine
        ok = heads == [f"{label}.{k}" for k in range(1, 10)]
    return None if ok else heads


def test_every_chapter_has_nine_numbered_sections():
    done = converted()
    bad = {}
    for label, (_, chap) in chapters().items():
        problem = section_problem(label, chap, label in done or label.startswith("F"))
        if problem is not None:
            bad[label] = problem
    assert not bad


def test_titles_agree_across_book_contents_and_chapter_list():
    titles = {n: t for n, (t, _) in numbered().items()}
    listed = dict((int(n), t) for n, t in re.findall(r"^\| (\d+) \| ([^|]+?) \| \w+ \|$",
                                                       (ROOT / "CHAPTERS.md").read_text(encoding="utf-8"), re.M))
    front = (BOOK / "front.md").read_text(encoding="utf-8")
    contents = {int(n): t for n, t in re.findall(r"^\| (\d+) \| ([^|]+?) \|", front, re.M)}
    wrong = {n: (t, listed.get(n), contents.get(n)) for n, t in titles.items()
             if (listed.get(n) != t or contents.get(n) != t.replace("A*", "A\\*"))}
    assert not wrong


def test_one_diagram_and_earlier_prerequisites():
    problems = []
    for n, (_, chap) in numbered().items():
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
    for n, (_, chap) in numbered().items():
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
    for n, (_, chap) in numbered().items():
        steps = re.search(r"\*\*Steps\.\*\*(.*?)\*\*Results to expect", chap, re.S)
        for line in (steps.group(1).splitlines() if steps else []):
            if re.search(r"edit the code|add `input\(\)`|\bChange Part [A-D]\b|Remove the lock", line):
                edits.append((n, line.strip()[:80]))
    assert not edits
