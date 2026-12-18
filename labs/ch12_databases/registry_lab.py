"""Chapter 12 lab: a district land registry.

Part A reads SQLite's query plans for a parcel lookup with and without an
index. Part B stores the same records row by row and column by column and
compares what a district report has to read.
"""
import argparse
import array
import os
import random
import sqlite3
import tempfile
import time

DISTRICTS = ["Kampala", "Wakiso", "Mukono", "Jinja", "Mbarara", "Gulu", "Lira",
             "Mbale", "Masaka", "Arua", "Fort Portal", "Hoima"]
COLUMNS = ["parcel_no", "district", "owner_id", "area_ha", "value_ugx", "year"]


def make_parcels(n, seed=12):
    """n land parcels as tuples (parcel_no, district, owner_id, area_ha, value_ugx, year)."""
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        area = round(rng.lognormvariate(0, 1), 3)              # hectares
        rows.append((f"P{i:07d}", rng.choice(DISTRICTS), rng.randrange(1, n // 2),
                     area, int(area * rng.uniform(5e6, 40e6)), rng.randrange(1960, 2026)))
    rng.shuffle(rows)                                        # registered in no useful order
    return rows


# Part A: query plans -----------------------------------------------------------
def load_sqlite(rows, path):
    if os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE parcels (parcel_no TEXT, district TEXT, owner_id INTEGER,"
               " area_ha REAL, value_ugx INTEGER, year INTEGER)")
    db.executemany("INSERT INTO parcels VALUES (?, ?, ?, ?, ?, ?)", rows)
    db.commit()
    return db


def plan(db, sql, params=()):
    return " / ".join(r[3] for r in db.execute("EXPLAIN QUERY PLAN " + sql, params))


def timed(db, sql, params=(), repeat=20):
    start = time.perf_counter()
    for _ in range(repeat):
        db.execute(sql, params).fetchall()
    return (time.perf_counter() - start) / repeat * 1000          # ms per query


def part_a(db, parcel_no):
    lookup = "SELECT owner_id, area_ha FROM parcels WHERE parcel_no = ?"
    results = {"before": (plan(db, lookup, (parcel_no,)), timed(db, lookup, (parcel_no,)))}
    db.execute("CREATE INDEX idx_parcel_no ON parcels(parcel_no)")
    results["after"] = (plan(db, lookup, (parcel_no,)), timed(db, lookup, (parcel_no,)))
    report = "SELECT district, SUM(area_ha) FROM parcels GROUP BY district"
    results["report"] = (plan(db, report), timed(db, report, repeat=3))
    return results


# Part B: row and column layouts ----------------------------------------------------
def column_store(rows):
    """One array per column. Districts are dictionary-encoded as small integers."""
    codes = {d: i for i, d in enumerate(DISTRICTS)}
    return {
        "district": array.array("b", (codes[r[1]] for r in rows)),
        "area_ha": array.array("d", (r[3] for r in rows)),
    }


def row_bytes(rows):
    """Bytes a row store reads to scan every column of every row (fixed-width estimate)."""
    per_row = 8 + 12 + 8 + 8 + 8 + 4          # parcel_no, district, owner, area, value, year
    return per_row * len(rows)


def report_rows(rows):
    totals = {}
    for r in rows:                                   # every row read in full
        totals[r[1]] = totals.get(r[1], 0.0) + r[3]
    return totals


def report_columns(cols):
    area_sums = [0.0] * len(DISTRICTS)
    for d, a in zip(cols["district"], cols["area_ha"]):   # only two columns read
        area_sums[d] += a
    return {DISTRICTS[i]: t for i, t in enumerate(area_sums)}


def part_b(rows):
    cols = column_store(rows)
    t0 = time.perf_counter(); by_row = report_rows(rows); t1 = time.perf_counter()
    by_col = report_columns(cols); t2 = time.perf_counter()
    col_bytes = cols["district"].itemsize * len(rows) + cols["area_ha"].itemsize * len(rows)
    same = all(abs(by_row[d] - by_col[d]) < 1e-6 for d in DISTRICTS)
    return {"row_bytes": row_bytes(rows), "col_bytes": col_bytes,
            "row_ms": (t1 - t0) * 1000, "col_ms": (t2 - t1) * 1000, "same_answer": same}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 12 lab")
    ap.add_argument("--parcels", type=int, default=200_000, help="number of parcels (default 200,000)")
    args = ap.parse_args()
    rows = make_parcels(args.parcels)
    db = load_sqlite(rows, os.path.join(tempfile.gettempdir(), "ch12_registry.db"))
    target = rows[len(rows) // 2][0]

    print(f"Part A: look up parcel {target} among {len(rows):,} parcels")
    a = part_a(db, target)
    for label in ("before", "after"):
        p, ms = a[label]
        print(f"  {label:6} index: {p:55} {ms:8.3f} ms")
    p, ms = a["report"]
    print(f"  district report: {p:48} {ms:8.1f} ms")

    print("\nPart B: total area per district, row store vs column store")
    b = part_b(rows)
    print(f"  bytes read: row store {b['row_bytes']:,}  column store {b['col_bytes']:,}"
          f"  ({b['row_bytes'] / b['col_bytes']:.1f}x less)")
    print(f"  time (this machine): row store {b['row_ms']:.0f} ms, column store {b['col_ms']:.0f} ms")
    print(f"  same totals: {b['same_answer']}")
