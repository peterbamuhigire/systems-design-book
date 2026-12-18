---
title: "Event-driven architecture"
description: "Learn how events, sagas and read models work, then run a parcel-delivery saga in the lab, break its read models and rebuild them from the event log."
chapter: 27
part: 3
needs: [4, 6, 26]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-18
---

*Needs: Chapters [4](ch:4), [6](ch:6) and [26](ch:26). Time: about 1.5 hours to read, 1 hour for the lab.*

## 27.1 The problem

A parcel-delivery service sends parcels across town on boda-bodas. Each order touches three services: the wallet service charges the sender, the dispatch service finds a free rider, and the rider app reports the delivery. Each service has its own database. There is no transaction that spans all three.

So what happens when the wallet is charged and no rider is free? Or a rider is assigned and the parcel cannot be delivered? The sender must get their money back and the rider must be freed, even if a message is lost or arrives twice. And when a report is wrong, someone must be able to work out what really happened.

## 27.2 Learning goals

By the end of this chapter you will be able to:

- describe events, event logs and read models, and how they differ from requests and tables;
- design a saga with a compensating step for each step;
- choose between orchestration and choreography;
- keep read models correct under at-least-once delivery and reordering;
- rebuild read models by replaying the log, with snapshots.

## 27.3 Core ideas

**Events.** An event records a fact that happened: "PaymentCaptured for order 42, 7,000 shillings". It is named in the past tense and never changed. Services publish events; others react to them. The publisher does not wait for, or know, who listens.

**The event log** keeps every event, in order, append-only. It is the record of what happened. Tables that answer questions (a wallet's balance, a rider's status) are **read models** derived from the log, and can be rebuilt from it.

**Sagas.** A business action that spans services is split into local steps, each a transaction in its own service. Each step has a **compensating step** that undoes its effect: a refund undoes a charge, a release undoes an assignment. If step 3 fails, steps 2 and 1 are compensated in reverse order. Compensation is not rollback: the charge happened and the refund is a new fact, both in the log.

**Orchestration or choreography.** An orchestrator (here, the delivery service) tells each service what to do next and records the saga's state; the flow lives in one place. With choreography each service reacts to the others' events; nothing coordinates, which couples services less and makes the flow harder to see.

**At least once, and out of order.** Buses redeliver ([Chapter 26](ch:26)), so read models must ignore events they have already applied, usually by event ID. Events about one thing can arrive out of order; a version number per entity lets a read model ignore stale ones.

**Replay and snapshots.** Replaying the whole log rebuilds any read model, including one with a fixed bug or a new one. Snapshots of a read model's state let a restart replay only the events since the snapshot.

![Three saga steps in a row, charge wallet, assign rider and deliver, end with 834 of 1,000 orders delivered; a failed rider assignment triggers a refund, and a failed delivery releases the rider and then refunds. Every step and compensation is written to one append-only event log of 4,154 events, from which the read models are built and rebuilt.](../images/ch27-saga-compensation.png)

*Diagram 27.1: Each failed step undoes the ones before it; every step is an event in the log (the parcel saga's steps and compensations · the lab's 1,000 orders).*

No order ends half done: a failed step triggers the compensations for every step before it, and the log holds both the steps and their reversals.

## 27.4 Worked example

Of 1,000 orders, 34 fail at payment and need nothing undone. 966 are charged. Of those, 104 find no rider and are refunded; 862 get a rider, 28 of those deliveries fail, and those riders are released and the senders refunded. 834 are delivered. So the wallet service should hold 834 × 7,000 = 5,838,000 shillings, and any read model that disagrees is wrong.

| Read model | Duplicate deliveries | Wallet total | Riders with a wrong count |
| --- | --- | --- | --- |
| Deduplicated by event ID | 34 | 5,838,000 | 0 |
| Not deduplicated | 34 | 5,866,000 (28,000 too much) | 10 |
| Rebuilt by replaying the log | 0 | 5,838,000 | 0 |

## 27.5 Trade-offs in practice

- **Loose coupling against visibility.** Events let services change independently, but a flow spread across services is hard to follow; trace sagas end to end ([Chapter 8](ch:8)).
- **Eventual consistency.** Read models lag the log; a user may see "assigning rider" for a moment after the rider is assigned.
- **Compensations are business decisions.** A refund may carry a fee; a parcel already picked up must be returned, not "un-picked".
- **The log grows.** Keep it as long as you may need to replay, and snapshot read models to bound restart time.

## 27.6 Common mistakes

