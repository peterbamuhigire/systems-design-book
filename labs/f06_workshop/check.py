"""Chapter F6 lab: check your workshop (folder, Python, Git, virtual environment).

Reads facts about the machine, tests each step in order and says which step failed.
Changes no files. The default run shows a good setup and a broken one, so the
output is the same on every machine; use --here to check your own machine.
"""
import argparse
import os
import pathlib
import shutil
import subprocess
import sys

STEPS = ["folder", "python", "git", "environment"]
MIN_PYTHON = (3, 11)
FIX = {
    "folder": "open a terminal and cd into the cloned repository folder",
    "python": "install Python 3.11 or newer and open a new terminal",
    "git": "install Git, then run: git --version",
    "environment": "create and activate a virtual environment: python -m venv .venv",
}


def parse_git_version(line):
    """'git version 2.39.3 (Apple Git-146)' gives '2.39.3'."""
    words = line.split()
    return words[2] if len(words) > 2 else None


def gather():
    """Collect the facts for this machine. Reads only; writes nothing."""
    git = None
    if shutil.which("git"):
        out = subprocess.run(["git", "--version"], capture_output=True, text=True)
        git = parse_git_version(out.stdout) if out.returncode == 0 else None
    cwd = pathlib.Path.cwd()
    return {
        "cwd_has_repo_files": (cwd / "labs").is_dir() and (cwd / "CHAPTERS.md").is_file(),
        "python_version": tuple(sys.version_info[:3]),
        "git_version": git,
        "venv_active": sys.prefix != getattr(sys, "base_prefix", sys.prefix) or bool(os.environ.get("VIRTUAL_ENV")),
    }


def check_setup(facts):
    """Return one result per step, in order: {'step', 'ok', 'detail'}."""
    folder = bool(facts.get("cwd_has_repo_files"))
    version = facts.get("python_version")
    git = facts.get("git_version")
    venv = bool(facts.get("venv_active"))
    results = [
        ("folder", folder, "repository files found here" if folder else "no repository files here"),
        ("python", bool(version) and tuple(version[:2]) >= MIN_PYTHON,
         "Python " + ".".join(map(str, version)) if version else "Python not found"),
        ("git", bool(git), f"Git {git}" if git else "Git not found"),
        ("environment", venv, "virtual environment active" if venv else "no virtual environment active"),
    ]
    return [{"step": s, "ok": ok, "detail": d} for s, ok, d in results]


def report(results):
    """Return (text, exit code). Names the first failed step."""
    lines = [f"  {'ok  ' if r['ok'] else 'FAIL'} {r['step']}: {r['detail']}" for r in results]
    failed = [r for r in results if not r["ok"]]
    if failed:
        lines.append(f"FAIL at step '{failed[0]['step']}': {FIX[failed[0]['step']]}")
        return "\n".join(lines), 1
    lines.append("PASS: workshop ready")
    return "\n".join(lines), 0


DEMO_GOOD = {"cwd_has_repo_files": True, "python_version": (3, 12, 1), "git_version": "2.43.0", "venv_active": True}
DEMO_BROKEN = dict(DEMO_GOOD, python_version=(3, 8, 0), venv_active=False)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Chapter F6 lab: check the workshop")
    ap.add_argument("--here", action="store_true", help="check this machine instead of the two examples")
    args = ap.parse_args(argv)
    if args.here:
        text, code = report(check_setup(gather()))
        print(text)
        return code
    for name, facts in (("A good setup", DEMO_GOOD), ("A broken setup (old Python, no environment)", DEMO_BROKEN)):
        print(name)
        print(report(check_setup(facts))[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
