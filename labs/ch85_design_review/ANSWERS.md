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