- **Applying events without deduplication.** Every redelivery changes the balance again.
- **Last-event-wins on reordered events.** An old event overwrites a newer state.
- **Compensations that are not retried.** A refund that failed once is a sender who was never paid back.
- **Treating the read model as the truth.** It is a view; the log is the record.

## 27.7 The lab: run the parcel saga, then break and rebuild its read models

**Goal.** Run 1,000 parcel orders through a three-step saga with compensations, deliver the resulting events to two read models at least once, check the books with and without deduplication, and rebuild the read models by replaying the log.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch27_event_driven/parcel_saga_lab.py` in the companion repository. Every random choice uses a fixed seed.

The saga records each step as an event, and each failure is followed by the compensations for the steps before it:

```python
        emit("PaymentCaptured", o, amount=PRICE)
        if rng.random() >= rider_availability:
            emit("NoRiderFound", o)
            emit("PaymentRefunded", o, amount=PRICE)          # compensate step 1
            emit("OrderCancelled", o, reason="no rider")
            continue
        rider = f"rider-{rng.randrange(60):02d}"
        emit("RiderAssigned", o, rider=rider)
        if rng.random() < deliver_fail:
            emit("DeliveryFailed", o, rider=rider)
            emit("RiderReleased", o, rider=rider)              # compensate step 2
            emit("PaymentRefunded", o, amount=PRICE)          # compensate step 1
            emit("OrderCancelled", o, reason="delivery")
            continue
        emit("Delivered", o, rider=rider)
```

The read model skips any event it has already applied:

```python
    def apply(self, e):
        if self.dedupe:
            if e["id"] in self.seen:
                return                                   # already applied: skip
            self.seen.add(e["id"])
        k = e["kind"]
        if k == "PaymentCaptured":
            self.wallet += e["amount"]
        elif k == "PaymentRefunded":
            self.wallet -= e["amount"]
```

**Steps.**

1. Run `python -m labs.ch27_event_driven.parcel_saga_lab`.
2. Record the event counts. Check that every refund has a cause and every failed delivery a rider release.
3. Compare the wallet total with 834 × 7,000. Is any rider's count wrong?
4. Turn deduplication off: `--no-dedupe`. What is wrong now, and what does the replay show?
5. Make the bus worse: `--duplicate-rate 0.05 --no-dedupe`, then the same rate with deduplication on.
6. Make riders scarce: `--rider-availability 0.6`. Do the books still balance?

**Results to expect.**

| Run | Result |
| --- | --- |
| Default | 4,154 events; 34 payment failures, 104 no rider, 28 delivery failures; 132 refunds, 28 releases, 834 delivered; wallet 5,838,000, correct; 0 riders wrong |
| `--no-dedupe` | wallet 5,866,000, wrong by 28,000; 10 riders wrong; replay correct |
| `--duplicate-rate 0.05 --no-dedupe` | wrong by 245,000; 28 riders wrong (deduplicated: correct, 211 duplicates) |
| `--rider-availability 0.6` | 391 no rider, 402 refunds, 562 delivered |

The saga never leaves money taken without a delivery, and the log never lies. What goes wrong goes wrong in the read models, and replaying the log puts it right.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can trace the 132 refunds to their causes.
- [ ] I can explain why replay is correct when the live read model was not.
- [ ] I can say which events need deduplication and which would be harmless twice.

## 27.8 Exercises and review questions

**Recall**

1. What is a saga, and what is a compensating step?
2. Compare orchestration and choreography.
3. What is the relationship between the event log and the read models?

**Extend the lab**

4. Make each refund call fail 10% of the time. How many senders are refunded if the saga gives up after one try, and if it retries? Why is retrying safe?
5. Let the bus delay 2% of events by up to 10 places. How many orders show the wrong status with last-event-wins, and with a version check?
6. Snapshot the read models every 1,000 events. How many events does a restart replay, and is the state the same as a full replay?

**Interview question**

7. "Design the order flow for a parcel-delivery service whose payments, dispatch and tracking are separate services. Nobody may pay for a delivery that did not happen, and support staff must be able to explain any order's history."

## 27.9 Summary and further reading

- Events record facts; the log keeps them in order; read models are derived and can be rebuilt.
- A saga replaces a distributed transaction with local steps and compensations, run in reverse on failure.
- Delivery is at least once and sometimes out of order: deduplicate by event ID and version per entity.
- Replay fixes read models; snapshots keep replay short.

Further reading: Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD, 1987. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on stream processing.
