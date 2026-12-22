---
title: "An online shop's back-to-school flash sale"
description: "Sell 500 bags to thousands of buyers in one second without overselling or charging twice: atomic stock, expiring holds and a checkout saga."
chapter: 55
part: 6
needs: [37, 44, 51]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 37](ch:37) (a rate limiter protects a hot path), [Chapter 44](ch:44) (a retried action must be safe to repeat) and [Chapter 51](ch:51) (one hot row can be split into several). You will meet: cart hold. Time: about 1.5 hours to read, 1 hour for the lab.*

![Eight school bags are piled on a table in front of a row of shops. Behind the table stands a crowd of parents, and most of them hold up a phone. There are more people than bags.](../images/ch55-opening.svg)

**Opening picture.** Eight bags and a crowd: the online sale in small. Five hundred bags, thousands of parents, and everyone presses Buy at the same second.

## 55.1 The problem: Sell 500 bags to thousands of buyers in one second without overselling, locking or charging twice

The week before term starts, an online shop announces 500 school bags at half price from 08:00. Thousands of parents open the app at 07:59 and press Buy in the same second. The shop must not promise more bags than it has, must not lock bags away in carts that parents abandon, and must not charge a parent's mobile-money wallet for a bag that will never arrive, or charge it twice.

Inventory under contention, holds that expire and a checkout that spans three systems (stock, payment, delivery) are the heart of any flash sale. The question: how do we sell exactly 500 bags to thousands of buyers in one second, hold carts without locking stock and charge each parent once?

## 55.2 Learning goals: Decrement stock atomically, expire holds and run checkout as a saga

By the end of this chapter you will be able to:

- show how read-then-write oversells and fix it with an atomic conditional update;
- decide how long a cart hold lasts, balancing abandoned carts against paying customers;
- design a checkout as a saga with compensating steps;
- make payment retries safe with an idempotency key;
- order a saga's steps to minimise compensation.

## 55.3 Core ideas: An atomic conditional update, a hold that expires and a saga with undo steps

*Lost updates.* A buyer's request reads the stock, decides there is a bag and writes back one less. If another request read the same stock in between, one write overwrites the other and two buyers get one bag. The check and the decrement must be one atomic step: `UPDATE stock SET n = n - 1 WHERE item = ? AND n > 0`, then see whether a row changed.

**Cart hold.** A claim on one item while its buyer pays, ended by payment or a timer. A hold that never ends locks bags in abandoned carts; one that ends before a normal payment completes refuses paying customers.

*Sagas.* Checkout spans stock, the mobile-money provider and the delivery service; no single transaction covers them. A saga runs the steps one at a time and gives each a compensating step. When a step fails, the compensations of the steps already done run in reverse order.

This is drawn in Figure 55.1.

![Three checkout steps run from left to right: reserve stock and take payment succeed, and book delivery fails, marked with a cross. Under each step stands its compensation: release stock, refund and cancel delivery. After the failure a dashed path runs back from right to left: first refund, then release stock. Cancel delivery is drawn in dashes and is not needed, because no delivery was booked.](../images/ch55-figure-55-1.svg)

**Figure 55.1.** When a step of a checkout saga fails, the finished steps are undone in reverse order. No delivery was booked, so only the payment and the stock need undoing. Source: section 55.3.

*Idempotent retries.* A payment request can time out after the money has moved. Retrying with the same idempotency key lets the provider recognise the retry and not charge again ([Chapter 44](ch:44)).

*Takeaway.* Make the check and the decrement one conditional update, expire holds on a timer, and undo finished saga steps in reverse, so no bag is sold twice or charged twice.

## 55.4 Worked example: Read-then-write promises three bags where two are left; the conditional update promises two

Two bags are left; three buyers A, B and C read the stock 1 ms apart and write 5 ms after reading. Table 55.1 follows both methods.

**Table 55.1.** Read-then-write promises three bags; the conditional update promises two

| Time (ms) | Read-then-write | Conditional update |
| --- | --- | --- |
| 0, 1, 2 | A, B and C each read 2 | A, B and C each read 2 |
| 5 | A writes 2 − 1 = 1 | A: 2 > 0, so 2 → 1 |
| 6 | B writes 2 − 1 = 1 | B: 1 > 0, so 1 → 0 |
| 7 | C writes 2 − 1 = 1 | C: 0, refused |
| Result | 3 bags promised; stock shows 1 | 2 bags promised; stock shows 0 |

Read-then-write promised three bags and still shows one left. The conditional update checks the stock as it is at the moment of writing.

*Steps to check the table.*

1. At 0, 1 and 2 ms, A, B and C each read a stock of 2; nobody has written yet.
2. Read-then-write: each writes 2 − 1 = 1, so three bags are promised and the stock shows 1.
3. Conditional update: A takes 2 → 1, B takes 1 → 0, and C finds 0 and is refused, so two bags are promised.

