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

## Chapter exercises (section 83.8)

1. The share of failure a service-level objective allows, in minutes (216 for 99.5 per cent over 30 days). When it is used up, reliability work comes before new features.
2. CPU is a cause and may never hurt a user; the error rate is what users feel, and it catches causes nobody listed. A runbook line names the check and the action, for example: "Open the error-rate chart; if it is above 2 per cent for 5 minutes, roll back the last release with the command in the release notes."
3. The commander decides what is tried next, who tells the users and when the incident is over. The commander does not fix the fault.
4. 43,200 x 0.001 = 43.2, so 43 minutes.
5. Old code that still reads the old column breaks the moment it is dropped, and there is no way back. Safe order: add column, write both, backfill, read new, drop old.
6. The budget falls to 43 minutes, so the same 108 bad minutes use 251 per cent of it.
7. No. Without the rollback step the runbook never reaches its last step, so `restored` stays false; the budget used reaches 279 per cent at 99.9 per cent (and 56 per cent at 99.5 per cent over the 120 minutes).
8. Only minutes 20 and 40 print, the restore minute shows None and 50 bad minutes use 23 per cent of the budget: the run ends before the runbook finishes, so recovery is not seen.
9. CPU is a cause, not what users feel. A checkout that returns errors may use little CPU, so the alert stays silent. Alert on the error rate against the objective and keep CPU as a diagnostic.
10. Open answer: name a commander, state the symptom, check the last deploy, roll back, tell users, then write the review.
