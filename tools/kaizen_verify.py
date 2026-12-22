"""The gate for every slice of the kaizen run (docs/plans/kaizen/RUN.md).

Usage: python -B tools/kaizen_verify.py [--full]

Default (every slice): privacy check, book-against-repository check, the book
and tooling tests, and every test under tests/kaizen/. With --full (completion
candidates): the whole test suite as well. Each step's command is printed; the
exit status is 1 if any step fails. New checkers built by the run register
themselves by adding a line to EXTRA_CHECKS below, with tests in tests/kaizen/.
"""
import glob
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable
JOBS = str(max(1, min(4, (os.cpu_count() or 2) // 2)))      # test files run side by side

# Checkers added by run tasks: (name, argument list run from the repository root).
EXTRA_CHECKS = [
    ("newly completed tasks still pass their acceptance commands", ["tools/kaizen_ac.py"]),
    ("prose gate on converted chapters", ["tools/check_prose.py", "--gate", "book"]),
    ("sentence openings shared by too many chapters", ["tools/check_openings.py", "--gate"]),
    ("term and glossary gate on converted chapters", ["tools/check_terms.py", "--gate", "book"]),
    ("figure register and numbering gate", ["tools/check_figures.py"]),
    ("figure layout", ["tools/check_svg_layout.py", "figures"]),
    ("figure passes", ["tools/check_passes.py"]),
    ("PDF metadata file", ["tools/check_pdf.py"]),
    ("craft checks gate (template, goals, parts, front)", ["tools/check_craft.py", "--gate", "book"]),
]


def steps(full):
    book = ROOT / "book"
    parts = sorted(glob.glob(str(book / "part*.md")))
    # front, back, glossary and appendices are checked too once they exist
    parts += sorted(str(p) for pat in ("front.md", "back.md", "glossary.md", "appendix*.md") for p in book.glob(pat))
    yield "privacy", [PY, "-B", "tools/check_private.py"]
    yield "book matches repository", [PY, "-B", "tools/check_book.py", *parts]
    fast = ["tools/run_suite.py", "--jobs", JOBS, "--only", "tests/test_book_structure.py", "tests/test_book_matches_repo.py",
            "tests/test_web_export.py", "tests/test_check_private.py"]
    if (ROOT / "tests" / "kaizen").is_dir():
        fast += sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "tests" / "kaizen").glob("test_*.py"))
    yield "book and tooling tests", [PY, "-B", *fast]
    for name, args in EXTRA_CHECKS:
        yield name, [PY, "-B", *args]
    if full:
        yield "full test suite", [PY, "-B", "tools/run_suite.py", "--jobs", JOBS]


def main():
    full = "--full" in sys.argv[1:]
    env = dict(os.environ, PYTHONUTF8="1")
    failed = []
    for name, cmd in steps(full):
        print(f"== {name}: {' '.join(pathlib.Path(c).name if os.path.isabs(c) else c for c in cmd)}", flush=True)
        result = subprocess.run(cmd, cwd=ROOT, env=env)
        if result.returncode != 0:
            failed.append(name)
    print("kaizen_verify:", "PASS" if not failed else "FAIL: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
