"""Chapter 35 answer key, exercises 5 to 7. Run: python -m solutions.ch35_short_links.extensions"""
import collections
import random

from labs.ch35_short_links import short_link_lab as lab


def length_needed(n, max_expected=1.0):
    """ex5: shortest random code whose expected collisions n^2 / 2N stay under max_expected."""
    length = 1
    while n ** 2 / (2 * 62 ** length) >= max_expected:
        length += 1
    return length


def measured_retries(n=1_000_000, length=6, seed=4):
    return lab.random_codes(n, length, random.Random(seed), retry=True)[1]


def guessing(n_links=200_000, guesses=1_000_000, length=5, seed=5):
    """ex6: a scraper tries random codes; with counter codes it walks forward from one it knows."""
    rng = random.Random(seed)
    codes, _ = lab.random_codes(n_links, length, rng, retry=True)
    live = set(codes)
    hits = sum(1 for _ in range(guesses) if "".join(rng.choice(lab.ALPHABET) for _ in range(length)) in live)
    counter = set(lab.counter_codes(n_links))
    start = lab.base62(100_000_000 + 1000)
    walked = [lab.base62(int_from(start) + i) for i in range(10_000)]
    return hits, sum(1 for c in walked if c in counter)


def int_from(code):
    n = 0
    for ch in code:
        n = n * 62 + lab.ALPHABET.index(ch)
    return n


def lfu_hit_ratio(stream, capacity):
    """Keep the links opened most often so far (ties: the newest goes)."""
    counts, cache, hits = collections.Counter(), set(), 0
    for key in stream:
        counts[key] += 1
        if key in cache:
            hits += 1
        elif len(cache) < capacity:
            cache.add(key)
        else:
            victim = min(cache, key=counts.__getitem__) if counts[key] > 1 else None
            if victim is not None and counts[victim] < counts[key]:
                cache.remove(victim)
                cache.add(key)
    return hits / len(stream)


def viral(seed=6):
    """ex7: a new link takes 30% of all clicks halfway through the stream."""
    rng = random.Random(seed)
    stream = lab.clicks(50_000, 500_000, 1.0, rng)
    stream = [50_000 if i > 250_000 and rng.random() < 0.3 else k for i, k in enumerate(stream)]
    return lab.lru_hit_ratio(stream, 500), lfu_hit_ratio(stream, 500)


if __name__ == "__main__":
    for n in (1_000_000, 10_000_000, 100_000_000):
        print(f"ex5 {n:>11,} links: random codes need {length_needed(n)} characters for under 1 expected collision")
    print(f"ex5 1,000,000 links with 6-character codes: {measured_retries()} retries (estimate {1e12 / (2 * 62 ** 6):.1f})")
    hits, walked = guessing()
    print(f"ex6 1,000,000 random guesses at 200,000 live 5-character codes: {hits} hit a live link")
    print(f"ex6 walking forward 10,000 codes from one known counter code: {walked} of 10,000 are live links")
    lru, lfu = viral()
    print(f"ex7 a viral link from halfway, cache of 1%: LRU hit ratio {lru:.1%}, LFU {lfu:.1%}")
