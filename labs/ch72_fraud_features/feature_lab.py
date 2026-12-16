"""Chapter 72 lab: features, a feature registry and training-serving skew.

Training computes features in batch with labs/fraud/data.features. Here a
serving service computes them again, one transaction at a time, from its own
code. With no skew the two agree exactly. Three plausible mistakes make them
disagree: counting the sender's transactions since midnight instead of over
the last 24 hours ('day'), taking the mean of past amounts instead of the
median ('mean'), reading the hour in UTC instead of East Africa Time
('utc'), and looking up account ages in a copy of the sign-up table taken at
launch on day 30, so newer accounts get the default age of an old one
('stale'). Part A measures how often each feature differs, Part B what each
mistake costs, Part C a skew check and a registry that refuses a mismatch.
"""
import argparse
import math
from collections import defaultdict, deque

from labs.fraud import data, model

SKEWS = ("day", "mean", "utc", "stale")

# The feature registry: one entry per feature the model may use.
REGISTRY = {
    "log_amount": {"version": 1, "window": "-", "definition": "natural log of the amount"},
    "amount_vs_usual": {"version": 1, "window": "last 50 sends",
                        "definition": "amount / median of the sender's last 50 amounts, capped at 20"},
    "new_recipient": {"version": 1, "window": "all history", "definition": "first p2p send to this recipient"},
    "new_device": {"version": 1, "window": "last send", "definition": "device differs from the sender's last"},
    "swap_24h": {"version": 1, "window": "24 h", "definition": "SIM swapped in the 24 hours before"},
    "sender_24h": {"version": 1, "window": "24 h", "definition": "sender's transactions in the 24 hours before"},
    "recipient_senders_24h": {"version": 1, "window": "24 h", "definition": "distinct senders to the recipient in 24 h"},
    "recipient_age_days": {"version": 1, "window": "-", "definition": "days since the recipient signed up, capped at 900"},
    "night": {"version": 1, "window": "-", "definition": "hour 00:00 to 04:59 East Africa Time"},
    "p2p": {"version": 1, "window": "-", "definition": "person-to-person transfer"},
    "cashout": {"version": 1, "window": "-", "definition": "cash withdrawal at an agent"},
    "merchant": {"version": 1, "window": "-", "definition": "merchant or airtime payment"},
}


