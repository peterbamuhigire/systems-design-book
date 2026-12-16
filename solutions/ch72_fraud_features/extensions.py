"""Chapter 72 answer key, exercises 4 to 6. Run: python -m solutions.ch72_fraud_features.extensions"""
from labs.ch72_fraud_features import feature_lab as lab
from labs.fraud import data, model


def _model_and_test():
    d = data.split()
    m = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
    thr = model.best_cost(d["test"]["y"], m.score(d["test"]["X"]), d["test"]["amount"])[1]
    return d, m, thr


def stale_by_kind():
    """ex4: frauds caught by kind, with correct and with stale account ages."""
    d, m, thr = _model_and_test()
    txns, _, _ = data.load()
    idx = [i for i, x in enumerate(txns) if 30 <= x.day < 45]
    out = {}
    for name, skews in (("correct", ()), ("stale", ("stale",))):
        served = lab.served_rows(skews)
        s = m.score(d["scaler"].transform(model.matrix([served[i] for i in idx], data.FEATURES)))
        out[name] = {k: (sum(1 for i, p in zip(idx, s) if txns[i].fraud_kind == k and p >= thr),
                         sum(1 for i in idx if txns[i].fraud_kind == k)) for k in ("takeover", "scam")}
    return out


def stale_affected():
    """ex4: how many test transactions the stale copy changes, and how many are fraud."""
    txns, _, rows = data.load()
    served = lab.served_rows(("stale",))
    idx = [i for i, x in enumerate(txns) if 30 <= x.day < 45 and served[i] != rows[i]]
    return len(idx), sum(txns[i].fraud for i in idx), sum(1 for x in txns if 30 <= x.day < 45 and x.fraud)


def exact_check(samples=(50, 200, 1000)):
    """ex5: the stale skew under a zero tolerance, sampling more or less often."""
    return [(n, *lab.skew_check(sample_every=n, tolerance=0.0, skews=("stale",))) for n in samples]


def retrain_on_mean(friction=500.0):
    """ex6: make 'mean' the definition everywhere: train and serve on it."""
    txns, _, _ = data.load()
    served = lab.served_rows(("mean",))
    split = {}
    for part, (a, b) in (("train", (0, 30)), ("test", (30, 45))):
        idx = [i for i, x in enumerate(txns) if a <= x.day < b]
        split[part] = (model.matrix([served[i] for i in idx], data.FEATURES), [int(txns[i].fraud) for i in idx],
                       [txns[i].amount for i in idx])
    scaler = model.Scaler().fit(split["train"][0])
    m = model.Logistic().fit(scaler.transform(split["train"][0]), split["train"][1])
    X, y, amounts = scaler.transform(split["test"][0]), split["test"][1], split["test"][2]
    cost, thr, caught, fp = model.best_cost(y, m.score(X), amounts, friction)
    return model.pr_auc(y, m.decision(X)), cost, thr, caught, fp


if __name__ == "__main__":
    for name, kinds in stale_by_kind().items():
        print(f"ex4 {name:7} ages: " + "; ".join(f"{k} {c} of {n} caught" for k, (c, n) in kinds.items()))
    n, frauds, total = stale_affected()
    print(f"ex4 the stale copy changes {n} transactions; {frauds} of the {total} frauds are among them")
    for n, checked, flagged in exact_check():
        print(f"ex5 every {n:4}th transaction ({checked} checked), tolerance 0: "
              + (", ".join(f"{f} {r:.1%}" for f, r in flagged.items()) or "no alert"))
    pr, cost, thr, caught, fp = retrain_on_mean()
    print(f"ex6 trained and served on the mean: PR-AUC {pr:.3f}; best cost {cost:,.0f} at {thr:.3f}"
          f" ({caught} caught, {fp} honest flagged)")
