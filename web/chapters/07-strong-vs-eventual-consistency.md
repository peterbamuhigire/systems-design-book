---
title: "Strong vs eventual consistency"
description: "A price saved a moment ago still reads back as the old one. Choose a quorum and measure the stale reads it leaves, then test it in a lab you run yourself."
chapter: 7
part: 1
needs: [3]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 3](ch:3) (the choice between consistency and availability during a partition). You will meet: strong consistency, eventual consistency, session guarantees, replication lag, quorum, gossip. Time: about 2 hours to read, 1 hour for the lab.*

![A maize trader stands beside a full, tall sack in a market and frowns at the phone in her hand. A basket of maize cobs is at her side. Far behind her, a painter is still putting new colour on a blank board at another stall.](../images/ch07-opening.svg)

**Opening picture.** She saved a new price, but the page still shows the old one. It read a copy that the change has not reached yet.

## 7.1 The problem: A price saved a moment ago still reads back as the old one

A trader updates the price of a 100 kg bag of maize in a market-price app. The app says "saved", and the page reloads showing the old price. She saves again. Same result. A few seconds later the new price appears.

The write went to one replica of the price store and was copied to the others in the background. The reload read from a replica that had not caught up yet. Nothing was broken: the system was *eventually* consistent, and the user read during the gap. How many replicas must a write and a read touch so that no read falls into it?

## 7.2 Learning goals: Choose a quorum and measure the stale reads it leaves

By the end of this chapter you will be able to:

- define strong consistency (linearisability), eventual consistency and the session guarantees between them;
- explain replication lag and why it causes stale reads;
- choose N, R and W for a quorum system, and explain why R + W > N prevents stale reads;
- explain how gossip spreads updates and why it takes about log N rounds;
- measure stale-read rates and write latency for different quorum settings.

## 7.3 Core ideas: Replicas agree eventually, and R + W > N makes every read meet the latest write

*A spectrum, not a switch.*

- **Strong consistency** (linearisability) means that once a write is acknowledged, every later read sees it, as if there were one copy.
- **Eventual consistency** means that if writes stop, all replicas eventually hold the same value. Until then, reads may return old values. It promises nothing about *when*.
- **Session guarantees** sit between them. *Read-your-writes*: a user always sees her own writes. *Monotonic reads*: a user never sees time go backwards (a newer value, then an older one). These cover most user-facing complaints at far lower cost than strong consistency.

**Replication lag** is the time a write takes to reach every replica. In leader-follower or leaderless replication, a write reaches replicas at different times. The lag is usually milliseconds but grows to seconds or minutes under load, during network trouble, or after a replica restarts. A read that lands on a lagging replica is *stale*. A replica is one copy of a value; a cached or exported copy drifts in the same way. Name the source of record, the copy that wins when they disagree, and treat every other copy as late by some lag ([Chapter F5](ch:F5)).

A **quorum** is the number of replicas that must answer before an operation counts. Leaderless stores (Dynamo, Cassandra, Riak) keep N copies of each key. A write is acknowledged once W replicas have stored it; a read asks R replicas and returns the newest version among their answers.

$$
R + W > N \implies \text{every read set overlaps every acknowledged write set}
$$

If any R replicas and any W replicas must share at least one member, the read always reaches at least one replica holding the latest acknowledged write. With N = 3, the common choice is W = 2 and R = 2.

Quorums trade latency for freshness. A write must wait for the W-th fastest replica, and a read for the R-th fastest. W = 1 and R = 1 is fastest and stalest.

*Limits of quorums.* R + W > N closes the gap in the simple model this chapter uses. Real systems have edge cases: a write that fails after reaching fewer than W replicas may still be visible on some, and "sloppy quorums" during failures ([Chapter 41](ch:41)) write to stand-in nodes outside the usual N. Two concurrent writes leave no single newest version (3.3). Linearisable reads need extra mechanisms such as read repair before returning, or a consensus protocol.

**Gossip** lets replicas, or the nodes of a large cluster, learn about changes without a central coordinator. In each round, every node that knows an update tells one node picked at random. In the lab a node may even pick itself, which wastes that message. The number of informed nodes roughly doubles each round until most know, then the last few are found slowly. The expected number of rounds to reach all N nodes is about:

$$
\log_2 N + \ln N
$$

That is about 23 rounds for 10,000 nodes. Cassandra and Consul use gossip for membership and failure detection.

In Figure 7.1 the write reached A and B, and the read asks B and C. Try any other two replicas for each: the sets always share one, and that replica returns the latest acknowledged version.

