# Chapter 9 answer key: Synchronous vs asynchronous communication

## Lab steps

- **Step 2.** Synchronous: 2 x 300 = 600 failed bookings. Queue peak: 600.
- **Step 3.** Measured 199 s; formula 600 / (5 - 2) = 200 s.
- **Step 4.** With `--sms-capacity 3 --duration 1200`: the formula gives 600 / (3 - 2) = 600 s and the run measures 597 s, ten minutes of late SMS tickets after a five-minute outage. Without `--duration`, the run stops before the queue drains and prints None.
- **Step 5.** For a bus company a lost SMS is better than a failed booking: the booking (the seat and the fare) succeeds, and the ticket can be re-sent from the booking record or shown at the counter. For a payment instruction, you would choose back-pressure instead.
- **Step 6.** Doubling the drain rate (to 10 a second) while the backlog is over 100 brings the system back to normal 94 s after the outage instead of 199 s: the first 500 messages drain at 10 - 2 = 8 a second (about 63 s), the last 100 at 5 - 2 = 3 a second (about 33 s).

## Recall

1. 0.9995^5 = 99.75%.
2. Most queues deliver at least once: a consumer that crashes after doing the work but before acknowledging gets the message again.
3. Backlog = 50 x 600 = 30,000; drain = 30,000 / (60 - 50) = 3,000 s, 50 minutes.

## Apply

4. Synchronous: 4 x 120 = 480 orders fail. With a queue, none fail, the backlog at recovery is 480, and it drains at 10 - 4 = 6 a second: 480 / 6 = 80 s. The common wrong answer is 480 / 10 = 48 s, which forgets that new orders keep arriving while the backlog drains.

## Extend the lab

5. Measured with `python -m solutions.ch09_sync_vs_async.extensions`: with a 1% chance of a worker crashing after sending but before acknowledging, 1,813 SMS go out for 1,800 bookings: 13 duplicates (0.7%). Recording the booking id as sent before acknowledging, and skipping ids already recorded, brings it to 1,800 and 0. A crash between sending and recording can still duplicate; that window is much smaller.
6. Measured: with exactly 2 bookings a second the backlog peaks at 600. With Poisson arrivals, over 100 runs, the peak has median 606, and the 99th of 100 runs needs 653 (the worst 654). Size the queue for about 660, not 600.
7. Measured: with 0.1% of numbers malformed and no dead-letter queue, the first bad message stays at the head and blocks everything behind it: 668 SMS sent and 1,132 stuck in the queue. Moving a message aside after 3 failed attempts sends 1,799 and dead-letters 1. Alert on the dead-letter queue's size.

## Diagnose

8. A queue moves the failure, it does not remove it. The backlog grows by 10 a second, so after 3,600 s it holds 36,000 messages, and a message that joins now waits 36,000 / 40 = 900 s (15 minutes) before it is sent; with a bounded queue, messages are refused once it is full. The consumers must handle at least the arrival rate on average, or the system needs load shedding or back-pressure. The common wrong answer is "the queue absorbs the spike": it absorbs a spike only when the average consumer rate is above the average arrival rate, so that it can drain.

## Interview question

9. Synchronous: check that the seat is free and hold it (the passenger needs the answer), collect the fare by mobile money with an idempotency key (Chapter 6), and write the booking. Asynchronous, via an outbox (Chapter 44) and a queue: the SMS ticket, the manifest update for the bus conductor, and analytics. If the mobile-money operator is down: the booking cannot complete, so tell the passenger and release the seat hold after a timeout. If the SMS provider or the manifest system is down: the booking succeeds and messages wait in the queue; the passenger sees "booked, your ticket is on its way".

## Write your own

10. A good answer contains: (a) the arrival rate, the sending rate and the outage in the same unit; (b) backlog = arrivals x outage, and drain time = backlog / (sending rate - arrivals); (c) a bound above the backlog, and what happens when the queue is full.

    Sample: a shop sends 30 receipts an hour, the internet can be off for 3 hours, and the phone sends 120 an hour when it is back. The backlog is 30 x 3 = 90 and the drain takes 90 / (120 - 30) = 1 hour. A bound of 120 leaves about a third spare. When it is full, the shop prints the receipt and still completes the sale.

    The common mistake is to divide by 120 and answer 45 minutes. New receipts keep arriving while the queue drains.
