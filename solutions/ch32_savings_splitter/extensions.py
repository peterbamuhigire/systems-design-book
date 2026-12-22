"""Chapter 32 answer key, exercises 5 to 7. Run: python -m solutions.ch32_savings_splitter.extensions"""
import random
import time

from labs.ch32_savings_splitter import splitter_lab as lab


def extra_shillings(rotate):
    """ex5: how many 'extra' shillings each member paid over the season."""
    extra = [0] * len(lab.MEMBERS)
    for k, (payer, amount, sharing) in enumerate(lab.season()):
        shares = lab.split(amount, len(sharing), k if rotate else 0)
        base = amount // len(sharing)
        for m, s in zip(sharing, shares):
            extra[m] += s - base
    return extra


def weighted_split(amount, weights):
    """ex6: split by weights (e.g. shares held) with the largest-remainder method."""
    total = sum(weights)
    shares, remainders = zip(*(divmod(amount * w, total) for w in weights))
    shares = list(shares)
    order = sorted(range(len(weights)), key=lambda i: remainders[i], reverse=True)
    for i in order[: amount - sum(shares)]:
        shares[i] += 1
    return shares


def weighted_check(trials=10_000, seed=320):
    rng = random.Random(seed)
    bad_round = bad_lr = 0
    for _ in range(trials):
        amount = rng.randrange(1000, 100_000)
        w = [rng.randint(1, 10) for _ in range(rng.randint(2, 8))]
        naive = [round(amount * x / sum(w)) for x in w]
        bad_round += sum(naive) != amount
        bad_lr += sum(weighted_split(amount, w)) != amount
    return bad_round, bad_lr, trials


def optimal_cost(sizes=(8, 10, 12, 14), seed=321):
    """ex7: time for the exact search as the group grows."""
    rng = random.Random(seed)
    out = []
    for n in sizes:
        b = [rng.randint(-50, 50) * 1000 for _ in range(n - 1)]
        b.append(-sum(b))
        t = time.perf_counter()
        best = lab.optimal_count(b)
        out.append((n, best, len(lab.greedy_settle(b)), time.perf_counter() - t))
    return out


if __name__ == "__main__":
    print(f"ex5 extra shillings paid, always starting with the first member: {extra_shillings(False)}")
    print(f"ex5 extra shillings paid, rotating the start:                   {extra_shillings(True)}")
    print(f"ex6 10,000 in the proportions 3:2:2: {weighted_split(10000, [3, 2, 2])}")
    br, bl, n = weighted_check()
    print(f"ex6 {n:,} random weighted splits: rounding each share misses the total {br:,} times; "
          f"largest remainder {bl}")
    for size, best, greedy, secs in optimal_cost():
        print(f"ex7 {size:2} members: fewest {best}, greedy {greedy}, exact search {secs:.3f} s (this machine)")
