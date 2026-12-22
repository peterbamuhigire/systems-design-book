"""Check that every drawn figure and illustration has been through its kaizen passes.

    python tools/check_passes.py              # all three passes
    python tools/check_passes.py --pass 2     # passes 1 and 2 only

Records are rows of figures/passes.csv: label, pass, reviewer, date, sha256,
found, open, notes. `found` is the number of findings the reviewer raised and
`open` the number still unfixed. A figure passes when each pass has a record
with nothing open, no two passes share a reviewer, and the last pass was made
on the file as it is now (its sha256 matches). See FIGURES.md section 8.
"""
import argparse
import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["label", "pass", "reviewer", "date", "sha256", "found", "open", "notes"]


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def drawn(root):
    """Return {label: file} for every register row that is a picture, not a table."""
    with open(root / "figures" / "register.csv", encoding="utf-8", newline="") as f:
        return {r["label"]: root / r["output_files"].split(";")[0].strip()
                for r in csv.DictReader(f) if r["kind"] != "table"}


def findings(root, last):
    path = root / "figures" / "passes.csv"
    rows = []
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    records = {(r["label"], int(r["pass"])): r for r in rows}       # a later row replaces an earlier one
    out = []
    for label, file in drawn(root).items():
        seen = {}
        for n in range(1, last + 1):
            r = records.get((label, n))
            if r is None:
                out.append(f"{label}: no record of pass {n}")
                continue
            if r["open"].strip() != "0":
                out.append(f"{label}: pass {n} has {r['open'] or 'unstated'} open findings")
            if r["reviewer"] in seen:
                out.append(f"{label}: passes {seen[r['reviewer']]} and {n} have the same reviewer")
            seen[r["reviewer"]] = n
        done = [n for n in (1, 2, 3) if n >= last and (label, n) in records]     # a later pass covers its own fixes
        if done and (not file.is_file() or records[label, done[-1]]["sha256"] != digest(file)):
            out.append(f"{label}: the file has changed since pass {done[-1]}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pass", dest="last", type=int, choices=(1, 2, 3), default=3)
    args = ap.parse_args(argv)
    bad = findings(ROOT, args.last)
    print("\n".join(bad[:40]))
    print(f"{len(drawn(ROOT))} figures, {len(bad)} findings up to pass {args.last}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
