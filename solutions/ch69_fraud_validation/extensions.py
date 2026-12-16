"""Chapter 69 answer key, exercises 4 to 6. Run: python -m solutions.ch69_fraud_validation.extensions"""
import random

from labs.ch69_fraud_validation import validation_lab as lab
from labs.fraud import data


def random_seeds(seeds=(1, 2, 3, 4, 5)):
    """ex4: the random-split estimate with five different shuffles."""
    txns, _, rows = data.load()
    y = [int(x.fraud) for x in txns]
    known = [i for i, x in enumerate(txns) if x.day < 45]
    out = []
    for s in seeds:
        rng = random.Random(s)
        sh = list(known)
        rng.shuffle(sh)
        cut = int(len(sh) * 0.7)
        out.append((s, lab.fit_score(sorted(sh[:cut]), sorted(sh[cut:]), rows, y)))
    return out


def two_week_windows():
    """ex5: walk forward with 14-day test windows from day 17."""
    return lab.walk_forward(17, 14)


def sliding_or_expanding(test=(49, 56), lengths=(None, 21, 14)):
    """ex6: train on all earlier days, or only the most recent 21 or 14."""
    txns, _, rows = data.load()
    y = [int(x.fraud) for x in txns]
    test_idx = [i for i, x in enumerate(txns) if test[0] <= x.day < test[1]]
    out = []
    for n in lengths:
        start = 0 if n is None else test[0] - n
        train = [i for i, x in enumerate(txns) if start <= x.day < test[0]]
        out.append(("all earlier days" if n is None else f"last {n} days", lab.fit_score(train, test_idx, rows, y)))
    return out


if __name__ == "__main__":
    for s, pr in random_seeds():
        print(f"ex4 random split, shuffle {s}: PR-AUC {pr:.3f}")
    for d, frauds, pr in two_week_windows():
        print(f"ex5 test days {d}-{min(d + 14, 60) - 1}: {frauds} frauds; PR-AUC {pr:.3f}")
    for name, pr in sliding_or_expanding():
        print(f"ex6 train on {name:16}: PR-AUC {pr:.3f} on days 49-55")
