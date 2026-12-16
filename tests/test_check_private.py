"""Tests for tools/check_private.py."""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_private", ROOT / "tools" / "check_private.py")
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)


def run(files):
    return cp.scan(list(files), read=lambda p: files[p])


def test_clean_file_passes():
    assert run({"book/part1.md": "A plain chapter about queues."}) == []


def test_private_email_fails():
    assert run({"README.md": "write to info@chwezicore.com"})


def test_machine_path_fails():
    assert run({"labs/x.py": "path = 'C:/wamp64/www/thing'"})


def test_user_folder_fails():
    assert run({"docs/plans/kaizen/evidence/K01/log.txt": r"C:\Users\someone\AppData\Local\Temp\x"})


def test_notes_folder_allowed_only_in_plans():
    files = {"docs/plans/kaizen/RUN.md": "../systems-design-book-notes/",
             "book/part1.md": "../systems-design-book-notes/"}
    hits = run(files)
    assert len(hits) == 1 and hits[0].startswith("book/part1.md")


def test_repository_is_clean():
    assert cp.scan(cp.tracked_files()) == []
