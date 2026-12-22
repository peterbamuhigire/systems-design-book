---
title: "Tricky patterns in a mobile-money agent network"
description: "Four quiet failures can lose, repeat, stall or slow a money transaction. Fix a lost message, a stale worker, a growing queue and a slow tail, with a lab."
chapter: 44
part: 5
needs: [11, 26, 27]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 11](ch:11) (a failure can be retried or routed around), [Chapter 26](ch:26) (a queue holds messages until a worker takes them) and [Chapter 27](ch:27) (events tell other services that something happened). You will meet: outbox, fencing token, back-pressure, hedged request. Time: about 2 hours to read, 1 hour for the lab.*

![A mobile-money agent stands in a small wooden kiosk and counts banknotes while a customer waits at the counter. Two identical printed slips hang over the counter edge. One is torn off and the other is still coming out of the printer.](../images/ch44-opening.svg)

**Opening picture.** One payment, two identical slips. The agent is busy counting, so nobody has yet seen that the message went out twice.

## 44.1 The problem: Four quiet failures can lose, repeat, stall or slow a money transaction

Thousands of agents in shops take cash in and pay cash out for customers' mobile wallets. Each transaction is recorded in the ledger and announced to other systems: short message (SMS) receipts, agents' commissions, fraud checks. A settlement worker squares agents' accounts every half-minute. Notifications queue for an SMS gateway; balance lookups go to replicas.

Four things can go wrong in such a network without an error message: a crash between two writes, a worker that does not know it has lost its job, a queue that grows without limit, and the rare request that is tens of times slower than the rest. The question: how do we survive a crash between two writes, a lost lease, a growing queue and a slow request?

## 44.2 Learning goals: Fix a lost message, a stale worker, a growing queue and a slow tail

By the end of this chapter you will be able to:

- explain the dual-write problem and solve it with a transactional outbox;
- explain why leases are not enough and add fencing tokens;
- bound a queue and push back on producers;
- cut tail latency with hedged requests, and choose when to hedge;
- say which patterns need idempotent consumers.

## 44.3 Core ideas: Each pattern turns a silent failure into a bounded, visible one

**Outbox.** Saving a transaction and then publishing a message are two writes to two systems; a crash between them loses the message. Write the message into an outbox table in the same database transaction as the ledger row. A relay reads the outbox and publishes, marking rows as sent. The relay can crash after publishing and before marking, so messages arrive at least once: consumers must ignore repeats.

**Fencing token.** A lease says "you may settle until 10:02:00". A worker can check its lease, pause (a long garbage collection, a slow disk), and resume after the lease has passed to someone else, still believing it holds it. Each lease grant carries a number that only goes up; the store remembers the highest number it has seen and refuses writes with a lower one.

**Back-pressure.** If work arrives faster than it is done, an unbounded queue grows without limit, and so does the wait. A bounded queue refuses work when full, telling the producer to slow down or retry later. Waits stay bounded, and the overload becomes visible where it can be handled.

**Hedged request.** Most balance lookups take 10 ms; a few stall for hundreds of milliseconds. Sending the same read to a second replica if the first has not answered after about the 95th-percentile time, and taking the first reply, cuts the slow tail for a few percent more load. Only for reads, or requests that are safe to do twice.

Figure 44.1 puts each failure beside its pattern, with the lab's count before and after.

