"""Chapter 73 answer key, exercises 5 to 7, and the limits stated in section 73.7. Run: python -m solutions.ch73_fraud_measurement.extensions"""
import math
import random
from collections import Counter, defaultdict
from statistics import NormalDist

from labs.ch71_fraud_pipeline import pipeline_lab as ch71
from labs.ch73_fraud_measurement import measure_lab as lab
from labs.fraud import data, model


def lucky_seed(resamples=200):
    """ex5: Chapter 71's promotion of seed 10 over seed 0, with an interval."""
    d = ch71.snapshot()
    z = {}
    for seed in (0, 10):
        m = model.Logistic(seed=seed).fit(d["train"]["X"], d["train"]["y"])
        z[seed] = m.decision(d["test"]["X"])
    y = d["test"]["y"]
    diff = lab.bootstrap(y, z[10], z[0], resamples=resamples)
    return model.pr_auc(y, z[10]) - model.pr_auc(y, z[0]), lab.interval(diff)


def per_customer(salts=200, flags=None):
    """ex6: the A/A test analysed per customer (each customer's flag rate,
    compared between arms), matching the unit of assignment."""
    flags = flags or lab.daily_flags()
    total = {}
    for day in flags:
        for c, (f, n) in day.items():
            a, b = total.get(c, (0, 0))
            total[c] = (a + f, b + n)
    sig = 0
    for salt in range(salts):
        groups = [[], []]
        for c, (f, n) in total.items():
            groups[lab.arm(c, salt)].append(f / n)
        means = [sum(g) / len(g) for g in groups]
        var = [sum((v - mu) ** 2 for v in g) / (len(g) - 1) for g, mu in zip(groups, means)]
        z = (means[0] - means[1]) / math.sqrt(var[0] / len(groups[0]) + var[1] / len(groups[1]))
        sig += 2 * (1 - NormalDist().cdf(abs(z))) < 0.05
    return sig / salts


def corrected_peeking(salts=200, looks=30, flags=None):
    """ex7: look every day but require p < 0.05 / 30 each time (Bonferroni)."""
    return lab.aa_tests(salts, flags=flags, alpha_each_day=0.05 / looks)


def by_customer(resamples=1000, seed=73, threshold=0.030):
    """The lab's limits, measured: redraw customers, not transactions, for the
    Part A intervals, and for the gap in precision (quiet minus busy)."""
    d, sc = lab.scores()
    txns, y = d["test"]["txns"], d["test"]["y"]
    n = len(y)
    order = {e: sorted(range(n), key=lambda i: -sc[e][0][i]) for e in sc}
    rows = defaultdict(list)
    for i, x in enumerate(txns):
        rows[x.sender].append(i)
    customers = list(rows)

    network, meta, _ = data.load()
    before = Counter(x.sender for x in network if x.day < 30)
    alarms = {"quiet": [], "busy": []}                    # per customer: (alarms, right alarms)
    for c, idx in rows.items():
        if c not in meta["mules"] and meta["signup"][c] <= 0:
            hit = [i for i in idx if sc[3][1][i] >= threshold]
            alarms["quiet" if before[c] < 20 else "busy"].append((len(hit), sum(y[i] for i in hit)))

    rng = random.Random(seed)
    three, gap, precision = [], [], []
    for _ in range(resamples):
        w = [0] * n
        for c in rng.choices(customers, k=len(customers)):
            for i in rows[c]:
                w[i] += 1
        a, b = (lab.weighted_pr_auc(order[e], y, w) for e in (3, 6))
        three.append(a)
        gap.append(b - a)
        p = {}
        for g, per in alarms.items():
            shown, right = (sum(v) for v in zip(*rng.choices(per, k=len(per))))
            p[g] = right / shown if shown else 0.0
        precision.append(p["quiet"] - p["busy"])
    return {"victims": len({x.sender for x, f in zip(txns, y) if f}), "pr_auc": lab.interval(sorted(three)),
            "six_minus_three": lab.interval(sorted(gap)), "precision_gap": lab.interval(sorted(precision))}


if __name__ == "__main__":
    point, (lo, hi) = lucky_seed()
    print(f"ex5 seed 10 minus seed 0 on days 30-37: {point:+.4f}, 95% interval {lo:+.4f} to {hi:+.4f}")
    flags = lab.daily_flags()
    print(f"ex6 A/A analysed per customer: {per_customer(flags=flags):.1%} significant")
    end, peek = corrected_peeking(flags=flags)
    print(f"ex7 daily looks at p < 0.05/30: {peek:.1%} significant (once at the end, p < 0.05: {end:.1%})")
    r = by_customer()
    print(f"limits, redrawing customers ({r['victims']} victims): PR-AUC {r['pr_auc'][0]:.3f} to {r['pr_auc'][1]:.3f}; "
          f"6 minus 3 epochs {r['six_minus_three'][0]:+.3f} to {r['six_minus_three'][1]:+.3f}; "
          f"precision, quiet minus busy {100 * r['precision_gap'][0]:+.0f} to {100 * r['precision_gap'][1]:+.0f} points")
    d, sc = lab.scores()
    for seed in (73, 1, 2, 3):
        g = lab.group_errors(d["test"]["txns"], sc[3][1], seed=seed)
        lo, hi = lab.interval(sorted(q - b for q, b in zip(g["new"]["rates"], g["busy"]["rates"])))
        print(f"limits, new minus busy false alarms, seed {seed}: {100 * lo:+.2f} to {100 * hi:+.2f} points")
