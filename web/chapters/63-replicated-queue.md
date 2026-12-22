---
title: "A replicated queue for mobile-money settlement"
description: "Never lose a settlement message that the queue has acknowledged. Acknowledge safely, elect cleanly and set the minimum in-sync size, then test it in a lab."
chapter: 63
part: 6
needs: [19, 26, 34]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 19](ch:19) (replication), [Chapter 26](ch:26) (queues) and [Chapter 34](ch:34) (logs and partitions). You will meet: in-sync replica set, clean election, minimum in-sync size. Time: about 1.5 hours to read, 1 hour for the lab.*

![Three clerks sit at three desks, one behind another. Each has an open orange ledger with the same new entry in the same place. The nearest clerk looks up from the ledger and nods to a messenger who waits with a slip.](../images/ch63-opening.svg)

**Opening picture.** The nod comes only when all three books hold the entry. If one book is lost, the other two still have it.

## 63.1 The problem: Never lose a settlement message that the queue has acknowledged

When a customer of one mobile-money provider sends money to a customer of another, the two providers owe each other. Every such transfer becomes a settlement message on a queue; each day the settlement engine adds them up and the providers settle the balance through the bank. A message lost from the queue is money nobody accounts for.

The queue keeps each partition on three machines, a leader and two followers. The design must say when a message counts as safely written, what happens when the leader dies, and what to do when the followers fall behind. The question: when has the queue really kept a message, and who may take over when the leader dies?

## 63.2 Learning goals: Acknowledge safely, elect cleanly and set the minimum in-sync size

By the end of this chapter you will be able to:

- explain the in-sync replica set and how a follower leaves it;
- compare acknowledging after the leader's write with acknowledging after all in-sync followers;
- show what a clean and an unclean leader election lose;
- use a minimum in-sync size to trade availability for durability;
- size the lag limit and the cost of a distant follower.

## 63.3 Core ideas: In-sync replicas, acknowledgements, elections and the minimum in-sync size

*Leader and followers.* Producers write to a partition's leader; followers copy its log in order.

**In-sync replica set.** The leader plus the followers that are no further behind than a limit (here 500 ms). A follower that falls further behind leaves the set and rejoins when it catches up.

*When to acknowledge.* With acks=1 the leader answers as soon as it has written the message: fast, but the message exists in one place until a follower copies it. With acks=all the leader answers when every in-sync follower has the message: any of them can take over without losing it.

This is drawn in Figure 63.1.

![Above, the leader dies at 8,000 milliseconds. It copies its log to follower A, in sync and 5 milliseconds behind, and to follower B, out of sync and 2,000 milliseconds behind. One message is written each millisecond. Below, three cases compare the messages acknowledged with the messages the new leader holds, on a scale from 0 to 8,000. With acks=1 and A as the new leader, messages to 7,999 were acknowledged, A holds up to 7,995 and 4 are lost. With acks=all and A, both reach 7,995 and none are lost. With acks=all and B, an unclean election, B holds up to 6,000 and 1,995 acknowledged messages are lost.](../images/ch63-figure-63-1.svg)

**Figure 63.1.** What the new leader holds decides what is lost when the old one dies. Compare each pair of bars: messages acknowledged against messages the new leader has. Source: section 63.3 and the lab in section 63.7.

**Clean election.** Choosing a new leader only from the in-sync replica set when the leader dies, so that the new leader holds every acknowledged message. Electing a follower that was out of sync (an unclean election) keeps the partition available but throws away everything it had not copied, including acknowledged messages.

**Minimum in-sync size.** The fewest replicas that must be in sync for the leader to accept a write. If the in-sync set shrinks to the leader alone, acks=all means "acknowledged by one machine". Requiring at least two in-sync replicas makes the leader refuse writes instead, so producers wait and retry rather than trusting a single copy.

*Takeaway.* Acknowledge only what every in-sync follower holds, elect only from the in-sync set, and refuse writes when too few replicas are in sync.

## 63.4 Worked example: A leader dying at 8 s loses 4, 0 or 1,995 acknowledged messages

One message a millisecond. Follower A copies each message 5 ms after the leader writes it; follower B fell 2,000 ms behind at 3 s. The leader dies at 8,000 ms. Table 63.1 gives the three cases.

**Table 63.1.** A leader dying at 8,000 ms: what is lost

| Case | Acknowledged before the crash | Held by the new leader | Lost |
| --- | --- | --- | --- |
| acks=1, A takes over | messages 0 to 7,999 | up to 7,995 | 7,996 to 7,999: 4 |
| acks=all, A takes over | up to 7,995 (A had them) | up to 7,995 | 0 |
| acks=all, B takes over | up to 7,995 | up to 6,000 | 6,001 to 7,995: 1,995 |

*Steps to check the table.*

