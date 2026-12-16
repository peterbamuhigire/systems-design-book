"""Chapter 14 answer key, exercises 4 to 6. Run: python -m solutions.ch14_caching.extensions"""
import bisect
import collections
import random

from labs.ch14_caching import fare_cache_lab as lab


def invalidation_run(lookups, changes, capacity=400, hours=24):
    """Exercise 4: 1-day TTL, but a fare change deletes the cached entry."""
    step = hours * 3600 / len(lookups)
    cache = collections.OrderedDict()
    hits = stale = 0
    for i, k in enumerate(lookups):
        now = i * step
        fetched = cache.get(k)
        if fetched is not None:
            ch = changes[k]
            if bisect.bisect_right(ch, now) > bisect.bisect_right(ch, fetched):
                del cache[k]                      # invalidated when the fare changed
                fetched = None
        if fetched is not None:
            hits += 1
            cache.move_to_end(k)
            continue
        if len(cache) >= capacity:
            cache.popitem(last=False)
        cache[k] = now
    return hits / len(lookups), stale / len(lookups)


def shifted(n=200_000, seed=18):
    """Exercise 5: popularity reshuffled halfway through."""
    a = lab.zipf_lookups(n // 2, seed=14)
    rng = random.Random(seed)
    perm = list(range(lab.ROUTES)); rng.shuffle(perm)
    b = [perm[k] for k in lab.zipf_lookups(n // 2, seed=19)]
    return a + b


def windowed_hits(policy, lookups, capacity=100, window=10_000):
    cache, counts, out, hits = collections.OrderedDict(), collections.Counter(), [], 0
    for i, k in enumerate(lookups, 1):
        counts[k] += 1
        if k in cache:
            hits += 1
            if policy == "LRU":
                cache.move_to_end(k)
        else:
            if len(cache) >= capacity:
                if policy == "LRU":
                    cache.popitem(last=False)
                else:
                    del cache[min(cache, key=counts.__getitem__)]
            cache[k] = True
        if i % window == 0:
            out.append(hits / window); hits = 0
    return out


def slru(lookups, capacity=100, probation_share=0.2):
    """Exercise 6: new entries wait in a small probation queue; a second hit
    promotes them to the protected LRU area."""
    p_cap = max(1, int(capacity * probation_share)); m_cap = capacity - p_cap
    probation, main = collections.OrderedDict(), collections.OrderedDict()
    hits = 0
    for k in lookups:
        if k in main:
            hits += 1; main.move_to_end(k)
        elif k in probation:
            hits += 1; del probation[k]
            if len(main) >= m_cap:
                old, _ = main.popitem(last=False)
                if len(probation) >= p_cap:
                    probation.popitem(last=False)
                probation[old] = True                 # demoted, not dropped
            main[k] = True
        else:
            if len(probation) >= p_cap:
                probation.popitem(last=False)
            probation[k] = True
    return hits / len(lookups)


if __name__ == "__main__":
    look = lab.zipf_lookups(200_000); changes = lab.fare_changes()
    h, st = invalidation_run(look, changes)
    print(f"ex4 invalidation + 1-day TTL: hit ratio {h:.1%}, stale {st:.2%}")
    s = shifted()
    for p in ("LRU", "LFU"):
        w = windowed_hits(p, s)
        print(f"ex5 {p}: before shift {w[9]:.1%}; windows after shift " + ", ".join(f"{x:.0%}" for x in w[10:15]) + f"; last {w[-1]:.1%}")
    scanned = lab.with_scans(look)
    print(f"ex6 on Part B: LRU {lab.simulate('LRU', scanned, 100):.1%}, SLRU {slru(scanned):.1%}, "
          f"plain searches: LRU {lab.simulate('LRU', look, 100):.1%}, SLRU {slru(look):.1%}")
