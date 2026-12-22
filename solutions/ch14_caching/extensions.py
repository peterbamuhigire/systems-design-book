"""Chapter 14 answer key, exercises 5 to 7, and the cache chosen in Table 14.4. Run: python -m solutions.ch14_caching.extensions"""
import bisect
import collections
import random

from labs.ch14_caching import fare_cache_lab as lab


def invalidation_run(lookups, changes, capacity=400, hours=24):
    """Exercise 5: hit ratio when a fare change deletes the cached entry at once, so no answer is stale."""
    step = hours * 3600 / len(lookups)
    cache = collections.OrderedDict()
    hits = 0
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
    return hits / len(lookups)


def shifted(n=200_000, seed=18):
    """Exercise 6: popularity reshuffled halfway through."""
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
    """Exercise 7: new entries wait in a small probation queue; a second hit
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


def lfu_ttl_run(ttl_s, lookups, changes, capacity=100, hours=24):
    """Table 14.4: LFU with a TTL. Returns the hit ratio and the share of all answers that were stale."""
    step = hours * 3600 / len(lookups)
    cache, counts = collections.OrderedDict(), collections.Counter()   # cache: route -> fetch time
    hits = stale = 0
    for i, k in enumerate(lookups):
        now = i * step
        counts[k] += 1
        fetched = cache.get(k)
        if fetched is not None and now - fetched < ttl_s:
            hits += 1
            stale += bisect.bisect_right(changes[k], now) > bisect.bisect_right(changes[k], fetched)
            continue
        if fetched is None and len(cache) >= capacity:
            del cache[min(cache, key=counts.__getitem__)]
        cache[k] = now
    return hits / len(lookups), stale / len(lookups)


if __name__ == "__main__":
    look = lab.zipf_lookups(200_000); changes = lab.fare_changes()
    print(f"ex5 invalidation: hit ratio {invalidation_run(look, changes):.1%}")
    hit, stale = lfu_ttl_run(300, look, changes)
    print(f"Table 14.4, 100 entries, LFU, 5-minute TTL: hit ratio {hit:.1%}, stale {stale:.2%}, "
          f"mean {hit * 1 + (1 - hit) * 20:.1f} ms")
    s = shifted()
    for p in ("LRU", "LFU"):
        w = windowed_hits(p, s)
        print(f"ex6 {p}: before shift {w[9]:.1%}; windows after shift " + ", ".join(f"{x:.0%}" for x in w[10:15]) + f"; last {w[-1]:.1%}")
    scanned = lab.with_scans(look)
    print(f"ex7 on Part B: LRU {lab.simulate('LRU', scanned, 100):.1%}, SLRU {slru(scanned):.1%}, "
          f"plain searches: LRU {lab.simulate('LRU', look, 100):.1%}, SLRU {slru(look):.1%}")
