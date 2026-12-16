"""Chapter 22 answer key, exercises 4 to 6. Run: python -m solutions.ch22_indexing.extensions"""
import bisect

from labs.ch22_indexing import plates_index_lab as lab


def range_reads(tree, lo, hi):
    """Nodes read to return every key in [lo, hi): descend to the first leaf,
    then walk leaves left to right."""
    found, reads = tree.lookup(lo)
    leaves = tree.levels[-1]
    # find the leaf holding lo, by the same descent
    idx = 0
    for depth, level in enumerate(tree.levels[:-1]):
        pos = bisect.bisect_right(level[idx], lo) - 1
        idx = idx * tree.order + max(pos, 0)
    count, walked = 0, 0
    while idx < len(leaves):
        leaf = leaves[idx]
        walked += 1
        count += sum(1 for k in leaf if lo <= k < hi)
        if leaf[-1] >= hi:
            break
        idx += 1
    return count, reads + walked - 1


if __name__ == "__main__":
    keys = lab.plates()
    db = lab.register(keys)
    db.execute("CREATE INDEX idx_lower_plate ON vehicles(lower(plate))")
    print("ex4 with an index on lower(plate):", lab.plan(db, "SELECT * FROM vehicles WHERE lower(plate) = 'uab 123c'"))
    db.execute("DROP INDEX idx_lower_plate")
    db.execute("DROP INDEX idx_district_make")
    db.execute("CREATE INDEX idx_make_district ON vehicles(make, district)")
    for name, sql in lab.QUERIES[4:]:
        print(f"ex5 index on (make, district), {name}: {lab.plan(db, sql)}")
    t = lab.BTree(keys, 64)
    n, reads = range_reads(t, "UAB", "UAC")
    print(f"ex6 plates starting UAB, 64 keys per node: {n} plates, {reads} nodes read "
          f"(height {t.height}, then {reads - t.height} more leaves)")
