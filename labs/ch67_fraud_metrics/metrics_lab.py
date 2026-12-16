"""Chapter 67 lab: metrics and loss functions for rare fraud.

Train on days 0-29, test on days 30-44. Part A shows why accuracy and ROC-AUC
flatter a fraud model and PR-AUC does not. Part B trains with three losses.
Part C chooses the threshold by expected cost.
"""
import argparse

from labs.fraud import data, model


def part_a(d):
    y = d["test"]["y"]
    s = model.Logistic().fit(d["train"]["X"], d["train"]["y"]).score(d["test"]["X"])
    allow_all = 1 - sum(y) / len(y)
    flagged = [p >= 0.5 for p in s]
    acc = sum(f == bool(t) for f, t in zip(flagged, y)) / len(y)
    return allow_all, acc, model.roc_auc(y, s), model.pr_auc(y, s), sum(y) / len(y), s


def part_b(d, friction=500.0, pos_weight=50.0):
    """Ranking metrics use the model's linear score: probabilities of very
    likely frauds round to exactly 1.0 and would lose their order."""
    out = []
    for loss in ("log", "weighted", "focal"):
        m = model.Logistic(loss=loss, pos_weight=pos_weight).fit(d["train"]["X"], d["train"]["y"])
        s, z = m.score(d["test"]["X"]), m.decision(d["test"]["X"])
        cost, thr, caught, fp = model.best_cost(d["test"]["y"], s, d["test"]["amount"], friction)
        out.append((loss, model.pr_auc(d["test"]["y"], z), model.roc_auc(d["test"]["y"], z), cost, thr, caught, fp))
    return out


def cost_at(y, s, amounts, threshold, friction=500.0):
    tp, fp, fn = model.at_threshold(y, s, threshold)
    missed = sum(a for t, p, a in zip(y, s, amounts) if t and p < threshold)
    return missed + fp * friction, tp, fp


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 67 lab")
    ap.add_argument("--friction", type=float, default=500, help="cost of flagging an honest transaction (default 500)")
    ap.add_argument("--pos-weight", type=float, default=50, help="weight of a fraud in the weighted loss (default 50)")
    args = ap.parse_args()

    d = data.split()
    allow_all, acc, roc, pr, base, s = part_a(d)
    print(f"Part A: test days 30-44, {len(d['test']['y']):,} transactions, {sum(d['test']['y'])} frauds")
    print(f"  accuracy of allowing everything     : {allow_all:.2%}")
    print(f"  accuracy of the model at 0.5        : {acc:.2%}")
    print(f"  ROC-AUC {roc:.4f}; PR-AUC {pr:.3f} (a random score's PR-AUC is the fraud rate, {base:.4f})")

    print(f"\nPart B: three losses; cost = missed fraud + {args.friction:,.0f} per honest transaction flagged")
    for loss, pr, roc, cost, thr, caught, fp in part_b(d, args.friction, args.pos_weight):
        print(f"  {loss:8}: PR-AUC {pr:.3f}; ROC-AUC {roc:.4f}; best cost {cost:9,.0f} at threshold {thr:.3f} "
              f"({caught} frauds caught, {fp} honest flagged)")

    y, amounts = d["test"]["y"], d["test"]["amount"]
    print("\nPart C: the plain model's cost at several thresholds")
    for thr in (0.01, 0.03, 0.1, 0.3, 0.5, 0.9):
        cost, tp, fp = cost_at(y, s, amounts, thr, args.friction)
        print(f"  threshold {thr:4}: cost {cost:9,.0f}; {tp} frauds caught; {fp} honest flagged")
