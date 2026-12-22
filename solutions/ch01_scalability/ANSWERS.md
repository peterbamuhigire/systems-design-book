# Chapter 1 answer key: Scalability

## Lab steps

- **Step 2.** The fit gives sigma = 0.0507 and kappa = 0.00094 against the true 0.05 and 0.001. The 2% noise accounts for the gap.
- **Step 3.** N* = sqrt((1 - 0.0507) / 0.00094) = 31.8 workers, close to the true 30.8.
- **Step 4.** The bottleneck alternates between app and web as each is scaled. App reaches 2,700 req/s with 9 instances and web 3,200 with 4; then the database (2,500) is the bottleneck and cannot scale out.
- **Step 5.** With 3 database instances (5,000 req/s at the stopping point), the target of 3,000 is met: web 3,200, app 3,000, db 5,000. The last bottleneck is app.
- **Step 6.** Fitting only N = 1, 2, 4, 8 gives sigma = 0.0451 and kappa = 0.00166, a peak of 24.0 workers at 8,081 req/s. The true peak is 30.8 workers at about 9,040 req/s. Points far below the peak say little about coherence, so the estimate of kappa is poor. Test past the load you plan to run at.

## Recall

1. With kappa = 0, throughput approaches 1 / sigma = 10 times one worker.
2. Workers spend a lot of time exchanging or reconciling shared state (cache lines, locks, replicated data), and the cost grows with the number of pairs.
3. Throughput is the minimum over tiers. Raising a tier that is not the minimum does not change the minimum.

## Apply

4. At N* = √((1 − 0.04) / 0.0004) = √2,400 = 49 workers; the peak is 500 × 49 / (1 + 0.04 × 48 + 0.0004 × 49 × 48) = 6,346 requests a second. The common wrong answer is 500 / 0.04 = 12,500, which is the Amdahl limit with κ ignored; with κ above zero throughput peaks and then falls, so the Amdahl figure is never reached.

## Extend the lab

5. Measured with `python -m solutions.ch01_scalability.extensions`, which fits both load tests: the κ = 0 test fits κ = -0.00003 (zero within noise) and the lab's test κ = 0.00094. The USL curve falls 4.2% below the Amdahl curve at N = 8, 12.2% at 16 and **20.4% at N = 24**, the first N past 20%, and 49.3% at 64.
6. Measured: with the database's capacity multiplied by 5 (12,500 req/s), app instances stay the limit up to 41 (12,300 req/s); the 42nd (12,600) makes the database the bottleneck again, and scale-out stops there.
7. Measured by trying every combination: 8 app instances (2,400), 3 web (2,400) and 1 database (2,500), **$2,010 a month**.

8. The database is the tier that cannot be scaled out by adding copies, because every write must reach the one primary. The patterns that fix it are read replicas and a cache for reads, partitioning (sharding) for writes, and a queue to smooth write bursts. The common wrong answer is to add more app servers, which only sends more load to the same primary.

## Diagnose

9. The error is that 25 times one worker is the Amdahl limit with κ ignored; with κ above zero throughput peaks and then falls, so that limit is never reached. At N = 100 the model gives 100 × 100 / (1 + 0.04 × 99 + 0.0004 × 100 × 99) = 10,000 / 8.92 = about 1,121 requests a second, not 2,500. The peak is at N* = √((1 − 0.04) / 0.0004) = 49 workers, at 100 × 49 / (1 + 0.04 × 48 + 0.0004 × 49 × 48) = about 1,269 requests a second, so 100 workers are past the peak and slower than 49.

## Interview question

10. Ten percent more throughput from double the servers means the system is near or past its USL peak. Investigate: (a) a shared bottleneck that did not scale (the database, a lock, a cache), with throughput per tier and saturation metrics; (b) coherence costs that grow with server count (cluster membership chatter, cache invalidation fan-out, connection counts to the database: 40 servers x pool size). Run a load test at several server counts and fit the USL. Fixes: remove the shared bottleneck (replicas, cache, sharding), cut cross-server coordination, and cap connection pools.

## Write your own

11. A good answer contains: (a) a job where more people help at first, with λ in units per hour for one person; (b) a reason for σ (the part only one person can do at a time) and for κ (the time people spend checking with one another); (c) output at three team sizes and the peak from √((1 − σ) / κ).

    Sample: packing orders in a shop. One person packs λ = 12 parcels an hour. One label printer is shared, so σ = 0.1; packers ask one another where stock is, so κ = 0.01. Output is 33.8 parcels an hour with 4 people, 42.9 with 9 and 39.2 with 16. The peak is √(0.9 / 0.01) = 9.5 people, so stop at 9. These values are estimates; timing the job at several team sizes would replace them.

    The common mistake is to leave κ at 0. The model then has no peak and always says "add more people".
