---
title: "Synchronous vs asynchronous communication"
description: "Compute the cost of waiting on a dependency and size a queue for an outage. A worked example, plain explanations and a lab to run yourself."
chapter: 9
part: 1
needs: [2]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (waiting grows sharply as load nears capacity). You will meet: synchronous communication, asynchronous communication, message queue. Time: about 1.5 hours to read, 1 hour for the lab.*

![At a bus stop table a worried clerk holds a telephone handset to one ear and keeps a paper ticket back in the other hand. A traveller reaches out for the ticket, more travellers wait behind, and a bus stands ready.](../images/ch09-opening.svg)

**Opening picture.** The seat is free and the bus is waiting. Yet no ticket changes hands until the silent telephone at her ear answers.

## 9.1 The problem: A five-minute SMS outage failed 600 bookings that did not need the SMS yet

A bus company's booking service calls a short message service (SMS) provider to send the ticket before it tells the passenger "booked". One evening the SMS provider goes down for five minutes. For those five minutes, every booking fails. The company loses 600 bookings because a ticket message could not be sent at that moment.

The booking did not need the SMS to go out *now*. It needed the SMS to go out *eventually*. Which steps must finish before the passenger sees "booked" (synchronous), and which can wait (asynchronous)?

## 9.2 Learning goals: Compute the cost of waiting on a dependency and size a queue for an outage

By the end of this chapter you will be able to:

- explain temporal coupling and how synchronous calls multiply failure;
- compute the availability of a chain of synchronous dependencies;
- explain how a queue decouples a producer from a consumer in time;
- size a queue for an outage and compute how long it takes to drain;
- decide which steps of a workflow should be synchronous and which asynchronous.

## 9.3 Core ideas: Synchronous calls multiply failure, and a queue trades failure for delay

In **synchronous communication**, the caller sends a request and waits for the response before continuing (Hypertext Transfer Protocol (HTTP), gRPC). It is simple, gives an immediate answer, and couples the caller to the callee in time: if the callee is slow, the caller is slow; if the callee is down, the caller fails.

*Availability multiplies.* If a request needs services A, B and C to all succeed, synchronously, its availability is the product of theirs:

$$
A_{\text{request}} = A_1 \times A_2 \times \dots \times A_n
$$

Three services at 99.9% each give 99.7%: three times the downtime of any one. Ten give 99.0%, about 7 hours a month.

In **asynchronous communication**, the caller hands a message to an intermediary, usually a **message queue** ([Chapter 26](ch:26)) or a log ([Chapter 34](ch:34)), and continues at once. A consumer processes the message later. The producer needs only the queue to be up, not the consumer.

*What a queue buys.*

- *Outage absorption.* Messages wait while the consumer is down and are processed when it recovers.
- *Load levelling.* A burst of 1,000 messages does not hit the consumer at once; it drains at the consumer's pace.
- *Independent scaling.* Add consumers to drain faster, without touching the producer.

*What a queue costs.*

- *No immediate answer.* The passenger is told "booked, your ticket is on its way", not "ticket delivered".
- *Delivery semantics.* Most queues deliver *at least once*: after a consumer crash, a message may be delivered again. Consumers must be idempotent ([Chapter 6](ch:6)).
- *A new thing to run and watch.* The queue's depth and the age of its oldest message become key metrics.

*Sizing and draining.* During an outage of length T with arrivals at rate λ, the backlog grows to λT. After recovery, a consumer with capacity μ drains it while new messages keep arriving, so:

$$
t_{\text{drain}} = \frac{\lambda T}{\mu - \lambda}
$$

If μ is barely above λ, draining takes a very long time: the same 1/(1 − ρ) effect as [Chapter 2](ch:2). A bounded queue that fills up must either block the producer (back-pressure) or drop messages.

Look for who meets the failure in Figure 9.1. The provider is down for 300 seconds while 2 bookings arrive each second. With a direct call, 600 passengers see an error. With a queue, 600 messages wait and only the worker sees one.

