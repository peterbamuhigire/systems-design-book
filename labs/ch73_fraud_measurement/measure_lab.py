"""Chapter 73 lab: how sure are we? Confidence intervals and experiments.

Part A puts bootstrap confidence intervals on PR-AUC, and on the difference
between two models scored on the same transactions. Part B asks how long an
online experiment must run to detect a better catch rate. Part C runs A/A
tests (the same model in both arms) to check that the test itself is honest,
and shows what happens when the experimenter looks every day and stops at the
first good-looking result. Part D compares the model's errors between groups
of customers.
"""
import argparse
import hashlib
import math
import random
from collections import Counter
from statistics import NormalDist

from labs.fraud import data, model


def scores():
    """Two models on days 30-44: 3 and 6 epochs, both seed 0 (Chapter 71)."""
    d = data.split()
    out = {}
    for epochs in (3, 6):
        m = model.Logistic(epochs=epochs).fit(d["train"]["X"], d["train"]["y"])
        out[epochs] = (m.decision(d["test"]["X"]), m.score(d["test"]["X"]))
    return d, out


def weighted_pr_auc(order, y, w):
    """PR-AUC when transaction i appears w[i] times; `order` sorts by score,
    highest first (ties are rare for linear scores and ignored here)."""
    hits = seen = ap = 0
    total = sum(w[i] for i in range(len(y)) if y[i])
    for i in order:
        if w[i]:
            seen += w[i]
            if y[i]:
                hits += w[i]
                ap += w[i] * hits / seen
    return ap / total if total else 0.0


def bootstrap(y, a, b=None, resamples=200, seed=73):
    """Resample transactions with replacement (as counts, so each resample
    costs one pass, not a sort). Returns the sorted PR-AUCs of `a`, or of
    a - b when `b` is given (both scored on the same resample)."""
    rng = random.Random(seed)
    n = len(y)
    oa = sorted(range(n), key=lambda i: -a[i])
    ob = sorted(range(n), key=lambda i: -b[i]) if b is not None else None
    out = []
    for _ in range(resamples):
        w = [0] * n
        for _ in range(n):
            w[rng.randrange(n)] += 1
        va = weighted_pr_auc(oa, y, w)
        out.append(va - weighted_pr_auc(ob, y, w) if b is not None else va)
    return sorted(out)


def interval(values, level=0.95):
    lo = values[int(len(values) * (1 - level) / 2)]
    hi = values[int(len(values) * (1 + level) / 2) - 1]
    return lo, hi


def frauds_needed(p0, p1, alpha=0.05, power=0.8):
    """Frauds per arm for a two-sided test of catch rates p0 against p1."""
    za, zb = NormalDist().inv_cdf(1 - alpha / 2), NormalDist().inv_cdf(power)
    return math.ceil((za + zb) ** 2 * (p0 * (1 - p0) + p1 * (1 - p1)) / (p1 - p0) ** 2)


def simulated_power(p0, p1, frauds_per_arm, trials=2000, seed=7):
    """Share of simulated experiments whose difference is significant at 5%."""
    rng = random.Random(seed)
    hits = 0
    for _ in range(trials):
        a = sum(rng.random() < p0 for _ in range(frauds_per_arm))
        b = sum(rng.random() < p1 for _ in range(frauds_per_arm))
        hits += two_proportion_p(a, frauds_per_arm, b, frauds_per_arm) < 0.05
    return hits / trials


def two_proportion_p(a, n, b, m):
    p = (a + b) / (n + m)
    se = math.sqrt(p * (1 - p) * (1 / n + 1 / m)) or 1e-12
    return 2 * (1 - NormalDist().cdf(abs(a / n - b / m) / se))


def arm(key, salt):
    return int(hashlib.sha256(f"{salt}:{key}".encode()).hexdigest(), 16) % 2


def daily_flags(threshold=0.030):
    """Days 30-59 with the model trained on days 0-29: for each day, each
    customer's (honest transactions flagged, honest transactions)."""
    d = data.split((0, 30), (30, 60))
    m = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
    days = {}
    for x, p in zip(d["test"]["txns"], m.score(d["test"]["X"])):
        if not x.fraud:
            f, n = days.setdefault(x.day, {}).get(x.sender, (0, 0))
            days[x.day][x.sender] = (f + (p >= threshold), n + 1)
    return [days[k] for k in sorted(days)]


def aa_tests(salts=200, threshold=0.030, flags=None, alpha_each_day=0.05):
    """A/A tests: the same model in both arms, customers split by a salted
    hash, comparing the share of honest transactions flagged. Returns the
    share of salts 'significant' at 5% when tested once at the end, and when
    tested every day and stopped at the first p < `alpha_each_day`."""
    flags = flags or daily_flags(threshold)
    end = peek = 0
    for salt in range(salts):
        cum = [[0, 0], [0, 0]]
        stopped = False
        for day in flags:
            for c, (f, n) in day.items():
                g = arm(c, salt)
                cum[g][0] += f
                cum[g][1] += n
            p = two_proportion_p(cum[0][0], cum[0][1], cum[1][0], cum[1][1])
            stopped = stopped or p < alpha_each_day
        end += p < 0.05
        peek += stopped
    return end / salts, peek / salts


