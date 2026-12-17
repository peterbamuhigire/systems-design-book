"""Rerun the declared acceptance commands of tasks that became complete.

Usage: python -B tools/kaizen_ac.py [--base REF] [--all]
                                    [--contract PATH] [--base-contract PATH]

A task counts as newly complete when its state is `complete` in the working
contract (docs/plans/kaizen/RUN.contract.json) and not in the contract at REF
(default `main`). With --all every complete task is rerun. If REF cannot be read
every complete task is rerun. Commands that would start the gate again
(kaizen_verify, kaizen_ac, run_suite) are skipped to avoid recursion. Exit
status 1 if any command fails.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTRACT = "docs/plans/kaizen/RUN.contract.json"
SKIP = ("kaizen_verify", "kaizen_ac", "run_suite")


def complete_ids(contract):
    return {t["id"] for t in contract.get("tasks", []) if t.get("state") == "complete"}


def base_contract(ref, path):
    """The contract at git ref, or None when it cannot be read."""
    r = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return json.loads(r.stdout) if r.returncode == 0 else None


def select(current, before, everything):
    """Tasks to rerun: complete now, and not complete before (unless everything)."""
    skip = set() if everything or before is None else complete_ids(before)
    return [t for t in current["tasks"] if t.get("state") == "complete" and t["id"] not in skip]


def run_commands(tasks, root=ROOT):
    env = dict(os.environ, PYTHONUTF8="1")
    failed, ran = [], 0
    for t in tasks:
        for ac in t.get("acceptance", []):
            for cmd in ac.get("commands", []):
                if any(s in " ".join(cmd) for s in SKIP):
                    print(f"-- {ac['id']}: skipped (gate command): {' '.join(cmd)}")
                    continue
                cmd = [sys.executable if c == "python" else c for c in cmd]
                print(f"== {ac['id']}: {' '.join(pathlib.Path(c).name if os.path.isabs(c) else c for c in cmd)}", flush=True)
                ran += 1
                if subprocess.run(cmd, cwd=root / ac.get("cwd", "."), env=env).returncode != 0:
                    failed.append(ac["id"])
    return ran, failed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="main", help="git ref holding the target branch contract")
    ap.add_argument("--all", action="store_true", help="rerun every complete task")
    ap.add_argument("--contract", default=str(ROOT / CONTRACT))
    ap.add_argument("--base-contract", help="a contract file to compare against instead of a git ref")
    args = ap.parse_args(argv)
    current = json.loads(pathlib.Path(args.contract).read_text(encoding="utf-8"))
    if args.base_contract:
        before = json.loads(pathlib.Path(args.base_contract).read_text(encoding="utf-8"))
    else:
        before = base_contract(args.base, CONTRACT)
    tasks = select(current, before, args.all)
    print(f"kaizen_ac: {len(tasks)} task(s) to rerun: {', '.join(t['id'] for t in tasks) or 'none'}")
    ran, failed = run_commands(tasks)
    print("kaizen_ac:", "PASS" if not failed else "FAIL: " + ", ".join(failed), f"({ran} commands)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
