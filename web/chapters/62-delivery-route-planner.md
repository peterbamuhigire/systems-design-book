---
title: "A route planner for motorcycle-taxi deliveries"
description: "Count tiles, find the fastest route with Dijkstra and A, and decide when to reroute. A worked example, plain explanations and a lab to run yourself."
chapter: 62
part: 6
needs: [4, 52]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (graphs and indexes) and [Chapter 52](ch:52) (matching riders to jobs). You will meet: map tile, Dijkstra's algorithm, A\* search, admissible estimate, live position. Time: about 1.5 hours to read, 1 hour for the lab.*

![A helmeted motorcycle rider with a parcel box stops at a fork, one foot on the ground. One road is jammed with cars in both directions. The rider looks at the other road, a clear orange lane that runs up to the hills.](../images/ch62-opening.svg)

**Opening picture.** One road is jammed and the other is clear. A good route planner sees the jam in time and offers the faster way.

## 62.1 The problem: Show a city map on little data, find the fastest route and change it when a road jams

A delivery service uses motorcycle taxis to carry parcels across a city: documents to offices, medicine to homes, spare parts to garages. Riders use cheap phones with little data. The app must show a map without downloading the whole city every day, find the fastest route through streets whose speeds range from a fast main road to a crowded market lane, and change the route when a road ahead jams.

The chapter covers the three pieces under every routing app: map tiles, shortest paths on a road graph, and rerouting. The question: how can a phone with little data find the fastest route and still change it when a road jams?

## 62.2 Learning goals: Count tiles, find the fastest route with Dijkstra and A\*, and decide when to reroute

By the end of this chapter you will be able to:

- compute which map tiles cover an area at a zoom level, and what they cost;
- find the fastest route with Dijkstra's algorithm;
- speed it up with A\* and an admissible estimate;
- show what an overestimating estimate does;
- decide when rerouting is worth it.

## 62.3 Core ideas: Tiles, Dijkstra's algorithm, A\* and rerouting

**Map tile.** One square of the world map. The world map is cut into square tiles: 1 at zoom 0, 4 at zoom 1, 4^z at zoom z. A tile's x comes from longitude, its y from latitude through the Web Mercator projection. A phone fetches only the tiles on screen, and can keep a city's tiles for offline use.

**Dijkstra's algorithm.** Treat junctions as nodes and street segments as edges weighted by travel time. Repeatedly take the junction with the smallest time from the start and update the time to each neighbour if going through it is faster. When the goal comes off the queue, its time is the fastest.

**A\* search.** Dijkstra's algorithm with the queue ordered by time so far plus an estimate of the time left, so that the search heads towards the goal and explores far fewer junctions (Figure 62.1).

**Admissible estimate.** An estimate of the time left that never exceeds the true time, such as the straight-line distance driven at the fastest possible speed. With one, A\* still finds the fastest route. If the estimate can exceed the true time, A\* may stop with a slower route.

![Three maps of the same city of 60 by 60 junctions show one trip from a start near the lower right to a goal up and to the left; shaded junctions are the ones the search explored, and a blue line is the route it found. Dijkstra explores 1,537 junctions, most of the area around the start in every direction. A-star with an honest estimate at 40 km/h explores 860, mostly towards the goal, and finds a route just as fast, 18.5 minutes. A-star with an estimate at 20 km/h, so that the time left looks longer than it is, explores only 166 but its route takes 19.4 minutes. Averages over 100 trips: 1,624, 727 and 161 junctions, with 0, 0 and 74 trips slower than the fastest.](../images/ch62-figure-62-1.svg)

**Figure 62.1.** A good estimate narrows the search without missing the fastest route. Assuming a slow 20 km/h makes the time left look longer than it is; the search explores even less, but can return a slower route. Source: section 62.3 and the lab in section 62.7.

*Rerouting.* Live speeds change: a lorry blocks a lane, a market day fills a street. When the road ahead slows, search again from where the rider is, and suggest the new route if it saves enough to be worth turning.

**Live position.** The last place a rider's phone reported, shown to a waiting customer with its age. Every position is already old when it arrives, so the design starts with how old it may be. Table 52.3 updated a search index only when a worker changed cell; a moving dot on a map needs far more reports than that.

*Takeaway.* Cut the map into tiles, search by travel time with an honest estimate that never exceeds the true time, and search again when the road ahead slows.

## 62.4 Worked example: A point at latitude 0.3136 falls in tile 19349, 16355 at zoom 15

Find the tile at zoom 15 for a point at latitude 0.3136, longitude 32.5811 (n = 2^15 = 32,768 tiles across). Table 62.1 follows each step.

**Table 62.1.** From a coordinate to a map tile at zoom 15

| Step | Value |
| --- | --- |
| x = (longitude + 180) / 360 × n | 212.5811 / 360 × 32,768 = 19,349.6 → 19349 |
| y = (1 − asinh(tan(latitude)) / π) / 2 × n | (1 − 0.00547 / π) / 2 × 32,768 = 16,355.5 → 16355 |
| Tile | zoom 15, x 19349, y 16355 |