*Try it with.* Three bags are left and five buyers read the stock at the same time, then write. How many bags does each method promise, and what does the stock show?

## 55.5 Trade-offs in practice: Atomic update or lock, hold length, orchestrated or choreographed saga and step order

- *Atomic update or lock.* A conditional update is short; a lock held during payment would serialise every buyer. Choose a conditional update when the check and the change touch one row; use a lock only when several rows must change together.
- *Hold length.* Long enough for the slowest normal payment; any longer keeps abandoned bags off sale. When most payments finish within minutes, set the hold just past the slowest normal one; lengthen it only if payers on slow networks need more time.
- *Orchestrated or choreographed saga.* One orchestrator that calls each step is easy to follow and to resume; services reacting to each other's events have no centre but are harder to trace.
- *Step order.* Put the step most likely to fail and cheapest to undo first.

## 55.6 Common mistakes: Four ways a flash sale oversells, strands stock or charges twice

- *Checking stock in the app, then writing.* The gap between them oversells.
- *Holds without expiry.* The sale ends with bags in abandoned carts.
- *Charging before reserving.* Every buyer after the last bag needs a refund.
- *Retrying payments without a key.* A lost reply becomes a double charge.

## 55.7 The lab: Sell 500 bags safely

*Goal.* Sell 500 bags to 20,000 buyers in the first second with read-then-write and with a conditional update; hold bags in carts with no expiry and with expiring holds; run 10,000 checkouts with and without a saga and with and without idempotent retries.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch55_flash_sale/sale_lab.py` in the companion repository. Part A replays reads and writes in time order; in Part B 30% of carts are abandoned and payers take 2 to 8 minutes; in Part C 10% of payments are refused, 2% time out after charging and 3% of orders find no delivery slot. Random choices use a fixed seed.

The stock in Part A:

```python
def sell(stock=500, buyers=20_000, window_ms=1000, work_ms=5, method="read-then-write", seed=55):
    """Each buyer reads the stock when they arrive and writes it `work_ms` later.
    'read-then-write' writes (what I read - 1) if I read more than 0;
    'conditional' does UPDATE stock SET n = n - 1 WHERE n > 0 at write time.
    Returns (bags promised to buyers, stock shown at the end)."""
    rng = random.Random(seed)
    arrivals = sorted(rng.uniform(0, window_ms) for _ in range(buyers))
    events = []                                         # (time, kind, buyer)
    for i, t in enumerate(arrivals):
        events.append((t, 0, i))                        # read
        events.append((t + work_ms, 1, i))              # write
    events.sort()
    n, read, sold = stock, {}, 0
    for _, kind, i in events:
        if kind == 0:
            read[i] = n
        elif method == "read-then-write":
            if read[i] > 0:
                n = read[i] - 1  # overwrites whatever others wrote meanwhile
                sold += 1
        else:
            if n > 0:
                n -= 1
                sold += 1
    return sold, n
