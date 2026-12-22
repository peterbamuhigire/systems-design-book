# Chapter 14 answer key: Caching

## Lab steps

- **Step 2.** OPT 69.4%, LFU 63.2%, LRU 50.6%, FIFO 45.3%, Random 45.2%. With 1 ms hits and 20 ms misses: 6.8, 8.0, 10.4, 11.4 and 11.4 ms.
- **Step 3.** Over all lookups every policy loses 4 to 5 points, but that is mostly arithmetic: the reports add 19,000 lookups that almost never hit, so the total is divided by more. Customers' searches alone show the harm. LRU, FIFO and Random lose about 0.1 to 0.2 points over the day, and LFU and OPT lose none. In the first 200 searches after a report LRU drops from about 50% to 42.4%, because the report has just pushed the popular fares out; LFU stays at 63%. The common wrong answer is to blame eviction for the whole 4 to 5 points.
- **Step 4.** With `--capacity 200`: LRU 61.2% (+10.6), LFU 71.6% (+8.4), FIFO 56.0% (+10.7), Random 56.0% (+10.8), OPT 77.7% (+8.3). Doubling memory gains about 10 points for LRU, less than switching from LRU to LFU at the original size. Worth it only if memory is cheap compared with database load.
- **Step 5.** With `--zipf 0.6`, popularity is flatter: LRU falls to 13.6%, LFU to 27.3%, OPT to 40.5%. When searches are spread evenly, a cache holding 5% of routes can answer only a small share of them. Caches pay off in proportion to skew.
- **Step 6.** For at most 1% stale answers: a 10-minute TTL gives 0.78% stale and a 67.3% hit ratio; 15 minutes already gives 1.28% stale. Choose 10 minutes, or 5 minutes (0.39%, 60.9%) for a safety margin.

## Recall

1. 0.8 × 2 + 0.2 × 40 = 9.6 ms.
2. Scan pollution: LRU treats a one-off lookup as the most recent use, so it keeps it and evicts something popular. LFU gives it a count of 1, so it is the first to go.
3. Invalidate (delete) the entry when the source changes, or write through the cache so it is updated with every write.

## Apply

4. At 70%: 0.7 × 1 + 0.3 × 30 = 9.7 ms. At 85%: 0.85 × 1 + 0.15 × 30 = 5.35 ms. The extra 15 points remove 4.35 ms, a drop of 45%. The common wrong answer is to average the two times (15.5 ms) or to ignore the miss share; the misses set the average, so a small gain in hit ratio moves it a lot.

## Extend the lab

5. Measured with `python -m solutions.ch14_caching.extensions`: invalidation on every fare change plus a 1-day TTL gives a hit ratio of 71.9%, against 72.1% without invalidation. The 0.2-point loss is the invalidated entries being re-read. No answer is stale, against 35.09% before, but only because the model deletes the entry the instant the fare changes. A real invalidation can arrive late or get lost, which is why the TTL stays.
6. Measured: before the shift LRU hits 51.2% and LFU 63.6%. In the five windows after the shift LRU reads 51, 51, 49, 51, 50%: recency adapts at once. LFU falls to 32% and climbs back slowly (43, 46, 50, 53%), ending at 55.6%, because old favourites keep high counts and hold their places. Ageing the counts (halving them periodically) shortens that recovery.
7. Measured: a segmented LRU (a probation area; entries need a second hit to reach the protected area) scores 54.9% in Part B against plain LRU's 46.1%, and 59.7% against 50.6% without the scan. One-off report lookups stay in probation and never push out the regulars. As in step 3, both figures include the reports' own misses. This is the idea behind SLRU and 2Q.

## Diagnose

8. The claim treats a hit as free. Every hit still costs 2 ms: 0.95 × 2 + 0.05 × 40 = 1.9 + 2.0 = 3.9 ms, about 10% of the database's 40 ms, twice the claimed 2 ms. The misses carry half the average even at 95%.

## Interview question

9. Cache-aside in front of the fares table, keyed by route. Size: enough entries for the popular set; measure the hit-ratio curve and stop where it flattens (here 51% with LRU at 100 routes, up to 72% with LFU at 200). Policy: LFU or an LRU with scan resistance, since popularity is stable. Freshness: invalidate the entry whenever a fare changes, plus a short TTL (5 to 10 minutes) as a safety net; re-check the price from the database at the payment step. Watch the hit ratio and the database's CPU after launch.

## Write your own

10. A good answer counts questions, not topics; weighs the hit and miss times by the hit ratio; and sets the TTL from how often the fact changes and what a wrong answer costs.

    Sample: of 100 questions at a pharmacy, the three on the card are asked 30, 20 and 12 times, so the hit ratio is 62%. Reading the card takes 5 seconds and asking the storekeeper 90. The mean is 0.62 × 5 + 0.38 × 90 = 37.3 seconds, against 90 without the card. The price of paracetamol changes about once a month, so the card is checked each morning: a price can be wrong for one day at most.

    The common mistake is to take 3 cards out of 10 questions as a hit ratio of 30%. The hit ratio depends on how often each question is asked.
