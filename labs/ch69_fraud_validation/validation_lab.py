"""Chapter 69 lab: validating a fraud model so the estimate holds in production.

Part A estimates how a model trained on days 0-44 will do on days 45-59 in
three ways (a random split, a split by customer, a split by time) and
compares each with what actually happens. Part B walks forward through the
data week by week.
"""
import argparse
import random

from labs.fraud import data, model


def fit_score(train_idx, test_idx, rows, y):
    Xtr = model.matrix([rows[i] for i in train_idx], data.FEATURES)
    sc = model.Scaler().fit(Xtr)
    m = model.Logistic().fit(sc.transform(Xtr), [y[i] for i in train_idx])
    s = m.score(sc.transform(model.matrix([rows[i] for i in test_idx], data.FEATURES)))
    return model.pr_auc([y[i] for i in test_idx], s)


def estimates(seed=69):
    """Returns (random split, customer split, time split, truth) PR-AUC."""
    txns, _, rows = data.load()
    y = [int(x.fraud) for x in txns]
    known = [i for i, x in enumerate(txns) if x.day < 45]
    future = [i for i, x in enumerate(txns) if x.day >= 45]
    rng = random.Random(seed)
    shuffled = list(known)
    rng.shuffle(shuffled)
    cut = int(len(shuffled) * 0.7)
    random_est = fit_score(sorted(shuffled[:cut]), sorted(shuffled[cut:]), rows, y)
    senders = sorted({txns[i].sender for i in known})
    held = set(rng.sample(senders, k=len(senders) * 3 // 10))
    by_customer = fit_score([i for i in known if txns[i].sender not in held],
                            [i for i in known if txns[i].sender in held], rows, y)
    by_time = fit_score([i for i in known if txns[i].day < 30],
                        [i for i in known if txns[i].day >= 30], rows, y)
    truth = fit_score(known, future, rows, y)
    return random_est, by_customer, by_time, truth


def walk_forward(first=21, window=7):
    """Train on every day before d, test on [d, d + window), window after window."""
    txns, _, rows = data.load()
    y = [int(x.fraud) for x in txns]
    out = []
    d = first
    while d < data.DAYS:
        train = [i for i, x in enumerate(txns) if x.day < d]
        test = [i for i, x in enumerate(txns) if d <= x.day < d + window]
        if any(y[i] for i in test):                     # a window with no fraud cannot be scored
            out.append((d, sum(y[i] for i in test), fit_score(train, test, rows, y)))
        d += window
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 69 lab")
    ap.add_argument("--first-day", type=int, default=21, help="first test day in Part B (default 21)")
    ap.add_argument("--window-days", type=int, default=7, help="days in each test window in Part B (default 7)")
    args = ap.parse_args()

    r, c, t, truth = estimates()
    print("Part A: how well will a model trained on days 0-44 do on days 45-59?")
    print(f"  estimate from a random 70/30 split     : PR-AUC {r:.3f}")
    print(f"  estimate from a split by customer      : PR-AUC {c:.3f}")
    print(f"  estimate from a split by time (30-44)  : PR-AUC {t:.3f}")
    print(f"  what actually happens on days 45-59    : PR-AUC {truth:.3f}")

    print(f"\nPart B: walking forward, {args.window_days}-day test windows")
    for d, frauds, pr in walk_forward(args.first_day, args.window_days):
        print(f"  train on days 0-{d - 1:2}, test days {d}-{min(d + args.window_days, data.DAYS) - 1}: {frauds:3} frauds; PR-AUC {pr:.3f}")
