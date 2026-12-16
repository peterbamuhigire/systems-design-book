"""Chapter 55 lab: an online shop's back-to-school flash sale.

At 08:00 the shop offers 500 school bags at half price. Part A sells them to a
crowd that arrives in the first second. Part B holds a bag in a buyer's cart
while they pay, and frees it when they do not. Part C runs checkout as a saga
of steps, each with a compensating step, across stock, mobile-money payment
and delivery.
"""
import argparse
import random


def sell(stock=500, buyers=20_000, window_ms=1000, work_ms=5, method="read-then-write", seed=55):
    """Each buyer reads the stock when they arrive and writes it `work_ms` later.
    'read-then-write' writes (what I read - 1) if I read more than 0;
    'conditional' does UPDATE stock SET n = n - 1 WHERE n > 0 at write time.
    Returns (bags promised to buyers, stock shown at the end)."""
    rng = random.Random(seed)
    arrivals = sorted(rng.uniform(0, window_ms) for _ in range(buyers))
    events = []                                         # (time, kind, buyer)
    for i, t in enumerate(arrivals):
        events.append((t, 0, i))                        # read
        events.append((t + work_ms, 1, i))              # write
    events.sort()
    n, read, sold = stock, {}, 0
    for _, kind, i in events:
        if kind == 0:
            read[i] = n
        elif method == "read-then-write":
            if read[i] > 0:
                n = read[i] - 1                          # overwrites whatever others wrote meanwhile
                sold += 1
        else:
            if n > 0:
                n -= 1
                sold += 1
    return sold, n


def carts(stock=500, buyers=2000, minutes=60, abandon=0.3, hold_min=None, seed=550):
    """Buyers arrive over an hour and put a bag in their cart if one is free.
    70% pay 2 to 8 minutes later; 30% leave. A cart's hold ends after
    `hold_min` minutes (None: never), and the bag goes back on sale. A payment
    after its hold has ended is refused and the buyer must start again.
    Returns (bags sold, buyers told 'sold out', payments refused because the
    hold had ended)."""
    rng = random.Random(seed)
    arrivals = sorted(rng.uniform(0, minutes) for _ in range(buyers))
    free, holds, sold, turned_away, late = stock, [], 0, 0, 0
    for t in arrivals:
        # first settle every hold that has paid or expired by now
        still = []
        for (start, pay_at) in holds:
            expires = start + hold_min if hold_min is not None else float("inf")
            if pay_at is not None and pay_at <= min(t, expires):
                sold += 1
            elif expires <= t:
                free += 1
                if pay_at is not None:
                    late += 1                           # paid after the hold ended
            else:
                still.append((start, pay_at))
        holds = still
        if free == 0:
            turned_away += 1
            continue
        free -= 1
        pays = rng.random() >= abandon
        holds.append((t, t + rng.uniform(2, 8) if pays else None))
    for start, pay_at in holds:                         # the sale closes: count the rest
        expires = start + hold_min if hold_min is not None else float("inf")
        if pay_at is not None and pay_at <= expires:
            sold += 1
        elif pay_at is not None:
            late += 1
    return sold, turned_away, late


def checkout(orders=10_000, pay_fail=0.10, ship_fail=0.03, timeout=0.02, saga=True, idempotent=True, seed=555):
    """Each order: reserve the bag, charge mobile money, book delivery. A step
    can fail. With a saga, a failure runs the compensating steps of the earlier
    ones (release the bag, refund). A payment can also time out after the money
    has moved; the shop retries, with or without an idempotency key.
    Returns counts of bad end states."""
    rng = random.Random(seed)
    stuck_bags = charged_no_order = double_charged = 0
    for _ in range(orders):
        reserved = True
        r = rng.random()
        if r < pay_fail:                                # payment refused: nothing charged
            if not saga:
                stuck_bags += reserved
            continue
        charges = 1
        if r < pay_fail + timeout:                      # charged, but the reply was lost: retry
            charges += 0 if idempotent else 1
        if rng.random() < ship_fail:                    # no delivery slot
            if saga:
                charges = 0                             # refund every charge, release the bag
            else:
                stuck_bags += 1
                charged_no_order += 1
                continue
        double_charged += charges > 1
    return stuck_bags, charged_no_order, double_charged


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 55 lab")
    ap.add_argument("--buyers", type=int, default=20_000, help="buyers in the first second in Part A (default 20000)")
    ap.add_argument("--hold-min", type=float, default=10, help="minutes a cart holds a bag in Part B (default 10)")
    args = ap.parse_args()

    print(f"Part A: 500 bags, {args.buyers:,} buyers in the first second")
    for m in ("read-then-write", "conditional"):
        sold, shown = sell(buyers=args.buyers, method=m)
        print(f"  {m:15}: {sold:,} bags promised; stock shown afterwards {shown}")

    print("\nPart B: 500 bags, 2,000 buyers over an hour; 30% of carts are abandoned")
    for h in (None, args.hold_min, 3):
        sold, away, late = carts(hold_min=h)
        label = "holds never end" if h is None else f"hold {h:g} minutes"
        print(f"  {label:17}: {sold} sold; {away:,} told sold out; {late} payments too late")

    print("\nPart C: 10,000 checkouts; 10% payments refused, 2% time out after charging, 3% no delivery slot")
    for saga, idem in ((False, False), (True, False), (True, True)):
        stuck, no_order, double = checkout(saga=saga, idempotent=idem)
        label = ("saga" if saga else "no compensation") + (", idempotent retry" if idem else ", plain retry")
        print(f"  {label:32}: {stuck} bags stuck; {no_order} charged without an order; {double} charged twice")
