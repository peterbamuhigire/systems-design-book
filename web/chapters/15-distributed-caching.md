---
title: "Distributed caching"
description: "Adding one cache server moves four keys in five. Compute moved keys and choose the points per node, then test it in a lab you run yourself."
chapter: 15
part: 2
needs: [14]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 14](ch:14) (a cache keeps hot data in memory and its hit ratio sets latency). You will meet: cache partitioning, hash function, modulo hashing, consistent hashing, virtual node. Time: about 1.5 hours to read, 1 hour for the lab.*

![Four people around a long table carry bundles of cards between five equal boxes. Four boxes are plain and full. The fifth, brightly coloured, has just been set down and is nearly empty.](../images/ch15-opening.svg)

**Opening picture.** The sorting rule counts the boxes. Add a fifth box and most cards must move, as most records do when a server joins.

## 15.1 The problem: Adding one cache server moves four keys in five

Every time a subscriber identity module (SIM) card is used to open a mobile-money wallet, the operator checks its registration record. The records are cached across four cache servers, and each server holds a quarter of them. To decide which server holds a SIM's record, the code takes a hash of the SIM number and divides by four: the remainder picks the server.

Traffic grows, so the team adds a fifth cache server one evening. Within seconds, the registration database is flooded: almost every lookup misses. The new server did not take a fifth of the keys; four-fifths of all keys moved. This chapter shows why, and how consistent hashing moves only the keys it has to. The question: how few keys can be forced to move when a node joins?

## 15.2 Learning goals: Compute moved keys and choose the points per node

By the end of this chapter you will be able to:

- explain how keys are assigned to cache nodes by hashing;
- compute the share of keys that move when a node is added under modulo hashing;
- explain how a hash ring assigns keys and why adding a node moves only its share;
- explain why virtual nodes are needed for an even spread;
- measure moved keys and load spread for both schemes.

## 15.3 Core ideas: A ring moves only the new node's share of keys

**Cache partitioning.** When one cache server is too small, keys are spread across several. Every client must agree, without asking anyone, which server holds a key.

**Hash function.** A hash function turns the key into a large number that looks random and is always the same for the same key.

**Modulo hashing.** Server = hash(key) mod N. Here mod means the remainder after dividing: 14 mod 4 is 2, so a key with hash 14 goes to server 2. The method spreads keys evenly and is quick to compute. The trouble is changing N. When N becomes N + 1, a key stays put only if hash mod N equals hash mod (N + 1), which happens for about 1 key in N + 1. Words first: the moved share is N out of N + 1, but the new node's fair share is only one out of N + 1. With N = 4, that is 4/5 = 80% against 1/5 = 20%. In symbols, N is the number of nodes before the change:

$$
\text{moved share (modulo)} \approx \frac{N}{N + 1} \qquad \text{moved share (ideal)} = \frac{1}{N + 1}
$$

**Consistent hashing.** Place the nodes on a ring of hash values by hashing their names. A key belongs to the first node clockwise from the key's own hash. Adding a node inserts one point on the ring; it takes over only the keys between its point and the previous node's, and every other key stays where it was. Removing a node hands its keys to the next node clockwise.

**Virtual node.** With one point per node, the arcs between points are uneven: one node may own twice the average share, and a new node takes whatever arc it happens to land in. Giving each node many points (virtual nodes, often 100 to 200) averages out the arcs. Each node owns many small arcs scattered round the ring, so load is close to even, and a new node takes a small slice from every other node.

*Uses.* Distributed caches, the key-value stores of [Chapter 41](ch:41), balancers that keep a user on the same server ([Chapter 16](ch:16)), and sharded databases ([Chapter 21](ch:21)) all use this idea. [Chapter 45](ch:45) adds weights and bounded load.

Figure 15.1 shows a ring of four cache nodes and what happens to three keys when a fifth node joins.

