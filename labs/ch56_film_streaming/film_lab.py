"""Chapter 56 lab: a streaming service for local films.

Films are watched in five regions, each with its own languages and tastes.
The service puts servers inside internet providers in each region and fills
them overnight, when bandwidth is cheap. Part A decides what to put on a
region's servers. Part B steers each viewer to one of a city's four servers.
"""
import argparse
import random
import zlib
from collections import Counter

FILMS, LANGUAGES, REGIONS = 3000, 5, 5


def tastes(seed=56):
    """Each film has a language and a base appeal (Zipf). Each region watches
    films in its own language five times as much."""
    rng = random.Random(seed)
    lang = [rng.randrange(LANGUAGES) for _ in range(FILMS)]
    order = list(range(FILMS))
    rng.shuffle(order)
    appeal = [0.0] * FILMS
    for rank, f in enumerate(order, 1):
        appeal[f] = 1 / rank
    weights = [[appeal[f] * (5 if lang[f] == r else 1) for f in range(FILMS)] for r in range(REGIONS)]
    return weights


def day_views(weights, views=50_000, new_releases=(), release_share=0.25, seed=0):
    """One day's views per region. New releases (film ids past the catalogue)
    take `release_share` of views, split between them."""
    rng = random.Random(seed)
    out = []
    for r in range(REGIONS):
        c = Counter(rng.choices(range(FILMS), weights=weights[r], k=int(views * (1 - release_share * bool(new_releases)))))
        for f in new_releases:
            c[f] += int(views * release_share / len(new_releases))
        out.append(c)
    return out


def fill(policy, yesterday, region, capacity=300, releases=()):
    if policy == "global":
        total = Counter()
        for c in yesterday:
            total.update(c)
        return {f for f, _ in total.most_common(capacity)}
    if policy == "regional":
        return {f for f, _ in yesterday[region].most_common(capacity)}
    # regional plus tomorrow's releases, which yesterday's counts cannot know about
    return set(releases) | {f for f, _ in yesterday[region].most_common(capacity - len(releases))}


def hit_rate(policy, capacity=300, seed=560):
    weights = tastes()
    yesterday = day_views(weights, seed=seed)
    releases = tuple(range(FILMS, FILMS + 10))
    tomorrow = day_views(weights, new_releases=releases, seed=seed + 1)
    hits = total = 0
    for r in range(REGIONS):
        if policy == "on-demand":
            hits += lru_day(tomorrow[r], yesterday[r], capacity, seed + r)[0]
        else:
            on_server = fill(policy, yesterday, r, capacity, releases)
            hits += sum(n for f, n in tomorrow[r].items() if f in on_server)
        total += sum(tomorrow[r].values())
    return hits / total


def lru_day(views, warm, capacity, seed):
    """No overnight fill: the server starts with yesterday's top films and
    copies a film in from the origin, at peak time, on a miss.
    Returns (views served from the server, films copied in during the day)."""
    rng = random.Random(seed)
    stream = [f for f, n in views.items() for _ in range(n)]
    rng.shuffle(stream)
    cache = {f: i for i, (f, _) in enumerate(warm.most_common(capacity))}
    hits, copies, clock = 0, 0, capacity
    for f in stream:
        clock += 1
        if f in cache:
            hits += 1
        else:
            copies += 1
            if len(cache) >= capacity:
                del cache[min(cache, key=cache.get)]
        cache[f] = clock
    return hits, copies


def spread(films, holds, room):
    """Place films on servers by hash; a full server passes the film to the next."""
    for f in films:
        s = zlib.crc32(str(f).encode()) % len(holds)
        while len(holds[s]) >= room:
            s = (s + 1) % len(holds)
        holds[s].add(f)


def steer(policy, streams=3600, servers=4, slots=1000, capacity=300, near=(0.4, 0.3, 0.2, 0.1), seed=561):
    """Concurrent streams in one city. Returns (streams sent to the origin
    because no server could take them, films available in the city)."""
    rng = random.Random(seed)
    weights = tastes()[0]
    ranked = sorted(range(FILMS), key=lambda f: -weights[f])
    if policy in ("nearest", "least-loaded"):
        holds = [set(ranked[:capacity]) for _ in range(servers)]
    elif policy == "split":
        holds = [set() for _ in range(servers)]
        spread(ranked[:capacity * servers], holds, capacity)
    else:                                              # 'hot-everywhere': the top 60 on every server, the rest split
        hot = set(ranked[:60])
        holds = [set(hot) for _ in range(servers)]
        spread(ranked[60:60 + (capacity - 60) * servers], holds, capacity)
    load = [0] * servers
    to_origin = 0
    for _ in range(streams):
        film = rng.choices(range(FILMS), weights=weights)[0]
        home = rng.choices(range(servers), weights=near)[0]
        have = [s for s in range(servers) if film in holds[s]]
        if policy == "nearest":
            choice = home if film in holds[home] and load[home] < slots else None
        else:
            free = [s for s in have if load[s] < slots]
            choice = min(free, key=lambda s: (load[s], s != home)) if free else None
        if choice is None:
            to_origin += 1
        else:
            load[choice] += 1
    return to_origin, len(set().union(*holds))


def expected_load(streams=3600, servers=4, capacity=300, top=5):
    """The worked example: expected streams for the top films, and per server
    when the most watched films are split across servers by hash."""
    weights = tastes()[0]
    total = sum(weights)
    ranked = sorted(range(FILMS), key=lambda f: -weights[f])
    holds = [set() for _ in range(servers)]
    spread(ranked[:capacity * servers], holds, capacity)
    return ([round(weights[f] / total * streams) for f in ranked[:top]],
            [round(sum(weights[f] for f in h) / total * streams) for h in holds])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 56 lab")
    ap.add_argument("--capacity", type=int, default=300, help="films a server holds (default 300)")
    ap.add_argument("--streams", type=int, default=3600, help="concurrent streams in the city in Part B (default 3600)")
    args = ap.parse_args()

    print(f"Part A: tomorrow's views served from a region's servers ({args.capacity} films of 3,000; 10 new releases)")
    for p in ("on-demand", "global", "regional", "regional+releases"):
        print(f"  {p:17}: {hit_rate(p, args.capacity):.1%} of views")

    print(f"\nPart B: {args.streams:,} streams in a city with 4 servers of 1,000 streams each")
    for p in ("nearest", "least-loaded", "split", "hot-everywhere"):
        origin, films = steer(p, args.streams, capacity=args.capacity)
        print(f"  {p:14}: {origin:4} streams sent to the origin; {films:,} films in the city")
