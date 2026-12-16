"""Chapter 52 answer key, exercises 4 to 6. Run: python -m solutions.ch52_job_matching.extensions"""
import math
import random

from labs.ch52_job_matching import matching_lab as lab


def precision_for(radii=(1, 3, 10)):
    """ex4: the finest precision whose cells are still at least the radius on
    their shorter side, and what the nine-cell search costs with it."""
    people, posts = lab.city()
    out = []
    for r in radii:
        p = max(q for q in range(1, 9) if min(lab.cell_size(q)) * 111.2 >= r)
        truth, _ = lab.search(people, posts, r, p, "scan")
        found, work = lab.search(people, posts, r, p, "nine")
        out.append((r, p, sum(len(t - f) for t, f in zip(truth, found)), work))
    return out


def gaps(max_gap_s=(0.1, 1, 10), step_ms=5, pairs=100_000, seed=521):
    """ex5: the two yeses come up to max_gap seconds apart; each side's check and
    write are step_ms apart. Check-then-write misses a match only when each side
    checks before the other writes."""
    rng = random.Random(seed)
    out = []
    for g in max_gap_s:
        missed = 0
        for _ in range(pairs):
            e = rng.uniform(0, g * 1000)
            w = rng.uniform(0, g * 1000)
            if e < w + step_ms and w < e + step_ms:   # each checked before the other's write
                missed += 1
        out.append((g, missed / pairs))
    return out


def moving_workers(workers=1000, minutes=60, step_m=200, seed=522):
    """ex6: workers walk 200 m a minute in random directions. How often does a
    worker's cell change, so the index must be updated?"""
    out = []
    for p in (5, 6, 7):
        changes = 0
        r = random.Random(seed)
        for _ in range(workers):
            la, lo = r.uniform(0.22, 0.43), r.uniform(32.47, 32.73)
            cell = lab.encode(la, lo, p)
            for _ in range(minutes):
                a = r.uniform(0, 6.283185307179586)
                la += step_m / 111_200 * math.sin(a)
                lo += step_m / 111_200 * math.cos(a)
                new = lab.encode(la, lo, p)
                changes += new != cell
                cell = new
        out.append((p, changes / (workers * minutes)))
    return out


if __name__ == "__main__":
    for r, p, missed, work in precision_for():
        print(f"ex4 radius {r:2} km: precision {p}; {missed} missed; {work:,} distance calculations")
    for g, share in gaps():
        print(f"ex5 yeses up to {g:g} s apart: check-then-write misses {share:.2%} of matches")
    for p, share in moving_workers():
        print(f"ex6 precision {p}: a worker walking 200 m a minute changes cell in {share:.1%} of minutes")
