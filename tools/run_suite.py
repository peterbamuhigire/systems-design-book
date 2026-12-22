"""Run the whole test suite, one process per test file, optionally several times.

Usage: python -B tools/run_suite.py [--jobs N] [--repeat N] [--only FILE ...]

Each file runs in its own pytest process so one slow or stuck file cannot hide
the others. --jobs N runs N files side by side (default 1). With --repeat N the full pass is repeated N times and the run stops
at the first failing file, so a flaky test is reported with its pass number.
Exit status 0 only if every file passed on every pass.
"""
import argparse
import concurrent.futures
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable


SPLIT = ("test_part1_lab_options", "test_part4", "test_part5", "test_part6", "test_part7")     # slow lab files


def split(files, jobs):
    """Slow files first, each cut into `jobs` groups of tests, so no one file holds up the end."""
    first, rest = [], []
    for f in files:
        if jobs > 1 and f.stem in SPLIT:
            r = subprocess.run([PY, "-B", "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider", str(f)],
                               cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
            ids = [line for line in r.stdout.splitlines() if "::" in line]
            if r.returncode == 0 and ids:
                first += [g for g in (ids[k::jobs] for k in range(jobs)) if g]
                continue
        rest.append([str(f)])
    return first + rest


def test_files(only):
    if only:
        return [pathlib.Path(f) for f in only]
    files = sorted((ROOT / "tests").glob("test_*.py"))
    files += sorted((ROOT / "tests" / "kaizen").glob("test_*.py"))
    return [f.relative_to(ROOT) if f.is_absolute() else f for f in files]


def run_file(targets, env):
    start = time.time()
    r = subprocess.run([PY, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *targets],
                       cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return targets, r, time.time() - start


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    env = dict(os.environ, PYTHONUTF8="1")
    for n in range(1, args.repeat + 1):
        with concurrent.futures.ThreadPoolExecutor(max(1, args.jobs)) as pool:
            work = [pool.submit(run_file, f, env) for f in split(test_files(args.only), args.jobs)]
            failed = []
            for done in concurrent.futures.as_completed(work):
                f, r, took = done.result()
                name = f[0].split("::")[0].replace(os.sep, "/") + (f" ({len(f)} tests)" if "::" in f[0] else "")
                print(f"pass {n}/{args.repeat} {name}: {'ok' if r.returncode == 0 else 'FAIL'} ({took:.0f}s)", flush=True)
                if r.returncode != 0:
                    failed.append(name)
                    print(r.stdout[-3000:])
        if failed:
            print(f"FAILED on pass {n} in {', '.join(failed)}")
            return 1
    print(f"suite passed {args.repeat} time(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