class Serving:
    """The serving service's own feature code: state kept in memory, one
    transaction at a time. `skews` switches on the deliberate mistakes."""

    def __init__(self, meta, skews=()):
        self.meta, self.skews = meta, set(skews)
        self.sent_to = defaultdict(set)
        self.last_device = {}
        self.amounts = defaultdict(lambda: deque(maxlen=50))
        self.times = defaultdict(deque)
        self.inbound = defaultdict(deque)

    def features(self, x):
        past = self.amounts[x.sender]
        if not past:
            usual = x.amount
        elif "mean" in self.skews:
            usual = sum(past) / len(past)
        else:
            usual = sorted(past)[len(past) // 2]
        st = self.times[x.sender]
        while st and st[0] < x.t - 24:
            st.popleft()
        if "day" in self.skews:
            midnight = math.floor(x.t / 24) * 24
            count = sum(1 for t in st if t >= midnight)
        else:
            count = len(st)
        if x.kind == "p2p":
            q = self.inbound[x.recipient]
            while q and q[0][0] < x.t - 24:
                q.popleft()
            senders = len({s for _, s in q} | {x.sender})
            signup = self.meta["signup"].get(x.recipient, -900)
            if "stale" in self.skews and signup > 30:
                signup = -900                     # not in the launch-day copy: the default
            age = x.t / 24 - signup
        else:
            senders, age = 0, 900.0
        hour = int((x.t - 3) % 24) if "utc" in self.skews else int(x.t % 24)
        return {
            "log_amount": math.log(x.amount),
            "amount_vs_usual": min(20.0, x.amount / usual),
            "new_recipient": float(x.kind == "p2p" and x.recipient not in self.sent_to[x.sender]),
            "new_device": float(x.sender in self.last_device and x.device != self.last_device[x.sender]),
            "swap_24h": float(x.sim_swap_at is not None and x.t - x.sim_swap_at < 24),
            "sender_24h": float(count),
            "recipient_senders_24h": float(senders),
            "recipient_age_days": min(900.0, max(0.0, age)),
            "night": float(hour < 5),
            "p2p": float(x.kind == "p2p"),
            "cashout": float(x.kind == "cashout"),
            "merchant": float(x.kind in ("merchant", "airtime")),
        }

    def update(self, x):
        if x.kind == "p2p":
            self.sent_to[x.sender].add(x.recipient)
            self.inbound[x.recipient].append((x.t, x.sender))
        self.last_device[x.sender] = x.device
        self.amounts[x.sender].append(x.amount)
        self.times[x.sender].append(x.t)


def served_rows(skews=()):
    """Every transaction's features as the serving service computes them."""
    txns, meta, _ = data.load()
    s = Serving(meta, skews)
    out = []
    for x in txns:
        out.append(s.features(x))
        s.update(x)
    return out


def mismatch(trained, served, idx):
    """Per feature: share of transactions in `idx` whose values differ."""
    return {f: sum(abs(trained[i][f] - served[i][f]) > 1e-9 for i in idx) / len(idx) for f in data.FEATURES}


def part_a(skews=SKEWS):
    txns, _, rows = data.load()
    idx = [i for i, x in enumerate(txns) if 30 <= x.day < 45]
    clean = served_rows(())
    skewed = served_rows(skews)
    return mismatch(rows, clean, idx), mismatch(rows, skewed, idx)


def cost_at(y, s, amounts, threshold, friction=500.0):
    tp, fp, fn = model.at_threshold(y, s, threshold)
    missed = sum(a for t, p, a in zip(y, s, amounts) if t and p < threshold)
    return missed + fp * friction, tp, fp


def part_b(friction=500.0):
    """Train on the batch features and choose the threshold on them, as the
    team did before launch; then score days 30-44 with features from the
    serving code under each mistake, at that same threshold.
    Returns the threshold and (name, PR-AUC, cost, caught, honest flagged) rows."""
    d = data.split()
    m = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
    txns, _, rows = data.load()
    idx = [i for i, x in enumerate(txns) if 30 <= x.day < 45]
    y = [int(txns[i].fraud) for i in idx]
    amounts = [txns[i].amount for i in idx]
    thr = model.best_cost(d["test"]["y"], m.score(d["test"]["X"]), d["test"]["amount"], friction)[1]
    out = []
    for name, skews in (("no skew", ()), ("day", ("day",)), ("mean", ("mean",)), ("utc", ("utc",)), ("stale", ("stale",)),
                         ("all four", SKEWS)):
        served = served_rows(skews)
        X = d["scaler"].transform(model.matrix([served[i] for i in idx], data.FEATURES))
        z, s = m.decision(X), m.score(X)
        out.append((name, model.pr_auc(y, z), *cost_at(y, s, amounts, thr, friction)))
    return thr, out


def skew_check(sample_every=50, tolerance=0.01, skews=SKEWS, days=(30, 37)):
    """Log the served features of every `sample_every`-th transaction in the
    first week after launch, recompute them in batch, and flag features that
    differ more often than `tolerance`."""
    txns, _, rows = data.load()
    idx = [i for i, x in enumerate(txns) if days[0] <= x.day <= days[1]][::sample_every]
    served = served_rows(skews)
    rates = mismatch(rows, served, idx)
    return len(idx), {f: r for f, r in rates.items() if r > tolerance}


def check_versions(model_features, registry=REGISTRY):
    """A model records the feature versions it was trained with; serving
    refuses it if any differ from the registry's."""
    bad = [f for f, v in model_features.items() if registry.get(f, {}).get("version") != v]
    return not bad, bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 72 lab")
    ap.add_argument("--skews", default="day,mean,utc,stale", help="comma-separated mistakes for Parts A and C: day, mean, utc, stale (default all)")
    ap.add_argument("--tolerance", type=float, default=0.01, help="largest share of mismatches the skew check accepts (default 0.01)")
    args = ap.parse_args()
    skews = tuple(s for s in args.skews.split(",") if s)
    unknown = [s for s in skews if s not in SKEWS]
    if unknown:
        ap.error(f"unknown skew {unknown[0]!r}; choose from {', '.join(SKEWS)}")

    clean, skewed = part_a(skews)
    print(f"Part A: share of days 30-44 where serving and training features differ (skews: {', '.join(skews) or 'none'})")
    print(f"  serving code with no skew: {sum(v > 0 for v in clean.values())} features differ")
    for f, r in skewed.items():
        if r > 0:
            print(f"  {f:18}: {r:6.1%}")

    thr, rows = part_b()
    print(f"\nPart B: the model trained on batch features, served at its launch threshold {thr:.3f}")
    for name, pr, cost, caught, fp in rows:
        print(f"  {name:9}: PR-AUC {pr:.3f}; {caught:3} caught, {fp:4} honest flagged; cost {cost:9,.0f}")

    n, flagged = skew_check(tolerance=args.tolerance, skews=skews)
    print(f"\nPart C: skew check on {n} served transactions from days 30-37 (tolerance {args.tolerance:.1%})")
    if flagged:
        for f, r in flagged.items():
            print(f"  ALERT {f}: {r:.1%} differ")
    else:
        print("  no feature differs more often than the tolerance")
    trained_with = {f: REGISTRY[f]["version"] for f in data.FEATURES}
    changed = dict(REGISTRY, sender_24h=dict(REGISTRY["sender_24h"], version=2, window="since midnight"))
    print(f"  model trained with registry versions: deploys = {check_versions(trained_with)[0]}")
    ok, bad = check_versions(trained_with, changed)
    print(f"  after sender_24h is redefined as version 2: deploys = {ok}; mismatched: {', '.join(bad)}")
