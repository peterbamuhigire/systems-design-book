# Chapter 83 answer key

Run `python -B -m labs.ch83_operations.operations`.

| Item | Result |
|---|---|
| Error budget, 99.5 per cent over 30 days | 43,200 minutes x 0.5 per cent = 216 minutes |
| Fault, alert, restore | fault at minute 10, alert at minute 12 (two bad minutes in a row), restored at minute 118 |
| Bad minutes | 108, which is 50 per cent of the budget |
| Runbook | five steps in order take 106 minutes and restore service; skipping any step, or reversing the order, does not |
| Alert rule | fires on error rate above 2 per cent, not on CPU |
| Review | roles, timeline and one action with an owner; no blame wording |
| Safe migration order | add column, write both, backfill, read new, drop old |
