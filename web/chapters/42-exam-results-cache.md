---
title: "A cache for national exam results on results day"
description: "Keep the database alive at 10:00 when three cache failures each send a flood. Stop a stampede, a penetration and an avalanche, and size the filter."
chapter: 42
part: 5
needs: [14, 23]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 14](ch:14) (a cache keeps popular answers close, and each copy has a time to live) and [Chapter 23](ch:23) (identical requests can share one fetch). You will meet: cache stampede, early refresh, cache penetration, Bloom filter, cache avalanche. Time: about 1.5 hours to read, 1 hour for the lab.*

![A teacher pins the first sheet to a noticeboard on a school wall. The clock above the board shows ten. A large crowd of candidates in school shirts presses in from both sides, and all of them look at the sheet.](../images/ch42-opening.svg)

**Opening picture.** Ten o’clock, one sheet and everyone at once. A results database meets the same crowd when its cache fails.

## 42.1 The problem: Keep the database alive at 10:00 when three cache failures each send a flood

At 10:00 the examinations board publishes results for 600,000 candidates. Within minutes, candidates, parents, schools and newspapers ask for individual results, school lists and the national summary. A cache in front of the results database takes most of the load; but on results day caches fail in three particular ways, each of which sends a flood to the database at the worst moment. The question: how do we protect the results database when a cache fails in the first minutes of results day?

## 42.2 Learning goals: Stop a stampede, a penetration and an avalanche, and size the filter

By the end of this chapter you will be able to:

- recognise a cache stampede and stop it with single-flight rebuilds and early refresh;
- recognise cache penetration and stop it with negative caching and a Bloom filter;
- recognise a cache avalanche and stop it with jittered lifetimes;
- size a Bloom filter for a false-positive rate;
- say when each fix helps and when it does not.

## 42.3 Core ideas: One rebuild at a time, a filter of real keys and lifetimes with jitter

**Cache stampede.** A hot page (the national summary) expires. In the two seconds it takes to rebuild, a thousand requests miss, and each starts its own rebuild. One rebuild at a time (a lock, or single flight) keeps the database to one query; the others wait.

**Early refresh.** Better than waiting is refreshing before expiry. XFetch lets each request, while the page is still fresh, start a background rebuild with a chance that rises as expiry nears, so the page is replaced before anyone misses.

**Cache penetration.** Lookups for candidate numbers that do not exist (typing mistakes, scrapers trying numbers) never find anything in the cache, so every one reaches the database. Caching "not found" for a short time (negative caching) helps when the same wrong numbers repeat.

**Bloom filter.** A Bloom filter of every real number answers "certainly not" for almost all wrong ones without touching the database; it can say "maybe" for a few wrong numbers, never "no" for a real one.

**Cache avalanche.** Pages cached in the same minute with the same lifetime all expire in the same minute an hour later. Adding a random extra lifetime (jitter) spreads the expiries; so does warming the cache gradually.

Three different floods reach the same database in Figure 42.1, and no single fix stops them all.

![Three rows, each with a failure on the left and its fix on the right. Stampede: a hot page expires, so every request passes the cache and goes to the database to rebuild it; with one rebuild at a time, a lock lets one request through and the rest wait. Rebuilds fall from 4,000 to 4. Penetration: lookups of wrong numbers pass the cache and reach the database; a Bloom filter turns nearly all of them away. Queries fall from 40,719 to 805. Avalanche: pages cached together all expire together; with jitter each lives a little longer by a random amount, so the expiries spread out. The busiest second falls from 1,074 rebuilds to 138.](../images/ch42-figure-42-1.svg)

**Figure 42.1.** Stampede, penetration and avalanche each have a separate fix: one rebuild at a time, a Bloom filter and jitter. The counts are from the lab. Source: section 42.3 and the lab in section 42.7.

*Takeaway.* Allow one rebuild at a time, put a Bloom filter of real keys in front of the database, and add jitter to lifetimes so results do not all expire together.

## 42.4 Worked example: A Bloom filter of 702 KB holds back nearly every wrong lookup

Table 42.1 sizes a Bloom filter for 600,000 real candidate numbers with a 1% false-positive rate. The number of bits is m = −n ln p / (ln 2)², where n is how many numbers are stored, p is the false-positive rate and ln is the natural logarithm. The number of hash functions is k = (m / n) ln 2.

**Table 42.1.** Sizing a Bloom filter for 600,000 candidate numbers

| Quantity | Formula | Value |
| --- | --- | --- |
| Bits | m = −n ln p / (ln 2)² | 600,000 × 4.61 / 0.48 ≈ 5.75 million bits, about 702 KB |
| Hash functions | k = (m / n) ln 2 | 9.6 × 0.69 ≈ 7 |
| Wrong lookups still reaching the database | p of them | 1 in 100 |

Under a megabyte of memory turns 40,000 wasted database queries into a few hundred.

*Steps to check the table.*

