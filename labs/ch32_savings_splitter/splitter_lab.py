"""Chapter 32 lab: a savings group's contribution and expense splitter.

Eight members pay for shared things (hall hire, transport, a funeral)
and each cost is split equally among those it was for. Part A splits money with a
remainder rule and by rounding each share on its own, and checks that every split adds up. Part B
turns a season of expenses into who owes whom, and settles it with as few
transfers as possible. Part C shows a small group where the usual greedy
rule needs more transfers than necessary.
"""
import argparse
import functools
import random

MEMBERS = ["Akello", "Byaruhanga", "Chebet", "Draru", "Ekwaro", "Faraja", "Gimei", "Hadijah"]


TRICKY = [-5000, 4000, 5000, -6000, 2000]       # five members' balances


def split(amount, n, start=0):
    """Split `amount` whole shillings into `n` shares that differ by at most 1
    and add up exactly. The extra shillings go to members starting at `start`,
    so over many splits nobody always pays the extra."""
    base, extra = divmod(amount, n)
    return [base + (1 if (i - start) % n < extra else 0) for i in range(n)]


def float_split(amount, n):
    """The tempting version: divide in floating point, then round each share on its own."""
    return [round(amount / n) for _ in range(n)]


def season(expenses=500, seed=32):
    """Random expenses: (payer index, amount in shillings, members sharing it)."""
    rng = random.Random(seed)
    out = []
    for _ in range(expenses):
        payer = rng.randrange(len(MEMBERS))
        amount = rng.choice([1000, 2500, 5000, 10000, 15000, 20000, 35000, 50000]) + rng.randrange(0, 1000)
        sharing = sorted(rng.sample(range(len(MEMBERS)), rng.randint(2, len(MEMBERS))))
        out.append((payer, amount, sharing))
    return out


def balances(expenses, splitter=split):
    """Net balance per member: positive = is owed money. Also returns how many
    expenses were split into shares that do not add up to the amount."""
    bal = [0] * len(MEMBERS)
    wrong = 0
    for k, (payer, amount, sharing) in enumerate(expenses):
        shares = splitter(amount, len(sharing), k) if splitter is split else splitter(amount, len(sharing))
        if sum(shares) != amount:
            wrong += 1
        bal[payer] += amount
        for m, s in zip(sharing, shares):
            bal[m] -= s
    return bal, wrong


def greedy_settle(bal):
    """Repeatedly let the biggest debtor pay the biggest creditor."""
    bal = list(bal)
    transfers = []
    while True:
        cr = max(range(len(bal)), key=lambda i: bal[i])
        db = min(range(len(bal)), key=lambda i: bal[i])
        if bal[cr] == 0:
            return transfers
        x = min(bal[cr], -bal[db])
        transfers.append((db, cr, x))
        bal[cr] -= x
        bal[db] += x


def optimal_count(bal):
    """Fewest transfers: n - (most disjoint groups whose balances sum to zero).
    Exact search over subsets; fine for a group of 8 to 15."""
    nz = [b for b in bal if b != 0]
    n = len(nz)
    total = [0] * (1 << n)
    for mask in range(1, 1 << n):
        low = mask & -mask
        total[mask] = total[mask ^ low] + nz[low.bit_length() - 1]

    @functools.lru_cache(maxsize=None)
    def groups(mask):
        if mask == 0:
            return 0
        best = 0
        first = mask & -mask
        sub = mask
        while sub:
            if sub & first and total[sub] == 0:
                best = max(best, 1 + groups(mask ^ sub))
            sub = (sub - 1) & mask
        return best

    return n - groups((1 << n) - 1)


def naive_count(expenses):
    """One transfer from every sharing member to the payer, for every expense."""
    return sum(sum(1 for m in sharing if m != payer) for payer, _, sharing in expenses)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 32 lab")
    ap.add_argument("--expenses", type=int, default=500, help="expenses in the season (default 500)")
    args = ap.parse_args()

    print("Part A: splitting 10,000 shillings three ways")
    print(f"  whole shillings: {split(10000, 3)} (sum {sum(split(10000, 3)):,})")
    print(f"  floats, rounded: {float_split(10000, 3)} (sum {sum(float_split(10000, 3)):,})")
    exp = season(args.expenses)
    bal, wrong = balances(exp)
    fbal, fwrong = balances(exp, float_split)
    print(f"  over {len(exp)} expenses: whole-shilling splits that do not add up: {wrong}; "
          f"float splits that do not add up: {fwrong}")
    print(f"  sum of all balances (must be 0): whole shillings {sum(bal)}, floats {sum(fbal)}")

    print("\nPart B: settling the season")
    for name, b in zip(MEMBERS, bal):
        print(f"  {name:11} {b:+10,}")
    g = greedy_settle(bal)
    print(f"  one transfer per share of every expense: {naive_count(exp):,} transfers")
    print(f"  biggest debtor pays biggest creditor:   {len(g)} transfers")
    print(f"  fewest possible:                        {optimal_count(bal)} transfers")
    for db, cr, x in g:
        print(f"    {MEMBERS[db]} pays {MEMBERS[cr]} {x:,}")

    print("\nPart C: a group of five where the greedy rule is not the best")
    small = TRICKY
    print("  balances: " + ", ".join(f"{MEMBERS[i]} {b:+,}" for i, b in enumerate(small)))
    g = greedy_settle(small)
    print(f"  greedy: {len(g)} transfers: " + "; ".join(f"{MEMBERS[d]} pays {MEMBERS[c]} {x:,}" for d, c, x in g))
    print(f"  fewest possible: {optimal_count(small)} transfers")
