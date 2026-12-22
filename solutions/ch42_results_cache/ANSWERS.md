# Chapter 42 answer key: A cache for national exam results on results day

## Lab steps

- **Step 2.** The summary page gets 500 requests a second, lives 30 s and takes 2 s to rebuild. With no protection, every request that finds it missing rebuilds it: 4,000 database rebuilds in 2 minutes, 1,000 at each of the four expiries. Letting one request rebuild while the others wait gives 4 rebuilds, but 4,000 requests still wait 2 s. Early probabilistic refresh (XFetch) rebuilds 7 times in the background before the copy expires; only the 1,000 requests during the very first build wait.
- **Step 3.** With `--rps 2000`: 16,000 rebuilds without protection; 4 with one rebuild at a time (16,000 waits); 9 with early refresh (4,000 waits, all at the cold start).
- **Step 4.** With 20% of 200,000 lookups for numbers that do not exist, caching only found results sends 40,719 queries to the database; caching "not found" as well, 40,629, because random wrong numbers rarely repeat; checking a Bloom filter of the 600,000 real numbers first, 805. With `--invalid 0.5`: 100,598, 100,064 and 1,280.
- **Step 5.** With 60,000 pages cached in the first minute after 10:00 for exactly an hour, they all expire in one minute: the database's busiest second has 1,074 rebuilds. Adding up to 10 minutes of random lifetime spreads them over 657 seconds, with at most 138 in a second; up to 2 minutes (`--jitter-min 2`), 548.

## Recall

1. A stampede is many requests missing the same hot key at once and all rebuilding it. One rebuild at a time (a lock or single flight) stops the database load; refreshing before expiry stops the waiting too.
2. Penetration is lookups for keys that do not exist: they always miss and always reach the database. Cache "not found" for a short time, and put a Bloom filter of the real keys in front.
3. An avalanche is many keys expiring together because they were cached together with the same lifetime. Add random jitter to lifetimes, and warm the cache gradually. Each fix helps only against its own flood: one rebuild at a time does nothing for wrong keys, a Bloom filter does nothing for a hot page expiring, jitter does nothing for one page's rebuild.

## Apply

4. Bits: m = −n ln p / (ln 2)² = 100,000 × 4.605 / 0.4805 ≈ 958,500 bits. In kilobytes (1 KB = 1,024 bytes): 958,500 / 8 / 1,024 ≈ 117 KB. Hash functions: k = (m / n) ln 2 = 9.585 × 0.693 ≈ 6.6, so 7. The size scales with the count: one sixth of the 600,000-number filter (702 KB).

## Extend the lab

5. Measured with `python -m solutions.ch42_results_cache.extensions`: when wrong numbers come from 5,000 common mistakes, so that they repeat, caching only found results sends 40,465 queries to the database, caching "not found" 5,404, and the Bloom filter 912. Negative caching works when the same missing keys come back; the Bloom filter works either way.
6. Measured: a Bloom filter of 600,000 numbers needs 351 KB with 3 hash functions at a 10% false-positive rate, 702 KB with 7 at 1%, and 1,053 KB with 10 at 0.1%; the database then gets 4,439, 805 and 441 queries.
7. Measured, at 500 requests a second over 2 minutes: XFetch with beta 0.5, 1, 2 and 4 rebuilds 5, 7, 25 and 58 times, and in every case only the 1,000 cold-start requests wait. A larger beta refreshes earlier and more often; around 1 avoids waiting without many extra rebuilds.

## Diagnose

8. Wrong numbers are mostly typed once, so each stored answer is rarely used again and the first query for every new wrong number still reaches the database; the cache also fills with entries that earn nothing. Negative caching barely helps here. A Bloom filter of the real numbers refuses most wrong ones before the database, at a small cost in memory and a false-positive rate you choose.

## Interview question

9. Pre-compute and warm the cache before 10:00 (results, school pages, the national summary) in stages, with jittered lifetimes. Serve hot pages with early refresh and single-flight rebuilds; never let a miss on the summary page reach the database more than once. Put a Bloom filter of valid candidate numbers in front of lookups, cache "not found" briefly, and rate-limit by client. Keep results immutable once published, so lifetimes can be long; add a CDN for static pages and an SMS short code for those without data.

## Write your own

10. A good answer contains: (a) a request rate and a production time; (b) the number of times the page is produced without protection and with one producer at a time; (c) the size of the filter in bits, with n and the false-positive rate stated.

    Sample: 30 parents a minute ask for a results list that takes 2 minutes to prepare. Without protection it is prepared about 60 times; with one producer, once. A filter for 300 admission numbers at 1% needs 2,876 bits, about 360 bytes, and 7 hash functions.

    The common mistake is to size the filter for the wrong numbers people might try. It is sized for the real numbers it stores.
