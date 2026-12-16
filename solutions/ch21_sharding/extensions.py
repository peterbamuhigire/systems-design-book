"""Chapter 21 answer key, exercises 4 to 6. Run: python -m solutions.ch21_sharding.extensions"""
import collections
import random

from labs.ch21_sharding import claims_shard_lab as lab


def packed_map(shards=lab.SHARDS):
    """Load-aware placement: largest district first onto the least-loaded shard."""
    load, place = [0.0] * shards, {}
    for d, w in sorted(lab.DISTRICTS.items(), key=lambda kv: -kv[1]):
        s = min(range(shards), key=load.__getitem__)
        place[d] = s
        load[s] += w
    return place


def compound_place(shards=lab.SHARDS, split=None):
    """District first, then a hash of the member within it. Districts in
    `split` get that many shards each; the rest are packed onto what remains."""
    split = split or {"Kampala": 2, "Wakiso": 2}
    owned, nxt = {}, 0
    for d, k in split.items():
        owned[d] = list(range(nxt, nxt + k))
        nxt += k
    rest = {d: w for d, w in lab.DISTRICTS.items() if d not in split}
    load = {s: 0.0 for s in range(nxt, shards)}
    for d, w in sorted(rest.items(), key=lambda kv: -kv[1]):
        s = min(load, key=load.get)
        owned[d] = [s]
        load[s] += w
    return lambda m, d: owned[d][lab.h(m) % len(owned[d])]


def spreads(place):
    mems = lab.members()
    data = collections.Counter(place(m, d) for m, d in mems)
    busy = collections.Counter(place(m, d) for m, d in lab.claims(mems, outbreak="Gulu"))
    return lab.spread(data), lab.spread(busy)


def scatter_gather_p99(fanout, n=100_000, seed=21):
    """p99 of a query that waits for the slowest of `fanout` shards, each
    answering in a lognormal time with median 20 ms."""
    rng = random.Random(seed)
    t = sorted(max(rng.lognormvariate(3.0, 0.5) for _ in range(fanout)) for _ in range(n))
    return t[len(t) // 2], t[int(0.99 * n)]


if __name__ == "__main__":
    pm = packed_map()
    print("ex4 load-aware placement (largest district onto the emptiest shard): "
          "members %.2f, outbreak claims %.2f" % spreads(lambda m, d: pm[d]))
    print("ex5 district, then member hash; Kampala and Wakiso on 2 shards each: "
          "members %.2f, outbreak claims %.2f" % spreads(compound_place()))
    for f in (1, 8, 16):
        p50, p99 = scatter_gather_p99(f)
        print(f"ex6 query touching {f:2} shard(s): p50 {p50:5.1f} ms, p99 {p99:5.1f} ms")
