# Chapter 55 answer key: Back-to-school flash sale

## Lab steps

- **Step 2.** With 500 bags and 20,000 buyers in the first second, reading the stock and writing back (what I read − 1) 5 ms later promises a bag to all 20,000 buyers and leaves the stock showing 301: each write overwrites the others made since the read (lost updates). A conditional update that decrements only while the stock is above 0 promises exactly 500 and shows 0. In the hour-long sale where 30% of carts are abandoned, holds that never end sell 355 bags and turn 1,500 buyers away; a 10-minute hold sells all 500 with no late payments; a 3-minute hold, shorter than most payments (2 to 8 minutes), sells 216 and refuses 1,203 payments. Of 10,000 checkouts, running without compensation leaves 1,229 bags stuck and 244 buyers charged without an order; a saga leaves none, but a plain retry after a payment timeout still charges 226 buyers twice; with an idempotency key on the retry, none.
- **Step 3.** With `--buyers 1000 --hold-min 5`: read-then-write still promises 1,000 bags for 500; a 5-minute hold sells 489 and refuses 492 payments.

## Recall

1. Two buyers read the same stock, both decide there is a bag, and the second write overwrites the first; doing the check and the decrement in one atomic statement (or under a lock) prevents it.
2. A bag held for an abandoned cart cannot be sold; an expiring hold returns it to sale. The hold must outlast a normal payment: too long and abandoned carts keep bags off sale (355 sold with holds that never end); too short and paying customers are refused (a 3-minute hold refuses 1,203 payments). About 10 minutes here.
3. A saga is a sequence of local steps, each with a compensating step; when a step fails, the compensations of the completed steps run in reverse order. A payment retry after a timeout can charge twice; sending the same idempotency key lets the provider recognise the repeat and return the first result, so the buyer is charged once.

## Apply

4. Read-then-write: all four buyers read 3 and each writes 3 − 1 = 2, so 4 bags are promised for 3 and the stock shows 2. Conditional update: A takes 3 to 2, B takes 2 to 1, C takes 1 to 0 and D is refused, so 3 bags are promised and the stock shows 0.

## Extend the lab

5. Measured with `python -m solutions.ch55_flash_sale.extensions`: 20,000 buyers in one second with 0.1 ms between read and write still promise 1,523 bags; with 1 ms, 10,545. Even 600 buyers spread over a minute, with 5 ms, promise 531. Any gap between read and write can oversell; only an atomic update is safe.
6. Measured: holds of 5, 8, 10, 15 and 30 minutes sell 489, 500, 500, 499 and 454 bags, refusing 492, 0, 0, 0 and 0 late payments. The hold must cover the slowest payment (8 minutes here); much longer keeps abandoned bags off sale.
7. Measured, 2,000 checkouts for 500 bags: reserving first and then charging sells 500 with no refunds (buyers are told "sold out" before paying); charging first sells 500 and needs 1,300 refunds. Put the step most likely to fail, and cheapest to undo, first: reserving before charging minimises compensation (0 refunds against 1,300).

## Diagnose

8. The hold only stops abandoned carts from keeping bags off sale; it does nothing about two buyers who read the same stock. Check then decrement in two statements still lets buyers overwrite each other (Lab step 2: 301 left on show for 500 bags). The check and decrement must be one atomic conditional update; the hold is a separate fix for a separate problem.

## Interview question

9. Before the sale, the bag's stock is loaded into a store that supports atomic conditional decrements, split into a few buckets if one key is too hot (Chapter 51). Arriving buyers pass a waiting room and rate limiter (Chapter 37) so only as many as there are bags (plus a margin) reach checkout. Checkout is a saga run by an orchestrator: reserve with a 10-minute hold, charge mobile money with an idempotency key, book delivery; each step has a compensation, and the saga's state is stored so a crash resumes it. Expired holds return bags to stock; static pages and images come from a CDN, and the order confirmation goes out through a queue.

## Write your own

10. A good answer contains: (a) a trace with times that shows who reads and who writes; (b) the number promised and the stock shown at the end for both methods; (c) a hold time based on how long buyers take to pay.

Sample: a taxi has 2 seats left and agents at three stages read "2" within the same minute. With read-then-write all three write 1, so 3 seats are promised and one passenger is left behind. With the conditional update the stock goes 2, 1, 0 and the third agent is refused. Most passengers pay within 10 minutes, so an unpaid seat is released after 15.

The common mistake is to have the agents check the stock a second time before writing. That makes the gap shorter but does not close it; the check and the write must be one step.
