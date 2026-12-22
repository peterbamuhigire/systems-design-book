---
title: "Database scaling"
description: "Term starts, and one database cannot answer everyone. Size a replica tier and say what lag does to a reader, then test it in a lab you run yourself."
chapter: 18
part: 2
needs: [2, 12, 14]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (a server queues work when it is busy), [Chapter 12](ch:12) (an index turns a scan into a lookup) and [Chapter 14](ch:14) (a cache answers repeat reads). You will meet: connection pool, read replica, read-your-writes. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a school yard a clerk works at one desk under a tree, with a line of twelve parents stretching away from it. In front, two pairs of helpers carry two empty orange desks towards the clerk.](../images/ch18-opening.svg)

**Opening picture.** One desk cannot serve everyone on the first day of term. More desks will help only if each one hears about every payment.

## 18.1 The problem: Term starts, and one database cannot answer everyone

A school-fees platform lets parents check what they owe and pay by mobile money. For most of the term it is quiet. On the first days of term, parents in every district check balances and pay at once. The peak is 2,400 balance checks and 300 payments a second, against one database that can serve 1,500 queries a second.

The obvious fix is more database machines. Writes, though, cannot simply be spread: every machine that answers balance questions must know about every payment. This chapter answers one question: what does each scaling technique buy, what does it cost, and what bug do read replicas bring with them?

## 18.2 Learning goals: Size a replica tier and say what lag does to a reader

By the end of this chapter you will be able to:

- list the ways to scale a database and say which load each one relieves;
- compute the number of read replicas a peak needs, counting the writes every replica must apply;
- explain replication lag and the stale reads it causes;
- apply read-your-writes routing and measure what it costs the primary;
- recognise a write-heavy load that replicas cannot fix.

## 18.3 Core ideas: Replicas divide the reads and never the writes

*Do less work first.* Before adding machines, remove work: an index that turns a scan into a lookup ([Chapter 12](ch:12)), a cache in front of hot reads ([Chapter 14](ch:14)), a query that fetches only the columns it needs. These are cheap and often enough.

*Vertical scaling* ([Chapter 13](ch:13)) moves the database to a bigger machine. It needs no change to the application and keeps one copy of the data, which is why it comes first. It stops at the largest machine you can buy, and that machine is a single point of failure.

**Connection pool.** Each database connection costs memory and a process or thread on the server. Thousands of application workers each holding a connection can exhaust the server before any query runs. A connection pool keeps a bounded number of connections open and lends them to workers in turn.

**Read replica.** The primary takes every write and ships a log of changes to one or more replicas, which serve reads ([Chapter 19](ch:19) covers the log). A read replica is a copy of the database that serves reads and applies every write. Its load is therefore its share of the reads plus all of the writes. With 2,400 reads a second, 300 writes a second and 3 replicas, each replica carries 2,400 / 3 + 300 = 1,100 queries a second. In symbols, let R be the read rate, W the write rate, n the number of replicas and C_r the capacity of one replica. Each replica carries R / n + W, so the number needed is n ≥ R / (C_r − W). As W approaches C_r, the number of replicas needed grows without limit: replicas divide reads, never writes.

*Replication lag* ([Chapter 7](ch:7)) is the time between a write committing on the primary and appearing on a replica. It is usually under a second and grows under load. A parent who pays and then checks their balance on a replica may see the old balance and pay again.

**Read-your-writes.** Read-your-writes routing sends a user's reads to the primary for a short window after that user writes, so they always see their own change. It costs primary capacity, and it works only when the router can tell that the reader is the writer.

*Splitting the data.* When writes outgrow one primary, the data itself must be divided: by function (payments in one database, school records in another) or by key ([Chapter 21](ch:21), sharding).

Figure 18.1 shows the reads and writes that each replica carries at the peak, first with three replicas and then with two.

