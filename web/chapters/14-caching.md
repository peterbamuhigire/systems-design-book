---
title: "Caching"
description: "Every fare search pays for a 20 ms database read. Compute average latency, compare policies and choose a TTL, then test it in a lab you run yourself."
chapter: 14
part: 2
needs: [2, 12]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (latency is service time plus waiting) and [Chapter 12](ch:12) (a database reads pages from disk). You will meet: hit ratio, popularity skew, eviction policy, least recently used (LRU), least frequently used (LFU), first in, first out (FIFO) eviction, the optimal policy (OPT), scan pollution, time to live (TTL), invalidation, write-through, cache-aside. Time: about 2 hours to read, 1 hour for the lab.*

![A long booking office. At the near end a clerk, standing inside, touches one of five bright slips pinned beside a window. A traveller outside holds out the fare. At the far end of the empty room, small with distance, stands a full filing cabinet.](../images/ch14-opening.svg)

**Opening picture.** The fares people ask for most are pinned beside the window. For any other fare, the clerk must walk to the far cabinet.

## 14.1 The problem: Every fare search pays for a 20 ms database read

A bus-booking app shows the fare for every search: Kampala to Gulu, Mbarara to Kabale, or any other of its 2,000 routes. Each fare lookup goes to the database and takes about 20 ms. Searches are far from even: a few dozen routes get most of them, and many routes are searched once a week.

Keeping recent fares in memory would answer most searches in about a millisecond. But memory is limited, so the cache must decide which fares to keep, and fares change, so it must decide how long to trust what it holds. This chapter measures both decisions. The question: how much memory buys how much speed, and how long can an answer be trusted?

## 14.2 Learning goals: Compute average latency, compare policies and choose a TTL

By the end of this chapter you will be able to:

- compute average latency from a hit ratio;
- explain why skewed popularity makes small caches effective;
- compare LRU, LFU, FIFO and random eviction against the best possible policy;
- explain how scan pollution hurts LRU;
- choose a time-to-live (TTL) by measuring hit ratio against stale answers;
- describe the cache-aside pattern and the main ways to keep a cache fresh.

## 14.3 Core ideas: Misses set the latency, and popularity decides which entries to keep

**Hit ratio.** The hit ratio is the share of lookups the cache answers. Words first: the average latency is the hit share times the cache time, plus the miss share times the database time. With a 50% hit ratio, a 1 ms cache and a 20 ms database, it is 0.5 × 1 + 0.5 × 20 = 10.5 ms. In symbols, h is the hit ratio, t₁ the cache time and t₂ the database time:

$$
\bar{t} = h \, t_1 + (1 - h) \, t_2
$$

Because t₂ is usually 10 to 100 times t₁, average latency is set almost entirely by the misses: raising the hit ratio from 50% to 63% matters far more than making the cache faster.

**Popularity skew.** Real popularity is skewed. In a Zipf distribution, the k-th most popular item is requested in proportion to 1/k. With 2,000 routes, the top 100 receive about 63% of all searches, so a cache holding 5% of routes can answer well over half the lookups.

**Eviction policy.** When the cache is full, a new entry pushes an old one out, and the eviction policy decides which.