![A ring of hash values with four cache nodes at the quarter points, clockwise from the top: A, B, C and D. A SIM record's key belongs to the first node clockwise from its hash. A fifth node, E, joins just after A. The key between A and E moves from B to E. The key between E and B stays with B, and the key between C and D stays with D.](../images/ch15-figure-15-1.svg)

**Figure 15.1.** Four cache nodes on a ring and a fifth added. Only the key between A and E changes its node; the other two keys stay where they were. Source: section 15.3.

*Takeaway.* Modulo hashing moves nearly every key when N changes, so use a ring with many points per node and a new node takes only its fair share.

## 15.4 Worked example: Modulo moves 80% of keys and a 100-point ring moves about 22%

Four cache nodes, one added. Table 15.1 compares the schemes.

**Table 15.1.** Keys that move when a fifth node joins four

| Scheme | Keys that move | Why |
| --- | --- | --- |
| Modulo | about 4/5 = 80% | a key stays only if hash mod 4 = hash mod 5 |
| Ideal | 1/5 = 20% | the new node's fair share, and nothing else |
| Ring, 1 point per node | whatever arc the new point lands in | could be 5% or 40% |
| Ring, 100 points per node | close to 20% | many small arcs average out |

With 10 nodes the gap widens: modulo moves about 10/11 = 91% of keys, the ideal is 1/11 = 9%.

The shares in Table 15.1 come from one question, asked of each scheme: which keys keep their node?

1. *Modulo.* A key stays only if hash mod 4 equals hash mod 5, which holds for about one key in five, so about 80% move.
2. *Ideal.* The new node's fair share is 1/5 = 20%, and nothing else should move.
3. *Ring.* With 100 points per node the arcs average out and about 20% move (the lab measures 22%).
4. *Wider.* With 10 nodes, modulo moves about 10/11 = 91% against an ideal 1/11 = 9%.

*Try it with.* Six nodes become seven. What share of keys moves under modulo hashing, and what is the ideal?

## 15.5 Trade-offs: Stable placement costs memory and a lookup

- *Modulo is fine for a fixed number of nodes.* It spreads keys evenly and needs no table of points. Choose it when the number of nodes never changes.
- *Use a ring when nodes come and go.* Autoscaling ([Chapter 13](ch:13)) and failures both change the node count. The ring pays off when a burst of misses would hurt the database.
- *More virtual nodes cost memory and lookup time.* The ring has N × V points; a lookup is a binary search, so even 100,000 points are cheap.
- *Moving keys still costs misses.* Even 20% moved is a burst of misses for the database; add nodes at quiet times, or warm the new node first.

## 15.6 Common mistakes: Four ways to place keys badly

- *Using the language's built-in hash.* Python's `hash()` of a string changes between runs; every client must compute the same hash. Use a stable one, such as Message Digest 5 (MD5) or xxHash, truncated.
- *One point per node.* Load can be twice the average on one node.
- *Hashing on a value that changes.* Hash the stable key (the SIM number), not a mutable field.
- *Forgetting that a removed node's keys all move to one neighbour* when there are no virtual nodes, which can overload it.

## 15.7 The lab: Add a node with modulo hashing, then with a ring

*Goal.* Place 100,000 SIM registration keys on four cache nodes, add a fifth, and count the keys that move under modulo hashing and under a ring with 1 and 100 points per node. Then measure how evenly each scheme spreads the load.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch15_distributed_caching/sim_cache_lab.py` in the companion repository. Keys are hashed with the first 8 bytes of MD5, so every run and every machine gets the same placement.

The ring keeps its points sorted and finds a key's owner with a binary search:

```python
class Ring:
    """Consistent hashing: each node owns the arc of the ring before each of its points."""

    def __init__(self, nodes, vnodes=1):
        self.points = sorted((h(f"{n}#{v}"), n) for n in nodes for v in range(vnodes))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key_hash):
        i = bisect.bisect_right(self.hashes, key_hash) % len(self.points)
        return self.points[i][1]
