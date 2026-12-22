"""Chapter 66 answer key, exercises 5 to 7. Run: python -m solutions.ch66_fraud_problem.extensions"""
from labs.ch66_fraud_problem import problem_lab as lab
from labs.fraud import data


def breakeven():
    """ex5: the friction at which verifying every new recipient costs the same
    as doing nothing."""
    lost0, _, _ = lab.policy("allow-all")
    lost1, bothered, _ = lab.policy("verify-new-recipient")
    return (lost0 - lost1) / bothered


def warn_and_delay(friction=200.0, stop_scam=0.5, stop_takeover=0.2):
    """ex6: for a transfer to a new recipient over three times the sender's
    usual amount, show a warning and delay it 30 minutes."""
    txns, _, rows = data.load()
    lost = bothered = 0.0
    for x, r in zip(txns, rows):
        act = r["new_recipient"] and r["amount_vs_usual"] > 3
        if x.fraud:
            stop = (stop_scam if x.fraud_kind == "scam" else stop_takeover) if act else 0.0
            lost += x.amount * (1 - stop)
        elif act:
            bothered += 1
    return lost, int(bothered), lost + bothered * friction


def reported_by(day=30, windows=(7, 14)):
    """ex7: of the frauds in the last N days before `day`, the share already
    reported by `day`, by kind."""
    txns, _, _ = data.load()
    out = []
    for w in windows:
        for kind in ("takeover", "scam"):
            f = [x for x in txns if x.fraud and x.fraud_kind == kind and day - w <= x.t / 24 < day]
            out.append((w, kind, len(f), sum(x.reported_at <= day * 24 for x in f)))
    return out


if __name__ == "__main__":
    print(f"ex5 verifying new recipients pays only if a check costs under {breakeven():,.0f}")
    lost, bothered, cost = warn_and_delay()
    print(f"ex6 warn and delay: fraud lost {lost:,.0f}; honest bothered {bothered:,}; total cost {cost:,.0f}")
    for w, kind, n, known in reported_by():
        print(f"ex7 {kind:8} frauds in the {w} days before day 30: {n}; reported by day 30: {known}")
