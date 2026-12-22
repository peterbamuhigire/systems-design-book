---
title: "A distributed log for mobile-money transaction events"
description: "Many readers need the same events, in order, and again after a fix. Describe a log, choose a key and survive a crash, then test it in a lab."
chapter: 34
part: 4
needs: [19, 21, 26, 27]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 19](ch:19) (a partition is replicated on several brokers), [Chapter 21](ch:21) (a key decides which shard holds a record), [Chapter 26](ch:26) (a queue deletes a message once it is consumed) and [Chapter 27](ch:27) (an event log keeps events and can replay them). You will meet: partitioned log, partition, offset, retention, consumer group, rebalance, hot key. Time: about 1.5 hours to read, 1 hour for the lab.*

![A long desk holds six open ledgers in a row. Three clerks behind it read at different places: one at the first ledger, one at the third and one at the fifth. At the right end a woman sets down the newest ledger, which has an orange cover.](../images/ch34-opening.svg)

**Opening picture.** Each ledger stands for a batch of money events. New ones join only at the end, and every reader keeps a separate place.

## 34.1 The problem: Many readers need the same events, in order, and again after a fix

A mobile-money platform records every deposit, withdrawal and transfer as an event. Many systems read those events: fraud checks, customers' statements, agents' commissions, the regulator's reports. Each reads at its own pace, and some need to read last week's events again after a bug fix. None may miss an event or see one account's events out of order: a withdrawal before the deposit that funded it looks like fraud.

A message queue ([Chapter 26](ch:26)) deletes a message once it is consumed, so a second reader or a replay is impossible. The platform needs a log: an append-only, ordered record that many readers can read, and read again. This chapter designs the inside of one, split into partitions so that it scales. The question: how do we keep order, survive a crash and spread load across partitions?

## 34.2 Learning goals: Describe a log, choose a key and survive a crash

By the end of this chapter you will be able to:

- describe a log's partitions, offsets and retention;
- choose a partition key that keeps the order that matters, and see the cost of a hot key;
- explain how a consumer group shares partitions, and what happens when a member dies;
- say whether committing an offset before or after processing gives at-least-once or at-most-once delivery;
- make a consumer idempotent, so that repeated events do no harm.

## 34.3 Core ideas: Partitions spread load, keys keep order and commit time decides what a crash costs

**Partitioned log.** A partitioned log is an append-only list of events, split into partitions, that many consumers can read and read again. Producers append events; consumers do not remove them.

**Offset.** An offset is an event's position in its partition. Each consumer remembers the offset it has processed up to and reads on from there.

**Retention.** Retention is how long the log keeps events (a week, say), so any consumer can start again from an earlier offset.

**Partition.** A partition is one ordered slice of the log, held on one broker and replicated as in [Chapter 19](ch:19). One list on one machine cannot take all the traffic, so the log is split into partitions on different brokers. A producer picks the partition by hashing the event's key, here the account. All of one account's events land in one partition, in order; events in different partitions have no order between them, and do not need one.

**Hot key.** A hot key is a key that carries a large share of the traffic. A super agent that makes a fifth of all transactions sends a fifth of all events to one partition, however many partitions there are. Splitting a hot key (by till, say) spreads it, at the price of the order across its parts.

**Consumer group.** A consumer group is a set of consumers that share the partitions of a log. Each partition is read by exactly one member of a group, so a group of three reading six partitions gives each member two. A group cannot use more members than there are partitions. Different groups (fraud, statements) read the same log independently, each with its own offsets.

**Rebalance.** A rebalance is the group's reassignment of partitions when a member joins or dies. The dead member's partitions go to the survivors, who carry on from the last committed offsets.

*When to commit decides what a crash costs.* Committing after processing means a crash between the two repeats the batch: at-least-once. Committing before processing means a crash between the two skips the batch: at-most-once. Payments need at-least-once delivery plus an idempotent consumer, for example one that applies an event only if its per-account sequence number is higher than the last one it applied. That gives exactly-once effects.

This is drawn in Figure 34.1.

![Left: one super agent and 500 other accounts send events, and a hash of the account picks the partition. The super agent's events all go to partition p2. Middle: six bars, one per partition, drawn to scale: p0 2,961, p1 2,606, p2 6,688, p3 2,825, p4 2,557, p5 2,363 events. In p2 a hatched part of 3,903 events is the super agent's, and the bar is 2.01 times the average. Right: three consumers read two partitions each: c1 reads p0 and p1, 5,567 events; c2 reads p2 and p3, 9,513 events; c3 reads p4 and p5, 4,920 events. A note under the bars says that if c2 dies before it commits, the last 100 events are read again.](../images/ch34-figure-34-1.svg)

**Figure 34.1.** All of one account's events land in one partition, so one consumer works hardest. If a consumer dies before it commits, its last batch is read again. Source: section 34.3.

c2 owns the hot partition, so it does the most work; if c2 dies after processing a batch but before committing it, a survivor reads that batch again.

*Takeaway.* Key by account to keep each account's events in order, and commit after processing with an idempotent consumer so a crash repeats work but never loses it.

