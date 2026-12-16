"""Chapter 74 lab: putting the model in the payment path.

Every payment waits for the fraud check. Part A simulates the check's latency
(feature lookup, model, network) and asks what to do when it is too slow:
allow the payment, hold it, or fall back to the analysts' rules. Part B rolls
out a faulty model version, first to a small share of customers (a canary),
then in shadow on all traffic, and measures how fast each check stops it,
and whether it also stops harmless changes. Part C turns latency into a
service level objective and an error budget, and shows one bad afternoon
spending most of a month's budget.
"""
import argparse
import hashlib
import math
import random

from labs.ch70_fraud_baselines.baseline_lab import rules_score
from labs.fraud import data, model

FRICTION = 500.0


def latency_ms(rng, slow_share=0.002):
    """One fraud check: feature lookup, model, network. A lookup misses the
    cache `slow_share` of the time and goes to the database."""
    lookup = rng.lognormvariate(math.log(8), 0.5)
    if rng.random() < slow_share:
        lookup += rng.uniform(50, 400)
    return lookup + 3 + rng.lognormvariate(math.log(2), 0.4) + rng.lognormvariate(math.log(4), 0.3)


def percentile(values, q):
    s = sorted(values)
    return s[min(len(s) - 1, int(q * len(s)))]


_setup = {}


def setup():
    """The model trained on days 0-29 and the test days 30-44, with rules."""
    if not _setup:
        d = data.split()
        m = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
        s = m.score(d["test"]["X"])
        thr = model.best_cost(d["test"]["y"], s, d["test"]["amount"])[1]
        _, _, rows = data.load()
        rules = rules_score(d["test"]["txns"], [rows[x.id] for x in d["test"]["txns"]])
        _setup.update(d=d, m=m, s=s, thr=thr, rules=rules)
    return _setup


def cost(flags, d):
    y, amounts = d["test"]["y"], d["test"]["amount"]
    missed = sum(a for t, f, a in zip(y, flags, amounts) if t and not f)
    honest = sum(1 for t, f in zip(y, flags) if f and not t)
    return missed + FRICTION * honest, sum(1 for t, f in zip(y, flags) if t and f), honest


MISS_NEW = 0.3      # a recipient the cache has not seen: the lookup misses this often


def miss_share(row, normal=0.002):
    """Features of a new recipient are not in the cache yet, so lookups for
    first payments miss far more often: slow checks are not random."""
    return MISS_NEW if row["new_recipient"] else normal


def part_a(timeout_ms=100, seed=74):
    """Latency percentiles, and the cost of each fallback when the check
    times out, on days 30-44."""
    st = setup()
    d, s, thr, rules = st["d"], st["s"], st["thr"], st["rules"]
    rows = data.load()[2]
    rng = random.Random(seed)
    lat = [latency_ms(rng, miss_share(rows[x.id])) for x in d["test"]["txns"]]
    late = [ms > timeout_ms for ms in lat]
    out = {}
    for name in ("no timeout", "allow", "hold", "rules"):
        flags = []
        for p, r, is_late in zip(s, rules, late):
            if not is_late or name == "no timeout":
                flags.append(p >= thr)
            else:
                flags.append({"allow": False, "hold": True, "rules": bool(r)}[name])
        out[name] = cost(flags, d)
    waits = [min(ms, timeout_ms) for ms in lat]
    return {"p50": percentile(lat, 0.5), "p99": percentile(lat, 0.99), "p999": percentile(lat, 0.999),
            "max_wait": max(waits), "late": sum(late), "late_frauds": sum(1 for t, l in zip(d["test"]["y"], late) if t and l),
            "n": len(lat)}, out


def arm(customer, salt="canary-1"):
    return int(hashlib.sha256(f"{salt}:{customer}".encode()).hexdigest(), 16) % 10_000 / 10_000


def hourly(txns):
    """Indexes of the last transaction of each hour."""
    return [i for i in range(len(txns)) if i + 1 == len(txns) or int(txns[i + 1].t) != int(txns[i].t)]


def canary(new, share, z_stop=3.29, salt="canary-1"):
    """New scores for `share` of customers, old for the rest. Every hour,
    compare the two groups' alert rates with a two-proportion z-test; stop
    at |z| > z_stop. Returns the hour stopped (from day 30) or None."""
    st = setup()
    txns, old, thr = st["d"]["test"]["txns"], st["s"], st["thr"]
    ends = set(hourly(txns))
    a = [[0, 0], [0, 0]]                               # [alerts, transactions] for stable, canary
    for i, x in enumerate(txns):
        g = arm(x.sender, salt) < share
        a[g][0] += (new[i] if g else old[i]) >= thr
        a[g][1] += 1
        if i in ends and a[0][1] and a[1][1]:
            p = (a[0][0] + a[1][0]) / (a[0][1] + a[1][1])
            se = math.sqrt(p * (1 - p) * (1 / a[0][1] + 1 / a[1][1])) if 0 < p < 1 else 0
            if se and abs(a[1][0] / a[1][1] - a[0][0] / a[0][1]) / se > z_stop:
                return int(x.t) - 30 * 24 + 1
    return None


