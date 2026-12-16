"""Chapter 51 lab: a photo marketplace for second-hand goods.

Sellers post photos of what they sell; buyers scroll a feed on their phones
and like listings. Part A builds 64-bit listing ids that carry their shard and
sort by time. Part B serves the right size of each photo. Part C counts likes
on a listing that suddenly gets thousands a second.
"""
import argparse
import random

EPOCH_MS = 1_767_225_600_000          # 2026-01-01 00:00 UTC
SHARD_BITS, SEQ_BITS = 13, 10


def make_id(ms, shard, seq):
    """40 bits of milliseconds since the epoch, 13 bits of logical shard, 10 bits of
    sequence; the 64th bit stays 0 so ids are positive."""
    return ((ms - EPOCH_MS) << (SHARD_BITS + SEQ_BITS)) | (shard << SEQ_BITS) | seq


def parse_id(i):
    return ((i >> (SHARD_BITS + SEQ_BITS)) + EPOCH_MS, (i >> SEQ_BITS) & ((1 << SHARD_BITS) - 1), i & ((1 << SEQ_BITS) - 1))


def moved_on_growth(rows=100_000, before=4, after=5, logical=8192, seed=51):
    """Share of rows that change database when going from `before` to `after`
    databases: placing rows by id mod databases, or placing logical shards
    (fixed in each id) and moving whole shards."""
    rng = random.Random(seed)
    ids = [rng.getrandbits(48) for _ in range(rows)]
    by_mod = sum(i % before != i % after for i in ids) / rows
    # logical shards in contiguous ranges per database: re-splitting the ranges moves many
    by_range = sum((i % logical) * before // logical != (i % logical) * after // logical for i in ids) / rows
    # a shard map: the new database takes every fifth logical shard; the rest stay put
    shard_map = {s: s % before for s in range(logical)}
    grown = {s: (after - 1 if s % after == after - 1 else db) for s, db in shard_map.items()}
    minimal = sum(shard_map[i % logical] != grown[i % logical] for i in ids) / rows
    return by_mod, by_range, minimal


# Part B: photo sizes. A JPEG of a phone photo is about 0.25 bytes per pixel.
VARIANTS = {"thumb 200px": 200 * 150, "feed 640px": 640 * 480, "large 1280px": 1280 * 960}
ORIGINAL_PX = 4000 * 3000
BYTES_PER_PX = 0.25


def feed_data(photos=30, variant="feed 640px"):
    """MB a phone downloads to show a feed of `photos` listings."""
    px = ORIGINAL_PX if variant == "original" else VARIANTS[variant]
    return photos * px * BYTES_PER_PX / 1e6


def variant_storage(listings=1_000_000, photos_each=4, opened_large=0.15, eager=True):
    """GB stored for originals plus variants. Eager makes every variant at upload;
    lazy makes 'large' only when someone first opens the photo full screen."""
    per_variant = {k: px * BYTES_PER_PX for k, px in VARIANTS.items()}
    photos = listings * photos_each
    total = photos * ORIGINAL_PX * BYTES_PER_PX
    for k, b in per_variant.items():
        share = opened_large if (k == "large 1280px" and not eager) else 1.0
        total += photos * share * b
    return total / 1e9


def likes(rate=3000, seconds=10, shards=1, write_ms=1.0, seed=510):
    """A listing receives `rate` likes a second. Each like is a write to one
    counter row that holds a lock for `write_ms`; with shards, a like goes to a
    random one of `shards` rows and a read sums them. Returns (p99 wait ms,
    likes still queued at the end, rows read per view)."""
    rng = random.Random(seed)
    free_at = [0.0] * shards
    waits, t, end = [], 0.0, seconds * 1000
    while True:
        t += rng.expovariate(rate / 1000)
        if t > end:
            break
        s = rng.randrange(shards)
        start = max(t, free_at[s])
        waits.append(start - t)
        free_at[s] = start + write_ms
    waits.sort()
    queued = sum(max(0.0, f - end) / write_ms for f in free_at)
    return waits[int(0.99 * len(waits))], round(queued), shards


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 51 lab")
    ap.add_argument("--shards", type=int, default=8, help="counter rows for one listing's likes in Part C (default 8)")
    ap.add_argument("--likes-per-s", type=int, default=3000, help="likes a second on the hot listing (default 3000)")
    args = ap.parse_args()

    print("Part A: listing ids that carry their shard")
    i = make_id(EPOCH_MS + 345 * 86_400_000 + 37_000, 1234, 7)
    ms, shard, seq = parse_id(i)
    print(f"  id {i} -> day {(ms - EPOCH_MS) // 86_400_000} of 2026, logical shard {shard}, sequence {seq}")
    later = make_id(EPOCH_MS + 345 * 86_400_000 + 37_001, 2, 0)
    print(f"  an id made 1 ms later on shard 2 is larger: {later > i}")
    by_mod, by_range, minimal = moved_on_growth()
    print("  growing from 4 to 5 databases moves:")
    print(f"    id mod databases          : {by_mod:.1%} of rows")
    print(f"    shard ranges re-split     : {by_range:.1%} of rows")
    print(f"    shard map, new db gets 1/5: {minimal:.1%} of rows")

    print("\nPart B: a feed of 30 listings on a phone")
    for v in ("original", "feed 640px", "thumb 200px"):
        print(f"  {v:12}: {feed_data(variant=v):7.1f} MB")
    print(f"  storage for 1 million listings x 4 photos: every variant at upload {variant_storage():,.0f} GB; "
          f"large made on first open {variant_storage(eager=False):,.0f} GB")

    print(f"\nPart C: {args.likes_per_s:,} likes a second on one listing for 10 s; each write holds a row lock for 1 ms")
    for n in (1, args.shards):
        p99, queued, reads = likes(args.likes_per_s, shards=n)
        print(f"  {n} counter row{'s' if n > 1 else ' '}: p99 wait {p99:8,.0f} ms; {queued:6,} likes still queued; "
              f"a view reads {reads} row{'s' if reads > 1 else ''}")
