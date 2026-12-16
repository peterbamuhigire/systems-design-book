"""Chapter 22 lab: indexing a million vehicle number plates.

Part A builds a B-tree over one million plates (bulk-loaded from sorted
keys) and counts the nodes a lookup reads, for several node sizes.
Part B asks SQLite how it would run six queries on the vehicle register,
to see which ones an index helps and which it cannot.
Part C times inserts with 0 to 3 extra indexes: every index costs writes.
"""
import argparse
import bisect
import random
import sqlite3
import string
import time

MAKES = ["saloon", "pickup", "minibus", "lorry", "motorcycle", "tractor", "bus"]
DISTRICTS = ["Kampala", "Wakiso", "Mukono", "Jinja", "Mbale", "Gulu", "Lira", "Mbarara", "Masaka", "Arua"]


def plates(n=1_000_000, seed=22):
    """Unique plates like 'UAB 123C' (synthetic format: U, two letters, three digits, one letter)."""
    rng = random.Random(seed)
    seen = set()
    L = string.ascii_uppercase
    while len(seen) < n:
        seen.add(f"U{rng.choice(L)}{rng.choice(L)} {rng.randrange(1000):03d}{rng.choice(L)}")
    return sorted(seen)


class BTree:
    """A read-only B-tree bulk-loaded from sorted keys. Each node holds up to
    `order` keys; inner nodes hold the first key of each child."""

    def __init__(self, sorted_keys, order):
        self.order = order
        level = [sorted_keys[i:i + order] for i in range(0, len(sorted_keys), order)]   # leaves
        self.levels = [level]
        while len(level) > 1:
            firsts = [node[0] for node in level]
            level = [firsts[i:i + order] for i in range(0, len(firsts), order)]
            self.levels.append(level)
        self.levels.reverse()                        # root first

    @property
    def height(self):
        return len(self.levels)

    def lookup(self, key):
        """Return (found, nodes read)."""
        idx, reads = 0, 0
        for depth, level in enumerate(self.levels):
            node = level[idx]
            reads += 1
            pos = bisect.bisect_right(node, key) - 1
            if depth == len(self.levels) - 1:
                return pos >= 0 and node[pos] == key, reads
            idx = idx * self.order + max(pos, 0)


def register(keys, seed=220):
    rng = random.Random(seed)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE vehicles (plate TEXT, district TEXT, make TEXT, year INTEGER, owner_id INTEGER)")
    db.executemany("INSERT INTO vehicles VALUES (?, ?, ?, ?, ?)",
                   ((p, rng.choice(DISTRICTS), rng.choice(MAKES), rng.randrange(1990, 2027), rng.randrange(10**6))
                    for p in keys))
    db.execute("CREATE UNIQUE INDEX idx_plate ON vehicles(plate)")
    db.execute("CREATE INDEX idx_district_make ON vehicles(district, make)")
    return db


QUERIES = [
    ("one plate", "SELECT * FROM vehicles WHERE plate = 'UAB 123C'"),
    ("plates starting UAB", "SELECT plate FROM vehicles WHERE plate >= 'UAB' AND plate < 'UAC'"),
    ("plates ending 123C", "SELECT plate FROM vehicles WHERE plate LIKE '%123C'"),
    ("lower(plate) = ...", "SELECT * FROM vehicles WHERE lower(plate) = 'uab 123c'"),
    ("district and make", "SELECT count(*) FROM vehicles WHERE district = 'Gulu' AND make = 'tractor'"),
    ("make only", "SELECT count(*) FROM vehicles WHERE make = 'tractor'"),
]


def plan(db, sql):
    return " / ".join(r[3] for r in db.execute("EXPLAIN QUERY PLAN " + sql))


def insert_cost(keys, extra_indexes, n=200_000, seed=221):
    """Seconds to insert n rows into a table with a plate index plus `extra_indexes` more."""
    rng = random.Random(seed)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE v (plate TEXT, district TEXT, make TEXT, year INTEGER, owner_id INTEGER)")
    db.execute("CREATE UNIQUE INDEX i0 ON v(plate)")
    for i, col in enumerate(["district, make", "year", "owner_id"][:extra_indexes]):
        db.execute(f"CREATE INDEX i{i + 1} ON v({col})")
    rows = [(p, rng.choice(DISTRICTS), rng.choice(MAKES), rng.randrange(1990, 2027), rng.randrange(10**6))
            for p in rng.sample(keys, n)]
    t = time.perf_counter()
    db.executemany("INSERT INTO v VALUES (?, ?, ?, ?, ?)", rows)
    db.commit()
    return time.perf_counter() - t


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 22 lab")
    ap.add_argument("--orders", default="4,16,64,256", help="node sizes for Part A (default 4,16,64,256)")
    ap.add_argument("--skip-timing", action="store_true", help="skip Part C")
    args = ap.parse_args()
    keys = plates()

    print(f"Part A: B-tree over {len(keys):,} plates")
    rng = random.Random(1)
    probes = rng.sample(keys, 1000)
    print("  keys per node  height  nodes read per lookup  (a scan would read every leaf)")
    for order in [int(x) for x in args.orders.split(",")]:
        t = BTree(keys, order)
        reads = [t.lookup(k)[1] for k in probes]
        assert all(t.lookup(k)[0] for k in probes[:50]) and not t.lookup("UZZ 999Z!")[0]
        print(f"  {order:13}  {t.height:6}  {sum(reads) / len(reads):21.1f}   leaves: {len(t.levels[-1]):,}")

    print("\nPart B: SQLite's plan for six queries (indexes on plate, and on district + make)")
    db = register(keys)
    for name, sql in QUERIES:
        print(f"  {name:22} {plan(db, sql)}")

    if not args.skip_timing:
        print("\nPart C: inserting 200,000 vehicles")
        base = None
        for k in range(4):
            s = insert_cost(keys, k)
            base = base or s
            print(f"  plate index + {k} more: {s:5.2f} s  ({s / base:.1f}x)")