![Four rows, each with a failure on the left and its pattern on the right. Lost message: a service saves in the ledger and crashes before it publishes to the message bus, so the message is lost; 109 were never announced. An outbox row saved with the ledger row, and a relay that sends it, lose 0 and announce 107 twice. Stale worker: worker A wakes after its lease has passed to B and both write, so 1 period is settled twice. With fencing tokens the ledger has seen 2 and refuses A's 1, so 0 are. Overload: an unbounded queue fills and the longest wait is 13 seconds. A bounded queue refuses 12,000 for a later retry and the longest wait is 1 second. Slow reply: one lookup waits for a stalled replica and p99 is 509.2 ms. A hedged request asks a second replica after 30 ms and p99 is 39.2 ms, for 2.1% extra requests.](../images/ch44-figure-44-1.svg)

**Figure 44.1.** Each of four failures (lost message, stale worker, overload, slow reply) has its own pattern. The counts are from the lab. Source: section 44.3 and the lab in section 44.7.

*Takeaway.* Write the message with the data, let the store refuse stale lease holders, bound every queue, and hedge only reads that are safe to do twice.

## 44.4 Worked example: Hedging cuts the chance of a stall from 2% to 0.04%

If 2% of lookups stall and the rest take about 10 ms, the chance that a hedged request is slow is the chance that both copies stall, as Table 44.1 shows.

**Table 44.1.** Hedged requests against a stalled lookup

| Requests | Chance of a stall | p99 | Extra requests |
| --- | --- | --- | --- |
| One | 2% | a stalled request: hundreds of ms | none |
| Hedged after 30 ms | 2% × 2% = 0.04% | about 30 ms + a normal reply ≈ 40 ms | about 2%: those that pass 30 ms |

The lab measures p99 falling from 509 ms to 39 ms for 2.1% more requests.

*Steps to check the table.*

1. If 2% of lookups stall, one request has a 2% chance of being slow.
2. A hedged request is slow only if both copies stall: 2% × 2% = 0.04%.
3. Only the 2% that pass 30 ms send a second request, so the extra load is about 2%.

*Try it with.* 3% of lookups stall and the hedge is sent after 30 ms. What is the chance that both copies stall, and about how much extra load does hedging add?

## 44.5 Trade-offs: Each pattern trades a rare loss for a duplicate, a wait, a refusal or extra load

- *At least once.* The outbox never loses a message and sometimes sends one twice; consumers must deduplicate. Choose the outbox when losing an announcement costs more than sending one twice and consumers can deduplicate; choose at most once only when a repeat is harmful and a loss is not.
- *Lease length.* Longer leases survive longer pauses and delay takeover after a real crash; fencing makes the length a question of speed, not safety.
- *Refusing work.* Back-pressure moves the problem to the producer, which must be able to wait or retry. Choose a bound when a long queue is worse than a refused request; choose an unbounded queue only for work that can wait.
- *Hedging.* Too early adds load (38.1% more requests at 10 ms in the lab's extension); never hedge writes that are not idempotent.

## 44.6 Common mistakes: Four ways the patterns are applied wrongly

- *Publishing from inside the database transaction.* The message goes out, then the transaction rolls back, and customers hear of a cash-in that does not exist. Fix: write an outbox row in the transaction and let the relay publish it.
- *Trusting a lease check made before a pause.* The lease may have passed on by the time the write lands. Fix: a fencing token, checked by the store at the write.
- *Unbounded queues as a buffer for overload.* They turn overload into delay and, in the end, exhausted memory. Fix: set a bound from the longest wait you accept; at 1,000 messages a second, a bound of 1,000 means a wait of 1 second.
- *Hedging everything at the median.* Half of all requests are sent twice, and the extra load can make the stalls worse. Fix: hedge after the 95th percentile.

## 44.7 The lab: Crash a ledger, pause a worker, flood a queue and hedge a lookup

*Goal.* Record 10,000 cash-ins with and without an outbox while the process crashes; let a paused settlement worker lose its lease, with and without fencing; queue notifications faster than they are sent, with and without a bound; and hedge balance lookups.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch44_agent_patterns/patterns_lab.py` in the companion repository. Each part is a small simulation with a fixed seed.

The outbox and its relay:

```python
        if outbox:
            # one database transaction: the ledger row and the outbox row together
            if rng.random() < crash:
                continue  # crashed before commit: neither exists; the agent retries
            ledger.add(tx)
            outbox_rows.append(tx)
```

```python
    if outbox:
        # a relay reads the outbox and publishes; it may crash after publishing
        # and before marking the row sent, so it publishes that row again
        sent = 0
        while sent < len(outbox_rows):
            published.append(outbox_rows[sent])
            if rng.random() < crash:
                continue  # crashed before marking: the row is sent again
            sent += 1
```

*Steps.*

1. Run `python -m labs.ch44_agent_patterns.patterns_lab`.
2. In Part A, compare the cash-ins never announced and announced twice; then crash more often: `--crash 0.05`.
3. In Part B, compare the periods settled by both workers, with and without fencing.
4. In Part C, compare the queue and the longest wait with and without a bound; try `--bound 5000`.
5. In Part D, compare the latency percentiles and the extra load; try hedging earlier: `--hedge-ms 15`.

*Results to expect.* Table 44.2 gives the results (from the lab, default seeds).

**Table 44.2.** Lab results: outbox, fencing, bounded queues and hedging

| Run | Result |
| --- | --- |
| Part A | write then publish: 109 never announced; outbox: 0 never announced, 107 twice |
| `--crash 0.05` | 448 never announced; outbox 0, 471 twice |
| Part B | lease only: 8 batches, 1 period settled twice; fencing: 7 batches, 0 |
| Part C | unbounded: 12,000 queued, longest wait 13 s; bounded at 1,000: 12,000 refused, wait at most 1 s |
| `--bound 5000` | 4,000 queued, 8,000 refused, wait at most 5 s |
| Part D | one request: p99 509.2 ms, p99.9 770.4 ms; hedge after 30 ms: 39.2 and 46.0 ms, 2.1% extra |
| `--hedge-ms 15` | p99 24.1 ms, 6.6% extra |

*When your result differs.* The seed is fixed, so the counts in Table 44.2 must match exactly. If they differ, check `--crash`, `--bound` and `--hedge-ms` against their defaults for the main run; the latencies in Part D are generated, not measured on your machine.

*Limits of the lab.* Crashes, pauses and stalls are drawn at random in one process, and latencies are made up from a stated model. There is no real ledger, queue broker or clock skew, so the lab shows the pattern, not production numbers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say where the 107 duplicates come from.
- [ ] I can trace worker A's late write and why the store refuses it.
- [ ] I can predict the hedged p99 from the stall rate.

## 44.8 Exercises: Recall the patterns, count lost receipts, extend the lab

The answers are under Chapter 44 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the dual-write problem, and how does an outbox solve it?
2. Why is a lease not enough, and what does a fencing token add?
3. What do back-pressure and hedging each do to latency?

*Apply*

4. An agent's till posts 20,000 cash-ins a day, and the process crashes between the ledger write and the publish once in every 500. How many receipts are never sent with write-then-publish? With an outbox whose relay crashes after publishing once in every 500 messages, how many are never sent, and about how many are sent twice?

*Extend the lab*

5. Add a consumer that keeps the ids it has handled. How many receipts are sent twice at crash rates of 1% and 5%, with and without it?
6. Make worker A's pause 10, 25, 40 and 60 seconds. When is a period settled twice?
7. Hedge after 10, 20, 30, 50 and 100 ms. Compare p99 and extra load.
8. Bound the notification queue at 1,000 and at 5,000. How many messages push back on the producers, and what is the longest wait?

*Diagnose*

9. A team gives each settlement run a 30-second lease and says two workers can now never settle the same period. Find the error.

*Interview question*

10. "Design the transaction pipeline for a mobile-money agent network so that no transaction is lost or applied twice, settlement never runs twice, and overload is handled gracefully."

*Write your own*

11. Describe a two-step job at work that can be interrupted between the steps, such as recording a sale and sending the receipt. With your own volume and interruption rate, count the receipts lost without an outbox and repeated with one. Say how a repeat is recognised.

## 44.9 Design record: A failure-mode table for the agent network

Table 44.3 is a failure-mode table: one row for each thing that breaks, not one for each choice. Read the third column for what the pattern still leaves behind, such as the 107 announcements the outbox sends twice; someone has to handle those. Appendix A has a blank one.

**Table 44.3.** Failure-mode table for the agent network

| Failure | Pattern | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Crash between the ledger write and the publish | Transactional outbox | Write-then-publish left 109 cash-ins never announced; the outbox left 0 and sent 107 twice, so consumers must deduplicate (from the lab, default seed) | A consumer cannot ignore a repeated transaction id |
| A paused settlement worker still believes it holds its lease | Lease with a fencing token | The lease alone settled one period twice; fencing settled none twice and wrote 7 batches instead of 8; pauses of 10 s and 25 s were harmless (from the lab and `solutions/ch44_agent_patterns/extensions.py`) | The store cannot compare tokens at the write |
| Notifications arrive faster than the gateway sends | Bounded queue with back-pressure | Unbounded: 12,000 queued and a 13 s wait; bounded at 1,000: 12,000 refused and a wait of at most 1 s (from the lab) | Producers cannot wait or retry |
| A few lookups stall for hundreds of milliseconds | Hedge reads after about the 95th percentile | p99 fell from 509.2 ms to 39.2 ms for 2.1% extra requests; hedging at 10 ms cost 38.1% extra (from the lab and the extensions) | The stall rate changes, or a request is not safe to repeat |

To write one for your own system, follow one transaction from start to finish and stop it after each write in turn. Each stop that leaves two systems disagreeing is a row. Put your own crash rate and daily volume into the third column.

## 44.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Run the relay as its own small service: poll the outbox in order, publish, mark rows sent, and archive old rows so the table stays small. Alert on the age of the oldest unsent row. Consumers keep a table of handled transaction ids and expire it after longer than any message can be delayed. Use a store whose writes can check a version number, such as a lock service's counter, to make fencing real. Give each queue a depth limit and show producers a clear "busy, retry later" reply. Cap hedged requests as a share of traffic per client, and hedge only reads.

*Review checklist.*

- Is every message about a change written in the same transaction as the change?
- Does every consumer ignore a transaction id it has already handled?
- Does the store, not the worker, refuse a write with an old fencing token?
- Is every queue bounded, with a reply that tells producers to wait?
- Do producers retry with delay and a limit?
- Are hedged requests limited to reads that are safe to repeat?
- Is the oldest outbox row's age on a dashboard with an alert?

*Failure stories.* In 2016 Martin Kleppmann analysed a lease-based lock. In his example a client pauses for a long garbage collection, then writes to storage after its lease has passed to another client; his fix is the fencing token. His account is an analysis of a design, not an incident report. Source: Martin Kleppmann, "How to do distributed locking", 2016, details checked in December 2026; no numbers are taken from it. Jeffrey Dean and Luiz André Barroso described hedged requests as a way to cut tail latency in large services. Source: "The Tail at Scale", Communications of the ACM 56(2), 2013, details checked in December 2026; no numbers are taken from it.

*Last checked.* December 2026. The details of the cited articles were checked, but they were not read again in full; check them before quoting a figure or a date.

## 44.11 Summary: Write the message with the data, let the store judge leases, bound queues and hedge reads

- Outbox: one transaction for the data and the message; consumers deduplicate.
- Fencing tokens: the store, not the worker, decides whose lease is current.
- Back-pressure: bound queues and push back.
- Hedging: a second read after the 95th percentile; reads only.

Further reading: Chris Richardson, *Microservices Patterns*, Manning, 2018, on the transactional outbox. Martin Kleppmann, "How to do distributed locking", 2016 (fencing tokens). Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", Communications of the ACM 56(2), 2013 (hedged requests).
