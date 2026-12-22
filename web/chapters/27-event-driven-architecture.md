---
title: "Event-driven architecture"
description: "Learn how events, sagas and read models work, then run a parcel-delivery saga in the lab, break its read models and rebuild them from the event log."
chapter: 27
part: 3
needs: [4, 6, 26]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (a log keeps changes in order and can be replayed), [Chapter 6](ch:6) (a repeated request must be safe) and [Chapter 26](ch:26) (a queue delivers at least once). You will meet: event, event log, read model, saga, compensating step, orchestration, choreography, replay, snapshot. Time: about 1.5 hours to read, 1 hour for the lab.*

![At a parcel office counter a tied parcel waits beside a clerk. The sender, with a receipt in hand, turns to look at a motorcycle-taxi stand. Its bench is empty, two helmets hang from the beam and there is no motorcycle.](../images/ch27-opening.svg)

**Opening picture.** The sender has paid, but there is no rider to take the parcel. If none comes, the money must find its way back.

## 27.1 The problem: A parcel is paid for and no rider is free

A parcel-delivery service sends parcels across town on boda-bodas. Each order touches three services: the wallet service charges the sender, the dispatch service finds a free rider, and the rider app reports the delivery. Each service has its own database. There is no transaction that spans all three.

So what happens when the wallet is charged and no rider is free? Or a rider is assigned and the parcel cannot be delivered? The sender must get their money back and the rider must be freed, even if a message is lost or arrives twice. And when a report is wrong, someone must be able to work out what really happened. The question for this chapter: how do services that share no transaction still end every order in a state that balances?

## 27.2 Learning goals: Keep many services consistent with events and compensations

By the end of this chapter you will be able to:

- define events, event logs and read models, and say how they differ from requests and tables;
- write a saga with a compensating step for each step;
- compare orchestration and choreography;
- find the wrong total in a read model that applies events twice or out of order;
- rebuild a read model by replaying the log, with snapshots.

## 27.3 Core ideas: A log of facts and local steps replaces one shared transaction

**Event.** An event records a fact that happened: "PaymentCaptured for order 42, 7,000 shillings". It is named in the past tense and never changed. Services publish events; others react to them. The publisher does not wait for, or know, who listens.

**Event log.** The event log keeps every event, in order, append-only. It is the record of what happened.

**Read model.** A read model is a table that answers questions (a wallet's balance, a rider's status). It is derived from the log and can be rebuilt from it.

**Saga.** A saga splits a business action that spans services into local steps, each a transaction in its own service. If a later step fails, the saga runs the compensating steps for the earlier ones, in reverse order.

**Compensating step.** A compensating step undoes the effect of an earlier step: a refund undoes a charge, a release undoes an assignment. Compensation is not rollback: the charge happened and the refund is a new fact, both in the log.

**Orchestration.** An orchestrator (here, the delivery service) tells each service what to do next and records the saga's state; the flow lives in one place.

**Choreography.** With choreography each service reacts to the others' events and nothing coordinates. That couples services less and makes the flow harder to see.

*At least once, and out of order.* The event bus, the channel that carries events to the read models, may deliver one twice ([Chapter 26](ch:26)). So read models must ignore events they have already applied, usually by event ID. Events about one order can also arrive out of order; a version number on each order lets a read model ignore stale ones.

**Replay.** Replaying the whole log rebuilds any read model, including one with a fixed bug or a new one.

**Snapshot.** A snapshot is a saved copy of a read model's state, so a restart replays only the events since the snapshot.

Figure 27.1 follows 1,000 orders through the three steps, with the undo steps running back underneath.

![Top row, left to right: the wallet service charges 7,000 shillings, the dispatch service assigns a rider and the rider delivers. Of 1,000 orders, 966 are charged; the other 34 fail to pay and need no undo. After that, 862 get a rider and 834 are delivered. Second row, right to left: the undo steps. In 104 orders no rider is found, so the charge is refunded. In 28 orders the delivery fails, so the rider is released and then the charge is refunded. Bottom: the log of one order whose delivery failed, seven events in order: order placed, payment captured, rider assigned, delivery failed, rider released, payment refunded, order cancelled.](../images/ch27-figure-27-1.svg)

**Figure 27.1.** Each failed step undoes the ones before it, and every step is an event in the log. The undo steps run from right to left, and the log at the bottom records them like any other step. Source: section 27.3.

*Takeaway.* Record facts as events and undo a failed step with a new compensating fact, because a saga cannot roll back, and make every read model safe to replay.

## 27.4 Worked example: 1,000 orders must leave 5,838,000 shillings in the wallet

