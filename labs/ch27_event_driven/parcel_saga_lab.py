"""Chapter 27 lab: a boda-boda parcel-delivery saga with compensation and replay.

Each order runs three steps: charge the sender's wallet, assign a rider,
deliver. When a later step fails, the saga compensates the earlier ones
(release the rider, refund the charge). Every step is recorded as an event
in an append-only log. A message bus delivers events to two read models
(wallet balances and order status) at least once, so some events arrive
twice. We check the books, then rebuild both read models by replaying the log.
"""
import argparse
import collections
import random

PRICE = 7000                    # shillings per delivery


def run_sagas(orders=1000, rider_availability=0.90, pay_fail=0.03, deliver_fail=0.02, seed=27):
    """Run every order's saga and return the event log, in order."""
    rng = random.Random(seed)
    log = []

    def emit(kind, order, **data):
        log.append({"id": len(log), "kind": kind, "order": order, **data})

    for o in range(orders):
        emit("OrderPlaced", o, amount=PRICE)
        if rng.random() < pay_fail:
            emit("PaymentFailed", o)
            emit("OrderCancelled", o, reason="payment")
            continue
        emit("PaymentCaptured", o, amount=PRICE)
        if rng.random() >= rider_availability:
            emit("NoRiderFound", o)
            emit("PaymentRefunded", o, amount=PRICE)          # compensate step 1
            emit("OrderCancelled", o, reason="no rider")
            continue
        rider = f"rider-{rng.randrange(60):02d}"
        emit("RiderAssigned", o, rider=rider)
        if rng.random() < deliver_fail:
            emit("DeliveryFailed", o, rider=rider)
            emit("RiderReleased", o, rider=rider)              # compensate step 2
            emit("PaymentRefunded", o, amount=PRICE)          # compensate step 1
            emit("OrderCancelled", o, reason="delivery")
            continue
        emit("Delivered", o, rider=rider)
    return log


def bus(log, duplicate_rate=0.01, seed=270):
    """At-least-once delivery: each event arrives once, some twice."""
    rng = random.Random(seed)
    for e in log:
        yield e
        if rng.random() < duplicate_rate:
            yield e


class ReadModels:
    """Wallet balance and order status, built only from events."""

    def __init__(self, dedupe=True):
        self.dedupe, self.seen = dedupe, set()
        self.wallet = 0                                  # net shillings taken from senders
        self.status = {}
        self.rider_busy = collections.Counter()

    def apply(self, e):
        if self.dedupe:
            if e["id"] in self.seen:
                return                                   # already applied: skip
            self.seen.add(e["id"])
        k = e["kind"]
        if k == "PaymentCaptured":
            self.wallet += e["amount"]
        elif k == "PaymentRefunded":
            self.wallet -= e["amount"]
        elif k == "RiderAssigned":
            self.rider_busy[e["rider"]] += 1
        elif k in ("RiderReleased", "Delivered"):
            self.rider_busy[e["rider"]] -= 1
        if k in ("OrderPlaced", "Delivered", "OrderCancelled"):
            self.status[e["order"]] = k


def check(models, log):
    delivered = sum(1 for e in log if e["kind"] == "Delivered")
    return {"delivered": delivered,
            "cancelled": sum(1 for s in models.status.values() if s == "OrderCancelled"),
            "wallet": models.wallet, "expected_wallet": delivered * PRICE,
            "riders_wrong": sum(1 for v in models.rider_busy.values() if v != 0)}


def replay(log, dedupe=True):
    m = ReadModels(dedupe)
    for e in log:
        m.apply(e)
    return m


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 27 lab")
    ap.add_argument("--duplicate-rate", type=float, default=0.01, help="share of events delivered twice (default 0.01)")
    ap.add_argument("--rider-availability", type=float, default=0.90, help="chance a rider is free (default 0.90)")
    ap.add_argument("--no-dedupe", action="store_true", help="read models apply every delivery, duplicates included")
    args = ap.parse_args()

    log = run_sagas(rider_availability=args.rider_availability)
    kinds = collections.Counter(e["kind"] for e in log)
    print(f"1,000 orders produced {len(log):,} events")
    for k in ("PaymentFailed", "NoRiderFound", "DeliveryFailed", "PaymentRefunded", "RiderReleased", "Delivered"):
        print(f"  {k:16} {kinds[k]:5}")
    live = ReadModels(dedupe=not args.no_dedupe)
    deliveries = 0
    for e in bus(log, args.duplicate_rate):
        live.apply(e)
        deliveries += 1
    r = check(live, log)
    print(f"\nLive read models ({deliveries - len(log)} duplicate deliveries, "
          f"{'deduplicated by event id' if not args.no_dedupe else 'NOT deduplicated'}):")
    print(f"  delivered {r['delivered']}, cancelled {r['cancelled']}")
    print(f"  wallet total {r['wallet']:,} shillings; should be {r['expected_wallet']:,} "
          f"({'correct' if r['wallet'] == r['expected_wallet'] else 'WRONG by ' + format(r['wallet'] - r['expected_wallet'], ',')})")
    print(f"  riders whose busy count is wrong: {r['riders_wrong']}")
    rebuilt = check(replay(log), log)
    print(f"\nReplay of the log into fresh read models: wallet {rebuilt['wallet']:,} "
          f"({'correct' if rebuilt['wallet'] == rebuilt['expected_wallet'] else 'WRONG'}); "
          f"riders with a wrong busy count {rebuilt['riders_wrong']}")
