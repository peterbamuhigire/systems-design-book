# Chapter 88 answer key

Run `python -B -m labs.ch88_sagas.sagas`.

| Item | Result |
|---|---|
| Happy path (loan of 500,000 from a pool of 1,000,000) | pool 500,000, reserved 0, outbound 500,000; one loan active; one notice; status "Loan paid out" |
| Injected failures | 30 cases: 5 steps x 3 modes (before, after, timeout) x transient (once) or permanent; 0 inconsistent end states |
| Transient fault at any step | absorbed by one retry; one send only, because every effect carries a key |
| Permanent fault at eligibility, reserve, send or record | status "cancelled"; pool back to 1,000,000; compensation runs in reverse order (record, send, reserve), including the step that failed |
| Permanent fault at notify | money stays out; status "done_notice_pending"; a late notice cannot be sent twice (keyed) |
| Retry budget | attempts at a failing step = retries + 1 (3 by default) |
| Same loan run twice | no change: the second run finds every key used |
| Choreography against orchestration | same final accounts; 5 places know the flow against 1; rule: choreography only for 3 steps or fewer across 3 or more teams |

Why compensation includes the failing step: a timeout or an "after" failure may have done the work. An undo that does nothing when there is nothing to undo is safe; a missing undo loses money.
