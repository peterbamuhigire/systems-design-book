"""Chapter 55 answer key, exercises 5 to 7. Run: python -m solutions.ch55_flash_sale.extensions"""
import random

from labs.ch55_flash_sale import sale_lab as lab


def windows(cases=((20_000, 1000, 0.1), (20_000, 1000, 1), (600, 60_000, 5))):
    """ex5: how much overlap does it take to oversell? (buyers, window ms, work ms)"""
    return [(b, w, k, lab.sell(buyers=b, window_ms=w, work_ms=k)[0]) for b, w, k in cases]


def hold_lengths(values=(5, 8, 10, 15, 30)):
    """ex6: the hold must outlast the slowest payment, and not much more."""
    return [(h, *lab.carts(hold_min=h)) for h in values]


def step_order(stock=500, checkouts=2000, pay_fail=0.10, seed=556):
    """ex7: reserve then charge, or charge then reserve? Count refunds needed
    when the bags run out, and bags sold."""
    out = []
    for order in ("reserve-first", "charge-first"):
        rng = random.Random(seed)
        free, sold, refunds = stock, 0, 0
        for _ in range(checkouts):
            if order == "reserve-first":
                if free == 0:
                    continue                            # told 'sold out' before paying
                free -= 1
                if rng.random() < pay_fail:
                    free += 1                           # compensation: release the bag
                    continue
                sold += 1
            else:
                if rng.random() < pay_fail:
                    continue
                if free == 0:
                    refunds += 1                        # compensation: refund the buyer
                    continue
                free -= 1
                sold += 1
        out.append((order, sold, refunds))
    return out


if __name__ == "__main__":
    for b, w, k, promised in windows():
        print(f"ex5 {b:,} buyers over {w / 1000:g} s, {k:g} ms between read and write: {promised:,} bags promised")
    for h, sold, away, late in hold_lengths():
        print(f"ex6 hold {h:2} minutes: {sold} sold; {away:,} told sold out; {late} payments too late")
    for order, sold, refunds in step_order():
        print(f"ex7 {order}: {sold} sold; {refunds:,} refunds")
