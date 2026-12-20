# F2 answer key

Each requirement has a verb, a number, a measure and a target (see `REQUIREMENTS`
in `requirements.py`).

| Wish | Requirement | Measure | Target |
|---|---|---|---|
| Quick | R1 completes a payment in under 30 seconds | p95 time | 30 seconds |
| Never lose money | R2 records every confirmed payment | confirmed minus recorded | 0 in 10,000 |
| Proof of payment | R3 SMS receipt within 60 seconds | share sent in time | 99 percent |
| Last-day rush | R4 survives 500 payments in a minute | payments per minute | 500 |
| Up-to-date list | R5 list shows a payment within 5 minutes | delay | 5 minutes |

Decision: mobile money only. Options considered: mobile money only, mobile money
and cards, do nothing. Revisit after one term.

Exercise 5 (sixth requirement): any requirement with a verb and a number passes, for
example "R6 the bursar's list loads in under 3 seconds" for the bursar, who needs a list that is
right and recent. Wrong answer: "the list should be easy to read", which has no number.