![Top: parents' payments, 300 writes a second, go to the primary, which copies all of them to each of three read replicas. Balance checks, 2,400 reads a second, are shared: 800 to each replica. Bottom, bars for one replica against its capacity of 1,200 queries a second: with 3 replicas it carries 800 reads and 300 writes, 1,100 together, and fits; with 2 replicas it carries 1,200 reads and 300 writes, 1,500, and is overloaded.](../images/ch18-figure-18-1.svg)

**Figure 18.1.** Database tier with three read replicas at the term-start peak. Losing one replica raises the reads on the other two but not the writes, which every replica already carries in full. Source: section 18.3.

With three replicas each carries 1,100 queries a second, under its 1,200 capacity. With two, each would carry 1,500: the 300 applied writes push them over, though the reads alone would just fit.

*Takeaway.* Remove work before adding machines, and remember that every replica applies every write, so replicas divide reads and never writes.

## 18.4 Worked example: Three replicas fit the peak, and 1,300 writes break every count

R = 2,400 reads a second, W = 300 writes a second, C_r = 1,200 a second. The formula gives n ≥ 2,400 / (1,200 − 300) = 2.67, so three replicas; add a fourth as a spare and for headroom. Table 18.1 shows the load at each count.

**Table 18.1.** Replica count against load on the primary and on each replica

| Replicas | Primary load | Each replica's load | Replica mean response (M/M/1) |
| --- | --- | --- | --- |
| 0 | 2,700/s | (none) | no replicas; the primary is overloaded |
| 2 | 300/s | 1,500/s | overloaded |
| 3 | 300/s | 1,100/s | 10.0 ms |
| 4 | 300/s | 900/s | 3.3 ms |

Now suppose payments rise to 1,300 a second. Every replica applies 1,300 writes a second, more than its capacity, before it serves one read. No number of replicas helps; the writes must be split.

Work from the peak load to a number of replicas:

1. *Formula.* n ≥ R / (C_r − W) = 2,400 / (1,200 − 300) = 2.67.
2. *Round.* Three replicas fit the peak; add a fourth as a spare.
3. *Writes.* At 1,300 writes a second every replica must apply 1,300, more than its 1,200 capacity.
4. *Result.* No number of replicas helps; the writes must be split.

*Try it with.* R = 3,000, W = 400 and C_r = 1,200. How many replicas does the formula give?

## 18.5 Trade-offs: Replicas buy read capacity and a standby, and cost freshness

- *Vertical first, replicas second.* A bigger machine is simplest. Replicas add capacity for reads and a standby for failover, at the price of lag. Add them when reads are the limit and a bigger machine no longer fits the budget.
- *Replicas are eventually consistent.* Decide, page by page, which reads may be a second old (a school's fee schedule) and which may not (a parent's balance just after paying). Route a read to the primary when it must be current.
- *Caching and replicas solve the same problem.* A cache is cheaper per read but staler and needs invalidation; replicas are fresher and keep full query power.
- *Writes need a different tool.* Batching, queueing ([Chapter 9](ch:9)) and sharding ([Chapter 21](ch:21)) reduce or divide writes; replicas do not.

## 18.6 Common mistakes: Five ways a replica tier fails at the peak

- *Sizing replicas on reads alone.* Symptom: two replicas that "just fit" the reads fall over. Fix: add the write rate to every replica's load.
- *Reading your own write from a replica.* Symptom: the parent sees the old balance and pays twice. Fix: route a writer's reads to the primary for a window.
- *No limit on connections.* Symptom: autoscaled application servers open more connections than the database can hold. Fix: pool them.
- *Ignoring lag until an incident.* Symptom: users report old data and nobody knows how old. Fix: monitor lag, and take a replica out of rotation when it falls too far behind.
- *Running the monthly report on the live store.* Symptom: the ministry's monthly fees report holds the primary for minutes, and parents' payments wait behind it. Fix: run reports on a read replica or a reporting copy, and accept that the report is as old as the copy's lag.

## 18.7 The lab: Size a replica tier, then catch a stale balance

*Goal.* Size a read-replica tier for the term-start peak, see why replicas cannot absorb a write-heavy load, then measure how often parents see an old balance after paying and what read-your-writes routing costs.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch18_database_scaling/fees_db_lab.py` in the companion repository. Part A uses the M/M/1 formula from [Chapter 2](ch:2) for mean response time; Part B simulates 20,000 parents paying and then checking their balance.

The load on each machine follows the formula in 18.3:

```python
def tier_load(replicas, read_rate=READ_RATE, write_rate=WRITE_RATE):
    """Queries per second on the primary and on each replica."""
    if replicas == 0:
        return read_rate + write_rate, None
    return write_rate, read_rate / replicas + write_rate  # replicas apply every write
```

Part B draws a replication lag and a think time for each parent. A read is stale if it reaches a replica before the payment does:

```python
    for _ in range(n):
        # time until the replica has the payment
        lag = 0.05 + rng.expovariate(1 / mean_lag_s)
        think = rng.expovariate(1 / mean_think_s)  # time until the parent checks
        same_session = rng.random() >= other_device_share
        if same_session and think < ryw_window_s:
            to_primary += 1  # primary always has the payment
        elif think < lag:
            stale += 1
```

*Steps.*

1. Run `python -m labs.ch18_database_scaling.fees_db_lab`.
2. In Part A, read the primary's load with no replicas. Is it overloaded?
3. Two replicas each take 1,200 reads a second, exactly their capacity. Why are they overloaded? How many replicas does the peak need?
4. Make payments the heavy part: add `--write-rate 1300`. What happens at every replica count, and what does that tell you about the next step?
5. In Part B, record the share of parents who see their old balance with every read on a replica, and with read-your-writes for 5 seconds. How many extra reads a second does the primary take?
6. Some parents pay on one phone and check on another: add `--other-device-share 0.3`. Why does read-your-writes no longer protect them?
7. Make the replicas slower to catch up: add `--mean-lag-s 3`. What happens to both stale shares?

*Results to expect.* Table 18.2 gives the results (from the lab, default seed).

**Table 18.2.** Lab results: replica sizing and stale balances

| Part | Result |
| --- | --- |
| A: 0 replicas | primary 2,700/s, overloaded |
| A: 2 replicas | 1,500/s each, overloaded |
| A: 3 / 4 replicas | 1,100/s each, 10.0 ms / 900/s each, 3.3 ms |
| A: `--write-rate 1300`, 4 replicas | 1,900/s each, overloaded at every count |
| B: all reads to replicas | 22.4% see their old balance |
| B: read-your-writes, 5 s | 0.0% stale; 81.3% of these reads to the primary (+244 reads/s) |
| B: `--other-device-share 0.3` | 6.8% stale |

Replicas fix the read peak with three machines, but only because writes are a small share; at 1,300 writes a second they cannot. Replicas also add a bug that did not exist with one database, and read-your-writes removes it for 244 extra primary reads a second, as long as the router can see who wrote.

*When your result differs.* Part A is exact arithmetic and must match. Part B is seeded, so a rerun must give the same stale share and a different seed shifts it a little. With `--write-rate 1300` the lab finds no number of replicas that works, because the writes alone fill each one.

*Limits of the lab.* The lab uses the M/M/1 formula for response time and a simple lag model. Real lag rises during long reports and bulk imports, which the lab does not simulate.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why two replicas are overloaded when the reads alone would fit.
- [ ] I can say why `--write-rate 1300` defeats any number of replicas.
- [ ] I can explain the 6.8% left over with a second phone.

## 18.8 Exercises: Recall the limits, size a tier, extend the lab

The answers are under Chapter 18 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why do read replicas not increase write capacity?
2. What is replication lag, and what does a parent see because of it?
3. Name five ways to scale a database, cheapest first.

*Apply*

4. A clinic platform peaks at 1,800 reads and 200 writes a second. One replica serves 1,000 queries a second. How many replicas does the peak need, and what does each carry?

*Extend the lab*

5. Put a cache ([Chapter 14](ch:14)) in front of balance checks that answers 60% of them. How many replicas does the peak need now, and what must read-your-writes also bypass?
6. Keep reads at 2,400 a second and raise writes: 300, 600, 900, 1,100, 1,200. How many replicas does each need, and at what mean response time?
7. Shorten the read-your-writes window to 1 second. What share of parents now see a stale balance, and how much primary load do you save?

*Diagnose*

8. A school-fees database is overloaded by 1,300 writes a second; each replica can do 1,200 queries a second. The team keeps adding replicas, and the load on each never falls below 1,300 queries a second. Explain why.

*Interview question*

9. "Design the database tier for a school-fees platform whose load rises tenfold in the first three days of each term. Reads outnumber writes eight to one. What do you do first, how do you size it, and what do you watch?"

*Write your own*

10. Choose a service that people mostly read from, such as exam results or savings balances. Estimate its peak reads and writes a second and what one server can handle. Compute the replicas needed and the load on each, then name one read that must go to the primary.

## 18.9 Design record: A scaling decision record for the school-fees platform

How many replicas, and which reads may use them? Table 18.3 (template in Appendix A) records both answers for the peak. The sum gives n = 2.67, so three replicas and one spare. The 22.4% of parents who would have seen an old balance decide the second answer: read from the primary for 5 s after paying. To reuse the table, measure your own reads, writes and capacity per replica, since those three numbers fix the count.

**Table 18.3.** Scaling decision record for the school-fees platform

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| First step | Indexes and a cache for fee schedules | Cheapest; removes reads before machines are added | Hit rate falls below what the peak needs |
| Read tier | 4 replicas (3 needed, 1 spare) | n = 2,400 / (1,200 - 300) = 2.67 (from the lab) | Writes pass 600 a second: 5 replicas needed |
| Connections | Pool with a fixed ceiling | App servers autoscale; the database cannot | The ceiling is reached at the peak |
| Balance after payment | Read from the primary for 5 s | 22.4% saw an old balance without it (from the lab) | Primary load passes its capacity |
| Lag alert | Page above 5 s; remove replica from rotation | Window must outlast the lag, or 1.9% still see stale data (from the lab, `--mean-lag-s 3`) | Lag trends upward |
| Writes above about 1,000 a second | Queue payments, then shard by school ([Chapter 21](ch:21)) | Replicas apply every write (from the lab) | Writes near a replica's capacity (assumption: 1,200 a second) |

## 18.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Managed database services create replicas with a click and report lag as a metric; read the metric before trusting a replica for any page. Replica lag is rarely constant: a long report or a bulk import on the primary can raise it for minutes. Pool sizes need care too: the total across all application servers, not the size per server, must stay under the database's limit.

*Review checklist.*

- Is the peak read rate and write rate known, with the date it was measured?
- Does the replica count include the writes each replica applies?
- Is replication lag monitored, with an alert and a limit for removing a replica?
- Does each page say whether it may read from a replica?
- Is there a read-your-writes rule, and does it cover a second device?
- Is the plan for writes above one machine written down?

*Failure stories.* Terry and colleagues named the guarantees (read-your-writes among them) that a reader loses when a store is replicated, and Kleppmann's book describes the stale-balance style of anomaly in the same terms. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* Douglas Terry et al., "Session Guarantees for Weakly Consistent Replicated Data", Parallel and Distributed Information Systems (PDIS), 1994. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

## 18.11 Summary: Remove work, then scale up, then replicate reads

- Remove work first (indexes, caching), then scale up, then add replicas.
- Every replica applies every write: size replicas as R / (C_r − W), and expect replicas to fail as writes approach a replica's capacity.
- Replication lag makes replicas eventually consistent; route a user's reads to the primary just after they write.
- When writes outgrow one primary, split the data ([Chapter 21](ch:21)).

Further reading: Douglas Terry et al., "Session Guarantees for Weakly Consistent Replicated Data", Parallel and Distributed Information Systems (PDIS), 1994, which named read-your-writes. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.