- **LRU** (least recently used) evicts the entry unused for longest. Cheap and good for recency-driven traffic.
- **LFU** (least frequently used) evicts the entry used least often. Good when popularity is stable, slow to adapt when it changes.
- **FIFO eviction** (first in, first out) evicts the oldest entry, however often it is used.
- *Random* eviction removes any entry. Surprisingly close to FIFO and LRU on many workloads, and free to implement.
- **OPT** (Belady's algorithm) evicts the entry whose next use is furthest in the future. No real cache can see the future, but simulating OPT tells you the best hit ratio any policy could reach.

**Scan pollution.** A report that reads 1,000 rarely used routes once each pushes 1,000 entries through an LRU cache and evicts the popular ones. LFU resists, because one-off entries never build up a count. Production caches often combine both ideas.

*Freshness.* A cache holds copies, and copies go stale when the source changes. Three ways to bound staleness:

- **TTL** (time to live): each entry expires a fixed time after it was fetched. Simple; staleness is at most the TTL.
- **Invalidation:** when a fare changes, the writer deletes or updates the cached entry. Fresh, but every writer must remember to do it.
- **Write-through:** writes go through the cache to the database, so the cache is updated with them.

**Cache-aside** is the most common pattern: on a lookup, read the cache; on a miss, read the database and store the result in the cache with a TTL.

Figure 14.1 follows one fare lookup twice: once when the fare is in the cache and once when it is not.

![Top, a hit: a traveller asks for the fare from Kampala to Gulu, the booking app looks in the cache and has the fare in 1 ms. Bottom, a miss: in step 1 the app looks in the cache and the fare is not there; in step 2 it reads the fare from the database, which takes 20 ms; in step 3 it stores the fare in the cache with a time to live (TTL), so the next search is a hit.](../images/ch14-figure-14-1.svg)

**Figure 14.1.** Cache-aside lookup for one fare. A miss costs three steps and 20 ms at the database, so that the next traveller gets a hit in 1 ms. Source: section 14.3.

The eviction policy decides which entry makes room in step 3; the TTL decides when step 1 misses even though the fare is in the cache.

*Takeaway.* Average latency is set by the misses, so raise the hit ratio first, and bound staleness with a TTL you can defend.

## 14.4 Worked example: Moving from LRU to LFU cuts average latency from 10.4 to 8.0 ms

Cache lookups take 1 ms and database lookups 20 ms. Table 14.1 turns each policy's hit ratio into an average latency.

**Table 14.1.** Hit ratio and average latency by policy

| Policy (100 entries) | Hit ratio | Average latency |
| --- | --- | --- |
| No cache | 0% | 20.0 ms |
| FIFO | 45.3% | 0.453 × 1 + 0.547 × 20 = 11.4 ms |
| LRU | 50.6% | 0.506 × 1 + 0.494 × 20 = 10.4 ms |
| LFU | 63.2% | 0.632 × 1 + 0.368 × 20 = 8.0 ms |
| OPT (the limit) | 69.4% | 0.694 × 1 + 0.306 × 20 = 6.8 ms |

The hit ratios are the lab's. Moving from LRU to LFU cuts average latency by about a quarter without adding memory, and the database receives 25% fewer queries (from 49.4% of searches to 36.8%).

Each row of Table 14.1 comes from the same two moves, shown here for LRU and LFU:

1. *Hit ratio.* Take h from the lab for each policy.
2. *Average latency.* Compute h × 1 ms + (1 − h) × 20 ms.
3. *LRU.* 0.506 × 1 + 0.494 × 20 = 10.4 ms.
4. *LFU.* 0.632 × 1 + 0.368 × 20 = 8.0 ms, and the database sees 36.8% of searches instead of 49.4%.

*Try it with.* A cache reaches a hit ratio of 80%. What is the average latency, and is it better than the OPT limit of 6.8 ms?

## 14.5 Trade-offs: Cache size, freshness and complexity pull against each other

- *Size the cache from the hit-ratio curve.* Doubling the cache helps a lot while hits are rising steeply. It gains little once the popular set fits.
- *Pick the TTL from how stale an answer may be.* For a fare, a few minutes of staleness may be acceptable if the booking step re-checks the price; for a wallet balance, no cached answer is acceptable.
- *Invalidate where you can, use a TTL anyway.* Invalidation keeps data fresh; a TTL is a safety net for the invalidation you forgot.
- *Protect the database from the cache's failure.* A restart empties the cache. The database takes every lookup when that happens. [Chapter 42](ch:42) covers stampedes.

## 14.6 Common mistakes: Four ways a cache costs more than it saves

- *Caching without measuring the hit ratio.* A cache with a 5% hit ratio adds a network hop and saves almost nothing.
- *Very long TTLs on data that changes.* The lab shows stale answers rising from 0.4% to 35% as the TTL goes from 5 minutes to a day.
- *Letting batch jobs share the cache with users.* A nightly scan can evict the entries that the first users of the morning need.
- *Caching errors or empty results without a short TTL.* One failed lookup can be served for hours.

## 14.7 The lab: Compare LRU, LFU, FIFO and random, and tune TTLs

*Goal.* Replay 200,000 fare searches over 2,000 routes with skewed popularity through five eviction policies, then repeat with a nightly report mixed in. Last, measure hit ratio and stale answers for TTLs from 1 minute to a day while fares change.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch14_caching/fare_cache_lab.py` in the companion repository. Searches follow a Zipf distribution with a fixed seed. Each route's fare changes at random, on average every 6 hours. In Part B a report runs after every 10,000 searches, which stand for one day. Part C uses a different scale: it spreads all 200,000 searches over one day.

LRU and FIFO differ by one line: LRU moves an entry to the back of the queue when it is used.

```python
for k in lookups:
    counts[k] += 1
    flags.append(k in cache)
    if k in cache:
        if policy == "LRU":
            cache.move_to_end(k)
        continue
    if len(cache) >= capacity:
        if policy in ("LRU", "FIFO"):
            cache.popitem(last=False)     # LRU: least recent; FIFO: oldest insert
        elif policy == "LFU":
            del cache[min(cache, key=counts.__getitem__)]
        else:                             # Random
            del cache[rng.choice(list(cache))]
    cache[k] = True
```

Part C uses a larger cache, 400 entries with LRU, and searches only. A hit is stale if the route's fare changed after the entry was fetched:

```python
if fetched is not None and now - fetched < ttl_s:
    hits += 1
    cache.move_to_end(k)
    ch = changes[k]
    if bisect.bisect_right(ch, now) > bisect.bisect_right(ch, fetched):
        stale += 1
    continue
```

*Steps.*

1. Run `python -m labs.ch14_caching.fare_cache_lab`.
2. Rank the policies in Part A, and compute each one's average latency with the formula in 14.3.
3. Compare Part A with Part B: first all lookups, then customers' searches only, then the 200 searches after each report. Which policies does the report really hurt, and for how long?
4. Double the cache: add `--capacity 200`. How much does each policy gain? Is it worth doubling the memory?
5. Make popularity less skewed: add `--zipf 0.6`. What happens to every hit ratio, and why?
6. In Part C, choose a TTL for fares if at most 1% of answers may be stale. What hit ratio does it give?

*Results to expect.* Table 14.2 and Table 14.3 give the results (from the lab, fixed seed).

**Table 14.2.** Lab results: hit ratio by policy

| Policy (100 entries) | Part A: searches only | Part B: all lookups, reports included | Part B: customers' searches only | Part B: first 200 searches after a report |
| --- | --- | --- | --- | --- |
| LRU | 50.6% | 46.1% | 50.5% | 42.4% |
| LFU | 63.2% | 58.1% | 63.2% | 63.4% |
| FIFO | 45.3% | 41.3% | 45.2% | 41.2% |
| Random | 45.2% | 41.1% | 45.0% | 37.1% |
| OPT (the limit) | 69.4% | 64.2% | 69.4% | 75.0% |

**Table 14.3.** Lab results: hit ratio and stale answers by TTL, for an LRU cache of 400 entries

| TTL | Hit ratio | Stale answers |
| --- | --- | --- |
| 1 min | 41.9% | 0.05% |
| 5 min | 60.9% | 0.39% |
| 30 min | 71.0% | 2.19% |
| 2 hours | 72.0% | 7.16% |
| 1 day | 72.1% | 35.09% |

In Figure 14.2 the height of each bar is a hit ratio, in percent of lookups. Each policy has two bars: searches only, then searches with the nightly reports. Figure 14.3 plots the TTL results. Its horizontal axis is the TTL, from 1 minute to 1 day, on a logarithmic scale, and its vertical axis is the percentage of searches that were hits or stale answers.

![Pairs of bars for five policies: the hit ratio in percent with searches only, then with nightly reports as well. LRU 50.6 and 46.1; LFU 63.2 and 58.1; FIFO 45.3 and 41.3; Random 45.2 and 41.1; OPT (the limit) 69.4 and 64.2. Every policy loses 4.0 to 5.2 points when the reports run, and LFU is the best of the four real policies.](../images/ch14-figure-14-2.svg)

**Figure 14.2.** Hit ratio by cache policy with and without nightly reports. With the reports counted, every policy loses a few points, mostly because the reports' own lookups miss. LFU stays closest to the limit in both sets of bars. Source: section 14.7.

![Two lines against the time to live (TTL) on a log scale, both as a percentage of searches. Hit ratio: 41.9 at 1 min, 60.9 at 5 min, 71.0 at 30 min, 72.0 at 2 hours, 72.1 at 1 day. Stale answers: 0.05 at 1 min, 0.39 at 5 min, 2.19 at 30 min, 7.16 at 2 hours, 35.09 at 1 day. After 30 minutes the hit ratio is almost flat while stale answers climb steeply.](../images/ch14-figure-14-3.svg)

**Figure 14.3.** Hit ratio and stale answers as the TTL grows, with the TTL on a logarithmic scale, for an LRU cache of 400 entries. After about 30 minutes a longer TTL adds almost no hits and many more out-of-date fares. Source: section 14.7.

LFU comes within about 6 points of the best possible policy, because popularity in this workload is stable. Random is as good as FIFO.

Part B needs care. Over all lookups every policy seems to lose 4 to 5 points, but most of that is the reports' own 19,000 lookups, which almost never hit. For customers the harm is short: in the first 200 searches after a report, LRU answers 42.4% instead of about 50%, and then the popular fares are back. Over the whole day it loses 0.1 points. LFU customers lose nothing, because one lookup gives a route too low a count to displace a popular one.

In Part C, the hit ratio stops improving after about 30 minutes while stale answers keep climbing: beyond that point, a longer TTL only makes the cache wrong more often.

*Limits of the lab.* This LFU remembers a count for all 2,000 routes, even those not in the cache, and the lab charges no memory for it. A real cache keeps fewer counts, so its LFU can score lower. Popularity stays fixed all day, which also favours LFU; exercise 6 changes it.

*When your result differs.* The seed is fixed, so the hit ratios must match the tables to the digit. A difference of a point or two means the seed or the route count changed. The stale-answer figures depend on how often fares change (every 6 hours on average by default).

*Check your work.*

- [ ] My hit ratios match both tables.
- [ ] I computed average latencies matching the worked example.
- [ ] I can explain why OPT is a limit and not a policy you can deploy.
- [ ] I chose a TTL in step 6 and can justify it with two numbers.

## 14.8 Exercises: Recall the formula, compute latencies, extend the lab

The answers are under Chapter 14 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Cache hits take 2 ms, database reads 40 ms, and the hit ratio is 80%. What is the average latency?
2. Explain how scan pollution hurts LRU more than LFU.
3. Name two ways to keep cached data fresh other than a TTL.

*Apply*

4. A cache hit takes 1 ms and a database read 30 ms. Compute the average latency at a 70% hit ratio and at 85%. How much latency do the extra 15 points remove?

*Extend the lab*

5. Implement invalidation in Part C: when a fare changes, delete its cache entry. Measure the hit ratio and the stale answers with a 1-day TTL.
6. Change popularity halfway through the run: shuffle which routes are popular after 100,000 searches. How quickly does each policy recover?
7. Implement a simple scan-resistant policy: new entries enter a small probation area and move to the main cache only on their second hit. Compare it with LRU on Part B.

*Diagnose*

8. A team reports: "Our hit ratio is 95%, so average latency is 5% of the database's." Hits take 2 ms and database reads 40 ms. Find the error and compute the true average.

*Interview question*

9. "Our bus-booking app's database is at 90% CPU, mostly from fare lookups. Design a cache in front of it. How big, which eviction policy, what TTL, and what happens when a fare changes?"

*Write your own*

10. Think of a school office or pharmacy that answers the same questions all day. List the ten commonest, guess how often each is asked, and put three on a card. Compute the card's hit ratio and the mean answer time, then set a TTL for one answer.

## 14.9 Design record: A cache decision record for the fare search

A cache needs two decisions: which fares to keep and how long to trust them. The decision record in Table 14.4 (template in Appendix A) settles the first with LFU, which reached 63.2% in 100 entries with no TTL, and the second with a TTL of 5 minutes. Together they give 54.0% hits, 0.33% stale answers and a mean of 9.7 ms, so fresher fares cost about 9 points of the hit ratio (from `solutions/ch14_caching/extensions.py`). For your own cache, change the TTL row first. Ask who is harmed by an old answer, and set the limit from that.

**Table 14.4.** Cache decision record for the fare search

| Choice | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| Cache size | 100 entries of 2,000 routes (5%) | From the lab: LFU answers 63.2% of searches with no TTL, and 54.0% with this one | The hit ratio falls below 50% |
| Eviction policy | LFU, with reports kept out of the cache | Popularity is stable (from the lab: 63.2% against 50.6% for LRU) | Popular routes change with the season |
| TTL | 5 minutes | Measured with 100 entries and LFU: 54.0% hits and 0.33% stale answers | The business accepts more than 1% stale |
| Freshness | TTL plus invalidation on a fare change | The TTL catches a missed invalidation | A writer is added that bypasses the invalidation |
| Booking step | Re-reads the fare from the database | A stale quote must never be charged (assumption) | Never relax this |
| Cache restart | Warm the 100 most popular routes first | An empty cache sends every search to the database | Restart takes longer than a minute |

## 14.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real caches such as Redis and Memcached evict approximately, by sampling a few entries, not by keeping an exact order. They also keep per-entry overhead, so a "100 MB" cache holds less than 100 MB of data. Watch the hit ratio, the eviction rate and the memory used on a dashboard.

*Review checklist.*

- Is the hit ratio measured in production?
- Is each TTL chosen from the staleness the business accepts?
- Is invalidation done by every writer, with a TTL as backup?
- Are batch jobs kept away from the user cache?
- Are errors and empty results cached for a short time only?
- Can the database survive an empty cache?

*Failure stories.* The Facebook memcache paper (Nishtala et al., 2013) describes how a popular key that expires makes many clients hit the database together, and how leases reduce it. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* László Bélády, "A study of replacement algorithms for a virtual-storage computer", *IBM Systems Journal*, 1966. Rajesh Nishtala et al., "Scaling Memcache at Facebook", NSDI, 2013.

## 14.11 Summary: Raise the hit ratio, then bound the staleness

- Misses set the average latency, so raise the hit ratio first.
- Skewed popularity lets a small cache answer a large share of lookups.
- OPT is the limit, LFU came closest here, LRU is the usual default.
- One-off scans flush LRU caches; keep batch traffic out of them.
- Choose a TTL from the stale answers you can accept; past a point, longer TTLs only add staleness.

Further reading: László Bélády, "A study of replacement algorithms for a virtual-storage computer", *IBM Systems Journal*, 1966. Rajesh Nishtala et al., "Scaling Memcache at Facebook", NSDI, 2013.
