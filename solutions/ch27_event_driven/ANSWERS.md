# Chapter 27 answer key: Event-driven architecture

## Lab steps

- **Step 2.** 1,000 orders produced 4,154 events: 34 payments failed, 104 orders found no rider, 28 deliveries failed. There are 132 refunds, one for each order that was charged and then failed (104 + 28), and 28 rider releases, one for each failed delivery. 834 parcels were delivered.
- **Step 3.** With deduplication by event ID, the 34 duplicate deliveries change nothing: the wallet total is 5,838,000 shillings, exactly 834 × 7,000, and no rider's busy count is wrong.
- **Step 4.** With `--no-dedupe`, the same 34 duplicates make the wallet total 5,866,000, wrong by 28,000 shillings, and leave 10 riders with a wrong busy count. Replaying the log into fresh read models gives 5,838,000 and 0 wrong riders: the log was right all along; only the read models were wrong.
- **Step 5.** With `--duplicate-rate 0.05`, there are 211 duplicate deliveries. Deduplicated, the books are still exact. Without deduplication, the wallet is wrong by 245,000 and 28 riders' counts are wrong.
- **Step 6.** With `--rider-availability 0.6`, 391 orders find no rider, 402 are refunded and only 562 are delivered. The compensations still balance: the wallet equals delivered orders × 7,000.
- **Step 7.** Charge: the compensating step is a refund (`PaymentRefunded`). Assign a rider: release the rider (`RiderReleased`). Deliver: the last step, so it needs none, because no later step can fail. A failure after step 2 runs the compensations in reverse order (release, then refund), then emits `OrderCancelled`. Each compensation must be idempotent by order ID.

## Recall

1. A saga is a sequence of local steps, each with a compensating step that undoes its effect if a later step fails; it replaces one distributed transaction with steps that are each atomic on their own.
2. With orchestration, one coordinator tells each service what to do next; with choreography, each service reacts to the others' events. Orchestration keeps the flow in one place; choreography couples services less but spreads the flow across them.
3. The log is the record of what happened. Read models are derived from it, so a wrong or new read model can be rebuilt by replaying the log from the start (or from a snapshot).

## Apply

4. Delivered orders are 1,000 - 40 - 60 - 50 = 850, so the wallet should hold 850 x 5,000 = 4,250,000 shillings. Refunds were made for the orders charged and then failed: 60 + 50 = 110. The common wrong answer is 960 x 5,000 = 4,800,000, which counts every charged order and forgets that the 110 refunds are later facts that take money back out.

## Extend the lab

5. Measured with `python -m solutions.ch27_event_driven.extensions`: if each refund call fails 10% of the time, a saga that gives up after one try refunds 122 of the 132 orders it owes; retrying until success refunds all 132, in 145 calls. Retrying is safe only because the refund is keyed by the order ID, so a refund that succeeded but was not acknowledged is not paid twice.
6. Measured: if the bus delays 2% of events by up to 10 places, a status read model where the last event wins shows the wrong status for 14 orders (an old "OrderPlaced" arriving after "Delivered"). Ignoring any event older than the last one applied for that order brings it to 0.
7. Measured: with a snapshot every 1,000 events, a restart replays only the last 154 of 4,154 events and reaches exactly the same state as a full replay.

## Diagnose

8. A saga has no rollback. The charge was committed in the payment service, so undoing it needs a new forward step, a compensating refund, which goes through the bank's own timing (hence two days). The refund must be idempotent by order ID so a retry does not refund twice, as the lab's retrying saga shows.

## Interview question

9. Model the delivery as an orchestrated saga: charge the wallet, assign a rider, deliver, each step recording an event in an append-only log, and each with a compensation (refund, release the rider, return the parcel). Make every step and compensation idempotent by order ID, because the bus delivers at least once; retry compensations until they succeed, and alert on sagas stuck in one state too long. Build the rider-availability view, wallet balances and customer order status as read models fed from the log, deduplicated by event ID and ordered per order by a version number; rebuild any of them by replay after a bug. Keep the log long enough to replay, with periodic snapshots so restarts are fast.

## Write your own

10. A good answer has the steps in order with the person who owns each, a compensating step for every effect, run in reverse order, and a total worked out from the bookings that succeeded.

   Sample: a school trip costs 30,000 shillings. The bursar takes the payment, the driver gives a seat and the hostel adds a name. Of ten bookings, one finds no seat and one finds the hostel full. The first needs a refund. The second needs its seat released and then a refund. The accounts show ten payments and two refunds, 300,000 - 60,000 = 240,000 shillings, which is 8 x 30,000.

   The common mistake is to cross out the failed payments. The money did come in, so the refund is a new entry.
