---
title: "Integration: latency, fallbacks and safe rollout"
description: "A check that runs late must still be answered. Read the tail, choose a fallback and roll out safely, then test it in a lab you run yourself."
chapter: 74
part: 7
needs: [67, 68, 69, 70, 71, 72, 73]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-22
---

*Needs: Chapters [67](ch:67) to [73](ch:73). You will meet: tail percentile, shadow deployment, error budget. Time: about 1 hour to read, 1 hour for the lab.*

![A customer with banknotes in one hand waits at an office counter and watches an hourglass whose top half is nearly empty. Behind the counter a guard is still searching an open bag.](../images/ch74-opening.svg)

**Opening picture.** The bag check stands for the fraud check. The sand is nearly gone, the check is not finished, and the customer waits.

## 74.1 The problem: A check that runs late must still be answered

The model is ready; now it must sit in the payment path. A customer sending money waits while the fraud check fetches features and scores the transaction. Most checks take milliseconds; some take far longer. The team must decide how long a payment waits, what happens when the check is late, how to replace the model without hurting customers, and how to promise a level of service. Each decision has a cost that can be measured before launch. The question: what should happen to a check that runs late, and how do you replace the model without finding out from customers?

## 74.2 Learning goals: Read the tail, choose a fallback and roll out safely

By the end of this chapter you will be able to:

- read a latency distribution by its tail, not its median;
- choose a timeout and a fallback by what late requests actually are;
- compare a canary with a shadow deployment for catching a faulty version;
- set a latency service level objective (SLO) and read an error budget;
- explain why a new model version must ship with its own threshold.

## 74.3 Core ideas: Tail latency, timeouts and fallbacks, shadow rollout and error budgets

**Tail percentile.** The latency that the slowest few requests see, read as the 99th or 99.9th percentile, not the median. A check that is 18 ms at the median can be 300 ms at the 99th percentile, because a few requests miss the cache and go to the database. Every payment pays the check's latency, so the tail sets the experience.

*Timeouts and fallbacks.* A payment cannot wait forever: after a timeout it must be allowed, held, or decided another way, such as by rules. Which is best depends on what the late requests are. Here they are first payments to new recipients, whose features are not cached yet, and that is where fraud concentrates.

This is drawn in Figure 74.1.

![A payment from a phone reaches the payment service, which asks the fraud model and waits at most 100 milliseconds. In 96.7% of checks the score comes in time and decides. In the 3.3% that are late, which hold 19 of the 103 frauds, a stated fallback decides. Total cost: no timeout, so wait 234,800, decide by the rules 597,800, hold 1,078,800, allow 2,236,600 shillings.](../images/ch74-figure-74-1.svg)

**Figure 74.1.** The payment waits for the model only up to the timeout, then uses a stated fallback. Of the three fallbacks, deciding by the rules costs least; allowing late payments costs most, because 19 of the 103 frauds are among them. Source: lab ch74_fraud_integration, `python -m labs.ch74_fraud_integration.integration_lab`, default seed.

*Canary.* A canary gives the new version to a small share of customers and compares the groups; because the groups are different people and alerts are rare, it is slow to see a problem.

**Shadow deployment.** Running the new version on all traffic without acting on it, and comparing its decisions with the old version's on the same transactions: a paired comparison ([Chapter 73](ch:73)), far more sensitive than a canary.

*Service level objectives.* An objective such as "95% of checks answered by the model within 100 ms" allows 5% of checks to miss.

**Error budget.** The share of checks that an objective allows to miss; when it runs low, reliability work comes before new features.

*Takeaway.* Plan for the late check with a stated fallback chosen by cost, test new versions in shadow before a canary, and let the error budget decide when reliability comes first.

## 74.4 Worked example: The 3% of checks that are late hold a fifth of the frauds, so failing open costs ten times as much

The check on days 30 to 44 with a 100 ms timeout: 1,799 of 54,246 checks (3.32%) are late, and 19 of the 103 frauds are among them. Allowing a payment whose check is late is called failing open ([Chapter 37](ch:37)). The cost of each choice for the late checks (model threshold 0.030, 500 per honest transaction flagged), in Table 74.1:

**Table 74.1.** Four ways to treat a late check

| Late checks are | Frauds caught | Honest flagged or held | Cost |
| --- | --- | --- | --- |
| waited for (no timeout) | 97 | 280 | 234,800 |
| allowed | 79 | 204 | 2,236,600 |
| held for review | 98 | 1,984 | 1,078,800 |
| decided by the rules | 94 | 443 | 597,800 |

Failing open looks harmless because only 3% of checks are late, but those 3% hold almost a fifth of the frauds: it costs nearly ten times as much as waiting.

*Steps to check the table.*

1. Take the cost of allowing late checks from Table 74.1, 2,236,600, and of waiting, 234,800.
2. Subtract: 2,236,600 − 234,800 = 2,001,800 more.
3. Divide: 2,236,600 / 234,800 is about 9.5, nearly ten times as much.

*Try it with.* Holding costs 1,078,800 and the rules 597,800. How many times as much as the rules does holding cost?

