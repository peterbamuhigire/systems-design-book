# Chapter 88 answer key

Run `python -B -m labs.ch88_sagas.sagas`.

| Item | Result |
|---|---|
| Happy path (loan of 500,000 from a pool of 1,000,000) | pool 500,000, reserved 0, outbound 500,000; one loan active; one notice; status "Loan paid out" |
| Injected failures | 30 cases: 5 steps x 3 modes (before, after, timeout) x transient (once) or permanent; 0 inconsistent end states |
| Transient fault at any step | absorbed by one retry; one send only, because every effect carries a key |
| Permanent fault at eligibility, reserve, send or record | status "cancelled"; pool back to 1,000,000; compensation runs in reverse order (record, send, reserve), including the step that failed |
| Permanent fault at notify | money stays out; status "done_notice_pending"; a late notice cannot be sent twice (keyed) |
| Paper step 6 (reversing entry) | the undo of send adds an entry that moves the sent amount back from outbound to reserved, and the undo of reserve then moves it to the pool; the original send entry stays, and nothing is deleted |
| Retry budget | attempts at a failing step = retries + 1 (3 by default) |
| Same loan run twice | no change: the second run finds every key used |
| Choreography against orchestration | same final accounts; 5 places know the flow against 1; rule: choreography only for 3 steps or fewer across 3 or more teams |

Why compensation includes the failing step: a timeout or an "after" failure may have done the work. An undo that does nothing when there is nothing to undo is safe; a missing undo loses money.

## Exercise answers (Chapter 88)

1. An unknown outcome is what the caller knows after a timeout: the work may or may not have been done. It is not a failure, because treating it as one can repeat the effect. Ask again with the same step key.
2. A deleted entry leaves no history, and a second undo may remove something it should not. A reversing entry keeps the history and is safe to add once per key.
3. A step key stops a retry from repeating the effect, so the money is sent once.
4. The undos for record, send and reserve run, in that order, including record, the step that failed. The pool returns to 1,000,000.
5. The money is already out and the loan is paid, so cancelling would be false. The status is "Loan paid out, notice will follow".
6. A conductor (orchestration) puts the flow in one place; events only (choreography) leave it spread over the teams. Choreography fits three steps across five teams. At six steps and one team, orchestration fits.
7. "Loan cancelled, money returned". That status is true at that moment: the undo has run and the pool is back to 1,000,000.
8. One attempt, because there are no retries; the flow cancels and the reserve is undone.
9. Orchestration.
10. A fresh key each time makes every retry look like a new payment, so if the first attempt did go through, the customer is charged twice. The retry must reuse the same step key, so the provider can see it is the same request and return the first result.
11. A saga is durable but not isolated. Each committed step is permanent, yet other readers can see the half-done state, for example money reserved but not sent, until the flow ends or is undone. A transaction hides that state. Two-phase commit would hide it too, but it blocks every party if the coordinator fails, so it does not suit calls across providers.
12. Treat it as an unknown outcome. Ask the provider with the same key, record the answer, and undo only if the provider refuses.

## Write your own

13. A good answer has a key for each step, an undo for each effect (or a reason there is none), and an end state where the money and the status agree.

   Sample: order 17 for a uniform. The steps are: write the order, take a deposit of 20,000 shillings, pay the cloth supplier 12,000, sew, and tell the customer. The supplier's payment times out, so the tailor asks again with the same reference, "17-cloth". The supplier refuses. The undos run in reverse: reverse the 12,000 if it was recorded, refund the 20,000, close the order. The till is back where it started, and the customer reads "Order cancelled, deposit returned".

   The common mistake is to pay again under a new reference, which can pay the supplier twice.
