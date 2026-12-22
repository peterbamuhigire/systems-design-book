"""Chapter 80 lab: a retention and erasure job, and proof of what remains."""
import copy
import datetime
import re

TODAY = datetime.date(2026, 12, 18)
# category -> days kept; legal=True means a rule requires the row to stay for those days, even after an erasure request.
RULES = {"visit": {"days": 365, "legal": False}, "invoice": {"days": 2555, "legal": True}}
INVENTORY = {"visit": {"name", "phone", "note"}, "invoice": {"name", "amount"}}
ERASED = {"u2", "u3"}
ROWS = [
    {"id": "r1", "subject": "u1", "category": "visit", "created": "2025-01-10",
     "fields": {"name": "Amina Nakato", "phone": "0700000001", "note": "checkup"}},
    {"id": "r2", "subject": "u2", "category": "visit", "created": "2026-11-01",
     "fields": {"name": "John Okello", "phone": "0700000002", "note": "cough"}},
    {"id": "r3", "subject": "u3", "category": "invoice", "created": "2026-10-05",
     "fields": {"name": "Grace Achieng", "amount": 5000}},
    {"id": "r4", "subject": "u4", "category": "visit", "created": "2026-12-01",
     "fields": {"name": "Peter Mwesigwa", "phone": "0700000004", "note": "review"}},
]


def run_job(rows, today, erased, rules):
    """Return (kept, removed, report). Never changes the input rows."""
    kept, removed, report = [], [], []
    for row in rows:
        rule = rules[row["category"]]
        age = (today - datetime.date.fromisoformat(row["created"])).days
        expired = age > rule["days"]
        if row["subject"] in erased and rule["legal"] and not expired:
            row = copy.deepcopy(row)
            row["fields"] = {k: (None if k == "name" else v) for k, v in row["fields"].items()}
            kept.append(row)
            report.append({"id": row["id"], "reason": "kept: legal retention (personal fields removed)"})
        elif row["subject"] in erased:
            removed.append(row)
            report.append({"id": row["id"], "reason": "erased"})
        elif expired:
            removed.append(row)
            report.append({"id": row["id"], "reason": "expired"})
        else:
            kept.append(row)
            report.append({"id": row["id"], "reason": "kept: within retention"})
    return kept, removed, report


def log_lines(report):
    """Log the row id and the reason only, never a field value."""
    return [f"{r['id']} {r['reason']}" for r in report]


def scan_for_personal_data(lines, rows):
    """Find any field value of any row, or a phone-like number, inside log lines."""
    values = {str(v) for r in rows for v in r["fields"].values() if v is not None}
    hits = []
    for i, line in enumerate(lines):
        if any(v in line for v in values) or re.search(r"\b0\d{9}\b", line):
            hits.append(i)
    return hits


def unlisted_fields(rows, inventory):
    return [(r["id"], f) for r in rows for f in sorted(r["fields"]) if f not in inventory[r["category"]]]


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--today", default=TODAY.isoformat(), help="date the job runs, as YYYY-MM-DD")
    ap.add_argument("--erase", default=",".join(sorted(ERASED)), help="comma-separated subjects who asked for erasure")
    ap.add_argument("--visit-days", type=int, default=RULES["visit"]["days"], help="days a visit row is kept")
    args = ap.parse_args()
    rules = copy.deepcopy(RULES)
    rules["visit"]["days"] = args.visit_days
    erased = {s for s in args.erase.split(",") if s}
    kept, removed, report = run_job(ROWS, datetime.date.fromisoformat(args.today), erased, rules)
    print(f"before: {len(ROWS)} rows; after: {len(kept)} kept, {len(removed)} removed")
    for line in log_lines(report):
        print(line)
    print("personal data found in log:", scan_for_personal_data(log_lines(report), ROWS) or "none")
    print("unlisted fields:", unlisted_fields(ROWS, INVENTORY) or "none")