```

*Steps.*

1. Run `python -m labs.ch55_flash_sale.sale_lab`.
2. Compare bags promised in Part A; bags sold, buyers turned away and late payments in Part B; bad end states in Part C.
3. Fewer buyers and a shorter hold: `--buyers 1000 --hold-min 5`.

*Results to expect.* Table 55.2 gives the results (from the lab, default seeds).

**Table 55.2.** Lab results: sell 500 bags, hold carts and undo failed checkouts

| Run | Result |
| --- | --- |
| Part A, read-then-write | 20,000 bags promised; stock shows 301 |
| Part A, conditional update | 500 promised; stock shows 0 |
| Part B, holds never end | 355 sold; 1,500 told sold out |
| Part B, 10-minute hold | 500 sold; 1,294 told sold out; 0 late payments |
| Part B, 3-minute hold | 216 sold; 1,203 payments too late |
| Part C, no compensation | 1,229 bags stuck; 244 charged without an order; 226 charged twice |
| Part C, saga, plain retry | 0 stuck; 0 without an order; 226 charged twice |
| Part C, saga, idempotent retry | 0; 0; 0 |
| `--buyers 1000 --hold-min 5` | read-then-write: 1,000 promised; 5-minute hold: 489 sold, 492 too late |

Every read-then-write buyer was promised a bag; the conditional update promised exactly 500. A hold must outlast payment but not much longer. The saga leaves nothing stuck, and only the idempotency key stops double charges.

*When your result differs.* The buyers, abandoned carts and failures use a fixed seed, so Table 55.2 must match exactly. If it differs, check that you left `--buyers` and `--hold-min` at their defaults; only the last row changes them.

*Limits of the lab.* Arrival times, payments and failures are simulated. The lab has no real database, no mobile-money provider, no second product and no buyer who retries from a different phone.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can trace the worked example for read-then-write.
- [ ] I can say why holds that never end sell fewer bags.
- [ ] I can say which bad state the saga fixes and which the key fixes.

## 55.8 Exercises and review questions: Recall the mechanisms, trace a sale, extend the lab

The answers are under Chapter 55 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a lost update, and what one statement prevents it for stock?
2. Why must a cart hold expire, how long should it last, and what do abandoned carts and refused paying customers cost?
3. What is a saga, what happens when its third step fails, and how does an idempotency key make a payment retry safe?

*Apply*

4. Redo Table 55.1 for three bags left and four buyers A, B, C and D who all read before any of them writes. How many bags does each method promise, and what does the stock show?

*Extend the lab*

5. How small a gap between read and write still oversells? Try 0.1 ms and 1 ms with 20,000 buyers, and 5 ms with 600 buyers over a minute.
6. Try holds of 5, 8, 10, 15 and 30 minutes. Which sells most?
7. With 2,000 checkouts for 500 bags, compare reserving then charging with charging then reserving. How many refunds does each need, and which order of steps minimises compensation?

*Diagnose*

8. A team fixes overselling by checking the stock first and then decrementing in a second statement, and adds a 10-minute hold so the stock is safe. They say the hold prevents overselling. Find the error.

*Interview question*

9. "Design the checkout for a flash sale of 500 discounted items to tens of thousands of buyers paying by mobile money."

*Write your own*

10. Name something scarce that several people sell at the same time: taxi seats, exam places, concert tickets. Trace three sellers and two remaining items, first with read-then-write and then with a conditional update. State the oversell, then set a hold time and justify it.

## 55.9 Design record: A decision record for the flash sale

The artefact here is a decision record (template in Appendix A). Table 55.3 fills one from the lab results and the answer-key extensions.

**Table 55.3.** Decision record for the flash sale

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Stock | One atomic conditional update, `n = n - 1 WHERE n > 0` | Promises exactly 500 bags; read-then-write promises 20,000 and shows 301, and a gap of 0.1 ms still promises 1,523 (from the lab and `solutions/ch55_flash_sale/extensions.py`) | One row becomes too hot; split the stock into buckets ([Chapter 51](ch:51)) |
| Cart hold | 10 minutes | Sells all 500 with 0 late payments; 5 minutes sells 489 and refuses 492, 30 minutes sells 454 because abandoned bags stay off sale (from the lab and the answer-key extensions) | Payments take longer than 8 minutes, or most carts are abandoned |
| Checkout | A saga run by an orchestrator: reserve, charge, book delivery, each with an undo | Leaves 0 stuck bags and 0 charged without an order, against 1,229 and 244 without compensation (from the lab) | A step moves to a provider that cannot be undone |
| Step order | Reserve before charging | 0 refunds, against 1,300 when charging first (from the answer-key extensions) | Reserving becomes the slower or costlier step |
| Payment retry | The order id as the idempotency key | 0 charged twice, against 226 with a plain retry (from the lab) | The provider offers no idempotency key |

Now do the same for your own system.

## 55.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Open the sale behind a waiting room and a rate limiter, so that only as many buyers reach checkout as there are bags plus a margin ([Chapter 37](ch:37)). Store the saga's state after every step, so that a crash resumes it, and run a sweeper that returns expired holds to stock. Make every step safe to repeat ([Chapter 44](ch:44)), and send the confirmation through a queue after the order is saved. Serve the product page and images from a cache or content delivery network (CDN) so that the database sees only the Buy requests. Test with the mobile-money provider's sandbox, including timeouts after the charge, and reconcile the provider's statement against your orders each day.

*Review checklist.*

- Is the stock decremented by one atomic conditional update?
- Does every cart hold expire, and does it outlast the slowest normal payment?
- Does every saga step have a compensating step, and is the saga's state stored?
- Does the step most likely to fail and cheapest to undo come first?
- Does every payment retry carry the same idempotency key?
- Is the daily statement reconciled against orders?

*Failure stories.* The lab's own read-then-write counter read the stock and wrote it back 5 ms later: with 20,000 buyers in the first second it promised a bag to all 20,000 and showed 301 left (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD 1987 (long-lived transactions as steps with compensations). Chapter 44 covers idempotency keys and the outbox pattern.

## 55.11 Summary: An atomic update, an expiring hold and a saga with an idempotency key each remove one failure

- Decrement stock with one atomic conditional update.
- Hold items for as long as payment takes, then release them.
- Run checkout as a saga with compensations, and retry payments with an idempotency key.

Further reading: Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD 1987 (long-lived transactions as steps with compensations). [Chapter 44](ch:44) covers idempotency keys and the outbox pattern.
