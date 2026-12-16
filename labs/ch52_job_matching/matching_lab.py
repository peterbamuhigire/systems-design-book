"""Chapter 52 lab: matching casual workers with nearby jobs.

Households and small businesses post short jobs (laundry, painting, a day on
a building site); workers nearby see them. Part A finds workers within a radius
using geohash cells instead of measuring the distance to everyone. Part B
records a match when the employer and the worker have both said yes, even when
they say it at the same moment.
"""
import argparse
import math
import random
from collections import defaultdict

BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"


def encode(lat, lon, precision):
    """Standard geohash: interleave longitude and latitude bits, 5 bits a character."""
    lat_lo, lat_hi, lon_lo, lon_hi = -90.0, 90.0, -180.0, 180.0
    bits, ch, even, out = 0, 0, True, []
    while len(out) < precision:
        if even:
            mid = (lon_lo + lon_hi) / 2
            ch = ch * 2 + (lon >= mid)
            lon_lo, lon_hi = (mid, lon_hi) if lon >= mid else (lon_lo, mid)
        else:
            mid = (lat_lo + lat_hi) / 2
            ch = ch * 2 + (lat >= mid)
            lat_lo, lat_hi = (mid, lat_hi) if lat >= mid else (lat_lo, mid)
        even = not even
        bits += 1
        if bits == 5:
            out.append(BASE32[ch])
            bits, ch = 0, 0
    return "".join(out)


def cell_size(precision):
    """(height, width) of a cell in degrees."""
    lon_bits = (5 * precision + 1) // 2
    lat_bits = 5 * precision // 2
    return 180 / 2 ** lat_bits, 360 / 2 ** lon_bits


def neighbours(lat, lon, precision):
    """The point's cell and the eight around it."""
    h, w = cell_size(precision)
    return {encode(lat + dy * h, lon + dx * w, precision) for dy in (-1, 0, 1) for dx in (-1, 0, 1)}


def km(a, b):
    """Great-circle distance (haversine)."""
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    d = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(d))


def city(workers=20_000, jobs=200, seed=52):
    """Workers clustered around a few neighbourhoods of a city near the equator."""
    rng = random.Random(seed)
    centres = [(rng.uniform(0.22, 0.43), rng.uniform(32.47, 32.73)) for _ in range(12)]
    people = []
    for _ in range(workers):
        la, lo = rng.choice(centres)
        people.append((la + rng.gauss(0, 0.02), lo + rng.gauss(0, 0.02)))
    posts = [(rng.uniform(0.22, 0.43), rng.uniform(32.47, 32.73)) for _ in range(jobs)]
    return people, posts


def search(people, posts, radius_km=3.0, precision=5, cells="nine"):
    """For each job, the workers within the radius. 'scan' measures every worker;
    'own' looks only in the job's cell; 'nine' looks in the cell and its eight
    neighbours. Returns (found per job, distance calculations)."""
    index = defaultdict(list)
    for i, p in enumerate(people):
        index[encode(*p, precision)].append(i)
    found, work = [], 0
    for job in posts:
        if cells == "scan":
            candidates = range(len(people))
        else:
            keys = {encode(*job, precision)} if cells == "own" else neighbours(*job, precision)
            candidates = [i for k in keys for i in index[k]]
        work += len(candidates)
        found.append({i for i in candidates if km(job, people[i]) <= radius_km})
    return found, work


def mutual(pairs=1000, strategy="check-then-write", seed=520):
    """Employer and worker both say yes at about the same moment. Each side runs
    two steps (record my yes; look for the other's yes), and the two sides'
    steps interleave at random. Returns (matches missed, matches announced twice)."""
    rng = random.Random(seed)
    missed = doubled = 0
    for _ in range(pairs):
        likes, matches, announced = set(), set(), 0
        if strategy == "check-then-write":
            programs = {s: ["check", "write"] for s in "EW"}
        else:
            programs = {s: ["write", "check"] for s in "EW"}
        order = ["E", "E", "W", "W"]
        rng.shuffle(order)
        for side in order:
            step = programs[side].pop(0)
            other = "W" if side == "E" else "E"
            if step == "write":
                likes.add(side)
            elif other in likes:                       # the other side has said yes: a match
                if strategy == "insert-match-once":
                    if "EW" not in matches:            # stands for an insert that fails if the row exists
                        matches.add("EW")
                        announced += 1
                else:
                    announced += 1
        missed += announced == 0
        doubled += announced > 1
    return missed, doubled


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 52 lab")
    ap.add_argument("--radius-km", type=float, default=3.0, help="search radius in Part A (default 3)")
    ap.add_argument("--precision", type=int, default=5, help="geohash characters in Part A (default 5)")
    args = ap.parse_args()

    people, posts = city()
    h, w = cell_size(args.precision)
    print(f"Part A: 200 jobs, 20,000 workers, radius {args.radius_km:g} km; "
          f"geohash precision {args.precision} (cells {h * 111.2:.2f} km x {w * 111.2:.2f} km here)")
    truth, scan_work = search(people, posts, args.radius_km, args.precision, "scan")
    total = sum(map(len, truth))
    print(f"  measure every worker  : {total:,} workers found; {scan_work:,} distance calculations")
    for cells in ("own", "nine"):
        found, work = search(people, posts, args.radius_km, args.precision, cells)
        missed = sum(len(t - f) for t, f in zip(truth, found))
        label = "the job's cell only" if cells == "own" else "cell and 8 neighbours"
        print(f"  {label:22}: {sum(map(len, found)):,} found, {missed:,} missed; {work:,} distance calculations")

    print("\nPart B: 1,000 employer-worker pairs both say yes at the same moment")
    for strategy in ("check-then-write", "write-then-check", "insert-match-once"):
        missed, doubled = mutual(strategy=strategy)
        print(f"  {strategy:17}: {missed:3} matches missed; {doubled:3} announced twice")
