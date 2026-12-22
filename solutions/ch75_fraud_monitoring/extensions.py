"""Chapter 75 answer key, exercises 5 to 7. Run: python -m solutions.ch75_fraud_monitoring.extensions"""
from labs.ch75_fraud_monitoring import monitor_lab as lab
from labs.fraud import data, model


def daily_alerts():
    """ex5: a label-free signal: version 1's alerts per day, before and after day 45."""
    st = lab.deployed()
    per = {}
    for x, p in zip(st["d"]["test"]["txns"], st["s"]):
        per[x.day] = per.get(x.day, 0) + (p >= lab.THRESHOLD)
    before = [per[d] for d in range(30, 45)]
    after = [per[d] for d in range(45, 60)]
    return sum(before) / 15, sum(after) / 15, min(after), max(after)


def matured_only(friction=500.0, maturity=14):
    """ex6: retrain every 5 days, but only on days whose labels have matured
    (at least `maturity` days old)."""
    txns, _, rows = data.load()
    cost = caught = honest = 0
    for start in range(45, 60, 5):
        scaler, m, feats = lab.fit(rows, (0, start - maturity), start, data.FEATURES)
        idx = [i for i, x in enumerate(txns) if start <= x.day < start + 5]
        for i, p in zip(idx, m.score(scaler.transform(model.matrix([rows[i] for i in idx], feats)))):
            hit = p >= lab.THRESHOLD
            if txns[i].fraud:
                caught += hit
                cost += 0 if hit else txns[i].amount
            else:
                honest += hit
                cost += friction if hit else 0
    return cost, caught, honest


def takeovers_by_window():
    """ex7: takeovers caught per window, version 1 against retraining with swap_72h."""
    _, windows = lab.part_c(by_window=True)
    return {k: v for k, v in windows.items() if k in ("keep version 1", "retrain + swap_72h")}


if __name__ == "__main__":
    b, a, lo, hi = daily_alerts()
    print(f"ex5 alerts per day: days 30-44 mean {b:.1f}; days 45-59 mean {a:.1f} (range {lo} to {hi})")
    cost, caught, honest = matured_only()
    print(f"ex6 retrain on matured labels only: cost {cost:,.0f}; {caught} caught, {honest} honest flagged")
    for name, rows in takeovers_by_window().items():
        print(f"ex7 {name:18}: " + "; ".join(f"days {s}-{s + 4}: {c}/{n}" for s, c, n in rows))