1. With p = 0.01, ln p is about −4.61, so m = 600,000 × 4.61 / 0.48 ≈ 5.75 million bits, about 702 KB.
2. The bits per number are 5.75 million ÷ 600,000 ≈ 9.6, so k = 9.6 × 0.69 ≈ 7 hash functions.
3. A 1% false-positive rate lets 1 wrong lookup in 100 reach the database.

*Try it with.* A filter must hold 200,000 candidate numbers at a 1% false-positive rate. About how many bits does it need, and how many hash functions?

## 42.5 Trade-offs: Waiting against rebuilds, and memory against false alarms

- *Waiting or stale.* One rebuild at a time protects the database but makes requests wait; early refresh avoids the wait at the cost of a few extra rebuilds. Allow one rebuild at a time when the database is the weak point; choose early refresh when a wait of several seconds is not acceptable.
- *Negative caching.* Helps with repeated wrong keys; must expire quickly, in case the key is created.
- *Bloom filters.* Cannot delete entries (a counting filter can) and must be rebuilt when the set of real keys changes. Choose a filter when many lookups are for numbers that do not exist and the real keys are fixed for the day; skip it when keys change all the time.
- *Jitter.* Spreads expiries; some pages live up to ten minutes longer, so a correction can take that much longer to show.

## 42.6 Common mistakes: Four ways a results-day cache lets a flood through

- *The same lifetime for everything cached at once.* Everything expires together. Fix: add jitter to each lifetime.
- *Letting every miss rebuild a hot page.* One expiry becomes hundreds of identical queries. Fix: one rebuild at a time.
- *Trusting negative caching against scrapers.* Random wrong numbers rarely repeat; the lab's negative cache saved 90 queries out of 40,719.
- *Warming nothing before a known peak.* Results day is in the calendar, yet the first requests find an empty cache. Fix: build the summary and the busiest pages before the results are announced.

## 42.7 The lab: Rebuild a hot page, look up missing numbers and expire 60,000 pages together

*Goal.* Serve the summary page at 500 requests a second with no protection, one rebuild at a time, and early refresh; serve 200,000 lookups of which 20% are for numbers that do not exist; and expire 60,000 pages cached in the same minute, with and without jitter.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch42_results_cache/results_cache_lab.py` in the companion repository. Each part is a simulation with a fixed seed.

What a request does to the summary page, for each mode:

```python
    for i in range(rps * seconds):
        now = i / rps
        if done_at is not None and now >= done_at:
            # the rebuilt copy goes into the cache
            expires, done_at = done_at + ttl, None
        if now < expires:
            if (mode == "early" and done_at is None
                    and now + beta * rebuild_s * -math.log(1 - rng.random()) >= expires):
                rebuilds += 1  # refresh in the background; nobody waits
                done_at = now + rebuild_s
            continue
        waited += 1
        if mode == "none":
            rebuilds += 1  # every miss goes to the database
            if done_at is None:
                done_at = now + rebuild_s
        elif done_at is None:
            rebuilds += 1  # the first miss rebuilds; later ones wait for it
            done_at = now + rebuild_s
