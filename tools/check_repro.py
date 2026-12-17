"""Run labs twice with their default seeds and fail if any output differs.

Usage: python -B tools/check_repro.py ID [ID ...]      (ids: f01, f10, ch02, ch77, ...)
       python -B tools/check_repro.py --lab-root DIR ID  (labs live under DIR, default labs/)

An id names the lab folder labs/<id>_*/ ; every runnable module in it (one with
an `if __name__ == "__main__"` guard) is run twice as `python -m labs.<folder>.<module>`
with no options. Exit status 1 if an output differs, a run fails, or an id has
no lab. Timings a lab prints should be left out of its default output.
"""
import argparse
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def lab_modules(lab_root, ident):
    """Return [(dotted module, path)] for the lab folder(s) named by ident."""
    out = []
    for folder in sorted(lab_root.glob(f"{ident.lower()}_*")):
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.py")):
            if path.name != "__init__.py" and '__name__ == "__main__"' in path.read_text(encoding="utf-8"):
                out.append((".".join(path.relative_to(lab_root.parent).with_suffix("").parts), path))
    return out


def run_once(cwd, module, timeout):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, "-B", "-m", module], cwd=cwd, env=env,
                          capture_output=True, text=True, encoding="utf-8", timeout=timeout)


def check(ids, lab_root=None, timeout=600):
    """Return a list of problem strings (empty means reproducible)."""
    lab_root = pathlib.Path(lab_root or ROOT / "labs")
    cwd = lab_root.parent
    problems = []
    for ident in ids:
        mods = lab_modules(lab_root, ident)
        if not mods:
            problems.append(f"{ident}: no runnable lab under {lab_root.name}/{ident.lower()}_*")
        for module, _ in mods:
            a, b = run_once(cwd, module, timeout), run_once(cwd, module, timeout)
            if a.returncode or b.returncode:
                problems.append(f"{ident}: {module} exited {a.returncode}/{b.returncode}: {(a.stderr or b.stderr)[-200:]}")
            elif a.stdout != b.stdout:
                first = next((i for i, (x, y) in enumerate(zip(a.stdout.splitlines(), b.stdout.splitlines())) if x != y),
                             min(len(a.stdout.splitlines()), len(b.stdout.splitlines())))
                problems.append(f"{ident}: {module} output differs between two runs (first at line {first + 1})")
            else:
                print(f"{ident}: {module} reproducible ({len(a.stdout.splitlines())} lines)")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--lab-root", help="folder holding the lab folders (default labs/)")
    ap.add_argument("--timeout", type=int, default=600, help="seconds per run")
    args = ap.parse_args(argv)
    problems = check(args.ids, args.lab_root, args.timeout)
    for p in problems:
        print("FAIL:", p)
    print("check_repro:", "PASS" if not problems else "FAIL")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
