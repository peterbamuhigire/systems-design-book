# Chapter 46 answer key: A receipt-number generator for tax e-receipts

## Lab steps

- **Step 2.** With 4 threads making 20,000 IDs each on one till, a generator without a lock produced tens of thousands of duplicates on the build machine (58,208 of 80,000 in one run; the count varies from run to run because it depends on when threads switch, and it is high because the lab pauses on purpose between the read and the update): two threads read the same sequence number and both use it. With a lock around reading and updating the sequence, 80,000 IDs and 0 duplicates. With `--threads 2`, thousands of duplicates without a lock (19,000 in one run, 5,898 in another), 0 with one.
- **Step 3.** When the clock steps back 5 ms part-way through 60,000 IDs, ignoring it produces 15 duplicates (the same milliseconds are used again with the sequence restarting at 0) and 1 ID smaller than the one before; refusing to issue IDs until the clock catches up refuses 12 requests; waiting for the clock to pass the last time used produces no duplicates, refuses none, and waits 4 ms in all. With `--back-ms 50`: 150 duplicates, 147 refused, or 49 ms waited.
- **Step 4.** Sorting 50,000 receipts from 20 tills by ID, with perfect clocks, 16.9% sort after a receipt issued later, never by more than 1 ms (receipts in the same millisecond sort by till number). With clocks within ±20 ms, 79.1% and up to 39 ms out of place; within ±500 ms, 93.7% and up to 943 ms. IDs are ordered only to within the clocks' disagreement.
- **Step 5.** An ID made at 123,456 ms after the epoch on machine 7 decodes back to time 123,456 ms, machine 7, sequence 0.

## Recall

1. 41 bits of milliseconds since a chosen epoch, 10 bits of machine number and 12 bits of sequence: unique as long as machine numbers are unique and the clock never repeats a millisecond, and roughly sorted by time.
2. Two threads can read and increment the sequence at the same time; the read and the update must be one step (a lock or an atomic operation).
3. If the clock moves back, waiting until it passes the last millisecond used avoids reusing IDs; ignoring it creates duplicates.

## Apply

4. 6,000 servers need 13 machine bits (2^13 = 8,192; 12 bits give only 4,096). 2,000 IDs a millisecond needs 11 sequence bits (2^11 = 2,048; 10 bits give 1,024). That leaves 63 - 13 - 11 = 39 time bits, which last 2^39 ms, about 17.4 years. The common wrong answer is to keep 41 time bits: 41 + 13 + 11 = 65 bits, which does not fit in a signed 64-bit integer. The choices are fewer years, fewer servers or IDs per millisecond, or a wider ID.

## Extend the lab

5. Computed with `python -m solutions.ch46_receipt_ids.extensions`: 41 bits of milliseconds last 69.7 years from a 2026 epoch, until 2096; 10 bits allow 1,024 machines; 12 bits allow 4,096 IDs per millisecond on each, 4,096,000 a second. More tills need more machine bits, taken from the sequence or the time.
6. Measured: two tills misconfigured with the same machine number, issuing at the same pace, produce 50,000 duplicates among 100,000 IDs: every ID one makes, the other makes too. Machine numbers must be handed out by one authority (leased from a registry, or derived from the till's registration) and checked at start-up.
7. Measured: asking for 40,000 IDs at 10,000 a millisecond gives 40,000 unique IDs spread over 10 ms; the generator ran out of sequence numbers each millisecond and waited 9 ms in all for the clock. Above 4,096 a millisecond, callers wait.
8. Measured in step 4 of the lab: with clocks within 20 ms of true time, 79.1% of the 50,000 receipts sort after a receipt issued later, and by up to 39 ms. IDs are ordered only to within the clocks' disagreement, so do not use them to prove which receipt came first.

## Diagnose

9. The time bits order IDs only to within the tills' clock disagreement. Receipts from different tills with clocks a few tens of milliseconds apart can sort the wrong way round (Extend the lab 8). The ID shows roughly when and where a receipt was made, not which came first. To prove order, use one counter per till, or a trusted server's time.

## Interview question

10. Give each till (or receipt server) a machine number leased from the tax authority's registry; generate 64-bit IDs locally from a millisecond clock, the machine number and a sequence, under a lock, waiting when the clock steps back or the sequence runs out, and refusing to start if the clock is far behind the last ID issued. Store the last time used so a restart cannot reuse it. If the law requires gapless numbers per business, keep a separate counter per till, reserved in blocks, and record voided receipts so gaps are explained. Print the ID as a short code with a check digit on the receipt.

## Write your own

11. A good answer contains: (a) bits for each part, with the total; (b) the lifetime from the time bits, and the receipts per till per second from the sequence bits; (c) a rule for a clock that goes back.

    Sample: 12 tills need 4 bits (16 values). Time in seconds with 30 bits lasts about 34 years, and 3 sequence bits allow 8 receipts a second for each till, 37 bits in all. If its clock goes back, a till keeps using the last time it issued until the clock catches up.

    The common mistake is to give the time too few bits. With 20 bits of seconds the numbers would repeat after about 12 days.
