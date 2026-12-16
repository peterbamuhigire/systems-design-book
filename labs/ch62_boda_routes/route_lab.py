"""Chapter 62 lab: a route planner for motorcycle-taxi deliveries.

Riders carry parcels across a city; the app shows a map and the fastest
route. Part A works out which map tiles a phone needs. Part B finds fastest
routes with Dijkstra and A*, and with a heuristic that overestimates. Part C
reroutes a rider when a road ahead jams.
"""
import argparse
import heapq
import math
import random

# ---------------------------------------------------------------- Part A


def tile(lat, lon, zoom):
    """Web Mercator tile numbers (x, y) containing a point."""
    n = 2 ** zoom
    x = int((lon + 180) / 360 * n)
    lat_r = math.radians(lat)
    y = int((1 - math.asinh(math.tan(lat_r)) / math.pi) / 2 * n)
    return x, y


def tiles_for(box, zoom):
    """Tiles covering a (south, west, north, east) box."""
    s, w, n, e = box
    x0, y0 = tile(n, w, zoom)
    x1, y1 = tile(s, e, zoom)
    return (x1 - x0 + 1) * (y1 - y0 + 1)


CITY = (0.20, 32.45, 0.45, 32.75)                      # a city near the equator, about 28 km by 33 km

# ---------------------------------------------------------------- Part B


def city_graph(size=60, spacing_m=200, seed=62):
    """A grid of junctions 200 m apart. Every tenth street is a main road
    (40 km/h); others run at 12 to 25 km/h; 10% of street segments do not exist."""
    rng = random.Random(seed)
    edges = {}
    for i in range(size):
        for j in range(size):
            for di, dj in ((0, 1), (1, 0)):
                a, b = (i, j), (i + di, j + dj)
                if b[0] >= size or b[1] >= size or rng.random() < 0.10:
                    continue
                main = (i % 10 == 0 and di == 0) or (j % 10 == 0 and dj == 0)
                kmh = 40 if main else rng.uniform(12, 25)
                minutes = spacing_m / 1000 / kmh * 60
                edges.setdefault(a, []).append((b, minutes))
                edges.setdefault(b, []).append((a, minutes))
    return edges


def route(edges, start, goal, assumed_kmh=None, spacing_m=200):
    """Dijkstra when assumed_kmh is None; otherwise A* with the straight-line
    distance driven at assumed_kmh as the estimate of time left.
    Returns (minutes, path, junctions taken off the queue)."""
    def h(n):
        if assumed_kmh is None:
            return 0.0
        d = math.dist(n, goal) * spacing_m / 1000
        return d / assumed_kmh * 60
    best = {start: 0.0}
    prev, done, explored = {}, set(), 0
    queue = [(h(start), 0.0, start)]
    while queue:
        _, g, n = heapq.heappop(queue)
        if n in done:
            continue
        done.add(n)
        explored += 1
        if n == goal:
            path = [n]
            while path[-1] != start:
                path.append(prev[path[-1]])
            return g, path[::-1], explored
        for m, w in edges.get(n, []):
            ng = g + w
            if ng < best.get(m, float("inf")):
                best[m], prev[m] = ng, n
                heapq.heappush(queue, (ng + h(m), ng, m))
    return float("inf"), [], explored


def compare(trips=100, seed=620):
    """Dijkstra, A* with an honest estimate (40 km/h, the fastest road) and A*
    with an optimistic-looking but wrong one (20 km/h, which overestimates)."""
    edges = city_graph()
    rng = random.Random(seed)
    nodes = list(edges)
    out = {"dijkstra": [0, 0.0, 0], "a* 40 km/h": [0, 0.0, 0], "a* 20 km/h": [0, 0.0, 0]}
    for _ in range(trips):
        s, t = rng.sample(nodes, 2)
        base = None
        for name, kmh in (("dijkstra", None), ("a* 40 km/h", 40), ("a* 20 km/h", 20)):
            minutes, _, explored = route(edges, s, t, kmh)
            if base is None:
                base = minutes
            out[name][0] += explored
            out[name][1] += minutes - base
            out[name][2] += minutes > base + 1e-9
    return {k: (e / trips, extra, worse) for k, (e, extra, worse) in out.items()}


# ---------------------------------------------------------------- Part C

def jam(trips=100, jam_factor=8.0, seed=621):
    """Half way along each trip, the street segment the rider is about to take
    jams (eight times slower). Compare riding on, against rerouting from where the
    rider is. Returns (average minutes riding on, average minutes rerouted,
    trips where rerouting helped)."""
    edges = city_graph()
    rng = random.Random(seed)
    nodes = list(edges)
    on_total = re_total = helped = n = 0
    while n < trips:
        s, t = rng.sample(nodes, 2)
        minutes, path, _ = route(edges, s, t, 40)
        if len(path) < 10:
            continue
        cut = len(path) // 2
        bad = (path[cut], path[cut + 1])
        w = next(w for m, w in edges[bad[0]] if m == bad[1])
        ridden = sum(next(w for m, w in edges[a] if m == b) for a, b in zip(path[:cut], path[1:cut + 1]))
        ride_on = minutes + w * (jam_factor - 1)
        slow = {k: [(m, x * jam_factor if (k, m) in (bad, bad[::-1]) else x) for m, x in v] for k, v in edges.items()}
        rest, _, _ = route(slow, path[cut], t, 40)
        rerouted = ridden + rest
        on_total += ride_on
        re_total += rerouted
        helped += rerouted < ride_on - 1e-9
        n += 1
    return on_total / trips, re_total / trips, helped


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 62 lab")
    ap.add_argument("--zoom", type=int, default=15, help="map zoom level in Part A (default 15)")
    ap.add_argument("--jam-factor", type=float, default=8.0, help="how many times slower a jammed road is (default 8)")
    args = ap.parse_args()

    n = tiles_for(CITY, args.zoom)
    print(f"Part A: map tiles for the city at zoom {args.zoom}: {n:,} tiles, about {n * 20 / 1024:,.0f} MB at 20 KB a tile")
    print(f"  tile of a point in the city centre: {tile(0.3136, 32.5811, args.zoom)}")

    print("\nPart B: 100 trips on a 60 x 60 street grid")
    for name, (explored, extra, worse) in compare().items():
        print(f"  {name:11}: {explored:6.0f} junctions explored per trip; {worse:2} trips slower than the best, "
              f"{extra:.1f} minutes lost in all")

    on, re_, helped = jam(jam_factor=args.jam_factor)
    print(f"\nPart C: a road ahead jams ({args.jam_factor:g} times slower) half way along 100 trips")
    print(f"  ride on   : {on:.1f} minutes a trip on average")
    print(f"  reroute   : {re_:.1f} minutes a trip on average; rerouting helped on {helped} trips")
