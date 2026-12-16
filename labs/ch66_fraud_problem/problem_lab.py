"""Chapter 66 lab: defining the fraud problem for a mobile-money service.

Before any model: what happens, how often, what it costs, and what the
service can do about a transaction while the customer waits. Part A
describes 60 days of the synthetic network. Part B prices simple policies,
counting losses stopped and honest customers bothered.
"""
import argparse
import statistics

from labs.fraud import data


def describe():
    txns, _, _ = data.load()
    frauds = [x for x in txns if x.fraud]
    out = {"transactions": len(txns), "frauds": len(frauds), "share": len(frauds) / len(txns)}
    for kind in ("takeover", "scam"):
        f = [x for x in frauds if x.fraud_kind == kind]
        out[kind] = (len(f), sum(x.amount for x in f), statistics.median((x.reported_at - x.t) / 24 for x in f))
    return out


# How often a fraud is stopped when the transaction is held for a check. A call
# to the registered customer stops most takeovers (the real owner answers), but
# a scam victim confirms the payment they were talked into.
STOPS = {"verify": {"takeover": 0.9, "scam": 0.3}, "block": {"takeover": 1.0, "scam": 1.0}}


def policy(name, friction=500.0, block_cost=3000.0, block_over=200_000):
    """Apply a policy to every transaction. 'verify' holds a transaction for a
    check (each honest one costs `friction`); 'block' refuses it (each honest
    one costs `block_cost`: a lost payment and an angry customer).
    Returns (fraud lost, honest transactions bothered, total cost)."""
    txns, _, rows = data.load()
    lost = bothered = cost = 0.0
    for x, r in zip(txns, rows):
        action = None
        if name == "block-large" and x.amount > block_over:
            action = "block"
        elif name == "verify-new-recipient" and r["new_recipient"]:
            action = "verify"
        elif name == "verify-swap-or-device" and (r["swap_24h"] or r["new_device"]):
            action = "verify"
        if x.fraud:
            stopped = STOPS[action][x.fraud_kind] if action else 0.0
            lost += x.amount * (1 - stopped)
        elif action:
            bothered += 1
            cost += friction if action == "verify" else block_cost
    return lost, int(bothered), lost + cost


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 66 lab")
    ap.add_argument("--friction", type=float, default=500, help="cost of holding an honest transaction for a check (default 500)")
    ap.add_argument("--block-over", type=float, default=200_000, help="amount above which block-large refuses (default 200000)")
    args = ap.parse_args()

    d = describe()
    print("Part A: 60 days of the network")
    print(f"  {d['transactions']:,} transactions; {d['frauds']} frauds ({d['share']:.2%})")
    for kind in ("takeover", "scam"):
        n, amount, delay = d[kind]
        print(f"  {kind:8}: {n} transactions, {amount:,.0f} shillings; reported after {delay:.1f} days (median)")

    print(f"\nPart B: policies (a check costs {args.friction:,.0f} per honest customer; a block 3,000)")
    for name in ("allow-all", "block-large", "verify-new-recipient", "verify-swap-or-device"):
        lost, bothered, cost = policy(name, args.friction, block_over=args.block_over)
        print(f"  {name:21}: fraud lost {lost:11,.0f}; honest bothered {bothered:6,}; total cost {cost:11,.0f}")