Of 1,000 orders, 34 fail at payment and need nothing undone. 966 are charged. Of those, 104 find no rider and are refunded; 862 get a rider, 28 of those deliveries fail, and those riders are released and the senders refunded. 834 are delivered. So the wallet service should hold 834 × 7,000 = 5,838,000 shillings, and any read model that disagrees is wrong. Table 27.1 compares three ways to build the read models. A duplicate delivery there is an event the bus handed over twice, not a parcel. A rider's count goes up by 1 when a job is assigned and down by 1 when it is delivered or released, so every count should end at 0.

**Table 27.1.** Wallet total and wrong riders by read-model method

| Read model | Duplicate deliveries | Wallet total | Riders with a wrong count |
| --- | --- | --- | --- |
| Deduplicated by event ID | 34 | 5,838,000 | 0 |
| Not deduplicated | 34 | 5,866,000 (28,000 too much) | 10 |
| Rebuilt by replaying the log | 0 | 5,838,000 | 0 |

*Steps to check the table.*

1. Take the 34 payment failures away from 1,000 orders to leave 966 charged.
2. Take the 104 with no rider to leave 862 with a rider, and the 28 failed deliveries to leave 834.
3. Multiply 834 by 7,000 shillings to get 5,838,000.

*Try it with.* The platform takes 2,000 orders with the same shares failing at each step. How many are delivered, and what should the wallet hold?

## 27.5 Trade-offs: Loose coupling costs visibility, and compensations are business choices

- *Loose coupling against visibility.* Events let services change independently, but a flow spread across services is hard to follow; trace sagas end to end ([Chapter 8](ch:8)).
- *Eventual consistency.* Read models lag the log; a user may see "assigning rider" for a moment after the rider is assigned. Choose this when a short delay in a screen costs less than coupling every service to one transaction.
- *Compensations are business decisions.* A refund may carry a fee; a parcel already picked up must be returned, not "un-picked".
- *The log grows.* Keep it as long as you may need to replay, and snapshot read models to bound restart time. Choose this when you must rebuild or audit a view; skip the log if no one will ever replay it.

## 27.6 Common mistakes: Four ways a saga leaves the books wrong

- *Applying events without deduplication.* Every redelivery changes the balance again. Fix: skip event IDs already applied.
- *Last-event-wins on reordered events.* An old event overwrites a newer state. Fix: keep a version per order and ignore older events.
- *Compensations that are not retried.* A refund that failed once is a sender who was never paid back. Fix: retry until it succeeds, keyed by the order.
- *Treating the read model as the truth.* It is a view; the log is the record. Fix: rebuild it by replay when in doubt.

## 27.7 The lab: Run the parcel saga, then break and rebuild its read models

