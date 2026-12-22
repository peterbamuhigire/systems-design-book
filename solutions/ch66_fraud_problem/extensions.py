"""Chapter 66 answer key, exercises 5 to 7, and the limit stated in section 66.7. Run: python -m solutions.ch66_fraud_problem.extensions"""
from labs.ch66_fraud_problem import problem_lab as lab
from labs.fraud import data, model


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


def scams_on_the_victims_phone():
    """The lab's limit, measured: give each scam the phone its victim was using
    at the time, then recompute the policy total and the Chapter 67 model."""
    shared = data.load()
    in_use, moved = {}, 0
    original = [x.device for x in shared[0]]
    try:
        for x in shared[0]:
            if x.fraud_kind == "scam":
                right = in_use.get(x.sender, 1)          # everyone starts with phone 1
                moved += x.device != right
                x.device = right
            elif not x.fraud:                             # a takeover uses the fraudster's phone
                in_use[x.sender] = x.device
        data._CACHE["network"] = (shared[0], shared[1], data.features(shared[0], shared[1]))
        total = lab.policy("verify-swap-or-device")[2]
        d = data.split()
        m = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
        y, amounts = d["test"]["y"], d["test"]["amount"]
        return {"moved": moved, "policy_total": total, "pr_auc": model.pr_auc(y, m.decision(d["test"]["X"])),
                "best_cost": model.best_cost(y, m.score(d["test"]["X"]), amounts)[0]}
    finally:
        for x, device in zip(shared[0], original):
            x.device = device
        data._CACHE["network"] = shared


if __name__ == "__main__":
    print(f"ex5 verifying new recipients pays only if a check costs under {breakeven():,.0f}")
    lost, bothered, cost = warn_and_delay()
    print(f"ex6 warn and delay: fraud lost {lost:,.0f}; honest bothered {bothered:,}; total cost {cost:,.0f}")
    for w, kind, n, known in reported_by():
        print(f"ex7 {kind:8} frauds in the {w} days before day 30: {n}; reported by day 30: {known}")
    r = scams_on_the_victims_phone()
    print(f"limit, {r['moved']} scams moved to the victim's own phone: SIM-swap or new-device check costs {r['policy_total']:,.0f}; "
          f"PR-AUC {r['pr_auc']:.3f}; best cost {r['best_cost']:,.0f}")
