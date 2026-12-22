# Chapter 83 answer key

Run `python -B -m labs.ch83_operations.operations`.

| Item | Result |
|---|---|
| Error budget, 99.5% over 30 days | 43,200 minutes × 0.5% = 216 minutes |
| Fault, alert, restore | fault at minute 10, alert at minute 12 (two bad minutes in a row), restored at minute 118 |
| Bad minutes | 108, which is 50% of the budget |
| Runbook | five steps in order take 106 minutes and restore service; skipping any step, or reversing the order, does not |
| Alert rule | fires on error rate above 2%, not on CPU |
| Review | roles, timeline and one action with an owner; no blame wording |
| Safe migration order | add column, write both, backfill, read new, drop old |

## Chapter exercises (section 83.8)

1. The share of failure a service-level objective allows, in minutes (216 for 99.5% over 30 days). When it is used up, reliability work comes before new features.
2. CPU is a cause and may never hurt a user; the error rate is what users feel, and it catches causes nobody listed. A runbook line names the check and the action, for example: "Open the error-rate chart; if it is above 2% for two minutes in a row, roll back the last release with the command in the release notes."
3. The commander decides what is tried next, who tells the users and when the incident is over. The commander does not fix the fault.
4. 43,200 × 0.001 = 43.2, so 43 minutes.
5. Old code that still reads the old column breaks the moment it is dropped, and there is no way back. Safe order: add column, write both, backfill, read new, drop old.
6. The budget falls to 43 minutes, so the same 108 bad minutes use 251% of it.
7. No. Without the rollback step the runbook never reaches its last step, so `restored` stays false; the budget used reaches 279% at 99.9% (and 56% at 99.5%, from 120 bad minutes).
8. Only minutes 20 and 40 print, the restore minute shows None and 50 bad minutes use 23% of the budget: the run ends before the runbook finishes, so recovery is not seen.
9. CPU is a cause, not what users feel. A checkout that returns errors may use little CPU, so the alert stays silent. Alert on the error rate against the objective and keep CPU as a diagnostic.
10. Open answer: name a commander, state the symptom, check the last deploy, roll back, tell users, then write the review.

## Write your own

11. A good answer contains: (a) a target over a stated number of working minutes, and the budget worked out from it; (b) at most five steps, each a check or an action; (c) what the colleague could not follow, and the step changed because of it.

   *Sample, a shop till.* The shop opens 10 hours a day for 26 days: 15,600 minutes. A 99% target leaves 156 minutes a month, so one 40-minute failure uses about 26% of the budget. Steps: check the socket, restart the till, switch to the paper receipt book, phone the supplier, write down the times. The colleague could not find the receipt book, so step 3 now says which drawer it is in.

   *Common mistake:* counting all 43,200 minutes of the month when the shop is closed for most of them, which makes the budget look too large.
