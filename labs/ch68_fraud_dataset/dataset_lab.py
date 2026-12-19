"""Chapter 68 lab: building the fraud dataset without leaks.

Part A adds a feature, "a complaint on this account within 7 days", computed
as of each transaction and carelessly from the extract, which already holds
the complaints filed after it, and shows how good each model looks offline and how the careless one does on
what production can actually compute. Part B builds training
labels as they are known on the day the model is trained, when recent fraud
has not been reported yet.
"""
import argparse
import random

from labs.fraud import data, model


def complaint_7d(leaky, seed=68):
    """1 if the sender's account has a complaint on file within 7 days of the
    transaction. Complaints come from fraud reports and, for 1% of honest
    transactions, from ordinary disputes. Point-in-time: only complaints filed
    in the 7 days before the transaction. Leaky: any complaint filed in the 7
    days after it, which is in the extract but not yet in the world."""
    rng = random.Random(seed)
    txns, _, _ = data.load()
    complaints = {}
    for x in txns:
        when = (x.reported_at if x.fraud
                else (x.t + rng.uniform(1, 168) if rng.random() < 0.01 else None))
        if when is not None:
            complaints.setdefault(x.sender, []).append(when)
    out = []
    for x in txns:
        times = complaints.get(x.sender, ())
        if leaky:
            out.append(float(any(x.t <= c <= x.t + 168 for c in times)))
        else:
            out.append(float(any(x.t - 168 <= c <= x.t for c in times)))
    return out


def leakage():
    """Adds 'complaint within 7 days' to the features. Returns PR-AUC for: the
    point-in-time feature; the leaky feature, scored offline on leaky test
    data (the report); the leaky model scored on what production computes."""
    txns, _, rows = data.load()
    names = data.FEATURES + ("complaint_7d",)
    sets = {}
    for leaky in (False, True):
        flag = complaint_7d(leaky)
        full = [dict(r, complaint_7d=f) for r, f in zip(rows, flag)]
        sets[leaky] = {part: [i for i, x in enumerate(txns) if a <= x.day < b]
                       for part, (a, b) in (("train", (0, 30)), ("test", (30, 45)))}
        sets[leaky]["rows"] = full
    y_train = [int(txns[i].fraud) for i in sets[False]["train"]]
    y_test = [int(txns[i].fraud) for i in sets[False]["test"]]
    results, models = [], {}
    for leaky in (False, True):
        rows_ = sets[leaky]["rows"]
        Xtr = model.matrix([rows_[i] for i in sets[leaky]["train"]], names)
        scaler = model.Scaler().fit(Xtr)
        m = model.Logistic().fit(scaler.transform(Xtr), y_train)
        models[leaky] = (m, scaler)
        Xte = model.matrix([rows_[i] for i in sets[leaky]["test"]], names)
        results.append(model.pr_auc(y_test, m.score(scaler.transform(Xte))))
    m, scaler = models[True]
    honest_rows = sets[False]["rows"]
    X_prod = scaler.transform(model.matrix([honest_rows[i] for i in sets[False]["test"]], names))
    results.append(model.pr_auc(y_test, m.score(X_prod)))
    return tuple(results)


def label_delay(snapshot_day=30, maturity_days=14):
    """Train on days before the snapshot with three kinds of label. Returns
    (frauds in training labelled as honest, PR-AUC) for: labels as eventually
    known; labels as known at the snapshot; snapshot labels with the last
    `maturity_days` days left out."""
    d = data.split((0, snapshot_day), (snapshot_day, 45))
    txns = d["train"]["txns"]
    known = [int(x.fraud and x.reported_at <= snapshot_day * 24) for x in txns]
    mature = [x.day < snapshot_day - maturity_days for x in txns]
    out = []
    for name, y, keep in (("eventual", d["train"]["y"], [True] * len(txns)),
                          ("as known", known, [True] * len(txns)),
                          ("as known, mature only", known, mature)):
        X = [r for r, k in zip(d["train"]["X"], keep) if k]
        yy = [t for t, k in zip(y, keep) if k]
        hidden = sum(1 for x, t, k in zip(txns, y, keep) if k and x.fraud and not t)
        s = model.Logistic().fit(X, yy).score(d["test"]["X"])
        out.append((name, len(yy), sum(yy), hidden, model.pr_auc(d["test"]["y"], s)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 68 lab")
    ap.add_argument("--snapshot-day", type=int, default=30, help="day the training data is taken (default 30)")
    ap.add_argument("--maturity-days", type=int, default=14, help="days of labels left to mature (default 14)")
    args = ap.parse_args()

    honest, offline, production = leakage()
    print("Part A: a 'complaint on this account within 7 days' feature, as of the transaction or from the extract")
    print(f"  as of the transaction (point-in-time)     : PR-AUC {honest:.3f}")
    print(f"  as of the extract, offline report         : PR-AUC {offline:.3f}")
    print(f"  that model on what production can compute: PR-AUC {production:.3f}")

    print(f"\nPart B: training on the days before day {args.snapshot_day}, tested on the days after")
    for name, n, frauds, hidden, pr in label_delay(args.snapshot_day, args.maturity_days):
        print(f"  labels {name:22}: {n:7,} rows, {frauds:3} labelled fraud, {hidden:3} frauds labelled honest; "
              f"PR-AUC {pr:.3f}")
