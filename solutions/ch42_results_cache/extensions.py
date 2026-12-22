"""Chapter 42 answer key, exercises 5 to 7. Run: python -m solutions.ch42_results_cache.extensions"""
from labs.ch42_results_cache import results_cache_lab as lab


def repeated_mistakes(pool=5000):
    """ex5: wrong numbers come from 5,000 common mistakes, so they repeat."""
    return {m: lab.penetration(m, invalid_pool=pool) for m in ("plain", "negative", "bloom")}


def bloom_sizes(rates=(0.1, 0.01, 0.001)):
    """ex6: memory for a filter of 600,000 numbers, and queries that still reach the database."""
    out = []
    for r in rates:
        b = lab.Bloom(lab.CANDIDATES, r)
        out.append((r, len(b.bits) / 1024, b.k, lab.penetration("bloom", fp_rate=r)))
    return out


def betas(values=(0.5, 1.0, 2.0, 4.0)):
    """ex7: how eagerly XFetch refreshes, at 500 requests a second."""
    return [(b, *lab.stampede("early", beta=b)) for b in values]


if __name__ == "__main__":
    r = repeated_mistakes()
    print(f"ex5 wrong numbers from 5,000 common mistakes: plain {r['plain']:,}, negative caching {r['negative']:,}, "
          f"Bloom filter {r['bloom']:,} database queries")
    for rate, kb, k, db in bloom_sizes():
        print(f"ex6 Bloom filter at {rate:.1%} false positives: {kb:,.0f} KB, {k} hashes; {db:,} database queries")
    for b, rebuilds, waited in betas():
        print(f"ex7 XFetch beta {b:g}: {rebuilds} rebuilds in 2 minutes; {waited:,} requests waited")
