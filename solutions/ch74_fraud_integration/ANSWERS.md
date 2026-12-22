# Chapter 74 answer key: Integration: latency, fallbacks and safe rollout

## Lab steps

- **Step 2.** On days 30 to 44 (54,246 checks) latency is 17.7 ms at the median, 322.6 ms at the 99th percentile and 409.3 ms at the 99.9th. With a 100 ms timeout, 1,799 checks (3.32%) are late, and 19 of them are frauds: slow checks are mostly first payments to new recipients, whose features are not cached, and that is where fraud is. Waiting for the model costs 234,800. When late: allowing the payment costs 2,236,600 (79 caught); holding it for review costs 1,078,800 (98 caught, 1,984 honest held); falling back to the rules costs 597,800 (94 caught, 443 honest flagged).
- **Step 3.** At version 1's threshold, version 1 raises 377 alerts and catches 97 frauds; version 2 (class-weighted, shipped with version 1's threshold) raises 661 and catches 103; version 1 retrained with seed 1 raises 312 and catches 84. A 5% canary with an hourly z-test stops version 2 after 159, 88 and 63 hours on three customer splits, and never stops an unchanged model. Shadow mode, comparing decisions on the same transactions, stops version 2 after 13 hours and the reseeded model after 157.
- **Step 4.** Against an SLO of 95% of checks answered by the model within 100 ms, day 37 (with a three-hour feature-store incident) reaches 85.702%; every other day is 95.613% or better. The period uses 81% of its error budget; the incident accounts for 16 points of it. Most of the budget goes on everyday cache misses for new recipients.
- **Step 5.** With `--timeout-ms 300 --canary-share 0.2`: 656 checks (1.21%) are late, 5 of them fraud; the rules fallback costs 346,800 (allow 945,500, hold 546,800). The 20% canary stops version 2 after 108, 92 and 63 hours: a bigger canary is not much faster here, because alerts are rare and the groups differ in customers. The SLO uses 29% of its budget (incident 6%; day 37 at 94.601%).

## Recall

1. Every payment waits for the check, so its tail latency (p99, p99.9) adds to the payment's, and a slow check needs a timeout and a decision for what happens then.
2. Allow (fail open), hold or block (fail closed), or a cheaper fallback such as rules. The right choice depends on what late requests are: here they are disproportionately frauds, so failing open is the most expensive.
3. A canary exposes a small share of customers to the new version and compares it with the rest; shadow mode runs the new version on all traffic without acting, which allows a paired comparison on the same transactions and is much more sensitive.

## Apply

4. Allowing late checks costs 2,236,600 − 234,800 = 2,001,800 more, and 2,236,600 ÷ 234,800 = 9.5, so nearly ten times as much.

## Extend the lab

5. Measured with `python -m solutions.ch74_fraud_integration.extensions`, with the rules fallback: a 50 ms timeout leaves 3.72% late and costs 606,800; 100 ms 3.32% and 597,800; 200 ms 2.23% and 378,800; 300 ms 1.21% and 346,800; 500 ms 0.00% and 234,800. In this simulation every check finishes within 500 ms, so that timeout never fires; whether a payment can wait that long is a product decision.
6. Measured: fetching the recipient's features when the payment form opens (first-payment misses fall from 30% to 2%) leaves 213 checks late at 100 ms, p99 latency 38.2 ms, cost 239,300 with the rules fallback, and 23% of the error budget used. Fixing the cause beats tuning the fallback.
7. Measured: version 2 at its own threshold 0.628, chosen to raise as many alerts as version 1 (377), catches 99 frauds; only version 2 alerts on 91 transactions and only version 1 on 91, and the shadow comparison never stops it. The faulty part of version 2 was its threshold, not the model.

## Diagnose

8. The median says nothing about the slow requests, and the late ones are what the timeout and fallback must handle. Set the timeout from the tail (p99), and price what happens to the late checks under each fallback, as Table 74.1 does.

## Interview question

9. Put the check in the payment path with a latency budget and a timeout; decide the fallback from what late requests are (measure fraud among them) and keep a cheap rule-based path for when the model is slow or down; prefetch or cache features to fix the slow path at its cause. Version every model with its threshold; run a new version in shadow on all traffic and compare decisions on the same transactions, then a small canary with automatic rollback on alert rate, latency and errors; and define SLOs (latency, availability, alert volume) with error budgets that decide when to stop shipping and fix reliability.

## Write your own

10. A good answer contains: (a) the time limit and the number of late checks; (b) the cost of each fallback on those late checks, both losses and honest people held up; (c) the budget as a count and the share of it used.

    Sample: a school confirms 400 fee payments before an examination, and 16 take longer than 10 minutes. Two of those 16 were never paid, at 150,000 shillings each. Allowing them loses 300,000. Holding all 16 delays 14 honest families at 5,000 each, 70,000. The rule "allow if last term was paid" lets one unpaid case through and holds three honest families: 150,000 + 15,000 = 165,000. Hold here. A 95% target allows 20 late checks, so 16 used 80% of the budget.

    The common mistake is to copy this chapter's choice, the rules, without pricing your own late cases.
