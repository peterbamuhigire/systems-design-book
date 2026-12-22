"""Chapter 14 lab: caching bus-fare lookups.

A booking app looks up the fare for one of 2,000 routes on every search. A few
routes (Kampala to Gulu, say) are searched far more than the rest. Part A
compares eviction policies; Part B mixes in a nightly report and separates its
own misses from the harm it does to customers' searches; Part C tunes the time-to-live against fares that change.
"""
import argparse
import bisect
import collections
import random

ROUTES = 2_000


def zipf_lookups(n, s=1.0, seed=14):
    """Route ids drawn with Zipf popularity: route k is searched in proportion to 1/k^s."""
    rng = random.Random(seed)
    weights = [1 / (k ** s) for k in range(1, ROUTES + 1)]
    order = list(range(ROUTES))
    rng.shuffle(order)                         # popular routes are not ids 0, 1, 2...
    return [order[k] for k in rng.choices(range(ROUTES), weights, k=n)]


def with_scans(lookups, every=10_000, scan_len=1_000, seed=15):
    """Every `every` lookups, a report reads `scan_len` rarely used routes once each."""
    rng = random.Random(seed)
    out = []
    for i, r in enumerate(lookups):
        if i and i % every == 0:
            out += rng.sample(range(ROUTES), scan_len)
        out.append(r)
    return out


def customer_hits(flags, every=10_000, scan_len=1_000, first=200):
    """Hit ratios over customers' searches only, from the flags of a `with_scans` run:
    (all of them, the `first` searches after each report)."""
    customers, after_report = flags[:every], []
    for start in range(every, len(flags), every + scan_len):
        block = flags[start + scan_len:start + scan_len + every]
        customers += block
        after_report += block[:first]
    return sum(customers) / len(customers), sum(after_report) / len(after_report)


def hit_flags(policy, lookups, capacity, seed=16):
    """For each lookup in turn, whether the cache answered it."""
    rng = random.Random(seed)
    flags = []
    if policy == "OPT":                       # Belady: evict the entry used furthest in future
        nxt, last = [0] * len(lookups), {}
        for i in range(len(lookups) - 1, -1, -1):
            nxt[i] = last.get(lookups[i], float("inf"))
            last[lookups[i]] = i
        cache = {}                            # key -> next use index
        for i, k in enumerate(lookups):
            flags.append(k in cache)
            if k not in cache and len(cache) >= capacity:
                del cache[max(cache, key=cache.get)]
            cache[k] = nxt[i]
        return flags
    cache = collections.OrderedDict()
    counts = collections.Counter()
    for k in lookups:
        counts[k] += 1
        flags.append(k in cache)
        if k in cache:
            if policy == "LRU":
                cache.move_to_end(k)
            continue
        if len(cache) >= capacity:
            if policy in ("LRU", "FIFO"):
                cache.popitem(last=False)     # LRU: least recent; FIFO: oldest insert
            elif policy == "LFU":
                del cache[min(cache, key=counts.__getitem__)]
            else:                             # Random
                del cache[rng.choice(list(cache))]
        cache[k] = True
    return flags


def simulate(policy, lookups, capacity):
    flags = hit_flags(policy, lookups, capacity)
    return sum(flags) / len(flags)


# Part C: TTL against changing fares ---------------------------------------------
def fare_changes(hours=24, mean_hours_between=6, seed=17):
    """For each route, the sorted times (seconds) at which its fare changes."""
    rng = random.Random(seed)
    out = []
    for _ in range(ROUTES):
        t, times = 0.0, []
        while True:
            t += rng.expovariate(1 / (mean_hours_between * 3600))
            if t > hours * 3600:
                break
            times.append(t)
        out.append(times)
    return out


def ttl_run(ttl_s, lookups, changes, capacity=400, hours=24):
    """LRU cache whose entries expire `ttl_s` seconds after they were fetched.
    A hit is stale if the fare changed after the entry was fetched."""
    step = hours * 3600 / len(lookups)
    cache = collections.OrderedDict()          # route -> fetch time
    hits = stale = 0
    for i, k in enumerate(lookups):
        now = i * step
        fetched = cache.get(k)
        if fetched is not None and now - fetched < ttl_s:
            hits += 1
            cache.move_to_end(k)
            ch = changes[k]
            if bisect.bisect_right(ch, now) > bisect.bisect_right(ch, fetched):
                stale += 1
            continue
        if fetched is None and len(cache) >= capacity:
            cache.popitem(last=False)
        cache[k] = now
        cache.move_to_end(k)
    return hits / len(lookups), stale / len(lookups)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 14 lab")
    ap.add_argument("--capacity", type=int, default=100, help="cache entries for Parts A and B (default 100)")
    ap.add_argument("--zipf", type=float, default=1.0, help="popularity skew s (default 1.0)")
    args = ap.parse_args()
    look = zipf_lookups(200_000, args.zipf)
    policies = ["LRU", "LFU", "FIFO", "Random", "OPT"]
    print(f"Part A: hit ratio, {args.capacity}-entry cache, 2,000 routes, 200,000 searches")
    for p in policies:
        print(f"  {p:7} {simulate(p, look, args.capacity):.1%}")
    scanned = with_scans(look)
    print("\nPart B: the same searches plus a 1,000-route report every 10,000 searches")
    print(f"  {'policy':7} {'all lookups':>12} {'customers only':>15} {'first 200 after a report':>25}")
    for p in policies:
        flags = hit_flags(p, scanned, args.capacity)
        customers, after_report = customer_hits(flags)
        print(f"  {p:7} {sum(flags) / len(flags):>12.1%} {customers:>15.1%} {after_report:>25.1%}")
    changes = fare_changes()
    print("\nPart C: 400-entry LRU cache over a day; fares change about every 6 hours")
    print(f"  {'TTL':>8} {'hit ratio':>10} {'stale answers':>14}")
    for ttl in (60, 300, 1800, 7200, 86400):
        h, st = ttl_run(ttl, look, changes)
        print(f"  {ttl // 60:>5} min {h:>10.1%} {st:>14.2%}")