def group_errors(txns, scores, threshold=0.030, quiet=20, resamples=1000, seed=73):
    """Errors by customer group. 'busy' and 'quiet' customers joined before day
    0 and made at least, or fewer than, `quiet` transactions on days 0-29;
    'new' ones joined later. Mules are left out. 'rates' holds the false-alarm
    rate of each resample; customers are resampled, not transactions, because
    one customer's payments are alike."""
    network, meta, _ = data.load()
    before = Counter(x.sender for x in network if x.day < 30)
    groups = {g: {"per": {}, "frauds": 0, "caught": 0} for g in ("busy", "quiet", "new")}
    for x, p in zip(txns, scores):
        c = x.sender
        if c in meta["mules"]:
            continue
        g = groups["new" if meta["signup"][c] > 0 else "quiet" if before[c] < quiet else "busy"]
        f, n = g["per"].get(c, (0, 0))
        g["per"][c] = (f + (p >= threshold and not x.fraud), n + (not x.fraud))
        g["frauds"] += x.fraud
        g["caught"] += x.fraud and p >= threshold
    rng = random.Random(seed)
    for g in groups.values():
        per = list(g.pop("per").values())
        g["customers"] = len(per)
        g["flagged"], g["honest"] = (sum(v) for v in zip(*per))
        g["rates"] = []
        for _ in range(resamples):
            f, n = (sum(v) for v in zip(*rng.choices(per, k=len(per))))
            g["rates"].append(f / n)
    return groups


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 73 lab")
    ap.add_argument("--resamples", type=int, default=200, help="bootstrap resamples (default 200)")
    ap.add_argument("--lift", type=float, default=0.05, help="improvement in catch rate to detect, e.g. 0.05 for 85%% to 90%% (default 0.05)")
    ap.add_argument("--salts", type=int, default=200, help="A/A tests to run in Part C (default 200)")
    ap.add_argument("--quiet", type=int, default=20, help="transactions in 30 days below which a customer is quiet (default 20)")
    args = ap.parse_args()

    d, sc = scores()
    y = d["test"]["y"]
    print(f"Part A: bootstrap 95% intervals on days 30-44 ({sum(y)} frauds, {args.resamples} resamples)")
    for epochs in (3, 6):
        lo, hi = interval(bootstrap(y, sc[epochs][0], resamples=args.resamples))
        print(f"  {epochs} epochs: PR-AUC {model.pr_auc(y, sc[epochs][0]):.3f}, interval {lo:.3f} to {hi:.3f}")
    diff = bootstrap(y, sc[6][0], sc[3][0], resamples=args.resamples)
    lo, hi = interval(diff)
    point = model.pr_auc(y, sc[6][0]) - model.pr_auc(y, sc[3][0])
    print(f"  6 minus 3 epochs, paired: {point:+.3f}, interval {lo:+.3f} to {hi:+.3f}; "
          f"6 epochs better in {sum(v > 0 for v in diff) / len(diff):.0%} of resamples")

    per_day = sum(y) / 15
    p0 = 0.85
    p1 = min(0.999, p0 + args.lift)
    n = frauds_needed(p0, p1)
    print(f"\nPart B: an online test of catch rate {p0:.0%} against {p1:.0%} (5% significance, 80% power)")
    print(f"  frauds needed per arm: {n}; at {per_day:.1f} frauds a day split in two, about {math.ceil(2 * n / per_day)} days")
    for days in (14, 30, 90):
        k = round(per_day * days / 2)
        print(f"  run for {days:2} days ({k:3} frauds per arm): power {simulated_power(p0, p1, k):.0%}")

    end, peek = aa_tests(args.salts)
    print(f"\nPart C: {args.salts} A/A tests on days 30-59 (same model in both arms; customers split by salted hash)")
    print(f"  tested once, after 30 days : {end:.1%} 'significant' (5% expected)")
    print(f"  tested daily, stop at p<0.05: {peek:.1%} 'significant'")

    print("\nPart D: errors by customer group on days 30-44 (3 epochs, threshold 0.030)")
    groups = group_errors(d["test"]["txns"], sc[3][1], quiet=args.quiet)
    for name, g in groups.items():
        lo, hi = interval(sorted(g["rates"]))
        print(f"  {name:5} {g['customers']:5} customers: {g['flagged']:3} of {g['honest']:6,} honest flagged, "
              f"{g['flagged'] / g['honest']:.2%} ({lo:.2%} to {hi:.2%}); caught {g['caught']} of {g['frauds']}")
    gap = sorted(q - b for q, b in zip(groups["quiet"]["rates"], groups["busy"]["rates"]))
    lo, hi = interval(gap)
    print(f"  quiet minus busy, false alarms: {100 * lo:+.2f} to {100 * hi:+.2f} percentage points")