![Three replicas, A, B and C, stand in a column. On the left a trader saves a new price: it has reached A and B, the write set, and is still on its way to C. On the right the trader reloads the page, which reads from B and C, the read set. B answers with the new price and C with the old one, so the read returns the new price. The two dashed outlines, write set and read set, overlap on B.](../images/ch07-figure-7-1.svg)

**Figure 7.1.** With R + W > N, every read set shares a replica with every write set. Replica B stands in both dashed outlines, and it carries the new price to the reader. Source: section 7.3.

*Takeaway.* Choose R and W for each kind of data. R + W > N gives fresh reads while every replica set keeps to the usual N; anything lower buys speed at the price of stale answers you should measure.

## 7.4 Worked example: With three replicas only the settings above R + W = 3 are guaranteed fresh

N = 3 replicas, mean replication delay 50 ms, a new version every 10 ms.

1. *Add.* For each setting add R and W.
2. *Compare.* If R + W is more than N = 3, every read set meets every write set.
3. *Read off.* Table 7.1 shows which settings guarantee a fresh read.

**Table 7.1.** Quorum settings for N = 3 and what each gives

| Setting | Overlap guaranteed? | Effect |
| --- | --- | --- |
| W = 1, R = 1 | No (1 + 1 = 2, not > 3) | Fast writes, many stale reads |
| W = 2, R = 1 | No (3, not > 3) | Writes wait for 2; a read of 1 replica can still miss |
| W = 2, R = 2 | Yes (4 > 3) | Every read finds the latest acknowledged version |
| W = 3, R = 1 | Yes | Slow writes (wait for the slowest replica); fast reads |
| W = 1, R = 3 | Yes | Fast writes; slow reads |

With exponential delays of mean 50 ms, the expected wait for the fastest of 3 replicas is 50/3 ≈ 17 ms, for the second fastest 17 + 25 = 42 ms, and for the slowest 42 + 50 = 92 ms. These are means; the lab measures the medians.

*Try it with.* Let N = 5. Is W = 3, R = 3 safe? Is W = 2, R = 3? What does each cost?

## 7.5 Trade-offs: Quorums move cost between reads and writes, so choose per operation

- *Choose per operation.* Cassandra and DynamoDB let you choose the consistency level per request. Use quorum (or strongly consistent) reads when staleness causes harm (balances, permissions), and fast reads elsewhere (feeds, view counts).
- *Read-your-writes cheaply.* Route a user's reads to the leader for a few seconds after she writes, or carry the version she wrote in her session and wait for a replica that has it. This is enough when only the writer must see the change at once.
- *Geography multiplies latency.* A quorum across three regions waits for a cross-region round trip, taken here as 50 to 150 ms (an assumption; measure your own). Keeping the quorum inside one region avoids that wait, and copies to other regions then arrive late.
- *Gossip is slow but survives failures.* It needs no coordinator, at the cost of seconds of propagation in large clusters.

## 7.6 Common mistakes: Four ways to misjudge stale reads

- *Reading from replicas behind a balancer without thinking.* Two requests from one user can hit replicas at different lags and see time go backwards.
- *W = N for safety.* One slow or dead replica then blocks every write.
- *Treating R + W > N as linearisability.* It prevents stale reads in the simple case, not every anomaly.
- *Measuring lag only on average.* The tail of replication lag (p99) decides how many users see stale data.

## 7.7 The lab: Measure stale reads, quorums and gossip

*Goal.* Simulate three replicas receiving a stream of writes with random replication delays, and measure the stale-read rate and write latency for six (R, W) settings. Then measure how many gossip rounds it takes to reach every node.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch07_consistency/consistency_lab.py` in the companion repository. Version k is written at time k × 10 ms and reaches each replica after its own random delay (exponential, mean 50 ms). A replica always keeps the highest version it has received. A write is acknowledged when W replicas have it. A read at a random time picks R replicas at random and returns the newest version among them. It is stale if that version is older than the newest acknowledged write.

The heart of the measurement:

```python
for _ in range(n_reads):
    t = rng.uniform(1.0, horizon)
    j = bisect.bisect_right(ack_times, t)
    latest_acked = ack_best[j - 1] if j else -1
    chosen = rng.sample(range(N), r)
    got = max(version_at(replicas[i], t) for i in chosen)
    stale += got < latest_acked
```

And the gossip simulation:

```python
def gossip_rounds(n, seed):
    rng = random.Random(seed)
    informed = {0}
    rounds = 0
    while len(informed) < n:
        rounds += 1
        for _ in range(len(informed)):
            informed.add(rng.randrange(n))
    return rounds