## 34.4 Worked example: A super agent doubles one partition's load, and a crash repeats 100 events

20,000 transactions a day go into 6 partitions, keyed by account. One super agent makes 20% of them, 4,000, and they all land in its partition. The other 16,000 spread over all six, about 2,667 each. So the super agent's partition holds about 2,667 + 4,000 = 6,667, twice the average of 3,333. A group of three consumers, two partitions each, waits on whichever member owns that partition.

Now member c2 reads a batch of 100 events from partition 2, processes them, and dies before committing. Partition 2 goes to a survivor, which reads from the last committed offset: the same 100 events, processed a second time. A balance service that adds every event it sees now counts 100 transactions twice; one that skips any sequence number it has already applied does not.

*Steps to check the load and the repeat.*

1. The average is 20,000 / 6 = 3,333 events a partition.
2. The hot partition holds its own share of 2,667 plus the agent's 4,000, which is 6,667, twice the average.
3. On a crash the survivor restarts at the last committed offset, so the uncommitted 100 events run again.

*Try it with.* 30,000 transactions go into 6 partitions and the super agent makes 30% of them. How many events does the hot partition hold, and how many times the average is that?

## 34.5 Trade-offs: More partitions spread load but never split a hot key

- *More partitions against fewer.* More partitions allow more consumers and spread load; each one costs files, memory and rebalancing time, and none of them splits a hot key. Choose this when you need more consumers working in parallel and no single key dominates.
- *Per-key order against global order.* Keep the order that the business needs (per account) and no more; a global order means one partition.
- *Commit often against commit rarely.* Frequent commits mean fewer repeats after a crash, and more writes. Choose this when repeats are costly to undo; commit rarely when consumers are idempotent and writes are the bottleneck.
- *Retention against cost.* Keeping a month of events allows a month of replay, on disks someone pays for.
- *Rebalancing.* Recomputing every assignment moves partitions that did not need to move; sticky assignment moves only the dead member's.

## 34.6 Common mistakes: Four ways a log loses, repeats or reorders events

- *Expecting order across partitions.* Only events with the same key are ordered. Fix: key by what must stay in order.
- *Committing before processing a payment.* A crash loses it silently. Fix: commit after processing.
- *Assuming no duplicates.* At-least-once delivery repeats events. Fix: make consumers idempotent.
- *Adding consumers to fix a hot partition.* One partition is read by one member; extra members sit idle. Fix: split the hot key.

## 34.7 The lab: Write the log, crash a member and compare commit policies

*Goal.* Write 20,000 transactions from 500 accounts and one super agent to a partitioned log, crash one member of a consumer group mid-batch, and count missing, repeated and out-of-order events with each commit policy. Then see how much a bigger group helps.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch34_distributed_log/momo_log_lab.py` in the companion repository. The log is simulated in one process: each partition is a list, and consumers take turns reading batches of 100. The transactions are random with a fixed seed.

The producer hashes the account to pick a partition, and the partition returns the event's offset:

```python
def partition_for(key, partitions):
    return int.from_bytes(hashlib.md5(key.encode()).digest()[:4], "big") % partitions

class Log:
    def __init__(self, partitions):
        self.parts = [[] for _ in range(partitions)]

    def append(self, key, value):
        p = partition_for(key, len(self.parts))
        self.parts[p].append((key, value))
        return p, len(self.parts[p]) - 1                 # (partition, offset)
```

A consumer processes a batch and commits its offset, in one order or the other; `dies` marks the batch during which the member crashes:

```python
                if commit == "before":
                    committed[p] += len(events)
                    if dies:
                        break
                    processed += [(k, s, g) for k, (s, g) in events]
                else:
                    processed += [(k, s, g) for k, (s, g) in events]
                    if dies:
                        break
                    committed[p] += len(events)
