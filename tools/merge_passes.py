"""Merge the reviewers' pass files (build/passes/passN_*.csv) into figures/passes.csv.

A row is stamped with the date and the hash of the figure as it is now, so run this
only when the reviewers' findings are closed. A later row for the same figure and pass
replaces the earlier one.

Usage: python -B tools/merge_passes.py build/passes/pass1_part1a.csv ...
"""
import csv
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check_passes import FIELDS, digest  # noqa: E402


def merge(old, new, files, today):
    """Return the rows of old with those of new put in, in the order label, pass."""
    rows = {(r["label"], r["pass"]): r for r in old}
    for r in new:
        r = dict(r, label=r["label"] if r["label"].startswith(("Figure ", "Opening picture ")) else "Figure " + r["label"])
        if r["label"] not in files:
            raise SystemExit(f"{r['label']}: not in the register")
        r.update(date=today, sha256=digest(files[r["label"]]))
        rows[(r["label"], r["pass"])] = {f: r[f] for f in FIELDS}
    order = {label: i for i, label in enumerate(files)}
    return sorted(rows.values(), key=lambda r: (order[r["label"]], r["pass"]))


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main(argv):
    files = {r["label"]: ROOT / r["output_files"] for r in read(ROOT / "figures/register.csv") if r["output_files"].endswith(".svg")}
    out = ROOT / "figures/passes.csv"
    new = [r for a in argv for r in read(a)]
    rows = merge(read(out) if out.exists() else [], new, files, datetime.date.today().isoformat())
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(new)} rows merged, {len(rows)} in {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main(sys.argv[1:])
