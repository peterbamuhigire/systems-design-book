"""Chapter 1 answer key, exercises 4 to 6. Run: python -m solutions.ch01_scalability.extensions"""
import copy
import itertools

from labs.ch01_scalability import usl_lab as lab

NS = [1, 2, 4, 8, 16, 24, 32, 48, 64]


def gap_table():
    """Fit both a kappa = 0 load test (Amdahl) and the lab's kappa = 0.001 test;
    return the relative gap between the two fitted curves at each N."""
    fits = {}
    for kappa in (0.0, 0.001):
        x1, s, k = lab.fit_usl(NS, lab.load_test(NS, kappa=kappa))
        fits[kappa] = (x1, s, k)
    rows = []
    for n in range(1, 65):
        a = lab.usl(n, *fits[0.0])
        u = lab.usl(n, *fits[0.001])
        rows.append((n, (a - u) / a))          # how far below the Amdahl curve the USL curve falls
    return rows, fits


def with_cache():
    tiers = copy.deepcopy(lab.TIERS)
    tiers["db"]["per_instance"] *= 5
    history, outcome = lab.scale_out(tiers, 10**9)
    return tiers, history[-1], outcome


def cheapest(target=2400, prices={"web": 50, "app": 120, "db": 900}):
    best = None
    for w, a, d in itertools.product(range(1, 51), range(1, 51), range(1, 2)):
        caps = {"web": 800 * w, "app": 300 * a, "db": 2500 * d}
        if min(caps.values()) >= target:
            cost = w * prices["web"] + a * prices["app"] + d * prices["db"]
            if best is None or cost < best[0]:
                best = (cost, w, a, d, min(caps.values()))
    return best


if __name__ == "__main__":
    rows, fits = gap_table()
    print("ex4 fitted kappa: %.5f (Amdahl test) and %.5f (USL test)" % (fits[0.0][2], fits[0.001][2]))
    for n, g in rows:
        if n in (8, 16, 24, 32, 64):
            print(f"    N = {n:2}: USL throughput {g:5.1%} below Amdahl")
    first = next(n for n, g in rows if g > 0.20)
    print(f"    the gap first exceeds 20% at N = {first}")
    tiers, (caps, bottleneck), outcome = with_cache()
    print(f"ex5 with the database at x5: {outcome}; app instances {tiers['app']['instances']}, "
          f"capacities {caps}")
    cost, w, a, d, cap = cheapest()
    print(f"ex6 cheapest for 2,400 req/s: {w} web, {a} app, {d} db = ${cost:,} a month (capacity {cap:,})")