1. At one message a millisecond, 8,000 messages exist when the leader dies, numbered 0 to 7,999.
2. A copies each message 5 ms after the leader, so it holds messages up to 7,995. With acks=1 the leader had already answered for 7,996 to 7,999, so those 4 are lost; with acks=all it waited for A, so none are.
3. B is 2,000 ms behind, so it holds only up to 6,000, and electing it loses 7,995 − 6,000 = 1,995 acknowledged messages.

The only safe pairing is acknowledging after the in-sync followers and electing only an in-sync follower.

*Try it with.* Let the leader die at 5,000 ms instead, with the same copy delay for A. How many acknowledged messages does acks=1 lose with A, and how many does an unclean election of B lose?

## 63.5 Trade-offs in practice: Acknowledgement mode, lag limit, minimum in-sync size and distant followers

- *acks=1 or acks=all.* One write's latency against waiting for the slowest in-sync follower. Choose acks=all when a lost message costs money; choose acks=1 only for data that can be resent, such as heartbeats.
- *Lag limit.* Tight: slow followers drop out and writes stay fast; loose: every write waits for them.
- *Minimum in-sync size.* Higher protects acknowledged data and refuses writes sooner when replicas fail. Choose a minimum of 2 when producers can wait and retry; choose 1 only when accepting every write matters more than keeping each one.
- *Distant followers.* A replica in another site survives a site loss and adds its round trip to every acknowledgement.

## 63.6 Common mistakes: Four ways a queue loses acknowledged settlement messages

- *acks=1 for money.* The last few milliseconds before a crash vanish.
- *Allowing unclean elections.* Availability bought with acknowledged messages.
- *Minimum in-sync of 1 with acks=all.* It quietly becomes acks=1 when followers lag.
- *No alert on in-sync set shrinkage.* The first sign of trouble is a lost day's settlement.

## 63.7 The lab: Acknowledge, crash the leader and elect a new one

*Goal.* Write one message a millisecond for 8 seconds, with follower B falling behind at 3 s and the leader dying at 8 s; compare acks=1, acks=all with a clean election and acks=all with an unclean one; then let both followers fall behind from 5 s and compare minimum in-sync sizes of 1 and 2.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch63_settlement_queue/queue_lab.py` in the companion repository. Each follower's lag is a function of time; a follower more than 500 ms behind is out of sync. The model is deterministic.

The heart of the simulation:

```python
    followers = followers or {"A": normal, "B": slow_from(3000)}
    acked, lost, refused, waits = 0, 0, 0, []
    in_sync_at_crash = [f for f, lag in followers.items() if lag(crash_ms) <= lag_limit]
    if election == "clean" and in_sync_at_crash:
        new_leader = min(in_sync_at_crash, key=lambda f: followers[f](crash_ms))
    else:
        new_leader = list(followers)[-1]  # unclean: whichever follower is chosen
    for t in range(messages):
        if t >= crash_ms:
            break
        isr = [f for f, lag in followers.items() if lag(t) <= lag_limit]
        if acks == "1":
            ack_at = t
        else:
            if 1 + len(isr) < min_isr:
                refused += 1
                continue
            ack_at = t + max((followers[f](t) for f in isr), default=0.0)
        if ack_at > crash_ms:
            continue  # the producer never heard back, and will retry
        acked += 1
        waits.append(ack_at - t)
        if t + followers[new_leader](t) > crash_ms:
            lost += 1  # acknowledged, yet the new leader never got it
    waits.sort()
