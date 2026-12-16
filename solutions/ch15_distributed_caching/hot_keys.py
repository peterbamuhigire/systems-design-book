"""Chapter 15 answer key, exercise 5: 1% of SIMs make half the lookups."""
import collections
import random

from labs.ch15_distributed_caching import sim_cache_lab as lab


def hot_key_shares(n_keys=100_000, n_lookups=200_000, seed=15, n_hot=None):
    rng = random.Random(seed)
    keys = lab.sim_keys(n_keys)
    hot = keys[: n_hot or n_keys // 100]
    nodes = [f"cache-{i}" for i in range(5)]
    ring = lab.Ring(nodes, 100)
    lookups = collections.Counter()
    for _ in range(n_lookups):
        k = rng.choice(hot) if rng.random() < 0.5 else rng.choice(keys)
        lookups[ring.owner(lab.h(k))] += 1
    key_share = collections.Counter(ring.owner(lab.h(k)) for k in keys)
    busiest = max(lookups, key=lookups.get)
    return busiest, key_share[busiest] / n_keys, lookups[busiest] / n_lookups, max(key_share.values()) / n_keys


if __name__ == "__main__":
    for label, n_hot in (("1% of keys hot", None), ("10 keys hot", 10)):
        node, ks, ls, max_ks = hot_key_shares(n_hot=n_hot)
        print(f"{label:15} busiest node {node}: {ks:.1%} of keys, {ls:.1%} of lookups (even share 20%)")
