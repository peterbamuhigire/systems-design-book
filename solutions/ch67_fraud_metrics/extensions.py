"""Chapter 67 answer key, exercises 5 to 7. Run: python -m solutions.ch67_fraud_metrics.extensions"""
from labs.fraud import data, model


def pos_weights(values=(1, 10, 50, 200)):
    """ex5: how much to weight each fraud in the loss."""
    d = data.split()
    out = []
    for w in values:
        m = model.Logistic(loss="weighted", pos_weight=w).fit(d["train"]["X"], d["train"]["y"])
        s, z = m.score(d["test"]["X"]), m.decision(d["test"]["X"])
        out.append((w, model.pr_auc(d["test"]["y"], z), model.best_cost(d["test"]["y"], s, d["test"]["amount"])[0]))
    return out


def gammas(values=(0.0, 1.0, 2.0, 5.0)):
    """ex6: focal loss's gamma; 0 is log loss weighted by alpha."""
    d = data.split()
    out = []
    for g in values:
        m = model.Logistic(loss="focal", gamma=g).fit(d["train"]["X"], d["train"]["y"])
        out.append((g, model.pr_auc(d["test"]["y"], m.decision(d["test"]["X"]))))
    return out


def frictions(values=(100, 500, 2000)):
    """ex7: the best threshold moves with the cost of a false alarm."""
    d = data.split()
    s = model.Logistic().fit(d["train"]["X"], d["train"]["y"]).score(d["test"]["X"])
    return [(f, *model.best_cost(d["test"]["y"], s, d["test"]["amount"], f)) for f in values]


if __name__ == "__main__":
    for w, pr, cost in pos_weights():
        print(f"ex5 fraud weight {w:3}: PR-AUC {pr:.3f}; best cost {cost:,.0f}")
    for g, pr in gammas():
        print(f"ex6 focal gamma {g:g}: PR-AUC {pr:.3f}")
    for f, cost, thr, caught, fp in frictions():
        print(f"ex7 friction {f:4}: best threshold {thr:.3f}; {caught} caught, {fp} honest flagged; cost {cost:,.0f}")