## 74.5 Trade-offs in practice: Timeout length, fallback, canary or shadow, SLO strictness

- *Timeout length.* A longer timeout means fewer fallbacks and slower payments; the product decides how long a customer will wait. Choose a longer timeout when customers tolerate a wait; choose a short one when payments must feel instant and the fallback is cheap.
- *Fallback.* Rules are cheap and always available; holding is safe but costly in customer friction. Allowing adds no friction, but it loses the most money here and rewards fraudsters who learn to make checks slow.
- *Canary or shadow.* A canary tests the real effect on customers; shadow mode finds differences quickly but needs double the scoring capacity. Run a shadow first when capacity allows double scoring; choose a canary alone when it does not, and accept days of waiting.
- *SLO strictness.* A tighter SLO forces more reliability work; a looser one lets problems hide.

## 74.6 Common mistakes: Five ways to hurt customers or miss a faulty version

- *Reporting the median.* Report p99 and p99.9.
- *Failing open by default.* Measure what late requests are first.
- *Shipping a model without its threshold.* A new version's scores mean something new.
- *Judging a canary by early noise.* Use a proper test, decided in advance, and an A/A check.
- *An SLO no one acts on.* The error budget must change priorities when it runs out.

## 74.7 The lab: The check in the payment path

*Goal.* Simulate the check's latency and compare fallbacks; catch a faulty version with a canary and in shadow; measure an SLO and its error budget.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch74_fraud_integration/integration_lab.py`. Each check's latency is a feature lookup (8 ms typical), the model and the network. A lookup misses the cache 0.2% of the time, or 30% of the time for a first payment to a recipient, and a miss adds 50 to 400 ms. The model and threshold are [Chapter 67](ch:67)'s. Version 2 is the class-weighted model shipped with version 1's threshold.

The shadow comparison, on the same transactions:

```python
def shadow(new, z_stop=3.29):
    """The new version scores every transaction without acting. Every hour,
    compare decisions on the same transactions: b = only the new version
    alerts, c = only the old one; stop when |b - c| / sqrt(b + c) > z_stop."""
    st = setup()
    txns, old, thr = st["d"]["test"]["txns"], st["s"], st["thr"]
    ends = set(hourly(txns))
    b = c = 0
    for i, x in enumerate(txns):
        b += new[i] >= thr and old[i] < thr
        c += old[i] >= thr and new[i] < thr
        if i in ends and b + c and abs(b - c) / math.sqrt(b + c) > z_stop:
            return int(x.t) - 30 * 24 + 1
    return None
```

*Steps.*

1. Run `python -m labs.ch74_fraud_integration.integration_lab`.
2. Part A: read the latency percentiles, how many late checks are frauds, and the cost of each fallback.
3. Part B: compare the hours each check takes to stop version 2, and whether it stops changes it should not.
4. Part C: read the SLO compliance by day and the error budget used.
5. Wait longer and use a bigger canary: `--timeout-ms 300 --canary-share 0.2`.

*Results to expect.* Table 74.2 gives the results (from the lab, default seed).

**Table 74.2.** Lab results: the check in the payment path

| Run | Result |
| --- | --- |
| Part A, latency | p50 17.7 ms, p99 322.6 ms, p99.9 409.3 ms |
| Part A, 100 ms timeout | 1,799 late (3.32%), 19 frauds; costs: wait 234,800, allow 2,236,600, hold 1,078,800, rules 597,800 |
| Part B, alerts at version 1's threshold | version 1: 377 (97 frauds); version 2: 661 (103); reseeded: 312 (84) |
| Part B, 5% canary | version 2 stopped after 159, 88 and 63 h; no change never stopped |
| Part B, shadow | version 2 stopped after 13 h; reseeded after 157 h |
| Part C, SLO 95% within 100 ms | day 37: 85.702%; other days 95.613% or better; 81% of the budget used, 16 points by the incident |
| `--timeout-ms 300 --canary-share 0.2` | 656 late (1.21%), 5 frauds; rules fallback 346,800; 20% canary 108, 92, 63 h; budget 29% used |

The late checks are the risky ones, so what happens to them matters as much as how many there are. Shadow mode stops the faulty version in half a day; the canary takes days. The reseeded model is caught too: it raises fewer alerts and catches 13 fewer frauds, a real difference. Most of the error budget goes on everyday cache misses, not the incident.

*When your result differs.* Latencies, models and the incident are generated from fixed seeds, so Table 74.2 must match exactly. If it differs, check that Chapter 67's model and threshold are unchanged; if only the last row differs, check `--timeout-ms 300 --canary-share 0.2`.

*Limits of the lab.* Latency is simulated from a simple cache-miss rule on one machine, and one incident on day 37 is built in. Real services have queues, retries, several dependencies and traffic that changes by the hour.

The same run is charted in Figure 74.2, with one bar for the shadow run and one for each canary split; a bar's length is the hours until the check stopped version 2.

