# Chapter 85 answer key

Run `python -B -m labs.ch85_design_review.design_review`.

| Item | Result |
|---|---|
| Planted gaps in the SMS reminder design | no alternative; undeclared assumption (phone numbers are Ugandan mobile numbers); no non-goal; no failure plan |
| Clean version | reports no gaps |
| A card that lists "no non-goal", "no failure plan" and "slow database" | 2 found, 2 missed, 1 false alarm |
| Walkthrough | four roles (author, reader, scribe, chair), four different people |
| Debt register | every row needs a cost and a trigger; costliest first |
| Decisions | `provisional` or `firm`, nothing else |

## Chapter 85 exercises (template form)

1. Author presents and does not defend; reader works through the card and asks; scribe writes every gap down; chair keeps time and the talk on the design.
2. A provisional decision is acted on while a named fact is unknown; a firm decision is settled and reopened only on a new fact.
3. Without a trigger nothing says when to repay, so the debt is never repaid.
4. It fails "Is at least one alternative written down?". Add at least one other option and a sentence on why this one wins.
5. An undeclared assumption. It is found by asking what else the design relies on, such as network stability, that the assumptions list omits.
6. `{'found': 4, 'missed': 0, 'false_alarms': 0}`: all four listed gaps are planted.
7. `['two roles held by the same person']`.
8. It rejects the status with "status must be provisional or firm", because a decision must be one of the two.
9. Agreement is not a fact. A decision is firm only when the fact that settles it is known (for example, a gateway test that reaches foreign numbers); until then it stays provisional, with that fact named and an owner and a date to find it.
10. Run the card first on the decision, alternatives, assumptions, non-goals and failure plan; write each gap down; say what was not covered; mark the open decisions provisional.

## Write your own

11. A good answer contains: (a) ten answers of yes, no or unknown, with the noes and unknowns counted as gaps; (b) questions put to the plan and not to the person; (c) one shortcut with a cost score and an event that says when to repay it.

   *Sample, a school trip.* Four yes, three no and three unknown make 6 gaps. The largest is no failure plan: nobody has said what happens if the bus does not come. Shortcut: permission slips are collected on paper; cost to repay 3; trigger, more than 60 pupils sign up.

   *Common mistake:* writing yes because the answer was given aloud. If it is not written in the plan, the answer is no.
