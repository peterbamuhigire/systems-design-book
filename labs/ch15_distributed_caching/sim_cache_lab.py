"""Chapter 15 lab: spreading SIM-registration lookups over cache nodes.

A telecom's registration check caches each SIM card's record on one of several
cache nodes. Adding a node should move as few keys as possible, because every
moved key is a cache miss.
"""
import argparse
import bisect
import hashlib


def h(s):
    """A stable 64-bit hash (Python's hash() changes between runs)."""
    return int.from_bytes(hashlib.md5(s.encode()).digest()[:8], "big")


def sim_keys(n):
    return [f"SIM-{i:08d}" for i in range(n)]


def modulo_owner(key_hash, nodes):
    return nodes[key_hash % len(nodes)]


class Ring:
    """Consistent hashing: each node owns the arc of the ring before each of its points."""

    def __init__(self, nodes, vnodes=1):
        self.points = sorted((h(f"{n}#{v}"), n) for n in nodes for v in range(vnodes))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key_hash):
        i = bisect.bisect_right(self.hashes, key_hash) % len(self.points)
        return self.points[i][1]


def moved_fraction(keys, before, after):
    return sum(1 for k in keys if before(k) != after(k)) / len(keys)


def load_spread(keys, owner, nodes):
    """Largest node's share divided by the average share (1.0 = perfectly even)."""
    counts = {n: 0 for n in nodes}
    for k in keys:
        counts[owner(k)] += 1
    return max(counts.values()) / (len(keys) / len(nodes))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 15 lab")
    ap.add_argument("--nodes", type=int, default=4, help="cache nodes before one is added (default 4)")
    ap.add_argument("--keys", type=int, default=100_000, help="SIM records (default 100,000)")
    ap.add_argument("--points", default="1,10,100,1000",
                    help="points per node to try in the load-spread table, e.g. 10,20,50")
    ap.add_argument("--remove", default=None, metavar="NODE",
                    help="also remove this node from the larger ring (e.g. cache-2) and show where its keys go")
    args = ap.parse_args()
    keys = [h(k) for k in sim_keys(args.keys)]
    old = [f"cache-{i}" for i in range(args.nodes)]
    new = old + [f"cache-{args.nodes}"]

    print(f"Adding one node to {args.nodes}: share of {args.keys:,} keys that move "
          f"(ideal {1 / len(new):.1%})")
    m = moved_fraction(keys, lambda k: modulo_owner(k, old), lambda k: modulo_owner(k, new))
    print(f"  {'modulo hashing':28} {m:6.1%}")
    for v in (1, 100):
        a, b = Ring(old, v), Ring(new, v)
        print(f"  {'ring, ' + str(v) + ' point(s) per node':28} {moved_fraction(keys, a.owner, b.owner):6.1%}")

    print(f"\nLoad spread on {len(new)} nodes (largest node's load / average)")
    print(f"  {'modulo hashing':28} {load_spread(keys, lambda k: modulo_owner(k, new), new):6.2f}")
    for v in (int(x) for x in args.points.split(",")):
        r = Ring(new, v)
        print(f"  {'ring, ' + str(v) + ' point(s) per node':28} {load_spread(keys, r.owner, new):6.2f}")

    if args.remove:
        if args.remove not in new:
            ap.error(f"--remove must name one of {', '.join(new)}")
        fewer = [n for n in new if n != args.remove]
        print(f"\nRemoving {args.remove} from {len(new)} nodes: share of keys that move, and where they go")
        for v in (1, 100):
            a, b = Ring(new, v), Ring(fewer, v)
            moved = [b.owner(k) for k in keys if a.owner(k) != b.owner(k)]
            where = ", ".join(f"{n} {moved.count(n) / len(moved):.0%}" for n in fewer if moved.count(n))
            print(f"  {'ring, ' + str(v) + ' point(s) per node':28} {len(moved) / len(keys):6.1%}  to: {where}")