Near the equator a zoom-15 tile is about 1.2 km across, so a 28 km by 33 km city needs 644 of them.

*Steps to check the table.*

1. At zoom 15 there are n = 2^15 = 32,768 tiles across the world.
2. For x, add 180 to the longitude (212.5811), divide by 360 and multiply by n: 19,349.6, which drops to tile 19349.
3. For y, take the Mercator value (1 − 0.00547 / π) / 2 and multiply by n: 16,355.5, which drops to tile 16355.

*Try it with.* Work out the x tile at zoom 15 for longitude 32.60 on the same latitude. Is it the same tile, and how far east is the new point in kilometres?

*What live positions cost.* Suppose 8,000 riders are online, each phone reports every 4 s, and a report takes 100 bytes with its headers.

1. The server receives 8,000 ÷ 4 = 2,000 positions a second, or 200,000 bytes a second (1.6 Mbit/s).
2. At 40 km/h a rider covers 11.1 m a second, so the dot can be 44 m behind just before the next report.
3. Each new position replaces the last one in memory, so 8,000 riders need only 800,000 bytes. Keeping every position would add 72,000,000 rows in a 10-hour day.
4. Each customer is sent only their own rider: 1,500 waiting customers receive 375 positions a second.

When reports stop, the map must say so. After 10 s, when two reports in a row have been missed, turn the marker grey and show its age, such as "last seen 12 s ago", counting up. Do not slide the marker along a guessed route. After 2 minutes, remove it and stop offering that rider new jobs. The phone can report every 30 s while the rider is parked, which saves battery and data; the server must then know the rider is parked and wait longer.

## 62.5 Trade-offs in practice: Zoom levels, estimate strength, live speeds and the reroute threshold

- *Zoom levels offline.* Each zoom costs four times the last; keep high zoom only where riders need detail.
- *Estimate strength.* A higher admissible estimate explores less; a too-high one returns slower routes. Choose an honest estimate at the top speed when every trip must be the fastest; choose a stronger estimate only when a slightly slower route is acceptable and servers are scarce.
- *Live speeds.* Fresh speeds make better routes but need location reports from many riders and a graph that updates.
- *Reroute threshold.* Rerouting for tiny gains makes riders distrust the app; for big ones it saves real time. Reroute at a low threshold when a jam is bad; choose a higher threshold when the jam is mild and turning costs the rider more than it saves.

## 62.6 Common mistakes: Four ways a route planner sends riders the slow way or wastes their data

- *Shortest distance instead of fastest time.* A short market lane can be the slowest way.
- *An estimate at an average speed.* It overestimates on fast roads and misses the best route.
- *Downloading every zoom.* An offline map at zoom 17 is about 200 MB.
- *Rerouting from the start of the trip.* Search from where the rider is now.

## 62.7 The lab: Count tiles, route 100 trips and jam a road

