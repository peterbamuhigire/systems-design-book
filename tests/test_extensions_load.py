"""Every extension script must at least load on every system the book supports."""
import importlib
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = sorted(p.parent.name for p in (ROOT / "solutions").glob("ch*/extensions.py"))


@pytest.mark.parametrize("name", SCRIPTS)
def test_extension_script_loads(name):
    importlib.import_module(f"solutions.{name}.extensions")