*Goal.* Run 1,000 parcel orders through a three-step saga with compensations, and deliver the resulting events to two read models at least once. Then check the books with and without deduplication, and rebuild the read models by replaying the log.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch27_event_driven/parcel_saga_lab.py` in the companion repository. Every random choice uses a fixed seed.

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

*Steps.*

1. Run `python -m labs.ch27_event_driven.parcel_saga_lab`.
2. Record the event counts. Check that every refund has a cause and every failed delivery a rider release.
3. Compare the wallet total with 834 × 7,000. Is any rider's count wrong?
4. Turn deduplication off: `--no-dedupe`. What is wrong now, and what does the replay show?
5. Make the bus worse: `--duplicate-rate 0.05 --no-dedupe`, then the same rate with deduplication on.
6. Make riders scarce: `--rider-availability 0.6`. Do the books still balance?
7. On paper, write the compensating step for each of the three saga steps (charge, assign a rider, deliver). Which steps need one, and which event does each emit?

*Results to expect.* Table 27.2 gives the results (from the lab, seed 1 and its fixed seeds).

**Table 27.2.** Lab results: dedupe, duplicate rate and rider availability

| Run | Result |
| --- | --- |
| Default | 4,154 events; 34 payment failures, 104 no rider, 28 delivery failures; 132 refunds, 28 releases, 834 delivered; wallet 5,838,000, correct; 0 riders wrong |
| `--no-dedupe` | wallet 5,866,000, wrong by 28,000; 10 riders wrong; replay correct |
| `--duplicate-rate 0.05 --no-dedupe` | wrong by 245,000; 28 riders wrong (deduplicated: correct, 211 duplicates) |
| `--rider-availability 0.6` | 391 no rider, 402 refunds, 562 delivered |

In every run each refund has its cause in the log, and no sender is left paying for a parcel that did not arrive. The wrong totals are all in the read models, and a replay corrects them.

*When your result differs.* The bus and the riders use fixed seeds, so every count must match Table 27.2 exactly. If the event count differs, check that you did not change `--duplicate-rate` or `--rider-availability` in the default run, and that the file is unchanged.

*Limits of the lab.* The bus is a list in one process. Real brokers add network delay, partial failures between a step and its event, and consumers that crash mid-event, none of which the lab models.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can trace the 132 refunds to their causes.
- [ ] I can explain why replay is correct when the live read model was not.
- [ ] I can say which events need deduplication and which would be harmless twice.

## 27.8 Exercises: Recall the saga, price a failed order, extend the lab

The answers are under Chapter 27 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a saga, and what is a compensating step?
2. Compare orchestration and choreography.
3. What is the relationship between the event log and the read models?

*Apply*

4. Of 1,000 orders, 40 fail at payment, 60 find no rider and 50 fail at delivery. Each parcel costs 5,000 shillings. How much should the wallet hold, and how many refunds were made?

*Extend the lab*

5. Make each refund call fail 10% of the time. How many senders are refunded if the saga gives up after one try, and if it retries? Why is retrying safe?
6. Let the bus delay 2% of events by up to 10 places. How many orders show the wrong status with last-event-wins, and with a version check?
7. Snapshot the read models every 1,000 events. How many events does a restart replay, and is the state the same as a full replay?

*Diagnose*

8. A team says: "If the rider step fails, the saga rolls back the wallet charge like a database transaction, so the money was never taken." The customer's bank still shows the charge for two days. Find the error.

*Interview question*

9. "Design the order flow for a parcel-delivery service whose payments, dispatch and tracking are separate services. Nobody may pay for a delivery that did not happen, and support staff must be able to explain any order's history."

*Write your own*

10. Choose an action at your school, shop or clinic that passes through three or more people, such as booking a school trip. Write its steps and the compensating step for each. Then work out what the accounts must show after ten bookings, two of which fail partway.

## 27.9 Design record: A saga step record for the parcel flow

A saga is only as good as its undo steps, so this failure-mode table (template in Appendix A) sets each step, and each view built from the log, beside its failure and the response. The first row of Table 27.3 decides most: a single try pays back only 122 of 132 senders, so refunds are retried until they succeed. For your own system, replace the parcel steps with yours and begin with the step whose undo moves money.

**Table 27.3.** Saga step and read-model record for the parcel service

| Step or view | Failure and response | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Charge the wallet | Later step fails: refund, retried until it succeeds and keyed by order | 132 refunds in the lab; a single try refunds 122 of 132 (from `solutions/ch27_event_driven/extensions.py`) | Refunds carry a fee |
| Assign a rider | Delivery fails: release the rider | 28 releases for 28 failed deliveries (from the lab) | Riders can refuse a job |
| Wallet read model | Redelivery: skip event IDs already applied | Wallet 5,838,000; without it 5,866,000, wrong by 28,000 (from the lab) | Event IDs are not unique |
| Order status view | Reordering: ignore older versions per order | Wrong status for 14 orders with last-event-wins, 0 with versions (from the extensions) | Events cross regions |
| Restart | Replay from a snapshot every 1,000 events | 154 of 4,154 events replayed, same state (from the extensions) | The log grows fast |

## 27.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A saga has no isolation: another request can read the state between two steps, so show such states honestly ("assigning rider") and keep money movements in one place. Give every saga an identifier, log every step with it, and alert on sagas stuck in one state too long. Put a retention period on the log and keep the snapshots with it.

*Last checked.* December 2026. The details of the cited book were checked, but the saga guidance was not read again; check broker and framework features against the version you run.

*Review checklist.*

- Does every step that has an effect have a compensating step?
- Are compensations retried, and idempotent by order ID?
- Does every read model skip events it has already applied?
- Is there a version per order, or whatever the events describe, to ignore stale ones?
- Can each read model be rebuilt by replay, and has that been tried?
- Are sagas stuck in one state found by an alert?
- Is the log kept as long as a replay may be needed?

*Failure stories.* Chris Richardson's account of the saga pattern points out that sagas lack the isolation of a database transaction, so concurrent requests can see or act on half-finished work. He recommends countermeasures such as semantic locks (marking a record as still in progress) and version checks. Source: Richardson, *Microservices Patterns*, Manning, 2018, the chapter on transactions with sagas, details checked in December 2026.

## 27.11 Summary: Events record facts, and compensations undo steps by adding new facts

- Events record facts; the log keeps them in order; read models are derived and can be rebuilt.
- A saga replaces a distributed transaction with local steps and compensations, run in reverse on failure.
- Delivery is at least once and sometimes out of order: deduplicate by event ID and version per entity.
- Replay fixes read models; snapshots keep replay short.

Further reading: Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD, 1987. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapters on derived data and stream processing.