```

*Steps.*

1. Run `python -m labs.ch42_results_cache.results_cache_lab`.
2. In Part A, compare database rebuilds and waiting requests for the three modes.
3. Quadruple the traffic: `--rps 2000`.
4. In Part B, compare database queries for the three ways of handling missing numbers; then make half the lookups wrong: `--invalid 0.5`.
5. In Part C, compare the busiest second with and without jitter; then try less jitter: `--jitter-min 2`.

*Results to expect.* Table 42.2 gives the results (from the lab, default seeds).

**Table 42.2.** Lab results: stampede, penetration and avalanche

| Run | Result |
| --- | --- |
| Part A | no protection 4,000 rebuilds, 4,000 waited; one at a time 4 rebuilds, 4,000 waited; early refresh 7 rebuilds, 1,000 waited |
| `--rps 2000` | 16,000; 4 (16,000 waited); 9 (4,000 waited) |
| Part B | 40,719 database queries; with "not found" cached 40,629; with a Bloom filter 805 |
| `--invalid 0.5` | 100,598; 100,064; 1,280 |
| Part C | busiest second 1,074 rebuilds without jitter; 138 with up to 10 minutes |
| `--jitter-min 2` | busiest second 548 |

The 1,000 waits left under early refresh are the very first build, before anything was cached; pre-warming removes them too.

*When your result differs.* Each part uses a fixed seed, so the counts in Table 42.2 must match exactly. If they differ, check `--rps`, `--invalid` and `--jitter-min` against their defaults for the main run. The Bloom filter's false positives depend on the number of bits and hash functions chosen.

*Limits of the lab.* The database is a counter: in Part A a rebuild takes a fixed two seconds, however many run at once, and in the other parts it takes no time. The lab does not model a slow database under load, a cache server that restarts, or the page content, only how many rebuilds and queries happen.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why one rebuild at a time still leaves 4,000 waits.
- [ ] I can say why negative caching barely helps here.
- [ ] I can size a Bloom filter by hand.

## 42.8 Exercises: Recall the pieces, size a filter, extend the lab

The answers are under Chapter 42 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a cache stampede, and what are two ways to stop it?
2. What is cache penetration, and how does a Bloom filter stop it?
3. What is a cache avalanche, and how does jitter help? For each of the three fixes, say when it helps and when it does not.

*Apply*

4. A board holds 100,000 real candidate numbers. Size a Bloom filter for a 1% false-positive rate: how many bits, how many kilobytes and how many hash functions?

*Extend the lab*

5. Draw wrong numbers from 5,000 common mistakes, so that they repeat. Compare the three ways of handling missing numbers.
6. Build Bloom filters at 10%, 1% and 0.1% false-positive rates. How much memory does each take, and how many queries still reach the database?
7. Run early refresh with beta 0.5, 1, 2 and 4. How many rebuilds, and how many waits?

*Diagnose*

8. A team stores a 'no such candidate' answer for an hour for every wrong number and says this stops cache penetration. Find the error.

*Interview question*

9. "Design the caching for national exam results so that the database survives 10:00 on results day."

*Write your own*

10. Name a results list or notice that everyone in your school or town wants at once. Estimate requests a minute and the time to produce it. Count how often it is produced with no protection and with one producer, and size a Bloom filter for its valid numbers.

## 42.9 Design record: A decision record for the results cache

Table 42.3 keeps one decision for each flood and one for each setting that goes with it. The settings deserve as much care as the choice: with beta at 4 instead of 1, early refresh makes 58 rebuilds instead of 7. Appendix A explains the columns of a decision record.

**Table 42.3.** Decision record for the results cache

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Hot page | Early refresh, with one rebuild at a time as a backstop | 4,000 rebuilds without protection, 4 with one at a time (4,000 requests waited), 7 with early refresh (1,000 waited, all at the cold start) (from the lab) | The first build cannot be done before the peak |
| Refresh timing | Beta about 1 | Beta 0.5, 1, 2 and 4 gave 5, 7, 25 and 58 rebuilds, with only the cold-start waits (from `solutions/ch42_results_cache/extensions.py`) | Rebuilds are cheap, or a miss is costly enough to refresh earlier |
| Wrong numbers | Bloom filter of real numbers | 40,719 queries without protection, 40,629 with negative caching, 805 with the filter (from the lab) | The set of real numbers changes often, so the filter needs rebuilding |
| Filter size | 1% false-positive rate | 351 KB and 4,439 queries at 10%; 702 KB and 805 at 1%; 1,053 KB and 441 at 0.1% (from the extensions) | Memory is short, or each wasted query is costly |
| Negative caching | Short, as a second layer | Saved 90 of 40,719 queries for random wrong numbers, but cut 40,465 to 5,404 when wrong numbers repeated (from the lab and the extensions) | Scrapers try each number once |
| Lifetimes | Add jitter of up to 10 minutes | The busiest second fell from 1,074 rebuilds to 138; 2 minutes of jitter gave 548 (from the lab) | Pages must all change at the same moment |

In your own system, first find out which of the three floods you have. Count how many cache misses are for keys that exist, how many are for keys that do not, and how many pages were cached in the same minute. Fill in only the rows that your counts support.

## 42.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Warm the cache before the peak, in stages, with jittered lifetimes. Keep published results unchanged, so that lifetimes can be long, and put a content delivery network in front of static pages. Limit requests for each client, because a scraper is also a penetration. Alarm on the database's query rate and on the hit ratio of the hot pages, since a sudden fall in the hit ratio can be the first sign of a stampede. Keep a plain, static fallback page for the national summary if the rebuild fails.

*Review checklist.*

- Does one rebuild at a time protect each hot page?
- Is early refresh used for pages everyone reads?
- Is there a filter or other guard against lookups for keys that do not exist?
- Do cached lifetimes carry jitter?
- Is the cache warmed before a known peak?
- Is there a request limit for each client?
- Is the hit ratio of the hot pages watched?
- Is there a static fallback?

*Failure stories.* The XFetch paper describes the stampede, which others call the dogpile effect: when a popular entry expires, many requests miss together and rebuild it at once, and the database behind the cache can fall over. Its early-refresh rule is written to remove that moment. Source: Vattani, Chierichetti and Lowenstein, "Optimal Probabilistic Cache Stampede Prevention", PVLDB, 2015, details checked in December 2026; no numbers are taken from it.

## 42.11 Summary: Refresh early, filter the wrong keys and spread the expiries

- Stampede: one rebuild at a time, and refresh before expiry.
- Penetration: a Bloom filter of real keys, and short-lived negative caching.
- Avalanche: jittered lifetimes and gradual warming.

Further reading: Andrea Vattani, Flavio Chierichetti and Keegan Lowenstein, "Optimal Probabilistic Cache Stampede Prevention", PVLDB 8(8), 2015 (XFetch). Burton H. Bloom, "Space/Time Trade-offs in Hash Coding with Allowable Errors", Communications of the ACM 13(7), 1970.
