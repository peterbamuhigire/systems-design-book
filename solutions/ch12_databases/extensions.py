"""Chapter 12 answer key, exercises 4 to 6. Run: python -m solutions.ch12_databases.extensions

Query plans are exact; times depend on the machine and are printed only as a guide.
"""
import os
import tempfile
import time

from labs.ch12_databases import registry_lab as lab


def _db(rows):
    return lab.load_sqlite(rows, os.path.join(tempfile.mkdtemp(), "registry.db"))


def count_by_district(rows):
    """ex4: COUNT(*) for one district, before and after an index on district."""
    db = _db(rows)
    q, p = "SELECT COUNT(*) FROM parcels WHERE district = ?", ("Kampala",)
    before = (lab.plan(db, q, p), lab.timed(db, q, p))
    db.execute("CREATE INDEX idx_d ON parcels(district)")
    return before, (lab.plan(db, q, p), lab.timed(db, q, p))


def covering_report(rows):
    """ex5: the district report before and after a covering index on (district, area_ha)."""
    db = _db(rows)
    q = "SELECT district, SUM(area_ha) FROM parcels GROUP BY district"
    before = (lab.plan(db, q), lab.timed(db, q, repeat=3))
    db.execute("CREATE INDEX idx_cov ON parcels(district, area_ha)")
    return before, (lab.plan(db, q), lab.timed(db, q, repeat=3))


def insert_cost(rows, extra=10_000):
    """ex6: time to insert `extra` parcels with 0, 1 and 3 indexes."""
    out = []
    new = lab.make_parcels(extra, seed=99)
    for indexes in (0, 1, 3):
        db = _db(rows)
        for col in ("parcel_no", "district", "owner_id")[:indexes]:
            db.execute(f"CREATE INDEX idx_{col} ON parcels({col})")
        t = time.perf_counter()
        db.executemany("INSERT INTO parcels VALUES (?, ?, ?, ?, ?, ?)", new)
        db.commit()
        out.append((indexes, (time.perf_counter() - t) * 1000))
    return out


if __name__ == "__main__":
    rows = lab.make_parcels(200_000)
    (p0, t0), (p1, t1) = count_by_district(rows)
    print(f"ex4 before: {p0} ({t0:.1f} ms); after: {p1} ({t1:.2f} ms)")
    (p0, t0), (p1, t1) = covering_report(rows)
    print(f"ex5 before: {p0} ({t0:.0f} ms); after: {p1} ({t1:.0f} ms)")
    for n, ms in insert_cost(rows):
        print(f"ex6 {n} index{'es' if n != 1 else ''}: 10,000 inserts in {ms:.0f} ms")
