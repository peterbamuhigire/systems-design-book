# Chapter 44 answer key: Tricky patterns in a mobile-money agent network

## Lab steps

- **Step 2.** With a 1% chance of a crash at each step, writing the ledger and then publishing the message commits 9,902 of 10,000 cash-ins and never announces 109 of them: the process died between the two writes. The outbox (the message written as a row in the same database transaction, published later by a relay) commits 9,896 and announces every one, 107 of them twice, because the relay sometimes crashed after publishing and before marking the row as sent. With `--crash 0.05`: 448 never announced against 0 with the outbox (471 announced twice).
- **Step 3.** When worker A freezes for 40 s in the middle of writing a settlement batch, its lease expires at t=120. B finds that half-minute not settled and settles it, then carries on with the later ones; A wakes and writes the same half-minute again. With the lease alone, 8 batches are written and one period is settled by both workers. With fencing tokens, the store refuses A's late write carrying token 1 after it has seen B's token 2: 7 batches, no period settled twice.
- **Step 4.** With 1,200 notifications a second and a gateway that sends 1,000, an unbounded queue ends the minute with 12,000 waiting and the last message waiting 13 s. Bounded at 1,000, the queue tells the producer to slow down: 12,000 are refused for later retry, and nothing waits more than 1 s. With `--bound 5000`: 4,000 still queued, 8,000 refused, at most 5 s.
- **Step 5.** Of 50,000 balance lookups with 2% stalling for 200 to 800 ms, one request each gives p50 9.1 ms, p99 509.2 ms and p99.9 770.4 ms. Asking a second replica if the first has not answered after 30 ms gives p99 39.2 ms and p99.9 46.0 ms for 2.1% extra requests. With `--hedge-ms 15`, p99 24.1 ms for 6.6% extra.

## Recall

1. Writing to the database and then to a message bus can stop between the two; the outbox writes the message into the database in the same transaction, and a relay publishes it at least once.
2. A lease can expire while its holder is paused, and the holder cannot tell. Each new lease carries a higher token; the store refuses writes with a token lower than one it has seen.
3. Back-pressure bounds the queue and pushes the excess back to the producer (slow down, retry later), so waits stay bounded; hedging sends a second request when the first is slower than usual and takes whichever answers first.

## Apply

4. With write-then-publish, a crash between the two writes loses the message: 20,000 / 500 = 40 receipts are never sent. With the outbox the message is already in the database, so none is lost; the relay's crash after publishing and before marking sends the same row again, about 20,000 / 500 = 40 receipts twice. The common wrong answer is that an outbox sends each message once; it sends at least once, so the receipt service must ignore a repeated transaction id.

## Extend the lab

5. Measured with `python -m solutions.ch44_agent_patterns.extensions`: at crash rates of 1% and 5%, the outbox announces 107 and 471 cash-ins twice; an SMS-receipt service that keeps the ids it has handled and skips repeats sends 0 receipts twice. At-least-once delivery needs idempotent consumers.
6. Measured: pauses of 10 s and 25 s cause no double settlement, because the lease (last renewed at 90, valid until 120) has not expired when A wakes; pauses of 40 s and 60 s cause one with the lease alone, and none with fencing. A lease protects only against pauses shorter than what is left of it.
7. Measured: hedging after 10, 20, 30, 50 and 100 ms gives p99 of 19.6, 29.2, 39.2, 59.2 and 109.2 ms, for 38.1%, 2.5%, 2.1%, 2.1% and 2.1% extra requests. Hedge at about the 95th to 98th percentile of normal latency: earlier adds much more load (38.1% at 10 ms) for a shorter tail.
8. Measured in step 4 of the lab (1,200 notifications a second against a gateway that sends 1,000): a bound of 1,000 pushes 12,000 back to the producers for later retry, and the longest wait is 1 s; a bound of 5,000 pushes back 8,000, with the longest wait 5 s. A larger bound refuses less but lets each message wait longer.

## Diagnose

9. A worker can pause (a long garbage-collection stop, a slow network call) for longer than the lease, wake up still believing it holds it, and write after a second worker has taken over. The lease expired but the first worker does not know. A fencing token fixes this: the store refuses any write carrying a token older than the newest one it has seen.

## Interview question

10. Record each cash-in and cash-out in the ledger with an outbox row in the same transaction; a relay publishes to the bus, and every consumer (receipts, commissions, fraud) is idempotent by transaction id. Run settlement under a lease with fencing tokens checked by the store. Put bounded queues between stages, with back-pressure to agents' apps ("busy, retrying") and to partner gateways. Hedge read-only lookups such as balances after the 95th-percentile latency, never transfers. Watch outbox lag, refused work and hedge rates.

## Write your own

11. A good answer contains: (a) the two steps and the point between them where the job can stop; (b) the volume times the interruption rate, for losses and for repeats; (c) the number or name by which the receiver ignores a repeat.

    Sample: a shop records 3,000 sales a month and is interrupted once in 200. Without an outbox about 15 receipts are never sent. With one, none is lost and, if the sender stops just as often, about 15 are sent twice; the phone or the clerk ignores the second because it has the same receipt number.

    The common mistake is to swap the steps and send the receipt first. An interruption then leaves a receipt for a sale that was never recorded.