![Two rows during the same outage. Top, direct call: the passenger's request reaches the booking service, which calls the SMS provider; the call fails, so the passenger is told the booking failed. 600 bookings fail. Bottom, with a queue: the booking service puts the SMS in a queue and at once tells the passenger it is booked. An SMS worker takes from the queue, and only its call to the provider fails. No booking fails, and up to 600 SMS wait until the provider is back.](../images/ch09-figure-9-1.svg)

**Figure 9.1.** A queue keeps bookings succeeding while the SMS provider is down. In the top row the passenger meets the failure; in the bottom row only the worker does. Source: sections 9.3 and 9.4.

When the work is too slow to finish inside the request, answer `202 Accepted` at once, with a job id and a status link, and let the client ask again or receive a callback. A mobile-money payment shows why. The customer taps pay, the operator takes 40 seconds, and the customer gives up after 15 seconds. The callback then arrives for a request nobody is waiting on. The server must keep the job by its id, so a late callback still marks the fee as paid, and the status link tells a returning customer the truth. `202` means "received", not "done".

*Takeaway.* Keep synchronous only what the user waits for, and put a queue, sized for the longest outage you accept, between everything else.

## 9.4 Worked example: A queue turns 600 lost bookings into 600 late tickets

Bookings arrive at λ = 2 per second. The SMS provider sends up to μ = 5 per second and is down for T = 300 s.

1. *Synchronous.* Every booking in the outage fails: 2 × 300 = 600.
2. *Asynchronous.* Bookings succeed and 600 SMS messages wait in the queue.
3. *Drain.* After recovery the queue empties at μ − λ = 3 per second, so 600 / 3 = 200 s.

Table 9.1 adds the figure the passenger notices, the age of the oldest ticket.

**Table 9.1.** Synchronous and asynchronous design during a 5-minute outage

|  | Synchronous | Asynchronous (queue) |
| --- | --- | --- |
| Bookings failed during the outage | 2 × 300 = 600 | 0 |
| Backlog at the end of the outage | none | 2 × 300 = 600 SMS tickets |
| Time to drain after recovery | none | 600 / (5 − 2) = 200 s |
| Oldest ticket's delay | n/a | about 300 s |

The asynchronous design turns 600 lost bookings into 600 late tickets. If the SMS provider could send only 2.5 per second, the drain would take 600 / 0.5 = 1,200 s: twenty minutes of late tickets after a five-minute outage.

*Try it with.* The outage lasts 600 s. How big is the backlog, and how long does it take to drain?

## 9.5 Trade-offs: Keep synchronous only what the passenger waits for

- *Keep synchronous what the passenger is waiting for.* The fare must be collected before "booked". Call synchronously only when the caller cannot go on without the answer. The SMS ticket, the analytics event and the conductor's manifest update can all be asynchronous.
- *Bound every queue, deliberately.* An unbounded queue hides problems until memory runs out. Choose the bound from the longest outage you want to absorb. Drop messages when a lost one costs less than a refused booking; otherwise refuse new work.
- *Watch age, not only depth.* A queue of 600 is fine if it drains in minutes, and alarming if it is growing.
- *Timeouts make synchronous calls safer.* If you must call synchronously, set a timeout shorter than the caller's own deadline and decide what to do on timeout. [Chapter 11](ch:11) adds retries and circuit breakers.

## 9.6 Common mistakes: Four ways a queue still lets you down

- *Calling non-essential services synchronously.* Every synchronous dependency lowers your availability.
- *Assuming exactly-once delivery.* Duplicate tickets follow when consumers are not idempotent.
- *Ignoring the drain.* A queue that absorbs an outage but drains at a rate barely above arrivals leaves users waiting long after the incident is over.
- *Writing to the database and the queue separately.* A crash between the two loses the message or sends one for a booking that does not exist. The outbox pattern ([Chapter 44](ch:44)) fixes this.

## 9.7 The lab: Survive a 5-minute outage with a queue

*Goal.* Simulate 15 minutes of bookings with a 5-minute SMS-provider outage, first with a synchronous call, then with an unbounded queue, then with a queue that holds only 300 messages. Compare failures, backlog, delay and recovery time.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch09_sync_vs_async/outage_lab.py` in the companion repository. Time moves in 1-second steps. Each second, 2 bookings arrive; when the SMS provider is up, it sends up to 5 messages.

The synchronous booking handler fails the booking when the SMS call fails:

```python
def synchronous():
    made = failed = 0
    for t in range(DURATION):
        for _ in range(BOOKING_RATE):
            if sms_up(t):
                made += 1
            else:
                failed += 1                      # the passenger sees an error page
    return {"bookings_made": made, "bookings_failed": failed}
```

The asynchronous handler always makes the booking and queues the SMS; a worker drains the queue when it can:

```python
for t in range(DURATION):
    for _ in range(BOOKING_RATE):
        made += 1                          # the booking always succeeds
        if queue_capacity is not None and len(q) >= queue_capacity:
            dropped += 1                     # queue full: this SMS is lost
        else:
            q.append(t)
    if sms_up(t):
        for _ in range(min(SMS_CAPACITY, len(q))):
            max_delay = max(max_delay, t - q.popleft())
            sent += 1
```

*Steps.*

1. Run `python -m labs.ch09_sync_vs_async.outage_lab`.
2. Check the synchronous failures and the queue's peak depth against the worked example.
3. Check the measured drain time against the formula in 9.3.
4. Make the SMS provider slower: add `--sms-capacity 3 --duration 1200` (the run must be long enough to see the drain). Predict the drain time first.
5. For the bounded queue, predict the result of back-pressure instead of dropping: when the queue is full, the booking fails. Which is better for this bus company, a lost SMS or a failed booking?
6. Predict how much faster the recovery would be with a second SMS worker (double the capacity) running only while the queue holds more than 100 messages.

*Results to expect.* Table 9.2 gives the results.

**Table 9.2.** Lab results: synchronous, unbounded queue and bounded queue

|  | Synchronous | Queue, unbounded | Queue, capacity 300 |
| --- | --- | --- | --- |
| Bookings made | 1,200 | 1,800 | 1,800 |
| Bookings failed | 600 | 0 | 0 |
| SMS sent | n/a | 1,800 | 1,498 |
| SMS dropped | n/a | 0 | 302 |
| Peak queue depth | n/a | 600 | 300 |
| Worst SMS delay | n/a | 300 s | 300 s |
| Back to normal after the outage | immediately | 199 s | 98 s |

The synchronous design lost 600 of the 1,800 bookings, a third. The unbounded queue lost nothing and recovered in 199 s, matching 600 / (5 − 2) = 200 s. The 300-message queue recovered faster because it had less to drain, but it dropped 302 tickets: the 300 that did not fit during the outage, and 2 more in the first second after it, because that second's bookings arrived before the worker began draining. Figure 9.2 plots both queues, with time in seconds across and the number of SMS waiting up.

![Line chart of SMS waiting in the queue over 900 seconds, with the outage from 100 to 400 seconds shaded. The unbounded queue climbs to 600 when the provider returns and is back to normal 199 seconds later. The queue bounded at 300 stays flat at 300, drops 302 SMS and is back to normal 98 seconds after the outage.](../images/ch09-figure-9-2.svg)

**Figure 9.2.** Queue depth through the outage. The bounded queue recovers sooner, but it drops 302 messages to do so. Source: lab ch09_sync_vs_async, `python -m labs.ch09_sync_vs_async.outage_lab`.

*When your result differs.* The outage and the arrivals are scripted, so 600 failed bookings and a drain within 2 seconds of 200 s must repeat exactly. A different count means the outage length or the arrival rate was edited.

*Limits of the lab.* It runs a toy queue and a fake provider in one process. It cannot show a broker that crashes, messages delivered twice or a provider that fails only some calls.

*Check your work.*

- [ ] My synchronous run failed 600 bookings and the unbounded queue failed none.
- [ ] My drain time is within 2 seconds of the formula.
- [ ] In step 4 I predicted the new drain time before running it.
- [ ] I can argue for one choice in step 5.

## 9.8 Exercises: Recall the ideas, size a backlog, extend the lab

The answers are under Chapter 9 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. A request synchronously depends on 5 services, each 99.95% available. What is its availability?
2. Why must queue consumers be idempotent?
3. An outage lasts 10 minutes, messages arrive at 50 per second, and consumers handle 60 per second. How long does draining take?

*Apply*

4. Orders arrive at 4 a second. The notification provider is down for 120 s and sends at most 10 a second when it is back. How many orders fail if the call is synchronous? With a queue, what is the backlog at recovery and how long does it take to drain?

*Extend the lab*

5. Add consumer crashes: each sent SMS has a 1% chance that the worker crashes before acknowledging it, so it is delivered again. Count duplicates, then deduplicate them with a booking id.
6. Make arrivals random (Poisson, mean 2 per second) instead of exactly 2. How much larger must the queue be to drop nothing in 99 of 100 runs?
7. Add a dead-letter queue: an SMS that fails 3 times moves aside instead of blocking the queue.

*Diagnose*

8. A team moves SMS sending behind a queue and says: "Now an overload can never fail a booking." Messages arrive at 50 a second and the consumers handle 40 a second. Find the error and give the backlog and the wait of the newest message after one hour.

*Interview question*

9. "Walk me through what happens, end to end, when a passenger books a bus seat in your design. Which steps are synchronous, which are asynchronous, and what does the user see if the mobile-money operator, the conductor's manifest system or the SMS provider is down?"

*Write your own*

10. Think of a message your workplace sends after serving somebody: a receipt, a result, a reminder. Put it behind a queue. Estimate arrivals an hour, the longest outage and the sending rate, then calculate the backlog and the drain time, and choose a queue bound with a reason.

## 9.9 Design record: A communication decision record for the bus booking workflow

A passenger waits for the fare to be collected and for nothing else. That is the first row of Table 9.3, a **decision record** (template in Appendix A). The other rows deal with the SMS: the lab's peak backlog of 600 sets the queue bound at 700, and a full queue drops the message, not the booking.

**Table 9.3.** Communication decision record for the bus booking workflow

| Step | Style | Reason | Revisit when |
| --- | --- | --- | --- |
| Collect the fare | Synchronous | The passenger needs the answer before "booked" | Never |
| Send the SMS ticket | Asynchronous, through a queue | From the lab, a queue lost no bookings in a 5-minute outage | The ticket must arrive before the seat is held |
| Queue bound | 700 messages (300 s at 2 a second is 600, plus a margin) | Covers the 5-minute outage we want to absorb, with room for uneven arrivals | Outages grow beyond 5 minutes |
| Queue full | Drop the SMS, raise an alert, keep the booking | A lost SMS costs less than a failed booking | Tickets can never be re-sent |
| Consumer | Idempotent, keyed by booking id | Most queues deliver at least once | The SMS provider itself refuses a repeated booking id |
| Alert | Age of the oldest message over 120 s (assumption) | Depth alone does not say how long people wait | Drain time is measured in production |

Mark the steps of your own request that the user is really waiting for. For every other step, multiply your arrival rate by the longest outage you accept, then add a margin for uneven arrivals: that is the size of queue you need.

## 9.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Standard queues in Amazon Simple Queue Service (SQS) deliver a message at least once and do not promise order, so consumers must handle duplicates. Kafka keeps messages in a log that consumers read at their own pace, which suits replay. Chris Richardson's outbox pattern, described on microservices.io, writes the message to the same database as the booking and publishes it afterwards.

*Review checklist.*

- Is every synchronous call one the user is actually waiting for?
- Does every queue have a bound chosen from the outage you want to absorb?
- Is every consumer idempotent?
- Do you alert on the age of the oldest message?
- Is the database write and the publish done with an outbox?
- Do you know the drain time after an outage, not only the peak depth?

*Failure stories.* The chapter's own story, 600 bookings lost in a five-minute SMS outage, is an illustration built for this book, not a reported incident. No outside incident is cited. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Amazon SQS documentation on standard queues and at-least-once delivery. Chris Richardson, "Transactional outbox", microservices.io. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, [Chapter 11](ch:11).

## 9.11 Summary: Keep the answer synchronous and size the queue for the outage

- Synchronous calls couple services in time; availability multiplies along the chain.
- A queue lets the producer succeed while the consumer is down, at the price of delay.
- Backlog after an outage is λT; draining takes λT / (μ − λ).
- Bound queues deliberately and decide between back-pressure and dropping.
- Consumers must be idempotent, because delivery is at least once.

Further reading: Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns*, Addison-Wesley, 2003. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on streams.
