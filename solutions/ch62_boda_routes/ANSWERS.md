# Chapter 62 answer key: Route planner for motorcycle-taxi deliveries

## Lab steps

- **Step 2.** At zoom 15 the city (about 28 km by 33 km) needs 644 tiles, about 13 MB at 20 KB a tile; a point in the centre is tile (19349, 16355). Over 100 trips on a 60 × 60 street grid, Dijkstra explores 1,624 junctions per trip; A* with straight-line distance driven at 40 km/h (the fastest road, so it never overestimates) explores 727 and finds the same fastest routes; A* assuming 20 km/h explores 161 but returns a slower route on 74 trips, 73.6 minutes lost in all, because it overestimates the time left. When the segment a rider is about to take half way along the route jams to eight times slower, riding on averages 19.5 minutes a trip and rerouting from where the rider is averages 18.1; rerouting helped on 94 trips.
- **Step 3.** With `--zoom 16 --jam-factor 3`: 2,530 tiles, about 49 MB, and the centre point is tile (38699, 32710); a jam three times slower makes rerouting worth only 0.2 minutes a trip on average (17.6 against 17.4), helping on 27 trips.

## Recall

1. The map is cut into square tiles numbered by zoom, x and y; each zoom level doubles the tiles in each direction, so a phone fetches only the tiles on screen, at the zoom shown.
2. Dijkstra takes the junction with the smallest time so far; A* takes the junction with the smallest time so far plus an estimate of the time left, so it heads towards the goal and explores less.
3. The estimate must never be more than the true time left (admissible), for example straight-line distance at the fastest possible speed; an estimate that is too high can make A* miss the fastest route.

## Apply

4. At zoom 14 there are 2^14 = 16,384 tiles across the world. For longitude 32.5811, x = (32.5811 + 180) / 360 x 16,384 = 212.5811 / 360 x 16,384 = 9,674.8, so tile x is 9674. This is half of the zoom-15 value, 19,349.6, because each zoom doubles the tiles across.

## Extend the lab

5. Measured with `python -m solutions.ch62_boda_routes.extensions`: zooms 13 to 17 need 56, 180, 644, 2,530 and 10,120 tiles, about 1, 4, 13, 49 and 198 MB. Each zoom costs four times the last; an offline pack at zoom 15 with zoom 16 only for busy areas is a reasonable choice on cheap phones.
6. Measured: assuming 30 km/h explores 485 junctions per trip but returns a slower route on 29 trips; 40 km/h, 727 and none; 60 km/h, 999 and none. The best estimate is as high as possible without ever exceeding the truth.
7. Measured: for jams 1.5, 2, 4, 8 and 16 times slower, riding on averages 17.0, 17.2, 18.0, 19.5 and 22.5 minutes and rerouting 17.0, 17.2, 17.6, 18.1 and 18.1; rerouting helped on 7, 16, 36, 94 and 100 trips. Reroute when the delay ahead is large, and only if the new route saves more than a minute or two, or riders will distrust the app.

## Diagnose

8. The estimate of time left must never exceed the true time left. Assuming 20 km/h when some roads allow 40 km/h overestimates, so A* can skip the fastest route (step 2: 74 of 100 trips slower). Use straight-line distance at the fastest possible speed.

## Interview question

9. The phone keeps an offline map pack (vector or raster tiles at a few zooms) and a compact road graph for the city, so routes work without data. A routing service holds the full graph with live speeds from riders' anonymised GPS traces, updated every few minutes; it answers with A* (or contraction hierarchies for long trips) and pushes reroute suggestions when a jam on the current route costs more than a threshold. Deliveries are assigned by distance and rider status (Chapter 52), parcels are tracked with location pings batched on poor networks, and the customer sees an estimated arrival time.

## Write your own

10. A good answer contains: (a) a sketch or list of roads with minutes; (b) the junctions in order with their final times; (c) the new best time, the time of the old route in the jam and the difference.

Sample: the roads are A–B 4, A–C 2, C–B 1, B–D 5, C–D 8 and D–E 3 minutes. The junctions leave the queue as A 0, C 2, B 3, D 8, E 11. When B–D doubles to 10, the old route takes 3 + 10 + 3 = 16 minutes. Going C to D directly takes 2 + 8 + 3 = 13, so rerouting saves 3 minutes.

The common mistake is to fix a junction's time when it is first seen. B is first reached in 4 minutes from A, but the way through C takes 3.

## Apply to live positions

11. Positions: 3,000 ÷ 5 = 600 a second. Bytes: 600 × 120 = 72,000 a second, or 576,000 bits a second. At 40 km/h a rider covers 40,000 ÷ 3,600 = 11.1 m a second, so about 56 m between two reports. After 45 seconds of silence the rider could be up to 500 m away along the road. Nine reports are missing, so show the marker in grey at the last known place with "last seen 45 s ago" and keep counting. The common mistake is to leave the marker looking live, which tells the customer that the rider has stopped.
