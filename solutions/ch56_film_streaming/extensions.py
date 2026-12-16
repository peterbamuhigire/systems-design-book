"""Chapter 56 answer key, exercises 4 to 6. Run: python -m solutions.ch56_film_streaming.extensions"""
import random

from labs.ch56_film_streaming import film_lab as lab


def capacities(values=(150, 300, 600)):
    """ex4: how the share of views served locally grows with server size."""
    return [(c, lab.hit_rate("on-demand", c), lab.hit_rate("regional+releases", c)) for c in values]


def hot_sizes(values=(20, 60, 150)):
    """ex5: how many of the top films to copy to every server."""
    return [(h, *steer_hot(h)) for h in values]


def steer_hot(hot_n, streams=3600, servers=4, slots=1000, capacity=300, near=(0.4, 0.3, 0.2, 0.1), seed=561):
    rng = random.Random(seed)
    weights = lab.tastes()[0]
    ranked = sorted(range(lab.FILMS), key=lambda f: -weights[f])
    hot = set(ranked[:hot_n])
    holds = [set(hot) for _ in range(servers)]
    lab.spread(ranked[hot_n:hot_n + (capacity - hot_n) * servers], holds, capacity)
    load, to_origin = [0] * servers, 0
    for _ in range(streams):
        film = rng.choices(range(lab.FILMS), weights=weights)[0]
        home = rng.choices(range(servers), weights=near)[0]
        free = [s for s in range(servers) if film in holds[s] and load[s] < slots]
        if free:
            load[min(free, key=lambda s: (load[s], s != home))] += 1
        else:
            to_origin += 1
    return to_origin, len(set().union(*holds))


def night_versus_peak(seed=560, film_gb=4):
    """ex6: GB copied overnight by the regional+releases fill, against GB copied
    at peak time by on-demand caching, summed over the five regions."""
    weights = lab.tastes()
    yesterday = lab.day_views(weights, seed=seed)
    releases = tuple(range(lab.FILMS, lab.FILMS + 10))
    tomorrow = lab.day_views(weights, new_releases=releases, seed=seed + 1)
    night = peak = 0
    for r in range(lab.REGIONS):
        before = {f for f, _ in yesterday[r].most_common(300)}
        after = lab.fill("regional+releases", yesterday, r, 300, releases)
        night += len(after - before)
        peak += lab.lru_day(tomorrow[r], yesterday[r], 300, seed + r)[1]
    return night * film_gb, peak * film_gb


if __name__ == "__main__":
    for c, lru, fill in capacities():
        print(f"ex4 {c} films a server: on-demand {lru:.1%}; regional+releases {fill:.1%}")
    for h, origin, films in hot_sizes():
        print(f"ex5 top {h:3} on every server: {origin} streams to the origin; {films:,} films in the city")
    night, peak = night_versus_peak()
    print(f"ex6 overnight fill copies {night:,} GB; on-demand copies {peak:,} GB at peak time")
