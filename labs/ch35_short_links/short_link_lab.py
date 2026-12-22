"""Chapter 35 lab: a short-link and note-sharing service for SMS campaigns.

An SMS has 160 characters, so a campaign cannot paste a long link. The
service turns each long link into a short code, sends readers on when they
open it, and forgets links when the campaign ends. Part A compares three ways
to make codes; Part B caches the hot links; Part C compares two ways to expire.
"""
import argparse
import collections
import hashlib
import random

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def base62(n):
    """Write a non-negative integer in Base62: 0-9, A-Z, a-z."""
    if n == 0:
        return ALPHABET[0]
    out = []
    while n:
        n, r = divmod(n, 62)
        out.append(ALPHABET[r])
    return "".join(reversed(out))


def counter_codes(n, start=100_000_000):
    """Codes from a counter: never collide, but the next one is easy to guess."""
    return [base62(start + i) for i in range(n)]


def random_codes(n, length, rng, retry):
    """Random codes of a fixed length. Without a check, two links can get the
    same code and the second overwrites the first."""
    taken, codes, collisions = set(), [], 0
    for _ in range(n):
        code = "".join(rng.choice(ALPHABET) for _ in range(length))
        while code in taken:
            collisions += 1
            if not retry:
                break
            code = "".join(rng.choice(ALPHABET) for _ in range(length))
        taken.add(code)
        codes.append(code)
    return codes, collisions


def hash_codes(urls, length):
    """Collisions among codes made from a hash of each long link. The same link
    always gets the same code, and two different links sometimes share one."""
    seen, collisions = {}, 0
    for u in urls:
        h = int.from_bytes(hashlib.md5(u.encode()).digest()[:8], "big")
        code = base62(h % 62 ** length).rjust(length, "0")       # not the leading digits: those are uneven
        if code in seen and seen[code] != u:
            collisions += 1
        seen[code] = u
    return collisions


def clicks(n_links, n_clicks, skew, rng):
    """Click stream where link i is opened in proportion to 1 / (i + 1) ** skew."""
    weights = [1 / (i + 1) ** skew for i in range(n_links)]
    return rng.choices(range(n_links), weights=weights, k=n_clicks)


def lru_hit_ratio(stream, capacity):
    cache, hits = collections.OrderedDict(), 0
    for key in stream:
        if key in cache:
            hits += 1
            cache.move_to_end(key)
        else:
            cache[key] = True
            if len(cache) > capacity:
                cache.popitem(last=False)
    return hits / len(stream)


def expiry(days=90, per_day=2000, ttl_days=30, sweep=False):
    """Links live ttl_days. Lazy expiry deletes a link only when someone opens
    it after it has expired; a daily sweep deletes every expired link.
    Old campaign links are rarely opened, so lazy expiry keeps most of them.
    Returns (links stored at the end, of which expired)."""
    rng = random.Random(35)
    store = {}                                        # code -> day created
    for day in range(days):
        for i in range(per_day):
            store[(day, i)] = day
        for _ in range(per_day * 5):                  # opens, mostly of this week's links
            age = min(int(rng.expovariate(1 / 4)), day)
            key = (day - age, rng.randrange(per_day))
            if key in store and day - store[key] >= ttl_days:
                del store[key]                        # lazy: expired, found on read
        if sweep:
            for key in [k for k, d in store.items() if day - d >= ttl_days]:
                del store[key]
    expired = sum(1 for d in store.values() if days - 1 - d >= ttl_days)
    return len(store), expired


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 35 lab")
    ap.add_argument("--links", type=int, default=200_000, help="links created in Part A (default 200,000)")
    ap.add_argument("--length", type=int, default=5, help="characters in random and hash codes (default 5)")
    ap.add_argument("--skew", type=float, default=1.0, help="how concentrated clicks are on popular links (default 1.0)")
    args = ap.parse_args()
    rng = random.Random(3)

    print(f"Part A: {args.links:,} links, codes of {args.length} characters (62^{args.length} = {62 ** args.length:,} codes)")
    codes = counter_codes(args.links)
    print(f"  counter, Base62     : 0 collisions; codes {codes[0]}, {codes[1]}, {codes[2]} ... (each one guesses the next)")
    _, c = random_codes(args.links, args.length, rng, retry=False)
    expected = args.links ** 2 / (2 * 62 ** args.length)
    print(f"  random, no check    : {c} collisions (birthday estimate n^2 / 2N = {expected:.1f})")
    _, c = random_codes(args.links, args.length, rng, retry=True)
    print(f"  random, check, retry: 0 links lost ({c} {'retry' if c == 1 else 'retries'})")
    urls = [f"https://example.org/campaign/{i}?utm=sms" for i in range(args.links)]
    print(f"  hash of the link    : {hash_codes(urls, args.length)} collisions")

    n_links, n_clicks = 50_000, 500_000
    stream = clicks(n_links, n_clicks, args.skew, rng)
    print(f"\nPart B: {n_clicks:,} clicks on {n_links:,} links (skew {args.skew}); LRU cache in front of the database")
    for pct in (1, 5, 20):
        print(f"  cache holds {pct:2}% of links: hit ratio {lru_hit_ratio(stream, n_links * pct // 100):.1%}")

    print("\nPart C: 90 days, 2,000 new links a day, links expire after 30 days")
    for sweep in (False, True):
        stored, dead = expiry(sweep=sweep)
        print(f"  {'daily sweep' if sweep else 'lazy only  '}: {stored:,} links stored, {dead:,} of them expired")
