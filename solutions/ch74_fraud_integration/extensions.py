"""Chapter 74 answer key, exercises 5 to 7. Run: python -m solutions.ch74_fraud_integration.extensions"""
import math

from labs.ch74_fraud_integration import integration_lab as lab


def timeouts(values=(50, 100, 200, 300, 500)):
    """ex5: late share and cost with the rules fallback, for several timeouts."""
    out = []
    for t in values:
        stats, costs = lab.part_a(t)
        out.append((t, stats["late"] / stats["n"], costs["rules"][0]))
    return out


def prefetch(miss_new=0.02):
    """ex6: look up the recipient's features when the payment form opens, so
    a first payment misses the cache only `miss_new` of the time."""
    old = lab.MISS_NEW
    lab.MISS_NEW = miss_new
    try:
        stats, costs = lab.part_a(100)
        _, used, _ = lab.part_c(100)
    finally:
        lab.MISS_NEW = old
    return stats["late"], stats["p99"], costs["rules"][0], used


def own_threshold(z_stop=3.29):
    """ex7: give version 2 its own threshold, chosen so that it raises as many
    alerts as version 1 on days 30-44; then run the shadow comparison."""
    st = lab.setup()
    old, thr, y = st["s"], st["thr"], st["d"]["test"]["y"]
    v2, _ = lab.versions()
    target = sum(p >= thr for p in old)
    t2 = sorted(v2, reverse=True)[target - 1]
    caught = sum(1 for p, t in zip(v2, y) if t and p >= t2)
    txns = st["d"]["test"]["txns"]
    ends = set(lab.hourly(txns))
    b = c = 0
    stop = None
    for i, x in enumerate(txns):
        b += v2[i] >= t2 and old[i] < thr
        c += old[i] >= thr and v2[i] < t2
        if stop is None and i in ends and b + c and abs(b - c) / math.sqrt(b + c) > z_stop:
            stop = int(x.t) - 30 * 24 + 1
    return t2, sum(p >= t2 for p in v2), caught, b, c, stop


if __name__ == "__main__":
    for t, late, cost in timeouts():
        print(f"ex5 timeout {t:3} ms: {late:.2%} late; cost with the rules fallback {cost:,.0f}")
    late, p99, cost, used = prefetch()
    print(f"ex6 prefetching recipients: {late} late at 100 ms; p99 {p99:.1f} ms; cost {cost:,.0f}; error budget used {used:.0%}")
    t2, alerts, caught, b, c, stop = own_threshold()
    print(f"ex7 version 2 at its own threshold {t2:.3f}: {alerts} alerts, {caught} frauds caught; "
          f"only v2 alerts {b}, only v1 {c}; shadow stops it: {'never' if stop is None else f'after {stop} h'}")