```

*Steps.*

1. Run `python -m labs.ch63_settlement_queue.queue_lab`.
2. Compare acknowledged and lost messages, and acknowledgement times, in Part A; compare lost and refused writes in Part B.
3. Crash earlier, with a smaller lag: `--crash-ms 6000 --slow-lag-ms 800`.

*Results to expect.* Table 63.2 gives the results (from the lab).

**Table 63.2.** Lab results: acknowledgement, election and minimum in-sync size

| Run | Result |
| --- | --- |
| Part A, acks=1 | 8,000 acknowledged; 4 lost; acknowledged at once |
| Part A, acks=all, clean election | 7,996 acknowledged; 0 lost; 5 ms to acknowledge |
| Part A, acks=all, unclean election | 7,996 acknowledged; 1,995 lost |
| Part B, minimum in-sync 1 | 8,000 acknowledged; 1,999 lost; 0 refused |
| Part B, minimum in-sync 2 | 5,000 acknowledged; 0 lost; 3,000 refused |
| `--crash-ms 6000 --slow-lag-ms 800` | acks=1: 4 lost; unclean: 795 lost; minimum 1: 799 lost; minimum 2: 1,000 refused, 0 lost |

acks=all with clean elections loses nothing for 5 ms per message. Unclean elections and a minimum in-sync size of 1 both trade acknowledged money for availability; a minimum of 2 trades availability instead.

*When your result differs.* The model uses no random numbers, so Table 63.2 must match exactly. If it differs, check that you left `--crash-ms` and `--slow-lag-ms` at their defaults; only the last row changes them.

*Limits of the lab.* Each follower's delay is a fixed figure that changes at most once, and there is one partition and one crash. The lab has no network partitions, no leader election protocol and no producer retry logic.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which 4 messages acks=1 loses.
- [ ] I can explain why acks=all waits only 5 ms although B is 2 s behind.
- [ ] I can say what producers do with the 3,000 refused writes.

## 63.8 Exercises and review questions: Recall replication terms, work out a loss, extend the lab

The answers are under Chapter 63 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the in-sync replica set, and how does a follower leave it?
2. When is a message acknowledged under acks=1 and acks=all, and what can each lose?
3. What does a minimum in-sync size do when followers fall behind?

*Apply*

4. Follower A copies each message 5 ms after the leader writes it, one message arrives a millisecond, and the leader dies at 2,000 ms. With acks=1 and A as the new leader, how many acknowledged messages are lost? How many with acks=all?

*Extend the lab*

5. Count a follower in sync while it is within 500 ms and within 3,000 ms. How long do acknowledgements take?
6. With an unclean election, kill the leader at 3.2, 5 and 8 s. How much is lost?
7. Put follower A in a recovery site 40 ms away. What do acks=all with minimum 2, and acks=1, cost and lose?

*Diagnose*

8. A team sets acks=all but lets any follower, however far behind, become leader when the leader dies. They report that no acknowledged message can be lost. Find the error.

*Interview question*

9. "Design the queue that carries settlement messages between mobile-money providers so that no acknowledged message is ever lost."

*Write your own*

10. Choose a record that your shop, clinic or group copies to a second place. Note how many entries are made an hour and how far behind the copy runs. How many entries vanish if the original is lost, and when would you wait for the copy?

## 63.9 Design record: A decision record for the settlement queue

The artefact here is a decision record (template in Appendix A). Table 63.3 fills one from the lab results and the answer-key extensions.

**Table 63.3.** Decision record for the settlement queue

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Acknowledgement | acks=all, after every in-sync follower has the message | 7,996 acknowledged, 0 lost and 5 ms to acknowledge, against 4 lost with acks=1 (from the lab) | A stream carries nothing that money depends on |
| Election | Clean only: the new leader comes from the in-sync set | An unclean election lost 1,995 acknowledged messages; with the leader dying at 3.2 s it lost 196 (from the lab and the answer-key extensions) | Never for settlement data |
| Minimum in-sync size | 2 | 3,000 writes refused and 0 lost, against 1,999 lost with a minimum of 1 (from the lab) | Refused writes outlast what producers can hold and retry |
| Lag limit | 500 ms | Acknowledgements take 5 ms; a limit of 3,000 ms keeps lagging B in the set and every write waits 2,000 ms (from the answer-key extensions) | Followers fall out of sync often in normal running |
| Distant replica | One follower in a recovery site 40 ms away | acks=all with a minimum of 2 acknowledges in 40 ms and loses nothing (from the answer-key extensions) | The site link is slower or less reliable than 40 ms |

Now do the same for your own system.

## 63.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Alert on in-sync set shrinkage and on consumer lag, because the first sign of trouble must not be a lost day's settlement. Producers need idempotent writes with sequence numbers, so that a retry after a refused or timed-out write does not count a message twice, and they need somewhere to hold messages while writes are refused. Put followers in different failure domains, and one in another site. Rehearse a leader's death, and reconcile the day's totals against both providers' records. Consumers commit their offset in the same transaction as their result, so that a restart neither skips nor repeats a message.

*Review checklist.*

- Is every settlement write acknowledged after all in-sync followers hold it?
- Are unclean elections switched off?
- Is the minimum in-sync size at least 2?
- Is there an alert when the in-sync set shrinks?
- Are producer writes idempotent, with a place to hold messages while writes are refused?
- Is one replica in another site?

*Failure stories.* The lab's acks=all queue with an unclean election lost 1,995 acknowledged messages when a lagging follower became the leader (from the lab). Source: the lab, not an outside incident.

*Further reading.* Apache Kafka documentation, "Replication" in the design section, kafka.apache.org (in-sync replicas, acks and unclean leader election). [Chapter 19](ch:19) covers replication and [Chapter 34](ch:34) covers logs.

## 63.11 Summary: Acknowledge only what in-sync followers hold, elect only from them and refuse writes before trusting one copy

- Acknowledge after every in-sync follower has the message, and elect only in-sync followers.
- Require at least two in-sync replicas; prefer refusing writes to trusting one copy.
- Keep the lag limit tight, alert when the in-sync set shrinks, and place one replica in another site.

Further reading: Apache Kafka documentation, "Replication" in the design section, kafka.apache.org (in-sync replicas, acks and unclean leader election). Jay Kreps, Neha Narkhede and Jun Rao, "Kafka: a Distributed Messaging System for Log Processing", NetDB 2011 (the log design; it leaves replication to later work).
