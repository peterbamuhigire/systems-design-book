"""Chapter 70 lab: baselines, calibration and error analysis.

Train on days 0-29, test on days 30-44. Part A compares the model with rules
an analyst would write. Part B checks whether scores mean probabilities, and
fixes a model whose scores do not. Part C breaks results down by kind of
fraud and kind of transaction, to see who the model fails.
"""
import argparse
import math

from labs.fraud import data, model


def rules_score(txns, rows):
    """An analyst's rules: SIM swapped in the last day, or a new device, or a
    new recipient receiving over three times the usual amount."""
    return [float(r["swap_24h"] or r["new_device"] or (r["new_recipient"] and r["amount_vs_usual"] > 3))
            for r in rows]


def baselines(friction=500.0):
    d = data.split()
    txns, _, rows = data.load()
    test_rows = [rows[x.id] for x in d["test"]["txns"]]
    y, amounts = d["test"]["y"], d["test"]["amount"]
    out = []
    rule = rules_score(d["test"]["txns"], test_rows)
    single = [r["amount_vs_usual"] for r in test_rows]
    lr = model.Logistic().fit(d["train"]["X"], d["train"]["y"]).score(d["test"]["X"])
    for name, s in (("rules", rule), ("amount vs usual only", single), ("logistic regression", lr)):
        cost, thr, caught, fp = model.best_cost(y, s, amounts, friction)
        out.append((name, model.pr_auc(y, s), caught, fp, cost))
    return out, lr, d


def reliability(y, s, edges=(0, 0.01, 0.05, 0.2, 1.0001)):
    """Per score band: transactions, mean score, observed fraud rate."""
    out = []
    for lo, hi in zip(edges, edges[1:]):
        idx = [i for i, p in enumerate(s) if lo <= p < hi]
        if idx:
            out.append((lo, hi, len(idx), sum(s[i] for i in idx) / len(idx), sum(y[i] for i in idx) / len(idx)))
    return out


def brier(y, s):
    return sum((p - t) ** 2 for p, t in zip(s, y)) / len(y)


def smooth_sigmoid(z):
    """Like sigmoid, but never exactly 0, so very low scores keep their order."""
    return math.exp(z) / (1 + math.exp(z)) if z < 0 else 1 / (1 + math.exp(-z))


def _log_loss(z, y, a, b):
    total = 0.0
    for zi, t in zip(z, y):
        q = min(max(smooth_sigmoid(a * zi + b), 1e-12), 1 - 1e-12)
        total -= t * math.log(q) + (1 - t) * math.log(1 - q)
    return total


def platt(z, y, steps=30):
    """Fit p = sigmoid(a * z + b) to held-out labels, where z is the model's
    linear score: Newton's method, halving the step whenever it would make the
    log loss worse. Returns the calibrating function."""
    a, b = 1.0, 0.0
    loss = _log_loss(z, y, a, b)
    for _ in range(steps):
        ga = gb = haa = hab = hbb = 0.0
        for zi, t in zip(z, y):
            q = smooth_sigmoid(a * zi + b)
            w = q * (1 - q)
            ga += (q - t) * zi
            gb += q - t
            haa += w * zi * zi
            hab += w * zi
            hbb += w
        det = haa * hbb - hab * hab
        if det <= 0:
            break
        da, db = (hbb * ga - hab * gb) / det, (haa * gb - hab * ga) / det
        step = 1.0
        while step > 1e-4:
            new = _log_loss(z, y, a - step * da, b - step * db)
            if new < loss:
                a, b, loss = a - step * da, b - step * db, new
                break
            step /= 2
        else:
            break
    return lambda zs: [smooth_sigmoid(a * zi + b) for zi in zs]


def calibration(split_day=38):
    """Expected frauds (sum of scores) against actual on the days from
    `split_day` to 44, for the plain model, the weighted-loss model, and the
    weighted model after Platt scaling fitted on days 30 to split_day - 1.
    PR-AUC ranks by the linear score, which Platt scaling cannot reorder."""
    d = data.split()
    wm = model.Logistic(loss="weighted").fit(d["train"]["X"], d["train"]["y"])
    pm = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
    weighted, z = wm.score(d["test"]["X"]), wm.decision(d["test"]["X"])
    plain, pz = pm.score(d["test"]["X"]), pm.decision(d["test"]["X"])
    days = [x.day for x in d["test"]["txns"]]
    fit = [i for i, dd in enumerate(days) if dd < split_day]
    hold = [i for i, dd in enumerate(days) if dd >= split_day]
    y = d["test"]["y"]
    calibrate = platt([z[i] for i in fit], [y[i] for i in fit])
    fixed = calibrate([z[i] for i in hold])
    yh = [y[i] for i in hold]
    rows = []
    for name, s, rank in (("plain log loss", [plain[i] for i in hold], [pz[i] for i in hold]),
                          ("weighted loss", [weighted[i] for i in hold], [z[i] for i in hold]),
                          ("weighted, then Platt", fixed, [z[i] for i in hold])):
        rows.append((name, sum(s), sum(yh), brier(yh, s), model.pr_auc(yh, rank), s, yh))
    return rows


def slices(scores, d, friction=500.0):
    """At the cheapest threshold: frauds caught by kind, and honest transactions
    flagged, split by whether they were transfers to a new recipient."""
    y, amounts = d["test"]["y"], d["test"]["amount"]
    _, thr, _, _ = model.best_cost(y, scores, amounts, friction)
    out = []
    groups = {"takeover": lambda x: x.fraud_kind == "takeover", "scam": lambda x: x.fraud_kind == "scam",
              "p2p": lambda x: x.kind == "p2p", "cash-out": lambda x: x.kind == "cashout"}
    for name, test in groups.items():
        idx = [i for i, x in enumerate(d["test"]["txns"]) if x.fraud and test(x)]
        caught = sum(scores[i] >= thr for i in idx)
        out.append((name, len(idx), caught))
    flagged = [x for x, p in zip(d["test"]["txns"], scores) if not x.fraud and p >= thr]
    txns, _, rows = data.load()
    new = sum(1 for x in flagged if rows[x.id]["new_recipient"])
    return thr, out, (len(flagged), new)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 70 lab")
    ap.add_argument("--friction", type=float, default=500, help="cost of flagging an honest transaction (default 500)")
    ap.add_argument("--split-day", type=int, default=38, help="first day held out from Platt fitting (default 38)")
    args = ap.parse_args()

    rows, lr, d = baselines(args.friction)
    print(f"Part A: baselines on days 30-44 ({sum(d['test']['y'])} frauds), at each one's cheapest threshold")
    for name, pr, caught, fp, cost in rows:
        print(f"  {name:21}: PR-AUC {pr:.3f}; {caught:3} caught, {fp:4} honest flagged; cost {cost:9,.0f}")

    print(f"\nPart B: do the scores mean probabilities? Days {args.split_day}-44; "
          f"Platt scaling fitted on days 30-{args.split_day - 1}")
    for name, expected, actual, b, pr, _, _ in calibration(args.split_day):
        print(f"  {name:21}: expects {expected:7.1f} frauds, {actual} happened; Brier {b:.5f}; PR-AUC {pr:.3f}")

    thr, out, (flagged, new) = slices(lr, d, args.friction)
    print(f"\nPart C: who the model misses and whom it bothers (logistic regression, threshold {thr:.3f})")
    for name, n, caught in out:
        print(f"  {name:9}: {caught:3} of {n:3} caught ({caught / n:.0%})")
    print(f"  honest flagged: {flagged}, of which {new} were transfers to a new recipient")