```

*Steps.*

1. Run `python -m labs.ch07_consistency.consistency_lab`.
2. Check that every row with R + W > N shows 0.00% stale reads.
3. Compare (W = 2, R = 1) with (W = 1, R = 2): both touch more than one replica, so why does one leave fewer stale reads than the other?
4. Compare the write medians with the expected means in 7.4. Why are medians a little lower than means?
5. Make replication four times slower: add `--mean-lag-ms 200`. Which rows change, and which stay at zero?
6. In Part B, check how close the gossip rounds are to log₂ N + ln N.

*Results to expect.* Table 7.2 and Table 7.3 give the results.

**Table 7.2.** Lab results: stale reads and write latency by R and W

| R | W | R + W > N | Stale reads | Write latency p50 (ms) |
| --- | --- | --- | --- | --- |
| 1 | 1 | No | 55.41% | 11.9 |
| 1 | 2 | No | 18.05% | 34.4 |
| 2 | 1 | No | 23.63% | 11.9 |
| 2 | 2 | Yes | 0.00% | 34.4 |
| 1 | 3 | Yes | 0.00% | 79.8 |
| 3 | 1 | Yes | 0.00% | 11.9 |

**Table 7.3.** Lab results: gossip rounds against cluster size

| Nodes | Gossip rounds (mean of 20) | log₂ N + ln N |
| --- | --- | --- |
| 10 | 6.5 | 5.6 |
| 100 | 12.8 | 11.2 |
| 1,000 | 18.0 | 16.9 |
| 10,000 | 23.1 | 22.5 |

With writes every 10 ms and 50 ms of lag, reading one replica after a one-replica write is stale more than half the time. No overlapping setting returned a stale read; they differ only in who pays the latency. The gossip rounds track the formula closely and grow by only about five or six rounds for each tenfold increase in cluster size.

Figure 7.2 plots the stale-read rates: each bar is the share of reads that returned an old version (%). Figure 7.3 plots the gossip rounds: the number of nodes runs across, ten times more at each step, and the mean number of rounds runs up. The rings at the top of Figure 7.3 follow one run with 10 nodes: a filled dot is a node that knows the update.

![Six rows, one for each setting. Each row shows three replicas with w on those written and r on those read, placed as far apart as they can be, then a bar for the share of reads that were stale. R = 1 and W = 1 gives 55.41 percent, R = 1 and W = 2 gives 18.05 percent, R = 2 and W = 1 gives 23.63 percent, R = 2 and W = 2 gives 0.00 percent, R = 1 and W = 3 gives 0.00 percent, R = 3 and W = 1 gives 0.00 percent. In the first three rows no replica carries both letters; in the last three, where R + W is more than 3, one always does.](../images/ch07-figure-7-2.svg)

**Figure 7.2.** Stale reads for six settings of R and W with three replicas. The tiles show the worst case; each read in the lab picks its replicas at random. Source: lab ch07_consistency, `python -m labs.ch07_consistency.consistency_lab`.

![A strip shows one lab run with 10 nodes. The nodes stand in a ring, and the ones that know the update are filled: 1, 2, 2, 4, 5, 9, 10 of 10 after rounds 0 to 6. Below it, a line chart of the mean rounds to reach every node over 20 runs: 6.5 for 10 nodes, 12.8 for 100 nodes, 18.0 for 1,000 nodes, 23.1 for 10,000 nodes. A dashed line for log2 N plus ln N runs just below. Each tenfold increase in nodes adds about five or six rounds.](../images/ch07-figure-7-3.svg)

**Figure 7.3.** Gossip rounds against cluster size on a log axis. Ten times as many nodes adds only about five or six rounds. Source: lab ch07_consistency, `python -m labs.ch07_consistency.consistency_lab`.

*When your result differs.* Delays are seeded, so a rerun gives the same table. Stale-read percentages vary with the delay you set, but the three overlapping rows must stay at 0.00% and the others must stay above zero. Gossip rounds for 10,000 nodes should be 21 to 26.

*Limits of the lab.* It simulates replicas as objects in one process with random delays. It cannot show real network loss, clock drift or a replica that crashes while it holds the newest value.

*Check your work.*

- [ ] All three overlapping rows show 0.00% stale reads.
- [ ] I can explain why W = 3 has a much higher write latency than W = 2.
- [ ] In step 5, the overlapping rows stayed at zero stale reads while their write latency roughly quadrupled, and I can explain why one non-overlapping row (R = 1, W = 2) got slightly better rather than worse.
- [ ] My gossip rounds for 10,000 nodes are between 21 and 26.

## 7.8 Exercises: Recall the rules, size a quorum, extend the lab

The answers are under Chapter 7 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. With N = 5, list every (R, W) pair with R + W > N and W ≤ 3.
2. What is the difference between read-your-writes and linearisability?
3. Why does gossip slow down at the end, when almost every node is informed?

*Apply*

4. A price store has N = 5 replicas. Reads of a trader's own prices must be fresh, and writes must still succeed when one replica is down. Choose W and R, and say how many replicas each write and read waits for.

*Extend the lab*

5. Add read repair: when a quorum read sees an older version on one replica, write the newest version back to it. Measure how this changes staleness for later R = 1 reads.
6. Implement read-your-writes for R = 1: a client remembers the version it last wrote and retries the read on another replica if it gets an older one. Measure the extra read latency.
7. Implement push-pull gossip (informed nodes push, uninformed nodes also ask a random node). Compare the rounds needed with push only.

*Diagnose*

8. A team runs N = 5 replicas with W = 2 and R = 2 and says: "Every read is a quorum read, so a trader always sees the newest price." Find the error and show a case where the read is stale.

*Interview question*

9. "A market-price app shows how many traders viewed each price, and lets each trader choose who may see her phone number. Both are stored in a replicated store with N = 3. What R and W would you choose for each, and why?"

*Write your own*

10. Suppose three branches of a shop, clinic or church each keep a copy of the same list. Take two facts on it, one harmless when stale and one dangerous. Choose W and R for each, check R + W against N, and say which work with one branch closed.

## 7.9 Design record: A consistency decision record for the market-price app

The price app uses two settings on one store. The view counter may be wrong and the phone-number permission may not, so Table 7.4, a **decision record** (template in Appendix A), accepts 55.41% stale reads for the first and pays a 34.4 ms median write to have none for the second.

**Table 7.4.** Consistency decision record for the market-price app

| Data | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| A trader's price update | N = 3, W = 2, R = 2 | R + W > N, so every read meets the latest write (from the lab: 0.00% stale) | Write latency passes the target (from the lab: 34.4 ms median) |
| View counts | W = 1, R = 1 | A count a few hundred milliseconds old harms nobody (assumption); from the lab, 55.41% of such reads are stale | Counts start to drive billing |
| Who may see a phone number | W = 2, R = 2 | A stale read could show a number to a blocked person | Never relax this |
| Reload after saving | Read from the leader for 5 seconds after a write (assumption) | Gives read-your-writes without a quorum read | Measured p99 replication lag passes 5 seconds |
| Quorum scope | Inside one region | A cross-region round trip adds 50 to 150 ms (assumption) | Traders in a second region need fresh reads |

Rerun the lab with your own replication lag before you copy a setting. Then ask, for each kind of data, who is harmed by an old value and for how long.

## 7.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Cassandra lets each request choose its consistency level (ONE, QUORUM or ALL), and DynamoDB reads are eventually consistent unless you ask for a strongly consistent read. Replication lag grows after a restart, during a repair and under heavy writes. The rule in Table 7.4 that reads from the leader for 5 seconds after a save fails as soon as lag passes 5 seconds, so set an alarm on the p99.

*Review checklist.*

- Does every table or query name the consistency it needs?
- Is R + W > N true for every read that must be fresh?
- Can a write still succeed with one replica down (W below N)?
- Is read-your-writes handled for a user's own edits?
- Is replication lag measured at p99 and not only on average?
- Do quorums stay inside one region?

*Failure stories.* The Dynamo paper describes sloppy quorums and hinted handoff: during failures, writes go to stand-in nodes so that they stay available, which means R + W > N no longer guarantees a fresh read. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Giuseppe DeCandia et al., "Dynamo: Amazon's highly available key-value store", SOSP, 2007. Werner Vogels, "Eventually consistent", *Communications of the ACM*, 2009. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, Chapters [5](ch:5) and [9](ch:9).

## 7.11 Summary: Choose R and W for each kind of data, and measure the lag

- Eventual consistency promises convergence, not freshness; replication lag causes stale reads.
- Session guarantees such as read-your-writes fix most user-facing staleness cheaply.
- With N replicas, R + W > N makes every read overlap every acknowledged write.
- Quorums move latency between reads and writes; W = N makes one slow replica block all writes.
- Gossip reaches N nodes in about log₂ N + ln N rounds without any coordinator.

Further reading: Giuseppe DeCandia et al., "Dynamo: Amazon's highly available key-value store", SOSP, 2007. Werner Vogels, "Eventually consistent", *Communications of the ACM*, 2009. Alan Demers et al., "Epidemic algorithms for replicated database maintenance", PODC, 1987.