*Goal.* Count the tiles a city needs; route 100 trips on a 60 × 60 street grid with Dijkstra, A\* with an honest estimate and A\* with an overestimate; jam a road half way along each trip and compare riding on with rerouting.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch62_boda_routes/route_lab.py` in the companion repository. Junctions are 200 m apart; every tenth street is a 40 km/h main road; others run at 12 to 25 km/h; 10% of segments are missing. Random choices use a fixed seed.

The search, Dijkstra or A\*:

```python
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
```

*Steps.*

1. Run `python -m labs.ch62_boda_routes.route_lab`.
2. Note the tile count; compare junctions explored and routes missed by the three searches; compare riding on with rerouting.
3. One zoom closer and a milder jam: `--zoom 16 --jam-factor 3`.

*Results to expect.* Table 62.2 gives the results (from the lab, default seed).

**Table 62.2.** Lab results: tiles, searches and a jam

| Run | Result |
| --- | --- |
| Part A, zoom 15 | 644 tiles, about 13 MB; centre point in tile (19349, 16355) |
| Part B, Dijkstra | 1,624 junctions explored per trip; always fastest |
| Part B, A\* at 40 km/h | 727 junctions per trip; always fastest |
| Part B, A\* at 20 km/h | 161 junctions per trip; 74 trips slower, 73.6 minutes lost in all |
| Part C, ride on through the jam | 19.5 minutes a trip |
| Part C, reroute | 18.1 minutes a trip; helped on 94 trips |
| `--zoom 16 --jam-factor 3` | 2,530 tiles, about 49 MB; ride on 17.6, reroute 17.4 minutes; helped on 27 trips |

The honest estimate halves the work and loses nothing; the overestimate cuts the work tenfold but sends riders the slow way on three trips in four. A bad jam is worth rerouting around; a mild one barely is.

*When your result differs.* The road graph and trip list use a fixed seed, so Table 62.2 must match exactly. If it differs, check that you left `--zoom` and `--jam-factor` at their defaults; only the last row changes them.

*Limits of the lab.* The road graph is a generated grid with made-up speeds, and a jam is a single factor on one road. Speeds do not come from live reports, and every rider follows the advice.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can compute a tile's x by hand.
- [ ] I can say why 40 km/h is the right speed for the estimate.
- [ ] I can say why rerouting helps less for a milder jam.

## 62.8 Exercises and review questions: Recall tiles and search, work out a tile, extend the lab

The answers are under Chapter 62 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How are map tiles numbered, and how does the count grow with zoom?
2. How does A\* differ from Dijkstra?
3. What makes an A\* estimate admissible?

*Apply*

4. At zoom 14, how many tiles lie across the world, and which tile x holds longitude 32.5811?

*Extend the lab*

5. How many tiles, and how many MB, does the city need at zooms 13 to 17?
6. Run A\* assuming 30, 40 and 60 km/h. How much does each explore, and does any miss the fastest route?
7. Jam the road 1.5, 2, 4, 8 and 16 times slower. When does rerouting pay?

*Diagnose*

8. A team speeds up A\* by assuming riders average 20 km/h on every road. The search explores far fewer junctions, but many riders get a slower route. Find the error.

*Interview question*

9. "Design a routing app for motorcycle-taxi riders on cheap phones with little data."

*Write your own*

10. Sketch five junctions near you with the travel minutes between them. Run Dijkstra's algorithm by hand and list the junctions in the order they leave the queue. Then double the time on one road, run it again and say how many minutes rerouting saves.

*Apply to live positions*

11. A courier firm has 3,000 riders online. Each phone sends a 120-byte position every 5 seconds, and riders reach 40 km/h. How many positions and bytes arrive each second, and how far can a rider move between two reports? A customer's map last heard from its rider 45 seconds ago: how far away could the rider be, and what should the map show?

## 62.9 Design record: A decision record for the route planner

One rule in Table 62.3 needs protecting from a well-meant speed-up: the estimate uses the fastest road's speed. At 40 km/h the search explored 727 junctions and missed no route; at 20 km/h it explored only 161 and sent 74 of 100 trips the slow way. The template is in Appendix A.

**Table 62.3.** Decision record for the route planner

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Offline map | Tiles at zoom 15, with zoom 16 only for busy areas | Zoom 15 needs 644 tiles, about 13 MB; zoom 16 needs 2,530, about 49 MB; zoom 17 needs 10,120, about 198 MB (from the answer-key extensions) | Phones get more storage or data gets cheaper |
| Search | A\* with an estimate at 40 km/h, the fastest road | 727 junctions explored per trip against 1,624 for Dijkstra, and always the fastest route (from the lab) | Roads faster than 40 km/h join the graph |
| Estimate | Never below the fastest speed on the map | An estimate at 20 km/h explores 161 junctions but sends 74 of 100 trips the slow way, 73.6 minutes lost in all; 30 km/h still misses on 29 trips (from the lab and the answer-key extensions) | The speed limits in the graph change |
| Rerouting | Search again from the rider's position when the delay ahead is large | A jam 8 times slower costs 19.5 minutes riding on and 18.1 rerouting, which helped on 94 trips; a jam 3 times slower saves 0.2 minutes (from the lab) | Riders ignore suggestions, or live speeds become unreliable |
| Reroute threshold | Suggest only a saving of a minute or two | Rerouting saves less than 0.1 minutes a trip when the jam is 1.5 or 2 times slower, and 0.4 minutes at 4 times (from the answer-key extensions) | Rider feedback says suggestions come too often or too late |

Find the fastest speed your graph gives any road, live speeds included, and ask riders how many minutes make a turn worthwhile.

## 62.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Ship the offline pack as one file per area and update it only when the map changes. Real road graphs are far larger than the lab's, so long trips use a precomputed index such as contraction hierarchies, and the search runs on the server while the phone keeps a compact graph for when data is missing. Live speeds come from riders' own location reports; keep them anonymous, drop reports from stationary phones and smooth them, or one bad report closes a road. Give the rider the reason for a reroute ("jam ahead, saves 3 minutes") and let them decline it. Batch location pings on poor networks.

*Review checklist.*

- Is the offline map limited to the zooms riders need?
- Does the estimate never exceed the fastest possible speed on the map?
- Is the search made from the rider's current position?
- Is a reroute suggested only when the saving is worth the turn?
- Are live speeds smoothed and anonymous?
- Is the reason for a reroute shown to the rider?

*Failure stories.* With the estimate set to 20 km/h, the search returned a slower route on 74 of 100 trips and lost 73.6 minutes in all (from the lab, default seed).

*Further reading.* Peter Hart, Nils Nilsson and Bertram Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths", IEEE Transactions on Systems Science and Cybernetics 4(2), 1968. Edsger Dijkstra, "A Note on Two Problems in Connexion with Graphs", Numerische Mathematik 1, 1959. [Chapter 52](ch:52) covers matching riders to jobs.

## 62.11 Summary: Cheap tiles, an honest estimate and a sensible threshold get riders there fastest

- Map tiles are cheap per screen and expensive per zoom: choose offline zooms carefully.
- Dijkstra finds the fastest route; A\* with an estimate that never overestimates finds it with less work.
- Reroute from where the rider is, when the saving is worth it.
