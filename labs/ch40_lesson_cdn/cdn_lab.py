"""Chapter 40 lab: a video-lesson delivery network for rural schools.

200 schools in 20 districts stream recorded lessons. Each district has an edge
cache; a regional cache (the origin shield) can sit between the edges and the
origin in the capital. Part A counts what reaches the origin with and without
the shield. Part B re-checks lessons every hour for corrections and compares refreshing
them while a teacher waits with serving the stale copy while refreshing.
Part C releases a new lesson that every school opens at 08:00.
"""
import argparse
import collections
import random

LESSONS, SCHOOLS, DISTRICTS = 2000, 200, 20


class Cache:
    """An LRU cache whose entries go stale `ttl` seconds after they were fetched."""

    def __init__(self, capacity, ttl=None):
        self.items = collections.OrderedDict()           # lesson -> time fetched
        self.capacity, self.ttl = capacity, ttl

    def look(self, lesson, now):
        """'fresh', 'stale' or 'miss'."""
        if lesson not in self.items:
            return "miss"
        self.items.move_to_end(lesson)
        if self.ttl is not None and now - self.items[lesson] > self.ttl:
            return "stale"
        return "fresh"

    def put(self, lesson, now):
        self.items[lesson] = now
        self.items.move_to_end(lesson)
        if len(self.items) > self.capacity:
            self.items.popitem(last=False)


def week_of_requests(n=200_000, seed=40):
    """(time in seconds, school, lesson) over 7 school days, Zipf popularity."""
    rng = random.Random(seed)
    weights = [1 / (i + 1) for i in range(LESSONS)]
    lessons = rng.choices(range(LESSONS), weights=weights, k=n)
    times = sorted(rng.uniform(0, 7 * 86_400) for _ in range(n))
    return [(t, rng.randrange(SCHOOLS), l) for t, l in zip(times, lessons)]


def run(requests, shield, edge_size=100, shield_size=600, ttl=None, swr=False):
    edges = [Cache(edge_size, ttl) for _ in range(DISTRICTS)]
    regional = Cache(shield_size, ttl)
    out = collections.Counter()

    def fetch_from_above(lesson, now):
        """What an edge does on a miss or to refresh: ask the shield, or the origin."""
        if shield:
            state = regional.look(lesson, now)
            if state != "fresh":
                out["origin"] += 1
                out["origin_revalidations"] += state == "stale"
                regional.put(lesson, now)
            out["shield"] += 1
        else:
            out["origin"] += 1

    for now, school, lesson in requests:
        edge = edges[school % DISTRICTS]
        state = edge.look(lesson, now)
        if state == "fresh":
            out["edge_hit"] += 1
            continue
        if state == "stale" and swr:
            out["served_stale"] += 1             # the teacher gets the stale copy at once
            fetch_from_above(lesson, now)        # refreshed in the background
            edge.put(lesson, now)
            continue
        out["waited"] += 1                       # the teacher waits for the fetch
        fetch_from_above(lesson, now)
        edge.put(lesson, now)
    return out


def release_burst(coalesce, schools=SCHOOLS, fetch_s=2.0, seed=41):
    """At 08:00 every school opens a new lesson within 5 seconds, and fetching
    it from the origin takes 2 s. Without coalescing, every request that finds
    its edge and the shield still empty-handed starts another origin fetch;
    with it, requests wait for the fetch already in flight."""
    rng = random.Random(seed)
    arrivals = sorted(rng.uniform(0, 5) for _ in range(schools))
    shield_ready, edge_ready, origin = None, {}, 0
    for t, school in zip(arrivals, range(schools)):
        d = school % DISTRICTS
        if d in edge_ready and (t >= edge_ready[d] or coalesce):
            continue                             # the edge has it, or is already getting it
        if shield_ready is not None and (t >= shield_ready or coalesce):
            edge_ready.setdefault(d, max(t, shield_ready))
            continue                             # the shield has it, or is already getting it
        origin += 1                              # one more fetch all the way to the capital
        shield_ready = shield_ready or t + fetch_s
        edge_ready.setdefault(d, t + fetch_s)
    return origin


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 40 lab")
    ap.add_argument("--edge-size", type=int, default=100, help="lessons each district edge holds (default 100)")
    ap.add_argument("--ttl-hours", type=float, default=1, help="hours a cached lesson stays fresh in Part B (default 1)")
    args = ap.parse_args()
    reqs = week_of_requests()

    print(f"Part A: {len(reqs):,} lesson views in a week; edges hold {args.edge_size} lessons, the shield 600")
    for shield in (False, True):
        r = run(reqs, shield, edge_size=args.edge_size)
        print(f"  {'with shield   ' if shield else 'without shield'}: edge hit ratio {r['edge_hit'] / len(reqs):.1%}; "
              f"fetches from the origin {r['origin']:,}")

    ttl = args.ttl_hours * 3600
    print(f"\nPart B: with the shield; lessons are checked for corrections {args.ttl_hours:g} hour{'s' if args.ttl_hours != 1 else ''} after they were fetched")
    for swr in (False, True):
        r = run(reqs, True, edge_size=args.edge_size, ttl=ttl, swr=swr)
        label = "stale-while-revalidate" if swr else "refresh while waiting "
        print(f"  {label}: teachers waited on {r['waited']:,} views; served stale {r['served_stale']:,}; "
              f"origin fetches {r['origin']:,}")

    print("\nPart C: a new lesson released; all 200 schools open it within 5 seconds; an origin fetch takes 2 s")
    for c in (False, True):
        print(f"  {'shield coalesces requests' if c else 'no coalescing            '}: {release_burst(c)} fetch{'es' if release_burst(c) != 1 else ''} from the origin")
