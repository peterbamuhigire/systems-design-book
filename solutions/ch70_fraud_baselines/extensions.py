"""Chapter 70 answer key, exercises 5 to 7. Run: python -m solutions.ch70_fraud_baselines.extensions"""
from labs.ch70_fraud_baselines import baseline_lab as lab
from labs.fraud import data, model


def bands():
    """ex5: reliability bands on days 38-44, weighted model before and after Platt scaling."""
    rows = {r[0]: r for r in lab.calibration()}
    out = {}
    for name in ("weighted loss", "weighted, then Platt"):
        s, y = rows[name][5], rows[name][6]
        out[name] = lab.reliability(y, s)
    return out


def rules_and_model(friction=500.0):
    """ex6: the model alone, and the model with a rule on top that always
    flags a transaction made within a day of a SIM swap."""
    _, lr, d = lab.baselines(friction)
    _, _, rows = data.load()
    swap = [rows[x.id]["swap_24h"] for x in d["test"]["txns"]]
    y, amounts = d["test"]["y"], d["test"]["amount"]
    out = []
    for name, s in (("model alone", lr), ("model or SIM swap", [max(p, float(w)) for p, w in zip(lr, swap)])):
        cost, thr, caught, fp = model.best_cost(y, s, amounts, friction)
        out.append((name, cost, caught, fp))
    return out, int(sum(swap)), sum(t for t, w in zip(y, swap) if w)


def missed(friction=500.0):
    """ex7: the frauds the model misses at its cheapest threshold, with the
    features an analyst would look at first."""
    _, lr, d = lab.baselines(friction)
    _, _, rows = data.load()
    _, thr, _, _ = model.best_cost(d["test"]["y"], lr, d["test"]["amount"], friction)
    out = []
    for x, p in zip(d["test"]["txns"], lr):
        if x.fraud and p < thr:
            r = rows[x.id]
            out.append((x.fraud_kind, x.kind, round(x.amount), round(r["amount_vs_usual"], 1), bool(r["new_recipient"]),
                        round(r["recipient_age_days"]), round(p, 4)))
    return thr, out


if __name__ == "__main__":
    for name, rows in bands().items():
        for lo, hi, n, mean, rate in rows:
            print(f"ex5 {name:21} scores {lo:.2f}-{min(hi, 1):.2f}: {n:6} transactions; mean score {mean:.3f}; fraud rate {rate:.1%}")
    out, n_swap, f_swap = rules_and_model()
    print(f"ex6 {n_swap} test transactions within a day of a SIM swap, {f_swap} of them fraud")
    for name, cost, caught, fp in out:
        print(f"ex6 {name:18}: cost {cost:,.0f}; {caught} caught; {fp} honest flagged")
    thr, rows = missed()
    print(f"ex7 frauds missed at threshold {thr:.3f}: {len(rows)}")
    for kind, k, amount, ratio, new, age, p in rows:
        print(f"ex7   {kind:8} {k:8} amount {amount:6,}; {ratio}x usual; new recipient {new}; recipient account {age} days old; score {p}")