![On the left, twenty customers in each of two panels: in shadow, version 2 scores payments from all twenty without acting; in a 5% canary it serves one of the twenty. On the right, bars from zero show how long each took to stop the faulty version 2: shadow 13 hours; the canary 159, 88 and 63 hours with three different splits of the customers.](../images/ch74-figure-74-2.svg)

**Figure 74.2.** Shadow stopped version 2 after 13 hours; a 5% canary needed 63 to 159 hours, depending on which customers were chosen. Shadow is quicker because version 2 scores every customer's payments, not one in twenty. Source: lab ch74_fraud_integration, `python -m labs.ch74_fraud_integration.integration_lab`, default seed.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why allowing late payments costs so much.
- [ ] I can say why shadow mode is faster than the canary.
- [ ] I can say what spent most of the error budget.

## 74.8 Exercises and review questions: Recall the tail, price a timeout, extend the lab

The answers are under Chapter 74 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does tail latency matter more than median latency for a check in the payment path?
2. What are the choices when the check is late, and how do you choose?
3. What is the difference between a canary and a shadow deployment?

*Apply*

4. In Table 74.1 allowing late checks costs 2,236,600 and waiting costs 234,800. How much more is that, and how many times as much?

*Extend the lab*

5. Try timeouts of 50, 100, 200, 300 and 500 ms with the rules fallback. How do lateness and cost change?
6. Fetch the recipient's features when the payment form opens, so a first payment misses the cache only 2% of the time. What happens to lateness, cost and the error budget?
7. Give version 2 its own threshold, chosen to raise as many alerts as version 1. How many frauds does it catch, and does the shadow comparison stop it?

*Diagnose*

8. A team sets the timeout from the median latency of the check, because the median is well under the budget. Find the error.

*Interview question*

9. "Design how the fraud model plugs into the payment flow: latency budget, failure handling, and how you roll out a new version safely."

*Write your own*

10. Choose a check at work or school that sometimes comes late, such as confirming a bank payment. Set a time limit and a target, say 95% on time. For one month, price three fallbacks (allow, hold, use a rule), choose one and give the share of the error budget used.

## 74.9 Design record: A decision record for the check in the payment path

The artefact here is a decision record (template in Appendix A). Table 74.3 fills one from the lab results and the answer-key extensions.

**Table 74.3.** Decision record for the check in the payment path

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Timeout and fallback | A 100 ms timeout, with the rules deciding late checks | Waiting costs 234,800, allowing 2,236,600, holding 1,078,800 and the rules 597,800; a 300 ms timeout cuts the rules' cost to 346,800 (from the lab and the answer-key extensions) | The product changes how long a customer will wait, or late checks stop being the risky ones |
| Latency | Report p99 and p99.9; fetch the recipient's features when the payment form opens | p50 is 17.7 ms but p99 is 322.6 ms; prefetching leaves 213 checks late and cuts the cost to 239,300 (from the lab and the answer-key extensions) | The feature store or the cache changes |
| Rollout | Shadow first, then a canary with automatic rollback | Shadow stopped version 2 after 13 hours; a 5% canary took 159, 88 and 63 hours (from the lab) | Scoring capacity cannot be doubled for shadow mode |
| Threshold | Ship every model version with its own threshold | Version 2 on version 1's threshold raised 661 alerts against 377; on its own threshold of 0.628 it raised as many and caught 99 frauds (from the lab and the answer-key extensions) | The model's score scale changes |
| Service level | 95% of checks answered by the model within 100 ms, with the budget watched | Day 37 reached 85.702%; 81% of the budget went, most of it on everyday cache misses (from the lab) | The chronic causes are fixed and the objective can tighten |

Now do the same for your own system.

## 74.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems add load balancers that retry slow requests, which can double the load on a struggling service. They also add circuit breakers that stop calling a failing dependency, and a deployment tool that moves traffic in steps and rolls back on a signal. Alert on the budget's burn rate, not on single slow requests, and review each fallback's cost at the product's own prices.

*Review checklist.*

- Is latency reported by its tail (p99 and p99.9), not by the median?
- Has a timeout been chosen, and has the fallback been chosen by measuring what late requests are?
- Does each model version ship with its own threshold?
- Is a new version run in shadow on the same traffic before any customer sees it?
- Is there a service level objective, and does an empty error budget change priorities?
- Does the fallback keep working when the model service is down?

*Failure stories.* In the lab, 3.32% of checks were late at a 100 ms timeout, yet they held 19 of the 103 frauds. Allowing them through cost 2,236,600 against 234,800 for waiting (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* Betsy Beyer, Chris Jones, Jennifer Petoff and Niall Richard Murphy (eds.), *Site Reliability Engineering*, O'Reilly, 2016, chapter 4 (service level objectives). Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", *Communications of the ACM* 56(2), 2013.

*Last checked.* December 2026. Checked: authors, titles and years of both readings, and the title of chapter 4.

## 74.11 Summary: Budget for the tail, ship each model with its threshold and test new versions in shadow

- Budget for tail latency; choose the timeout's fallback by measuring what late requests are.
- Ship each model with its threshold; compare versions in shadow on the same traffic, then canary with automatic rollback.
- Set SLOs with error budgets, and fix what keeps spending them.
