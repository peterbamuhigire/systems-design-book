# Chapter 18 answer key: Database scaling

## Lab steps

- **Step 2.** With no replicas the primary receives 2,700 queries/s against a capacity of 1,500: overloaded.
- **Step 3.** Two replicas each take 1,200 reads/s, exactly their capacity, *plus* the 300 writes/s every replica must apply: 1,500/s, overloaded. Three replicas carry 1,100/s each (mean 10.0 ms); four carry 900/s (mean 3.3 ms). The primary, now writes only, sits at 300/s (0.8 ms).
- **Step 4.** With `--write-rate 1300` every replica applies 1,300 writes/s, more than its 1,200/s capacity before it serves a single read. Four replicas show 1,900/s each, and no number of replicas brings them under 1,300. The primary itself is fine (5.0 ms). Write-heavy load needs the writes split, which is sharding (Chapter 21).
- **Step 5.** With every read sent to a replica, 22.4% of parents see their old balance after paying. With read-your-writes for 5 s, 0.0% do, and 81.3% of post-payment reads move to the primary: +244 reads/s, so the primary goes from 300 to about 544 queries/s, a mean of about 1.0 ms. Cheap here.
- **Step 6.** With `--other-device-share 0.3`, 6.8% still see the old balance: the router ties reads to the session that wrote, and a parent checking on a second phone has a different session.
- **Step 7.** With `--mean-lag-s 3`, 50.7% of parents see a stale balance with plain replica reads, and 1.9% even with a 5 s read-your-writes window, because some lags now outlast the window.

## Recall

1. Every replica must apply every write, so writes are not divided by adding replicas; each replica carries the full write load plus its share of reads.
2. The delay between a write committing on the primary and appearing on a replica. A parent pays and the balance page, served by a replica, still shows the debt.
3. Better indexes, which remove work (Chapters 12 and 22); a cache in front of hot reads; a bigger machine (vertical scaling); read replicas; and splitting the data (partitioning and sharding). Connection pooling is another cheap one, and belongs near the start.

## Apply

4. Replicas needed: n >= 1,800 / (1,000 - 200) = 2.25, so 3 replicas; each carries 1,800 / 3 + 200 = 800 queries a second. The common wrong answer is 1,800 / 1,000, which gives 2: two replicas would each carry 900 reads plus the 200 writes every replica applies, 1,100 a second, over their capacity.

## Extend the lab

5. Measured with `python -m solutions.ch18_database_scaling.extensions`: a cache answering 60% of balance checks leaves 960 reads/s for the database. Two replicas then carry 780/s each (mean 2.4 ms), one fewer than without the cache. The cached balances are stale too, so the read-your-writes rule must also bypass the cache.
6. Measured: at 300 writes/s, 3 replicas; 600, 5 replicas (8.3 ms); 900, 9 replicas (30.0 ms); 1,100, 25 replicas, at a mean of 250 ms; 1,190, more than 100; at 1,200 writes/s, a replica's whole capacity, no number is enough. Long before that, replicas stop being a sensible answer.
7. Measured: a 1 s window leaves 4.9% of parents seeing a stale balance and sends 28.2% of post-payment reads to the primary; a 5 s window gives 0.0% and 81.3%. Size the window from the replication lag you observe, not a guess.

## Diagnose

8. Every replica must apply every write. At 1,300 writes a second each replica needs 1,300 queries a second before it serves one read, more than its 1,200 capacity, so each is overloaded however many are added. Replicas scale reads only; this load needs the writes split across machines (partitioning or sharding).

## Interview question

9. Measure the read/write mix and its peak first (here 8:1 at term start). Put a connection pool between the application and the database so thousands of app workers share a bounded number of connections. Serve balance checks from read replicas sized with n = reads / (replica capacity minus write rate), plus one spare, and cache school and fee-structure data that rarely changes. Route a parent's reads to the primary for a few seconds after they pay (read-your-writes), and show "payment received, updating" rather than an old balance. Monitor replication lag and take a replica out of rotation when it falls behind. Because replicas do nothing for writes, plan the step after that: queue payment confirmations (Chapter 9) and, if writes keep growing, shard by school (Chapter 21).

## Write your own

10. A good answer adds the full write rate to every replica, rounds up, and checks how close to its limit each replica runs.

    Sample: a savings group's app peaks at 500 reads and 60 writes a second, and one server handles 250. The formula gives 500 / (250 − 60) = 2.63, so 3 replicas, each carrying 500 / 3 + 60 = 227 queries a second. That is 91% of capacity, so the group runs 4, at 185 each, or 74%. A member's own balance just after a deposit must be read from the primary.

    The common mistake is 500 / 250 = 2 replicas. Each would carry 250 + 60 = 310, more than it can handle.
