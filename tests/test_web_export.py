"""web/ is the book exported for systemsdesignbook.com, and still matches it.

Regenerate with `python tools/export_web.py`; see web/README.md."""
import filecmp
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Pilot: only these chapters are exported. Set to None for the full 76-chapter export.
SCOPE = "1,6,27"
SCOPE_ARGS = ["--chapters", SCOPE] if SCOPE else []


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8")


def test_web_export_passes_its_checks():
    r = run("tools/check_web_export.py", *SCOPE_ARGS)
    assert r.returncode == 0, r.stdout + r.stderr


def test_web_export_is_current(tmp_path):
    pytest.importorskip("fitz", reason="PyMuPDF is needed to extract the diagrams")
    r = run("tools/export_web.py", "--out", str(tmp_path), *SCOPE_ARGS)
    assert r.returncode == 0, r.stdout + r.stderr
    for sub in ("chapters", "images", "."):
        fresh = sorted(p.name for p in (tmp_path / sub).iterdir() if p.is_file())
        stored = sorted(p.name for p in (ROOT / "web" / sub).iterdir() if p.is_file())
        assert fresh == stored, f"web/{sub}: files differ; run tools/export_web.py"
        _, mismatch, errors = filecmp.cmpfiles(tmp_path / sub, ROOT / "web" / sub, fresh, shallow=False)
        assert not mismatch and not errors, f"web/{sub}: out of date: {mismatch + errors}"
