# F2 answer key

Each requirement has a verb, a number, a measure and a target (see `REQUIREMENTS`
in `requirements.py`).

| Wish | Requirement | Measure | Target |
|---|---|---|---|
| Quick | R1 completes a payment in under 30 seconds | p95 time | 30 seconds |
| Never lose money | R2 records every confirmed payment | confirmed minus recorded | 0 in 10,000 |
| Proof of payment | R3 SMS receipt within 60 seconds | share sent in time | 99 in 100 |
| Last-day rush | R4 survives 500 payments in a minute | payments per minute | 500 |
| Up-to-date list | R5 list shows a payment within 5 minutes | delay | 5 minutes |

Decision: mobile money only. Options considered: mobile money only, mobile money
and cards, do nothing. Revisit after one term.

Lab step 5 (sixth requirement): any requirement with a verb and a number passes, for
example "R6 the bursar's list loads in under 3 seconds" for the bursar, who needs a list that is
right and recent. Wrong answer: "the list should be easy to read", which has no number.

## Exercises in the chapter

Exercise 1: a verb that says what happens, and a number that says how much, how fast or how
many. Wrong answer: "a deadline". A date for the work does not test the system.

Exercise 2: payer, user, operator, maintainer and regulator. Wrong answer: stopping at the
user.

Exercise 3: it asks whether the deliverable of a stage is good enough. It opens the next stage
or sends the work back. Wrong answer: "it records that the stage is over". A gate can refuse.

Exercise 4: for example, "The app loads the balance page in under 3 seconds on 95 of every 100
visits". Measure: the 95th percentile of the time from tap to page. Target: 3 seconds. Both
numbers are assumptions. Wrong answer: "The app loads in 3 seconds", which does not say how
often or how it is measured.

Exercise 5: options: add cards next term, add cards for one class as a trial, do nothing. A
possible choice is the trial, because it shows the demand at a low cost. Revisit after one
term, if fewer than 5 parents in 100 use a card (an assumption). Wrong answer: two options and
no "do nothing".

Exercise 6: read the code; run it and change one number to see whether the output changes as
you predicted; test the failure cases, such as a timeout after the money has moved. Wrong
answer: "it ran without an error". Code can run and still lose money.

## Write your own

A good answer has a verb that says what the system does, a number with its unit, a measure that
someone could take with a watch or a list, and a test that can fail.

Sample: a clinic patient wishes that "the queue was shorter". Requirement: a patient sees a
nurse within 40 minutes of arriving on 9 of every 10 visits. Measure: the time from arrival to
the first meeting with the nurse. Target: 40 minutes. Test: write down both times for 20
visits. The requirement fails if more than 2 of the 20 waited longer than 40 minutes.

Common mistake: a number with no measure, such as "waiting is cut by 50%". Nobody can say what
it was before, so nobody can check it.
