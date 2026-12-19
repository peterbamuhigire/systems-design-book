"""Chapter 42 lab: a cache for national exam results on results day.

At 10:00 the examinations board publishes results for 600,000 candidates.
A cache sits in front of the results database. Three things go wrong on such
days, and each part of the lab causes one and fixes it:
Part A, a stampede: a hot page expires and everyone asks the database at once.
Part B, penetration: lookups of candidate numbers that do not exist always miss.
Part C, an avalanche: everything cached at 10:00 with the same lifetime expires
at the same moment.
"""
import argparse
import collections
import hashlib
import math
import random

CANDIDATES = 600_000


def stampede(mode, rps=500, seconds=120, ttl=30, rebuild_s=2.0, beta=1.0, seed=42):
    """The national summary page gets `rps` requests a second. Each copy lives
    `ttl` seconds; rebuilding it from the database takes `rebuild_s`.
    mode: 'none' (every request that misses rebuilds), 'lock' (one rebuild at a
    time; the others wait for it), 'early' (as 'lock', and while the copy is
    still fresh a request may start a background rebuild, with a chance that
    rises as expiry nears: XFetch). Returns (database rebuilds, requests that
    waited for a rebuild)."""
    rng = random.Random(seed)
    expires, done_at, rebuilds, waited = -1.0, None, 0, 0
    for i in range(rps * seconds):
        now = i / rps
        if done_at is not None and now >= done_at:
            expires, done_at = done_at + ttl, None        # the rebuilt copy goes into the cache
        if now < expires:
            if (mode == "early" and done_at is None
                    and now + beta * rebuild_s * -math.log(1 - rng.random()) >= expires):
                rebuilds += 1                             # refresh in the background; nobody waits
                done_at = now + rebuild_s
            continue
        waited += 1
        if mode == "none":
            rebuilds += 1                                 # every miss goes to the database
            if done_at is None:
                done_at = now + rebuild_s
        elif done_at is None:
            rebuilds += 1                                 # the first miss rebuilds; later ones wait for it
            done_at = now + rebuild_s
    return rebuilds, waited


class Bloom:
    def __init__(self, n, fp_rate):
        self.m = math.ceil(-n * math.log(fp_rate) / math.log(2) ** 2)
        self.k = max(1, round(self.m / n * math.log(2)))
        self.bits = bytearray((self.m + 7) // 8)

    def _positions(self, item):
        d = hashlib.md5(item.encode()).digest()
        a, b = int.from_bytes(d[:8], "big"), int.from_bytes(d[8:], "big")
        return [(a + i * b) % self.m for i in range(self.k)]

    def add(self, item):
        for p in self._positions(item):
            self.bits[p // 8] |= 1 << (p % 8)

    def __contains__(self, item):
        return all(self.bits[p // 8] >> (p % 8) & 1 for p in self._positions(item))


def candidate(i):
    return f"U{i:07d}/2026"


def penetration(mode, lookups=200_000, invalid_share=0.2, invalid_pool=None, fp_rate=0.01, seed=421):
    """Lookups by candidate number; a share are numbers that do not exist
    (typing mistakes and scrapers). mode: 'plain', 'negative' (cache 'not
    found' too), 'bloom' (a Bloom filter of real numbers answers first).
    With invalid_pool, the wrong numbers come from that many common mistakes,
    so they repeat. Returns database queries."""
    rng = random.Random(seed)
    cache, db = set(), 0
    bloom = None
    if mode == "bloom":
        bloom = Bloom(CANDIDATES, fp_rate)
        for i in range(CANDIDATES):
            bloom.add(candidate(i))
    for _ in range(lookups):
        if rng.random() < invalid_share:
            n = CANDIDATES + rng.randrange(invalid_pool) if invalid_pool else rng.randrange(CANDIDATES, 10_000_000)
            key = f"U{n:07d}/2026"                                       # no such candidate
        else:
            key = candidate(min(int(rng.paretovariate(1.2)) * 7 % CANDIDATES, CANDIDATES - 1))
        if bloom is not None and key not in bloom:
            continue                                  # certainly not a candidate: no query
        if key in cache:
            continue
        db += 1
        exists = int(key[1:8]) < CANDIDATES
        if exists or mode == "negative":
            cache.add(key)
    return db


def avalanche(jitter_s, keys=60_000, ttl=3600, seed=422):
    """60,000 school and candidate pages are cached in the first minute after 10:00.
    They expire ttl seconds later (plus up to jitter_s at random) and are
    rebuilt when next read; reads keep arriving. Returns the database's
    busiest second, and the number of seconds with any rebuild."""
    rng = random.Random(seed)
    expiry = collections.Counter()
    for _ in range(keys):
        cached_at = rng.uniform(0, 60)
        expiry[int(cached_at + ttl + rng.uniform(0, jitter_s))] += 1
    return max(expiry.values()), sum(1 for v in expiry.values() if v > 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 42 lab")
    ap.add_argument("--rps", type=int, default=500, help="requests a second for the summary page in Part A (default 500)")
    ap.add_argument("--invalid", type=float, default=0.2, help="share of lookups for numbers that do not exist (default 0.2)")
    ap.add_argument("--jitter-min", type=float, default=10, help="random extra lifetime, in minutes, in Part C (default 10)")
    args = ap.parse_args()

    print(f"Part A: the summary page, {args.rps:,} requests a second for 2 minutes; lives 30 s; a rebuild takes 2 s")
    for mode, label in (("none", "no protection"), ("lock", "one rebuild at a time"), ("early", "early probabilistic refresh")):
        rebuilds, waited = stampede(mode, rps=args.rps)
        print(f"  {label:28}: {rebuilds:5,} database rebuilds; {waited:5,} requests waited")

    print(f"\nPart B: 200,000 lookups, {args.invalid:.0%} of them for candidate numbers that do not exist")
    for mode, label in (("plain", "cache found results only"), ("negative", "cache 'not found' too"), ("bloom", "Bloom filter first")):
        print(f"  {label:25}: {penetration(mode, invalid_share=args.invalid):7,} database queries")

    print("\nPart C: 60,000 pages cached in the first minute after 10:00, each for an hour")
    for jitter in (0, args.jitter_min * 60):
        peak, spread = avalanche(jitter)
        print(f"  {'no jitter' if jitter == 0 else f'up to {jitter / 60:g} min of jitter':22}: busiest second {peak:4} rebuilds; spread over {spread:,} seconds")
