"""Chapter 68 answer key, exercises 4 to 6. Run: python -m solutions.ch68_fraud_dataset.extensions"""
import statistics

from labs.ch68_fraud_dataset import dataset_lab as lab
from labs.fraud import data, model


def maturity(values=(7, 14, 21)):
    """ex4: how many days of labels to leave out before training."""
    out = []
    for m in values:
        row = lab.label_delay(30, m)[2]
        out.append((m, row[1], row[2], row[4]))
    return out


def later_snapshot():
    """ex5: train at day 45 instead of day 30: how many frauds are still unreported?"""
    return [(name, frauds, hidden) for name, _, frauds, hidden, _ in lab.label_delay(45, 14)]


def whole_period_median():
    """ex6: 'amount compared with usual' computed against the customer's median
    over all 60 days (the extract) instead of their past transactions."""
    txns, _, rows = data.load()
    by_customer = {}
    for x in txns:
        by_customer.setdefault(x.sender, []).append(x.amount)
    median = {c: statistics.median(v) for c, v in by_customer.items()}
    leaky_rows = [dict(r, amount_vs_usual=min(20.0, x.amount / median[x.sender])) for x, r in zip(txns, rows)]
    idx = {p: [i for i, x in enumerate(txns) if a <= x.day < b] for p, (a, b) in (("train", (0, 30)), ("test", (30, 45)))}
    y = {p: [int(txns[i].fraud) for i in idx[p]] for p in idx}
    Xtr = model.matrix([leaky_rows[i] for i in idx["train"]], data.FEATURES)
    sc = model.Scaler().fit(Xtr)
    m = model.Logistic().fit(sc.transform(Xtr), y["train"])
    offline = model.pr_auc(y["test"], m.score(sc.transform(model.matrix([leaky_rows[i] for i in idx["test"]], data.FEATURES))))
    production = model.pr_auc(y["test"], m.score(sc.transform(model.matrix([rows[i] for i in idx["test"]], data.FEATURES))))
    return offline, production


if __name__ == "__main__":
    for m, n, frauds, pr in maturity():
        print(f"ex4 leave out the last {m:2} days: {n:,} rows, {frauds} frauds; PR-AUC {pr:.3f}")
    for name, frauds, hidden in later_snapshot():
        print(f"ex5 day 45, labels {name:22}: {frauds} labelled fraud, {hidden} frauds labelled honest")
    off, prod = whole_period_median()
    print(f"ex6 usual amount from the whole extract: offline PR-AUC {off:.3f}; on production's features {prod:.3f}")
