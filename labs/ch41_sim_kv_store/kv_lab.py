"""Chapter 41 lab: a key-value store for SIM-card registrations.

Every SIM card must be registered to a national ID. Telecom agents register
cards all day, and fraud checks read registrations back. The store keeps each
record on 3 of 6 nodes, chosen by a hash ring. Part A varies how many replicas
a write and a read wait for (W and R) while nodes fail at random. Part B takes
one node down for a while and counts what it misses, with and without hinted
handoff. Part C finds the records two replicas disagree on, by comparing every
record and by comparing Merkle trees.
"""
import argparse
import bisect
import hashlib
import random

NODES = ["n1", "n2", "n3", "n4", "n5", "n6"]


def h(text):
    return int.from_bytes(hashlib.md5(text.encode()).digest()[:8], "big")


class Ring:
    def __init__(self, nodes, vnodes=32):
        self.points = sorted((h(f"{n}#{i}"), n) for n in nodes for i in range(vnodes))
        self.keys = [p for p, _ in self.points]

    def preference(self, key, n=3):
        """The first n distinct nodes clockwise from the key's position."""
        i = bisect.bisect(self.keys, h(key))
        out = []
        while len(out) < n:
            node = self.points[i % len(self.points)][1]
            if node not in out:
                out.append(node)
            i += 1
        return out


def quorum_run(w, r, ops=20_000, p_down=0.05, n=3, read_repair=False, seed=41):
    """Random writes and reads of 2,000 numbers while each node is down 5% of
    the time, independently for each operation. A write succeeds if at least
    w of the key's n replicas are up; a read asks r replicas that are up and
    returns the newest version among them. With read repair, the read writes
    the newest version back to the replicas it asked."""
    rng = random.Random(seed)
    ring = Ring(NODES)
    stores = {node: {} for node in NODES}
    latest = {}                                 # the newest successful write per key
    out = {"write_failed": 0, "read_failed": 0, "stale_reads": 0, "reads": 0}
    for i in range(ops):
        key = f"25677{rng.randrange(2000):07d}"
        up = [node for node in ring.preference(key, n) if rng.random() >= p_down]
        if rng.random() < 0.5:
            if len(up) < w:
                out["write_failed"] += 1
                continue
            # the write reaches every replica that is up; it succeeds once w acknowledge
            for node in up:
                stores[node][key] = i
            latest[key] = i
        else:
            out["reads"] += 1
            if len(up) < r:
                out["read_failed"] += 1
                continue
            asked = rng.sample(up, r)
            seen = max((stores[node].get(key, -1) for node in asked), default=-1)
            if seen < latest.get(key, -1):
                out["stale_reads"] += 1
            if read_repair and seen >= 0:
                for node in asked:
                    stores[node][key] = seen
    return out


def handoff_run(hints, writes=30_000, down=(10_000, 20_000), seed=411):
    """Node n3 is down for a third of the day. Writes it misses go, as a hint,
    to the next node on the ring, which hands them over when n3 returns."""
    rng = random.Random(seed)
    ring = Ring(NODES)
    stores = {n: {} for n in NODES}
    held = {n: [] for n in NODES}               # hints waiting for n3
    for i in range(writes):
        if i == down[1] and hints:
            for holder in NODES:
                for key, version in held[holder]:
                    stores["n3"][key] = max(stores["n3"].get(key, -1), version)
                held[holder].clear()
        key = f"25677{rng.randrange(50_000):07d}"
        replicas = ring.preference(key)
        for n in replicas:
            if n == "n3" and down[0] <= i < down[1]:
                if hints:
                    stand_in = next(x for x in ring.preference(key, 4) if x not in replicas)
                    held[stand_in].append((key, i))
                continue
            stores[n][key] = i
    truth = {}
    for n in NODES:
        for k, v in stores[n].items():
            truth[k] = max(truth.get(k, -1), v)
    should_have = [k for k in truth if "n3" in ring.preference(k)]
    missing = sum(1 for k in should_have if stores["n3"].get(k, -1) < truth[k])
    return len(should_have), missing


def merkle(records, leaves):
    """Leaf i hashes the records whose key hashes into bucket i; each parent
    hashes its two children. Returns the tree as a list of levels, root last."""
    buckets = [[] for _ in range(leaves)]
    for k in sorted(records):
        buckets[h(k) % leaves].append(f"{k}={records[k]}")
    level = [hashlib.md5("|".join(b).encode()).hexdigest() for b in buckets]
    levels = [level]
    while len(level) > 1:
        level = [hashlib.md5((level[i] + level[i + 1]).encode()).hexdigest() for i in range(0, len(level), 2)]
        levels.append(level)
    return levels, buckets


def compare_trees(a, b, leaves=1024):
    """Walk down from the root, opening only subtrees whose hashes differ.
    Returns (hashes compared, records read counting both copies, keys that differ)."""
    ta, ba = merkle(a, leaves)
    tb, bb = merkle(b, leaves)
    compared, frontier = 0, [0]
    for depth in range(len(ta) - 1, -1, -1):
        nxt = []
        for i in frontier:
            compared += 1
            if ta[depth][i] != tb[depth][i]:
                nxt += [2 * i, 2 * i + 1] if depth else [i]
        frontier = nxt
    records, diff = 0, set()
    for leaf in frontier:
        ra = dict(x.split("=") for x in ba[leaf])
        rb = dict(x.split("=") for x in bb[leaf])
        records += len(ra) + len(rb)
        diff |= {k for k in ra.keys() | rb.keys() if ra.get(k) != rb.get(k)}
    return compared, records, diff


def two_replicas(n=50_000, differ=37, seed=412):
    rng = random.Random(seed)
    a = {f"25677{i:07d}": f"NIN{rng.randrange(10**8):08d}" for i in range(n)}
    b = dict(a)
    for k in rng.sample(sorted(a), differ):
        b[k] = b[k] + "-updated"
    return a, b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 41 lab")
    ap.add_argument("--p-down", type=float, default=0.05, help="chance each node is down at any moment in Part A (default 0.05)")
    ap.add_argument("--leaves", type=int, default=1024, help="leaves in the Merkle tree in Part C (default 1,024)")
    args = ap.parse_args()

    print(f"Part A: 20,000 operations; 3 replicas per record; each node down {args.p_down:.0%} of the time")
    print("  W  R   writes failed   reads failed   stale reads")
    for w, r in ((1, 1), (2, 1), (2, 2), (3, 1), (1, 3)):
        o = quorum_run(w, r, p_down=args.p_down)
        print(f"  {w}  {r}   {o['write_failed']:13,} {o['read_failed']:14,} {o['stale_reads']:13,}")

    print("\nPart B: node n3 is down for the middle third of 30,000 registrations")
    for hints in (False, True):
        should, missing = handoff_run(hints)
        print(f"  {'hinted handoff   ' if hints else 'no hinted handoff'}: n3 holds {should:,} records; {missing:,} out of date when it returns")

    a, b = two_replicas()
    compared, records, diff = compare_trees(a, b, args.leaves)
    print("\nPart C: two replicas of 50,000 records disagree on 37")
    print("  compare every record : 100,000 records read (50,000 on each side)")
    print(f"  Merkle tree, {args.leaves} leaves: {compared:,} hashes compared, then {records:,} records in the "
          f"leaves that differ; found {len(diff)} of 37")
