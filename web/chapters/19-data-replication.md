---
title: "Data replication"
description: "A receipt was printed, and the branch server burned. Count what each acknowledgement mode can lose, then test it in a lab you run yourself."
chapter: 19
part: 2
needs: [3, 4, 18]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 3](ch:3) (a system that stays up may serve old data), [Chapter 4](ch:4) (a committed transaction must survive a crash) and [Chapter 18](ch:18) (a replica applies the primary's log). You will meet: replication, leader, follower, asynchronous replication, synchronous replication, semi-synchronous replication, failover, split brain, fencing, multi-leader replication, leaderless replication. Time: about 1.5 hours to read, 1 hour for the lab.*

![At the window of a small branch office a teller, with an open ledger beside her, hands a receipt to a member on the veranda. On the road in front a courier in a helmet rides away with a closed orange ledger strapped behind him.](../images/ch19-opening.svg)

**Opening picture.** The member gets a receipt now, but the first copy of the ledger is only leaving. If the branch burns first, what proves the deposit?

## 19.1 The problem: A receipt was printed, and the branch server burned

A savings and credit cooperative takes deposits and withdrawals at its branches. Each branch runs its own database so tellers keep working when the line to head office drops. The ledger must survive the loss of the branch server: a member who was handed a receipt must find that deposit in the books tomorrow.

So the branch copies its ledger to head office and to a second site. The branch can tell the teller "done" as soon as it has written the deposit, or only once a copy exists somewhere else. The first is fast and can lose money that a member was told is safe. The second is slow and can stop the branch. The question: how many acknowledged deposits can a crash lose under each mode?

## 19.2 Learning goals: Count what each acknowledgement mode can lose

By the end of this chapter you will be able to:

- describe leader-follower replication through an ordered log;
- compare asynchronous, semi-synchronous and synchronous acknowledgement in latency, durability and availability;
- explain failover, why it promotes the most up-to-date follower, and what split brain is;
- name multi-leader and leaderless replication and the conflicts they bring;
- measure acknowledged-but-lost transactions in a crash.

## 19.3 Core ideas: The later the acknowledgement, the less a crash can lose

**Replication.** Replication keeps copies of the same data on several machines, so that losing one machine does not lose the data and reads can be spread.

**Leader.** One node, the leader, accepts writes. It appends each change to a log and ships the log, in order, to the followers.

**Follower.** A follower applies the log in order. Because entries arrive in order, each follower holds a prefix of the leader's log: everything up to some point, nothing after.

The leader must tell the client when a write is done. There are three ways:

**Asynchronous replication.** The leader acknowledges once it has written the entry. It is fast; anything not yet shipped is lost if the leader dies.

**Synchronous replication.** The leader acknowledges once every follower confirms. Nothing acknowledged is lost, but every write waits for the slowest follower, and if one follower is unreachable, writes stop.

**Semi-synchronous replication.** The leader acknowledges once at least one follower confirms. Nothing acknowledged is lost provided failover picks the right follower, and one slow or dead follower does not stop writes.

**Failover.** When the leader dies, a follower is promoted. Choose the one with the longest log: since every follower holds a prefix, the longest prefix contains every entry any follower has, including every semi-synchronously acknowledged one. Clients must then be pointed at the new leader.

**Split brain.** If the old leader was only cut off, not dead, it may come back still believing it leads, and two ledgers diverge. That is split brain.

**Fencing.** Fencing prevents split brain: each leader gets a rising term number, and storage or clients refuse writes carrying an old term. Consensus protocols such as Raft (see further reading) make election and fencing rigorous.

**Multi-leader replication.** Each site accepts writes and exchanges them with the others. It suits branches that must work offline but creates conflicts: two branches change the same account.

**Leaderless replication.** The client writes to several nodes and reads from several, using quorums ([Chapter 7](ch:7)). Both this and multi-leader replication accept conflicts in return for availability.

*Catch-up.* A follower that was down resumes from the last log position it applied. The leader must keep the log at least that long, or the follower needs a full copy.

Figure 19.1 follows one deposit through time and marks the moment at which each mode answers the teller.

![Time runs left to right. A teller sends a deposit to the branch leader, which copies it to two followers, head office and the second site. Async answers the teller as soon as the leader has written, after 2.0 ms; when the leader crashes, 11 acknowledged deposits are lost. Semi-sync waits for the first follower, 266.5 ms, and loses 0. Sync waits for both followers, 561.1 ms, loses 0, and stops if either site is down.](../images/ch19-figure-19-1.svg)

**Figure 19.1.** A branch leader and two followers: where each mode acknowledges. Each dashed arrow up to the teller is the moment the deposit is reported as done. Source: sections 19.3 and 19.4.

*Takeaway.* Acknowledge only after a follower has the write, because a leader acknowledged alone can lose every deposit it confirmed when it crashes.

## 19.4 Worked example: About eight deposits are in flight, and async loses them

At 50 deposits a second, an entry takes about 0.15 seconds on average to reach head office once queueing on the link is counted. So under async roughly 50 × 0.15 = 8 deposits are in flight at any moment: written at the branch, acknowledged to tellers, not yet at a follower. A crash loses about that many. The lab measures 11. Other random delays give other counts: over 200 seeds the loss ran from 1 to 22, with a mean of 7.4. Table 19.1 shows the three modes.

**Table 19.1.** Acknowledgement time and loss by replication mode

| Mode | Ack p50 | Ack p99 | Acknowledged, then lost in the crash | If the second site is down |
| --- | --- | --- | --- | --- |
| Async | 2.0 ms | 2.0 ms | 11 | keeps going, 12 lost |
| Semi-sync | 266.5 ms | 454.7 ms | 0 | keeps going, 0 lost |
| Sync | 561.1 ms | 963.3 ms | 0 | stops: no deposit acknowledged |

The loss follows from what is still on the link when the leader dies:

1. *In flight.* At 50 deposits a second with a 0.15 s delay, 50 × 0.15 ≈ 8 deposits are written but not yet at a follower.
2. *Async.* A crash loses about that many; the lab counts 11.
3. *Semi-sync.* The leader waits for the nearest follower, so the follower with the longest log holds every acknowledged deposit.
4. *Sync.* The leader waits for all followers and loses nothing, but one down link stops the branch.

*Try it with.* The rate rises to 200 deposits a second with the same delay. About how many deposits are in flight under async?

## 19.5 Trade-offs: Durability costs a round trip, and failover is the risky moment

- *Durability costs a round trip.* Semi-sync adds one round trip to the nearest follower to every write; sync adds one to the slowest. Accept async only when speed matters more than the last few deposits.
- *Sync needs more followers, not fewer.* Waiting for all of two followers makes either one able to stop the branch. Wait for a majority instead, once you can afford three or more followers.
- *Place the semi-sync follower close.* A nearby site keeps the added latency small; ship to distant sites asynchronously.
- *Failover is the risky moment.* Automatic failover recovers fast but can promote the wrong node or cause split brain; manual failover is slow but deliberate. Either way, fence the old leader.

## 19.6 Common mistakes: Four ways replication loses a member's deposit

- *Calling async replication a backup.* Symptom: a deleted record vanishes from every copy within a second. Fix: keep separate, older copies as well ([Chapter 20](ch:20)).
- *Promoting whichever follower answers first.* Symptom: acknowledged deposits missing after failover. Fix: promote the one with the longest log.
- *Synchronous replication to every follower.* Symptom: one slow link stalls every write. Fix: semi-sync, or a majority of three.
- *No fencing.* Symptom: an old leader that returns writes into a ledger that has moved on. Fix: term numbers that storage checks.

## 19.7 The lab: Crash a branch leader under three acknowledgement modes

*Goal.* Replicate a branch ledger to two followers, crash the leader after 30 seconds, promote the most up-to-date follower, and count acknowledged deposits that are gone, under async, semi-sync and sync. Then take a follower down and see which modes keep the branch open.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch19_data_replication/sacco_log_lab.py` in the companion repository. Network delays are a fixed floor plus random jitter, and each link delivers entries in order.

For each deposit, the leader commits, ships the entry to each reachable follower, and acknowledges according to the mode:

```python
        commit = t + LOCAL_COMMIT
        arrivals = {}
        for f in names:
            if f in down:
                continue
            a = max(last_arrival[f], commit + delay(f)) + FOLLOWER_WRITE
            last_arrival[f] = a
            arrivals[f] = a
        acks = sorted(a + delay(f) for f, a in arrivals.items())  # reply travels back
        need = {"async": 0, "semi-sync": 1, "sync": len(names)}[mode]
        if need == 0:
            ack = commit
        elif len(acks) >= need:
            ack = acks[need - 1]
        else:
            ack = None                           # cannot be acknowledged: teller waits
```

At the crash, the follower holding the longest prefix is promoted, and any acknowledged entry beyond that prefix is lost:

```python
    acked = [e for e in log if e[3] is not None and e[3] <= crash_at]
    # Promote the follower holding the longest prefix of the log at the crash.
    held = {f: sum(1 for e in log if f in e[2] and e[2][f] <= crash_at)
            for f in names if f not in down}
    promoted = promote or (max(held, key=held.get) if held else None)
    kept = held.get(promoted, 0)
    lost = [e for e in acked if e[0] >= kept]
```

*Steps.*

1. Run `python -m labs.ch19_data_replication.sacco_log_lab`.
2. Record each mode's acknowledgement p50 and p99, and how many acknowledged deposits are lost.
3. Semi-sync and sync show deposits still "waiting" at the crash. What should the teller's application do about them?
4. Take the second site down: add `--down "second site"`. Which modes keep taking deposits, and which lose any?
5. Take head office down instead: `--down "head office"`. What happens to semi-sync's latency, and to async's loss?
6. Quadruple the load: `--rate 200`. How does async's loss change?

*Results to expect.* Table 19.2 gives the results (from the lab, default seed).

**Table 19.2.** Lab results: crash and outage runs for the three modes

| Run | Async lost | Semi-sync ack p50 | Sync |
| --- | --- | --- | --- |
| Default | 11 | 266.5 ms, 0 lost | p50 561.1 ms, 0 lost |
| `--down "second site"` | 12 | 267.5 ms, 0 lost | 0 deposits acknowledged |
| `--down "head office"` | 21 | 549.6 ms, 0 lost | 0 deposits acknowledged |
| `--rate 200` | 53 | 323.0 ms, 0 lost | p50 690.4 ms, 0 lost |

Async is the fastest and the only mode that loses money a member was told is safe. Sync loses nothing and closes the branch when one link fails. Semi-sync also loses nothing, and it keeps the branch open when one follower is down. Its price is a round trip to the nearest follower that is up.

At 200 deposits a second the simple sum gives 200 × 0.15 = 30, but async loses 53. Each link delivers in order, so one late entry holds up all those behind it, and at a higher rate there are more of them. The delay itself grows with the load.

*When your result differs.* Delays are seeded, so counts must match a rerun. The async loss is 11 with the default seed. Sync and semi-sync must lose nothing.

*Limits of the lab.* The lab has one leader, two followers and links with a fixed floor plus jitter. It does not model disk flush time, split brain or a failover tool that chooses wrongly.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the longest-log follower holds every semi-sync acknowledged deposit.
- [ ] I can say what the teller's application does with a deposit whose outcome is unknown.
- [ ] I can explain why sync with one follower down acknowledges nothing.

## 19.8 Exercises: Recall the modes, count the loss, extend the lab

The answers are under Chapter 19 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between asynchronous and synchronous acknowledgement, in latency and in what a crash loses?
2. Why does failover promote the follower with the longest log?
3. What is split brain, and how does fencing prevent it?

*Apply*

4. A branch takes 80 deposits a second and an entry takes 0.15 seconds to reach the follower. About how many acknowledged deposits does an async crash put at risk? What if the link slows to 0.5 seconds?

*Extend the lab*

5. Run async at 25, 50, 100 and 200 deposits a second. How does the loss grow, and what does it depend on?
6. Use the `promote` argument of `run()` to promote each follower in turn, under async and semi-sync. What does choosing the wrong follower cost?
7. Crash the leader at 10, 30 and 50 seconds. Does a longer run lose more?

*Diagnose*

8. A team says: "We use semi-synchronous replication, so a failover can never lose an acknowledged deposit." After a crash, one deposit is missing. Find the flaw.

*Interview question*

9. "A savings cooperative has 40 branches on unreliable links. Members must never lose an acknowledged deposit, and tellers must keep working when head office is unreachable. Design the replication."

*Write your own*

10. Name a record that must never vanish once somebody is told it is saved, such as a fee receipt or a vaccination entry. Estimate the entries a second at the busiest time and the delay to a second copy. Compute what an async crash would lose, then choose a mode.

## 19.9 Design record: A replication decision record for a branch ledger

A teller says "saved" only when the promise can be kept, and this record fixes when that is. Table 19.3 (template in Appendix A) picks semi-synchronous: it lost no acknowledged deposit, against 11 for async, and cost 549.6 ms at p50 when only the second site answered. The second site is not the nearest copy. With head office answering too, the lab's p50 was 266.5 ms; the record pays more because head office is only a reporting copy here. If your nearest copy can hold the ledger, put it in the first row with the delay you measure to it. Then decide what staff do when that copy cannot be reached.

**Table 19.3.** Replication decision record for a branch ledger

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Acknowledgement to the second site | Semi-synchronous | 0 acknowledged deposits lost; 549.6 ms p50 when only the second site answers (from the lab) | Deposits per second pass what that latency allows (assumption) |
| Head office | Asynchronous | Reporting copy; its outage must not close the branch | Head office becomes the legal ledger of record |
| Second site down | Fall back to async with provisional receipts | Sync acknowledged nothing in that run (from the lab) | The business refuses provisional receipts |
| Failover choice | Longest log, behind a fencing term | A shorter log lost acknowledged deposits (exercise 6) | Failover is automated |
| Unknown outcome | Retry with the same idempotency key | A deposit waiting at the crash may or may not exist | Keys are not stored for long enough |
| Reconciliation | Daily, branch against head office | Async copies lag by about 0.15 s (assumption) | Branch count or volume doubles |

## 19.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Last checked.* December 2026. Mode names and defaults differ by database version; those given here were written from memory of the product documentation, so check yours.

*Production realities.* Databases name the modes differently, and a setting called "synchronous" often waits for one follower, not all. Read what your version does. Failover tools must be tested by failing the leader on purpose, not only by reading their settings. A replica is also not a backup: it copies mistakes at once.

*Review checklist.*

- Is the acknowledgement mode written down for every follower?
- Do we know how many acknowledged writes a leader crash can lose?
- Does failover promote the follower with the longest log?
- Is the old leader fenced, so that it cannot write when it returns?
- Do clients retry with an idempotency key?
- Was a failover rehearsed in the last quarter?

*Failure stories.* GitHub published an analysis of its October 2018 outage. A brief network partition between two sites led an automated failover to promote a database cluster that lacked some writes the first site had accepted. Restoring normal service took about a day. Reconciling the unreplicated writes was still in progress when the analysis was published. Source: GitHub's analysis of the incident of 21 October 2018, published on 30 October 2018 and read in December 2026.

*Further reading.* Diego Ongaro and John Ousterhout, "In Search of an Understandable Consensus Algorithm", USENIX ATC, 2014 (Raft). Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

## 19.11 Summary: Promote the longest log and fence the old leader

- A leader ships an ordered log; each follower holds a prefix of it.
- Async acknowledges fast and loses what was in flight; sync loses nothing and stops when a follower does; semi-sync loses nothing acknowledged and survives one follower failing.
- Promote the follower with the longest log, and fence the old leader.
- Multi-leader and leaderless replication buy availability with conflicts.

Further reading: Diego Ongaro and John Ousterhout, "In Search of an Understandable Consensus Algorithm", USENIX ATC, 2014 (Raft). Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.