def shadow(new, z_stop=3.29):
    """The new version scores every transaction without acting. Every hour,
    compare decisions on the same transactions: b = only the new version
    alerts, c = only the old one; stop when |b - c| / sqrt(b + c) > z_stop."""
    st = setup()
    txns, old, thr = st["d"]["test"]["txns"], st["s"], st["thr"]
    ends = set(hourly(txns))
    b = c = 0
    for i, x in enumerate(txns):
        b += new[i] >= thr and old[i] < thr
        c += old[i] >= thr and new[i] < thr
        if i in ends and b + c and abs(b - c) / math.sqrt(b + c) > z_stop:
            return int(x.t) - 30 * 24 + 1
    return None


def versions():
    """Version 2: retrained with class weights (Chapter 67) but shipped with
    version 1's threshold. For comparison, version 1 retrained with seed 1,
    a change that looks harmless."""
    d = setup()["d"]
    v2 = model.Logistic(loss="weighted").fit(d["train"]["X"], d["train"]["y"]).score(d["test"]["X"])
    reseeded = model.Logistic(seed=1).fit(d["train"]["X"], d["train"]["y"]).score(d["test"]["X"])
    return v2, reseeded


def alert_counts():
    """Alerts and frauds caught on days 30-44 at version 1's threshold."""
    st = setup()
    y, thr = st["d"]["test"]["y"], st["thr"]
    v2, reseeded = versions()
    return {name: (sum(p >= thr for p in s), sum(1 for p, t in zip(s, y) if t and p >= thr))
            for name, s in (("version 1", st["s"]), ("version 2", v2), ("reseeded", reseeded))}


def part_b(canary_share=0.05, salts=("canary-1", "canary-2", "canary-3")):
    """Hours until each check stops a change: the faulty version 2; no change
    at all (version 1 on the canary too); and version 1 retrained with
    another seed."""
    st = setup()
    v2, reseeded = versions()
    return {
        "canary, version 2": [canary(v2, canary_share, salt=s) for s in salts],
        "canary, no change": [canary(st["s"], canary_share, salt=s) for s in salts],
        "shadow, version 2": [shadow(v2)],
        "shadow, reseeded": [shadow(reseeded)],
    }


def part_c(timeout_ms=100, slo=0.95, incident=(37 * 24 + 14, 37 * 24 + 17), incident_slow=0.5, seed=75):
    """Per day on days 30-44: share of checks answered by the model within
    `timeout_ms`, with a feature-store incident (cache misses rise to
    `incident_slow`) for three hours on day 37. Returns daily compliance and
    the share of the period's error budget used, in total and by the incident."""
    st = setup()
    txns = st["d"]["test"]["txns"]
    rows = data.load()[2]
    rng = random.Random(seed)
    days, incident_late = {}, 0
    for x in txns:
        during = incident[0] <= x.t < incident[1]
        late = latency_ms(rng, incident_slow if during else miss_share(rows[x.id])) > timeout_ms
        ok, n = days.get(x.day, (0, 0))
        days[x.day] = (ok + (not late), n + 1)
        incident_late += late and during
    total = sum(n for _, n in days.values())
    late = sum(n - ok for ok, n in days.values())
    budget = (1 - slo) * total
    return {k: ok / n for k, (ok, n) in sorted(days.items())}, late / budget, incident_late / budget


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 74 lab")
    ap.add_argument("--timeout-ms", type=float, default=100, help="how long a payment waits for the model (default 100)")
    ap.add_argument("--canary-share", type=float, default=0.05, help="share of customers on the new version (default 0.05)")
    args = ap.parse_args()

    stats, costs = part_a(args.timeout_ms)
    print(f"Part A: {stats['n']:,} checks on days 30-44; latency p50 {stats['p50']:.1f} ms, p99 {stats['p99']:.1f} ms, "
          f"p99.9 {stats['p999']:.1f} ms")
    print(f"  timeout {args.timeout_ms:.0f} ms: {stats['late']} checks too late ({stats['late'] / stats['n']:.2%}), "
          f"{stats['late_frauds']} of them fraud; longest wait {stats['max_wait']:.0f} ms")
    for name, (c, caught, honest) in costs.items():
        label = {"no timeout": "wait for the model", "allow": "late: allow", "hold": "late: hold for review",
                 "rules": "late: use the rules"}[name]
        print(f"  {label:22}: cost {c:9,.0f}; {caught:3} caught, {honest:4} honest flagged")

    print(f"\nPart B: hours until a check stops the change (canary on {args.canary_share:.0%} of customers, "
          f"three customer splits; |z| > 3.29, checked hourly)")
    counts = alert_counts()
    print("  at version 1's threshold: " + "; ".join(f"{k} {a} alerts, {c} frauds caught" for k, (a, c) in counts.items()))
    for name, hours in part_b(args.canary_share).items():
        print(f"  {name:18}: " + ", ".join("never" if h is None else f"{h} h" for h in hours))

    daily, used, by_incident = part_c(args.timeout_ms)
    worst = min(daily, key=daily.get)
    print(f"\nPart C: SLO 95% of checks answered by the model within {args.timeout_ms:.0f} ms, days 30-44")
    print(f"  worst day {worst}: {daily[worst]:.3%}; other days {min(v for k, v in daily.items() if k != worst):.3%} "
          f"or better")
    print(f"  error budget used: {used:.0%}, of which the 3-hour incident on day 37: {by_incident:.0%}")
