"""Run the whole test suite, one test file at a time, optionally several times.

Usage: python -B tools/run_suite.py [--repeat N] [--only FILE ...]

Each file runs in its own pytest process so one slow or stuck file cannot hide
the others. With --repeat N the full pass is repeated N times and the run stops
at the first failing file, so a flaky test is reported with its pass number.
Exit status 0 only if every file passed on every pass.
"""
import argparse
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable


def test_files(only):
    if only:
        return [pathlib.Path(f) for f in only]
    files = sorted((ROOT / "tests").glob("test_*.py"))
    kaizen = ROOT / "tests" / "kaizen"
    if kaizen.is_dir():
        files.append(kaizen)
    return [f.relative_to(ROOT) if f.is_absolute() else f for f in files]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    env = dict(os.environ, PYTHONUTF8="1")
    for n in range(1, args.repeat + 1):
        for f in test_files(args.only):
            start = time.time()
            r = subprocess.run([PY, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(f)],
                               cwd=ROOT, env=env, capture_output=True, text=True)
            status = "ok" if r.returncode == 0 else "FAIL"
            print(f"pass {n}/{args.repeat} {str(f).replace(os.sep, '/')}: {status} ({time.time() - start:.0f}s)", flush=True)
            if r.returncode != 0:
                print(r.stdout[-3000:])
                print(f"FAILED on pass {n} in {f}")
                return 1
    print(f"suite passed {args.repeat} time(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
