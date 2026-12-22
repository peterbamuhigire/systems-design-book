# Chapter 7 answer key: Strong vs eventual consistency

## Lab steps

- **Step 3.** (W = 2, R = 1) gives 18.05% stale reads; (W = 1, R = 2) gives 23.63%. With W = 1 a write is acknowledged as soon as the fastest replica has it, so the "latest acknowledged" version moves ahead quickly and a 2-replica read often misses it. With W = 2, acknowledgement itself waits for two replicas, so a random single replica is more likely to hold it.
- **Step 4.** Exponential delays are skewed to the right: a few very long delays pull the mean above the median.
- **Step 5.** With a mean lag of 200 ms: (1,1) 61.91% stale; (1,2) 14.82%; (2,1) 28.80%; all three overlapping settings 0.00%. Write latency p50 rises to 47.5 ms (W = 1), 137.7 ms (W = 2) and 319.3 ms (W = 3), about four times. (1,2) improves slightly because staleness is measured against the latest *acknowledged* write, and with W = 2 acknowledgements are delayed four times as much as well, so the bar moves back along with the replicas.
- **Step 6.** 6.5, 12.8, 18.0 and 23.1 rounds against the formula's 5.6, 11.2, 16.9 and 22.5: within about 1.6 rounds at every size.

## Recall

1. N = 5, W <= 3, R + W > 5: (W=1, R=5), (W=2, R=4), (W=2, R=5), (W=3, R=3), (W=3, R=4), (W=3, R=5).
2. Read-your-writes promises one client that it sees its own writes. Linearisability promises every client sees every acknowledged write, from anyone.
3. When nearly everyone is informed, a random target is almost always already informed, so each round finds only a few of the remaining nodes (the coupon collector problem).

## Apply

4. Choose W = 3 and R = 3 (3 + 3 = 6 > 5): each read meets each acknowledged write, and both operations still succeed with two replicas down. W = 4 with R = 2 also works and makes reads cheaper, but a write then fails if two replicas are down. The common wrong answer is W = 5, R = 1: R + W = 6, but one dead replica then blocks every write.

## Extend the lab

5. Measured with `python -m solutions.ch07_consistency.extensions`: with W = 1, R = 1 reads are stale 55.10% of the time when no read repairs. If 10% of reads are quorum reads that write the newest version back, stale R = 1 reads fall to 47.69%; at 50%, to 28.50%. Repair helps keys that are read often; rarely read keys still need background anti-entropy (Chapter 41).
6. Measured: a client that reads back at once after a W = 1 write finds an older version on its first replica 66.8% of the time, and needs 2.00 reads on average; 33.2% need all three replicas. The extra latency is one or two extra reads, because the replica that acknowledged the write always has it.
7. Measured, mean of 20 runs: push-pull needs 3.8, 6.6, 9.1 and 11.8 rounds for 10, 100, 1,000 and 10,000 nodes, against push's 6.5, 12.8, 18.0 and 23.1: about half. Pull finishes the job quickly at the end, exactly where push is slowest.

## Diagnose

8. The rule for a fresh read is W + R > N, and here W + R = 4, which is not more than 5. A write that reached only replicas 1 and 2 can be followed by a read that asks replicas 3 and 4 (or any two of the three that missed the write), and both return the old price. Reading from a quorum is not enough: the read set and the write set must be forced to overlap, for example W = 3 with R = 3. The common wrong answer is "two of five is a majority of the answers I ask for": a majority of the replicas asked says nothing about whether any of them saw the write.

## Interview question

9. View counts on a price: W = 1, R = 1. Staleness of a few hundred milliseconds is invisible and the operation is very hot. Who may see a trader's phone number: W = 2, R = 2 (or route reads to the leader). A stale read could show a trader's phone number to someone she has blocked, which is a real harm.

## Write your own

10. A good answer contains: (a) the harm a stale answer does for each fact; (b) R + W set against N = 3; (c) a check with one branch closed: a setting still works if W and R are both 2 or less.

    Sample: three branches of a pharmacy. The list of opening hours uses W = 1, R = 1: the sum is 2, so an answer can be stale, but the harm is small. The list of recalled medicines uses W = 2, R = 2: the sum is 4, more than 3, so a check of two branches always meets the newest recall. With one branch closed, both settings still work.

    The common mistake is W = 2, R = 1, "because two of three branches know". The sum is 3, which is not more than 3, and the one branch asked may be the one that was not told. W = 3, R = 1 is always fresh, but one closed branch then blocks every update.