```

*Steps.*

1. Run `python -m labs.ch15_distributed_caching.sim_cache_lab`.
2. Check the modulo result against the formula in 15.3.
3. Explain why the ring with one point per node moved almost twice the ideal share, while 100 points came close to it.
4. Find the fewest points per node that keep the largest node within 15% of the average: add `--points 10,20,30,50,70,100`. Does the spread fall steadily as points are added?
5. Start from ten nodes: add `--nodes 10`. How do the moved shares compare with the ideal 9.1% now?
6. Remove a node instead of adding one: `--remove cache-2` takes cache-2 out of the five-node ring. Under the ring with one point per node, where do the removed node's keys go? And with 100 points per node?

*Results to expect.* Table 15.2 and Table 15.3 give the results (from the lab, fixed hash).

**Table 15.2.** Lab results: keys moved when a fifth node is added

| Adding a fifth node to four | Keys moved |
| --- | --- |
| Modulo hashing | 80.2% |
| Ring, 1 point per node | 38.9% |
| Ring, 100 points per node | 22.5% |
| Ideal | 20.0% |

**Table 15.3.** Lab results: load on the busiest node by number of ring points

| Five nodes | Largest node's load ÷ average |
| --- | --- |
| Modulo hashing | 1.01 |
| Ring, 1 point per node | 1.95 |
| Ring, 10 points | 1.46 |
| Ring, 100 points | 1.13 |
| Ring, 1,000 points | 1.07 |

Modulo hashing spreads load almost perfectly and moves four-fifths of the keys when a node is added. A ring with one point per node moves fewer keys but spreads them badly: one node holds almost twice its share, and the new node happened to land in a large arc. A hundred points per node gives both: close to the ideal number of moved keys, and the largest node within 13% of average. With `--nodes 10`, modulo moves 90.8% against an ideal of 9.1%.

With `--remove cache-2`, the ring with one point per node moves 16.6% of keys, all of them to cache-4. With 100 points per node it moves 18.1%, spread over the four remaining nodes (25%, 25%, 20% and 30%).

*When your result differs.* Keys are placed by the first 8 bytes of MD5, so every machine gets the same counts. A modulo figure far from 80% means the key list or hash changed. The ring with one point per node gives very different shares if you change the node names or their number.

*Limits of the lab.* The lab counts moved keys and load share only. It does not model cache contents, the misses that reach the database, or a node failing in the middle of a move.

*Check your work.*

- [ ] My moved shares match the table.
- [ ] I can derive the modulo figure from N / (N + 1).
- [ ] I found the number of points per node that keeps load within 15% of average.
- [ ] In step 6, I saw all of the removed node's keys go to its clockwise neighbour.

## 15.8 Exercises: Recall the shares, size a change, extend the lab

The answers are under Chapter 15 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. With modulo hashing, what share of keys moves when going from 9 nodes to 10?
2. Why does a ring with one point per node spread load unevenly?
3. Why must every client use the same hash function and the same list of nodes?

*Apply*

4. A cluster of 7 cache nodes gets an eighth. What share of keys moves under modulo hashing, and what is the ideal share? How many keys move if the cluster holds 2,000,000 keys?

*Extend the lab*

5. Give one node twice the points of the others. What share of keys does it hold? ([Chapter 45](ch:45) calls this weighting.)
6. Make keys skewed: 1% of SIMs make half of all lookups. Measure the busiest node's share of lookups, not keys, with 100 points per node.
7. Implement rendezvous (highest random weight) hashing: each key goes to the node with the highest hash(node, key). Measure moved keys and spread.

*Diagnose*

8. After a ninth cache node is added, one application server still holds the old list of eight nodes. Users sometimes see old values after an update, and the database load rises. Explain both symptoms.

*Interview question*

9. "A cache cluster for SIM registrations has 12 nodes and must survive one node failing at peak time without overloading the database. How do you assign keys, and what happens to the failed node's keys?"

*Write your own*

10. Count the files in an office you know and the cabinets that hold them. One more cabinet arrives. Compute how many files move if each goes to its number mod the number of cabinets, and how many with consistent hashing. Turn both into hours of work and choose.

## 15.9 Design record: A key-placement decision record for the SIM registry cache

Adding a cache node should not empty the cache. Table 15.4, a decision record (template in Appendix A), keeps the choice that prevents it: a ring with 100 points per node, which moved 22.5% of the keys where modulo moved 80.2%. For your own cache, change the points per node first and measure the busiest node again. Then ask whether the value you hash can ever change.

**Table 15.4.** Key-placement decision record for the SIM registry cache

| Choice | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| Placement scheme | Consistent hashing ring | Modulo moved 80.2% of keys on adding a node (from the lab) | The node count never changes |
| Points per node | 100 | Busiest node at 1.13 times the average and 22.5% of keys moved (from the lab) | Spread passes 1.15 times the average |
| Hash function | MD5 truncated to 8 bytes, the same in every client | A built-in hash differs between runs | A faster stable hash is needed |
| Key hashed | The SIM number | It never changes | The key format changes |
| Adding a node | At a quiet hour, after warming the new node | About 20% of keys will miss once | The database cannot take the misses |
| Node failure | Its keys spread over the others (100 points: 18.1% moved) | No single neighbour is overloaded (from the lab) | A hot key overloads one node |

## 15.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Memcached clients such as ketama use a ring of about 100 to 200 points per server. Redis Cluster divides the keys into 16,384 fixed slots and moves whole slots between nodes, which is a close cousin of the ring. Both keep the list of nodes in the client or in a shared configuration, and a client with an old list sends keys to the wrong node.

*Review checklist.*

- Does every client use the same stable hash?
- Does every client see the same node list?
- Is the node count expected to change?
- Are there at least 100 points per node?
- Is the busiest node's load measured against the average?
- Is a node added at a quiet time?
- Is a hot key spread or protected?

*Failure stories.* The Dynamo paper (DeCandia et al., 2007) records that its first scheme, random points on the ring, gave uneven load and slow data transfer, and that it later moved to fixed-size partitions. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* David Karger et al., "Consistent Hashing and Random Trees: Distributed Caching Protocols for Relieving Hot Spots on the World Wide Web", STOC, 1997. Giuseppe DeCandia et al., "Dynamo: Amazon's highly available key-value store", SOSP, 2007.

## 15.11 Summary: Use a ring with many points, and add nodes quietly

- Modulo hashing spreads evenly but moves N/(N + 1) of keys when a node is added.
- Consistent hashing moves only the new node's share, about 1/(N + 1).
- Virtual nodes are what make a ring's load even; 100 or more per node is typical.
- Moved keys are cache misses, so add nodes at quiet times.
- Use a stable hash that every client computes the same way.

Further reading: David Karger et al., "Consistent Hashing and Random Trees: Distributed Caching Protocols for Relieving Hot Spots on the World Wide Web", STOC, 1997. David Thaler and Chinya Ravishankar, "Using Name-Based Mappings to Increase Hit Rates", *IEEE/ACM Transactions on Networking*, 1998.
