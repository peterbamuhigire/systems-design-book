# Chapter 15 answer key: Distributed caching

## Lab steps

- **Step 2.** N / (N + 1) = 4/5 = 80%; the lab measures 80.2%.
- **Step 3.** With one point per node, each node owns one arc, and arcs vary widely in length. The new node's point happened to land in a long arc, so it took 38.9% of the keys. With 100 points per node, the new node takes 100 small arcs scattered round the ring, whose total is close to its fair share: 22.5% against an ideal 20%.
- **Step 4.** With `--points 10,20,30,50,70,100`, the spreads were 1.46, 1.13, 1.12, 1.12, 1.10 and 1.13. Twenty points per node is the fewest tested that keeps the largest node within 15% of average. The spread does not fall steadily, because point positions are random: test several values and choose with some margin, typically 100 or more.
- **Step 5.** With `--nodes 10`: modulo moves 90.8% against an ideal 9.1%; the ring with one point per node moved 7.8% (the new point landed in a short arc) and with 100 points, 10.7%.
- **Step 6.** With `--remove cache-2`: removing cache-2 from the five-node ring with one point per node moved 16.6% of keys, all of them cache-2's, and every one went to cache-4, cache-2's clockwise neighbour. Without virtual nodes, one neighbour absorbs a failed node's whole load. With 100 points per node, 18.1% move, spread over the four remaining nodes (25%, 25%, 20% and 30%).

## Recall

1. 9/10 = 90%.
2. Each node owns one arc, and random arcs differ greatly in length; the node with the longest arc gets the most keys.
3. If two clients compute different owners for the same key, one writes to a node the other never reads: misses and stale data.

## Apply

4. Modulo moves N / (N + 1) = 7/8 = 87.5% of keys; the ideal is 1/8 = 12.5%. Of 2,000,000 keys, modulo moves 1,750,000 and the ideal moves 250,000. The common wrong answer is 1/8 for modulo as well, which is the ideal share and not what modulo does.

## Extend the lab

5. Giving cache-0 200 points and the others 100 gave it 36.2% of keys, against 33.3% expected (200 of 600 points). Weights shift load roughly in proportion to points.
6. Measured with `python -m solutions.ch15_distributed_caching.hot_keys`: with 1% of SIMs making half the lookups, the busiest node (cache-4) owns 22.5% of keys and receives 22.1% of lookups. With 100 virtual nodes, 1% of 100,000 keys is still 1,000 hot keys, and they spread as evenly as the rest. Hot keys overload one node only when a handful of keys dominate: with only 10 hot keys taking half the traffic, the busiest node (cache-0) owns 21.6% of keys but receives 30.7% of lookups. Key count and request load are different things; for a truly hot key, replicate it or cache it locally.
7. Rendezvous hashing (each key goes to the node with the highest hash of node and key) moved 19.9% of keys when the fifth node was added, almost exactly the ideal, with the busiest node within about 1% of the average. Its cost: each lookup computes one hash per node, which is fine for tens of nodes.

## Diagnose

8. The stale client maps some keys to different nodes from the other clients. It reads a node that never held the key (a miss, so extra database load) and writes or deletes on a node the others do not read, so their copies are never updated or invalidated and stay stale. Fix: every client must use the same node list and hash (exercise 3), rolled out together or from one shared configuration.

## Interview question

9. A ring with 100 to 200 virtual nodes per server, using a stable hash every client shares. When a node fails, its keys spread across all 11 survivors (thanks to the virtual nodes), so each takes about 1/11 more load and the database sees misses only for the failed node's twelfth of the keys. Protect the database with request coalescing or a rate limit on misses (Chapter 42), and alert on the miss rate.

## Write your own

10. A good answer uses N / (N + 1) for modulo and 1 / (N + 1) for consistent hashing, with N the cabinets before the change, and ends with a choice.

    Sample: a clinic has 3,000 patient files in 5 cabinets and buys a sixth. Modulo moves about 5/6 of them, 2,500 files; consistent hashing moves about 1/6, 500 files. At 10 seconds a file, that is 6.9 hours against 1.4. The clinic chooses consistent hashing, and labels many small ranges per cabinet so that the load stays even.

    The common mistake is to give 1/6 for both. That is the new cabinet's fair share, and modulo hashing moves far more than that.
