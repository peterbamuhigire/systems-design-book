"""Chapter 45 lab: consistent hashing for prepaid-electricity token servers.

Customers buy electricity tokens for their prepaid meters by mobile money. Each
meter's state (credit, tariff band, last token number) lives on one of 8 token
servers. Part A adds a ninth server and counts the meters that move. Part B
evens out the load with virtual nodes. Part C gives bigger servers more.
Part D caps any server's load when the ring is uneven and some meters are busy.
"""
import argparse
import bisect
import collections
import hashlib
import random


def h(text):
    return int.from_bytes(hashlib.md5(text.encode()).digest()[:8], "big")


def meters(n=100_000):
    return [f"0423{i:07d}" for i in range(n)]


def modulo(keys, servers):
    return {k: f"s{h(k) % servers}" for k in keys}


class Ring:
    def __init__(self, weights, vnodes=100):
        """weights: server name -> relative capacity; a server gets vnodes x weight points."""
        self.points = sorted((h(f"{s}#{i}"), s)
                             for s, w in weights.items() for i in range(int(vnodes * w)))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key):
        i = bisect.bisect(self.hashes, h(key)) % len(self.points)
        return self.points[i][1]

    def walk(self, key):
        """Servers in ring order starting at the key's owner (each once)."""
        i = bisect.bisect(self.hashes, h(key))
        seen = []
        for j in range(len(self.points)):
            s = self.points[(i + j) % len(self.points)][1]
            if s not in seen:
                seen.append(s)
                yield s


def moved(before, after):
    return sum(1 for k in before if before[k] != after[k]) / len(before)


def imbalance(assignment, weights=None):
    """Largest load / its fair share."""
    load = collections.Counter(assignment.values())
    weights = weights or dict.fromkeys(load, 1)
    total_w = sum(weights.values())
    total = sum(load.values())
    return max(load[s] / (total * weights[s] / total_w) for s in weights)


def bounded_load(ring, requests, servers, c=1.25):
    """Each request goes to its key's owner unless that server already has more
    than c times the average load so far; then to the next server on the ring
    that is under the bound (consistent hashing with bounded loads)."""
    load = collections.Counter()
    placed = 0
    for i, key in enumerate(requests):
        cap = c * (i + 1) / servers
        owner = ring.owner(key)
        for s in ring.walk(key):
            if load[s] + 1 <= max(cap, 1):
                load[s] += 1
                placed += s != owner
                break
    return max(load.values()) / (len(requests) / servers), placed / len(requests)


def busy_requests(keys, n=200_000, seed=45):
    """Token purchases: most meters buy a few times a month, but some (schools,
    shops, a hospital) buy constantly."""
    rng = random.Random(seed)
    weights = [50 if i % 1000 == 0 else 1 for i in range(len(keys))]
    return rng.choices(keys, weights=weights, k=n)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 45 lab")
    ap.add_argument("--vnodes", type=int, default=100, help="virtual nodes per server (default 100)")
    ap.add_argument("--bound", type=float, default=1.25, help="load bound c in Part D (default 1.25)")
    args = ap.parse_args()
    keys = meters()
    eight = {f"s{i}": 1 for i in range(8)}
    nine = {f"s{i}": 1 for i in range(9)}

    print("Part A: 100,000 meters on 8 servers; a ninth server is added")
    print(f"  hash mod N            : {moved(modulo(keys, 8), modulo(keys, 9)):.1%} of meters move")
    r8, r9 = Ring(eight, args.vnodes), Ring(nine, args.vnodes)
    a8 = {k: r8.owner(k) for k in keys}
    a9 = {k: r9.owner(k) for k in keys}
    print(f"  ring, {args.vnodes} virtual nodes: {moved(a8, a9):.1%} of meters move (ideal 1/9 = 11.1%)")

    print("\nPart B: the busiest server's share against a fair share, 8 servers")
    for v in (1, 10, 100, 1000):
        ring = Ring(eight, v)
        print(f"  {v:4} virtual node{'s' if v > 1 else ' '} per server: busiest server holds {imbalance({k: ring.owner(k) for k in keys}):.2f} x its share")

    weights = {f"s{i}": (2 if i < 2 else 1) for i in range(8)}
    ring = Ring(weights, args.vnodes)
    load = collections.Counter(ring.owner(k) for k in keys)
    print(f"\nPart C: servers s0 and s1 have twice the capacity; {args.vnodes} virtual nodes per unit of capacity")
    print(f"  s0 {load['s0']:,} and s1 {load['s1']:,} meters; the others {min(load[s] for s in weights if weights[s] == 1):,} to "
          f"{max(load[s] for s in weights if weights[s] == 1):,}; worst against weighted share {imbalance({k: ring.owner(k) for k in keys}, weights):.2f}")

    reqs = busy_requests(keys)
    ring = Ring(eight, 10)
    plain = collections.Counter(ring.owner(k) for k in reqs)
    print("\nPart D: 200,000 token purchases (100 meters buy 50 times as often); a small ring, 10 virtual nodes per server")
    print(f"  owner only        : busiest server gets {max(plain.values()) / (len(reqs) / 8):.2f} x the average")
    peak, spilled = bounded_load(ring, reqs, 8, args.bound)
    print(f"  bounded load c={args.bound:g}: busiest server gets {peak:.2f} x the average; {spilled:.1%} of requests go to the next server")
