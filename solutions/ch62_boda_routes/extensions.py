"""Chapter 62 answer key, exercises 5 to 7. Run: python -m solutions.ch62_boda_routes.extensions"""
import random

from labs.ch62_boda_routes import route_lab as lab


def zooms(values=(13, 14, 15, 16, 17), kb=20):
    """ex5: tiles and megabytes for an offline map of the city at each zoom."""
    return [(z, lab.tiles_for(lab.CITY, z), lab.tiles_for(lab.CITY, z) * kb / 1024) for z in values]


def estimates(speeds=(30, 40, 60), trips=100, seed=620):
    """ex6: A* with straight-line time at different assumed speeds."""
    edges = lab.city_graph()
    rng = random.Random(seed)
    nodes = list(edges)
    pairs = [rng.sample(nodes, 2) for _ in range(trips)]
    best = [lab.route(edges, s, t)[0] for s, t in pairs]
    out = []
    for kmh in speeds:
        explored = worse = 0
        for (s, t), b in zip(pairs, best):
            m, _, e = lab.route(edges, s, t, kmh)
            explored += e
            worse += m > b + 1e-9
        out.append((kmh, explored / trips, worse))
    return out


def jam_sizes(factors=(1.5, 2, 4, 8, 16)):
    """ex7: how bad must a jam be before rerouting pays?"""
    return [(f, *lab.jam(jam_factor=f)) for f in factors]


if __name__ == "__main__":
    for z, n, mb in zooms():
        print(f"ex5 zoom {z}: {n:,} tiles, about {mb:,.0f} MB")
    for kmh, explored, worse in estimates():
        print(f"ex6 A* assuming {kmh} km/h: {explored:.0f} junctions explored per trip; {worse} trips slower than the best")
    for f, on, re_, helped in jam_sizes():
        print(f"ex7 jam {f:g} times slower: ride on {on:.1f} min, reroute {re_:.1f} min; rerouting helped on {helped} trips")
