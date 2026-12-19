"""Chapter 75 lab: monitoring a model whose world changes.

The model is trained on days 0-29 and serves days 30-59. On day 45 the
takeover gangs change their habits (Chapter 66): they wait 12 to 48 hours
after the SIM swap before moving money. Part A watches the inputs for drift
with the population stability index (PSI). Part B watches performance, which
can only be measured as frauds are reported, days late. Part C compares
retraining policies, with and without a new feature.
"""
import argparse
import math

from labs.fraud import data, model

THRESHOLD = 0.030          # chosen on days 30-44 in Chapter 67


def deciles(values):
    s = sorted(values)
    return sorted(set(s[len(s) * k // 10] for k in range(1, 10)))


def shares(values, edges):
    counts = [0] * (len(edges) + 1)
    for v in values:
        counts[sum(v > e for e in edges)] += 1
    n = len(values)
    return [(c + 0.5) / (n + 0.5 * len(counts)) for c in counts]


def psi(actual, expected):
    """Population stability index between two lists of bin shares."""
    return sum((a - e) * math.log(a / e) for a, e in zip(actual, expected))


_cache = {}


def deployed():
    """Version 1: trained on days 0-29, scoring days 30-59."""
    if not _cache:
        d = data.split((0, 30), (30, 60))
        m = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
        _cache.update(d=d, m=m, s=m.score(d["test"]["X"]), train_s=m.score(d["train"]["X"]))
    return _cache


def part_a(alarm=0.2):
    """PSI of each feature, and of the score, for each day 30-59 against the
    training days. Returns {name: [daily PSI]} and the alarms raised."""
    st = deployed()
    d = st["d"]
    days = [x.day for x in d["test"]["txns"]]
    out = {}
    columns = [(f, [r[j] for r in d["train"]["X"]], [r[j] for r in d["test"]["X"]]) for j, f in enumerate(data.FEATURES)]
    columns.append(("score", st["train_s"], st["s"]))
    for name, train, test in columns:
        edges = deciles(train)
        base = shares(train, edges)
        out[name] = [psi(shares([v for v, dd in zip(test, days) if dd == day], edges), base) for day in range(30, 60)]
    alarms = {name: [30 + k for k, v in enumerate(vals) if v > alarm] for name, vals in out.items()}
    return out, {k: v for k, v in alarms.items() if v}


def first_payment_share(spans=((0, 30), (30, 45), (45, 60))):
    """Share of transactions that are a first payment to a recipient, by span
    of days. The record of who has paid whom starts empty on day 0."""
    txns, _, rows = data.load()
    out = []
    for a, b in spans:
        idx = [i for i, x in enumerate(txns) if a <= x.day < b]
        out.append(sum(rows[i]["new_recipient"] for i in idx) / len(idx))
    return out


def part_b(window=5, lag=3):
    """Recall of version 1 per 5-day window of transactions: as known `lag`
    days after the window ends (only frauds reported by then), and final.
    Also takeovers caught, final."""
    st = deployed()
    txns, s = st["d"]["test"]["txns"], st["s"]
    out = []
    for w0 in range(30, 60, window):
        frauds = [(x, p) for x, p in zip(txns, s) if x.fraud and w0 <= x.day < w0 + window]
        known = [(x, p) for x, p in frauds if x.reported_at <= (w0 + window + lag) * 24]
        tk = [(x, p) for x, p in frauds if x.fraud_kind == "takeover"]
        out.append((w0, len(known), sum(p >= THRESHOLD for _, p in known), len(frauds),
                    sum(p >= THRESHOLD for _, p in frauds), len(tk),
                    sum(p >= THRESHOLD for _, p in tk)))
    return out


FEATURES_V2 = tuple(data.FEATURES) + ("swap_72h",)


def rows_v2():
    """Every transaction's features plus swap_72h: SIM swapped in the 72 hours before."""
    txns, _, rows = data.load()
    out = []
    for x, r in zip(txns, rows):
        r = dict(r)
        r["swap_72h"] = float(x.sim_swap_at is not None and x.t - x.sim_swap_at < 72)
        out.append(r)
    return out


def fit(rows, train_days, label_day, features):
    """Train on `train_days` with the labels reported by `label_day`."""
    txns, _, _ = data.load()
    idx = [i for i, x in enumerate(txns) if train_days[0] <= x.day < train_days[1]]
    X = model.matrix([rows[i] for i in idx], features)
    y = [int(txns[i].fraud and txns[i].reported_at <= label_day * 24) for i in idx]
    scaler = model.Scaler().fit(X)
    return scaler, model.Logistic().fit(scaler.transform(X), y), features


def part_c(every=5, friction=500.0, by_window=False):
    """Days 45-59 under three policies: keep version 1 (trained on days 0-29
    with matured labels); retrain every `every` days on all days so far with
    the labels reported so far; and the same with the new feature swap_72h. Returns (cost, caught, honest flagged,
    takeovers caught, takeovers) per policy."""
    txns, _, rows = data.load()
    r2 = rows_v2()
    policies = {
        "keep version 1": lambda day: fit(rows, (0, 30), 45, data.FEATURES),
        f"retrain every {every} days": lambda day: fit(rows, (0, day), day, data.FEATURES),
        "retrain + swap_72h": lambda day: fit(r2, (0, day), day, FEATURES_V2),
    }
    out, windows = {}, {}
    for name, policy in policies.items():
        cost = caught = honest = tk = tk_caught = 0
        windows[name] = []
        for start in range(45, 60, every):
            scaler, m, feats = policy(start)
            src = r2 if feats is FEATURES_V2 else rows
            idx = [i for i, x in enumerate(txns) if start <= x.day < start + every]
            scores = m.score(scaler.transform(model.matrix([src[i] for i in idx], feats)))
            before = tk_caught, tk
            for i, p in zip(idx, scores):
                x, hit = txns[i], p >= THRESHOLD
                if x.fraud:
                    caught += hit
                    cost += 0 if hit else x.amount
                    if x.fraud_kind == "takeover":
                        tk += 1
                        tk_caught += hit
                else:
                    honest += hit
                    cost += friction if hit else 0
            windows[name].append((start, tk_caught - before[0], tk - before[1]))
        out[name] = (cost, caught, honest, tk_caught, tk)
    return (out, windows) if by_window else out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 75 lab")
    ap.add_argument("--alarm", type=float, default=0.2, help="PSI above which a feature raises a drift alarm (default 0.2)")
    ap.add_argument("--lag", type=int, default=3, help="days after a window ends that its recall is first reported (default 3)")
    ap.add_argument("--every", type=int, default=5, help="days between retrainings in Part C (default 5)")
    args = ap.parse_args()

    daily, alarms = part_a(args.alarm)
    print(f"Part A: daily PSI against days 0-29, days 30-59 (alarm above {args.alarm})")
    for name, vals in daily.items():
        if max(vals) > 0.05 or name == "score" or name == "swap_24h":
            print(f"  {name:22}: days 30-44 max {max(vals[:15]):.3f}; days 45-59 max {max(vals[15:]):.3f}")
    sh = first_payment_share()
    print(f"  first payments: {sh[0]:.1%} of transactions on days 0-29, {sh[1]:.1%} on 30-44, {sh[2]:.1%} on 45-59")
    print("  alarms: " + ("; ".join(f"{k} on days {', '.join(map(str, v))}" if len(v) <= 6
                                    else f"{k} on {len(v)} of 30 days, from day {v[0]}" for k, v in alarms.items()) or "none"))

    print(f"\nPart B: recall of version 1 by 5-day window, as known {args.lag} days later and final")
    for w0, nk, ck, n, c, ntk, ctk in part_b(lag=args.lag):
        early = f"{ck}/{nk} = {ck / nk:.0%}" if nk else "no frauds reported yet"
        print(f"  days {w0}-{w0 + 4}: known then {early:16}; final {c}/{n} = {c / n:.0%}; takeovers {ctk}/{ntk}")

    print(f"\nPart C: days 45-59 under three policies (threshold {THRESHOLD})")
    for name, (cost, caught, honest, tkc, tk) in part_c(args.every).items():
        print(f"  {name:22}: cost {cost:9,.0f}; {caught:3} caught, {honest:3} honest flagged; takeovers {tkc}/{tk}")
