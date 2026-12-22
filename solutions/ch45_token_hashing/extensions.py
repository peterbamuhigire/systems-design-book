"""Chapter 45 answer key, exercises 5 to 7. Run: python -m solutions.ch45_token_hashing.extensions"""
import collections

from labs.ch45_token_hashing import hashing_lab as lab


def server_fails(vnodes_list=(1, 100), dead="s3"):
    """ex5: one server fails; its meters go to the next server on the ring. How
    many servers receive how many meters, and how loaded is the busiest afterwards?"""
    keys = lab.meters()
    eight = {f"s{i}": 1 for i in range(8)}
    out = []
    for v in vnodes_list:
        before = lab.Ring(eight, v)
        after = lab.Ring({s: 1 for s in eight if s != dead}, v)
        receivers = collections.Counter(after.owner(k) for k in keys if before.owner(k) == dead)
        load = collections.Counter(after.owner(k) for k in keys)
        out.append((v, len(receivers), sum(receivers.values()), max(load.values()) / (len(keys) / 7)))
    return out


def ring_sizes(vnodes_list=(10, 50, 100, 200, 500)):
    """ex6: points kept by every client against evenness."""
    keys = lab.meters()
    eight = {f"s{i}": 1 for i in range(8)}
    out = []
    for v in vnodes_list:
        ring = lab.Ring(eight, v)
        out.append((v, len(ring.points), lab.imbalance({k: ring.owner(k) for k in keys})))
    return out


def bounds(cs=(1.05, 1.1, 1.25, 1.5, 2.0)):
    """ex7: the bound c against the share of requests sent elsewhere (losing their cached state)."""
    keys = lab.meters()
    reqs = lab.busy_requests(keys)
    ring = lab.Ring({f"s{i}": 1 for i in range(8)}, 10)
    return [(c, *lab.bounded_load(ring, reqs, 8, c)) for c in cs]


if __name__ == "__main__":
    for dead in ("s3", "s4"):
        for v, n, meters, peak in server_fails(dead=dead):
            print(f"ex5 {v:3} virtual node{'s' if v > 1 else ''}: {dead}'s {meters:,} meters go to {n} server{'s' if n > 1 else ''}; "
                  f"busiest server then holds {peak:.2f} x its share")
    for v, pts, imb in ring_sizes():
        print(f"ex6 {v:3} virtual nodes: {pts:,} points on the ring; busiest server {imb:.2f} x its share")
    for c, peak, spilled in bounds():
        print(f"ex7 c = {c:g}: busiest server {peak:.2f} x the average; {spilled:.1%} of requests go elsewhere")