```

*Steps.*

1. Run `python -m labs.ch34_distributed_log.momo_log_lab`.
2. In Part A, record the events per partition and find the hot one.
3. Try twice as many partitions: `--partitions 12`. Does the hot partition shrink?
4. In Part B, record events processed, missing and repeated, and the order breaks.
5. Commit before processing: `--commit before`.
6. In Part C, compare the busiest member's load as the group grows.

*Results to expect.* Table 34.1 gives the results (from the lab, default seeds).

**Table 34.1.** Lab results: partitions, a crash and a consumer group

| Run | Result |
| --- | --- |
| Part A | 2,961, 2,606, 6,688, 2,825, 2,557, 2,363 events; partition 2 holds 2.01 times the average |
| `--partitions 12` | the super agent's partition holds 5,207; 3.12 times the average |
| Part B, commit after | 20,100 processed; 0 missing; 100 twice; account order broken 63 times; global order 89 |
| `--commit before` | 19,900 processed; 100 missing; 0 twice; account order broken 0 times |
| Part C | busiest member: 20,000 (1 consumer), 12,255 (2), 9,513 (3), 6,688 (6), 6,688 (8, with 2 idle) |

Global order breaks in every run, and that is expected; account order breaks only where a batch was replayed. No group size brings the busiest member below the hot partition's 6,688 events.

*When your result differs.* The seeds are fixed, so the counts must match Table 34.1 exactly. If they differ, check that `--partitions`, `--consumers` and `--commit` are at their defaults (6, 3 and `after`) and that the file is unchanged.

*Limits of the lab.* The log is a list in one process. There are no brokers, no network, no replication and no real clock; the crash is a scripted stop of one member at a chosen point, so real failures can be messier.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which commit policy loses events and which repeats them.
- [ ] I can explain why 8 consumers do no better than 6.
- [ ] I can describe a consumer that turns the 100 repeats into no harm.

## 34.8 Exercises: Recall the pieces, size a hot partition, extend the lab

The answers are under Chapter 34 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What are a partition and an offset, and what does a consumer commit?
2. What order does a partitioned log keep, and what order does it not?
3. How does a consumer group divide the work, and how do two groups read the same log?

*Apply*

4. A log has 5 partitions and takes 30,000 events a day. One key makes 30% of them and the rest spread evenly over all 5 partitions. How many events does the hot key's partition hold, and how many times the average is that?

*Extend the lab*

5. Make the consumer idempotent: apply an event only if its account sequence number is above the last one applied. Count repeats, account order breaks and missing events.
6. Key the super agent's transactions by till (8 tills) instead of by agent. How even are the partitions now, and what order is lost?
7. With 12 partitions and 6 consumers, kill one consumer. How many partitions move under range assignment, and under a sticky assignment that moves only the dead member's?

*Diagnose*

8. A team keys the log by transaction ID so that load spreads evenly over the partitions, then builds statements from it. Statements show an account's entries out of order. Find the error.

*Interview question*

9. "Design the event pipeline for a mobile-money platform, so that fraud, statements and commissions can each read every transaction, in order per account, without losing any, and replay a day after a bug."

*Write your own*

10. Choose records that arrive all day where you live or work, such as milk deliveries, clinic visits or shop sales. Say whose records must stay in order, choose the key, and place 20 records in three partitions. How does the busiest partition compare with the average?

## 34.9 Design record: A log design record for the transaction events

The artefact here is a one-page design document (template in Appendix A). Table 34.2 fills one from the lab results and the answer-key extensions.

**Table 34.2.** Log design record for the transaction events

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Partition key | The account | Keeps each account's events in order; the super agent's partition holds 2.01 times the average with 6 partitions and 3.12 times with 12 (from the lab, default seeds) | A reader needs one order across all accounts |
| Hot key | Split the super agent by till | The largest partition falls to 1.22 times the average, and order is kept only per till (from `solutions/ch34_distributed_log/extensions.py`) | Another key grows hot |
| Commit policy | After processing | 100 events processed twice and none missing; committing before processing misses 100 and repeats none (from the lab) | Events are safe to lose |
| Consumer | Idempotent by account sequence number | Repeats fall from 100 to 0 and account-order breaks from 63 to 0, with none missing (from the extensions) | The sequence number cannot be trusted |
| Group size | Six consumers for six partitions | The busiest member holds 6,688 events with 6 and with 8 consumers; two of the 8 sit idle (from the lab) | The hot key is split |
| Rebalance | Sticky assignment | Moves only the dead member's 2 partitions, against 3 to 8 when recomputing (from the extensions) | The group is small enough that a pause does not matter |

Now do the same for your own system.

## 34.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Replicate every partition to three brokers and acknowledge a write once a majority has it ([Chapter 19](ch:19)). Watch consumer lag, the gap between the newest offset and a group's committed offset, for every group. Choose the partition count for the peak parallelism you expect, since adding partitions later changes which partition a key maps to. Keep retention longer than the slowest consumer's worst outage. Store a per-account sequence number in each event so that consumers can be idempotent.

*Review checklist.*

- Is the partition key the thing whose order matters?
- Is there a plan for the hottest key?
- Do consumers commit after processing?
- Is every consumer idempotent, and is that tested by replaying a batch?
- Are there at least as many partitions as consumers you will run?
- Is consumer lag alerted on for every group?
- Is retention longer than the longest outage a consumer can have?
- Does a rebalance avoid moving partitions that did not need to move?

*Failure stories.* Early Kafka consumer groups stopped every member during a rebalance, so a single restart paused the whole group. The Kafka project later added incremental, cooperative rebalancing, so that only the partitions that must move are paused. Source: KIP-429, "Kafka Consumer Incremental Rebalance Protocol", Apache Kafka, 2019, details checked in December 2026.

*Further reading.* Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 11 on stream processing; Jay Kreps, "The Log", LinkedIn Engineering, 2013.

## 34.11 Summary: Commit after processing, keep consumers idempotent and watch the hot key

- A log keeps events in order within each partition; consumers keep their own offsets and can replay.
- The partition key decides what stays in order and where load lands; a hot key stays hot.
- A consumer group gives each partition to one member; more members than partitions sit idle.
- Commit after processing and make consumers idempotent: at-least-once delivery with exactly-once effects.

Further reading: Jay Kreps, Neha Narkhede and Jun Rao, "Kafka: a Distributed Messaging System for Log Processing", NetDB workshop, 2011. Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction", LinkedIn Engineering, 16 December 2013. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 11.
