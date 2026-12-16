"""Chapter 51 answer key, exercises 4 to 6. Run: python -m solutions.ch51_photo_marketplace.extensions"""
from labs.ch51_photo_marketplace import marketplace_lab as lab


def id_limits():
    """ex4: how long the 41-bit clock lasts, and ids per second per shard."""
    ms = 1 << (63 - lab.SHARD_BITS - lab.SEQ_BITS)            # keep the top bit clear: ids stay positive
    years = ms / (365.25 * 86_400_000)
    return years, 2026 + years, (1 << lab.SEQ_BITS) * 1000


def keep_originals(listings=1_000_000, photos_each=4):
    """ex5: storage if originals are dropped once the 1280px variant exists."""
    with_originals = lab.variant_storage(listings, photos_each)
    variants_only = with_originals - listings * photos_each * lab.ORIGINAL_PX * lab.BYTES_PER_PX / 1e9
    return with_originals, variants_only


def shards_needed(rate=6000, values=(4, 8, 16)):
    """ex6 (a): counter rows for 6,000 likes a second."""
    return [(n, *lab.likes(rate, shards=n)[:2]) for n in values]


def buffered(rate=6000, flush_ms=(100, 1000)):
    """ex6 (b): add likes up in memory and write the total every flush_ms.
    Returns (flush ms, writes a second, likes lost if the server crashes just before a flush)."""
    return [(f, 1000 / f, rate * f / 1000) for f in flush_ms]


if __name__ == "__main__":
    years, until, per_s = id_limits()
    print(f"ex4 the 40-bit clock lasts {years:.1f} years, to {until:.0f}; each shard can make {per_s:,} ids a second")
    a, b = keep_originals()
    print(f"ex5 with originals {a:,.0f} GB; variants only {b:,.0f} GB")
    for n, p99, queued in shards_needed():
        print(f"ex6 6,000 likes a second on {n:2} rows: p99 wait {p99:6,.0f} ms, {queued:6,} still queued")
    for f, writes, lost in buffered():
        print(f"ex6 buffer and flush every {f:4} ms: {writes:g} write{'s' if writes != 1 else ''} a second; up to {lost:,.0f} likes lost in a crash")
